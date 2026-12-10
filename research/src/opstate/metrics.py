"""Classification metrics shared by the neural models and the classical baselines."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support


@dataclass(frozen=True)
class ClassificationReport:
    accuracy: float
    macro_f1: float
    per_class_precision: list[float]
    per_class_recall: list[float]
    per_class_f1: list[float]
    support: list[int]
    confusion: list[list[int]]

    def to_dict(self) -> dict:
        return asdict(self)


def classification_report(
    labels: np.ndarray, predictions: np.ndarray, num_classes: int
) -> ClassificationReport:
    """Accuracy, macro-averaged F1, per-class scores and the confusion matrix."""
    classes = list(range(num_classes))
    precision, recall, f1, support = precision_recall_fscore_support(
        labels, predictions, labels=classes, zero_division=0
    )
    return ClassificationReport(
        accuracy=float((labels == predictions).mean()),
        macro_f1=float(f1.mean()),
        per_class_precision=precision.round(4).tolist(),
        per_class_recall=recall.round(4).tolist(),
        per_class_f1=f1.round(4).tolist(),
        support=support.tolist(),
        confusion=confusion_matrix(labels, predictions, labels=classes).tolist(),
    )
