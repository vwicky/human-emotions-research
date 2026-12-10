"""Local comparison of expression recognisers on the same test sets (decision 9, notes/05).

    python -m opstate.compare.evaluate ready       # the four ready models
    python -m opstate.compare.evaluate classical   # 4 feature families x linear and RBF SVM
    python -m opstate.compare.evaluate latency     # time per face on this computer
    python -m opstate.compare.evaluate report      # results/compare/summary.md

Protocol (notes/05, section 7):
- FER+ test: FER2013 private test split with FER+ majority labels. Main score over 7 classes
  (contempt images left out, argmax over the 7 shared classes), so 7- and 8-class methods are
  scored alike; 8-class methods are also scored over all 8 classes.
- KDEF front and half profiles; RAVDESS clips decided by the mean score over frames at 5 per
  second. A face the tracker misses counts as an error.
- Accuracy, macro-F1 over the 7 classes, coverage (face found), expected calibration error for
  methods that give probabilities.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
from sklearn.metrics import f1_score

from opstate.compare import classical, faces
from opstate.compare.ready import FERPLUS, MODELS
from opstate.data.ferplus import load_eval_split
from opstate.paths import RESULTS, ensure

OUT = RESULTS / "compare"
SEVEN = list(range(7))


# ---------------------------------------------------------------- metrics

def _ece(probs: np.ndarray, correct: np.ndarray, bins: int = 15) -> float:
    conf = probs.max(axis=1)
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            total += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return float(total)


def score(scores: np.ndarray, labels: np.ndarray, found: np.ndarray, classes: int = 7,
          probabilistic: bool = False) -> dict:
    """Metrics over the samples whose label is among the first `classes` classes."""
    keep = labels < classes
    s, y, f = scores[keep][:, :classes], labels[keep], found[keep]
    pred = np.where(f, s.argmax(axis=1), -1)
    result = {
        "n": int(len(y)),
        "coverage": float(f.mean()),
        "accuracy": float((pred == y).mean()),
        "accuracy_detected": float((pred[f] == y[f]).mean()) if f.any() else None,
        "macro_f1": float(f1_score(y, pred, labels=list(range(classes)), average="macro", zero_division=0)),
        "confusion": np.array([[int(((y == a) & (pred == b)).sum()) for b in range(classes)]
                               for a in range(classes)]).tolist(),
    }
    if probabilistic and f.any():
        p = s[f] / np.maximum(s[f].sum(axis=1, keepdims=True), 1e-9)
        result["ece"] = _ece(p, p.argmax(axis=1) == y[f])
    return result


def by_clip(scores: np.ndarray, labels: np.ndarray, found: np.ndarray, clips: np.ndarray):
    """Clip-level scores: the mean over the clip's frames with a face."""
    names = sorted(set(clips.tolist()))
    out = np.zeros((len(names), scores.shape[1]), dtype=np.float32)
    lab, ok = np.zeros(len(names), dtype=np.int64), np.zeros(len(names), dtype=bool)
    for k, name in enumerate(names):
        m = clips == name
        lab[k] = labels[m][0]
        if (m & found).any():
            out[k] = scores[m & found].mean(axis=0)
            ok[k] = True
    return out, lab, ok


def evaluate_all(scores_by_set: dict, probabilistic: bool, eight: bool) -> dict:
    fer, kdef, rav = scores_by_set["fer"], scores_by_set["kdef"], scores_by_set["ravdess"]
    tests = _tests()
    res = {"fer": score(fer, tests["fer"]["labels"], fer_found(scores_by_set), 7, probabilistic)}
    if eight:
        res["fer_8class"] = score(fer, tests["fer"]["labels"], fer_found(scores_by_set), 8, probabilistic)
    k = tests["kdef"]
    kf = scores_by_set["kdef_found"]
    res["kdef"] = score(kdef, k["labels"], kf, 7, probabilistic)
    for angle in ("front", "half"):
        m = k["angle"] == angle
        res[f"kdef_{angle}"] = score(kdef[m], k["labels"][m], kf[m], 7, probabilistic)
    r = tests["ravdess"]
    rf = scores_by_set["ravdess_found"]
    res["ravdess_frame"] = score(rav, r["labels"], rf, 7, probabilistic)
    cs, cl, cf = by_clip(rav, r["labels"], rf, r["clip"])
    res["ravdess_clip"] = score(cs, cl, cf, 7, probabilistic)
    return res


def fer_found(scores_by_set: dict) -> np.ndarray:
    return scores_by_set.get("fer_found", np.ones(len(scores_by_set["fer"]), dtype=bool))


_TESTS = {}


def _tests() -> dict:
    if not _TESTS:
        fer = load_eval_split("test")
        _TESTS["fer"] = {"images": fer.images, "labels": fer.labels}
        _TESTS["kdef"] = faces.load("kdef")
        _TESTS["ravdess"] = faces.load("ravdess")
    return _TESTS


def _save(name: str, record: dict, scores_by_set: dict) -> None:
    ensure(OUT / "scores")
    np.savez_compressed(OUT / "scores" / f"{name}.npz", **scores_by_set)
    (OUT / f"{name}.json").write_text(json.dumps(record, indent=1))
    r = record["results"]
    print(f"{name:22s} FER+ {r['fer']['accuracy']:.3f}  KDEF {r['kdef']['accuracy']:.3f} "
          f"(front {r['kdef_front']['accuracy']:.3f}, half {r['kdef_half']['accuracy']:.3f})  "
          f"RAVDESS clip {r['ravdess_clip']['accuracy']:.3f}", flush=True)


# ---------------------------------------------------------------- stages

def run_ready() -> None:
    t = _tests()
    for name, model in MODELS.items():
        start = time.time()
        k, r = t["kdef"], t["ravdess"]
        sets = {
            "fer": model.predict(t["fer"]["images"]),
            "kdef": np.where(k["detected"][:, None], model.predict(k["crops"]), 0),
            "kdef_found": k["detected"].astype(bool),
            "ravdess": model.predict(r["crops"]),
            "ravdess_found": r["detected"].astype(bool),
        }
        record = {"method": name, "kind": "ready", "authors": model.authors, "trained_on": model.trained_on,
                  "classes": model.n_classes, "size_bytes": model.path.stat().st_size,
                  "inference_seconds": round(time.time() - start, 1),
                  "results": evaluate_all(sets, probabilistic=True, eight=model.n_classes == 8)}
        _save(name, record, sets)


def run_classical(families=classical.FAMILIES, kernels=("linear", "rbf")) -> None:
    t = _tests()
    train, y_train = classical.fer_sample("train")
    val, y_val = classical.fer_sample("val")
    test, _ = classical.fer_sample("test")
    kdef, rav = classical.crop_sample(t["kdef"]), classical.crop_sample(t["ravdess"])
    for family in families:
        start = time.time()
        x = {n: classical.features(family, s) for n, s in
             (("train", train), ("val", val), ("test", test), ("kdef", kdef), ("ravdess", rav))}
        print(f"{family}: features {x['train'].shape[1]} values, {time.time() - start:.0f} s", flush=True)
        geometric = family == "geometry"
        masks = {n: (s.detected if geometric else np.ones(len(s.grey48), dtype=bool)) for n, s in
                 (("train", train), ("val", val), ("test", test))}
        for kernel in kernels:
            fitted = classical.load(family, kernel)
            if fitted is None:
                fitted = classical.fit(family, kernel, x["train"], y_train, x["val"], y_val,
                                       masks["train"], masks["val"])
                classical.save(fitted)
            sets = {
                "fer": fitted.scores(x["test"]), "fer_found": masks["test"],
                "kdef": fitted.scores(x["kdef"]),
                "kdef_found": kdef.detected,
                "ravdess": fitted.scores(x["ravdess"]),
                "ravdess_found": rav.detected,
            }
            record = {"method": f"{family}_{kernel}", "kind": "classical", "family": family, "kernel": kernel,
                      "params": fitted.params, "classes": 8, "size_bytes": fitted.size_bytes,
                      "fit_seconds": round(fitted.fit_seconds, 1), "val_accuracy": fitted.val_accuracy,
                      "results": evaluate_all(sets, probabilistic=False, eight=True)}
            _save(f"{family}_{kernel}", record, sets)


def run_latency(repeats: int = 300, warmup: int = 30) -> None:
    """Time per face (batch of one) on this computer: p50 and p95 in ms."""
    t = _tests()
    face = t["kdef"]["crops"][:1]
    out = {}

    def measure(fn):
        for _ in range(warmup):
            fn()
        times = []
        for _ in range(repeats):
            s = time.perf_counter()
            fn()
            times.append((time.perf_counter() - s) * 1000)
        return {"p50_ms": float(np.percentile(times, 50)), "p95_ms": float(np.percentile(times, 95))}

    for name, model in MODELS.items():
        x = model.prepare(face)
        for threads in (1, 4):
            sess = model.session(threads)
            inp = sess.get_inputs()[0].name
            out[f"{name}/{threads}t"] = measure(lambda: sess.run(None, {inp: x}))
            print(name, threads, out[f"{name}/{threads}t"], flush=True)
    sample = classical.crop_sample({"crops": face, "landmarks": t["kdef"]["landmarks"][:1],
                                    "detected": np.ones(1, dtype=bool)})
    for family in classical.FAMILIES:
        for kernel in ("linear", "rbf"):
            fitted = classical.load(family, kernel)
            if fitted is None:
                continue
            out[f"{family}_{kernel}/1t"] = measure(lambda: fitted.scores(classical.features(family, sample)))
            print(family, kernel, out[f"{family}_{kernel}/1t"], flush=True)
    from opstate.compare.faces import _landmarker
    import mediapipe as mp
    with _landmarker() as lm:
        image = mp.Image(mp.ImageFormat.SRGB, np.ascontiguousarray(t["kdef"]["crops"][0]))
        out["mediapipe_face_landmarker"] = measure(lambda: lm.detect(image))
    print("mediapipe", out["mediapipe_face_landmarker"])
    (ensure(OUT) / "latency.json").write_text(json.dumps(out, indent=1))


def run_report() -> None:
    records = [json.loads(p.read_text()) for p in sorted(OUT.glob("*.json")) if p.name != "latency.json"]
    latency = json.loads((OUT / "latency.json").read_text()) if (OUT / "latency.json").exists() else {}
    order = {"ready": 0, "classical": 1}
    records.sort(key=lambda r: (order[r["kind"]], -r["results"]["fer"]["accuracy"]))
    lines = ["# Local comparison of expression recognisers", "",
             "Generated by `python -m opstate.compare.evaluate report`. Accuracy over 7 classes; a face the "
             "tracker misses counts as an error. Latency: one face, ONNX Runtime on the CPU (1 thread), "
             "classical methods including their feature extraction; the MediaPipe tracker time is listed "
             "separately.", "",
             "| Method | FER+ acc | FER+ macro-F1 | FER+ ECE | KDEF front | KDEF half | RAVDESS clip | "
             "Size, MB | Latency p50, ms |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in records:
        res = r["results"]
        lat = latency.get(f"{r['method']}/1t", {}).get("p50_ms")
        ece = res["fer"].get("ece")
        lines.append(
            f"| {r['method']} | {res['fer']['accuracy']:.3f} | {res['fer']['macro_f1']:.3f} | "
            f"{'' if ece is None else f'{ece:.3f}'} | {res['kdef_front']['accuracy']:.3f} | "
            f"{res['kdef_half']['accuracy']:.3f} | {res['ravdess_clip']['accuracy']:.3f} | "
            f"{r['size_bytes'] / 1e6:.2f} | {'' if lat is None else f'{lat:.2f}'} |")
    if "mediapipe_face_landmarker" in latency:
        lines += ["", f"MediaPipe Face Landmarker, one 128 px face: "
                      f"{latency['mediapipe_face_landmarker']['p50_ms']:.2f} ms (p50)."]
    lines += ["", "Classes in FER+ order: " + ", ".join(FERPLUS[:7]) + "."]
    (ensure(OUT) / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    {"ready": run_ready, "classical": run_classical, "latency": run_latency, "report": run_report}[sys.argv[1]]()
