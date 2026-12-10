"""Geometric features from MediaPipe Face Landmarker: landmark shape and blendshape scores."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from tqdm import tqdm

from opstate.paths import DATA, PROCESSED, ensure

MODEL_PATH = DATA / "models" / "face_landmarker.task"
UPSCALE = 256  # FER2013 faces are 48x48, the detector needs a larger image
LEFT_EYE_OUTER, RIGHT_EYE_OUTER = 33, 263


@dataclass(frozen=True)
class FaceGeometry:
    detected: np.ndarray  # bool, [n]
    landmarks: np.ndarray  # float32, [n, 478, 2], zeros where no face was found
    blendshapes: np.ndarray  # float32, [n, 52]


def extract(images: np.ndarray, cache_name: str) -> FaceGeometry:
    """Run the landmarker on every image; the result is cached on disk."""
    cache = ensure(PROCESSED) / f"{cache_name}_geometry.npz"
    if cache.exists():
        with np.load(cache) as stored:
            return FaceGeometry(stored["detected"], stored["landmarks"], stored["blendshapes"])

    options = vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.IMAGE,
        output_face_blendshapes=True,
        min_face_detection_confidence=0.3,
        min_face_presence_confidence=0.3,
    )
    detected = np.zeros(len(images), dtype=bool)
    landmarks = np.zeros((len(images), 478, 2), dtype=np.float32)
    blendshapes = np.zeros((len(images), 52), dtype=np.float32)
    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        for row, image in enumerate(tqdm(images, desc=f"landmarks {cache_name}")):
            large = cv2.resize(image, (UPSCALE, UPSCALE), interpolation=cv2.INTER_CUBIC)
            frame = mp.Image(mp.ImageFormat.SRGB, cv2.cvtColor(large, cv2.COLOR_GRAY2RGB))
            result = landmarker.detect(frame)
            if not result.face_landmarks:
                continue
            detected[row] = True
            landmarks[row] = [(p.x, p.y) for p in result.face_landmarks[0]]
            blendshapes[row] = [c.score for c in result.face_blendshapes[0]]
    np.savez_compressed(cache, detected=detected, landmarks=landmarks, blendshapes=blendshapes)
    return FaceGeometry(detected, landmarks, blendshapes)


def normalised_shape(landmarks: np.ndarray) -> np.ndarray:
    """Remove translation, in-plane rotation and scale; return flattened coordinates."""
    centred = landmarks - landmarks.mean(axis=1, keepdims=True)
    eye_axis = centred[:, RIGHT_EYE_OUTER] - centred[:, LEFT_EYE_OUTER]
    distance = np.linalg.norm(eye_axis, axis=1)
    distance[distance == 0] = 1.0
    cos, sin = eye_axis[:, 0] / distance, eye_axis[:, 1] / distance
    rotation = np.stack([np.stack([cos, sin], axis=1), np.stack([-sin, cos], axis=1)], axis=1)
    aligned = np.einsum("nij,nkj->nki", rotation, centred) / distance[:, None, None]
    return aligned.reshape(len(landmarks), -1).astype(np.float32)
