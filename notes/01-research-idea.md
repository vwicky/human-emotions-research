# Step 1. Research idea

Status: done on 6 Dec 2026. The decisions are in the last section.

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
- section on OpenCV: version 5.1 is called verified here; it later crashed on the UBFC videos and the project pins OpenCV below 5 (notes 06).
- two statements here are contradicted later and are not to be quoted: a state of the art of about 91.6 % on FER+ (03 gives 87 to 89 %), and a webcam heart rate "usable, about 2 bpm" (notes 06 and the own recordings say otherwise). SWELL-KW has no face video in the form used here (features only, notes 07).

Topic of the course work: «Методи і засоби визначення емоційного стану операторів з використання штучного інтелекту».
Required report skeleton: [docs/task](../docs/task/).

Legend for sources: [V] page opened and checked during the scan, [M] standard reference quoted from memory, to be opened before it is cited in the report.

## 1. Who the system is for

"Operator" here means a person in a human-machine system who works at a console for a long shift: dispatchers, control-room and SCADA operators, air traffic controllers, UAV operators, drivers, call-centre agents.

Why the state of the operator matters:

- human error is involved in a large share of incidents in safety-critical domains (60 to 80 % is the usual figure for aviation, Shappell and Wiegmann, FAA; seen as a snippet only, find the primary source);
- performance depends on arousal (Yerkes and Dodson 1908 [M]) and on how the operator compensates under strain (Hockey 1997, the origin of the term "operator functional state" [M]).

What the literature really measures: mostly workload, fatigue and stress. Discrete emotions are the smaller part. The Ukrainian terms are «функціональний стан оператора» and «психоемоційний стан».

Anchor surveys:

- Halin et al., driver monitoring survey, Sensors 2021, doi:10.3390/s21165558 [V]
- Pan et al., fatigue detection in air traffic controllers, IEEE Access 2024, doi:10.1109/ACCESS.2024.3513292 [V]
- Alreshidi et al., psychophysiological data and ML for aviation safety, IEEE Access 2024, doi:10.1109/ACCESS.2024.3349495 [V]
- Masi et al., stress and workload assessment in aviation, Sensors 2023, PMC10098909 [V]
- Kostenko et al., operator functional state in drone swarm piloting, Frontiers in Psychology 2022, doi:10.3389/fpsyg.2021.770000 [V]
- Bromuri et al., stress of call-centre agents, J. Service Management 2021, doi:10.1108/JOSM-06-2019-0163 [V]
- Schmidt et al., wearable-based affect recognition, Sensors 2019, doi:10.3390/s19194079 [M]
- Giannakakis et al., stress detection from biosignals, IEEE TAC 2022, doi:10.1109/TAFFC.2019.2927337 [M]

## 2. What "emotional state" can mean as a system output

- Ekman's basic emotions (6 or 7 classes plus neutral) [M]
- Russell's circumplex: valence and arousal as two continuous axes [M]
- PAD (Mehrabian), appraisal models (Scherer), FACS action units [M]

Scientific caveat that the report must address: Barrett et al., Psychological Science in the Public Interest, 2019, doi:10.1177/1529100619832930 [V]. A facial configuration does not map reliably to an inner emotion. Consequences for the design:

- word the outputs as "expression resembling X" and "signs of strain", with a confidence value;
- prefer valence, arousal and a windowed state index over a per-frame label;
- human annotators agree on only about 60 % of AffectNet images, the same order as the best models.

## 3. Regulation (this shapes the whole concept)

- EU AI Act, Regulation (EU) 2024/1689, Art. 5(1)(f) [V]: AI systems that infer emotions of a person at the workplace or in education are prohibited, except for medical or safety reasons. Applies since 2 Feb 2025.
- Art. 3(39) and Recital 18 [V]: physical states such as fatigue and pain are not "emotion recognition"; fatigue detection for professional pilots and drivers is named explicitly.
- Commission guidelines on prohibited practices, Feb 2025 (paragraph numbers taken from a law commentary, not from the PDF): the safety exception is narrow (life and health), general monitoring of stress or burnout by an employer is not covered.
- Outside the ban, emotion recognition is high-risk under Annex III 1(c). The date of application reportedly moved to Dec 2027; not confirmed in the Official Journal.
- GDPR Art. 9 (biometric and health data), Art. 35 (DPIA) [M].
- Ukraine: Law 2297-VI on personal data [V]; no binding rule on emotion recognition yet, a draft AI law was planned for late 2026 [V].

Design requirements that follow: a declared safety purpose in a safety-critical domain, on-device processing, no storage of raw video or audio, aggregated indicators over time windows, feedback addressed to the operator and not to HR, explicit consent.

## 4. Modalities

| Modality | Classical methods | Modern methods | Needs extra hardware |
|---|---|---|---|
| Facial expression | Viola-Jones, LBP / HOG / Gabor + SVM | CNN, ViT hybrids (POSTER++), CLIP-based | no (webcam) |
| Eye and head behaviour | PERCLOS, blink rate, head pose from landmarks | landmark networks, blendshapes | no (webcam) |
| Speech | MFCC and prosody + GMM / SVM, openSMILE eGeMAPS | wav2vec 2.0, HuBERT, WavLM, emotion2vec | no (microphone) |
| Contact physiology | HRV indices, EDA, EEG + RF / SVM | 1D-CNN, LSTM | yes (wearable) |
| Contactless physiology (rPPG) | GREEN, CHROM, POS | PhysNet, EfficientPhys, PhysFormer | no (webcam) |
| Interaction behaviour | keystroke and mouse dynamics | sequence models | no |
| Fusion | early, late, hybrid | cross-modal attention | |

## 5. Datasets

Open now, without a signed agreement:

- FER2013 (35 887 images 48x48, 7 classes, Kaggle) and FER+ (8-class relabel by 10 annotators)
- RAVDESS (7 356 audio-video files, 24 actors, CC BY-NC-SA 4.0) [V]: has both face video and speech, useful for a two-modality experiment
- CREMA-D (7 442 clips, 91 actors, ODbL) [V]
- MELD (13 708 utterances from TV dialogue, GPL-3.0) [V]
- WESAD (15 subjects, wearables, stress) [V]
- SWELL-KW (25 knowledge workers at a computer, face video + posture + HR/EDA, CC BY-NC-SA 4.0) [V]: the closest public analogue of console work
- UBFC-Phys (56 participants, video + physiology under social stress, IEEE DataPort) [V]

By request or signed agreement: AffectNet, RAF-DB, Aff-Wild2, CK+, AFEW, IEMOCAP, MSP-Podcast, DEAP, AMIGOS, UBFC-rPPG, PURE.

No public emotion or stress dataset for control rooms or ATC was found. This is a gap in itself.

## 6. State of the art in numbers

- AffectNet-7: 67 to 68 %, AffectNet-8: 63 to 65 %, RAF-DB: about 92 %, FER+: about 91.6 %, FER2013: about 73 to 77 % (review arXiv:2606.08612 [V])
- Cross-dataset gap: a model with 92 % on RAF-DB drops to about 76 % when trained on AffectNet instead; 66 % on AffectNet drops to about 48 % when trained on RAF-DB (arXiv:2601.12402 [V])
- Speech, IEMOCAP 4 classes: emotion2vec 71.8 % weighted accuracy with a linear head [V]; cross-corpus accuracy can fall to 15 to 30 % (EmoBox [V])
- Bias: no model exceeds 50 % on fear or disgust; datasets are skewed by sex, race and age (arXiv:2502.11049 [V])

## 7. Ukrainian work on the theme

- Терейковська Л.О., нейромережеве розпізнавання емоцій по зображенню обличчя, 2020 (operators of information-control systems) [V]
- Овчаренко М.А., Каштан В.Ю., емоційний стан мовлення в контакт-центрах, CNN-BiLSTM, Вісник ВПІ, 2026, № 3 [V]
- Boyko N., Yatskiv M., Human Operator Stress Assessment System, CEUR-WS Vol-2917, 2021 (Lviv Polytechnic) [V]
- Sineglazov V., Rjabokonev A., hybrid face + speech emotional state estimation, CEUR-WS Vol-3126, 2021 [V]
- Худоба Б.П., аналіз параметрів оператора з використанням комп'ютерних тренажерів, дис. PhD, НУ «Львівська політехніка», 2024 [V]
- Темніков В.О., контроль функціональності авіадиспетчерів, дис. д.т.н., НАУ, 2019 [V]
- Кальниш В.В. та ін., психофізіологічні профілі операторів БпАК, Фізіол. журн., 2023 [V]
- Житомирська політехніка, тези 2026: апаратно-програмний комплекс моніторингу функціонального стану операторів; маркери ВСР при психоемоційному навантаженні [V]

Pattern: either a single-modality classifier on a generic dataset with "operator" only in the motivation, or psychophysiology without modern ML. No multimodal, on-device, regulation-aware work was found.

## 8. Platform and hardware feasibility

Development machine: MacBook Pro, Apple M5 Max, 48 GB, macOS 27.2, built-in camera and microphone. Xcode with Swift 6.4, Python 3.14 with uv, Node 26.

Verified locally on 6 Dec 2026: mediapipe 1.3.0, onnxruntime 1.32.0, opencv-python 5.1, PySide6 6.12.1 resolve for Python 3.13 and 3.14 on this Mac. coremltools 9.0 stable supports Python up to 3.13.

| Route | OS restrictions | Strong side | Main risk |
|---|---|---|---|
| A. Native Swift / SwiftUI + Core ML | macOS only | speed, Neural Engine, Instruments | cannot be run elsewhere; Core ML is being repositioned (Core AI in macOS 27) |
| B. Local web app (MediaPipe Tasks, ONNX Runtime Web) | any modern browser | zero install, cross-platform, camera prompt just works | backend variance between browsers; no system metrics from inside the page |
| C. Python (ONNX Runtime, OpenCV, Qt or local server) | macOS, Windows, Linux, Raspberry Pi, Jetson | reproducible benchmarks, same code on embedded boards | install effort; macOS camera permission is attributed to the terminal or VS Code |
| D. Hybrid (Tauri, Electron, Swift + sidecar) | depends | | more work, nothing a reader would notice |

Facts that limit the choice:

- Apple Vision has face rectangles, landmarks and capture quality only. No expression or emotion API on macOS. ARKit blendshapes are iOS only.
- MediaPipe Face Landmarker gives 478 landmarks and 52 blendshapes, runs in the browser and in Python, model format is .tflite.
- ONNX is the practical platform-neutral format: ONNX Runtime on CPU, with the CoreML provider (CPU / GPU / Neural Engine selectable), and in the browser on WASM or WebGPU.
- WebGPU is available in Chrome, Safari 26 and Firefox on Apple Silicon; WASM is the universal fallback.

Latency budget (normative thresholds are in seconds, not milliseconds):

- Euro NCAP Driver Engagement v1.2 (2026): microsleep is 1 to 2 s of eye closure, long distraction is 3 to 4 s of gaze away [V]
- EU Regulation 2023/2590 (ADDW): warning after 3.5 s of gaze in the distraction area [V]
- Proposed budget: landmarks at 25 to 30 fps (a blink lasts 100 to 400 ms), expression model at 5 to 10 Hz with 1 to 3 s smoothing, speech on 2 s windows, under 100 ms per frame, reaction to a state change within 0.5 to 1 s.

Embedded reference numbers:

- EmotiEffLib on a phone CPU (Snapdragon 888): MobileNet 16 ms, EfficientNet-B0 59 ms, EfficientNet-B2 191 ms per face [V]
- Raspberry Pi 5 CPU: ResNet-18 INT8 8.75 ms against 31.56 ms FP32 baseline (Arm, ExecuTorch + XNNPACK) [V]
- INT8 quantisation costs 0.2 to 1.1 points top-1 on ImageNet; no peer-reviewed FP32 against INT8 comparison on a facial expression dataset was found. Measuring it would be a contribution.

## 9. What already exists: open-source building blocks

Licence, version and last activity were checked on 6 Dec 2026 through the GitHub API and PyPI.

Facial expression:

| Tool | Licence | Output | Notes |
|---|---|---|---|
| [MediaPipe Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) | Apache-2.0 | 478 landmarks, 52 blendshapes | no emotion labels; Python, Web, Android, iOS; v1.3.0 (Dec 2026) |
| [DeepFace](https://github.com/serengil/deepface) | MIT | 7 emotions | FER2013-level baseline, active |
| [fer](https://github.com/justinshenk/fer) | MIT | 7 emotions | FER2013 CNN, TF/Keras |
| [Py-Feat](https://github.com/cosanlab/py-feat) | MIT code, weights under separate notices | action units, emotions, landmarks | PyTorch, v2.1.5 |
| [OpenFace 3.0](https://github.com/CMU-MultiComp-Lab/OpenFace-3.0) | non-commercial research | landmarks, AU intensity, gaze, 8 emotions | PyTorch |
| [LibreFace 2.0](https://github.com/ihp-lab/LibreFace) | USC research licence | AUs, expression, gaze | PyTorch, ONNX |
| [POSTER++](https://arxiv.org/abs/2301.12149) | MIT | 7/8 emotions | 43.7 M params, research code, RAF-DB 92.2 % |
| [EmotiEffLib](https://github.com/sb-ai-lab/EmotiEffLib) | Apache-2.0 | 7/8 emotions | see the decision below |

Speech:

| Tool | Licence | Output | Notes |
|---|---|---|---|
| [emotion2vec+](https://huggingface.co/emotion2vec/emotion2vec_plus_large) | FunASR Model License 1.1 | 9 classes, embeddings | 90 M (base) to 300 M (large) params, PyTorch |
| [SenseVoice-Small](https://github.com/FunAudioLLM/SenseVoice) | MIT code | ASR + 7 emotions + audio events | ONNX available; no Ukrainian ASR |
| [SpeechBrain wav2vec2-IEMOCAP](https://huggingface.co/speechbrain/emotion-recognition-wav2vec2-IEMOCAP) | Apache-2.0 | 4 classes | English, 78.7 % on IEMOCAP |
| [audeering wav2vec2 dimensional](https://huggingface.co/audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim) | CC BY-NC-SA 4.0 | arousal, dominance, valence | research only, ONNX on Zenodo |
| [openSMILE](https://github.com/audeering/opensmile) | research licence | eGeMAPS features | the classical feature extractor |

No speech emotion dataset exists for Ukrainian (KuralHub catalogue, Interspeech 2026), so any speech channel relies on cross-lingual paralinguistics.

Pulse from the webcam (rPPG):

| Tool | Licence | Notes |
|---|---|---|
| [rPPG-Toolbox](https://github.com/ubicomplab/rPPG-Toolbox) | Responsible AI licence | offline training and evaluation harness, classical + 10 neural models |
| [open-rppg](https://github.com/KegangWangCCNU/open-rppg) | MIT code | real-time HR, HRV, signal quality index; JAX |
| [pyVHR](https://github.com/phuselab/pyVHR) | GPL-3.0 | needs CUDA |

Heart rate from a webcam is usable (error about 2 bpm in a 2026 driving-simulator study, arXiv:2605.24525). HRV is not: RMSSD errors of 10 to 80 ms are reported even with good cameras (PMC10376629). On a 30 fps laptop camera HRV can only be a quality-gated trend.

Multimodal LLMs (Emotion-LLaMA, AffectGPT): a 7 B model on top of several encoders, batch inference only. Not practical for real-time local use; possible as an offline comparison.

Commercial products: Smart Eye / Affectiva (in-vehicle, embedded), Hume AI (cloud API), MorphCast (in-browser SDK), Noldus FaceReader (desktop, quote-based), iMotions, audEERING devAIce (voice). Microsoft retired the emotion attribute of Azure Face; Amazon Rekognition states its emotion output is not a determination of internal state.

Open end-to-end projects: [Driver-State-Detection](https://github.com/e-candeloro/Driver-State-Detection) (MediaPipe, PERCLOS, gaze; no emotion, no evaluation), [Multimodal-Emotion-Recognition](https://github.com/maelfabien/Multimodal-Emotion-Recognition) (fusion not implemented, stale since 2021), many FER2013 webcam demos. The common pattern: one modality, a label per frame, no personal calibration, no evaluation.

Decision on EmotiEffLib (ex-HSEmotion): not used. It is the strongest permissive library, but it comes from HSE University and Sber AI Lab (Russia). The expression model is trained by us on open data instead, which also gives the work its own model to study.

## 10. Gaps the course work can fill

1. From a label per frame to an operator state over time: temporal aggregation and a personal baseline.
2. Fusion of several contactless channels with signal-quality gating, with an honest evaluation.
3. Method generations compared on equal terms: classical features + SVM against a compact CNN, by accuracy, latency and size.
4. The embedded view: one model in ONNX measured on several runtimes, FP32 against INT8, with a stated real-time budget. No published FP32 / INT8 comparison on an expression dataset was found.
5. Compliance by design: safety purpose, on-device, no raw data stored, operator-facing.

## 11. Proposed concept (recommendation, to be confirmed)

Working title: Operator State Monitor. Confirmed with the changes listed in section 12 (no voice channel; keyboard and mouse dynamics added).

A fully local real-time system that watches an operator at a console through an ordinary webcam and estimates the psycho-emotional state without wearable sensors. It reports indicators over time windows instead of a label per frame:

- expression channel: face detection and landmarks, then our compact CNN (7 or 8 expression classes, mapped to valence and arousal);
- fatigue channel: eye closure, blink rate, PERCLOS, yawning and head pose from landmarks and blendshapes;
- optional channels: pulse from the face (rPPG, classical POS with a quality index), voice (speech emotion model on 2 s windows);
- fusion: quality-gated late fusion into a strain index against the operator's own baseline (short calibration at the start of a shift);
- output: live dashboard, timeline, warnings to the operator, session log with aggregated indicators only.

Research part:

- our own expression model trained on open data (FER+), compared with a classical baseline (HOG / LBP + SVM, landmark geometry + gradient boosting) and an existing pretrained model;
- ONNX export, FP32 / FP16 / INT8, accuracy against latency on several runtimes;
- video-level evaluation with temporal aggregation on RAVDESS, cross-dataset check, a recorded demo session.

## 12. Decisions

All taken on 6 Dec 2026.

| Question | Decision |
|---|---|
| Discipline on the title page | «Передові інформаційні технології» |
| Operator domain | UAV operator at a ground control station (console or laptop, face visible to a webcam). FPV pilots in goggles are out of scope: the face is hidden. |
| Core channel | face from a webcam: expression (own CNN) and fatigue signs (blinks, eye closure, yawning, head pose) |
| Extra channels | pulse from the face (rPPG) and keyboard / mouse dynamics |
| Voice channel | not included |
| Application platform | local web app, all inference in the browser; models trained and benchmarked with a Python toolkit and exported to ONNX |
| Keyboard / mouse capture | both ways: a built-in operator task inside the app, and an optional small native helper for global input timing |
| Reference for the pulse channel | open: compare Apple Watch, BLE chest strap and fingertip oximeter in step 3; the owner decides later which one is bought, if any. The app must work without it. |
| Devices for performance tests | this Mac, a phone, a Windows or Linux PC |
| Use EmotiEffLib | no (origin), own model instead |
| Repository | English for code, notes and commits; the report is in Ukrainian. Push to GitHub after each milestone. |

Wording rule that follows from sections 2 and 3: the system is a safety-oriented monitor of the operator's psycho-emotional state. Outputs are indicators with confidence over time windows, addressed to the operator.
