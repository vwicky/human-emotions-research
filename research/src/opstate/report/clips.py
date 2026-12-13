"""Preview clips of the face for the report page: small, compressed, with the face mesh drawn on.

One clip per rest and per flight attempt, 320 px wide at 10 frames/s. Clip time is recording time:
frame k of a clip is the video frame nearest to (clip start + k / 10 s) by the frame list, so
`clip start + currentTime` in the browser is the host time of what is shown.

The session video (FFV1 in Matroska as OpenCV wrote it) cannot be searched by frame number: a seek
lands on a wrong frame (checked 13 Dec 2026). So the video is read once from its start to the last
frame needed, about 290 frames/s, and all clips are written in that one pass. A clip is kept when
it is newer than the video, the frame list and the mesh and was made for the same span.

Codec: H.264 in MP4 (`avc1`), which Firefox and Safari play; the FFmpeg writer of OpenCV is tried
first (x264, small files), then AVFoundation. If neither opens, or the written file cannot be read
back, the clip becomes a folder of JPEG frames at 5 frames/s that the page plays itself.
"""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import cv2
import numpy as np

VERSION = 3                 # of the clip format; a change makes every clip anew
FPS, WIDTH = 10, 320
JPEG_FPS, JPEG_QUALITY = 5, 60

# MediaPipe face mesh contours (FaceLandmarksConnections): oval, eyes, brows, lips, irises
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176,
        149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109, 10]
CONTOURS = [
    OVAL,
    [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466, 263],      # left eye
    [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246, 33],          # right eye
    [276, 283, 282, 295, 285], [300, 293, 334, 296, 336],                                       # left brow
    [46, 53, 52, 65, 55], [70, 63, 105, 66, 107],                                               # right brow
    [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185, 61],   # lips, outer
    [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191, 78],   # lips, inner
    [474, 475, 476, 477, 474], [469, 470, 471, 472, 469],                                       # irises
]
POINT_COLOUR, LINE_COLOUR = (255, 230, 170), (120, 255, 190)       # BGR: pale blue dots, green contours


def draw_mesh(image: np.ndarray, mesh: np.ndarray) -> None:
    """All 478 landmarks as faint dots and the contours as thin lines, in place."""
    h, w = image.shape[:2]
    xy = mesh[:, :2].astype(np.float32)
    if not np.isfinite(xy).all():
        return
    pts = xy * (w, h)
    layer = image.copy()
    for x, y in pts.astype(int):
        if 0 <= x < w and 0 <= y < h:
            layer[y, x] = POINT_COLOUR
    cv2.addWeighted(layer, 0.55, image, 0.45, 0, dst=image)
    fixed = np.round(pts * 16).astype(np.int32)             # sub-pixel positions for smooth thin lines
    cv2.polylines(image, [fixed[c] for c in CONTOURS if max(c) < len(fixed)], False, LINE_COLOUR, 1,
                  cv2.LINE_AA, shift=4)


class Mp4Writer:
    """H.264 clip; `ok` is False when no writer opens."""

    def __init__(self, path: Path, size):
        self.path, self.writer = path, None
        for api in (cv2.CAP_FFMPEG, cv2.CAP_AVFOUNDATION):
            try:
                writer = cv2.VideoWriter(str(path), api, cv2.VideoWriter_fourcc(*"avc1"), float(FPS), size)
            except cv2.error:
                continue
            if writer.isOpened():
                self.writer = writer
                break
        self.ok = self.writer is not None

    def write(self, frame):
        self.writer.write(frame)

    def close(self) -> bool:
        """Releases the file and reads it back: True when a browser has something to play."""
        self.writer.release()
        cap = cv2.VideoCapture(str(self.path))
        ok, _ = cap.read()
        cap.release()
        return bool(ok) and self.path.stat().st_size > 0


def plan(jobs: list[dict], times: np.ndarray, fps: int) -> dict[int, list[tuple[int, int]]]:
    """For every video frame needed: the (job, clip frame) pairs it serves."""
    need: dict[int, list[tuple[int, int]]] = {}
    for j, job in enumerate(jobs):
        t0, t1 = max(job["t0"], times[0]), min(job["t1"], times[-1])
        job["clip_t0"], job["count"] = float(t0), 0
        if t1 - t0 < 1.0:
            continue
        stamps = t0 + np.arange(int((t1 - t0) * fps) + 1) / fps
        right = np.clip(np.searchsorted(times, stamps), 1, len(times) - 1)
        index = np.where(stamps - times[right - 1] <= times[right] - stamps, right - 1, right)
        job["count"] = len(index)
        for k, i in enumerate(index.tolist()):
            need.setdefault(i, []).append((j, k))
    return need


def make_clips(video: Path, times: np.ndarray, mesh_path: Path | None, jobs: list[dict], out: Path,
               jpeg: bool = False, log=print) -> dict[str, dict]:
    """Writes the clips of one video and returns {job name: clip description for the page}.

    jobs: [{"name", "t0", "t1"}] in host time. Clips that are up to date are reused."""
    out.mkdir(parents=True, exist_ok=True)
    index_path = out / "index.json"
    try:
        known = json.loads(index_path.read_text())
    except (OSError, ValueError):
        known = {}
    frames_csv = video.with_name(video.stem + "_frames.csv")
    sources = [p for p in (video, frames_csv, mesh_path) if p is not None and p.exists()]
    newest = max(p.stat().st_mtime for p in sources)
    has_mesh = mesh_path is not None and mesh_path.exists()
    fps = JPEG_FPS if jpeg else FPS
    need_all = plan(jobs, times, fps)

    result, todo = {}, []
    for j, job in enumerate(jobs):
        if not job["count"]:
            continue
        key = f"{video.stem}__{job['name']}"
        spec = {"version": VERSION, "t0": round(job["clip_t0"], 3), "frames": job["count"], "fps": fps,
                "mesh": has_mesh, "kind": "jpeg" if jpeg else "mp4"}
        old = known.get(key)
        target = out / (key if jpeg else key + ".mp4")
        if (old and all(old.get(k) == v for k, v in spec.items()) and target.exists()
                and target.stat().st_mtime >= newest):
            result[job["name"]] = old
            continue
        job["key"], job["spec"], job["target"] = key, spec, target
        todo.append(j)
    if not todo:
        return result

    need = {i: [(j, k) for j, k in pairs if j in todo] for i, pairs in need_all.items()}
    need = {i: pairs for i, pairs in need.items() if pairs}
    last = max(need)
    mesh = np.load(mesh_path, mmap_mode="r") if has_mesh else None
    cap = cv2.VideoCapture(str(video))
    writers: dict[int, object] = {}
    written = {j: 0 for j in todo}
    fallback = set()                        # jobs whose MP4 writer did not open: JPEG frames instead
    size = None
    started = time.time()
    log(f"  clips: reading {video.name} up to frame {last} of {len(times)} for {len(todo)} clip(s)")

    def finish(j):
        job = jobs[j]
        w = writers.pop(j, None)
        good = written[j] > 0
        if isinstance(w, Mp4Writer) and not (w.close() and good):
            good = False
            fallback.add(j)                 # written but not readable: JPEG frames instead
        if good:
            target = job["target"]
            job["spec"].update(file=f"{out.name}/{target.name}", seconds=written[j] / job["spec"]["fps"],
                               size=(target.stat().st_size if target.is_file()
                                     else sum(p.stat().st_size for p in target.iterdir())))
            known[job["key"]] = result[job["name"]] = job["spec"]

    for i in range(last + 1):
        if not cap.grab():
            log(f"  clips: the video ended at frame {i}, before the frame list does")
            break
        pairs = need.get(i)
        if not pairs:
            continue
        ok, frame = cap.retrieve()
        if not ok:
            continue
        if size is None:
            size = (WIDTH, int(round(frame.shape[0] * WIDTH / frame.shape[1] / 2)) * 2)
        small = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
        if mesh is not None and i < len(mesh):
            draw_mesh(small, mesh[i])
        for j, k in pairs:
            job = jobs[j]
            if j not in writers:
                if job["spec"]["kind"] == "mp4":
                    w = Mp4Writer(job["target"], size)
                    if not w.ok:
                        fallback.add(j)
                        w = None
                    writers[j] = w
                else:
                    shutil.rmtree(job["target"], ignore_errors=True)
                    job["target"].mkdir(parents=True)
                    writers[j] = None
            if isinstance(writers[j], Mp4Writer):
                writers[j].write(small)
                written[j] += 1
            elif job["spec"]["kind"] == "jpeg":
                cv2.imwrite(str(job["target"] / f"{k:05d}.jpg"), small, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
                written[j] += 1
            if k == job["count"] - 1:
                finish(j)
        if i and i % 9000 == 0:
            log(f"  clips: frame {i}/{last}, {i / (time.time() - started):.0f} frames/s")
    cap.release()
    for j in list(writers):
        finish(j)
    index_path.write_text(json.dumps(known, indent=1))
    log(f"  clips: {sum(written.values())} frames in {time.time() - started:.0f} s")
    if fallback and not jpeg:               # no H.264 writer on this machine: the same clips as JPEG frames
        log("  clips: no H.264 writer opened, writing JPEG frames instead")
        again = [{"name": jobs[j]["name"], "t0": jobs[j]["t0"], "t1": jobs[j]["t1"]} for j in sorted(fallback)]
        result.update(make_clips(video, times, mesh_path, again, out, jpeg=True, log=log))
    return result
