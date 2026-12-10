"""Expression models and their registry."""

from __future__ import annotations

from collections.abc import Callable

from torch import nn

from opstate.models.mini_xception import MiniXception
from opstate.models.resnet_lite import ResNetLite
from opstate.models.vgg13 import Vgg13

MODELS: dict[str, Callable[[int], nn.Module]] = {
    "resnet_lite_16": lambda classes: ResNetLite(classes, width=16),
    "resnet_lite_32": lambda classes: ResNetLite(classes, width=32),
    "resnet_lite_48": lambda classes: ResNetLite(classes, width=48),
    "vgg13": Vgg13,
    "mini_xception": MiniXception,
}


def create_model(name: str, num_classes: int = 8) -> nn.Module:
    """Build a model by its registry name."""
    if name not in MODELS:
        raise KeyError(f"unknown model '{name}', choose from {sorted(MODELS)}")
    return MODELS[name](num_classes)


def count_parameters(model: nn.Module) -> int:
    """Number of trainable parameters."""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
