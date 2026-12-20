"""A two-dimensional map (UMAP) of the combined signals: every clean moment as a point, moments before
a hit against the rest.

    python -m opstate.analysis.embedding ../recordings/<user> [more users] [--out DIR]

The points are the samples of the analysis (opstate.analysis.stats): the signals of a moment are their
means over the look-back seconds before it, and the moment is marked as a hit when a hit comes in
the look-ahead seconds after it. Only clean moments with a face recording are used, the same ones
as for the models. The signals are the 30 of the face, the controls and the drone (not the level,
which is a condition and not a signal); gaps are filled with the median and every signal is scaled
to zero mean and unit spread before the map is computed.

UMAP places points that are alike in all signals close together; the axes have no meaning of their
own. The map is a picture, not a test: the numbers that go with it are counted in the space of all
signals, among moments of other flights, because the neighbouring seconds of the same flight are
nearly the same sample.

Writes fig8_umap.png (en and uk), umap_points.csv and umap.json.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.impute import SimpleImputer  # noqa: E402
from sklearn.neighbors import NearestNeighbors  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from opstate.analysis import stats  # noqa: E402
from opstate.analysis.table import CONTROLS, DRONE, user_seconds  # noqa: E402
from opstate.paths import RESULTS  # noqa: E402

SIGNALS = stats.FACE_SIGNALS + CONTROLS + DRONE
NEIGHBOURS = 30         # UMAP: how many neighbours shape the map
MIN_DIST = 0.3
NEAREST = 15            # for the numbers: nearest moments of other flights
WORDS = {
    "en": {"hit": "a hit in the next {a} s ({n})", "rest": "no hit ({n})", "x": "UMAP 1", "y": "UMAP 2",
           "title": "Combined signals of the {b} s before a moment, {s} signals, {m} moments"},
    "uk": {"hit": "зіткнення в наступні {a} с ({n})", "rest": "без зіткнення ({n})", "x": "UMAP 1", "y": "UMAP 2",
           "title": "Сукупні сигнали за {b} с до моменту, {s} сигналів, {m} моментів"},
}


def prepared(seconds: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, list[str]]:
    """The clean samples with a face recording, their scaled signals and the names of the signals used."""
    s = stats.samples(seconds)
    s = s[s.clean & s.has_face].reset_index(drop=True)
    columns = [c for c in SIGNALS if s[c].notna().any()]
    x = StandardScaler().fit_transform(SimpleImputer(strategy="median").fit_transform(s[columns].to_numpy(float)))
    return s, x, columns


def neighbour_numbers(s: pd.DataFrame, x: np.ndarray, k: int = NEAREST) -> dict:
    """Among the k nearest moments of other flights (all signals): the share before a hit, for
    moments before a hit and for the rest; and how often the nearest moment of all is of the same flight."""
    group, hit = s.group.to_numpy(), s.hit.to_numpy(bool)
    order = NearestNeighbors(n_neighbors=min(len(s), 400)).fit(x).kneighbors(x, return_distance=False)[:, 1:]
    share = np.full(len(s), np.nan)
    for i, row in enumerate(order):
        other = row[group[row] != group[i]][:k]
        if len(other) == k:
            share[i] = hit[other].mean()
    return {"nearest": k, "base_rate": float(hit.mean()),
            "hit_share_near_hits": float(np.nanmean(share[hit])), "hit_share_near_rest": float(np.nanmean(share[~hit])),
            "nearest_is_same_flight": float((group[order[:, 0]] == group).mean())}


def embed(x: np.ndarray, seed: int = 0) -> np.ndarray:
    import umap

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return umap.UMAP(n_neighbors=NEIGHBOURS, min_dist=MIN_DIST, random_state=seed).fit_transform(x)


def draw(points: pd.DataFrame, signals: int, path: Path, lang: str) -> None:
    """Monochrome: open grey circles for the moments without a hit, black crosses for those before one."""
    w = WORDS[lang]
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                         "font.size": 10, "axes.linewidth": 0.8, "savefig.dpi": 300})
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    rest, hit = points[~points.hit], points[points.hit]
    ax.scatter(rest.x, rest.y, s=7, marker="o", facecolors="none", edgecolors="0.62", linewidths=0.35,
               label=w["rest"].format(n=len(rest)), rasterized=True)
    ax.scatter(hit.x, hit.y, s=26, marker="x", color="black", linewidths=0.9,
               label=w["hit"].format(a=stats.LOOK_AHEAD, n=len(hit)))
    ax.set_xlabel(w["x"])
    ax.set_ylabel(w["y"])
    ax.set_title(w["title"].format(b=stats.LOOK_BACK, s=signals, m=len(points)), fontsize=10)
    ax.minorticks_on()
    ax.tick_params(which="both", direction="in", top=True, right=True)
    for spine in ax.spines.values():
        spine.set_color("black")
    ax.set_aspect("equal", adjustable="datalim")
    ax.legend(loc="best", frameon=True, edgecolor="black", fancybox=False, framealpha=1.0, markerscale=1.4)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m opstate.analysis.embedding", description=__doc__.splitlines()[0])
    parser.add_argument("users", type=Path, nargs="+", help="user folders in recordings/")
    parser.add_argument("--out", type=Path, default=None, help="folder of the results (default results/operator/<users>)")
    args = parser.parse_args(argv)
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    out = args.out or RESULTS / "operator" / "+".join(u.name for u in args.users)
    seconds = pd.concat([user_seconds(u) for u in args.users], ignore_index=True)
    s, x, columns = prepared(seconds)
    xy = embed(x)
    points = pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "hit": s.hit.to_numpy(bool), "user": s.user, "attempt": s.attempt,
                           "sec": s.sec, "level": s.level, "route": s.route})
    points.to_csv(out / "umap_points.csv", index=False)
    numbers = {"moments": int(len(s)), "before_a_hit": int(s.hit.sum()), "attempts": int(s.group.nunique()),
               "signals": columns, "umap": {"neighbours": NEIGHBOURS, "min_dist": MIN_DIST, "seed": 0},
               **neighbour_numbers(s, x)}
    (out / "umap.json").write_text(json.dumps(numbers, indent=2))
    for lang in ("en", "uk"):
        draw(points, len(columns), out / lang / "fig8_umap.png", lang)
        print(" ", out / lang / "fig8_umap.png")
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in numbers.items() if k not in ("signals", "umap")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
