"""Extraction of the webcam signals from a session video (decided 10 Dec 2026).

    python -m opstate.extract.session <participant folder or session video> [...]

Input: recordings/<participant>/session_<n>_<time>.mkv with its _frames.csv (host time of every
frame) and session_<n>.jsonl (rest, flights, ratings on the same clock).
Output in recordings/<participant>/extract/<video name>/:
- frames.parquet    every frame: face found, head pose, 52 blendshapes, skin colour of 3 regions
- mesh.npy          every frame: 478 landmarks (x, y, z), float16, NaN without a face
- pose.parquet      10 per second: 17 upper-body points (x, y, z, visibility)
- emotions.parquet  5 per second: ViT and mini-Xception probabilities (7 classes)
- pulse.parquet     every second: heart rate of 6 methods over 10 s windows with quality indices
- signals.parquet   every second: blinks, eye closure, yawns, strain, head and body motion,
                    gaze direction, emotions, pulse
- pulse15.parquet   every second: POS over 15 s windows, for the pulse per segment
- segments.csv      the signals per rest, flight and rating segment of the session; pulse as the
                    median of the 15 s windows that pass the quality gate, only when enough pass

Signals stay separate, grouped by source (decision B6); nothing is merged into one score.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from scipy.signal import find_peaks

from opstate.compare.ready import FERPLUS, MODELS
from opstate.extract import rppg
from opstate.extract.face import REGIONS, UPPER_BODY, BodyTracker, FaceTracker, crop_from_points

EMOTION_STEP = 6            # every 6th frame: 5 per second at 30 frames/s
POSE_STEP = 3               # 10 per second
EMOTIONS = FERPLUS[:7]
EMOTION_MODELS = ("vit", "mini_xception")
# Blinks: MediaPipe's eyeBlink score rarely passes 0.5 for some people (99th percentile 0.52 in
# the first test session), so a fixed threshold misses blinks. A blink is a short peak of the score:
# rising at least 0.2 above its surroundings, at most 0.5 s wide.
BLINK_PROMINENCE = 0.2
BLINK_MAX_FRAMES = 15
# PERCLOS: eyes counted as closed when the score is in the top 20 % of the person's own range
# (5th to 99.5th percentile of the session), i.e. about 80 % closed relative to that person.
PERCLOS_FRACTION = 0.8
YAWN_OPEN, YAWN_SECONDS = 0.5, 1.0
STRAIN = ("browDownLeft", "browDownRight", "eyeSquintLeft", "eyeSquintRight")   # decision C7
# Pulse per segment (quality gate study, notes/06 section 11): POS over 15 s windows every 1 s; a
# window passes when its SNR is at least the threshold that keeps 75 % of the UBFC windows of that
# length; a segment's pulse counts as measurable only when at least 60 % of its windows pass (on UBFC
# the four good subjects keep 83 to 100 %, the two weak ones 52 % and 9 %). Otherwise the segment's
# pulse is left out (NaN), not averaged from noise.
SEGMENT_PULSE_WINDOW = 15.0
SEGMENT_PULSE_SNR = -0.21
SEGMENT_PULSE_MIN_SHARE = 0.6


def _frames(video: Path) -> tuple[pd.DataFrame, cv2.VideoCapture]:
    times = pd.read_csv(video.with_name(video.stem + "_frames.csv"))
    return times, cv2.VideoCapture(str(video))


def extract(video: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    times, cap = _frames(video)
    n = len(times)
    face, body = FaceTracker(), BodyTracker()
    mesh = np.lib.format.open_memmap(out / "mesh.npy", mode="w+", dtype=np.float16, shape=(n, 478, 3))
    rows, pose_rows, crops, crop_frames = [], [], [], []
    t0 = float(times.host_time.iloc[0])
    start = time.time()
    k = 0
    while k < n:
        ok, bgr = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        t = float(times.host_time.iloc[k])
        t_ms = int((t - t0) * 1000)
        m = face.process(rgb, t_ms)
        row = {"frame": k, "t": t, "face": m is not None}
        if m is None:
            mesh[k] = np.nan
        else:
            mesh[k] = m["mesh"]
            row.update(zip(("pitch", "yaw", "roll", "tx", "ty", "tz"), m["pose"]))
            row.update(zip(face.blendshape_names, m["blendshapes"].tolist()))
            for name in REGIONS:
                r, g, b, area = m[name]
                row.update({f"{name}_r": r, f"{name}_g": g, f"{name}_b": b, f"{name}_px": area})
            if k % EMOTION_STEP == 0:
                crops.append(crop_from_points(rgb, m["pixels"]))
                crop_frames.append(k)
        if k % POSE_STEP == 0:
            p = body.process(rgb, t_ms)
            prow = {"frame": k, "t": t, "body": p is not None}
            if p is not None:
                for j, idx in enumerate(UPPER_BODY):
                    prow.update({f"p{idx}_x": p[j, 0], f"p{idx}_y": p[j, 1], f"p{idx}_z": p[j, 2], f"p{idx}_v": p[j, 3]})
            pose_rows.append(prow)
        rows.append(row)
        k += 1
        if k % 3000 == 0:
            print(f"  {k}/{n} frames, {k / (time.time() - start):.0f} frames/s", flush=True)
    face.close()
    body.close()
    cap.release()
    mesh.flush()
    frames = pd.DataFrame(rows)
    frames.to_parquet(out / "frames.parquet", index=False)
    pd.DataFrame(pose_rows).to_parquet(out / "pose.parquet", index=False)
    print(f"  tracking: {k} frames in {time.time() - start:.0f} s, face in {frames.face.mean():.3f}", flush=True)

    # emotions at 5 per second
    emo = pd.DataFrame({"frame": crop_frames, "t": frames.set_index("frame").loc[crop_frames, "t"].to_numpy()})
    if crops:
        stack = np.stack(crops)
        for name in EMOTION_MODELS:
            probs = MODELS[name].predict(stack)[:, :7]
            probs /= np.maximum(probs.sum(axis=1, keepdims=True), 1e-9)
            for j, e in enumerate(EMOTIONS):
                emo[f"{name}_{e}"] = probs[:, j]
    emo.to_parquet(out / "emotions.parquet", index=False)

    # pulse: all methods on the three regions together, POS per region for the agreement index
    rgb_all = _skin(frames, REGIONS)
    rows = rppg.windows(frames.t.to_numpy(), rgb_all)
    forehead = {round(w["t_end"], 2): w["pos_hr"] for w in
                rppg.windows(frames.t.to_numpy(), _skin(frames, ["forehead"]), methods=("pos",))}
    cheeks = {round(w["t_end"], 2): w["pos_hr"] for w in
              rppg.windows(frames.t.to_numpy(), _skin(frames, ["cheek_l", "cheek_r"]), methods=("pos",))}
    for w in rows:
        key = round(w["t_end"], 2)
        w["region_disagreement"] = abs(forehead.get(key, np.nan) - cheeks.get(key, np.nan))
        w["pos_chrom_disagreement"] = abs(w["pos_hr"] - w["chrom_hr"])
    pd.DataFrame(rows).to_parquet(out / "pulse.parquet", index=False)
    signals(out)


def _skin(frames: pd.DataFrame, regions) -> np.ndarray:
    """Area-weighted mean colour of the given regions, [n, 3], NaN without a face."""
    total, area = np.zeros((len(frames), 3)), np.zeros(len(frames))
    for name in regions:
        if f"{name}_px" not in frames:
            return np.full((len(frames), 3), np.nan)
        px = frames[f"{name}_px"].fillna(0).to_numpy()
        total += frames[[f"{name}_r", f"{name}_g", f"{name}_b"]].fillna(0).to_numpy() * px[:, None]
        area += px
    with np.errstate(invalid="ignore", divide="ignore"):
        rgb = total / area[:, None]
    rgb[area == 0] = np.nan
    return rgb


def _runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """(start, length) of the runs of True."""
    padded = np.concatenate([[False], mask, [False]])
    edges = np.flatnonzero(padded[1:] != padded[:-1])
    return list(zip(edges[::2], edges[1::2] - edges[::2]))


def signals(out: Path) -> pd.DataFrame:
    """Per-second signals from the per-frame, pose, emotion and pulse tables."""
    frames = pd.read_parquet(out / "frames.parquet")
    pose = pd.read_parquet(out / "pose.parquet")
    emo = pd.read_parquet(out / "emotions.parquet")
    pulse = pd.read_parquet(out / "pulse.parquet")
    t0 = frames.t.iloc[0]
    frames["second"] = ((frames.t - t0) // 1).astype(int)
    has = frames.face.to_numpy()

    blink = np.where(has, frames.get("eyeBlinkLeft", 0).fillna(0) / 2 + frames.get("eyeBlinkRight", 0).fillna(0) / 2, 0)
    peaks, props = find_peaks(blink, prominence=BLINK_PROMINENCE, width=(1, BLINK_MAX_FRAMES), rel_height=0.5)
    frames["blink_start"] = False
    frames["blink_ms"] = np.nan
    frames.loc[peaks, "blink_start"] = True
    frame_ms = float(np.median(np.diff(frames.t))) * 1000 if len(frames) > 1 else 33.3
    frames.loc[peaks, "blink_ms"] = props["widths"] * frame_ms           # width at half the peak height
    if has.any():
        lo, hi = np.percentile(blink[has], [5, 99.5])
        threshold = lo + PERCLOS_FRACTION * (hi - lo)
    else:
        threshold = 1.0
    frames["perclos_closed"] = np.where(has, blink > threshold, np.nan)
    jaw = np.where(has, frames.get("jawOpen", 0).fillna(0), 0)
    frames["yawn_start"] = False
    for s, length in _runs(jaw > YAWN_OPEN):
        if frames.t.iloc[s + length - 1] - frames.t.iloc[s] >= YAWN_SECONDS:
            frames.loc[s, "yawn_start"] = True
    strain_cols = [c for c in STRAIN if c in frames]
    frames["strain"] = frames[strain_cols].mean(axis=1) if strain_cols else np.nan
    for axis in ("pitch", "yaw", "roll"):
        if axis not in frames:
            frames[axis] = np.nan
    # Gaze direction of the eyes inside the head, from the eye-look scores of both eyes: unitless,
    # about -1 to 1, not degrees. gaze_h is positive towards the person's left, gaze_v upwards.
    # Where the person looks on the screen also depends on the head pose, which is kept separately.
    if all(f"eyeLook{d}{e}" in frames for d in ("In", "Out", "Up", "Down") for e in ("Left", "Right")):
        frames["gaze_h"] = (frames.eyeLookOutLeft - frames.eyeLookInLeft
                            + frames.eyeLookInRight - frames.eyeLookOutRight) / 2
        frames["gaze_v"] = (frames.eyeLookUpLeft - frames.eyeLookDownLeft
                            + frames.eyeLookUpRight - frames.eyeLookDownRight) / 2
    else:
        frames["gaze_h"] = frames["gaze_v"] = np.nan
    dt = frames.t.diff()
    turn = np.sqrt(frames.pitch.diff() ** 2 + frames.yaw.diff() ** 2 + frames.roll.diff() ** 2)
    frames["head_speed"] = (turn / dt).where(dt < 0.2)            # deg/s, only across short gaps

    g = frames.groupby("second")
    sig = pd.DataFrame({
        "t": g.t.first(),
        "face_fraction": g.face.mean(),
        "blinks": g.blink_start.sum(),
        "blink_ms": g.blink_ms.mean(),
        "eyes_closed": g.perclos_closed.mean(),
        "yawns": g.yawn_start.sum(),
        "strain": g.strain.mean(),
        "head_speed": g.head_speed.median(),
        "head_distance": -g.tz.mean() if "tz" in frames else np.nan,   # MediaPipe face model units (about cm)
        "head_pitch": g.pitch.mean(),
        "head_yaw": g.yaw.mean(),
        "gaze_h": g.gaze_h.mean(),
        "gaze_v": g.gaze_v.mean(),
        # how much the gaze moves inside the second (scanning against staring)
        "gaze_dispersion": np.sqrt(g.gaze_h.var() + g.gaze_v.var()),
    })
    # over the last 60 s of the clock, not the last 60 rows: the video is paused between flights
    # (16 Dec 2026), so seconds are missing and a window must not reach into the flight before
    clock = range(int(sig.index.min()), int(sig.index.max()) + 1)
    sig["perclos_60s"] = sig.eyes_closed.reindex(clock).rolling(60, min_periods=30).mean().reindex(sig.index)

    if len(pose) and "p11_x" in pose:
        # shoulders only: at a laptop camera the hands are below the frame (visibility about 0.1)
        pose["second"] = ((pose.t - t0) // 1).astype(int)
        width = np.hypot(pose.p11_x - pose.p12_x, pose.p11_y - pose.p12_y)
        mid_x, mid_y = (pose.p11_x + pose.p12_x) / 2, (pose.p11_y + pose.p12_y) / 2
        visible = pose.body & (pose.p11_v > 0.5) & (pose.p12_v > 0.5)
        step = np.hypot(mid_x.diff(), mid_y.diff()) / width          # in shoulder widths per sample
        pose["body_motion"] = step.where(visible & visible.shift(fill_value=False))
        pose["shoulder_width"] = width.where(visible)
        g_pose = pose.groupby("second")
        sig["body_motion"] = g_pose.body_motion.sum()                   # shoulder widths per second
        sig["shoulder_width"] = g_pose.shoulder_width.mean()          # larger: closer to the screen
    if len(emo) > 0 and len(emo.columns) > 2:
        emo["second"] = ((emo.t - t0) // 1).astype(int)
        sig = sig.join(emo.drop(columns=["frame", "t"]).groupby("second").mean())
    if len(pulse):
        pulse["second"] = ((pulse.t_end - t0) // 1).astype(int)
        sig = sig.join(pulse.drop(columns=["t_start", "t_end"]).groupby("second").last())
    sig.index.name = "second"
    sig.reset_index().to_parquet(out / "signals.parquet", index=False)
    return sig


def _pulse15(out: Path) -> pd.DataFrame:
    """POS over 15 s windows every 1 s on the host clock, computed once from the frame table."""
    target = out / "pulse15.parquet"
    if not target.exists():
        frames = pd.read_parquet(out / "frames.parquet")
        rows = rppg.windows(frames.t.to_numpy(), _skin(frames, REGIONS), length=SEGMENT_PULSE_WINDOW,
                            methods=("pos",))
        pd.DataFrame(rows, columns=["t_start", "t_end", "pos_hr", "pos_snr", "pos_peak_ratio"]).to_parquet(
            target, index=False)
    return pd.read_parquet(target)


def segments(video: Path, out: Path) -> pd.DataFrame:
    """The per-second signals averaged per segment of the session log (rest, flights, ratings)."""
    n = video.stem.split("_")[1]
    log = video.parent / f"session_{n}.jsonl"
    sig = pd.read_parquet(out / "signals.parquet")
    p15 = _pulse15(out)
    events = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    spans, open_ = [], {}
    for e in events:
        kind, t = e["event"], e["host_time"]
        if kind == "rest_start":
            open_["rest"] = t
        elif kind in ("rest_end", "rest_cut") and "rest" in open_:
            spans.append(("rest", None, None, open_.pop("rest"), t))
        elif kind == "flight_start":
            open_["flight"] = (t, e.get("flight"), e.get("folder"))
        elif kind == "flight_end" and "flight" in open_:
            t1, flight, folder = open_.pop("flight")
            spans.append(("flight", flight, folder, t1, t))
            open_["rating"] = (t, flight, folder)
        elif kind == "rating" and "rating" in open_:
            t1, flight, folder = open_.pop("rating")
            spans.append(("rating", flight, folder, t1, t))
    rows = []
    numeric = sig.drop(columns=["second"]).select_dtypes("number")
    for kind, flight, folder, t1, t2 in spans:
        m = (sig.t >= t1) & (sig.t < t2)
        if not m.any():
            continue
        agg = numeric[m].mean().add_suffix("_mean")
        row = {"segment": kind, "flight": flight, "folder": folder, "t_start": t1, "t_end": t2,
               "seconds": float(t2 - t1), "covered_seconds": int(m.sum()), **agg.to_dict()}
        if "pos_hr" in sig:
            row["pos_hr_median_ungated"] = float(sig.loc[m, "pos_hr"].median())
        if len(p15):
            inside = p15[(p15.t_start >= t1) & (p15.t_end < t2)]
            passed = inside[inside.pos_snr >= SEGMENT_PULSE_SNR]
            share = len(passed) / len(inside) if len(inside) else 0.0
            row["pulse_windows"] = len(inside)
            row["pulse_pass_share"] = share
            row["pulse_measurable"] = bool(len(inside) and share >= SEGMENT_PULSE_MIN_SHARE)
            row["pulse_hr"] = float(passed.pos_hr.median()) if row["pulse_measurable"] else np.nan
        row["blinks_per_min"] = float(sig.loc[m, "blinks"].sum() / max(m.sum(), 1) * 60)
        row["yawns"] = int(sig.loc[m, "yawns"].sum())
        rows.append(row)
    seg = pd.DataFrame(rows)
    seg.to_csv(out / "segments.csv", index=False)
    return seg


def run(path: Path) -> None:
    videos = sorted(path.glob("session_*.mkv")) if path.is_dir() else [path]
    for video in videos:
        out = video.parent / "extract" / video.stem
        print(f"{video.name}", flush=True)
        if not (out / "frames.parquet").exists():
            extract(video, out)
        else:
            signals(out)                    # the per-second signals are cheap to recompute
        seg = segments(video, out)
        print(f"  {len(seg)} segments -> {out}", flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        run(Path(arg))
