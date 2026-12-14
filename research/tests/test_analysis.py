"""The analysis must take its signals from before a moment and its errors from the moment on."""

import numpy as np
import pandas as pd

from opstate.analysis import stats
from opstate.analysis.table import ERRORS


def seconds(n=60, hit_at=(30,)):
    d = pd.DataFrame({name: np.zeros(n) for name in stats.SIGNALS})
    d["stick_rate"] = np.arange(n, dtype=float)                 # its value is the second, so windows can be read back
    for name in (*ERRORS, "flying_error", "error"):
        d[name] = 0
    for at in hit_at:
        d.loc[at, ["hit", "flying_error", "error"]] = 1
    d["user"], d["attempt"], d["sec"] = "u", "a", np.arange(n)
    d["level"], d["phase"], d["has_face"], d["errors_known"] = "easy", "measured", True, True
    return d


def test_signals_come_from_before_and_errors_from_after():
    s = stats.samples(seconds()).set_index("sec")
    # the moment 20: signals are the mean of seconds 15..19, the hit at 30 is more than 3 s away
    assert s.loc[20, "stick_rate"] == np.mean([15, 16, 17, 18, 19])
    assert not s.loc[20, "hit"]
    # a hit at second 30 is seen from the moments 28, 29 and 30 (it lies in t..t+2), not from 27 or 31
    assert [bool(s.loc[t, "hit"]) for t in (27, 28, 29, 30, 31)] == [False, True, True, True, False]
    # at the moment 30 the signals end at second 29: the second of the hit is not among them
    assert s.loc[30, "stick_rate"] == np.mean([25, 26, 27, 28, 29])
    assert bool(s.loc[30, "hit_now"]) and not bool(s.loc[29, "hit_now"])


def test_moments_after_an_error_are_not_clean():
    s = stats.samples(seconds()).set_index("sec")
    quiet = stats.LOOK_BACK + stats.GUARD
    assert s.loc[30, "clean"]                                   # nothing before the hit itself
    assert not s.loc[31:30 + quiet, "clean"].any()              # the hit lies in the seconds before these moments
    assert s.loc[30 + quiet + 1, "clean"]


def test_rank_correlation():
    y = np.array([False, False, True, True])
    assert stats.rank_correlation(np.array([1.0, 2.0, 3.0, 4.0]), y) == 1
    assert stats.rank_correlation(np.array([4.0, 3.0, 2.0, 1.0]), y) == -1
    assert stats.rank_correlation(np.array([1.0, 1.0, 1.0, 1.0]), y) == 0
    # inside strata: the signal only tells the strata apart, so it says nothing
    x = np.array([0.0, 0.0, 0.0, 5.0, 5.0, 5.0])
    y = np.array([False, False, True, False, True, True])
    strata = np.array(["a", "a", "a", "b", "b", "b"])
    assert stats.rank_correlation(x, y) > 0
    assert stats.rank_correlation(x, y, strata) == 0


def test_lead_moves_the_slot_away_from_the_signals():
    s = stats.samples(seconds(), look_ahead=2, lead=2).set_index("sec")
    # the hit at second 30 lies 2 to 4 s after the moments 27 and 28 only
    assert [bool(s.loc[t, "hit"]) for t in (26, 27, 28, 29, 30)] == [False, True, True, False, False]
    assert s.loc[27, "stick_rate"] == np.mean([22, 23, 24, 25, 26])
    # at the moments 29 and 30 the hit falls into the seconds of the lead: they are left out
    assert s.loc[28, "clean"] and not s.loc[29, "clean"] and not s.loc[30, "clean"]


def test_warning_scores():
    y = np.array([True, True, False, False, False])
    warn = np.array([True, False, True, False, False])
    scores = stats.warning_scores(y, warn)
    assert scores["precision"] == 0.5 and scores["recall"] == 0.5 and scores["f1"] == 0.5
    assert scores["accuracy"] == 0.6
