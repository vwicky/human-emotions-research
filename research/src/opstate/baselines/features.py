"""Hand-crafted appearance features: histograms of oriented gradients and local binary patterns."""

from __future__ import annotations

import numpy as np
from skimage.feature import hog, local_binary_pattern

LBP_POINTS = 8
LBP_RADIUS = 1
LBP_BINS = 59  # uniform patterns of 8 points plus one bin for the rest
LBP_GRID = 6


def hog_features(images: np.ndarray) -> np.ndarray:
    """HOG descriptor of each 48x48 image: 9 orientations, 8x8 cells, 2x2 blocks (900 values)."""
    return np.stack(
        [
            hog(
                image,
                orientations=9,
                pixels_per_cell=(8, 8),
                cells_per_block=(2, 2),
                block_norm="L2-Hys",
            )
            for image in images
        ]
    ).astype(np.float32)


def lbp_features(images: np.ndarray) -> np.ndarray:
    """Uniform LBP histograms over a 6x6 grid of cells, as in Shan et al. (2009)."""
    features = np.empty((len(images), LBP_GRID * LBP_GRID * LBP_BINS), dtype=np.float32)
    for row, image in enumerate(images):
        codes = local_binary_pattern(image, LBP_POINTS, LBP_RADIUS, method="nri_uniform")
        cells = [
            np.bincount(cell.astype(np.int64).ravel(), minlength=LBP_BINS)[:LBP_BINS]
            for band in np.array_split(codes, LBP_GRID, axis=0)
            for cell in np.array_split(band, LBP_GRID, axis=1)
        ]
        histogram = np.concatenate(cells).astype(np.float32)
        features[row] = histogram / max(histogram.sum(), 1.0)
    return features
