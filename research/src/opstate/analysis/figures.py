"""The figures of the analysis, as image files for the written report (English or Ukrainian).

Monochrome report style: Times New Roman, a full black frame with inward ticks on all four sides and
intermediate divisions, a faint dotted grid; series told apart by black dash patterns and marker
shapes, greys only for reference lines and intervals. No titles inside the images: the report puts
numbered captions under them.
"""

from __future__ import annotations

import re
import textwrap
from math import ceil, floor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.ticker import MultipleLocator, NullLocator  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from opstate.analysis import stats  # noqa: E402
from opstate.analysis.table import CHANNELS, CONTROLS, DRONE, LABELS  # noqa: E402

INK, GREY, LIGHT, BAND = "#000000", "#6e6e6e", "#a0a0a0", "#dcdcdc"
CM = 1 / 2.54
WIDTH, WIDE = 15 * CM, 16.5 * CM            # a figure across the text; a wide figure of several panels
DASH = (0, (5, 3))                          # reference lines: zero, chance
STYLE = {
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 10, "axes.titlesize": 10, "axes.titleweight": "normal", "axes.titlelocation": "center",
    "axes.labelsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK, "xtick.color": INK, "ytick.color": INK,
    "xtick.labelcolor": INK, "ytick.labelcolor": INK, "axes.linewidth": 0.6,
    "axes.spines.top": True, "axes.spines.right": True, "axes.grid": True, "axes.axisbelow": True,
    "grid.color": LIGHT, "grid.linestyle": ":", "grid.linewidth": 0.5,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.minor.visible": True, "ytick.minor.visible": True,
    "xtick.major.size": 3.5, "ytick.major.size": 3.5, "xtick.minor.size": 1.8, "ytick.minor.size": 1.8,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.45, "ytick.minor.width": 0.45,
    "lines.linewidth": 1.0, "lines.markersize": 4.5, "lines.markeredgewidth": 0.7,
    "legend.frameon": True, "legend.fancybox": False, "legend.edgecolor": INK, "legend.framealpha": 1,
    "patch.linewidth": 0.5, "figure.facecolor": "white", "savefig.facecolor": "white",
    "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "savefig.dpi": 300, "figure.dpi": 100,
}
# where a signal comes from: the marker of its points in every figure (shape, fill; the edge is black)
SOURCE_MARK = {"face": ("o", INK), "controls": ("s", "white"), "drone": ("D", "white")}
# a model in every figure: line pattern, marker, marker fill, colour of line and marker edge, line width
MODEL_STYLE = {"all": ("-", "o", INK, INK, 1.0), "controls": ("--", "s", "white", INK, 1.0),
               "face": ("-.", "^", "white", INK, 1.0), "drone": (":", "D", "white", INK, 1.0),
               "face + controls": ((0, (9, 2.5)), "p", "white", INK, 1.0), "level": ("-", "x", GREY, GREY, 0.7)}
LEVEL_MARK = {"easy": ("o", "white"), "medium": ("s", LIGHT), "hard": ("^", INK)}
# the heatmaps: the size of a correlation as grey, white at 0 and 55 % grey from |r| = 0.5 on
SHADE = LinearSegmentedColormap.from_list("size_grey", ["#ffffff", "#737373"])
SHADE_TOP = 0.5
# curves around a hit: a row of face signals and a row of control and drone signals, each row on its own scale
CURVES = [["gaze_dispersion", "blinks", "strain", "vit_happiness"], ["stick_rate", "stick_deflection", "speed", "wobble"]]
LEAD_SLOT = 2                       # s: the hit is looked for in a slot of this length
LEADS = (0, 1, 2, 3, 4, 5, 6)       # s from the last signal to the start of the slot
LOOK_BACKS = (2, 3, 5, 8, 12)       # s of signals, compared at the shortest lead
COMPARED = ("face", "controls", "drone", "all")
BINS = 6

UK_LABELS = {
    "blinks": "кліпання", "eyes_closed": "заплющені очі", "gaze_dispersion": "розкид погляду",
    "gaze_h": "погляд ліворуч-праворуч", "gaze_v": "погляд угору-вниз", "head_speed": "швидкість повороту голови",
    "head_yaw": "поворот голови", "head_pitch": "нахил голови", "head_distance": "відстань до камери",
    "body_motion": "рух тіла", "strain": "напруження обличчя", "vit_neutral": "нейтральний вираз (ViT)",
    "vit_happiness": "радість (ViT)", "vit_surprise": "подив (ViT)", "vit_sadness": "сум (ViT)",
    "vit_anger": "гнів (ViT)", "vit_fear": "страх (ViT)", "mini_xception_neutral": "нейтральний вираз (mini-Xception)",
    "mini_xception_happiness": "радість (mini-Xception)", "mini_xception_sadness": "сум (mini-Xception)",
    "mini_xception_anger": "гнів (mini-Xception)", "mini_xception_fear": "страх (mini-Xception)",
    "pos_hr": "частота пульсу", "pos_snr": "якість сигналу пульсу", "stick_rate": "швидкість стіків",
    "stick_deflection": "відхилення стіків", "stick_reversals": "зміни напрямку стіків", "buttons": "натискання кнопок",
    "speed": "швидкість польоту", "wobble": "розгойдування апарата", "height": "висота", "route_dev": "відхилення від маршруту",
    "hit": "зіткнення з предметами", "gate_miss": "пропущені ворота", "upset": "втрати керування",
    "bad_answer": "хибні відповіді", "error": "усі помилки", "flying_error": "будь-яка помилка польоту",
}
# the *_title and *_sub texts are not drawn: they are drafts of the captions under the figures in the report
WORDS = {
    "en": {
        "eyes": "Eyes", "head": "Head and body", "expression": "Expression", "pulse": "Pulse (below the quality limit)",
        "controls": "Controls", "drone": "Drone motion",
        "src_face": "face camera", "src_controls": "control inputs", "src_drone": "motion of the drone",
        "easy": "easy", "medium": "medium", "hard": "hard",
        "m_level": "level only", "m_face": "face", "m_controls": "controls", "m_face + controls": "face +\ncontrols",
        "m_drone": "drone motion", "m_all": "all together",
        "f1_title": "Signals in the {b} s before a moment against errors in the {a} s after it",
        "f1_sub": "Rank correlation inside one difficulty level; bold with an asterisk: the 95 % interval excludes zero.\n"
                  "Moments with an error in the {g} s before are left out. {n} moments, {f} of them with a face recording.",
        "f1_bar": "size of the correlation", "events": "{n} events",
        "f2_title": "Which signals announce a hit: correlation with a hit in the next {a} s",
        "f2_x": "rank correlation with a hit in the next {a} s (signal from the {b} s before)",
        "f2_in": "inside one level, with 95 % interval", "f2_plain": "all levels together",
        "f3_title": "Signals around a hit on an object ({n} hits after at least {g} s without errors)",
        "f3_x": "seconds from the hit", "f3_y": "change against 10 to 6 s before, in standard deviations",
        "f3_after": "after the hit", "f3_band": "mean and 95 % interval",
        "f4_title": "Risk of a hit in the next {a} s, predicted from the {b} s before",
        "f4_sub": "Logistic regression, tested on flights it was not fitted on.",
        "f4_a": "(a) Share of hits:\npredicted and real", "f4_ax": "predicted risk of a hit",
        "f4_ay": "share of moments followed by a hit", "f4_ideal": "perfect prediction", "f4_bins": "sixths of the moments, by risk",
        "f4_b": "(b) Residuals: real minus\npredicted, points", "f4_by": "residual",
        "f4_c": "(c) How far ahead the signals carry", "f4_cx": "look-ahead, s", "f4_cy": "AUC",
        "f4_d": "(d) Sources compared at {a} s", "f4_dx": "AUC with 95 % interval", "chance": "chance",
        "f3_face": "face", "f3_flight": "controls and drone",
        "f4_group": "moments in six equal groups, from the lowest predicted risk to the highest\n(model: {m})",
        "f4_obs": "what happened: share followed by a hit", "f4_pred": "what the model predicted",
        "f4_c2": "(c) Sources\ncompared (AUC)",
        "f6_title": "Each signal at growing distance from the hit",
        "f6_sub": "Rank correlation, inside one level, of the signal over {b} s with a hit that comes the given number of seconds\n"
                  "after the last signal (n: moments followed by such a hit). Bold with an asterisk: the 95 % interval excludes zero.",
        "f6_col": "{a}–{z} s\nn = {n}", "f6_x": "time from the last signal to the hit",
        "f7_title": "Predicting a hit: how early, and from how many seconds of signal",
        "f7_a": "(a) AUC by time to the hit", "f7_b": "(b) F1 by time to the hit",
        "f7_c": "(c) AUC by length of signal", "f7_d": "(d) F1 by length of signal",
        "f7_lead": "time from the last signal to the hit, s", "f7_back": "seconds of signal used (hit in the next {s} s)",
        "f7_always": "warning all the time", "f1": "F1",
        "f5_title": "More errors in a flight, higher ratings of stress and workload ({n} rated flights)",
        "f5_x": "errors per minute of flight", "f5_stress": "stress rating, 0 to 100", "f5_tlx": "workload (NASA-TLX), 0 to 100",
        "f5_res": "distance\nfrom the line", "f5_fit": "straight-line fit with 95 % band", "f5_level": "level",
        "f5_rho": "Spearman ρ = {r:.2f} ({lo:.2f} to {hi:.2f})", "letters": "abcd",
    },
    "uk": {
        "eyes": "Очі", "head": "Голова і тіло", "expression": "Вираз обличчя", "pulse": "Пульс (нижче межі якості)",
        "controls": "Дії", "drone": "Стан апарата",
        "src_face": "обличчя", "src_controls": "дії", "src_drone": "стан апарата",
        "easy": "легкий", "medium": "середній", "hard": "складний",
        "m_level": "лише рівень", "m_face": "обличчя", "m_controls": "дії", "m_face + controls": "обличчя +\nдії",
        "m_drone": "стан апарата", "m_all": "усі сигнали",
        "f1_title": "Сигнали за {b} с до моменту і помилки за {a} с після нього",
        "f1_sub": "Рангова кореляція в межах одного рівня складності; жирним із зірочкою: 95 % інтервал не містить нуля.\n"
                  "Моменти з помилкою за {g} с до них вилучено. Моментів: {n}, із записом обличчя: {f}.",
        "f1_bar": "модуль кореляції", "events": "подій: {n}",
        "f2_title": "Які сигнали передують зіткненню: кореляція із зіткненням у наступні {a} с",
        "f2_x": "рангова кореляція із зіткненням у наступні {a} с (сигнал за {b} с до моменту)",
        "f2_in": "у межах одного рівня, з 95 % довірчим інтервалом", "f2_plain": "усі рівні разом",
        "f3_title": "Сигнали навколо зіткнення ({n} зіткнень після щонайменше {g} с без помилок)",
        "f3_x": "секунди від зіткнення", "f3_y": "зміна відносно рівня від 10 до 6 с перед зіткненням, станд. відхилення",
        "f3_after": "після зіткнення", "f3_band": "середнє і 95 % довірчий інтервал",
        "f4_title": "Ризик зіткнення в наступні {a} с, спрогнозований за попередні {b} с",
        "f4_sub": "Логістична регресія, перевірена на польотах, на яких її не навчали.",
        "f4_a": "а) Частка зіткнень:\nпрогноз і факт", "f4_ax": "прогнозований ризик зіткнення",
        "f4_ay": "частка моментів, після яких було зіткнення", "f4_ideal": "ідеальний прогноз", "f4_bins": "шості частини моментів за ризиком",
        "f4_b": "б) Залишки: факт мінус\nпрогноз, відс. пункти", "f4_by": "залишок",
        "f4_c": "(в) Як далеко вперед діють сигнали", "f4_cx": "горизонт прогнозу, с", "f4_cy": "AUC",
        "f4_d": "(г) Порівняння джерел на {a} с", "f4_dx": "AUC і 95 % довірчий\nінтервал", "chance": "вгадування",
        "f3_face": "обличчя", "f3_flight": "дії і апарат",
        "f4_group": "моменти у шести рівних групах, від найменшої прогнозованої ймовірності\nзіткнення до найбільшої (модель: {m})",
        "f4_obs": "фактична частка моментів із зіткненням", "f4_pred": "прогноз моделі",
        "f4_c2": "в) Порівняння\nджерел (AUC)",
        "f6_title": "Кожен сигнал на дедалі більшій відстані від зіткнення",
        "f6_sub": "Рангова кореляція, у межах одного рівня, сигналу за {b} с із зіткненням, що стається через указану кількість секунд\n"
                  "після останнього сигналу (n: моменти, після яких було таке зіткнення). Жирним із зірочкою: 95 % інтервал не містить нуля.",
        "f6_col": "{a}–{z} с\nn = {n}", "f6_x": "час від останнього сигналу до зіткнення",
        "f7_title": "Прогноз зіткнення: як рано і за скількома секундами сигналу",
        "f7_a": "а) AUC за часом до зіткнення", "f7_b": "б) F1 за часом до зіткнення",
        "f7_c": "в) AUC за довжиною сигналу", "f7_d": "г) F1 за довжиною сигналу",
        "f7_lead": "час від останнього сигналу до зіткнення, с", "f7_back": "секунд сигналу (зіткнення в наступні {s} с)",
        "f7_always": "постійне попередження", "f1": "F1",
        "f5_title": "Більше помилок у польоті, вищі оцінки стресу й навантаження ({n} польотів)",
        "f5_x": "помилок за хвилину польоту", "f5_stress": "оцінка стресу, 0–100", "f5_tlx": "навантаження (NASA-TLX), 0–100",
        "f5_res": "відстань\nвід лінії", "f5_fit": "лінійна регресія з 95 % довірчою смугою", "f5_level": "рівень",
        "f5_rho": "ρ Спірмена = {r:.2f} ({lo:.2f} … {hi:.2f})", "letters": "абвг",
    },
}


def source_of(channel: str) -> str:
    return channel if channel in ("controls", "drone") else "face"


def source_mark(source: str) -> dict:
    """Marker of a signal source, for plot() and Line2D."""
    marker, face = SOURCE_MARK[source]
    return {"marker": marker, "markerfacecolor": face, "markeredgecolor": INK}


def model_line(name: str) -> dict:
    """Line and marker of a model, for plot() and Line2D."""
    dash, marker, face, colour, width = MODEL_STYLE[name]
    return {"linestyle": dash, "marker": marker, "markerfacecolor": face, "markeredgecolor": colour, "color": colour,
            "linewidth": width}


def level_mark(level: str) -> dict:
    marker, face = LEVEL_MARK[level]
    return {"marker": marker, "markerfacecolor": face, "markeredgecolor": INK, "linestyle": "none"}


def divisions(axis, major: float, minor: float) -> None:
    axis.set_major_locator(MultipleLocator(major))
    axis.set_minor_locator(MultipleLocator(minor))


def categories(ax, axis: str = "x", ticks: bool = True) -> None:
    """An axis of named categories: no intermediate divisions, and no tick marks unless asked."""
    (ax.xaxis if axis == "x" else ax.yaxis).set_minor_locator(NullLocator())
    if not ticks:
        ax.tick_params(axis=axis, which="both", length=0)


def signed(value: float, digits: int = 2) -> str:
    """A signed number with a true minus sign, as on the axes."""
    return f"{value:+.{digits}f}".replace("-", "−")


_DECIMAL = re.compile(r"(?<=\d)\.(?=\d)")


def decimal_comma(fig) -> None:
    """Ukrainian figures: a decimal comma in every tick label and text.
    The figure is drawn first, so that its ticks exist."""
    fig.canvas.draw()
    for ax in fig.axes:
        limits = ax.get_xlim(), ax.get_ylim()
        for axis in (ax.xaxis, ax.yaxis):
            labels = [t.get_text() for t in axis.get_majorticklabels()]
            if any(_DECIMAL.search(text) for text in labels):
                axis.set_ticks(axis.get_majorticklocs())
                axis.set_ticklabels([_DECIMAL.sub(",", text) for text in labels])
        ax.set_xlim(limits[0])
        ax.set_ylim(limits[1])
    for item in fig.findobj(Text):
        text = item.get_text()
        if _DECIMAL.search(text):
            item.set_text(_DECIMAL.sub(",", text))


class Figures:
    def __init__(self, seconds: pd.DataFrame, ratings: pd.DataFrame | None, out: Path, lang: str = "en",
                 bootstraps: int = stats.BOOTSTRAPS, shared: dict | None = None):
        """shared: tables already computed for another language of the same figures."""
        self.seconds, self.ratings, self.out, self.lang, self.n = seconds, ratings, Path(out), lang, bootstraps
        self.shared = shared if shared is not None else {}
        self.out.mkdir(parents=True, exist_ok=True)
        self.w = WORDS[lang]
        self.label = (UK_LABELS if lang == "uk" else LABELS).get
        self.samples = self.once("samples", lambda: stats.samples(seconds))
        self.numbers: dict = {}
        plt.rcParams.update(STYLE)

    def t(self, key: str, **values) -> str:
        return self.w[key].format(**values) if values else self.w[key]

    def save(self, fig, name: str) -> Path:
        path = self.out / f"{name}.png"
        if self.lang == "uk":
            decimal_comma(fig)
        fig.savefig(path)
        plt.close(fig)
        return path

    def once(self, key: str, compute):
        if key not in self.shared:
            self.shared[key] = compute()
        return self.shared[key]

    def windows(self) -> dict:
        return {"b": stats.LOOK_BACK, "a": stats.LOOK_AHEAD, "g": stats.LOOK_BACK + stats.GUARD}

    # ------------------------------------------------------------ 1 and 2: signals against outcomes
    def signal_table(self) -> pd.DataFrame:
        return self.once("signals", lambda: stats.signal_table(self.samples, n=self.n))

    def lead_tables(self) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """(signals by lead, models by lead, models by look-back): the hit in a slot of LEAD_SLOT seconds."""
        def by_lead():
            parts = []
            for lead in LEADS:
                sm = stats.samples(self.seconds, look_ahead=LEAD_SLOT, lead=lead)
                part = stats.signal_table(sm, outcomes=("hit",), n=min(self.n, 500))
                part["lead"], part["hits"] = lead, int((sm.clean & sm.hit).sum())
                parts.append(part)
            return pd.concat(parts, ignore_index=True)

        def models(pairs):
            return pd.DataFrame([row for look_back, lead in pairs for row in stats.window_scores(
                self.seconds, look_back, LEAD_SLOT, lead, n=min(self.n, 500))])
        return (self.once("lead_signals", by_lead),
                self.once("lead_models", lambda: models([(stats.LOOK_BACK, lead) for lead in LEADS])),
                self.once("back_models", lambda: models([(look_back, 0) for look_back in LOOK_BACKS])))

    def grid(self, cells: dict, columns: list, headers: list[str], name: str, below: str | None = None) -> Path:
        """Signals in rows, `columns` across; cells[(signal, column)] = (correlation, interval excludes zero).
        The cell is shaded by the size of the correlation; bold with an asterisk: the interval excludes zero."""
        rows = [(c, sig) for c, names in CHANNELS.items() for sig in names if any((sig, k) in cells for k in columns)]
        r = np.full((len(rows), len(columns)), np.nan)
        sure = np.zeros_like(r, dtype=bool)
        for a, (_, signal) in enumerate(rows):
            for b, column in enumerate(columns):
                if (signal, column) in cells:
                    r[a, b], sure[a, b] = cells[(signal, column)]
        many = len(columns) > 5
        size = 8 if many else 8.5
        head = max(h.count("\n") for h in headers) + 1
        fig, ax = plt.subplots(figsize=(WIDTH, 0.19 * len(rows) + 0.17 * head + (0.25 if below else 0) + 0.85),
                               layout="constrained")
        image = ax.imshow(np.abs(r), cmap=SHADE, vmin=0, vmax=SHADE_TOP, aspect="auto", interpolation="nearest")
        ax.grid(False)
        for a in range(len(rows)):
            for b in range(len(columns)):
                if np.isfinite(r[a, b]):
                    colour = "white" if abs(r[a, b]) >= 0.45 else INK
                    weight = "bold" if sure[a, b] else "normal"
                    ax.text(b, a, signed(r[a, b]), ha="center", va="center", fontsize=size, color=colour, fontweight=weight)
                    if sure[a, b]:
                        ax.annotate("*", (b, a), xytext=(1.2 * size, 0), textcoords="offset points", ha="left",
                                    va="center", fontsize=size, color=colour, fontweight=weight)
        ax.set_xticks(range(len(columns)))
        ax.set_xticklabels(headers)
        ax.xaxis.tick_top()
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([self.label(sig) for _, sig in rows])
        categories(ax, "x", ticks=False)
        categories(ax, "y", ticks=False)
        for b in range(1, len(columns)):
            ax.axvline(b - 0.5, color="white", linewidth=1.0)
        for a in range(1, len(rows)):
            ax.axhline(a - 0.5, color="white", linewidth=1.0)
        edges = [a for a in range(1, len(rows)) if rows[a][0] != rows[a - 1][0]]
        for e in edges:                                             # a black rule between channels
            ax.axhline(e - 0.5, color=INK, linewidth=0.6)
        starts = [0, *edges]
        for start, end in zip(starts, [*edges, len(rows)], strict=True):
            ax.text(1.03, (start + end - 1) / 2, textwrap.fill(self.t(rows[start][0]), 16), transform=ax.get_yaxis_transform(),
                    va="center", ha="left", fontsize=9)
        bar = fig.colorbar(image, ax=ax, location="bottom", shrink=0.45, aspect=28, pad=0.012)
        bar.set_label(self.t("f1_bar"), fontsize=9, labelpad=2)
        bar.outline.set_linewidth(0.6)
        bar.outline.set_edgecolor(INK)
        divisions(bar.ax.xaxis, 0.1, 0.02)
        bar.ax.tick_params(which="both", direction="in", top=True, bottom=True)
        if below:
            ax.xaxis.set_label_position("top")
            ax.set_xlabel(below, labelpad=5)
        return self.save(fig, name)

    def heatmap(self) -> Path:
        table = self.signal_table()
        cells = {(row.signal, row.outcome): (row.r, row.low > 0 or row.high < 0) for row in table.itertuples()}
        clean = self.samples[self.samples.clean]
        headers = [textwrap.fill(self.label(o), 12, break_on_hyphens=False) + "\n"
                   + self.t("events", n=int(clean[f"{o}_now"].sum())) for o in stats.OUTCOMES]
        return self.grid(cells, list(stats.OUTCOMES), headers, "fig1_heatmap")

    def lead_heatmap(self) -> Path:
        table = self.lead_tables()[0]
        cells = {(row.signal, row.lead): (row.r, row.low > 0 or row.high < 0) for row in table.itertuples()}
        hits = table.groupby("lead").hits.first()
        headers = [self.t("f6_col", a=lead, z=lead + LEAD_SLOT, n=int(hits[lead])) for lead in LEADS]
        return self.grid(cells, list(LEADS), headers, "fig6_signals_by_lead", below=self.t("f6_x"))

    def ranking(self) -> Path:
        table = self.signal_table()
        hit = table[table.outcome == "hit"]
        order = []
        for channel in CHANNELS:
            part = hit[hit.channel == channel].sort_values("r", key=np.abs, ascending=False)
            order += [(channel, row) for row in part.itertuples()]
        fig, ax = plt.subplots(figsize=(WIDTH, 5), layout="constrained")
        y, ticks, names, heads = 0.0, [], [], []
        previous = None
        for channel, row in order:
            if channel != previous:
                y += 0.9 if previous else 0.0
                heads.append((y - 0.55, self.t(channel)))
                y += 0.45
                previous = channel
            ax.plot([row.low, row.high], [y, y], color=INK, linewidth=0.8, zorder=2)
            ax.plot(row.r_plain, y, "x", color=INK, markersize=4, markeredgewidth=0.7, zorder=2.5)
            ax.plot(row.r, y, linestyle="none", markersize=4.5, zorder=3, **source_mark(source_of(channel)))
            ticks.append(y)
            names.append(self.label(row.signal))
            y += 1.0
        fig.set_figheight(0.16 * (y + 0.8) + 1.15)
        ax.axvline(0, color=GREY, linewidth=0.8, linestyle=DASH, zorder=1)
        ax.set_yticks(ticks)
        ax.set_yticklabels(names)
        for at, text in heads:
            ax.text(-0.01, at, text, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=10)
        ax.set_ylim(y - 0.4, -1.2)
        span = max(0.6, float(np.nanmax(np.abs(hit[["low", "high"]].to_numpy()))) + 0.05)
        ax.set_xlim(-span, span)
        divisions(ax.xaxis, 0.1, 0.02)
        ax.grid(axis="y", visible=False)
        categories(ax, "y", ticks=False)
        ax.set_xlabel(self.t("f2_x", **self.windows()))
        sources = [Line2D([], [], color=INK, linewidth=0.8, markersize=4.5, label=self.t(f"src_{k}"), **source_mark(k))
                   for k in SOURCE_MARK]
        interval = Line2D([], [], color=INK, linewidth=0.8, label=self.t("f2_in"))
        plain = Line2D([], [], color=INK, linestyle="none", marker="x", markersize=4, markeredgewidth=0.7,
                       label=self.t("f2_plain"))
        # filled by columns: the three sources in the first row, the two estimates in the second
        fig.legend(handles=[sources[0], interval, sources[1], plain, sources[2]], loc="outside upper center", ncol=3)
        top = hit.sort_values("r", key=np.abs, ascending=False).head(8)
        self.numbers["ranking_top"] = [
            {"signal": r.signal, "channel": r.channel, "r": round(r.r, 3), "low": round(r.low, 3), "high": round(r.high, 3)}
            for r in top.itertuples()]
        return self.save(fig, "fig2_ranking")

    # ------------------------------------------------------------ 3: around a hit
    def around_hit(self, before: int = 10, after: int = 8) -> Path:
        d = self.seconds[self.seconds.errors_known]
        quiet = stats.LOOK_BACK + stats.GUARD
        names = [c for row in CURVES for c in row]
        scale = d[names].std()
        curves, owners = {c: [] for c in names}, []
        for (user, attempt), g in d.groupby(["user", "attempt"], sort=False):
            g = g.reset_index(drop=True)
            earlier = g.error.rolling(quiet, min_periods=1).sum().shift(1).fillna(0)
            for at in np.flatnonzero((g.hit > 0) & (earlier == 0) & (g.index >= before)):
                index = np.arange(at - before, at + after + 1)
                inside = index < len(g)
                for c in names:
                    values = np.full(len(index), np.nan)
                    values[inside] = g[c].to_numpy(dtype=float)[index[inside]]
                    curves[c].append((values - np.nanmean(values[:5])) / scale[c])
                owners.append(f"{user}/{attempt}")
        owners = np.array(owners)
        x = np.arange(-before, after + 1)
        fig, axes = plt.subplots(2, 4, figsize=(WIDE, 11.5 * CM), sharex=True, sharey="row", layout="constrained")
        for ax, c in zip(axes.ravel(), names, strict=True):
            data = np.array(curves[c])
            channel = next(k for k, names in CHANNELS.items() if c in names)
            seen = np.isfinite(data).any(axis=1)
            data, own = data[seen], owners[seen]
            mean = np.nanmean(data, axis=0)
            means = np.array([np.nanmean(data[i], axis=0) for i in _resamples(own, min(self.n, 500))])   # by attempt
            low, high = np.nanpercentile(means, [2.5, 97.5], axis=0)
            ax.axhline(0, color=GREY, linewidth=0.8, linestyle=DASH, zorder=1)
            ax.axvline(0, color=GREY, linewidth=0.8, zorder=1)
            ax.fill_between(x, low, high, color=BAND, linewidth=0, zorder=2)
            ax.plot(x, mean, color=INK, linewidth=1.0, markersize=3, markeredgewidth=0.6, zorder=3,
                    **source_mark(source_of(channel)))
            ax.set_title(self.label(c))
            ax.set_xlim(-before - 0.5, after + 0.5)
            divisions(ax.xaxis, 5, 1)
        axes[0, 0].text(0.4, 0.97, self.t("f3_after").replace(" ", "\n", 1) + r" $\rightarrow$", fontsize=8.5,
                        transform=axes[0, 0].get_xaxis_transform(), va="top", linespacing=1.1)
        fig.supxlabel(self.t("f3_x"), fontsize=10)
        fig.supylabel(self.t("f3_y"), fontsize=10)
        for row, key in enumerate(("f3_face", "f3_flight")):
            axes[row, 0].set_ylabel(self.t(key))
        handles = [Line2D([], [], color=INK, linewidth=1.0, markersize=3.5, markeredgewidth=0.6, label=self.t(f"src_{k}"),
                          **source_mark(k)) for k in SOURCE_MARK]
        band = (Patch(facecolor=BAND, edgecolor="none"), Line2D([], [], color=INK, linewidth=1.0))
        fig.legend(handles=[*handles, band], labels=[h.get_label() for h in handles] + [self.t("f3_band")],
                   loc="outside upper center", ncol=4)
        self.numbers["isolated_hits"] = int(len(owners))
        return self.save(fig, "fig3_around_hit")

    # ------------------------------------------------------------ 4: the regression
    def regression(self, shown: str = "face + controls") -> Path:
        scores, held = self.once("models", lambda: stats.model_scores(self.samples, n=self.n))
        sm, risk = held["samples"], held["risk"][shown]
        y, groups = sm.hit.to_numpy(dtype=bool), sm.group.to_numpy()
        edges = np.quantile(risk, np.linspace(0, 1, BINS + 1))
        which = np.clip(np.searchsorted(edges, risk, side="right") - 1, 0, BINS - 1)
        predicted = np.array([risk[which == b].mean() for b in range(BINS)]) * 100
        observed = np.array([y[which == b].mean() for b in range(BINS)]) * 100

        def shares(index):
            return [y[index][which[index] == b].mean() * 100 if (which[index] == b).any() else np.nan
                    for b in range(BINS)]
        boots = np.array([shares(i) for i in _resamples(groups, min(self.n, 1000))])
        low, high = np.nanpercentile(boots, [2.5, 97.5], axis=0)

        x = np.arange(BINS)
        bars = {"width": 0.6, "color": "white", "edgecolor": INK, "linewidth": 0.6, "zorder": 2}
        whiskers = {"fmt": "none", "ecolor": INK, "elinewidth": 0.6, "capsize": 2.5, "capthick": 0.6, "zorder": 3}
        fig, (a, b, c) = plt.subplots(1, 3, figsize=(WIDE, 9.5 * CM), width_ratios=[1.2, 1.2, 0.85], layout="constrained")
        a.bar(x, observed, label=self.t("f4_obs"), **bars)
        a.errorbar(x, observed, yerr=[observed - low, high - observed], **whiskers)
        marker, face = MODEL_STYLE[shown][1:3]
        a.plot(x, predicted, linestyle="none", marker=marker, markerfacecolor=face, markeredgecolor=INK, markersize=5.5,
               label=self.t("f4_pred"), zorder=4)
        for k in (0, BINS - 1):
            a.text(x[k], max(high[k], predicted[k]) + 0.9, f"{observed[k]:.1f} %", ha="center", va="bottom", fontsize=8.5)
        a.set_ylim(0, max(high.max(), predicted.max()) * 1.3)
        a.yaxis.set_major_formatter(lambda v, _: f"{v:.0f} %")
        a.set_title(self.t("f4_a"), loc="left")

        residual = observed - predicted
        b.bar(x, residual, **bars)
        b.errorbar(x, residual, yerr=[observed - low, high - observed], **whiskers)
        b.axhline(0, color=INK, linewidth=0.6, zorder=4)
        bound = max(np.abs(low - predicted).max(), np.abs(high - predicted).max()) * 1.15
        b.set_ylim(-bound, bound)
        b.yaxis.set_major_formatter(lambda v, _: signed(v, 0) if v else "0")
        b.set_title(self.t("f4_b"), loc="left")
        group = self.t("f4_group", m=self.t(f"m_{shown}").replace("\n", " "))
        for ax in (a, b):
            ax.set_xticks(x)
            ax.set_xticklabels([str(k + 1) for k in x])
            categories(ax, "x")
            ax.grid(axis="x", visible=False)
            ax.set_xlabel("\n".join("x" * (group.count("\n") + 1)), color="none")   # room for the shared label
        handles, labels = a.get_legend_handles_labels()
        fig.legend(handles[::-1], labels[::-1], loc="outside upper center", ncol=2)

        for k, row in enumerate(scores.itertuples()):
            colour = MODEL_STYLE[row.model][3]
            c.plot([row.low, row.high], [k, k], color=colour, linewidth=0.8, zorder=2)
            c.plot(row.auc, k, markersize=5, zorder=3, **{**model_line(row.model), "linestyle": "none"})
            c.text(row.high + 0.015, k, f"{row.auc:.2f}", va="center", fontsize=8.5)
        c.axvline(0.5, color=GREY, linewidth=0.8, linestyle=DASH, zorder=1)
        c.annotate(self.t("chance"), (0.5, -0.62), xytext=(3, 0), textcoords="offset points", fontsize=8.5, color=GREY,
                   va="center", ha="left")
        c.set_yticks(range(len(scores)))
        c.set_yticklabels([self.t(f"m_{m}") for m in scores.model])
        c.set_ylim(len(scores) - 0.4, -0.95)
        c.set_xlim(0.3, 0.95)
        divisions(c.xaxis, 0.2, 0.05)
        c.grid(axis="y", visible=False)
        categories(c, "y", ticks=False)
        c.set_xlabel(self.t("f4_dx"))
        c.set_title(self.t("f4_c2"), loc="left")
        fig.canvas.draw()                       # fix the layout, then write the label shared by (a) and (b)
        fig.set_layout_engine("none")
        top = fig.transFigure.inverted().transform(b.xaxis.label.get_window_extent().corners()[1])[1]
        fig.text((a.get_position().x0 + b.get_position().x1) / 2, top, group, ha="center", va="top")
        self.numbers["models"] = scores.round(3).to_dict("records")
        self.numbers["calibration"] = {"model": shown, "predicted_percent": predicted.round(2).tolist(),
                                       "observed_percent": observed.round(2).tolist()}
        weights = stats.fitted_weights(self.samples, stats.MODELS[shown]).sort_values(key=np.abs, ascending=False)
        self.numbers["weights"] = weights.round(3).head(10).to_dict()
        return self.save(fig, "fig4_regression")

    def window_figure(self) -> Path:
        _, by_lead, by_back = self.lead_tables()
        fig, axes = plt.subplots(2, 2, figsize=(WIDE, 13 * CM), layout="constrained")
        ticks = {"lead": [f"{k}–{k + LEAD_SLOT}" for k in LEADS], "look_back": [str(k) for k in LOOK_BACKS]}
        both = pd.concat([by_lead, by_back])
        auc = both[both.model.isin(COMPARED)].auc
        auc_range = (min(0.45, floor((auc.min() - 0.03) * 20) / 20), ceil((auc.max() + 0.03) * 20) / 20)
        f1_top = ceil((max(both[both.model.isin(COMPARED)].f1.max(), both.f1_always_warn.max()) + 0.02) * 20) / 20
        for row, (table, key, label) in enumerate(((by_lead, "lead", self.t("f7_lead")),
                                                   (by_back, "look_back", self.t("f7_back", s=LEAD_SLOT)))):
            values = list(dict.fromkeys(table[key]))
            for column, measure in enumerate(("auc", "f1")):
                ax = axes[row, column]
                for name in COMPARED:
                    part = table[table.model == name].set_index(key).loc[values]
                    ax.plot(range(len(values)), part[measure], label=self.t(f"m_{name}"), zorder=3, **model_line(name))
                if measure == "auc":
                    ax.axhline(0.5, color=GREY, linewidth=0.8, linestyle=DASH, zorder=1)
                    ax.text(0.02, 0.5, self.t("chance"), transform=ax.get_yaxis_transform(), ha="left", va="bottom",
                            fontsize=8.5, color=GREY)
                    ax.set_ylim(*auc_range)
                    divisions(ax.yaxis, 0.05, 0.01)
                    ax.set_ylabel(self.t("f4_cy"))
                else:
                    base = table.groupby(key).f1_always_warn.first().loc[values]
                    ax.plot(range(len(values)), base, color=GREY, linewidth=0.8, zorder=2, label=self.t("f7_always"))
                    ax.set_ylim(0, f1_top)
                    divisions(ax.yaxis, 0.05, 0.01)
                    ax.set_ylabel(self.t("f1"))
                ax.set_xticks(range(len(values)))
                ax.set_xticklabels(ticks[key])
                categories(ax, "x")
                ax.set_xlabel(label)
                ax.set_title(self.t(f"f7_{'abcd'[row * 2 + column]}"), loc="left")
        handles, labels = axes[0, 1].get_legend_handles_labels()
        order = [3, 1, 0, 2, 4]                 # all signals first, as in the comparison of sources
        fig.legend([handles[k] for k in order], [labels[k] for k in order], loc="outside lower center", ncol=3)
        return self.save(fig, "fig7_windows")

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
        fig, axes = plt.subplots(2, 2, figsize=(WIDE, 13 * CM), sharex=True, gridspec_kw={"height_ratios": [3, 1.25]},
                                 layout="constrained")
        result, numbered = {}, None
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
            top.fill_between(grid, band[0], band[1], color=BAND, linewidth=0, zorder=1)
            top.plot(grid, slope * grid + cut, color=INK, linewidth=1.0, zorder=2)
            fitted = slope * x + cut
            for level in ("easy", "medium", "hard"):
                m = (f.level == level).to_numpy()
                if not m.any():
                    continue
                style = {"markersize": 5, "markeredgewidth": 0.6, "zorder": 3, **level_mark(level)}
                top.plot(x[m], y[m], label=self.t(level) if column == 0 else None, **style)
                low.plot(x[m], (y - fitted)[m], **style)
            if column == 0:
                numbered = (top, x, y, f.flight.to_numpy())
            for xi, ri in zip(x, y - fitted, strict=True):
                low.plot([xi, xi], [0, ri], color=INK, linewidth=0.5, zorder=2)
            low.axhline(0, color=GREY, linewidth=0.8, linestyle=DASH, zorder=1)
            top.set_ylim(-5, 105)
            divisions(top.yaxis, 20, 5)
            top.set_xlim(-0.15, grid[-1])
            divisions(top.xaxis, 1, 0.2)
            top.set_ylabel(self.t(label))
            letter = self.t("letters")[column]
            mark = f"{letter}) " if self.lang == "uk" else f"({letter}) "
            top.set_title(mark + self.t("f5_rho", r=rho, lo=rho_low, hi=rho_high), loc="left")
            low.set_ylabel(self.t("f5_res"))
            low.set_xlabel(self.t("f5_x"))
            bound = max(25.0, float(np.abs(y - fitted).max()) * 1.2)
            low.set_ylim(-bound, bound)
            result[key] = {"rho": round(float(rho), 3), "low": round(float(rho_low), 3), "high": round(float(rho_high), 3),
                           "slope": round(float(slope), 2), "intercept": round(float(cut), 1),
                           "residual_sd": round(float(np.std(y - fitted, ddof=2)), 1)}
        fit = (Patch(facecolor=BAND, edgecolor="none"), Line2D([], [], color=INK, linewidth=1.0))
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend([fit, *handles], [self.t("f5_fit"), *labels], loc="outside lower center", ncol=4)
        fig.canvas.draw()                       # fix the layout, then put the flight numbers where they fit
        fig.set_layout_engine("none")
        top, x, y, numbers = numbered
        order = np.argsort(x, kind="stable")
        _label_points(top, x[order], y[order], [str(int(k)) for k in numbers[order]], marker=5)
        self.numbers["flights"] = {"n": int(len(f)), **result}
        return self.save(fig, "fig5_flights")

    def all(self) -> list[Path]:
        made = [self.heatmap(), self.ranking(), self.around_hit(), self.regression(), self.flights(),
                self.lead_heatmap(), self.window_figure()]
        return [p for p in made if p]


def _label_points(ax, xs, ys, texts: list[str], marker: float, size: float = 7.5) -> None:
    """Writes each text beside its point, at the first of several places around it that covers no
    other point and no text already written (or the least covered place when none is free)."""
    renderer = ax.figure.canvas.get_renderer()
    pixels = ax.figure.dpi / 72
    points = ax.transData.transform(np.column_stack([xs, ys]))
    half = (marker / 2 + 0.6) * pixels
    taken = [Bbox.from_extents(px - half, py - half, px + half, py + half) for px, py in points]
    frame = ax.get_window_extent(renderer)
    near = [(3.5, 2.5, "left", "bottom"), (-3.5, 2.5, "right", "bottom"), (3.5, -2.5, "left", "top"),
            (-3.5, -2.5, "right", "top"), (5, 0, "left", "center"), (-5, 0, "right", "center"),
            (0, 4.5, "center", "bottom"), (0, -4.5, "center", "top")]
    places = near + [(2 * dx, 2 * dy, ha, va) for dx, dy, ha, va in near]

    def covered(box: Bbox) -> float:
        area = 0.0
        for other in taken:
            if box.overlaps(other):
                inner = Bbox.intersection(box, other)
                area += inner.width * inner.height if inner is not None else 0.0
        out = box.width * box.height
        inner = Bbox.intersection(box, frame)
        out -= inner.width * inner.height if inner is not None else 0.0
        return area + 10 * out

    for (x, y), text in zip(zip(xs, ys, strict=True), texts, strict=True):
        best = None
        for dx, dy, ha, va in places:
            label = ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=size,
                                color=INK, annotation_clip=False)
            box = label.get_window_extent(renderer)
            cost = covered(box)
            if best is None or cost < best[0]:
                if best is not None:
                    best[1].remove()
                best = (cost, label, box)
            else:
                label.remove()
            if cost == 0:
                break
        taken.append(best[2])


def _resamples(groups: np.ndarray, n: int, seed: int = 0):
    rng = np.random.default_rng(seed)
    names = np.unique(groups)
    rows = {g: np.flatnonzero(groups == g) for g in names}
    for _ in range(n):
        yield np.concatenate([rows[g] for g in rng.choice(names, len(names))])


__all__ = ["CONTROLS", "DRONE", "STYLE", "Figures"]
