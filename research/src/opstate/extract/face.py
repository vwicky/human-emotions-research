"""Per-frame face and body measurements with MediaPipe (decided 10 Dec 2026, notes/05 section 7).

FaceTracker (Face Landmarker in video mode): 478 landmarks, 52 blendshapes, head pose from the
facial transformation matrix, and the mean colour of three skin regions (forehead, both cheeks)
for the pulse. BodyTracker (Pose Landmarker): the 17 upper-body points (head, shoulders, elbows,
wrists, hands are left out).
"""

from __future__ import annotations

import math

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

from opstate.paths import DATA

FACE_MODEL = DATA / "models" / "face_landmarker.task"
POSE_MODEL = DATA / "models" / "pose_landmarker_full.task"

# skin regions for the pulse, as landmark polygons (symmetric cheek pairs)
REGIONS = {
    "forehead": [109, 10, 338, 337, 9, 108],
    "cheek_r": [117, 118, 101, 36, 205, 187, 147, 123],
    "cheek_l": [346, 347, 330, 266, 425, 411, 376, 352],
}
UPPER_BODY = list(range(17))        # nose, eyes, ears, mouth, shoulders, elbows, wrists, hands
CROP = 128
MARGIN = 1.2


def head_pose(matrix: np.ndarray) -> tuple[float, float, float, float, float, float]:
    """Pitch, yaw, roll (degrees) and translation (cm) from MediaPipe's 4x4 face transform."""
    r = matrix[:3, :3]
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.asin(max(-1.0, min(1.0, -r[2, 0]))))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return pitch, yaw, roll, float(matrix[0, 3]), float(matrix[1, 3]), float(matrix[2, 3])


def crop_from_points(rgb: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Square face crop (128 px, colour) around landmark pixels; the same framing as the comparison."""
    h, w = rgb.shape[:2]
    (x0, y0), (x1, y1) = pts.min(axis=0), pts.max(axis=0)
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, MARGIN * max(x1 - x0, y1 - y0)
    left, top, size = int(round(cx - side / 2)), int(round(cy - side / 2)), max(int(round(side)), 8)
    pad = max(0, -left, -top, left + size - w, top + size - h)
    padded = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE) if pad else rgb
    face = padded[top + pad:top + pad + size, left + pad:left + pad + size]
    return cv2.resize(face, (CROP, CROP), interpolation=cv2.INTER_AREA)


class FaceTracker:
    def __init__(self) -> None:
        options = vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(FACE_MODEL)),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=True,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.landmarker = vision.FaceLandmarker.create_from_options(options)
        self.blendshape_names: list[str] | None = None
        self._last_ms = -1

    def close(self) -> None:
        self.landmarker.close()

    def process(self, rgb: np.ndarray, t_ms: int) -> dict | None:
        """Measurements of one frame, or None when no face is found."""
        t_ms = max(t_ms, self._last_ms + 1)          # the tracker needs strictly increasing times
        self._last_ms = t_ms
        result = self.landmarker.detect_for_video(mp.Image(mp.ImageFormat.SRGB, rgb), t_ms)
        if not result.face_landmarks:
            return None
        h, w = rgb.shape[:2]
        marks = result.face_landmarks[0]
        mesh = np.array([(p.x, p.y, p.z) for p in marks], dtype=np.float32)
        pixels = mesh[:, :2] * np.array([w, h], dtype=np.float32)
        if self.blendshape_names is None:
            self.blendshape_names = [c.category_name for c in result.face_blendshapes[0]]
        out = {
            "mesh": mesh,
            "pixels": pixels,
            "blendshapes": np.array([c.score for c in result.face_blendshapes[0]], dtype=np.float32),
            "pose": head_pose(np.array(result.facial_transformation_matrixes[0])),
        }
        for name, polygon in REGIONS.items():
            mask = np.zeros((h, w), np.uint8)
            cv2.fillPoly(mask, [pixels[polygon].astype(np.int32)], 255)
            r, g, b, _ = cv2.mean(rgb, mask=mask)
            out[name] = (r, g, b, int(cv2.countNonZero(mask)))
        return out


class BodyTracker:
    def __init__(self) -> None:
        options = vision.PoseLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(POSE_MODEL)),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1,
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)
        self._last_ms = -1

    def close(self) -> None:
        self.landmarker.close()

    def process(self, rgb: np.ndarray, t_ms: int) -> np.ndarray | None:
        """[17, 4]: x, y (0..1 of the image), z, visibility of the upper-body points, or None."""
        t_ms = max(t_ms, self._last_ms + 1)
        self._last_ms = t_ms
        result = self.landmarker.detect_for_video(mp.Image(mp.ImageFormat.SRGB, rgb), t_ms)
        if not result.pose_landmarks:
            return None
        pts = result.pose_landmarks[0]
        return np.array([(pts[k].x, pts[k].y, pts[k].z, pts[k].visibility) for k in UPPER_BODY], dtype=np.float32)
