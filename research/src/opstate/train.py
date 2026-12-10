"""Training of the expression model on FER+."""

from __future__ import annotations

import copy
import csv
import json
import math
import time
from dataclasses import asdict, dataclass

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from opstate.data import ferplus
from opstate.data.augment import augment
from opstate.metrics import ClassificationReport, classification_report
from opstate.models import count_parameters, create_model
from opstate.paths import RUNS, ensure


@dataclass(frozen=True)
class TrainConfig:
    name: str
    model: str = "resnet_lite_32"
    labels: str = "distribution"  # "distribution" (soft targets) or "majority" (one-hot)
    size: int = 64
    epochs: int = 60
    batch_size: int = 128
    learning_rate: float = 2e-3
    weight_decay: float = 0.05
    warmup_epochs: int = 3
    balance: float = 0.5  # 0: natural class frequencies, 1: fully balanced sampling
    ema_decay: float = 0.999
    seed: int = 0


def pick_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def to_tensor(images: np.ndarray, size: int, device: torch.device) -> torch.Tensor:
    """uint8 [n, 48, 48] to float [n, 1, size, size] in the range 0..1."""
    x = torch.from_numpy(images).to(device).float().div_(255).unsqueeze(1)
    if x.shape[-1] != size:
        x = F.interpolate(x, size=(size, size), mode="bilinear", align_corners=False)
    return x


def normalise(x: torch.Tensor) -> torch.Tensor:
    """Map the range 0..1 to -1..1, the input range of every model."""
    return (x - 0.5) / 0.5


def soft_cross_entropy(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    """Cross-entropy against a target distribution."""
    return -(targets * F.log_softmax(logits, dim=1)).sum(dim=1).mean()


@torch.no_grad()
def predict(model: nn.Module, images: torch.Tensor, batch_size: int = 512) -> np.ndarray:
    """Class probabilities for a tensor of images in the range 0..1."""
    model.eval()
    outputs = [
        F.softmax(model(normalise(images[i : i + batch_size])), dim=1).float().cpu()
        for i in range(0, len(images), batch_size)
    ]
    return torch.cat(outputs).numpy()


def evaluate(model: nn.Module, images: torch.Tensor, labels: np.ndarray) -> ClassificationReport:
    probabilities = predict(model, images)
    return classification_report(labels, probabilities.argmax(axis=1), ferplus.NUM_CLASSES)


def sampling_weights(labels: np.ndarray, balance: float) -> torch.Tensor:
    """Per-sample weights: class frequency raised to the power -balance."""
    counts = np.bincount(labels, minlength=ferplus.NUM_CLASSES).astype(np.float64)
    return torch.from_numpy(np.power(counts, -balance)[labels]).float()


def train(config: TrainConfig) -> dict:
    """Train one model and return its validation and test metrics."""
    torch.manual_seed(config.seed)
    np.random.seed(config.seed)
    device = pick_device()
    run_dir = ensure(RUNS / config.name)

    train_split = ferplus.load_split("train", config.labels)
    val_split = ferplus.load_eval_split("val")
    test_split = ferplus.load_eval_split("test")
    train_x = to_tensor(train_split.images, config.size, device)
    train_y = torch.from_numpy(train_split.targets).to(device)
    val_x = to_tensor(val_split.images, config.size, device)
    test_x = to_tensor(test_split.images, config.size, device)

    model = create_model(config.model, ferplus.NUM_CLASSES).to(device)
    ema = copy.deepcopy(model).eval()
    optimiser = torch.optim.AdamW(
        model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay
    )
    steps_per_epoch = len(train_x) // config.batch_size
    total_steps = steps_per_epoch * config.epochs
    warmup_steps = steps_per_epoch * config.warmup_epochs

    def schedule(step: int) -> float:
        if step < warmup_steps:
            return (step + 1) / warmup_steps
        progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
        return 0.5 * (1 + math.cos(math.pi * progress))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimiser, schedule)
    weights = sampling_weights(train_split.labels, config.balance)

    history: list[dict] = []
    best = {"val_accuracy": -1.0, "epoch": -1}
    started = time.perf_counter()
    for epoch in range(config.epochs):
        model.train()
        order = torch.multinomial(weights, steps_per_epoch * config.batch_size, replacement=True)
        running = 0.0
        for step in range(steps_per_epoch):
            index = order[step * config.batch_size : (step + 1) * config.batch_size].to(device)
            batch = normalise(augment(train_x[index]))
            loss = soft_cross_entropy(model(batch), train_y[index])
            optimiser.zero_grad(set_to_none=True)
            loss.backward()
            optimiser.step()
            scheduler.step()
            running += loss.item()
            with torch.no_grad():
                for averaged, current in zip(ema.parameters(), model.parameters(), strict=True):
                    averaged.lerp_(current, 1 - config.ema_decay)
                for averaged, current in zip(ema.buffers(), model.buffers(), strict=True):
                    averaged.copy_(current)

        report = evaluate(ema, val_x, val_split.labels)
        history.append(
            {
                "epoch": epoch + 1,
                "loss": round(running / steps_per_epoch, 4),
                "val_accuracy": round(report.accuracy, 4),
                "val_macro_f1": round(report.macro_f1, 4),
            }
        )
        if report.accuracy > best["val_accuracy"]:
            best = {"val_accuracy": report.accuracy, "epoch": epoch + 1}
            torch.save(ema.state_dict(), run_dir / "best.pt")

    ema.load_state_dict(torch.load(run_dir / "best.pt", map_location=device))
    result = {
        "config": asdict(config),
        "parameters": count_parameters(model),
        "train_samples": len(train_split),
        "best_epoch": best["epoch"],
        "train_minutes": round((time.perf_counter() - started) / 60, 2),
        "val": evaluate(ema, val_x, val_split.labels).to_dict(),
        "test": evaluate(ema, test_x, test_split.labels).to_dict(),
    }
    (run_dir / "metrics.json").write_text(json.dumps(result, indent=2))
    with (run_dir / "history.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)
    return result
