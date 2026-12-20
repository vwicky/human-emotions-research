# Step 4. Implementation plan

Status: plan of 6 Dec 2026.

Read this first (added 20 Dec 2026, when the notes were checked before the report). This file is the plan as it stood on 6 Dec 2026 and is kept as the record of how the work began. The design changed on 10 Dec 2026 ([08-uav-case.md](08-uav-case.md)), and the text below was not rewritten. What it says and what was done instead:

- a browser application with a live dashboard and warnings to the operator: replaced by a local Python application (session window in PySide6, pilot window, offline extraction and a report page);
- no storage of raw video: replaced by a lossless video of every session, kept locally;
- an own expression network trained on FER+, with half-precision and 8-bit variants and several runtimes: not done; ready-made models are compared and two of them are used (notes 05);
- merged indicators of strain, fatigue and valence with fixed weights, a state machine and a sensitivity analysis of the weights: dropped; the signals stay separate and are tested against flight errors;
- valence and arousal computed from the class probabilities: not implemented; valence and arousal are the pilot's own ratings;
- keyboard and mouse dynamics and an input helper: dropped (14 Dec); in the flights the gamepad and the keys are logged by name;
- an own multi-task page in the manner of MATB, blocks of 4 to 5 minutes with ISA probes: replaced by simulated flights (PX4 SITL, Gazebo, QGroundControl) with ratings after each flight;
- a pulse reference (chest strap, oximeter or phone application), UBFC-Phys and SCAMPS: none used; only six subjects of UBFC-rPPG, and the pulse turned out not measurable in the own recordings;
- eye aspect ratio with a personal threshold, PERCLOS alarm levels and a nod detector: built instead from the eyeBlink blendshape (peaks, closure relative to the person's own range); no nod detector;
- an SQLite store: the data are files (JSON lines, CSV, Parquet, video), see experiment/protocol/README.md;
- tests on a phone and on a Windows or Linux computer: not done; everything ran on one MacBook;
- EmotiEffLib and HSEmotion appear here as candidates and with numbers: they are of Russian origin and were excluded by the author (notes 05, decision A5); neither they nor their numbers go into the report.
- "Nothing built yet", "participants: the author only", "deadline within a week" and publishing on GitHub Pages at the end of this file were never updated: the system was built (notes 08), a second pilot flew training drills, and the date was declared not binding on 10 Dec.

The plan said that a log of what was built would be kept at the end of this file; that log is notes 08 instead.

Input: [idea](01-research-idea.md), [concept](02-implementation-concept.md), [research](03-deep-research.md).

## 1. Repository layout

```
app/        Monitor: local web app (Vite, Svelte, TypeScript)
research/   research toolkit (Python, uv)
helper/     optional input helper (Python)
report/     the report and its figures (step 6)
notes/      working notes
docs/       task and requirements
```

### app/

```
src/
  core/               framework-free domain code, unit-tested
    capture/          frame sources: camera, video file with synthetic timestamps
    face/             face tracker client, landmark index sets, geometry helpers
    expression/       crop and preprocessing, classifier client, valence / arousal mapping
    fatigue/          blink detector, PERCLOS, yawn and nod detectors, fatigue features
    pulse/            region sampler, resampler, POS / CHROM / GREEN, spectrum, quality, estimator
    input/            key and pointer event model, feature extractors, sources (task, helper)
    baseline/         robust statistics, calibration, operator profile
    fusion/           channel scores, fusion engine, state machine, alerts
    storage/          database client, repositories, schema and migrations
    diagnostics/      stage timers, benchmark mode
    session/          session controller: wires the pipeline together
  workers/            vision worker (MediaPipe), inference worker (ONNX Runtime), database worker (SQLite)
  task/               operator task: scenario, tracking, alerts, commands, scoring
  ui/                 screens and components, charts
  i18n/               Ukrainian and English strings
public/
  models/             expression model (ONNX), face landmarker model
  vendor/             wasm files of MediaPipe, ONNX Runtime and SQLite, copied from the packages
tests/                unit tests (Vitest), end-to-end tests with a fake camera (Playwright)
```

### research/

```
src/<package>/
  data/               FER+ and RAVDESS preparation, UBFC readers
  models/             CNN definitions
  train.py            training loop
  baselines/          HOG, LBP, landmark geometry, blendshapes + classical classifiers
  evaluate.py         metrics, confusion matrices, cross-dataset and video-level evaluation
  export.py           ONNX export, FP16, INT8
  benchmark.py        latency on runtimes and providers
  rppg/               GREEN, CHROM, POS, heart rate, quality; evaluation on datasets
  sessions/           analysis of sessions exported from the Monitor
configs/              experiment configurations
results/              tables and figures used by the report
tests/
```

The pulse algorithms exist twice by design: in TypeScript (live) and in Python (offline evaluation). Shared test vectors generated in Python are checked by the TypeScript unit tests, so both implementations provably compute the same thing.

## 2. Technology

| Part | Choice |
|---|---|
| Web build | Vite, Svelte 5, TypeScript |
| Face tracking | @mediapipe/tasks-vision 1.3 (Face Landmarker, GPU delegate with CPU fallback) |
| Expression inference | onnxruntime-web 1.31, wasm backend by default, WebGPU as an option for the benchmark |
| Storage | @sqlite.org/sqlite-wasm with opfs-sahpool, in a worker |
| Charts | uPlot |
| Offline | vite-plugin-pwa |
| Web tests | Vitest, Playwright |
| Research | Python with uv, PyTorch 2.15, scikit-learn, scikit-image, ONNX, ONNX Runtime 1.32, MediaPipe (Python), SciPy, pandas, matplotlib |
| Helper | Python, pynput, websockets |

Exact versions are pinned by lock files. No cross-origin isolation is required anywhere.

## 3. Expression model

- Data: FER+ (8 classes), official split. Target: the vote distribution of 10 taggers (soft labels).
- Input: 64x64, one channel.
- Architecture: compact residual CNN with ReLU only, in two or three widths, to draw an accuracy against latency curve. Reference models: VGG13 of the FER+ paper, mini-Xception.
- Training: from scratch on the Mac (MPS), augmentation (affine, flip, random erasing), balanced sampling, cosine schedule, several seeds.
- Run-time crop: face box from MediaPipe landmarks with a margin chosen to match the framing of FER2013 faces, grayscale, 64x64.
- Shipped variant: FP32. Studied variants: FP16, INT8.
- Classical baselines on the same split: HOG + SVM, LBP + SVM, landmark geometry + SVM, 52 blendshapes + MLP.

## 4. Indicators

Three indicators on a 0 to 100 scale, each with a confidence (share of usable evidence):

| Indicator | Evidence, with direction against the personal baseline |
|---|---|
| Fatigue | PERCLOS ↑, mean blink duration ↑, long eye closures ↑, yawns ↑, head nods ↑, blink rate ↑, idle share of input ↑, reaction time in the task ↑ |
| Strain | heart rate ↑, arousal of expression ↑, negative valence ↑, blink rate ↓, correction rate ↑, variability of typing rhythm ↑, pointer speed and accuracy pattern, tracking error in the task ↑ |
| Valence | expression only |

Rules:

1. Each feature x is scored as z = (x − median) / (1.4826 · MAD) against the baseline, with its sign set by the direction in the table, clipped to 0..3.
2. Channel score s_m is the mean of its feature scores; channel quality q_m is in 0..1.
3. Indicator = Σ(w_m · q_m · s_m) / Σ(w_m · q_m), scaled to 0..100. Below a floor of Σ(w_m · q_m) the output is "insufficient data".
4. Initial weights (design assumptions, studied by sensitivity analysis): face 0.5, pulse 0.3, input 0.2.
5. State: norm, strain, fatigue, overload (both high), insufficient data. Smoothing over 60 s, separate on and off thresholds, minimum duration, refractory period after a warning.

## 5. Storage schema

| Table | Content |
|---|---|
| operator | local operator profile |
| baseline_profile, baseline_feature | calibration results: median, MAD and count per feature |
| session | start, end, mode, device and backend info, model variant, app version |
| sample | per second: indicators, confidences, state |
| face_sample | per second: expression probabilities, valence, arousal, EAR, blink rate, PERCLOS, yawns, head pose, face quality |
| pulse_sample | per second: heart rate, SNR, quality, reference heart rate if a strap is connected |
| input_sample | per second: keyboard and pointer features, event counts |
| event | warnings, state changes, visibility gaps, markers |
| task_block, task_trial, tracking_sample | operator task: load level, alerts and commands with response times, tracking error per 15 s |
| self_report | NASA-TLX, KSS, SAM, ISA answers |
| perf_sample | frame rate and per-stage latency |
| setting | key and value |

No image, video, audio or key content is stored.

## 6. Operator task

A UAV ground-station page in the MATB genre, original design:

- tracking: a ground target moves on a map view; the operator keeps the reticle on it with the mouse;
- alerts: telemetry warnings (link, battery, altitude, wind) appear and need the matching key within a time limit;
- commands: short fixed waypoint codes to type and confirm.

Three load levels (alert rate about 3, 10 and 20 per minute, target speed, command deadline). A session script: training, calibration, blocks in randomised order with self-reports after each.

## 7. Experiments

| No. | Experiment | Output |
|---|---|---|
| 1 | Expression: classical baselines against CNN variants on FER+ | accuracy, macro-F1, confusion matrix, parameters, size |
| 2 | Ablations: soft against hard labels, input size, model width | table |
| 3 | Cross-dataset: RAVDESS clips, frame-level against aggregated decisions | accuracy, macro-F1 |
| 4 | Model variants: FP32, FP16, INT8 | accuracy, size, latency on ONNX Runtime CPU, CoreML, browser wasm and WebGPU |
| 5 | Real time: per-stage latency and frame rate on the Mac, a Windows or Linux PC, a phone; CPU throttling | table, budget check |
| 6 | Pulse: GREEN, CHROM, POS on UBFC-rPPG and part of UBFC-Phys; quality gate | MAE, RMSE, coverage; live check against a reference if available |
| 7 | Fatigue signs: blink detection by EAR and by blendshapes on own annotated clips | precision, recall |
| 8 | Operator sessions: easy, medium, hard blocks | indicators against load level, task performance and self-report |
| 9 | Fusion: sensitivity to weights; false warnings per hour | table |

## 8. Build stages

Each stage ends with tests passing, a commit and a push.

1. Research toolkit: data preparation, baselines, CNN training, evaluation, ONNX export (experiments 1 to 3).
2. App skeleton: capture, vision worker, overlay, diagnostics.
3. Expression in the browser and the fatigue estimator.
4. Pulse: Python implementation and dataset evaluation, TypeScript implementation, shared test vectors (experiment 6).
5. Input dynamics and the operator task.
6. Baseline, fusion, state machine, alerts, storage, session screens.
7. Input helper and the reference heart-rate strap over Web Bluetooth.
8. Languages, offline mode, end-to-end tests with a fake camera, screenshots.
9. Remaining experiments (4, 5, 7, 8, 9) and the analysis of results.

## 9. Risks

| Risk | Mitigation |
|---|---|
| The expression model trained on 48x48 web images transfers poorly to a live webcam | crop matched to the training framing, temporal smoothing, honest cross-dataset numbers, expression is one of several channels |
| Pulse fails under motion or poor light | quality gate, "no reading" instead of a wrong value, operator guidance at calibration |
| Input dynamics carry little signal | lowest weight, reported as such, task performance used as the stronger behavioural evidence |
| No labelled operator data exists | controlled load levels in the operator task, self-reports, results presented as a feasibility check |
| Browser differences (Safari, phones) | wasm path as the default, feature detection, early test on a real phone |
| FER2013 pixels need a source with the right row order | verify alignment against FER+ labels before training |

## 10. Decisions on scope (6 Dec 2026)

| Question | Decision |
|---|---|
| Deadline | within a week. The core is built fully: face, pulse, operator task, fusion, storage. The helper, the Bluetooth strap and the phone tests are kept minimal. |
| Participants of the session experiment | the author only. Reported as a single-subject feasibility check. |
| Hosting | GitHub Pages: the static build is public, all processing and data stay in the visitor's browser. |
| Name | no brand name. The interface is titled by what it is: «Монітор стану оператора». |

## 11. Build log

Nothing built yet.
