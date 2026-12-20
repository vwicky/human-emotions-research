"""Face signals of a flight against the pilot's ratings after it (an exploratory check).

    uv run python -m opstate.analysis.ratings ../recordings/<user>

For every rated flight: the mean of each face signal over the flight (segments.csv of the extraction)
against the stress rating, valence, arousal and raw NASA-TLX of that flight (flights.csv), as Spearman's
rank correlation. Many pairs are tested on few flights, so the table also marks the pairs that pass the
Bonferroni correction for the number of pairs. Writes ratings_signals.csv into the results folder."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

RATINGS = ("stress", "valence", "arousal", "tlx_raw")
SIGNALS = (
    "blinks_per_min", "eyes_closed_mean", "gaze_dispersion_mean", "head_speed_mean", "body_motion_mean", "strain_mean",
    "vit_neutral_mean", "vit_happiness_mean", "vit_surprise_mean", "vit_sadness_mean", "vit_anger_mean", "vit_fear_mean",
    "mini_xception_neutral_mean", "mini_xception_happiness_mean", "mini_xception_sadness_mean",
    "mini_xception_anger_mean", "mini_xception_fear_mean",
)


def flights_with_signals(user: Path) -> pd.DataFrame:
    """One row per rated flight: its ratings and the means of its face signals."""
    flights = pd.read_csv(user / "flights.csv")
    segments = pd.concat([pd.read_csv(f) for f in sorted(user.glob("extract/session_[0-9]*/segments.csv"))])
    segments = segments[segments.segment == "flight"]
    merged = flights.merge(segments, on="folder", how="inner", suffixes=("", "_segment"))
    return merged[merged.stress.notna()].reset_index(drop=True)


def correlations(rows: pd.DataFrame) -> pd.DataFrame:
    out = []
    for signal in SIGNALS:
        for rating in RATINGS:
            pair = rows[[signal, rating]].dropna()
            rho, p = spearmanr(pair[signal], pair[rating])
            out.append({"signal": signal.removesuffix("_mean"), "rating": rating, "rho": rho, "p": p, "flights": len(pair)})
    table = pd.DataFrame(out)
    table["passes_bonferroni"] = table.p < 0.05 / len(table)
    return table.sort_values("p").reset_index(drop=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("user", type=Path, help="user folder in recordings/")
    parser.add_argument("--out", type=Path, default=None, help="results folder (default results/operator/<user>)")
    args = parser.parse_args()
    out = args.out or Path(__file__).resolve().parents[3] / "results" / "operator" / args.user.name
    out.mkdir(parents=True, exist_ok=True)
    rows = flights_with_signals(args.user)
    table = correlations(rows)
    table.round(4).to_csv(out / "ratings_signals.csv", index=False)
    print(f"{len(rows)} rated flights, {len(table)} pairs, {int(table.passes_bonferroni.sum())} pass the correction")
    print(table.head(8).round(3).to_string(index=False))
    print("->", out / "ratings_signals.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
