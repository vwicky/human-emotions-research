"""One row per second of flight under the pilot's control, for every flight attempt of a user.

Each row holds what was measured in that second: the face signals (when the attempt has video), the
control inputs, the motion of the drone and the errors that happened. The table is the base of all
figures: a figure states which seconds it takes the signals from and which seconds the errors.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

FLIGHT_DIR = re.compile(r"^(\d{8}-\d{6})_f(\d+)_([A-Za-z0-9]+)_([A-Za-z]+)(?:_(.+))?$")
AXES = ("pitch", "roll", "climb", "yaw")
REVERSAL_GAP = 0.1          # a reversal: the stick turns back by at least this much of its range
MIN_SECONDS = 20            # an attempt shorter than this under the pilot's control is left out

# signals by channel; the order is the order of the figures
FACE = {
    "eyes": ["blinks", "eyes_closed", "gaze_dispersion", "gaze_h", "gaze_v"],
    "head": ["head_speed", "head_yaw", "head_pitch", "head_distance", "body_motion"],
    "expression": ["strain", "vit_neutral", "vit_happiness", "vit_surprise", "vit_sadness", "vit_anger", "vit_fear",
                   "mini_xception_neutral", "mini_xception_happiness", "mini_xception_sadness",
                   "mini_xception_anger", "mini_xception_fear"],
    "pulse": ["pos_hr", "pos_snr"],
}
CONTROLS = ["stick_rate", "stick_deflection", "stick_reversals", "buttons"]
DRONE = ["speed", "wobble", "height", "route_dev"]
ERRORS = ["hit", "gate_miss", "upset", "bad_answer"]         # 'error' is their sum
FLYING = ["hit", "gate_miss", "upset"]                       # 'flying_error': errors that happen at a moment
CHANNELS = {**FACE, "controls": CONTROLS, "drone": DRONE}
LABELS = {
    "blinks": "blinks", "eyes_closed": "eyes closed", "gaze_dispersion": "gaze spread", "gaze_h": "gaze left-right",
    "gaze_v": "gaze up-down", "head_speed": "head speed", "head_yaw": "head turn", "head_pitch": "head nod",
    "head_distance": "distance to screen", "body_motion": "body motion", "strain": "face tension",
    "vit_neutral": "neutral (ViT)", "vit_happiness": "happiness (ViT)", "vit_surprise": "surprise (ViT)",
    "vit_sadness": "sadness (ViT)", "vit_anger": "anger (ViT)", "vit_fear": "fear (ViT)",
    "mini_xception_neutral": "neutral (mini-Xception)", "mini_xception_happiness": "happiness (mini-Xception)",
    "mini_xception_sadness": "sadness (mini-Xception)", "mini_xception_anger": "anger (mini-Xception)",
    "mini_xception_fear": "fear (mini-Xception)", "pos_hr": "pulse rate", "pos_snr": "pulse signal quality",
    "stick_rate": "stick speed", "stick_deflection": "stick deflection", "stick_reversals": "stick reversals",
    "buttons": "button presses", "speed": "flight speed", "wobble": "drone wobble", "height": "height",
    "route_dev": "distance from route",
    "hit": "hits on objects", "gate_miss": "missed gates", "upset": "upsets", "bad_answer": "bad answers",
    "error": "all errors", "flying_error": "any flying error",
}


def _jsonl(path: Path) -> list[dict]:
    rows = []
    if path.exists():
        for line in path.read_text(errors="replace").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def _reversals(values: np.ndarray, times: np.ndarray, gap: float = REVERSAL_GAP) -> list[float]:
    """Times at which a stick turns back by at least `gap`."""
    out, direction, ref = [], 0, float(values[0])
    for x, t in zip(values[1:].tolist(), times[1:].tolist(), strict=True):
        if direction == 0:
            if abs(x - ref) >= gap:
                direction, ref = (1 if x > ref else -1), x
        elif direction > 0:
            if x > ref:
                ref = x
            elif ref - x >= gap:
                out.append(t)
                direction, ref = -1, x
        elif x < ref:
            ref = x
        elif x - ref >= gap:
            out.append(t)
            direction, ref = 1, x
    return out


def face_signals(user: Path) -> pd.DataFrame:
    """Per-second face signals of all videos of the user, by host time."""
    parts = []
    for path in sorted((user / "extract").glob("*/signals.parquet")):
        sig = pd.read_parquet(path)
        if "t" in sig and len(sig):
            sig["recording"] = path.parent.name
            parts.append(sig)
    if not parts:
        return pd.DataFrame(columns=["t", "recording"])
    return pd.concat(parts, ignore_index=True).sort_values("t").reset_index(drop=True)


def attempt_seconds(folder: Path, face: pd.DataFrame) -> pd.DataFrame | None:
    """The seconds of one flight attempt, from the hand-over to the pilot to the end of the telemetry."""
    name = FLIGHT_DIR.match(folder.name)
    meta = json.loads((folder / "flight.json").read_text()) if (folder / "flight.json").exists() else {}
    try:
        tel = pd.read_csv(folder / "telemetry.csv", on_bad_lines="skip", low_memory=False)
    except (OSError, ValueError, pd.errors.EmptyDataError):
        return None
    if "host_time" not in tel or len(tel) < 50:
        return None
    for column in tel.columns:
        if column not in ("mode", "view"):
            tel[column] = pd.to_numeric(tel[column], errors="coerce")
    tel = tel[np.isfinite(tel.host_time)].sort_values("host_time").reset_index(drop=True)
    manual = tel[tel["mode"] == "POSCTL"]
    if manual.empty:
        return None
    t0, t1 = float(manual.host_time.iloc[0]), float(tel.host_time.iloc[-1])
    n = int(t1 - t0)
    if n < MIN_SECONDS:
        return None
    tel = tel[tel.host_time >= t0].reset_index(drop=True)
    tel["sec"] = np.minimum((tel.host_time - t0).astype(int), n - 1)
    dt = np.clip(np.gradient(tel.host_time.to_numpy()), 1e-3, 0.5)
    sticks = tel[[f"stick_{a}" for a in AXES]].fillna(0).to_numpy()
    tel["stick_rate"] = np.abs(np.gradient(sticks, axis=0) / dt[:, None]).sum(axis=1)       # full ranges per second
    tel["stick_deflection"] = np.abs(sticks).sum(axis=1)
    tel["speed"] = np.hypot(tel.vx, tel.vy)
    tel["wobble"] = np.degrees(np.hypot(tel.roll_rate, tel.pitch_rate))
    # above the ground under the drone; flights before the hill route have no such column, and there
    # the ground is level, so the height is the z of the position
    tel["height"] = tel["height"].fillna(tel.z) if "height" in tel else tel.z
    rows = tel.groupby("sec")[["stick_rate", "stick_deflection", "speed", "wobble", "height", "route_dev",
                               "wind_speed"]].mean().reindex(range(n))
    turns = [t for k in range(4) for t in _reversals(sticks[:, k], tel.host_time.to_numpy())]
    rows["stick_reversals"] = np.bincount([min(int(t - t0), n - 1) for t in turns], minlength=n)[:n]

    events = _jsonl(folder / "events.jsonl")
    counts = {k: np.zeros(n, dtype=int) for k in (*ERRORS, "hit_ground", "buttons")}
    device = None
    # a gate left out on Control's instruction is logged as missed, but it is the right answer
    told = {int(str(e.get("variant")).split()[-1]) for e in events
            if e.get("event") == "distraction" and e.get("kind") == "D5" and e.get("outcome") == "success"
            and str(e.get("variant")).split()[-1].isdigit()}
    for e in events:
        kind, t = e.get("event"), e.get("host_time")
        if kind == "input":
            device = "keys" if "eyboard" in str(e.get("device")) or e.get("device") in (None, "keys") else "pad"
        if t is None or not t0 <= t < t0 + n:
            continue
        sec = int(t - t0)
        if kind == "impact_object":
            counts["hit" if e.get("object") != "ground" else "hit_ground"][sec] += 1
        elif kind == "gate" and e.get("result") != "passed" and e.get("gate") not in told:
            counts["gate_miss"][sec] += 1
        elif kind == "upset":
            counts["upset"][sec] += 1
        elif kind == "distraction" and e.get("outcome") in ("wrong", "late", "missed"):
            counts["bad_answer"][sec] += 1
        elif kind == "button" and e.get("down"):
            counts["buttons"][sec] += 1
    for key, values in counts.items():
        rows[key] = values
    phase = meta.get("phase") or "measured"
    if phase == "free":
        rows["gate_miss"] = 0                   # a free flight has no route to fly
    # recordings made before the pilot window named the object of an impact cannot tell a hit from a landing
    hits_known = any(e.get("event") == "impact_object" for e in events) or not any(
        e.get("event") == "impact" for e in events)
    rows["errors_known"] = hits_known
    rows["error"] = rows[ERRORS].sum(axis=1)
    rows["flying_error"] = rows[FLYING].sum(axis=1)

    rows["t"] = t0 + np.arange(n)
    signals = [c for group in FACE.values() for c in group]
    if len(face):
        # the face second that holds the flight second (both are one second long)
        at = pd.merge_asof(rows[["t"]].assign(t=rows.t + 0.5), face[["t", "recording", *[c for c in signals if c in face]]],
                           on="t", direction="backward", tolerance=1.0)
        for column in at.columns[1:]:
            rows[column] = at[column].to_numpy()
    for column in (*signals, "recording"):
        if column not in rows:
            rows[column] = np.nan
    rows["has_face"] = bool(rows[signals[:5]].notna().any().any())
    rows.insert(0, "attempt", folder.name)
    rows.insert(1, "sec", np.arange(n))
    rows["flight"] = meta.get("flight", int(name.group(2)) if name else None)
    rows["phase"] = phase
    rows["level"] = meta.get("level") or (name.group(4) if name else None)
    rows["course"] = meta.get("course")
    # the short route (12 gates, courses a to d) or the long one (40 gates, e to h, with weather)
    rows["route"] = meta.get("route") or ("long" if str(meta.get("course")) in "efgh" and meta.get("course") else "short")     # or "hills"
    rows["counted"] = not folder.name.endswith(("_restarted", "_void", "_repeated"))
    rows["device"] = device
    return rows.reset_index(drop=True)


def user_seconds(user: Path) -> pd.DataFrame:
    """All attempts of one user. Trial folders of the development (recordings/_trials) are not read."""
    user = Path(user)
    face = face_signals(user)
    parts = []
    for folder in sorted(user.iterdir()):
        if folder.is_dir() and FLIGHT_DIR.match(folder.name) and (folder / "telemetry.csv").exists():
            rows = attempt_seconds(folder, face)
            if rows is not None:
                rows.insert(0, "user", user.name)
                parts.append(rows)
    if not parts:
        raise SystemExit(f"no flight attempts with telemetry in {user}")
    return pd.concat(parts, ignore_index=True)
