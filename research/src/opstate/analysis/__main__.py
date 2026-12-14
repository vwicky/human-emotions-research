"""Signals before an error against the error: tables and five figures from users' recordings.

    python -m opstate.analysis ../recordings/<user> [more users] [--out DIR] [--lang en|uk]

Reads every flight attempt of the users (telemetry, events, and the face signals extracted by
opstate.extract.session where a video exists) and writes fig1..fig5 as PNG files, the tables behind
them (signals.csv, models.csv, horizons.csv) and summary.json with the numbers for the text.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

import pandas as pd

from opstate.analysis import stats
from opstate.analysis.figures import Figures
from opstate.analysis.table import ERRORS, user_seconds
from opstate.paths import RESULTS

MEASURES = ("auc", "f1", "precision", "recall", "balanced_accuracy", "accuracy")


def write_tables(shared: dict, out: Path) -> None:
    """The tables behind the figures as CSV, and the two comparisons of windows as one Markdown file."""
    shared["signals"].to_csv(out / "signals.csv", index=False)
    shared["models"][0].to_csv(out / "models.csv", index=False)
    shared["lead_signals"].to_csv(out / "signals_by_lead.csv", index=False)
    text = ["# Prediction of a hit by window\n",
            "Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of "
            f"{shared['lead_models'].look_ahead.iloc[0]} s; moments with an error before the slot are left out. "
            "F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. "
            "The last columns are the F1 of a warning given all the time and the accuracy of never warning.\n"]
    for key, title, name in (("lead", "By time from the last signal to the hit", "lead_models"),
                             ("look_back", "By seconds of signal used", "back_models")):
        table = shared[name]
        table.to_csv(out / f"{name}.csv", index=False)
        models = list(dict.fromkeys(table.model))
        for measure in ("auc", "f1"):
            wide = table.pivot(index=key, columns="model", values=measure)[models]
            first = table.groupby(key)[["moments", "before_a_hit", "f1_always_warn", "accuracy_never_warn"]].first()
            unit = "s to the hit" if key == "lead" else "s of signal"
            text.append(f"\n## {title}: {measure.upper()}\n")
            text.append(f"| {unit} | moments | before a hit | " + " | ".join(models) + " | always warn F1 | never warn accuracy |")
            text.append("|" + "---|" * (len(models) + 5))
            for value, row in wide.iterrows():
                slot = f"{value} to {value + table.look_ahead.iloc[0]}" if key == "lead" else str(value)
                text.append(f"| {slot} | {int(first.moments[value])} | {int(first.before_a_hit[value])} | "
                            + " | ".join(f"{v:.2f}" for v in row) + f" | {first.f1_always_warn[value]:.2f} | "
                            f"{first.accuracy_never_warn[value]:.2f} |")
        best = table[table.model == "all"]
        text.append(f"\n## {title}: all signals together, every measure\n")
        text.append(f"| {'s to the hit' if key == 'lead' else 's of signal'} | " + " | ".join(MEASURES) + " |")
        text.append("|" + "---|" * (len(MEASURES) + 1))
        for row in best.itertuples():
            value = getattr(row, key)
            slot = f"{value} to {value + row.look_ahead}" if key == "lead" else str(value)
            text.append(f"| {slot} | " + " | ".join(f"{getattr(row, m):.2f}" for m in MEASURES) + " |")
    (out / "tables.md").write_text("\n".join(text) + "\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m opstate.analysis", description=__doc__.splitlines()[0])
    parser.add_argument("users", type=Path, nargs="+", help="user folders in recordings/")
    parser.add_argument("--out", type=Path, default=None, help="folder of the figures (default results/operator/<users>)")
    parser.add_argument("--lang", choices=("en", "uk", "both"), default="both")
    parser.add_argument("--bootstraps", type=int, default=stats.BOOTSTRAPS)
    args = parser.parse_args(argv)
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    started = time.time()
    seconds = pd.concat([user_seconds(u) for u in args.users], ignore_index=True)
    ratings = []
    for user in args.users:
        if (user / "flights.csv").exists():
            ratings.append(pd.read_csv(user / "flights.csv").assign(user=user.name))
    ratings = pd.concat(ratings, ignore_index=True) if ratings else None
    out = args.out or RESULTS / "operator" / "+".join(u.name for u in args.users)
    known = seconds[seconds.errors_known]
    attempts = seconds.groupby(["user", "attempt"]).agg(seconds=("sec", "size"), face=("has_face", "first"),
                                                         known=("errors_known", "first"))
    print(f"{len(attempts)} attempts, {len(seconds) / 60:.1f} min; with face {attempts.face.sum()}; "
          f"errors known in {attempts.known.sum()}; errors {known[ERRORS].sum().to_dict()}")
    numbers, shared = {}, {}
    for lang in (("en", "uk") if args.lang == "both" else (args.lang,)):
        figures = Figures(seconds, ratings, out / lang, lang, args.bootstraps, shared)
        for path in figures.all():
            print(" ", path)
        numbers = figures.numbers
    write_tables(shared, out)
    clean = stats.samples(seconds)
    clean = clean[clean.clean]
    summary = {
        "users": [u.name for u in args.users], "attempts": int(len(attempts)), "minutes": round(len(seconds) / 60, 1),
        "attempts_with_face": int(attempts.face.sum()), "attempts_errors_known": int(attempts.known.sum()),
        "errors": {k: int(v) for k, v in known[ERRORS].sum().items()},
        "look_back_s": stats.LOOK_BACK, "look_ahead_s": stats.LOOK_AHEAD, "guard_s": stats.GUARD,
        "clean_moments": int(len(clean)), "clean_moments_with_face": int(clean.has_face.sum()),
        "clean_moments_before_a_hit": int(clean.hit.sum()), **numbers,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"-> {out}  ({time.time() - started:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
