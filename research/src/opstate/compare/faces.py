"""Test sets from other capture conditions: KDEF stills and RAVDESS video, as face crops.

Faces are found with the MediaPipe Face Landmarker, the same tracker as the session pipeline.
The crop is a square around the landmark box (1.2 times its larger side), similar to the framing
of FER2013, stored at 128 px in colour with the landmarks in crop coordinates (0..1). A face the
tracker misses stays in the set as "not detected" and counts as an error for every method.

Labels are in the FER+ class order. KDEF: front and half profiles (decided 10 Dec 2026).
RAVDESS: video-only speech clips of 4 actors, every 6th frame (5 per second); calm is neutral.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from tqdm import tqdm

from opstate.compare.ready import FERPLUS
from opstate.paths import DATA, PROCESSED, RAW, ensure

CROP = 128
MARGIN = 1.2
MODEL_PATH = DATA / "models" / "face_landmarker.task"

KDEF_EMOTION = {"AF": "fear", "AN": "anger", "DI": "disgust", "HA": "happiness", "NE": "neutral",
                "SA": "sadness", "SU": "surprise"}
KDEF_ANGLES = ("S", "HL", "HR")
RAVDESS_EMOTION = {1: "neutral", 2: "neutral", 3: "happiness", 4: "sadness", 5: "anger", 6: "fear",
                   7: "disgust", 8: "surprise"}
RAVDESS_STEP = 6


def _landmarker():
    options = vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.IMAGE,
        min_face_detection_confidence=0.3,
        min_face_presence_confidence=0.3,
    )
    return vision.FaceLandmarker.create_from_options(options)


def crop_face(landmarker, rgb: np.ndarray):
    """Square crop around the first face, or None. Returns (crop [128,128,3], landmarks [478,2])."""
    result = landmarker.detect(mp.Image(mp.ImageFormat.SRGB, np.ascontiguousarray(rgb)))
    if not result.face_landmarks:
        return None
    h, w = rgb.shape[:2]
    pts = np.array([(p.x * w, p.y * h) for p in result.face_landmarks[0]], dtype=np.float32)
    (x0, y0), (x1, y1) = pts.min(axis=0), pts.max(axis=0)
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, MARGIN * max(x1 - x0, y1 - y0)
    left, top = int(round(cx - side / 2)), int(round(cy - side / 2))
    size = int(round(side))
    pad = max(0, -left, -top, left + size - w, top + size - h)
    padded = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE) if pad else rgb
    face = padded[top + pad:top + pad + size, left + pad:left + pad + size]
    crop = cv2.resize(face, (CROP, CROP), interpolation=cv2.INTER_AREA)
    marks = (pts - np.array([left, top], dtype=np.float32)) / size
    return crop, marks


def _save(name: str, crops, marks, detected, labels, meta: dict) -> Path:
    path = ensure(PROCESSED) / f"compare_{name}.npz"
    np.savez_compressed(path, crops=np.stack(crops), landmarks=np.stack(marks), detected=np.array(detected),
                        labels=np.array(labels), **{k: np.array(v) for k, v in meta.items()})
    return path


def build_kdef() -> Path:
    files = sorted((RAW / "kdef" / "KDEF_and_AKDEF" / "KDEF").rglob("*.JPG"))
    chosen = []
    for f in files:
        stem = f.stem.upper()
        if len(stem) < 7 or stem[4:6] not in KDEF_EMOTION or stem[6:] not in KDEF_ANGLES:
            continue                                   # broken names in the archive, full profiles
        chosen.append((f, stem))
    crops, marks, detected, labels = [], [], [], []
    meta = {"person": [], "angle": [], "filename": []}
    with _landmarker() as lm:
        for f, stem in tqdm(chosen, desc="KDEF"):
            rgb = cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2RGB)
            found = crop_face(lm, rgb)
            crops.append(found[0] if found else np.zeros((CROP, CROP, 3), np.uint8))
            marks.append(found[1] if found else np.zeros((478, 2), np.float32))
            detected.append(found is not None)
            labels.append(FERPLUS.index(KDEF_EMOTION[stem[4:6]]))
            meta["person"].append(stem[1:4])
            meta["angle"].append("front" if stem[6:] == "S" else "half")
            meta["filename"].append(f.name)
    return _save("kdef", crops, marks, detected, labels, meta)


def build_ravdess() -> Path:
    clips = sorted((RAW / "ravdess").rglob("02-*.mp4"))
    crops, marks, detected, labels = [], [], [], []
    meta = {"clip": [], "actor": [], "frame": []}
    with _landmarker() as lm:
        for clip in tqdm(clips, desc="RAVDESS"):
            parts = [int(x) for x in clip.stem.split("-")]
            label = FERPLUS.index(RAVDESS_EMOTION[parts[2]])
            cap = cv2.VideoCapture(str(clip))
            k = 0
            while True:
                ok, bgr = cap.read()
                if not ok:
                    break
                if k % RAVDESS_STEP == 0:
                    found = crop_face(lm, cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
                    crops.append(found[0] if found else np.zeros((CROP, CROP, 3), np.uint8))
                    marks.append(found[1] if found else np.zeros((478, 2), np.float32))
                    detected.append(found is not None)
                    labels.append(label)
                    meta["clip"].append(clip.stem)
                    meta["actor"].append(parts[6])
                    meta["frame"].append(k)
                k += 1
            cap.release()
    return _save("ravdess", crops, marks, detected, labels, meta)


def load(name: str) -> dict:
    path = PROCESSED / f"compare_{name}.npz"
    if not path.exists():
        {"kdef": build_kdef, "ravdess": build_ravdess}[name]()
    with np.load(path) as data:
        return {k: data[k] for k in data.files}


if __name__ == "__main__":
    for name in ("kdef", "ravdess"):
        d = load(name)
        print(name, len(d["labels"]), "samples, face found in", int(d["detected"].sum()))
