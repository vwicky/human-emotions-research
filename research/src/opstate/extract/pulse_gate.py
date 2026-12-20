"""Quality gate study for the webcam pulse (decision B1, notes/06): accuracy against coverage.

    python -m opstate.extract.pulse_gate traces     # face tracking of the UBFC videos, cached (about 3 min)
    python -m opstate.extract.pulse_gate windows    # POS and CHROM windows of every length (seconds)
    python -m opstate.extract.pulse_gate report [pulse.parquet ...]   # curves, tables, own recordings

A gate ranks the windows by a quality index and keeps the best share of them (the coverage). For
every gate the error of the kept windows is computed at every coverage (risk against coverage,
Geifman and El-Yaniv 2017); the area under that curve (mean MAE over coverages 10 to 100 %) sums a
gate up in one number. Two bounds: no gate (random order, the MAE stays that of all windows) and
the oracle (windows sorted by their true error, the best any gate could do).

Quality indices, all of POS on the forehead and both cheeks together:
- snr: spectral SNR (de Haan and Jeanne 2013), dB;
- peak_ratio: highest periodogram peak in the band against the second;
- region_agreement: minus the difference between POS on the forehead and POS on the cheeks, bpm;
- method_agreement: minus the difference between POS and CHROM, bpm;
- combined gates: the mean of the indices' percentile ranks.

Thresholds are checked for transfer with leave-one-subject-out: the threshold that keeps a target
share of the windows of five subjects is applied to the sixth. Windows overlap (10 s windows every
1 s), so confidence intervals resample whole subjects (cluster bootstrap).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from opstate.extract import rppg
from opstate.extract.ubfc import SUBJECTS, skin_traces
from opstate.paths import PROCESSED, RAW, RESULTS, ensure

LENGTHS = (4, 6, 8, 10, 12, 15, 20)            # window length, s
MAIN_LENGTH = 10
COVERAGES = np.round(np.arange(0.10, 1.0001, 0.05), 2)
TARGETS = (0.5, 0.75)                          # coverage targets of the leave-one-subject-out check
SIMPLE = ("snr", "peak_ratio", "region_agreement", "method_agreement")
COMBINED = {"snr+region": ("snr", "region_agreement"),
            "snr+method": ("snr", "method_agreement"),
            "all four": SIMPLE}
GATES = (*SIMPLE, *COMBINED)
TRACES = PROCESSED / "ubfc_traces"
OUT = RESULTS / "pulse"


# ---------------------------------------------------------------- traces and windows

def traces() -> None:
    ensure(TRACES)
    for s in SUBJECTS:
        target = TRACES / f"subject{s}.npz"
        if target.exists():
            continue
        folder = RAW / "ubfc_rppg" / f"subject{s}"
        gt = np.loadtxt(folder / "ground_truth.txt")
        times, tr = skin_traces(folder / "vid.mkv")
        np.savez_compressed(target, times=times, gt_hr=gt[1], gt_t=gt[2], **tr)
        print(f"subject {s}: {len(times)} frames", flush=True)


def _quality(df: pd.DataFrame) -> pd.DataFrame:
    """The quality indices (higher is better) of window rows with pos_*, chrom_hr and region HRs."""
    q = pd.DataFrame(index=df.index)
    q["snr"] = df.pos_snr
    q["peak_ratio"] = df.pos_peak_ratio.replace(np.inf, 1e6)
    q["region_agreement"] = -(df.forehead_hr - df.cheeks_hr).abs()
    q["method_agreement"] = -(df.pos_hr - df.chrom_hr).abs()
    return q


def windows() -> pd.DataFrame:
    rows = []
    for s in SUBJECTS:
        z = np.load(TRACES / f"subject{s}.npz")
        times = z["times"]
        cheeks = (z["cheek_l"] + z["cheek_r"]) / 2
        for length in LENGTHS:
            main = rppg.windows(times, z["all"], length=length, methods=("pos", "chrom"))
            fore = {round(w["t_end"], 2): w["pos_hr"]
                    for w in rppg.windows(times, z["forehead"], length=length, methods=("pos",))}
            chk = {round(w["t_end"], 2): w["pos_hr"]
                   for w in rppg.windows(times, cheeks, length=length, methods=("pos",))}
            for w in main:
                m = (z["gt_t"] >= w["t_start"]) & (z["gt_t"] <= w["t_end"])
                key = round(w["t_end"], 2)
                rows.append({"subject": s, "length": length, **w,
                             "forehead_hr": fore.get(key, np.nan), "cheeks_hr": chk.get(key, np.nan),
                             "reference_hr": float(z["gt_hr"][m].mean())})
        print(f"subject {s} done", flush=True)
    df = pd.DataFrame(rows)
    df["error"] = (df.pos_hr - df.reference_hr).abs()
    df = pd.concat([df, _quality(df)], axis=1)
    df.to_csv(ensure(OUT) / "gate_windows.csv", index=False)
    return df


# ---------------------------------------------------------------- scoring

def _ranks(values: pd.Series, reference: pd.Series | None = None) -> np.ndarray:
    """Percentile of each value within the reference values (the values themselves by default)."""
    ref = np.sort((values if reference is None else reference).to_numpy())
    v = values.to_numpy()
    return (np.searchsorted(ref, v, side="left") + np.searchsorted(ref, v, side="right")) / (2 * len(ref))


def score(df: pd.DataFrame, gate: str, reference: pd.DataFrame | None = None) -> np.ndarray:
    """Gate score of the windows, higher is better; percentile ranks within `reference` for combined gates."""
    if gate in SIMPLE:
        return df[gate].to_numpy(dtype=float)
    ref = df if reference is None else reference
    return np.mean([_ranks(df[g], ref[g]) for g in COMBINED[gate]], axis=0)


def curve(errors: np.ndarray, scores: np.ndarray) -> dict:
    """MAE and share within 5 bpm of the best-scored windows at every coverage."""
    order = np.argsort(-scores, kind="stable")
    e = errors[order]
    out = {}
    for c in COVERAGES:
        k = max(1, int(np.ceil(c * len(e))))
        out[float(c)] = {"mae": float(e[:k].mean()), "within5": float((e[:k] <= 5).mean())}
    return out


def aurc(c: dict) -> float:
    return float(np.mean([v["mae"] for v in c.values()]))


def cluster_ci(df: pd.DataFrame, keep: np.ndarray, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95 % interval of the MAE of the kept windows, resampling whole subjects."""
    rng = np.random.default_rng(seed)
    subjects = df.subject.unique()
    by = {s: df.error.to_numpy()[(df.subject.to_numpy() == s) & keep] for s in subjects}
    stats = []
    for _ in range(n):
        e = np.concatenate([by[s] for s in rng.choice(subjects, len(subjects))])
        if len(e):
            stats.append(e.mean())
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def loso(df: pd.DataFrame, gate: str, target: float) -> dict:
    """Threshold for `target` coverage on five subjects, applied to the sixth; all six pooled."""
    keep = np.zeros(len(df), dtype=bool)
    per_subject = {}
    for s in df.subject.unique():
        train, test = df[df.subject != s], df.subject == s
        cut = np.quantile(score(train, gate), 1 - target)
        k = score(df[test], gate, reference=train) >= cut
        keep[test.to_numpy()] = k
        per_subject[int(s)] = float(k.mean())
    e = df.error.to_numpy()[keep]
    return {"coverage": float(keep.mean()), "mae": float(e.mean()), "within5": float((e <= 5).mean()),
            "mae_ci": cluster_ci(df, keep), "coverage_per_subject": per_subject, "keep": keep}


def first_reading(df: pd.DataFrame, keep: np.ndarray) -> float:
    """Median over subjects of the time from the video start to the end of the first kept window."""
    t = [df.t_end[(df.subject == s) & keep].min() for s in df.subject.unique()]
    return float(np.nanmedian(t))


# ---------------------------------------------------------------- report

def _fmt_ci(ci) -> str:
    return f"{ci[0]:.1f} to {ci[1]:.1f}"


def report(own: list[Path]) -> None:
    df = pd.read_csv(OUT / "gate_windows.csv").dropna(subset=list(SIMPLE)).reset_index(drop=True)
    main = df[df.length == MAIN_LENGTH].reset_index(drop=True)
    e = main.error.to_numpy()
    curves = {g: curve(e, score(main, g)) for g in GATES}
    curves["oracle"] = curve(e, -e)
    full = float(e.mean())
    result = {"windows": len(main), "subjects": int(main.subject.nunique()), "mae_all": full,
              "mae_all_ci": cluster_ci(main, np.ones(len(main), bool)), "curves": curves,
              "aurc": {g: aurc(c) for g, c in curves.items()}, "aurc_no_gate": full}

    # inside each person: does the index find the better windows of the same subject, or does it
    # mostly drop whole subjects? Keep the best share of every subject's windows; rank correlation of
    # index and error per subject
    within = {}
    for g in (*SIMPLE, "all four"):
        kept = {}
        for c in (0.8, 0.6, 0.4):
            errs = []
            for s in main.subject.unique():
                sub = main[main.subject == s]
                sc = score(sub, g, reference=main)
                k = max(1, int(np.ceil(c * len(sub))))
                errs.append(sub.error.to_numpy()[np.argsort(-sc, kind="stable")[:k]])
            kept[c] = float(np.concatenate(errs).mean())
        rho = [pd.Series(score(main[main.subject == s], g, reference=main)).corr(
            main.error[main.subject == s].reset_index(drop=True), method="spearman")
            for s in main.subject.unique()]
        within[g] = {"mae": kept, "spearman_per_subject": [float(x) for x in rho],
                     "spearman_median": float(np.median(rho))}
    result["within_subject"] = within
    result["subject_mae"] = {int(s): float(main.error[main.subject == s].mean()) for s in main.subject.unique()}
    result["subject_snr"] = {int(s): float(main.snr[main.subject == s].median()) for s in main.subject.unique()}

    # leave-one-subject-out operating points
    result["loso"] = {f"{g}@{t}": {k: v for k, v in loso(main, g, t).items() if k != "keep"}
                      for g in GATES for t in TARGETS}

    # fixed SNR thresholds as used by the session segments
    fixed = {}
    for thr in (-3.0, 0.0, 3.0, 6.0):
        keep = main.snr.to_numpy() > thr
        fixed[thr] = {"coverage": float(keep.mean()), "mae": float(e[keep].mean()) if keep.any() else None,
                      "within5": float((e[keep] <= 5).mean()) if keep.any() else None,
                      "coverage_per_subject": {int(s): float(keep[main.subject == s].mean())
                                               for s in main.subject.unique()}}
    result["fixed_snr"] = fixed

    # window length: error, gated error and time to the first (accepted) reading
    lengths = {}
    for length in LENGTHS:
        sub = df[df.length == length].reset_index(drop=True)
        el = sub.error.to_numpy()
        op = loso(sub, "snr", 0.75)
        lengths[length] = {"windows": len(sub), "mae": float(el.mean()), "within5": float((el <= 5).mean()),
                           "mae_snr75": op["mae"], "coverage_snr75": op["coverage"],
                           "aurc_snr": aurc(curve(el, score(sub, "snr"))),
                           "aurc_oracle": aurc(curve(el, -el)),
                           "first_reading_s": first_reading(sub, np.ones(len(sub), bool)),
                           "first_accepted_s": first_reading(sub, op["keep"])}
    result["lengths"] = lengths

    # own recordings: how much of them would the gate keep
    thresholds = {t: float(np.quantile(main.snr, 1 - t)) for t in TARGETS}
    result["snr_threshold_for_target"] = thresholds
    result["own"] = {}
    for path in own:
        p = pd.read_parquet(path)
        # the last parts of the path name the recording; the full path of this machine stays out of the result
        result["own"]["/".join(Path(path).parts[-5:])] = {
            "windows": len(p), "median_snr": float(p.pos_snr.median()),
            "median_region_disagreement": float(p.region_disagreement.median()),
            "median_method_disagreement": float(p.pos_chrom_disagreement.median()),
            "coverage_at_ubfc_threshold": {t: float((p.pos_snr >= thr).mean()) for t, thr in thresholds.items()},
            "coverage_fixed_snr": {thr: float((p.pos_snr > thr).mean()) for thr in fixed}}

    (OUT / "gate.json").write_text(json.dumps(result, indent=1, default=float))
    _markdown(result)
    _figure(result)
    print((OUT / "gate_summary.md").read_text())


def _markdown(r: dict) -> None:
    names = {"snr": "SNR", "peak_ratio": "peak ratio", "region_agreement": "forehead-cheeks agreement",
             "method_agreement": "POS-CHROM agreement", "snr+region": "SNR + regions",
             "snr+method": "SNR + POS-CHROM", "all four": "all four", "oracle": "oracle (true error)"}
    lines = ["# Quality gate for the webcam pulse (UBFC-rPPG)", "",
             f"Generated by `python -m opstate.extract.pulse_gate report`. POS on forehead and cheeks, "
             f"{MAIN_LENGTH} s windows every 1 s, {r['windows']} windows of {r['subjects']} subjects. "
             f"MAE of all windows (no gate): {r['mae_all']:.2f} bpm (95 % interval over subjects "
             f"{_fmt_ci(r['mae_all_ci'])}).", "",
             "## Error of the kept windows against coverage", "",
             "| Gate | 80 % | 60 % | 40 % | 20 % | within 5 bpm at 60 % | area (mean MAE) |",
             "|---|---|---|---|---|---|---|"]
    for g in (*GATES, "oracle"):
        c = r["curves"][g]
        lines.append(f"| {names[g]} | {c[0.8]['mae']:.2f} | {c[0.6]['mae']:.2f} | {c[0.4]['mae']:.2f} | "
                     f"{c[0.2]['mae']:.2f} | {c[0.6]['within5']:.1%} | {r['aurc'][g]:.2f} |")
    lines.append(f"| no gate | {r['mae_all']:.2f} | {r['mae_all']:.2f} | {r['mae_all']:.2f} | "
                 f"{r['mae_all']:.2f} | | {r['aurc_no_gate']:.2f} |")
    lines += ["", "## Inside each person", "",
              "The same share kept of every subject's windows, so the gate cannot simply drop a subject; "
              "Spearman correlation of the index with the error inside each subject (negative: higher "
              "quality, lower error).", "",
              "| Gate | 80 % | 60 % | 40 % | median rho | rho per subject |", "|---|---|---|---|---|---|"]
    for g, v in r["within_subject"].items():
        rho = ", ".join(f"{x:.2f}" for x in v["spearman_per_subject"])
        lines.append(f"| {names[g]} | {v['mae'][0.8]:.2f} | {v['mae'][0.6]:.2f} | {v['mae'][0.4]:.2f} | "
                     f"{v['spearman_median']:.2f} | {rho} |")
    lines += ["", "Per subject (" + ", ".join(str(s) for s in r["subject_mae"]) + "): MAE "
              + ", ".join(f"{v:.1f}" for v in r["subject_mae"].values()) + " bpm; median SNR "
              + ", ".join(f"{v:.1f}" for v in r["subject_snr"].values()) + " dB."]
    lines += ["", "## Thresholds carried to an unseen subject (leave one subject out)", "",
              "| Gate | target coverage | coverage reached | MAE | 95 % interval | within 5 bpm | coverage per subject |",
              "|---|---|---|---|---|---|---|"]
    for key, v in r["loso"].items():
        g, t = key.split("@")
        per = ", ".join(f"{x:.0%}" for x in v["coverage_per_subject"].values())
        lines.append(f"| {names[g]} | {float(t):.0%} | {v['coverage']:.1%} | {v['mae']:.2f} | "
                     f"{_fmt_ci(v['mae_ci'])} | {v['within5']:.1%} | {per} |")
    lines += ["", "## Fixed SNR thresholds", "",
              "| SNR above | coverage | MAE | within 5 bpm | coverage per subject |", "|---|---|---|---|---|"]
    for thr, v in r["fixed_snr"].items():
        per = ", ".join(f"{x:.0%}" for x in v["coverage_per_subject"].values())
        mae = "" if v["mae"] is None else f"{v['mae']:.2f}"
        w5 = "" if v["within5"] is None else f"{v['within5']:.1%}"
        lines.append(f"| {float(thr):g} dB | {v['coverage']:.1%} | {mae} | {w5} | {per} |")
    lines += ["", "## Window length", "",
              "SNR gate with a 75 % target, threshold carried over subjects. Time to a reading: median over "
              "subjects from the start of the video to the end of the first (kept) window.", "",
              "| Length, s | windows | MAE | within 5 bpm | MAE with gate | coverage | area, SNR gate | area, oracle | first reading, s | first kept reading, s |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for length, v in r["lengths"].items():
        lines.append(f"| {length} | {v['windows']} | {v['mae']:.2f} | {v['within5']:.1%} | {v['mae_snr75']:.2f} | "
                     f"{v['coverage_snr75']:.1%} | {v['aurc_snr']:.2f} | {v['aurc_oracle']:.2f} | "
                     f"{v['first_reading_s']:.1f} | {v['first_accepted_s']:.1f} |")
    if r["own"]:
        lines += ["", "## Own recordings", "",
                  "Share of the windows the SNR gate would keep with the thresholds found on UBFC "
                  + ", ".join(f"({t:.0%} target: {thr:.2f} dB)" for t, thr in r["snr_threshold_for_target"].items())
                  + ".", "",
                  "| Recording | windows | median SNR | median forehead-cheeks gap | median POS-CHROM gap | "
                  + " | ".join(f"kept, {t:.0%} threshold" for t in TARGETS) + " | kept, SNR > 0 dB |",
                  "|---|---|---|---|---|" + "---|" * len(TARGETS) + "---|"]
        for path, v in r["own"].items():
            name = Path(path).parent.name
            kept = " | ".join(f"{v['coverage_at_ubfc_threshold'][t]:.1%}" for t in TARGETS)
            lines.append(f"| {name} | {v['windows']} | {v['median_snr']:.2f} dB | "
                         f"{v['median_region_disagreement']:.1f} bpm | {v['median_method_disagreement']:.1f} bpm | "
                         f"{kept} | {v['coverage_fixed_snr'][0.0]:.1%} |")
    (OUT / "gate_summary.md").write_text("\n".join(lines) + "\n")


def _figure(r: dict) -> None:
    """Two panels with one y scale each: MAE against coverage (10 s windows), MAE against window length."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text, muted, grid = "#191919", "#666666", "#e6e6e6"
    series = {"snr": ("SNR", "#257de0"), "peak_ratio": ("peak ratio", "#f47230"),
              "method_agreement": ("POS-CHROM agreement", "#00b894"),
              "region_agreement": ("forehead-cheeks agreement", "#f2a600")}
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": muted, "axes.labelcolor": text,
                         "xtick.color": muted, "ytick.color": muted, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.35, 1]})

    cov = [c * 100 for c in COVERAGES]
    for g, (label, colour) in series.items():
        y = [r["curves"][g][float(c)]["mae"] for c in COVERAGES]
        a.plot(cov, y, color=colour, lw=2, label=label)
    oracle = [r["curves"]["oracle"][float(c)]["mae"] for c in COVERAGES]
    a.plot(cov, oracle, color=muted, lw=1.5, ls="--", label="oracle (true error)")
    a.axhline(r["mae_all"], color=muted, lw=1.5, ls=":", label="no gate")
    a.set_xlabel("coverage: share of windows kept, %")
    a.set_ylabel("MAE of the kept windows, bpm")
    a.set_title(f"POS, {MAIN_LENGTH} s windows, UBFC-rPPG ({r['subjects']} subjects)", color=text, loc="left")
    a.set_xlim(10, 100)
    a.set_ylim(0, None)
    a.legend(frameon=False, loc="center left", bbox_to_anchor=(0.01, 0.33), fontsize=9)

    lengths = list(r["lengths"])
    no_gate = [r["lengths"][k]["mae"] for k in lengths]
    gated = [r["lengths"][k]["mae_snr75"] for k in lengths]
    b.plot(lengths, no_gate, color=muted, lw=2, marker="o", ms=8, label="all windows")
    b.plot(lengths, gated, color="#257de0", lw=2, marker="o", ms=8, label="SNR gate, about 75 % kept")
    b.annotate("all windows", (lengths[-1], no_gate[-1]), xytext=(4, 6), textcoords="offset points", color=text)
    b.annotate("SNR gate", (lengths[-1], gated[-1]), xytext=(4, -14), textcoords="offset points", color=text)
    b.set_xlabel("window length, s (= time to the first reading)")
    b.set_ylabel("MAE, bpm")
    b.set_title("Window length", color=text, loc="left")
    b.set_ylim(0, None)
    b.set_xlim(3, 23)
    b.set_xticks(lengths)
    b.legend(frameon=False, loc="lower left", fontsize=9)
    for ax in (a, b):
        ax.grid(axis="y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "gate.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "report"
    if stage == "traces":
        traces()
    elif stage == "windows":
        windows()
    elif stage == "report":
        report([Path(p) for p in sys.argv[2:]])
    else:
        raise SystemExit(f"unknown stage {stage}")
