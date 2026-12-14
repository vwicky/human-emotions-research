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
    numbers = {}
    for lang in (("en", "uk") if args.lang == "both" else (args.lang,)):
        figures = Figures(seconds, ratings, out / lang, lang, args.bootstraps)
        for path in figures.all():
            print(" ", path)
        numbers = figures.numbers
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
