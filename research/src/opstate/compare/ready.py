"""The four ready expression models behind one interface, on ONNX Runtime.

Every model takes face crops (uint8, grey [n, h, w] or RGB [n, h, w, 3], any square size) and
returns probabilities in the FER+ class order (neutral, happiness, surprise, sadness, anger,
disgust, fear, contempt). Models trained on FER2013 have no contempt class: its column is 0.
Each model gets the input its authors used (size, grey or colour, scaling).
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
import onnxruntime as ort

from opstate.compare.convert import ONNX_DIR

FERPLUS = ("neutral", "happiness", "surprise", "sadness", "anger", "disgust", "fear", "contempt")
_INDEX = {
    "neutral": 0, "happy": 1, "happiness": 1, "surprise": 2, "sad": 3, "sadness": 3,
    "angry": 4, "anger": 4, "disgust": 5, "fear": 6, "contempt": 7,
}
FER2013_ORDER = ("angry", "disgust", "fear", "happy", "sad", "surprise", "neutral")
VIT_ORDER = ("angry", "disgust", "fear", "happy", "neutral", "sad", "surprise")


def _resize(images: np.ndarray, size: int) -> np.ndarray:
    out = []
    for image in images:
        interp = cv2.INTER_AREA if image.shape[0] > size else cv2.INTER_LINEAR
        out.append(cv2.resize(image, (size, size), interpolation=interp))
    return np.stack(out)


def _grey(images: np.ndarray) -> np.ndarray:
    return images if images.ndim == 3 else np.stack([cv2.cvtColor(i, cv2.COLOR_RGB2GRAY) for i in images])


def _rgb(images: np.ndarray) -> np.ndarray:
    return images if images.ndim == 4 else np.repeat(images[..., None], 3, axis=3)


@dataclass
class ReadyModel:
    name: str
    file: str
    size: int
    colour: bool
    classes: tuple
    scale: str            # raw (0..255), unit (0..1), signed (-1..1)
    softmax: bool         # the output is scores, not probabilities
    authors: str
    trained_on: str

    def __post_init__(self) -> None:
        self.path = ONNX_DIR / self.file
        self._sessions: dict[int, ort.InferenceSession] = {}
        self.columns = [_INDEX[c] for c in self.classes]

    @property
    def n_classes(self) -> int:
        return len(self.classes)

    def session(self, threads: int = 0) -> ort.InferenceSession:
        if threads not in self._sessions:
            options = ort.SessionOptions()
            if threads:
                options.intra_op_num_threads = threads
                options.inter_op_num_threads = 1
            self._sessions[threads] = ort.InferenceSession(str(self.path), options,
                                                           providers=["CPUExecutionProvider"])
        return self._sessions[threads]

    def prepare(self, images: np.ndarray) -> np.ndarray:
        x = _resize(_rgb(images) if self.colour else _grey(images), self.size).astype(np.float32)
        if self.scale == "unit":
            x /= 255.0
        elif self.scale == "signed":
            x = x / 127.5 - 1.0
        return x.transpose(0, 3, 1, 2) if self.colour else x[:, None]

    def predict(self, images: np.ndarray, batch: int = 64, threads: int = 0) -> np.ndarray:
        """Probabilities in FER+ order, [n, 8]."""
        sess = self.session(threads)
        name = sess.get_inputs()[0].name
        out = np.zeros((len(images), len(FERPLUS)), dtype=np.float32)
        for start in range(0, len(images), batch):
            x = self.prepare(images[start:start + batch])
            if self.name == "ferplus_vgg13":              # the Model Zoo graph has a fixed batch of 1
                y = np.concatenate([sess.run(None, {name: x[k:k + 1]})[0] for k in range(len(x))])
            else:
                y = sess.run(None, {name: x})[0]
            if self.softmax:
                y = np.exp(y - y.max(axis=1, keepdims=True))
                y /= y.sum(axis=1, keepdims=True)
            out[start:start + len(y), self.columns] = y
        return out


MODELS = {
    "ferplus_vgg13": ReadyModel("ferplus_vgg13", "ferplus_vgg13.onnx", 64, False, FERPLUS, "raw", True,
                                "Microsoft Research (Barsoum et al. 2016), ONNX Model Zoo", "FER+"),
    "deepface": ReadyModel("deepface", "deepface.onnx", 48, False, FER2013_ORDER, "unit", False,
                           "S. Serengil, DeepFace", "FER2013"),
    "mini_xception": ReadyModel("mini_xception", "mini_xception.onnx", 64, False, FER2013_ORDER, "signed", False,
                                "Arriaga, Valdenegro-Toro, Ploeger 2017", "FER2013"),
    "vit": ReadyModel("vit", "vit.onnx", 224, True, VIT_ORDER, "signed", False,
                      "trpakov/vit-face-expression (Hugging Face)", "FER2013"),
}
