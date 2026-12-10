"""VGG13 variant of the FER+ paper (Barsoum et al., 2016), used as the reference model."""

from __future__ import annotations

import torch
from torch import nn


def _conv_group(in_channels: int, out_channels: int, count: int) -> list[nn.Module]:
    layers: list[nn.Module] = []
    for index in range(count):
        layers += [
            nn.Conv2d(in_channels if index == 0 else out_channels, out_channels, 3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
        ]
    layers += [nn.MaxPool2d(2), nn.Dropout(0.25)]
    return layers


class Vgg13(nn.Module):
    """Ten convolutions in four groups and two fully connected layers, input 64x64."""

    def __init__(self, num_classes: int = 8) -> None:
        super().__init__()
        self.features = nn.Sequential(
            *_conv_group(1, 64, 2),
            *_conv_group(64, 128, 2),
            *_conv_group(128, 256, 3),
            *_conv_group(256, 256, 3),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256 * 4 * 4, 1024),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(1024, 1024),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(1024, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))
