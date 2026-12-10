"""Classical expression recognition: four feature families, each with a linear and an RBF SVM.

Feature families (decision A1, notes/05): gradient (HOG), texture (LBP), geometric (MediaPipe
landmarks aligned for position, in-plane rotation and scale) and holistic (PCA + LDA on pixels).
Every family is trained on its own, on the FER+ training split with majority labels (8 classes),
tuned on the public test split, and scored with the same protocol as the ready models.

The linear SVM is tuned on the full training set. The RBF SVM is tuned on a stratified subsample
of 8 000 images (fitting it on 28 000 images for every grid point would take hours) and then
fitted once on the full training set with the chosen settings.
"""

from __future__ import annotations

import pickle
import time
from dataclasses import dataclass

import cv2
import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, LinearSVC

from opstate.baselines.features import hog_features, lbp_features
from opstate.baselines.landmarks import extract as fer_landmarks
from opstate.baselines.landmarks import normalised_shape
from opstate.data.ferplus import load_eval_split
from opstate.paths import PROCESSED, ensure

FAMILIES = ("hog", "lbp", "geometry", "pca_lda")
TUNE_SUBSAMPLE = 8000
LINEAR_C = (0.01, 0.1, 1.0)
RBF_C = (1.0, 10.0)


@dataclass
class Sample:
    """Face images of one set in the classical input formats."""
    grey48: np.ndarray                      # uint8 [n, 48, 48]
    shape: np.ndarray                       # float32 [n, 956], aligned landmarks
    detected: np.ndarray                    # bool [n], landmarks found


def _grey48(crops: np.ndarray) -> np.ndarray:
    out = []
    for c in crops:
        g = cv2.cvtColor(c, cv2.COLOR_RGB2GRAY) if c.ndim == 3 else c
        out.append(cv2.resize(g, (48, 48), interpolation=cv2.INTER_AREA))
    return np.stack(out)


def fer_sample(split: str) -> tuple[Sample, np.ndarray]:
    data = load_eval_split(split)
    geo = fer_landmarks(data.images, f"ferplus_{split}_majority")
    return Sample(data.images, normalised_shape(geo.landmarks), geo.detected), data.labels


def crop_sample(d: dict) -> Sample:
    return Sample(_grey48(d["crops"]), normalised_shape(d["landmarks"]), d["detected"].astype(bool))


def features(family: str, s: Sample) -> np.ndarray:
    if family == "hog":
        return hog_features(s.grey48)
    if family == "lbp":
        return lbp_features(s.grey48)
    if family == "geometry":
        return s.shape
    if family == "pca_lda":
        return s.grey48.reshape(len(s.grey48), -1).astype(np.float32) / 255.0
    raise ValueError(family)


def _front(family: str):
    """Scaling (and the PCA + LDA projection for the holistic family) before the SVM."""
    if family == "pca_lda":
        return [StandardScaler(), PCA(150, whiten=True, random_state=0), LinearDiscriminantAnalysis()]
    return [StandardScaler()]


@dataclass
class Fitted:
    family: str
    kernel: str
    model: object
    params: dict
    fit_seconds: float
    val_accuracy: float

    def scores(self, x: np.ndarray) -> np.ndarray:
        """One-vs-rest decision values, [n, 8]."""
        return self.model.decision_function(x)

    @property
    def size_bytes(self) -> int:
        return len(pickle.dumps(self.model))


def fit(family: str, kernel: str, x_train, y_train, x_val, y_val, train_mask, val_mask) -> Fitted:
    xt, yt = x_train[train_mask], y_train[train_mask]
    xv, yv = x_val[val_mask], y_val[val_mask]
    best = None
    if kernel == "linear":
        grid = [{"C": c} for c in LINEAR_C]
        tune_x, tune_y = xt, yt
    else:
        grid = [{"C": c} for c in RBF_C]
        tune_x, _, tune_y, _ = train_test_split(xt, yt, train_size=min(TUNE_SUBSAMPLE, len(yt) - 1),
                                                stratify=yt, random_state=0)
    for params in grid:
        svm = (LinearSVC(C=params["C"], max_iter=5000, random_state=0) if kernel == "linear"
               else SVC(kernel="rbf", C=params["C"], gamma="scale"))
        model = make_pipeline(*_front(family), svm).fit(tune_x, tune_y)
        acc = float((model.predict(xv) == yv).mean())
        print(f"  {family}/{kernel} {params}: val accuracy {acc:.3f}", flush=True)
        if best is None or acc > best[1]:
            best = (params, acc, model)
    params, acc, model = best
    t = time.time()
    if kernel == "rbf":                                  # final fit on the full training set
        model = make_pipeline(*_front(family), SVC(kernel="rbf", C=params["C"], gamma="scale")).fit(xt, yt)
        acc = float((model.predict(xv) == yv).mean())
    else:
        model = make_pipeline(*_front(family), LinearSVC(C=params["C"], max_iter=5000, random_state=0)).fit(xt, yt)
    seconds = time.time() - t
    print(f"  {family}/{kernel} final {params}: val accuracy {acc:.3f}, fit {seconds:.0f} s", flush=True)
    return Fitted(family, kernel, model, params, seconds, acc)


# The fitted models are stored with pickle in the local, git-ignored data/processed folder and are
# only ever read back from there by this code; no pickle from elsewhere is loaded.
def save(fitted: Fitted) -> None:
    path = ensure(PROCESSED / "classical") / f"{fitted.family}_{fitted.kernel}.pkl"
    path.write_bytes(pickle.dumps(fitted))


def load(family: str, kernel: str) -> Fitted | None:
    path = PROCESSED / "classical" / f"{family}_{kernel}.pkl"
    return pickle.loads(path.read_bytes()) if path.exists() else None
