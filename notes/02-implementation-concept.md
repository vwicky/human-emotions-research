# Step 2. Implementation concept

Status: draft of 6 Dec 2026. It fixed the shape of the system as planned then; libraries, versions, thresholds and formulas were left to step 3 (deep research) and step 4 (plan).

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


Input: the decisions of [step 1](01-research-idea.md#12-decisions).

## 1. Form of the system

Three parts in one repository:

| Part | What it is | Language | Role |
|---|---|---|---|
| Monitor | local web app, all inference in the browser | TypeScript | the product: live monitoring, operator task, session history |
| Research toolkit | command-line scripts | Python | training of the expression model, classical baselines, ONNX export and quantisation, benchmarks, offline evaluation of the pulse algorithms |
| Input helper | optional small background program | Python | global keyboard and mouse timing for real work sessions, sent to the Monitor on localhost |

Why a web app (alternatives are compared in step 1, section 8):

- nothing to install, runs on macOS, Windows, Linux and phones, so the hardware requirements can be measured on several devices;
- the camera permission model of the browser is simple and visible to the operator;
- "nothing leaves the device" can be demonstrated: the app keeps working with the network switched off;
- the model files are plain ONNX, so the same files are measured from Python on other runtimes.

What the web app cannot do, and how it is covered:

- no access to input outside its page: covered by the built-in operator task and the optional helper;
- no system metrics (CPU load, power) from inside the page: measured from outside during experiments;
- background tabs are throttled: the pipeline runs in workers, the app warns when it loses visibility.

## 2. Operating scenario

A UAV operator works at a ground control station: a laptop or console with one or two screens, keyboard, mouse or joystick. Missions last hours, with long monotonous phases and short phases of high load. The webcam looks at the face from the top of the screen.

1. The operator opens the Monitor, reads what is measured and why, and gives consent.
2. Camera check: face found, light and distance sufficient.
3. Calibration, 1 to 2 minutes at rest: the personal baseline of every indicator is stored.
4. Monitoring during the shift: indicators are updated every second, the state is shown to the operator, warnings appear when a threshold is held long enough.
5. End of session: a summary with timelines. Only aggregated indicators are stored. Raw video never leaves the page and is not written anywhere.

## 3. Pipeline

```
camera 30 fps
   │  frame + timestamp
   ▼
face tracking (MediaPipe Face Landmarker: 478 landmarks, 52 blendshapes, head pose)
   ├──► fatigue signs: eye closure, blinks, PERCLOS, yawns, head nods          every frame
   ├──► skin regions (forehead, cheeks) ► mean RGB ► POS ► band-pass ► spectrum
   │        ► heart rate + signal quality index                                 every second
   └──► aligned face crop ► expression CNN (ONNX) ► class probabilities
            ► smoothing ► valence, arousal                                      5 to 10 Hz

keyboard / mouse events (operator task page, or helper over localhost)
   └──► typing and pointer features over a sliding window                       every second

all channels ► features per second ► normalisation against the personal baseline
            ► quality-weighted fusion ► indicators: strain, fatigue, valence
            ► state with hysteresis ► dashboard, warnings, session log
```

Rates and budget (from step 1, section 8): landmarks at camera rate, under 33 ms per frame; expression model 5 to 10 Hz; fusion once per second; a state change is shown within about 1 s; a warning needs the condition to hold for several seconds.

Each channel reports a value together with a quality figure (face found, face size, light, motion, pulse signal-to-noise ratio, number of input events). Fusion uses only channels whose quality is sufficient.

## 4. Modules of the Monitor

| Module | Responsibility |
|---|---|
| capture | camera selection, constraints, frame timestamps |
| face tracker | landmarks, blendshapes, head pose; runs in a worker |
| expression classifier | face crop and alignment, ONNX inference, temporal smoothing, mapping to valence and arousal |
| fatigue estimator | blink detection, blink rate and duration, PERCLOS, yawns, nods |
| pulse estimator | region colour traces, POS (plus GREEN and CHROM for comparison), filtering, heart rate, quality index |
| input dynamics | features from key and pointer events; sources: operator task, helper |
| baseline | calibration procedure and per-operator profile |
| fusion | normalisation, quality weighting, indicators, state machine with hysteresis |
| alerts | warning rules, minimum duration, repeat suppression |
| storage | sessions, per-second samples, events, profiles, settings; export |
| operator task | UAV ground-station simulator with load levels and performance metrics |
| diagnostics | per-stage latency, frame rate, backend, model variant; benchmark mode |
| ui | screens listed below |

## 5. Interface ideas

Screens:

1. Start: purpose, what is measured, consent, camera choice, "works offline" badge.
2. Calibration: live face-quality hints (light, distance, pose), progress, resulting baseline.
3. Monitor (main):
   - state card: current state in words with confidence, and how long it has lasted;
   - three indicators as gauges: strain, fatigue, valence;
   - channel cards: expression distribution, eyes (blink rate, PERCLOS), pulse (bpm with quality), input (typing and pointer features);
   - timeline of the indicators for the last 5 to 30 minutes with event marks;
   - camera preview with optional overlay (landmarks, skin regions), can be hidden;
   - compact performance line: fps, latency, backend.
4. Operator task: map view with a target to keep in the reticle, alerts that need a timed response, short commands to type; load levels; score.
5. Sessions: list, one session in detail with charts and events, export, delete.
6. Settings and diagnostics: model variant, backend, thresholds, helper connection, reference pulse device, benchmark.

Rules for wording in the UI: indicators and "signs of", no statements about what the person feels. Language: Ukrainian, with English as a second language.

## 6. Data kept by the app

Aggregated values only:

- session: start, end, device and backend info, operator profile reference;
- sample (one per second): indicator values, per-channel features and quality;
- event: warnings, state changes, task events (alert shown, response time), markers;
- profile: baseline statistics from calibration;
- settings.

The exact schema is drawn in step 4.

## 7. Research toolkit

- data preparation for the expression model (open datasets only);
- training of a compact CNN; classical baselines on the same split;
- evaluation: accuracy, per-class F1, confusion matrices, cross-dataset check, video-level results with temporal aggregation;
- export to ONNX, FP32 / FP16 / INT8 variants, accuracy against latency and size;
- benchmark runner for several runtimes and devices;
- offline evaluation of the pulse algorithms on a dataset with reference signals;
- analysis of recorded sessions (exported from the Monitor) for the experimental chapter.

## 8. Planned experiments

1. Expression model: classical against CNN, accuracy against latency and size, effect of quantisation.
2. Real time: per-stage latency and frame rate on the Mac, a Windows or Linux PC and a phone; browser backends compared.
3. Pulse: algorithms compared on a public dataset; camera against a reference device if one is available.
4. Operator sessions: easy and hard blocks of the operator task, indicators against task performance and self-report.

## 9. Open points for steps 3 and 4

- datasets and architecture of the expression model, training recipe;
- formulas and thresholds of the fatigue signs;
- details of the pulse algorithm and of its quality index; reference device;
- which keyboard and mouse features are defensible;
- fusion rule and how to justify its weights;
- UI framework, charts, storage engine, exact versions;
- design of the operator task and of the session experiment.
