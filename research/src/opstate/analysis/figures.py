"""The five figures of the analysis, as image files for the written report (English or Ukrainian)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from opstate.analysis import stats  # noqa: E402
from opstate.analysis.table import CHANNELS, CONTROLS, DRONE, LABELS  # noqa: E402

TEXT, DIM, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
# where a signal comes from: the colour of its marks in every figure
SOURCE_COLOUR = {"face": "#257de0", "controls": "#f47230", "drone": "#00b894"}
NEUTRAL = "#8a8a8a"
LEVEL_COLOUR = {"easy": "#84b9f3", "medium": "#257de0", "hard": "#0f4a96"}        # one hue, light to dark
LEVEL_MARKER = {"easy": "o", "medium": "s", "hard": "^"}
DIVERGING = LinearSegmentedColormap.from_list("blue_red", ["#1757ac", "#6aabf1", "#efefef", "#f08f8f", "#c5302f"])
CURVES = ["gaze_dispersion", "blinks", "head_distance", "strain", "vit_happiness", "stick_rate", "speed", "wobble"]
HORIZONS = (1, 2, 3, 5, 8, 12, 20)
BINS = 6

UK_LABELS = {
    "blinks": "моргання", "eyes_closed": "заплющені очі", "gaze_dispersion": "розкид погляду",
    "gaze_h": "погляд ліворуч-праворуч", "gaze_v": "погляд угору-вниз", "head_speed": "швидкість голови",
    "head_yaw": "поворот голови", "head_pitch": "нахил голови", "head_distance": "відстань до екрана",
    "body_motion": "рух тіла", "strain": "напруга обличчя", "vit_neutral": "нейтральність (ViT)",
    "vit_happiness": "радість (ViT)", "vit_surprise": "подив (ViT)", "vit_sadness": "смуток (ViT)",
    "vit_anger": "гнів (ViT)", "vit_fear": "страх (ViT)", "mini_xception_neutral": "нейтральність (mini-Xception)",
    "mini_xception_happiness": "радість (mini-Xception)", "mini_xception_sadness": "смуток (mini-Xception)",
    "mini_xception_anger": "гнів (mini-Xception)", "mini_xception_fear": "страх (mini-Xception)",
    "pos_hr": "частота пульсу", "pos_snr": "якість сигналу пульсу", "stick_rate": "швидкість стіків",
    "stick_deflection": "відхилення стіків", "stick_reversals": "реверси стіків", "buttons": "натискання кнопок",
    "speed": "швидкість польоту", "wobble": "хитання дрона", "height": "висота", "route_dev": "відстань від маршруту",
    "hit": "удари об об'єкти", "gate_miss": "пропущені ворота", "upset": "втрати керування",
    "bad_answer": "хибні відповіді", "error": "усі помилки", "flying_error": "будь-яка помилка польоту",
}
WORDS = {
    "en": {
        "eyes": "Eyes", "head": "Head and body", "expression": "Expression", "pulse": "Pulse (below the quality limit)",
        "controls": "Controls", "drone": "Drone motion",
        "src_face": "face camera", "src_controls": "control inputs", "src_drone": "motion of the drone",
        "easy": "easy", "medium": "medium", "hard": "hard",
        "m_level": "level only", "m_face": "face", "m_controls": "controls", "m_face + controls": "face + controls",
        "m_drone": "drone motion", "m_all": "all together",
        "f1_title": "Signals in the {b} s before a moment against errors in the {a} s after it",
        "f1_sub": "Rank correlation inside one difficulty level; bold with a dot: the 95 % interval excludes zero.\n"
                  "Moments with an error in the {g} s before are left out. {n} moments, {f} of them with a face recording.",
        "f1_bar": "correlation", "events": "{n} events",
        "f2_title": "Which signals announce a hit: correlation with a hit in the next {a} s",
        "f2_x": "rank correlation with a hit in the next {a} s (signal from the {b} s before)",
        "f2_in": "inside one level, with 95 % interval", "f2_plain": "all levels together",
        "f3_title": "Signals around a hit on an object ({n} hits after at least {g} s without errors)",
        "f3_x": "seconds from the hit", "f3_y": "change against 10 to 6 s before, in standard deviations",
        "f3_after": "after the hit", "f3_band": "mean and 95 % interval",
        "f4_title": "Predicting a hit {a} s ahead from the {b} s before, on flights the model has not seen",
        "f4_a": "a. Predicted risk and what happened\n({m})", "f4_ax": "predicted risk of a hit",
        "f4_ay": "share of moments followed by a hit", "f4_ideal": "perfect prediction", "f4_bins": "sixths of the moments, by risk",
        "f4_b": "b. Residuals: happened minus predicted\n", "f4_by": "residual",
        "f4_c": "c. How far ahead the signals carry", "f4_cx": "look-ahead, s", "f4_cy": "AUC",
        "f4_d": "d. Sources compared at {a} s", "f4_dx": "AUC with 95 % interval", "chance": "chance",
        "f5_title": "Errors of a flight and how the pilot rated it ({n} rated flights)",
        "f5_x": "errors per minute of flight", "f5_stress": "stress, 0 to 100", "f5_tlx": "NASA-TLX, 0 to 100",
        "f5_res": "residual", "f5_fit": "straight-line fit with 95 % band", "f5_level": "level",
        "f5_rho": "Spearman ρ = {r:.2f} ({lo:.2f} to {hi:.2f})",
    },
    "uk": {
        "eyes": "Очі", "head": "Голова і тіло", "expression": "Вираз обличчя", "pulse": "Пульс (нижче межі якості)",
        "controls": "Керування", "drone": "Рух дрона",
        "src_face": "камера обличчя", "src_controls": "керування", "src_drone": "рух дрона",
        "easy": "легкий", "medium": "середній", "hard": "складний",
        "m_level": "лише рівень", "m_face": "обличчя", "m_controls": "керування", "m_face + controls": "обличчя + керування",
        "m_drone": "рух дрона", "m_all": "усе разом",
        "f1_title": "Сигнали за {b} с до моменту і помилки за {a} с після нього",
        "f1_sub": "Рангова кореляція в межах одного рівня складності; жирним із крапкою: 95 % інтервал не містить нуля.\n"
                  "Моменти з помилкою за {g} с до них вилучено. Моментів: {n}, із записом обличчя: {f}.",
        "f1_bar": "кореляція", "events": "подій: {n}",
        "f2_title": "Які сигнали передують удару: кореляція з ударом у наступні {a} с",
        "f2_x": "рангова кореляція з ударом у наступні {a} с (сигнал за {b} с до моменту)",
        "f2_in": "у межах одного рівня, з 95 % інтервалом", "f2_plain": "усі рівні разом",
        "f3_title": "Сигнали навколо удару об об'єкт ({n} ударів після щонайменше {g} с без помилок)",
        "f3_x": "секунди від удару", "f3_y": "зміна відносно 10–6 с до удару, у стандартних відхиленнях",
        "f3_after": "після удару", "f3_band": "середнє і 95 % інтервал",
        "f4_title": "Прогноз удару на {a} с уперед за {b} с до моменту, на польотах, яких модель не бачила",
        "f4_a": "а. Прогнозований ризик і те, що сталося\n({m})", "f4_ax": "прогнозований ризик удару",
        "f4_ay": "частка моментів, після яких був удар", "f4_ideal": "ідеальний прогноз", "f4_bins": "шості частини моментів за ризиком",
        "f4_b": "б. Залишки: сталося мінус прогноз\n", "f4_by": "залишок",
        "f4_c": "в. Як далеко вперед діють сигнали", "f4_cx": "горизонт прогнозу, с", "f4_cy": "AUC",
        "f4_d": "г. Порівняння джерел на {a} с", "f4_dx": "AUC з 95 % інтервалом", "chance": "випадковість",
        "f5_title": "Помилки польоту і його оцінка пілотом ({n} оцінених польотів)",
        "f5_x": "помилок за хвилину польоту", "f5_stress": "стрес, 0–100", "f5_tlx": "NASA-TLX, 0–100",
        "f5_res": "залишок", "f5_fit": "лінійна регресія з 95 % смугою", "f5_level": "рівень",
        "f5_rho": "ρ Спірмена = {r:.2f} ({lo:.2f} … {hi:.2f})",
    },
}


def source_of(channel: str) -> str:
    return channel if channel in ("controls", "drone") else "face"


class Figures:
    def __init__(self, seconds: pd.DataFrame, ratings: pd.DataFrame | None, out: Path, lang: str = "en",
                 bootstraps: int = stats.BOOTSTRAPS):
        self.seconds, self.ratings, self.out, self.lang, self.n = seconds, ratings, Path(out), lang, bootstraps
        self.out.mkdir(parents=True, exist_ok=True)
        self.w = WORDS[lang]
        self.label = (UK_LABELS if lang == "uk" else LABELS).get
        self.samples = stats.samples(seconds)
        self.numbers: dict = {}
        plt.rcParams.update({
            "font.size": 8.5, "font.family": "DejaVu Sans", "text.color": TEXT, "axes.labelcolor": TEXT,
            "axes.edgecolor": "#c8c8c8", "axes.linewidth": 0.8, "xtick.color": DIM, "ytick.color": DIM,
            "xtick.labelcolor": TEXT, "ytick.labelcolor": TEXT, "axes.titlesize": 9, "axes.titleweight": "bold",
            "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
            "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
            "legend.frameon": False, "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE,
            "savefig.dpi": 220, "figure.dpi": 110,
        })

    def t(self, key: str, **values) -> str:
        return self.w[key].format(**values) if values else self.w[key]

    def save(self, fig, name: str) -> Path:
        path = self.out / f"{name}.png"
        fig.savefig(path, bbox_inches="tight", pad_inches=0.15)
        plt.close(fig)
        return path

    def windows(self) -> dict:
        return {"b": stats.LOOK_BACK, "a": stats.LOOK_AHEAD, "g": stats.LOOK_BACK + stats.GUARD}

    # ------------------------------------------------------------ 1 and 2: signals against outcomes
    def signal_table(self) -> pd.DataFrame:
        if not hasattr(self, "_signals"):
            self._signals = stats.signal_table(self.samples, n=self.n)
            self._signals.to_csv(self.out / "signals.csv", index=False)
        return self._signals

    def heatmap(self) -> Path:
        table = self.signal_table()
        rows = [(c, s) for c, names in CHANNELS.items() for s in names if (table.signal == s).any()]
        r = np.full((len(rows), len(stats.OUTCOMES)), np.nan)
        sure = np.zeros_like(r, dtype=bool)
        for i, (_, signal) in enumerate(rows):
            for j, outcome in enumerate(stats.OUTCOMES):
                cell = table[(table.signal == signal) & (table.outcome == outcome)]
                if len(cell):
                    r[i, j] = cell.r.iloc[0]
                    sure[i, j] = cell.low.iloc[0] > 0 or cell.high.iloc[0] < 0
        clean = self.samples[self.samples.clean]
        fig, ax = plt.subplots(figsize=(7.0, 0.27 * len(rows) + 2.0))
        limit = 0.5
        image = ax.imshow(r, cmap=DIVERGING, vmin=-limit, vmax=limit, aspect="auto")
        ax.grid(False)
        for i in range(len(rows)):
            for j in range(len(stats.OUTCOMES)):
                if np.isfinite(r[i, j]):
                    dark = abs(r[i, j]) > 0.33
                    ax.text(j, i, f"{r[i, j]:+.2f}" + (" •" if sure[i, j] else ""), ha="center", va="center",
                            fontsize=7.5, color="white" if dark else (TEXT if sure[i, j] else DIM),
                            fontweight="bold" if sure[i, j] else "normal")
        ax.set_xticks(range(len(stats.OUTCOMES)))
        ax.set_xticklabels([f"{self.label(o)}\n" + self.t("events", n=int(clean[f"{o}_now"].sum()))
                            for o in stats.OUTCOMES], fontsize=7.5)
        ax.xaxis.tick_top()
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([self.label(s) for _, s in rows])
        ax.tick_params(length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
        edges = [i for i in range(1, len(rows)) if rows[i][0] != rows[i - 1][0]]
        for e in edges:                                             # a gap in the surface colour between channels
            ax.axhline(e - 0.5, color=SURFACE, linewidth=5)
        for j in range(1, len(stats.OUTCOMES)):
            ax.axvline(j - 0.5, color=SURFACE, linewidth=1.5)
        for i in range(1, len(rows)):
            ax.axhline(i - 0.5, color=SURFACE, linewidth=1.0, zorder=1)
        starts = [0, *edges]
        for start, end in zip(starts, [*edges, len(rows)], strict=True):
            ax.text(1.02, (start + end - 1) / 2, self.t(rows[start][0]), transform=ax.get_yaxis_transform(),
                    va="center", ha="left", fontsize=7.5, color=DIM, rotation=0)
        bar = fig.colorbar(image, ax=ax, orientation="horizontal", fraction=0.025, pad=0.02, aspect=40)
        bar.set_label(self.t("f1_bar"), fontsize=7.5)
        bar.outline.set_visible(False)
        bar.ax.tick_params(labelsize=7.5, length=2)
        fig.suptitle(self.t("f1_title", **self.windows()), x=0.02, y=1.0, ha="left", fontsize=10, fontweight="bold")
        fig.text(0.02, 0.975, self.t("f1_sub", **self.windows(), n=len(clean), f=int(clean.has_face.sum())),
                 ha="left", va="top", fontsize=7.5, color=DIM)
        fig.subplots_adjust(top=1 - 1.25 / fig.get_figheight(), right=0.74)
        return self.save(fig, "fig1_heatmap")

    def ranking(self) -> Path:
        table = self.signal_table()
        hit = table[table.outcome == "hit"]
        order = []
        for channel in CHANNELS:
            part = hit[hit.channel == channel].sort_values("r", key=np.abs, ascending=False)
            order += [(channel, row) for row in part.itertuples()]
        fig, ax = plt.subplots(figsize=(7.0, 0.245 * len(order) + 1.9))
        y, ticks, names, heads = 0.0, [], [], []
        previous = None
        for channel, row in order:
            if channel != previous:
                y += 0.9 if previous else 0.0
                heads.append((y - 0.55, self.t(channel)))
                y += 0.45
                previous = channel
            colour = SOURCE_COLOUR[source_of(channel)]
            ax.plot([row.low, row.high], [y, y], color=colour, linewidth=2, solid_capstyle="round", zorder=2)
            ax.plot(row.r, y, "o", color=colour, markersize=6.5, markeredgecolor=SURFACE, markeredgewidth=1.2, zorder=3)
            ax.plot(row.r_plain, y, "o", markerfacecolor=SURFACE, markeredgecolor=NEUTRAL, markersize=4.2,
                    markeredgewidth=1.0, zorder=2.5)
            ticks.append(y)
            names.append(self.label(row.signal))
            y += 1.0
        ax.axvline(0, color="#9a9a9a", linewidth=0.9, zorder=1)
        ax.set_yticks(ticks)
        ax.set_yticklabels(names)
        for at, text in heads:
            ax.text(-0.01, at, text, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8,
                    fontweight="bold", color=TEXT)
        ax.set_ylim(y - 0.4, -1.2)
        span = max(0.6, float(np.nanmax(np.abs(hit[["low", "high"]].to_numpy()))) + 0.05)
        ax.set_xlim(-span, span)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_xlabel(self.t("f2_x", **self.windows()))
        handles = [Line2D([], [], color=SOURCE_COLOUR[k], marker="o", markersize=6.5, linewidth=2,
                          markeredgecolor=SURFACE, label=self.t(f"src_{k}")) for k in SOURCE_COLOUR]
        handles += [Line2D([], [], color="none", marker="o", markerfacecolor=TEXT, markeredgecolor=SURFACE, markersize=6.5,
                           label=self.t("f2_in")),
                    Line2D([], [], color="none", marker="o", markerfacecolor=SURFACE, markeredgecolor=NEUTRAL,
                           markersize=4.2, label=self.t("f2_plain"))]
        first = ax.legend(handles=handles[:3], loc="lower left", bbox_to_anchor=(-0.56, 1.028), ncol=3, fontsize=7.5,
                          columnspacing=1.4, handletextpad=0.5, borderaxespad=0)
        ax.add_artist(first)
        ax.legend(handles=handles[3:], loc="lower left", bbox_to_anchor=(-0.56, 1.0), ncol=2, fontsize=7.5,
                  columnspacing=1.4, handletextpad=0.3, borderaxespad=0)
        fig.suptitle(self.t("f2_title", **self.windows()), x=0.02, y=1.0, ha="left", fontsize=10, fontweight="bold")
        fig.subplots_adjust(top=1 - 0.85 / fig.get_figheight(), left=0.36)
        top = hit.sort_values("r", key=np.abs, ascending=False).head(8)
        self.numbers["ranking_top"] = [
            {"signal": r.signal, "channel": r.channel, "r": round(r.r, 3), "low": round(r.low, 3), "high": round(r.high, 3)}
            for r in top.itertuples()]
        return self.save(fig, "fig2_ranking")

    # ------------------------------------------------------------ 3: around a hit
    def around_hit(self, before: int = 10, after: int = 8) -> Path:
        d = self.seconds[self.seconds.errors_known]
        quiet = stats.LOOK_BACK + stats.GUARD
        scale = d[CURVES].std()
        curves, owners = {c: [] for c in CURVES}, []
        for (user, attempt), g in d.groupby(["user", "attempt"], sort=False):
            g = g.reset_index(drop=True)
            earlier = g.error.rolling(quiet, min_periods=1).sum().shift(1).fillna(0)
            for at in np.flatnonzero((g.hit > 0) & (earlier == 0) & (g.index >= before)):
                index = np.arange(at - before, at + after + 1)
                inside = index < len(g)
                for c in CURVES:
                    values = np.full(len(index), np.nan)
                    values[inside] = g[c].to_numpy(dtype=float)[index[inside]]
                    curves[c].append((values - np.nanmean(values[:5])) / scale[c])
                owners.append(f"{user}/{attempt}")
        owners = np.array(owners)
        x = np.arange(-before, after + 1)
        fig, axes = plt.subplots(2, 4, figsize=(7.2, 4.3), sharex=True, sharey=True)
        for ax, c in zip(axes.ravel(), CURVES, strict=True):
            data = np.array(curves[c])
            channel = next(k for k, names in CHANNELS.items() if c in names)
            colour = SOURCE_COLOUR[source_of(channel)]
            seen = np.isfinite(data).any(axis=1)
            data, own = data[seen], owners[seen]
            mean = np.nanmean(data, axis=0)
            means = np.array([np.nanmean(data[i], axis=0) for i in _resamples(own, min(self.n, 500))])   # by attempt
            low, high = np.nanpercentile(means, [2.5, 97.5], axis=0)
            ax.axvspan(0, after + 0.5, color="#f1f1f1", zorder=0)
            ax.axhline(0, color="#b5b5b5", linewidth=0.8, zorder=1)
            ax.axvline(0, color=TEXT, linewidth=0.9, zorder=1)
            ax.fill_between(x, low, high, color=colour, alpha=0.16, linewidth=0, zorder=2)
            ax.plot(x, mean, color=colour, linewidth=2, solid_capstyle="round", zorder=3)
            ax.set_title(self.label(c), fontsize=8.5, fontweight="bold")
            ax.set_xlim(-before, after + 0.5)
            ax.set_xticks([-10, -5, 0, 5])
            ax.grid(axis="x", visible=False)
        axes[0, 0].text(0.3, 0.97, self.t("f3_after"), transform=axes[0, 0].get_xaxis_transform(), fontsize=7,
                        color=DIM, va="top")
        fig.supxlabel(self.t("f3_x"), fontsize=8.5, y=0.085)
        fig.supylabel(self.t("f3_y"), fontsize=8.5, x=0.02)
        handles = [Patch(facecolor=SOURCE_COLOUR[k], label=self.t(f"src_{k}")) for k in SOURCE_COLOUR]
        handles.append(Line2D([], [], color=NEUTRAL, linewidth=2, label=self.t("f3_band")))
        fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, -0.01))
        fig.suptitle(self.t("f3_title", n=len(owners), g=quiet), x=0.02, y=0.995, ha="left", fontsize=10,
                     fontweight="bold")
        fig.subplots_adjust(top=0.88, bottom=0.17, left=0.09, right=0.99, wspace=0.12, hspace=0.3)
        self.numbers["isolated_hits"] = int(len(owners))
        return self.save(fig, "fig3_around_hit")

    # ------------------------------------------------------------ 4: the regression
    def regression(self, shown: str = "face + controls") -> Path:
        scores, held = stats.model_scores(self.samples, n=self.n)
        scores.to_csv(self.out / "models.csv", index=False)
        s, risk = held["samples"], held["risk"][shown]
        y, groups = s.hit.to_numpy(dtype=bool), s.group.to_numpy()
        edges = np.quantile(risk, np.linspace(0, 1, BINS + 1))
        which = np.clip(np.searchsorted(edges, risk, side="right") - 1, 0, BINS - 1)
        predicted = np.array([risk[which == b].mean() for b in range(BINS)])
        observed = np.array([y[which == b].mean() for b in range(BINS)])

        def shares(index):
            return [y[index][which[index] == b].mean() if (which[index] == b).any() else np.nan for b in range(BINS)]
        boots = np.array([shares(i) for i in _resamples(groups, min(self.n, 1000))])
        low, high = np.nanpercentile(boots, [2.5, 97.5], axis=0)

        rows = []
        for horizon in HORIZONS:
            sm = stats.samples(self.seconds, look_ahead=horizon)
            sm = sm[sm.clean & sm.has_face].reset_index(drop=True)
            for name in ("face", "controls", "drone", "level"):
                r = stats.held_out(sm, stats.MODELS[name])
                rows.append({"look_ahead": horizon, "model": name, "auc": stats.auc(r, sm.hit.to_numpy(dtype=bool)),
                             "samples": len(sm), "positive": int(sm.hit.sum())})
        horizon_table = pd.DataFrame(rows)
        horizon_table.to_csv(self.out / "horizons.csv", index=False)

        colour = {"face": SOURCE_COLOUR["face"], "controls": SOURCE_COLOUR["controls"], "drone": SOURCE_COLOUR["drone"],
                  "level": NEUTRAL, "face + controls": "#4d4d4d", "all": "#4d4d4d"}
        fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.2))
        a, b, c, d = axes.ravel()
        top = max(high.max(), predicted.max()) * 1.12
        a.plot([0, top], [0, top], color="#9a9a9a", linewidth=0.9, label=self.t("f4_ideal"), zorder=1)
        a.errorbar(predicted, observed, yerr=[observed - low, high - observed], fmt="none", ecolor=SOURCE_COLOUR["face"],
                   elinewidth=1.6, capsize=0, zorder=2)
        a.plot(predicted, observed, "o", color=SOURCE_COLOUR["face"], markersize=7, markeredgecolor=SURFACE,
               markeredgewidth=1.3, label=self.t("f4_bins"), zorder=3)
        a.set_xlim(0, top)
        a.set_ylim(0, top)
        a.set_xlabel(self.t("f4_ax"))
        a.set_ylabel(self.t("f4_ay"))
        a.set_title(self.t("f4_a", m=self.t(f"m_{shown}")))
        a.legend(loc="upper left", fontsize=7.5)

        residual = observed - predicted
        b.axhline(0, color="#9a9a9a", linewidth=0.9, zorder=1)
        b.errorbar(predicted, residual, yerr=[observed - low, high - observed], fmt="none", ecolor=SOURCE_COLOUR["face"],
                   elinewidth=1.6, zorder=2)
        b.plot(predicted, residual, "o", color=SOURCE_COLOUR["face"], markersize=7, markeredgecolor=SURFACE,
               markeredgewidth=1.3, zorder=3)
        bound = max(np.abs(low - predicted).max(), np.abs(high - predicted).max()) * 1.15
        b.set_ylim(-bound, bound)
        b.set_xlim(0, top)
        b.set_xlabel(self.t("f4_ax"))
        b.set_ylabel(self.t("f4_by"))
        b.set_title(self.t("f4_b"))

        for name in ("level", "face", "controls", "drone"):
            part = horizon_table[horizon_table.model == name]
            c.plot(part.look_ahead, part.auc, "-o", color=colour[name], linewidth=2, markersize=5.5,
                   markeredgecolor=SURFACE, markeredgewidth=1.0, label=self.t(f"m_{name}"), zorder=3 if name != "level" else 2)
        c.axhline(0.5, color="#9a9a9a", linewidth=0.9, zorder=1)
        c.text(HORIZONS[0], 0.505, self.t("chance"), ha="left", va="bottom", fontsize=7, color=DIM)
        c.set_xscale("log")
        c.set_xticks(HORIZONS)
        c.set_xticklabels([str(h) for h in HORIZONS])
        c.minorticks_off()
        c.set_ylim(0.3, 0.85)
        c.set_xlabel(self.t("f4_cx"))
        c.set_ylabel(self.t("f4_cy"))
        c.set_title(self.t("f4_c"))
        c.legend(loc="lower left", fontsize=7.5, ncol=2, columnspacing=1.0)

        for i, row in enumerate(scores.itertuples()):
            d.plot([row.low, row.high], [i, i], color=colour[row.model], linewidth=2, solid_capstyle="round", zorder=2)
            d.plot(row.auc, i, "o", color=colour[row.model], markersize=7, markeredgecolor=SURFACE, markeredgewidth=1.3,
                   zorder=3)
            d.text(row.high + 0.012, i, f"{row.auc:.2f}", va="center", fontsize=7.5, color=TEXT)
        d.axvline(0.5, color="#9a9a9a", linewidth=0.9, zorder=1)
        d.text(0.493, -0.5, self.t("chance"), fontsize=7, color=DIM, va="top", ha="right")
        d.set_yticks(range(len(scores)))
        d.set_yticklabels([self.t(f"m_{m}") for m in scores.model])
        d.set_ylim(len(scores) - 0.4, -0.6)
        d.set_xlim(0.3, 0.9)
        d.grid(axis="y", visible=False)
        d.tick_params(axis="y", length=0)
        d.set_xlabel(self.t("f4_dx"))
        d.set_title(self.t("f4_d", **self.windows()))
        fig.suptitle(self.t("f4_title", **self.windows()), x=0.02, y=0.995, ha="left", fontsize=10, fontweight="bold")
        fig.subplots_adjust(top=0.875, hspace=0.46, wspace=0.52, left=0.1, right=0.98, bottom=0.08)
        self.numbers["models"] = scores.round(3).to_dict("records")
        self.numbers["calibration"] = {"model": shown, "predicted": predicted.round(4).tolist(),
                                       "observed": observed.round(4).tolist()}
        self.numbers["horizons"] = horizon_table.round(3).to_dict("records")
        weights = stats.fitted_weights(self.samples, stats.MODELS[shown]).sort_values(key=np.abs, ascending=False)
        self.numbers["weights"] = weights.round(3).head(10).to_dict()
        return self.save(fig, "fig4_regression")

    # ------------------------------------------------------------ 5: errors and ratings per flight
    def flights(self) -> Path | None:
        if self.ratings is None or not len(self.ratings):
            return None
        d = self.seconds[self.seconds.counted & self.seconds.errors_known]
        per = d.groupby(["user", "flight"]).agg(errors=("error", "sum"), seconds=("sec", "size")).reset_index()
        per["rate"] = per.errors / per.seconds * 60
        f = self.ratings.merge(per, on=["user", "flight"], how="inner")
        if len(f) < 4:
            return None
        fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.0), sharex=True, gridspec_kw={"height_ratios": [3, 1.25]})
        result = {}
        for column, (key, label) in enumerate((("stress", "f5_stress"), ("tlx_raw", "f5_tlx"))):
            top, low = axes[0, column], axes[1, column]
            x, y = f.rate.to_numpy(dtype=float), f[key].to_numpy(dtype=float)
            slope, cut = np.polyfit(x, y, 1)
            grid = np.linspace(0, x.max() * 1.08, 60)
            rng = np.random.default_rng(0)
            lines, rhos = [], []
            for _ in range(2000):
                i = rng.integers(0, len(x), len(x))
                if np.ptp(x[i]) > 0:
                    lines.append(np.polyval(np.polyfit(x[i], y[i], 1), grid))
                    rhos.append(spearmanr(x[i], y[i])[0])
            band = np.percentile(lines, [2.5, 97.5], axis=0)
            rho = spearmanr(x, y)[0]
            rho_low, rho_high = np.nanpercentile(rhos, [2.5, 97.5])
            top.fill_between(grid, band[0], band[1], color=NEUTRAL, alpha=0.16, linewidth=0, zorder=1)
            top.plot(grid, slope * grid + cut, color="#4d4d4d", linewidth=2, zorder=2,
                     label=self.t("f5_fit") if column == 0 else None)
            fitted = slope * x + cut
            for level in ("easy", "medium", "hard"):
                m = (f.level == level).to_numpy()
                if not m.any():
                    continue
                style = {"marker": LEVEL_MARKER[level], "color": LEVEL_COLOUR[level], "markersize": 8, "linestyle": "none",
                         "markeredgecolor": SURFACE, "markeredgewidth": 1.3, "zorder": 3}
                top.plot(x[m], y[m], label=self.t(level) if column == 0 else None, **style)
                low.plot(x[m], (y - fitted)[m], **style)
            for k, (xi, yi, number) in enumerate(sorted(zip(x, y, f.flight, strict=True)) if column == 0 else []):
                top.annotate(str(int(number)), (xi, yi), xytext=(6, 5) if k % 2 == 0 else (-6, -11),
                             ha="left" if k % 2 == 0 else "right", textcoords="offset points", fontsize=7, color=DIM)
            for xi, ri in zip(x, y - fitted, strict=True):
                low.plot([xi, xi], [0, ri], color="#b5b5b5", linewidth=1.0, zorder=2)
            low.axhline(0, color="#9a9a9a", linewidth=0.9, zorder=1)
            top.set_ylim(-5, 105)
            top.set_xlim(0, grid[-1])
            top.set_ylabel(self.t(label))
            top.set_title(self.t("f5_rho", r=rho, lo=rho_low, hi=rho_high), fontsize=8.5, fontweight="normal")
            low.set_ylabel(self.t("f5_res"))
            low.set_xlabel(self.t("f5_x"))
            bound = max(25.0, float(np.abs(y - fitted).max()) * 1.2)
            low.set_ylim(-bound, bound)
            result[key] = {"rho": round(float(rho), 3), "low": round(float(rho_low), 3), "high": round(float(rho_high), 3),
                           "slope": round(float(slope), 2), "intercept": round(float(cut), 1),
                           "residual_sd": round(float(np.std(y - fitted, ddof=2)), 1)}
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, 0.0))
        fig.suptitle(self.t("f5_title", n=len(f)), x=0.02, y=0.995, ha="left", fontsize=10, fontweight="bold")
        fig.subplots_adjust(top=0.89, hspace=0.12, wspace=0.26, left=0.09, right=0.98, bottom=0.16)
        self.numbers["flights"] = {"n": int(len(f)), **result}
        return self.save(fig, "fig5_flights")

    def all(self) -> list[Path]:
        made = [self.heatmap(), self.ranking(), self.around_hit(), self.regression(), self.flights()]
        return [p for p in made if p]


def _resamples(groups: np.ndarray, n: int, seed: int = 0):
    rng = np.random.default_rng(seed)
    names = np.unique(groups)
    rows = {g: np.flatnonzero(groups == g) for g in names}
    for _ in range(n):
        yield np.concatenate([rows[g] for g in rng.choice(names, len(names))])


__all__ = ["CONTROLS", "DRONE", "Figures"]
