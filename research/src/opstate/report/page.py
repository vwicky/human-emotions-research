"""Writes the report: index.html (styles and script inlined), data/*.js and the preview clips.

A page opened from the disk cannot fetch files, so the data are scripts: data/index.js lists the
recordings and data/rec_<k>.js holds one recording each, loaded when it is selected.
"""

from __future__ import annotations

import json
from pathlib import Path

from opstate.report import collect as c
from opstate.report.clips import make_clips

HERE = Path(__file__).parent


def clip_jobs(rec: dict) -> list[dict]:
    """A clip for every rest and every flight attempt of the recording."""
    jobs, rests = [], 0
    for span in rec["spans"]:
        if span["kind"] == "rest":
            rests += 1
            jobs.append({"name": "rest" if rests == 1 else f"rest_{rests}", "label": "Rest",
                         "t0": span["t0"], "t1": span["t1"]})
    for f in rec["flights"]:
        if f["span"][0] is None or f["span"][1] is None:
            continue
        label = f"F{f['number']}" if f["number"] is not None else "F"
        if f["status"] != "counted":
            label += f" {f['status']}"
        jobs.append({"name": f["id"], "label": label, "t0": f["span"][0], "t1": f["span"][1]})
    return sorted(jobs, key=lambda j: j["t0"])


def add_clips(rec: dict, folder: Path, out: Path, make: bool, jpeg: bool, log) -> set[str]:
    """Fills rec["clips"]; returns the clip files of this recording that the page uses."""
    info = rec.pop("_video", None)
    rec["clips"], rec["clip_note"] = [], None
    if info is None:
        rec["clip_note"] = "No video in this recording."
        return set()
    if info.get("frame_times") is None:
        rec["clip_note"] = "The video has no readable frame list (_frames.csv), so no clips were cut."
        return set()
    jobs = clip_jobs(rec)
    video = Path(info["path"])
    mesh = folder / "extract" / video.stem / "mesh.npy"
    if make:
        done = make_clips(video, info["frame_times"], mesh if mesh.exists() else None, jobs, out / "clips",
                          jpeg=jpeg, log=log)
    else:
        try:
            known = json.loads((out / "clips" / "index.json").read_text())
        except (OSError, ValueError):
            known = {}
        keys = {j["name"]: f"{video.stem}__{j['name']}" for j in jobs}
        done = {name: known[key] for name, key in keys.items()
                if key in known and (out / known[key]["file"]).exists()}
    for job in jobs:
        if job["name"] in done:
            rec["clips"].append({"name": job["name"], "label": job["label"], **done[job["name"]]})
    if not rec["clips"]:
        rec["clip_note"] = ("Clips were not generated (--no-clips)." if not make
                            else "No clip could be cut: the video does not cover the rest or a flight.")
    return {clip["file"].split("/", 1)[1] for clip in rec["clips"]}


def write_report(user: dict, out: Path, clips: bool = True, jpeg: bool = False, log=print) -> Path:
    folder = Path(user["folder"])
    out.mkdir(parents=True, exist_ok=True)
    data = out / "data"
    data.mkdir(exist_ok=True)
    for old in data.glob("*.js"):
        old.unlink()
    used: set[str] = set()
    entries = []
    for k, rec in enumerate(user["recordings"], start=1):
        used |= add_clips(rec, folder, out, clips, jpeg, log)
        name = f"data/rec_{k}.js"
        entries.append({
            "id": rec["id"], "kind": rec["kind"], "key": rec["key"], "t0": rec["t0"], "t1": rec["t1"],
            "duration": rec["duration"], "counted": rec["counted"], "attempts": len(rec["flights"]),
            "video": rec["video"] is not None, "extracted": rec["signals"] is not None, "file": name})
        payload = json.dumps(c.clean(rec), ensure_ascii=False, separators=(",", ":"))
        (out / name).write_text(f"REPORT.loaded({json.dumps(rec['id'])},{payload});\n", encoding="utf-8")
    # clips of recordings or flights that no longer exist
    clip_dir = out / "clips"
    if clip_dir.is_dir() and clips:
        for path in clip_dir.iterdir():
            if path.name not in used and path.name != "index.json":
                if path.is_dir():
                    for p in path.iterdir():
                        p.unlink()
                    path.rmdir()
                else:
                    path.unlink()
    index = {
        "user": user["user"], "folder": user["folder"], "generated": user["generated"], "recordings": entries,
        "defs": {"pulse_snr_gate": c.PULSE_SNR_GATE, "pulse_min_share": c.PULSE_MIN_SHARE,
                 "rest_deflection": c.REST_DEFLECTION, "full_deflection": c.FULL_DEFLECTION,
                 "reversal_gap": c.REVERSAL_GAP, "blink_window": c.BLINK_WINDOW}}
    (data / "index.js").write_text("REPORT.index = " + json.dumps(c.clean(index), ensure_ascii=False) + ";\n",
                                   encoding="utf-8")
    html = (HERE / "template.html").read_text(encoding="utf-8")
    html = (html.replace("__USER__", user["user"].replace("<", "").replace("&", ""))
            .replace("__CSS__", (HERE / "report.css").read_text(encoding="utf-8"))
            .replace("__JS__", (HERE / "report.js").read_text(encoding="utf-8")))
    target = out / "index.html"
    target.write_text(html, encoding="utf-8")
    return target
