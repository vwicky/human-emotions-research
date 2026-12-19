"""Samples and statistics of the analysis: signals before a moment against errors after it.

A sample is a moment t of a flight. Its signals are the means over the LOOK_BACK seconds before t,
its outcome is whether an error happens in the LOOK_AHEAD seconds from t on. Nothing recorded at or
after an error is used to predict it. A sample is 'clean' when no error happened in the look-back
seconds or in the GUARD seconds before them, so the reaction to an earlier error (seen in the face
for up to four seconds) cannot pass for a sign of the next one.

Samples of one flight overlap and are not independent: every interval is a bootstrap over flight
attempts, and every model is tested on attempts it was not fitted on.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from opstate.analysis.table import CHANNELS, CONTROLS, DRONE, FACE

LOOK_BACK = 5       # s of signals before the moment
LOOK_AHEAD = 3      # s after the moment in which the error is looked for
GUARD = 4           # s more before the look-back that must be free of errors
# a bad answer is settled seconds after its event began, with the pilot already reacting to the event:
# it is not an error of a moment and is left to the comparison by flight
OUTCOMES = ("hit", "gate_miss", "upset", "flying_error")
LEVELS = {"easy": 0, "medium": 1, "hard": 2}
SIGNALS = [s for group in CHANNELS.values() for s in group]
FACE_SIGNALS = [s for name in ("eyes", "head", "expression") for s in FACE[name]]       # the pulse is judged apart
MODELS = {                      # name -> predictors
    "level": ["level_n"],
    "face": FACE_SIGNALS,
    "controls": CONTROLS,
    "face + controls": FACE_SIGNALS + CONTROLS,
    "drone": DRONE,
    "all": FACE_SIGNALS + CONTROLS + DRONE + ["level_n"],
}
BOOTSTRAPS = 1000


def samples(seconds: pd.DataFrame, look_back: int = LOOK_BACK, look_ahead: int = LOOK_AHEAD,
            guard: int = GUARD, lead: int = 0) -> pd.DataFrame:
    """One row per moment of every attempt whose errors are known (see the module text).

    lead: seconds between the moment and the slot in which the error is looked for. The signals
    still end at the moment, so the error comes `lead` to `lead + look_ahead` seconds after the last
    signal. A moment is clean only if the seconds of the lead are free of errors too: the error in
    the slot is then the first one after the signals."""
    parts = []
    for (user, attempt), g in seconds[seconds.errors_known].groupby(["user", "attempt"], sort=False):
        g = g.reset_index(drop=True)
        if len(g) < look_back + guard + look_ahead + 1:
            continue
        x = g[SIGNALS].rolling(look_back, min_periods=max(1, int(look_back * 0.7))).mean().shift(1)
        x["clean"] = g.error.rolling(look_back + guard, min_periods=1).sum().shift(1) == 0
        if lead:                                                    # no error in seconds t .. t + lead - 1 either
            x["clean"] &= g.error[::-1].rolling(lead, min_periods=1).sum()[::-1] == 0
        for outcome in OUTCOMES:                                    # seconds t + lead .. t + lead + look_ahead - 1
            ahead = g[outcome][::-1].rolling(look_ahead, min_periods=look_ahead).sum()[::-1].shift(-lead)
            x[outcome] = (ahead > 0).astype(float).where(ahead.notna())      # no value when the flight ends first
            x[f"{outcome}_now"] = g[outcome] > 0                         # it happens in the first second
        x.insert(0, "user", user)
        x.insert(1, "attempt", attempt)
        x["sec"] = g.sec
        x["level"], x["phase"], x["has_face"] = g.level[0], g.phase[0], bool(g.has_face[0])
        x["route"] = g.route[0] if "route" in g else "short"
        x["level_n"] = LEVELS.get(g.level[0], 0)
        parts.append(x.iloc[look_back + guard:].dropna(subset=["hit"]))
    out = pd.concat(parts, ignore_index=True)
    out[list(OUTCOMES)] = out[list(OUTCOMES)].astype(bool)
    # a level means something else on the long route (weather, stronger wind), so it is its own stratum
    out["stratum"] = out.user + "/" + np.where(out.route == "short", "", out.route + " ") + out.level
    out["group"] = out.user + "/" + out.attempt
    return out


def pair_counts(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """(pairs of one positive and one negative in which the positive has the larger x, all such pairs)."""
    ok = np.isfinite(x)
    x, y = x[ok], y[ok]
    pos, neg = int(y.sum()), int((~y).sum())
    if pos == 0 or neg == 0:
        return 0.0, 0.0
    return float(rankdata(x)[y].sum() - pos * (pos + 1) / 2), float(pos * neg)


def rank_correlation(x: np.ndarray, y: np.ndarray, strata: np.ndarray | None = None) -> float:
    """Rank-biserial correlation of a signal with a yes/no outcome, -1 to 1: twice the share of
    positive-negative pairs in which the positive has the larger signal, minus one. With strata the
    pairs are formed inside a stratum only (same pilot and level), so the level cannot produce it."""
    y = y.astype(bool)
    if strata is None:
        won, total = pair_counts(x, y)
    else:
        won = total = 0.0
        for s in np.unique(strata):
            m = strata == s
            a, b = pair_counts(x[m], y[m])
            won, total = won + a, total + b
    return 2 * won / total - 1 if total else np.nan


def auc(score: np.ndarray, y: np.ndarray) -> float:
    return (rank_correlation(score, y) + 1) / 2


def bootstrap(groups: np.ndarray, statistic, n: int = BOOTSTRAPS, seed: int = 0) -> np.ndarray:
    """statistic(row indices) over resamples of whole flight attempts; returns the n values."""
    rng = np.random.default_rng(seed)
    names = np.unique(groups)
    rows = {g: np.flatnonzero(groups == g) for g in names}
    values = []
    for _ in range(n):
        index = np.concatenate([rows[g] for g in rng.choice(names, len(names))])
        values.append(statistic(index))
    return np.array(values, dtype=float)


def interval(values: np.ndarray) -> tuple[float, float]:
    values = values[np.isfinite(values)]
    return (float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))) if len(values) else (np.nan, np.nan)


def signal_table(s: pd.DataFrame, outcomes=OUTCOMES, n: int = BOOTSTRAPS) -> pd.DataFrame:
    """Each signal against each outcome on the clean samples: correlation inside a level with its
    interval, the plain correlation, and the numbers of samples and of positive ones."""
    s = s[s.clean]
    groups, strata = s.group.to_numpy(), s.stratum.to_numpy()
    rows = []
    for outcome in outcomes:
        y = s[outcome].to_numpy(dtype=bool)
        for channel, names in CHANNELS.items():
            for name in names:
                x = s[name].to_numpy(dtype=float)
                if not np.isfinite(x).any():
                    continue
                boots = bootstrap(groups, lambda i, x=x, y=y: rank_correlation(x[i], y[i], strata[i]), n)
                low, high = interval(boots)
                seen = np.isfinite(x)
                rows.append({"outcome": outcome, "channel": channel, "signal": name,
                             "r": rank_correlation(x, y, strata), "low": low, "high": high,
                             "r_plain": rank_correlation(x, y), "samples": int(seen.sum()),
                             "positive": int(y[seen].sum())})
    return pd.DataFrame(rows)


def model():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                         LogisticRegression(C=0.1, max_iter=2000))


def held_out(s: pd.DataFrame, columns: list[str], outcome: str = "hit") -> np.ndarray:
    """Predicted risk for every sample from a model fitted on the other flight attempts."""
    x, y, groups = s[columns].to_numpy(dtype=float), s[outcome].to_numpy(dtype=bool), s.group.to_numpy()
    risk = np.full(len(s), np.nan)
    for train, test in LeaveOneGroupOut().split(x, y, groups):
        if y[train].all() or not y[train].any():
            continue
        keep = np.isfinite(x[train]).any(axis=0)                   # a column with no value in the training part
        risk[test] = model().fit(x[train][:, keep], y[train]).predict_proba(x[test][:, keep])[:, 1]
    return risk


def best_threshold(risk: np.ndarray, y: np.ndarray) -> float:
    """The risk from which a warning gives the highest F1 on these samples."""
    best, at = -1.0, 0.5
    for cut in np.unique(np.quantile(risk, np.linspace(0.5, 0.99, 50))):
        warn = risk >= cut
        hits = (warn & y).sum()
        f1 = 2 * hits / (warn.sum() + y.sum()) if hits else 0.0
        if f1 > best:
            best, at = f1, float(cut)
    return at


def held_out_warnings(s: pd.DataFrame, columns: list[str], outcome: str = "hit") -> tuple[np.ndarray, np.ndarray]:
    """Like held_out, and a yes/no warning for every sample: the risk is at or above the threshold
    that gave the best F1 on the attempts the model was fitted on."""
    x, y, groups = s[columns].to_numpy(dtype=float), s[outcome].to_numpy(dtype=bool), s.group.to_numpy()
    risk, warn = np.full(len(s), np.nan), np.zeros(len(s), dtype=bool)
    for train, test in LeaveOneGroupOut().split(x, y, groups):
        if y[train].all() or not y[train].any():
            continue
        keep = np.isfinite(x[train]).any(axis=0)
        m = model().fit(x[train][:, keep], y[train])
        risk[test] = m.predict_proba(x[test][:, keep])[:, 1]
        warn[test] = risk[test] >= best_threshold(m.predict_proba(x[train][:, keep])[:, 1], y[train])
    return risk, warn


def warning_scores(y: np.ndarray, warn: np.ndarray) -> dict:
    """Precision, recall, F1, plain and balanced accuracy of yes/no warnings."""
    hit, miss, false, quiet = (warn & y).sum(), (~warn & y).sum(), (warn & ~y).sum(), (~warn & ~y).sum()
    precision = hit / (hit + false) if hit + false else 0.0
    recall = hit / (hit + miss) if hit + miss else 0.0
    return {"precision": float(precision), "recall": float(recall),
            "f1": float(2 * precision * recall / (precision + recall)) if precision + recall else 0.0,
            "accuracy": float((hit + quiet) / len(y)),
            "balanced_accuracy": float((recall + (quiet / (quiet + false) if quiet + false else 0.0)) / 2)}


def window_scores(seconds: pd.DataFrame, look_back: int, look_ahead: int, lead: int, models=MODELS,
                  outcome: str = "hit", n: int = 300) -> list[dict]:
    """Scores on held-out attempts of each set of predictors for one choice of the three windows."""
    s = samples(seconds, look_back, look_ahead, lead=lead)
    s = s[s.clean & s.has_face].reset_index(drop=True)
    y, groups = s[outcome].to_numpy(dtype=bool), s.group.to_numpy()
    share = float(y.mean())
    rows = []
    for name, columns in models.items():
        risk, warn = held_out_warnings(s, columns, outcome)
        auc_low, auc_high = interval(bootstrap(groups, lambda i, r=risk: auc(r[i], y[i]), n))
        f1_low, f1_high = interval(bootstrap(groups, lambda i, w=warn: warning_scores(y[i], w[i])["f1"], n))
        rows.append({"look_back": look_back, "lead": lead, "look_ahead": look_ahead, "model": name,
                     "moments": len(s), "before_a_hit": int(y.sum()), "share": share,
                     "auc": auc(risk, y), "auc_low": auc_low, "auc_high": auc_high,
                     **warning_scores(y, warn), "f1_low": f1_low, "f1_high": f1_high,
                     "f1_always_warn": 2 * share / (1 + share), "accuracy_never_warn": 1 - share})
    return rows


def model_scores(s: pd.DataFrame, outcome: str = "hit", models=MODELS, n: int = BOOTSTRAPS) -> tuple[pd.DataFrame, dict]:
    """AUC on held-out attempts for each set of predictors, on the clean samples that have a face
    recording (the same samples for every model), and the held-out risks themselves."""
    s = s[s.clean & s.has_face].reset_index(drop=True)
    y, groups = s[outcome].to_numpy(dtype=bool), s.group.to_numpy()
    rows, risks = [], {}
    for name, columns in models.items():
        risk = held_out(s, columns, outcome)
        low, high = interval(bootstrap(groups, lambda i, r=risk: auc(r[i], y[i]), n))
        rows.append({"model": name, "predictors": len(columns), "auc": auc(risk, y), "low": low, "high": high,
                     "samples": len(s), "positive": int(y.sum())})
        risks[name] = risk
    return pd.DataFrame(rows), {"samples": s, "risk": risks}


def fitted_weights(s: pd.DataFrame, columns: list[str], outcome: str = "hit") -> pd.Series:
    """Standardised weights of the model fitted on all clean samples (for reading, not for testing)."""
    s = s[s.clean & s.has_face]
    m = model().fit(s[columns].to_numpy(dtype=float), s[outcome].to_numpy(dtype=bool))
    return pd.Series(m[-1].coef_[0], index=columns)
