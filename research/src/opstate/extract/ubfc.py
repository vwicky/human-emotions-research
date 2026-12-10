"""Check of the pulse pipeline on UBFC-rPPG part 2 (6 subjects, finger oximeter reference).

    python -m opstate.extract.ubfc

The same face tracker and skin regions as the session extraction; heart rate of every method in
10 s windows every 1 s, against the mean reference heart rate of the same window. The windows
with all quality indices are kept in results/pulse/ubfc_windows.csv for the quality gate study
(decision B1, notes/06).
"""

from __future__ import annotations

import cv2
import numpy as np
import pandas as pd

from opstate.extract import rppg
from opstate.extract.face import REGIONS, FaceTracker
from opstate.paths import RAW, RESULTS, ensure

SUBJECTS = (1, 3, 4, 5, 8, 9)


def skin_traces(video) -> tuple[np.ndarray, dict]:
    tracker = FaceTracker()
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    times, traces, k = [], {name: [] for name in (*REGIONS, "all")}, 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        t = k / fps
        m = tracker.process(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), int(t * 1000))
        times.append(t)
        if m is None:
            for v in traces.values():
                v.append((np.nan,) * 3)
        else:
            total = np.zeros(3)
            area = 0
            for name in REGIONS:
                r, g, b, n = m[name]
                traces[name].append((r, g, b))
                total += np.array([r, g, b]) * n
                area += n
            traces["all"].append(tuple(total / max(area, 1)))
        k += 1
    tracker.close()
    return np.array(times), {name: np.array(v, dtype=np.float64) for name, v in traces.items()}


def main() -> None:
    rows = []
    for s in SUBJECTS:
        folder = RAW / "ubfc_rppg" / f"subject{s}"
        gt = np.loadtxt(folder / "ground_truth.txt")
        gt_hr, gt_t = gt[1], gt[2]
        times, traces = skin_traces(folder / "vid.mkv")
        found = np.isfinite(traces["all"]).all(axis=1).mean()
        for region in ("all", "forehead", "cheeks"):
            rgb = (traces["cheek_l"] + traces["cheek_r"]) / 2 if region == "cheeks" else traces[region]
            for w in rppg.windows(times, rgb):
                m = (gt_t >= w["t_start"]) & (gt_t <= w["t_end"])
                rows.append({"subject": s, "region": region, "face_found": found,
                             "reference_hr": float(gt_hr[m].mean()), **w})
        print(f"subject {s}: {len(times)} frames, face found in {found:.3f}", flush=True)
    df = pd.DataFrame(rows)
    out = ensure(RESULTS / "pulse")
    df.to_csv(out / "ubfc_windows.csv", index=False)
    all_regions = df[df.region == "all"]
    print(f"\n{len(all_regions)} windows of 10 s (region: forehead + cheeks)")
    print("method   MAE bpm   RMSE   within 5 bpm   median SNR dB")
    for m in rppg.METHODS:
        err = all_regions[f"{m}_hr"] - all_regions["reference_hr"]
        print(f"{m:6s}   {err.abs().mean():6.2f}  {np.sqrt((err ** 2).mean()):6.2f}   "
              f"{(err.abs() <= 5).mean():8.3f}      {all_regions[f'{m}_snr'].median():6.2f}")
    for region in ("forehead", "cheeks"):
        sub = df[df.region == region]
        print(f"POS on {region}: MAE {(sub['pos_hr'] - sub['reference_hr']).abs().mean():.2f} bpm")


if __name__ == "__main__":
    main()
