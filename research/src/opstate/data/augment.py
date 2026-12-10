"""Batch augmentation on the training device: affine, flip, photometric jitter, erasing."""

from __future__ import annotations

import math
from dataclasses import dataclass

import torch
import torch.nn.functional as F


@dataclass(frozen=True)
class AugmentConfig:
    rotation_deg: float = 12.0
    scale: float = 0.15
    shift: float = 0.08
    jitter: float = 0.2
    erase_probability: float = 0.25
    erase_area: tuple[float, float] = (0.02, 0.2)


def augment(images: torch.Tensor, config: AugmentConfig = AugmentConfig()) -> torch.Tensor:
    """Apply random transformations to a batch of images in the range 0..1, shape [n, 1, h, w]."""
    n, _, height, width = images.shape
    device = images.device

    def uniform(low: float, high: float) -> torch.Tensor:
        return torch.empty(n, device=device).uniform_(low, high)

    # Random affine transform with a horizontal flip folded into the matrix.
    angle = uniform(-config.rotation_deg, config.rotation_deg) * math.pi / 180
    zoom = uniform(1 - config.scale, 1 + config.scale)
    flip = torch.where(torch.rand(n, device=device) < 0.5, -1.0, 1.0)
    theta = torch.zeros(n, 2, 3, device=device)
    theta[:, 0, 0] = torch.cos(angle) / zoom * flip
    theta[:, 0, 1] = -torch.sin(angle) / zoom
    theta[:, 1, 0] = torch.sin(angle) / zoom * flip
    theta[:, 1, 1] = torch.cos(angle) / zoom
    theta[:, :, 2] = torch.stack([uniform(-1, 1), uniform(-1, 1)], dim=1) * 2 * config.shift
    grid = F.affine_grid(theta, list(images.shape), align_corners=False)
    out = F.grid_sample(images, grid, mode="bilinear", padding_mode="border", align_corners=False)

    # Brightness and contrast.
    gain = uniform(1 - config.jitter, 1 + config.jitter).view(n, 1, 1, 1)
    bias = uniform(-config.jitter, config.jitter).view(n, 1, 1, 1) * 0.5
    mean = out.mean(dim=(2, 3), keepdim=True)
    out = ((out - mean) * gain + mean + bias).clamp_(0, 1)

    # Random erasing: a rectangle filled with noise on a part of the batch.
    area = uniform(*config.erase_area) * height * width
    aspect = torch.exp(uniform(math.log(0.5), math.log(2.0)))
    box_h = torch.sqrt(area * aspect).clamp(2, height).long()
    box_w = torch.sqrt(area / aspect).clamp(2, width).long()
    top = (torch.rand(n, device=device) * (height - box_h + 1)).long()
    left = (torch.rand(n, device=device) * (width - box_w + 1)).long()
    rows = torch.arange(height, device=device).view(1, height, 1)
    cols = torch.arange(width, device=device).view(1, 1, width)
    inside = (
        (rows >= top.view(n, 1, 1))
        & (rows < (top + box_h).view(n, 1, 1))
        & (cols >= left.view(n, 1, 1))
        & (cols < (left + box_w).view(n, 1, 1))
    )
    chosen = (torch.rand(n, device=device) < config.erase_probability).view(n, 1, 1)
    mask = (inside & chosen).unsqueeze(1)
    return torch.where(mask, torch.rand_like(out), out)
