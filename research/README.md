# Research toolkit

Python package `opstate` (environment: `uv sync` in this folder) for the method comparisons of the work.

| Module | Content |
|---|---|
| `opstate.data.ferplus` | FER2013 images with the FER+ labels, label processing of the FER+ authors |
| `opstate.baselines` | HOG and LBP features, MediaPipe landmark geometry |
| `opstate.compare.convert` | the four ready expression models to ONNX, without TensorFlow (Keras weights read with h5py) |
| `opstate.compare.ready` | the ready models behind one interface (ONNX Runtime, FER+ class order) |
| `opstate.compare.faces` | KDEF and RAVDESS test sets as MediaPipe face crops |
| `opstate.compare.classical` | four classical feature families with linear and RBF SVMs |
| `opstate.compare.evaluate` | the comparison: `ready`, `classical`, `latency`, `report` stages |
| `opstate.extract.face` | MediaPipe face (mesh, blendshapes, head pose, skin regions) and upper-body tracking |
| `opstate.extract.rppg` | pulse methods GREEN, ICA, CHROM, POS, LGI, OMIT with SNR and peak-ratio quality indices |
| `opstate.extract.ubfc` | check of the pulse pipeline on UBFC-rPPG (windows kept for the quality-gate study) |
| `opstate.extract.pulse_gate` | quality gate study for the pulse: error against coverage, window length, transfer to unseen subjects |
| `opstate.extract.session` | extraction of all webcam signals from a session video, per frame, per second and per segment |
| `opstate.report` | local HTML report of a user's recordings: flights, webcam signals over time, flight map, control statistics, face preview clips |
| `opstate.analysis` | signals before an error against the error: correlations, a regression tested on unseen flights, five figures for the report |
| `opstate.train`, `opstate.models` | training of own models (kept as a possible extension; not used, decision A6 in notes/05) |

Data (`data/`, not in git): `data/raw` holds the datasets (FER2013 + FER+ labels, KDEF, RAVDESS, UBFC-rPPG), `data/models` the downloaded and converted models, `data/processed` caches and fitted classifiers.

Run the expression comparison:

    uv run python -m opstate.compare.convert
    uv run python -m opstate.compare.evaluate ready
    uv run python -m opstate.compare.evaluate classical    # about 50 minutes (RBF SVMs)
    uv run python -m opstate.compare.evaluate latency
    uv run python -m opstate.compare.evaluate report       # results/compare/summary.md

Results: `results/compare/` (one JSON per method with all metrics and confusion matrices, the scores per test sample, `summary.md`).

Run the pulse quality gate study (decision B1):

    uv run python -m opstate.extract.pulse_gate traces     # face tracking of the UBFC videos, cached (about 1 min)
    uv run python -m opstate.extract.pulse_gate windows    # about 30 s
    uv run python -m opstate.extract.pulse_gate report [recordings/.../pulse.parquet ...]

Results: `results/pulse/` (`gate_summary.md`, `gate.json`, `gate.png`, the windows in `gate_windows.csv`).

Extract the webcam signals of a participant's sessions (about a third of the video's length):

    uv run python -m opstate.extract.session ../recordings/P00

Output per session video in `recordings/<participant>/extract/<video>/`: `frames.parquet`, `mesh.npy`, `pose.parquet`, `emotions.parquet` (ViT and mini-Xception), `pulse.parquet`, `signals.parquet`, `segments.csv` (see the module docstring).

Report of a user's recordings (after the extraction, or before it for the flight data only):

    uv run python -m opstate.report ../recordings/<user> --open

Output in `recordings/<user>/report/`: `index.html` (opens from the disk, no network, light theme), `data/` (one script per recording) and `clips/` (face preview per rest and flight: H.264, 320 px, 10 frames/s, with the face mesh from `mesh.npy`). The first run reads every session video once from the start (the FFV1 files cannot be searched by frame), about 6 minutes for a one-hour session by estimate; later runs keep the clips that are up to date. `--no-clips` skips the videos. The page lists what is missing (no extraction, no ratings, an older course layout) instead of guessing. It shows a face and answers: it stays local and is not shared without the person's consent. The session window starts the extraction and the report with one button.

Signals against errors (after the extraction; attempts without video give the control and drone signals only):

    uv run python -m opstate.analysis ../recordings/<user> [more users]
    uv run python -m opstate.analysis.embedding ../recordings/<user>     # UMAP map of the combined signals, hits marked (about 30 s)
    uv run python -m opstate.analysis.ratings ../recordings/<user>       # face signals of a flight against its ratings (exploratory)

Output in `results/operator/<users>/`: `en/` and `uk/` with `fig1_heatmap.png` (signals against kinds of errors), `fig2_ranking.png` (signals ranked by their correlation with a coming hit), `fig3_around_hit.png` (signals from 10 s before to 8 s after a hit), `fig4_regression.png` (probability of a hit predicted on unseen flights: predicted against real share, residuals, sources compared), `fig5_flights.png` (errors of a flight against its ratings), `fig6_signals_by_lead.png` (each signal at 0 to 8 s before the hit) and `fig7_windows.png` (AUC and F1 by time to the hit and by seconds of signal used); `tables.md` with the comparison of windows, the tables behind the figures as CSV and `summary.json`. A moment of a flight takes its signals from the 5 s before it and its errors from the 3 s after it; moments with an error in the 9 s before are left out, so the reaction to an earlier error is not counted as a sign of the next one. Intervals are bootstraps over flight attempts; models are tested on attempts they were not fitted on. `opstate.analysis.ratings` writes `ratings_signals.csv`: Spearman's correlation of the flight means of the face signals with the stress, valence, arousal and NASA-TLX ratings of the same flight, with a mark for the pairs that pass the Bonferroni correction (many pairs, few flights: a first look, not a result). The method and its limits are in notes/08 (14 Dec 2026).
