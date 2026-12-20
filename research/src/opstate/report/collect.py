"""Reads a user's folder into the data the report page shows.

A recording is one webcam video with its log: a planned session (session_<n>.jsonl with
session_<n>_<time>.mkv) or a free flight (session_free.jsonl shared by several
session_free_<time>.mkv; every video is its own recording and gets the log events nearest to its
time span). A log without a video is still a recording, and flight folders that belong to no log
are collected into one more ("flights without a session log"), so nothing in the folder is hidden.

Everything may be missing or older than the current recording side: each part is read on its own,
a missing part becomes None with a plain note in `notes` or `missing`, and no value is made up.
"""

from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

FLIGHT_DIR = re.compile(r"^(\d{8}-\d{6})_f(\d+)_([A-Za-z0-9]+)_([A-Za-z]+)(?:_(.+))?$")
NOT_COUNTED = ("restarted", "void", "repeated")
AXES = ("pitch", "roll", "climb", "yaw")
REST_DEFLECTION = 0.05      # |stick| up to this counts as at rest (the console's dead zone is 0.06)
FULL_DEFLECTION = 0.95      # |stick| from this counts as full deflection
REVERSAL_GAP = 0.1          # a reversal: the stick turns back by at least this much of its range
TRACK_STEP, STICK_STEP = 0.2, 0.1       # s between the points kept for the map and the stick traces
# Pulse per segment as in opstate.extract.session (quality gate study, notes/06): POS over 15 s
# windows, a window passes from this SNR, a segment is measurable when this share of windows pass.
PULSE_SNR_GATE = -0.21
PULSE_MIN_SHARE = 0.6
BLINK_WINDOW = 30           # s, centred window of the blink rate curve
EMOTIONS = ("neutral", "happiness", "surprise", "sadness", "anger", "disgust", "fear")
SIGNAL_COLUMNS = (
    ["face_fraction", "blinks", "eyes_closed", "yawns", "strain", "head_speed", "head_pitch", "head_yaw",
     "perclos_60s", "body_motion", "pos_hr", "pos_snr", "gaze_h", "gaze_v", "gaze_dispersion"]
    + [f"{m}_{e}" for m in ("vit", "mini_xception") for e in EMOTIONS])
EXTRACT_FILES = ("signals.parquet", "segments.csv", "frames.parquet", "mesh.npy", "pose.parquet",
                 "emotions.parquet", "pulse.parquet", "pulse15.parquet")
SUMMARY_KEYS = (
    "gates_total", "gates_passed", "gates_missed", "mean_gate_offset_m", "route_dev_mean_m", "route_dev_max_m",
    "jiggle_rate_rms_deg_s", "max_tilt_deg", "impacts", "upsets", "crashed", "delivered", "delivery_offset_m",
    "delivery_time_s", "landed_on_pad", "landing_distance_m", "flight_time_s", "distractions_presented",
    "distractions_success", "distractions_wrong", "distractions_late", "distractions_missed",
    "distractions_unresolved", "distraction_response_mean_s", "false_responses", "consequences", "ended_by",
    "gate_opening_m", "wind_mean_ms", "gust_peak_ms")
EVENT_FIELDS = ("gate", "result", "offset", "kind", "index", "variant", "prompt", "required", "outcome",
                "response_time_s", "response_value", "consequence", "hint", "effect", "action", "text", "sender",
                "device", "view", "on", "accel", "tilt", "drop_distance", "onset")
SKIPPED_EVENTS = ("button", "button_test", "px4_message", "distraction_plan")


# ---------------------------------------------------------------- small readers

def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_jsonl(path: Path) -> list[dict]:
    """Lines that parse as objects with a host time; a broken last line of a stopped run is skipped."""
    rows = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return rows
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and isinstance(row.get("host_time"), (int, float)):
            rows.append(row)
    rows.sort(key=lambda r: r["host_time"])
    return rows


def clean(value):
    """JSON-safe copy: numpy types to Python, NaN and infinity to None, floats to 4 decimals."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, np.ndarray):
        return [clean(v) for v in value.tolist()]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return round(float(value), 4) if math.isfinite(value) else None
    if value is None or isinstance(value, str):
        return value
    return str(value)


def number(value):
    """A finite float, or None."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def file_entry(path: Path, what: str, base: Path) -> dict:
    try:
        stat = path.stat()
    except OSError:
        return {"name": str(path.relative_to(base)), "what": what, "present": False}
    size = stat.st_size
    if path.is_dir():
        size = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    return {"name": str(path.relative_to(base)), "what": what, "present": True, "size": size,
            "modified": stat.st_mtime}


def stamp_time(stamp: str):
    """Host time of a YYYYmmdd-HHMMSS stamp in a file name (local time), or None."""
    try:
        return time.mktime(time.strptime(stamp, "%Y%m%d-%H%M%S"))
    except ValueError:
        return None


# ---------------------------------------------------------------- course geometry

def course_module():
    """experiment/sim/course.py of this repository, loaded by path; None when it is not there."""
    path = Path(__file__).resolve().parents[4] / "experiment" / "sim" / "course.py"
    name = "opstate_report_course"
    if name in sys.modules:
        return sys.modules[name]
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module
    except Exception:           # noqa: BLE001  the map then shows the track without the course
        sys.modules.pop(name, None)
        return None


def course_layout(variant, level, opening=None) -> dict | None:
    """Top view of a course variant for a level: gates, poles, buildings, pads (world metres)."""
    course = course_module()
    try:
        gates = course.gates(variant)
        long = getattr(course, "route", lambda v: "short")(variant) != "short"      # the layout of 40 gates
        lvl = course.level(variant, level) if hasattr(course, "level") and level in course.LEVELS else course.LEVELS.get(level)
        opening = opening or (lvl.gate_opening if lvl else 3.0)
        layout = {
            "variant": variant, "level": level, "opening": opening,
            "gates": [{"n": g.number, "x": g.x, "y": g.y, "z": g.z - getattr(g, "ground", 0.0), "yaw": g.yaw} for g in gates],
            "poles": [list(p) for p in course.poles(variant)],
            "delivery": {"xy": list(course.delivery(variant)), "r": course.DELIVERY_RADIUS},
            "landing": {"xy": list(course.landing_pad(variant)), "r": 1.5},
            "buildings": [],
            "shapes": [],           # buildings that stand at an angle (the long route): polygons and circles
            "hills": [],            # the hill route: foot circle and height of each hill
            "signs": [{"n": s.number, "x": s.x, "y": s.y, "side": "left" if s.side > 0 else "right"}
                      for s in getattr(course, "signs", lambda v: [])(variant)],      # the sign route
        }
        if getattr(course, "hilly", lambda v: False)(variant):
            for hx, hy, foot, height in course.HILL_DOMES:
                cx, cy, _ = course.place(variant, hx, hy)
                layout["hills"].append({"x": cx, "y": cy, "r": foot, "h": height})

        def box(name, x, y, width, depth):
            cx, cy, _ = course.place(variant, x, y)
            layout["buildings"].append({"name": name, "x": cx - width / 2, "y": cy - depth / 2,
                                        "w": width, "h": depth})

        def turned(name, x, y, heading, width, depth):
            """A building of the base layout whose long side lies along the direction of travel."""
            c, s = math.cos(heading), math.sin(heading)
            corners = [(x + a * c - b * s, y + a * s + b * c) for a, b in
                       ((-depth / 2, -width / 2), (depth / 2, -width / 2), (depth / 2, width / 2), (-depth / 2, width / 2))]
            layout["shapes"].append({"name": name, "points": [list(course.place(variant, px, py)[:2]) for px, py in corners]})

        if long:
            for n, b in course.LONG_BARNS.items():
                x, y, _ = course.LONG_GATES[n - 1]
                turned("barn", x, y, course.LONG_FIXED_YAW[n], b["width"], b["depth"])
            for n, a in course.LONG_ALLEYS.items():
                x, y, _ = course.LONG_GATES[n - 1]
                h = course.LONG_FIXED_YAW[n]
                offset = (lvl.alley_width if lvl else opening + 1.5) / 2 + a["shed_width"] / 2
                for side in (-1, 1):
                    turned("shed", x - side * offset * math.sin(h), y + side * offset * math.cos(h), h,
                           a["shed_width"], a["length"])
            for n, silo in course.LONG_SILOS.items():
                x, y, _ = course.LONG_GATES[n - 1]
                h = course.LONG_FIXED_YAW[n]
                offset = (lvl.silo_gap if lvl else opening + 2.0) / 2 + silo["radius"]
                for side in (-1, 1):
                    cx, cy, _ = course.place(variant, x - side * offset * math.sin(h), y + side * offset * math.cos(h))
                    layout["shapes"].append({"name": "silo", "x": cx, "y": cy, "r": silo["radius"]})
        for n in getattr(course, "tunnels", lambda v: {})(variant):       # the tunnel as its outline
            width = (lvl.tunnel_width if lvl else opening + 2.0) + 2 * course.LONG_TUNNELS[n]["wall"]
            left, right = course.tunnel_outline(n, width)
            layout["shapes"].append({"name": "tunnel", "points": [list(course.place(variant, px, py)[:2])
                                                                  for px, py in course.tunnel_in_base(n, left + right[::-1])]})
        barn = getattr(course, "BARN", None)
        if barn and not long:
            box("barn", barn["x"], barn["y"], barn["width"], barn["depth"])
        alley = getattr(course, "ALLEY", None)
        if alley and not long:
            width = (lvl.alley_width if lvl else opening + 1.5)
            offset = width / 2 + alley["shed_width"] / 2
            for side in (-1, 1):
                box("shed", alley["x"] + side * offset, alley["y"], alley["shed_width"], alley["length"])
        route = [(0.0, 0.0)] + [(g.x, g.y) for g in gates] + [course.delivery(variant), course.landing_pad(variant)]
        layout["route"] = [list(p) for p in route]
        layout["route_length"] = course.route_length(variant)
        return layout
    except Exception:           # noqa: BLE001  unknown variant or an older course file
        return None


# ---------------------------------------------------------------- one flight folder

def reversals(values: np.ndarray, gap: float = REVERSAL_GAP) -> int:
    """Changes of direction of a stick, counted when it turns back by at least `gap`."""
    values = values[np.isfinite(values)]
    if len(values) < 2:
        return 0
    values = values[np.concatenate([[True], np.diff(values) != 0])]
    count, direction, ref = 0, 0, float(values[0])
    for x in values[1:].tolist():
        if direction == 0:
            if abs(x - ref) >= gap:
                direction, ref = (1 if x > ref else -1), x
        elif direction > 0:
            if x > ref:
                ref = x
            elif ref - x >= gap:
                count, direction, ref = count + 1, -1, x
        elif x < ref:
            ref = x
        elif x - ref >= gap:
            count, direction, ref = count + 1, 1, x
    return count


def stick_statistics(tel: pd.DataFrame) -> dict | None:
    """Per stick axis: mean absolute deflection, share at rest and at full deflection (weighted by
    time), reversals per minute, a histogram (21 bins over -1..1) and a trace at 10 per second."""
    t = tel.host_time.to_numpy()
    if len(t) < 10:
        return None
    dt = np.clip(np.diff(t, append=t[-1] + np.median(np.diff(t))), 0, 0.5)      # gaps do not weigh in
    total = float(dt.sum())
    if total <= 0:
        return None
    keep = np.unique(np.searchsorted(t, np.arange(t[0], t[-1], STICK_STEP)))
    result = {"seconds": total, "t": t[keep], "axes": {}}
    for axis in AXES:
        column = f"stick_{axis}"
        if column not in tel:
            continue
        v = tel[column].to_numpy(dtype=float)
        ok = np.isfinite(v)
        if not ok.any():
            continue
        w, a = dt[ok], np.abs(v[ok])
        hist, _ = np.histogram(v[ok], bins=21, range=(-1, 1), weights=w)
        result["axes"][axis] = {
            "mean_abs": float((a * w).sum() / w.sum()),
            "rest_share": float(w[a <= REST_DEFLECTION].sum() / w.sum()),
            "full_share": float(w[a >= FULL_DEFLECTION].sum() / w.sum()),
            "reversals_per_min": reversals(v) / total * 60,
            "hist": hist / w.sum(),
            "trace": v[keep],
        }
    return result if result["axes"] else None


def read_telemetry(path: Path) -> pd.DataFrame | None:
    try:
        tel = pd.read_csv(path, on_bad_lines="skip", low_memory=False)
    except (OSError, ValueError, pd.errors.ParserError, pd.errors.EmptyDataError):
        return None
    if "host_time" not in tel:
        return None
    for column in tel.columns:
        if column not in ("mode", "view"):
            tel[column] = pd.to_numeric(tel[column], errors="coerce")
    tel = tel[np.isfinite(tel.host_time)].sort_values("host_time").reset_index(drop=True)
    return tel if len(tel) else None


def position_at(tel: pd.DataFrame | None, t: float):
    """Position of the drone at a host time from the telemetry, or None outside it."""
    if tel is None or "x" not in tel or "y" not in tel:
        return None
    times = tel.host_time.to_numpy()
    if not (times[0] - 1.0 <= t <= times[-1] + 1.0):
        return None
    return float(np.interp(t, times, tel.x.to_numpy())), float(np.interp(t, times, tel.y.to_numpy()))


def button_counts(events: list[dict]) -> dict:
    """Presses per button and key from the `button` events; without them (older recordings) the
    mapped actions that the other events show."""
    presses = Counter((e.get("device") or "?", str(e.get("name"))) for e in events
                      if e["event"] == "button" and e.get("down"))
    if presses:
        return {"source": "button", "rows": [{"device": d, "name": n, "count": c}
                                              for (d, n), c in presses.most_common()]}
    actions: dict[str, Counter] = {}

    def add(name, how):
        actions.setdefault(str(name), Counter())[how] += 1

    for e in events:
        kind = e["event"]
        if kind == "button_test" and e.get("action"):
            add(e["action"], "test before take-off")
        elif kind == "false_response" and e.get("action"):
            add(e["action"], "without an event")
        elif kind == "distraction" and e.get("response_value"):
            add(e["response_value"], "answer to an event")
        elif kind == "view":
            add("view switch", "")
        elif kind == "fullscreen":
            add("full screen switch", "")
        elif kind == "restart_requested":
            add("restart", "")
    rows = [{"device": "action", "name": name, "count": sum(c.values()),
             "detail": ", ".join(f"{n} {how}" for how, n in c.items() if how)} for name, c in actions.items()]
    rows.sort(key=lambda r: -r["count"])
    return {"source": "actions", "rows": rows}


def read_flight(folder: Path) -> dict:
    """One flight attempt: settings, error measures, ratings, events, track, stick statistics."""
    match = FLIGHT_DIR.match(folder.name)
    tags = [t for t in (match.group(5) or "").split("_") if t] if match else []
    status = next((t for t in tags if t in NOT_COUNTED), None)
    meta = read_json(folder / "flight.json") or {}
    summary = read_json(folder / "summary.json")
    info = {**meta, **(summary or {})}
    events = read_jsonl(folder / "events.jsonl")
    tel = read_telemetry(folder / "telemetry.csv")
    ratings = read_json(folder / "ratings.json")
    missing = []

    flight = {
        "id": folder.name,
        "number": info.get("flight", int(match.group(2)) if match else None),
        "status": status or "counted",
        "reason": (folder / "void.txt").read_text().strip() if (folder / "void.txt").exists() else None,
        "phase": info.get("phase"), "stage": info.get("stage"), "triplet": info.get("triplet"),
        "level": info.get("level", match.group(4) if match else None),
        "course": info.get("course", match.group(3) if match else None),
        "started": stamp_time(match.group(1)) if match else None,
        "summary": {k: summary.get(k) for k in SUMMARY_KEYS if k in summary} if summary else None,
        "ratings": ratings if isinstance(ratings, dict) else None,
        "drill_done": (folder / "done.json").exists(),
        "files": sorted(p.name for p in folder.iterdir() if p.is_file()),
    }
    if summary is None:
        missing.append("no summary.json: the flight did not finish with a result")
    if tel is None:
        missing.append("no telemetry: the drone was never armed in this attempt" if (folder / "telemetry.csv").exists()
                       else "no telemetry.csv")

    armed = next((e["host_time"] for e in events if e["event"] == "armed"), None)
    disarmed = next((e["host_time"] for e in reversed(events) if e["event"] == "disarmed"), None)
    flight["armed"], flight["disarmed"] = armed, disarmed
    times = [e["host_time"] for e in events]
    if tel is not None:
        times += [tel.host_time.iloc[0], tel.host_time.iloc[-1]]
    flight["t0"], flight["t1"] = (min(times), max(times)) if times else (flight["started"], flight["started"])

    shown = []
    for e in events:
        if e["event"] in SKIPPED_EVENTS:
            continue
        row = {"t": e["host_time"], "event": e["event"], **{k: e[k] for k in EVENT_FIELDS if k in e}}
        xy = (e["x"], e["y"]) if number(e.get("x")) is not None and number(e.get("y")) is not None \
            else position_at(tel, e["host_time"])
        if e["event"] == "distraction" and number(e.get("onset")) is not None:
            xy = position_at(tel, e["onset"]) or xy          # where it started, not where it was settled
        if xy:
            row["x"], row["y"] = xy
        shown.append(row)
    flight["events"] = shown

    # distractions: the final record of each, or its start when no result was logged
    distractions = {}
    for e in events:
        if e["event"] == "distraction_start":
            distractions[e.get("index")] = {"index": e.get("index"), "kind": e.get("kind"), "variant": e.get("variant"),
                                            "prompt": e.get("prompt"), "onset": e["host_time"], "outcome": None}
        elif e["event"] == "distraction":
            d = distractions.setdefault(e.get("index"), {"index": e.get("index")})
            d.update({k: e.get(k) for k in ("kind", "variant", "prompt", "required", "response_time_s",
                                            "response_value", "outcome", "consequence", "hint")})
            d["onset"] = number(e.get("onset")) or d.get("onset") or e["host_time"]
            d["settled"] = e["host_time"]
    for d in distractions.values():
        xy = position_at(tel, d["onset"]) if d.get("onset") else None
        if xy:
            d["x"], d["y"] = xy
    flight["distractions"] = sorted(distractions.values(), key=lambda d: d.get("onset") or 0)

    flight["buttons"] = button_counts(events)
    flight["devices"] = [{"t": e["host_time"], "device": e.get("device")} for e in events if e["event"] == "input"]

    if tel is not None:
        t = tel.host_time.to_numpy()
        keep = np.unique(np.searchsorted(t, np.arange(t[0], t[-1], TRACK_STEP)))
        track = {"t": t[keep]}
        for column in ("x", "y", "z"):
            if column in tel:
                track[column] = tel[column].to_numpy()[keep]
        if "height" in tel and tel.height.notna().any():        # the hill route: height above the ground
            track["z"] = tel.height.fillna(tel.z).to_numpy()[keep]
        if all(c in tel for c in ("vx", "vy", "vz")):
            track["speed"] = np.sqrt(tel.vx ** 2 + tel.vy ** 2 + tel.vz ** 2).to_numpy()[keep]
        flight["track"] = track if "x" in track and "y" in track else None
        flight["sticks"] = stick_statistics(tel)
        flight["telemetry_rows"] = len(tel)
    else:
        flight["track"] = flight["sticks"] = None
    if flight["sticks"] is None and tel is not None:
        missing.append("no stick columns in the telemetry")

    flight["course_key"], flight["course_note"] = match_course(flight, tel, events, info)
    flight["missing"] = missing
    return flight


def match_course(flight: dict, tel, events: list[dict], info: dict):
    """Key of the course layout to draw under the track, and a note when the current course file does
    not fit the flight (an older layout): then only the track and the events are drawn."""
    layout = course_layout(flight["course"], flight["level"], number(info.get("gate_opening_m")))
    if layout is None:
        return None, "the course is not drawn: experiment/sim/course.py has no such variant or is missing"
    gates = {g["n"]: g for g in layout["gates"]}
    total = info.get("gates_total")
    checked = 0
    for e in events:
        if e["event"] != "gate" or e.get("result") != "passed":
            continue
        gate, xy = gates.get(e.get("gate")), position_at(tel, e["host_time"])
        if gate is None or xy is None:
            continue
        checked += 1
        if math.dist(xy, (gate["x"], gate["y"])) > 12.0:        # a pass is counted within 10 m of the gate
            return None, (f"the course is not drawn: this flight was flown on another course layout "
                          f"({total if total is not None else '?'} gates) than the current course.py "
                          f"({len(gates)} gates)")
    if isinstance(total, int) and (total > len(gates) or (total < len(gates) and not checked
                                                           and flight["phase"] != "drill")):
        return None, (f"the course is not drawn: the flight had {total} gates, the current course.py has "
                      f"{len(gates)}, and no passed gate shows which layout it was")
    return f"{flight['course']}|{flight['level']}|{layout['opening']}", None


# ---------------------------------------------------------------- extraction output

def read_signals(folder: Path) -> tuple[dict | None, pd.DataFrame | None]:
    """Per-second signals for the charts (columns as lists) and the table itself."""
    try:
        sig = pd.read_parquet(folder / "signals.parquet")
    except Exception:           # noqa: BLE001  missing or unreadable
        return None, None
    if "t" not in sig or not len(sig):
        return None, None
    sig = sig.sort_values("t").reset_index(drop=True)
    out = {"t": sig.t.to_numpy()}
    for column in SIGNAL_COLUMNS:
        if column in sig and sig[column].notna().any():
            out[column] = sig[column].to_numpy(dtype=float)
    if "blinks" in sig:
        seen = sig.blinks.notna().astype(float)
        count = sig.blinks.fillna(0).rolling(BLINK_WINDOW + 1, center=True, min_periods=10).sum()
        out["blink_rate"] = (count / seen.rolling(BLINK_WINDOW + 1, center=True, min_periods=10).sum() * 60).to_numpy()
    return out, sig


def segment_values(row: dict | None, sig: pd.DataFrame | None, p15: pd.DataFrame | None,
                   t1: float, t2: float) -> dict | None:
    """Webcam values of one span: from its row of segments.csv, otherwise computed the same way from
    the per-second signals (pulse only with the 15 s windows of pulse15.parquet)."""
    if row is not None:
        out = {"source": "segments.csv"}
        for key, column in (("pulse_hr", "pulse_hr"), ("pulse_pass_share", "pulse_pass_share"),
                            ("blinks_per_min", "blinks_per_min"), ("strain", "strain_mean"),
                            ("perclos", "eyes_closed_mean"), ("face_fraction", "face_fraction_mean")):
            out[key] = number(row.get(column))
        measurable = row.get("pulse_measurable")
        unknown = measurable is None or (isinstance(measurable, float) and math.isnan(measurable))
        out["pulse_measurable"] = None if unknown else str(measurable).lower() in ("true", "1", "1.0")
        return out
    if sig is None:
        return None
    m = (sig.t >= t1) & (sig.t < t2)
    if not m.any():
        return None
    out = {"source": "signals.parquet", "pulse_hr": None, "pulse_measurable": None, "pulse_pass_share": None}
    out["blinks_per_min"] = number(sig.loc[m, "blinks"].sum() / m.sum() * 60) if "blinks" in sig else None
    out["strain"] = number(sig.loc[m, "strain"].mean()) if "strain" in sig else None
    out["perclos"] = number(sig.loc[m, "eyes_closed"].mean()) if "eyes_closed" in sig else None
    out["face_fraction"] = number(sig.loc[m, "face_fraction"].mean()) if "face_fraction" in sig else None
    if p15 is not None and len(p15):
        inside = p15[(p15.t_start >= t1) & (p15.t_end < t2)]
        passed = inside[inside.pos_snr >= PULSE_SNR_GATE]
        share = len(passed) / len(inside) if len(inside) else 0.0
        out["pulse_pass_share"] = share
        out["pulse_measurable"] = bool(len(inside) and share >= PULSE_MIN_SHARE)
        out["pulse_hr"] = number(passed.pos_hr.median()) if out["pulse_measurable"] else None
    return out


# ---------------------------------------------------------------- recordings

def log_spans(events: list[dict], t_end: float) -> list[dict]:
    """Rest, flight and rating spans of a session log (the rule of opstate.extract.session)."""
    spans, rest, flight, rating = [], None, None, None
    for e in events:
        kind, t = e["event"], e["host_time"]
        if kind == "rest_start":
            rest = t
        elif kind in ("rest_end", "rest_cut") and rest is not None:
            spans.append({"kind": "rest", "t0": rest, "t1": t, "cut": kind == "rest_cut"})
            rest = None
        elif kind == "flight_start":
            if flight is not None:              # the previous flight never got its end
                spans.append({**flight, "t1": t, "open": True})
            flight = {"kind": "flight", "t0": t, "number": e.get("flight"), "folder": e.get("folder"),
                      "level": e.get("level"), "course": e.get("course"), "phase": e.get("phase"),
                      "stage": e.get("stage"), "triplet": e.get("triplet")}
        elif kind == "flight_end" and flight is not None:
            spans.append({**flight, "t1": t, "ended_by": e.get("ended_by")})
            rating = {"kind": "rating", "t0": t, "number": flight["number"], "folder": flight["folder"]}
            flight = None
        elif kind == "rating" and rating is not None:
            spans.append({**rating, "t1": t})
            rating = None
    if rest is not None:
        spans.append({"kind": "rest", "t0": rest, "t1": t_end, "open": True})
    if flight is not None:
        spans.append({**flight, "t1": t_end, "open": True})
    return spans


def video_info(video: Path) -> dict:
    """Name, size and the time of every frame of a session video (from its _frames.csv)."""
    info = {"name": video.name, "path": str(video), "size": video.stat().st_size, "frame_times": None}
    frames = video.with_name(video.stem + "_frames.csv")
    try:
        times = pd.to_numeric(pd.read_csv(frames, on_bad_lines="skip").host_time, errors="coerce").dropna().to_numpy()
    except Exception:           # noqa: BLE001
        times = np.array([])
    if len(times) > 1:
        # frames per second while recording: the pauses between flights (gaps of over a second) do not count
        steps = np.diff(times)
        steps = steps[steps < 1.0]
        info.update(frame_times=times, frames=len(times), t0=float(times[0]), t1=float(times[-1]),
                    rate=float(len(steps) / max(steps.sum(), 1e-9)), recorded_s=float(steps.sum()))
    return info


def nearest_span(t: float, spans: list[tuple[float, float]]) -> int:
    return int(np.argmin([0.0 if a <= t <= b else min(abs(t - a), abs(t - b)) for a, b in spans]))


def questionnaire(folder: Path, key: str, events: list[dict]) -> list[dict] | None:
    """Answers after the session: the questionnaire file, otherwise the log event; with the question
    texts and choice texts when the file gives them."""
    data = read_json(folder / f"session_{key}_questionnaire.json")
    source = f"session_{key}_questionnaire.json"
    if not isinstance(data, dict):
        event = next((e for e in reversed(events) if e["event"] == "session_questionnaire"), None)
        if event is None:
            return None
        data = {k: v for k, v in event.items() if k not in ("host_time", "event")}
        source = "session log"
    labels = data.get("labels") if isinstance(data.get("labels"), dict) else {}
    choices = data.get("choices") if isinstance(data.get("choices"), dict) else {}

    def text(value):
        if isinstance(value, list):
            return ", ".join(text(v) for v in value)
        if isinstance(value, str) and value in choices:
            return str(choices[value])
        return value if isinstance(value, (int, float, str)) or value is None else json.dumps(value, ensure_ascii=False)

    return [{"key": k, "label": labels.get(k), "value": text(v), "source": source}
            for k, v in data.items() if k not in ("labels", "choices")]


def collect(folder: Path) -> dict:
    """Everything of a user's folder: the list of recordings with their flights and signals."""
    folder = folder.resolve()
    flights = {p.name: read_flight(p) for p in sorted(folder.iterdir())
               if p.is_dir() and (FLIGHT_DIR.match(p.name) or (p / "telemetry.csv").exists()
                                  or (p / "flight.json").exists())} if folder.is_dir() else {}
    plan = read_json(folder / "plan.json") or {}
    logs = {p.stem.removeprefix("session_"): p for p in sorted(folder.glob("session_*.jsonl"))}
    videos: dict[str, list[Path]] = {}
    for video in sorted(folder.glob("session_*.mkv")):
        videos.setdefault(video.stem.split("_")[1] if "_" in video.stem else "?", []).append(video)

    recordings, taken = [], set()
    for key in sorted(set(logs) | set(videos)):
        events = read_jsonl(logs[key]) if key in logs else []
        infos = [video_info(v) for v in videos.get(key, [])]
        for info in infos:                      # a video without frame times: the span the log gives it
            if info["frame_times"] is None:
                start = next((e["host_time"] for e in events
                              if e["event"] == "video_start" and e.get("file") == info["name"]), None)
                info["t0"] = start if start is not None else stamp_time(info["name"].rsplit("_", 1)[-1][:-4])
                info["t1"] = next((e["host_time"] for e in events if e["event"] in ("video_end", "video_stop")
                                   and info["t0"] is not None and e["host_time"] > info["t0"]), info["t0"])
        timed = [i for i in infos if i.get("t0") is not None]
        if len(timed) > 1:
            spans = [(i["t0"], i["t1"]) for i in timed]
            owner = [nearest_span(e["host_time"], spans) for e in events]
            parts = [([e for e, o in zip(events, owner, strict=True) if o == k], info)
                     for k, info in enumerate(timed)]
        else:
            parts = [(events, infos[0] if infos else None)]
        for part, info in parts:
            recordings.append(build_recording(folder, key, part, info, logs.get(key), flights, taken, plan))

    # flight folders that no log names: to the recording whose time span holds them, else on their own
    loose = []
    for name, flight in flights.items():
        if name in taken:
            continue
        home, best = None, 0.0
        for r in recordings:                    # the recording that shares the most time with the flight
            if flight["t0"] is None or r["t0"] is None:
                continue
            shared = min(r["t1"], flight["t1"]) - max(r["t0"], flight["t0"])
            if shared > best or (home is None and r["t0"] <= flight["t0"] <= r["t1"]):
                home, best = r, max(shared, 0.0)
        if home is None:
            loose.append(flight)
        else:
            add_flight(home, flight, None)
    if loose:
        rec = build_recording(folder, None, [], None, None, {}, set(), plan)
        for flight in loose:
            add_flight(rec, flight, None)
        recordings.append(rec)

    for rec in recordings:
        finish_recording(folder, rec)
    recordings.sort(key=lambda r: -(r["t0"] or 0))
    return {"user": folder.name, "folder": str(folder), "generated": time.time(), "plan": {
        k: plan.get(k) for k in ("profile", "created", "sessions") if k in plan}, "recordings": recordings}


def build_recording(folder, key, events, info, log_path, flights, taken, plan) -> dict:
    kind = "loose" if key is None else "free" if key == "free" else "session"
    rec = {
        "kind": kind, "key": key, "events": events, "video": info, "log": log_path.name if log_path else None,
        "flights": [], "notes": [], "spans": [],
        "id": (info["name"][:-4] if info else f"session_{key}" if key is not None else "flights_without_log"),
    }
    times = [e["host_time"] for e in events]
    if info and info.get("t0") is not None:
        times += [info["t0"], info["t1"]]
    rec["t0"], rec["t1"] = (min(times), max(times)) if times else (None, None)
    rec["spans"] = [s for s in log_spans(events, rec["t1"]) if s["kind"] != "flight"] if events else []
    for span in (log_spans(events, rec["t1"]) if events else []):
        if span["kind"] != "flight":
            continue
        name = span.get("folder")
        match = next((f for n, f in flights.items()
                      if n not in taken and name and (n == name or n.startswith(name + "_"))), None)
        if match is None:
            rec["spans"].append({**span, "id": None})
            rec["notes"].append(f"flight {span.get('number')} of the log has no folder ({name})")
            continue
        taken.add(match["id"])
        add_flight(rec, match, span)

    first = lambda name: next((e for e in events if e["event"] == name), None)     # noqa: E731
    start = first("session_start") or {}
    rec["profile"] = start.get("profile") or (plan.get("profile") if kind == "session" else None)
    rec["camera"] = first("camera_check")
    rec["kss"] = {e.get("when"): e.get("value") for e in events if e["event"] == "kss"}
    rec["questionnaire"] = questionnaire(folder, key, events) if kind == "session" else None
    return rec


def add_flight(rec: dict, flight: dict, span: dict | None) -> None:
    """Puts a flight into a recording with its span: the log's flight_start to flight_end, or the
    flight's own events and telemetry when no log covers it."""
    flight = dict(flight)
    if span is not None:
        flight["span"] = [span["t0"], span["t1"]]
        flight["span_source"] = "log"
        for k in ("phase", "stage", "triplet", "level", "course", "number"):
            if flight.get(k) is None and span.get(k) is not None:
                flight[k] = span[k]
        if span.get("open"):
            flight["missing"] = flight["missing"] + ["no flight_end in the session log"]
    else:
        flight["span"] = [flight["t0"], flight["t1"]]
        flight["span_source"] = "flight folder"
    rec["flights"].append(flight)


def finish_recording(folder: Path, rec: dict) -> None:
    """Time span, ratings from the log, webcam values per span, signals, file inventory, notes."""
    events, info, flights = rec.pop("events"), rec["video"], rec["flights"]
    flights.sort(key=lambda f: f["span"][0] or 0)
    # the time axis: the video and every rest, flight and rating span; without both, the log's events
    points = [t for f in flights for t in f["span"] if t] + [t for s in rec["spans"] for t in (s["t0"], s["t1"])]
    if info and info.get("t0") is not None:
        points += [info["t0"], info["t1"]]
    if points:
        rec["t0"], rec["t1"] = min(points), max(points)
    rated = {}
    for e in events:
        if e["event"] == "rating":
            rated[e.get("flight")] = {k: v for k, v in e.items() if k not in ("host_time", "event", "flight")}
    for f in flights:
        f["rating_source"] = "ratings.json" if f["ratings"] else None
        if f["ratings"] is None and f["status"] == "counted" and f["number"] in rated:
            f["ratings"], f["rating_source"] = rated[f["number"]], "session log"
        if f["ratings"] is None and f["status"] == "counted" and f["phase"] in ("practice", "measured"):
            f["missing"] = f["missing"] + ["no ratings (ratings.json and the rating event are missing)"]

    # extraction output of the video
    rec["signals"], rec["extract"] = None, None
    sig = p15 = seg = None
    if info:
        out = folder / "extract" / info["name"][:-4]
        if out.is_dir():
            rec["extract"] = {"folder": str(out.relative_to(folder)),
                              "missing": [n for n in EXTRACT_FILES if not (out / n).exists()]}
            rec["signals"], sig = read_signals(out)
            try:
                p15 = pd.read_parquet(out / "pulse15.parquet")
            except Exception:           # noqa: BLE001
                p15 = None
            try:
                seg = pd.read_csv(out / "segments.csv")
            except Exception:           # noqa: BLE001
                seg = None
            if rec["signals"] is None:
                rec["notes"].append(f"the extraction folder has no readable signals.parquet: run "
                                    f"python -m opstate.extract.session \"{folder}\"")
            else:
                absent = [c for c in ("gaze_h", "gaze_v", "gaze_dispersion") if c not in rec["signals"]]
                if absent:
                    rec["notes"].append("no gaze columns in signals.parquet (an older extraction): re-run "
                                        f"python -m opstate.extract.session \"{folder}\" to add them")
        else:
            rec["notes"].append(f"signals not extracted yet: run python -m opstate.extract.session \"{folder}\"")
        if info.get("frame_times") is not None and (info["t1"] < rec["t1"] - 5 or info["t0"] > rec["t0"] + 5):
            rec["notes"].append("the video covers only a part of this time line (from "
                                f"{info['t0'] - rec['t0']:.0f} s to {info['t1'] - rec['t0']:.0f} s after its start); "
                                "signals and clips exist for that part")
        if info.get("frame_times") is None:
            rec["notes"].append(f"{info['name']} has no readable _frames.csv: no preview clips, the time span is taken "
                                "from the log")
    else:
        rec["notes"].append("no video in this recording: no webcam signals and no face preview")

    def seg_row(kind, t0, folder_name=None):
        if seg is None or "segment" not in seg or "t_start" not in seg:
            return None
        rows = seg[(seg.segment == kind) & ((seg.t_start - t0).abs() < 1.0)]
        return rows.iloc[0].to_dict() if len(rows) else None

    for f in flights:
        f["webcam"] = segment_values(seg_row("flight", f["span"][0]), sig, p15, *f["span"]) if f["span"][0] else None
    for s in rec["spans"]:
        if s["kind"] in ("rest", "rating"):
            s["webcam"] = segment_values(seg_row(s["kind"], s["t0"]), sig, p15, s["t0"], s["t1"])

    # the video without its frame list, and the files of the recording
    if info:
        rec["_video"] = info                # with the frame times, for the clips; not written to the page
        rec["video"] = {k: v for k, v in info.items() if k not in ("frame_times", "path")}
    files = []
    if rec["log"]:
        files.append(file_entry(folder / rec["log"], "session log", folder))
    if info:
        files.append(file_entry(folder / info["name"], "video (lossless FFV1)", folder))
        files.append(file_entry(folder / (info["name"][:-4] + "_frames.csv"), "time of every frame", folder))
        out = folder / "extract" / info["name"][:-4]
        for name in EXTRACT_FILES:
            files.append(file_entry(out / name, "extraction", folder))
    if rec["kind"] == "session":
        files.append(file_entry(folder / f"session_{rec['key']}_questionnaire.json",
                                "questionnaire after the session", folder))
        files.append(file_entry(folder / "plan.json", "flight plan", folder))
        files.append(file_entry(folder / "flights.csv", "results table", folder))
    for f in flights:
        files.append(file_entry(folder / f["id"], "flight folder", folder))
    rec["files"] = files
    rec["courses"] = {}
    for f in flights:
        key = f["course_key"]
        if key and key not in rec["courses"]:
            variant, level, opening = key.split("|")
            rec["courses"][key] = course_layout(variant, level, float(opening))
    rec["duration"] = (rec["t1"] - rec["t0"]) if rec["t0"] is not None and rec["t1"] is not None else None
    rec["counted"] = sum(f["status"] == "counted" for f in flights)
