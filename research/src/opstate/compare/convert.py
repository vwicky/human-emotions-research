"""Convert the ready expression models to ONNX, without TensorFlow.

- DeepFace facial expression model (S. Serengil, MIT): the weight file holds weights only; the
  network is rebuilt from DeepFace's published Keras definition.
- mini-Xception (O. Arriaga et al., face_classification, MIT): rebuilt from the layer graph
  stored in the HDF5 file.
- ViT fine-tune trpakov/vit-face-expression (Apache-2.0): exported with transformers.
- FER+ VGG13 (ONNX Model Zoo, MIT) is already ONNX and is copied as it is.

Keras weights are read with h5py and mapped to PyTorch layers; Keras "same" pooling pads only at
the end of each axis, which is reproduced exactly. The converted models are checked by their
accuracy (a mapping error gives chance level).
"""

from __future__ import annotations

import json
import shutil

import h5py
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from opstate.paths import DATA, ensure

READY = DATA / "models" / "ready"
ONNX_DIR = DATA / "models" / "onnx"


def _keras_conv(weight: np.ndarray) -> torch.Tensor:
    return torch.from_numpy(np.ascontiguousarray(weight.transpose(3, 2, 0, 1)))


# ---------------------------------------------------------------- DeepFace

class DeepFaceExpression(nn.Module):
    """DeepFace's emotion CNN: 48x48 grey input scaled to 0..1, 7 FER2013 classes, softmax."""

    def __init__(self) -> None:
        super().__init__()
        self.c1 = nn.Conv2d(1, 64, 5)
        self.c2 = nn.Conv2d(64, 64, 3)
        self.c3 = nn.Conv2d(64, 64, 3)
        self.c4 = nn.Conv2d(64, 128, 3)
        self.c5 = nn.Conv2d(128, 128, 3)
        self.d1 = nn.Linear(128, 1024)
        self.d2 = nn.Linear(1024, 1024)
        self.d3 = nn.Linear(1024, 7)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = F.max_pool2d(F.relu(self.c1(x)), 5, 2)
        x = F.avg_pool2d(F.relu(self.c3(F.relu(self.c2(x)))), 3, 2)
        x = F.avg_pool2d(F.relu(self.c5(F.relu(self.c4(x)))), 3, 2)
        x = torch.flatten(x.permute(0, 2, 3, 1), 1)            # Keras flattens channels last
        x = F.relu(self.d2(F.relu(self.d1(x))))
        return F.softmax(self.d3(x), dim=1)


def build_deepface() -> nn.Module:
    model = DeepFaceExpression().eval()
    with h5py.File(READY / "deepface_facial_expression.h5", "r") as f:
        for k, layer in enumerate([model.c1, model.c2, model.c3, model.c4, model.c5], start=1):
            group = f[f"conv2d_{k}"][f"conv2d_{k}"]
            layer.weight.data = _keras_conv(group["kernel:0"][()])
            layer.bias.data = torch.from_numpy(group["bias:0"][()])
        for k, layer in enumerate([model.d1, model.d2, model.d3], start=1):
            group = f[f"dense_{k}"][f"dense_{k}"]
            layer.weight.data = torch.from_numpy(np.ascontiguousarray(group["kernel:0"][()].T))
            layer.bias.data = torch.from_numpy(group["bias:0"][()])
    return model


# ---------------------------------------------------------------- mini-Xception (graph from the file)

class KerasGraph(nn.Module):
    """Runs a Keras functional graph of the layer types used by mini-Xception."""

    def __init__(self, path) -> None:
        super().__init__()
        with h5py.File(path, "r") as f:
            config = json.loads(f.attrs["model_config"])
            weights = f["model_weights"]
            self.layers = config["config"]["layers"]
            self.output_name = config["config"]["output_layers"][0][0]
            self.params = nn.ParameterDict()
            for layer in self.layers:
                name = layer["config"]["name"]
                if name not in weights:
                    continue
                group = weights[name]
                for key in group.attrs.get("weight_names", []):
                    key = key.decode() if isinstance(key, bytes) else key
                    short = key.split("/")[-1].split(":")[0]
                    value = group[key][()]
                    if short in ("kernel", "pointwise_kernel"):      # (kh, kw, in, out) -> (out, in, kh, kw)
                        value = value.transpose(3, 2, 0, 1)
                    elif short == "depthwise_kernel":                 # (kh, kw, in, 1) -> (in, 1, kh, kw)
                        value = value.transpose(2, 3, 0, 1)
                    self.params[f"{name}__{short}"] = nn.Parameter(
                        torch.from_numpy(np.ascontiguousarray(value)), requires_grad=False)
        self.input_shape = self.layers[0]["config"]["batch_input_shape"]   # [None, h, w, c]

    def _p(self, name: str, key: str) -> torch.Tensor:
        return self.params[f"{name}__{key}"]

    @staticmethod
    def _same_pad(x: torch.Tensor, kernel: int, stride: int, value: float = 0.0) -> torch.Tensor:
        """TensorFlow 'same' padding: the extra pixel goes to the end of the axis."""
        pads = []
        for size in (x.shape[3], x.shape[2]):
            out = -(-size // stride)
            total = max((out - 1) * stride + kernel - size, 0)
            pads += [total // 2, total - total // 2]
        return F.pad(x, pads, value=value)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        values = {self.layers[0]["config"]["name"]: x}
        for layer in self.layers[1:]:
            kind, cfg = layer["class_name"], layer["config"]
            name = cfg["name"]
            inputs = [values[node[0]] for node in layer["inbound_nodes"][0]]
            x = inputs[0]
            if kind == "Conv2D":
                k, s = cfg["kernel_size"][0], cfg["strides"][0]
                if cfg["padding"] == "same":
                    x = self._same_pad(x, k, s)
                bias = self._p(name, "bias") if cfg["use_bias"] else None
                x = F.conv2d(x, self._p(name, "kernel"), bias, stride=s)
            elif kind == "SeparableConv2D":
                k = cfg["kernel_size"][0]
                if cfg["padding"] == "same":
                    x = self._same_pad(x, k, 1)
                x = F.conv2d(x, self._p(name, "depthwise_kernel"), groups=x.shape[1])
                x = F.conv2d(x, self._p(name, "pointwise_kernel"))
            elif kind == "BatchNormalization":
                x = F.batch_norm(x, self._p(name, "moving_mean"), self._p(name, "moving_variance"),
                                 self._p(name, "gamma"), self._p(name, "beta"), False, 0.0, cfg["epsilon"])
            elif kind == "Activation":
                x = {"relu": F.relu, "softmax": lambda t: F.softmax(t, dim=1)}[cfg["activation"]](x)
            elif kind == "MaxPooling2D":
                k, s = cfg["pool_size"][0], cfg["strides"][0]
                if cfg["padding"] == "same":
                    x = self._same_pad(x, k, s, value=float("-inf"))
                x = F.max_pool2d(x, k, s)
            elif kind == "Add":
                x = inputs[0] + inputs[1]
            elif kind == "GlobalAveragePooling2D":
                x = x.mean(dim=(2, 3))
            else:
                raise NotImplementedError(kind)
            values[name] = x
        return values[self.output_name]


def build_mini_xception() -> nn.Module:
    return KerasGraph(READY / "fer2013_mini_XCEPTION.102-0.66.hdf5").eval()


# ---------------------------------------------------------------- export

def _export(model: nn.Module, example: torch.Tensor, name: str) -> None:
    path = ensure(ONNX_DIR) / f"{name}.onnx"
    torch.onnx.export(model, (example,), str(path), input_names=["input"], output_names=["output"],
                      dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}}, external_data=False)
    print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB")


class _ViTProbabilities(nn.Module):
    def __init__(self, vit: nn.Module) -> None:
        super().__init__()
        self.vit = vit

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.softmax(self.vit(pixel_values=x).logits, dim=1)


def main() -> None:
    ensure(ONNX_DIR)
    shutil.copy(READY / "emotion-ferplus-8.onnx", ONNX_DIR / "ferplus_vgg13.onnx")
    print("ferplus_vgg13.onnx: copied")
    with torch.no_grad():
        _export(build_deepface(), torch.zeros(1, 1, 48, 48), "deepface")
        mini = build_mini_xception()
        _, h, w, c = mini.input_shape
        _export(mini, torch.zeros(1, c, h, w), "mini_xception")
        from transformers import ViTForImageClassification

        vit = ViTForImageClassification.from_pretrained(READY / "vit").eval()
        _export(_ViTProbabilities(vit), torch.zeros(1, 3, 224, 224), "vit")


if __name__ == "__main__":
    main()
