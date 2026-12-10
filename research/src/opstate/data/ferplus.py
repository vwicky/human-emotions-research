"""FER+ dataset: FER2013 images with the crowd-sourced labels of Barsoum et al. (2016).

Each image has the votes of 10 taggers over 8 emotions plus "unknown" and "not a face".
The label processing follows the reference implementation of the FER+ authors:
single votes are treated as outliers and removed, then the target is built either as
a one-hot majority label or as the full vote distribution.
"""

from __future__ import annotations

import glob
import io
from dataclasses import dataclass

import numpy as np
import pandas as pd
from PIL import Image

from opstate.paths import PROCESSED, RAW, ensure

EMOTIONS = (
    "neutral",
    "happiness",
    "surprise",
    "sadness",
    "anger",
    "disgust",
    "fear",
    "contempt",
)
VOTE_COLUMNS = (*EMOTIONS, "unknown", "NF")
NUM_CLASSES = len(EMOTIONS)

SPLITS = {"train": "Training", "val": "PublicTest", "test": "PrivateTest"}
_MIRROR_FILES = {"train": "train", "val": "publicTest", "test": "privateTest"}

LABELS_CSV = RAW / "fer2013new.csv"
PIXELS_DIR = RAW / "fer2013_mirror"
CACHE = PROCESSED / "ferplus.npz"


@dataclass(frozen=True)
class FerPlusSplit:
    """One split of FER+ after label processing."""

    images: np.ndarray  # uint8, [n, 48, 48]
    targets: np.ndarray  # float32, [n, 8], rows sum to 1
    labels: np.ndarray  # int64, [n], index of the strongest emotion

    def __len__(self) -> int:
        return len(self.labels)


def build_cache() -> None:
    """Decode the images once and store them with the raw votes in a single file."""
    votes = pd.read_csv(LABELS_CSV)
    arrays: dict[str, np.ndarray] = {}
    for split, usage in SPLITS.items():
        pattern = str(PIXELS_DIR / f"{_MIRROR_FILES[split]}-*.parquet")
        frame = pd.read_parquet(glob.glob(pattern)[0])
        rows = votes[votes["Usage"] == usage]
        if len(frame) != len(rows):
            raise ValueError(f"{split}: {len(frame)} images but {len(rows)} label rows")
        images = np.stack(
            [np.asarray(Image.open(io.BytesIO(cell["bytes"])).convert("L")) for cell in frame["image"]]
        )
        arrays[f"{split}_images"] = images.astype(np.uint8)
        arrays[f"{split}_votes"] = rows[list(VOTE_COLUMNS)].to_numpy(dtype=np.float32)
    ensure(PROCESSED)
    np.savez_compressed(CACHE, **arrays)


def process_votes(votes: np.ndarray, mode: str) -> tuple[np.ndarray, np.ndarray]:
    """Turn raw vote counts into training targets.

    Returns the targets over the 8 emotions and a mask of the samples that are kept.
    A sample is dropped when its strongest category is "unknown" or "not a face",
    and in the majority mode also when no emotion has more than half of the votes.
    """
    counts = np.where(votes > 1.0, votes, 0.0)  # a single vote is an outlier
    total = counts.sum(axis=1, keepdims=True)
    top = counts.argmax(axis=1)
    keep = (total[:, 0] > 0) & (top < NUM_CLASSES)

    if mode == "majority":
        keep &= counts.max(axis=1) > 0.5 * total[:, 0]
        targets = np.eye(NUM_CLASSES, dtype=np.float32)[np.minimum(top, NUM_CLASSES - 1)]
    elif mode == "distribution":
        emotions = counts[:, :NUM_CLASSES]
        targets = emotions / np.maximum(emotions.sum(axis=1, keepdims=True), 1.0)
    else:
        raise ValueError(f"unknown label mode: {mode}")
    return targets.astype(np.float32), keep


def load_split(split: str, mode: str = "distribution") -> FerPlusSplit:
    """Load one split with targets built in the given label mode."""
    if not CACHE.exists():
        build_cache()
    with np.load(CACHE) as cache:
        images = cache[f"{split}_images"]
        votes = cache[f"{split}_votes"]
    targets, keep = process_votes(votes, mode)
    return FerPlusSplit(images[keep], targets[keep], targets[keep].argmax(axis=1))


def load_eval_split(split: str) -> FerPlusSplit:
    """Evaluation set shared by all models: samples with a strict majority emotion."""
    return load_split(split, mode="majority")
