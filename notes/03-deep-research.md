# Step 3. Deep research

Status: done on 6 Dec 2026.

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
- the browser and native latency tables of 6 Dec (section 12) were measured with random-weight models on a route that was dropped; no result file holds them, and they are not results of the work.
- "three pulse algorithms" and a spectrum of 10 to 12 s: six methods were compared, and a segment's pulse uses 15 s windows (notes 06).
- the FER+ test set is given here as 3,376 images with a unique plurality label; the own evaluation uses 3,153 (8 classes) and 3,137 (7 classes) after its own label processing.

The literature part (methods, formulas, thresholds, sources) stays valid as a review.

Input: [step 1](01-research-idea.md) and [step 2](02-implementation-concept.md). The source pool with verification marks is in [03-references.md](03-references.md); numbers in square brackets below, such as [R16], point there.

Verification marks used in both files: [O] primary page or full text opened, [A] abstract or publisher metadata opened, [S] search snippet only, [M] from memory. Items marked [S] or [M] must be opened before they are cited in the report.

## 1. Keyboard and mouse dynamics

### 1.1 Keyboard

Features (definitions as in [R11]):

- dwell (hold) time: release time minus press time of the same key;
- flight time: press time of the next key minus release time of the current key;
- digraph latencies (press-press, release-release), typing speed, pause rate, correction rate (backspace and delete).

What the evidence says:

| Study | Setting | Result |
|---|---|---|
| Epp et al. 2011 [R1] | field, 15 emotional states, per-user labels | about 75 % for two-class models (quoted second-hand) |
| Vizer et al. 2009 [R2] | free text, timing and key-class ratios | 75 % cognitive stress, 62.5 % physical stress (quoted second-hand) |
| Lee et al. 2015 [R4] | N = 52, fixed digit string after sounds | arousal shifts dwell by about 2 ms (108.8 against 106.7 ms); the difference between people is far larger than the effect |
| DeepMood / BiAffect [R7] | phone typing, timing and key class only | 90 % session-level, but only for users with hundreds of sessions |
| Naegelin et al. 2023 [R9] | N = 90, simulated office, mouse + keyboard | F1 0.63 for stress with gradient boosting, better than HRV |

Consequences:

- fixed text gives a clean comparison (the same digraphs), so the operator task uses short fixed commands;
- free text from the helper needs long windows and a per-user baseline;
- privacy precedent: [R7] stored only timing and key class. The helper does the same and drops key identity inside the callback.

### 1.2 Mouse

| Study | Setting | Result |
|---|---|---|
| MouStress, Sun et al. 2014 [R13] | N = 49, point-and-click; arm modelled as a mass-spring-damper system | damped frequency higher under stress |
| Reanalysis, Kim et al. 2020 [R14] | same idea, per-participant classification | 57 to 62.5 %, only about 55 % of trajectories fit the model well |
| Freihaut et al. 2021 [R16] | N = 994, four mouse tasks, 17 features | manipulation worked (weakly), 1 of 59 tests survived correction, best classifier 59 % |
| Banholzer et al. 2021 [R17] | 70 employees, 7 weeks, field | only the speed x accuracy interaction related to stress |

Defensible claim: input dynamics are weak, person-specific and task-dependent. They are usable only relative to a personal baseline, in a controlled task, as low-weight evidence. A general "stress from the mouse" detector is not defensible, and the report will say so.

### 1.3 Design choices

- Key record: timestamp, down or up, key class (letter, digit, space, correction, enter, modifier, other). Nothing else.
- Keyboard features per 30 to 60 s window with at least about 30 keystrokes: median and IQR of dwell and flight (flight kept if 30 to 500 ms [R11]), keys per minute, correction rate, pause share. A gap of 5 s ends a typing burst [R7].
- Mouse features: speed, acceleration, jerk, path efficiency, direction-change rate (the "accuracy" of [R17]), click duration, idle share. Inside the task: tracking error and reaction time.
- The mass-spring-damper stiffness of [R13] is optional and experimental.
- Lowest weight in fusion.

## 2. Operator task

Convention of the genre: NASA MATB-II [R20] and OpenMATB [R22] combine system monitoring, tracking, communications and resource management.

A review of 19 MATB studies [R23] gives the conventions:

- workload is set by event rate, number of concurrent sub-tasks and tracking difficulty;
- median block 10 min (4 to 15), low load about 3 events per minute, high load about 23.5 events per minute;
- standard metrics: tracking RMSE per 15 s, reaction time, misses, false alarms;
- recommendations: about 3 x 5 min of training, more than two levels, randomised order, NASA-TLX after each block.

Tracking error: RMSE = sqrt( (1/n) * Σ((x_c − x_t)² + (y_c − y_t)²) ).

Design choice: an original three-part page in the MATB genre with a UAV ground-station theme.

| Part | Operator action | Metrics |
|---|---|---|
| Tracking | keep the reticle on a moving ground target with the mouse | RMSE per 15 s, time on target |
| Alerts | respond to telemetry alerts with a key within a time limit | reaction time, misses, false alarms |
| Commands | type short fixed commands (waypoint codes) | time per command, corrections, keystroke timing |

Three load levels set by alert rate (about 3, 10 and 20 events per minute), target speed and command deadline. Blocks of 4 to 5 minutes. No code or assets are taken from MATB or OpenMATB.

## 3. Ground truth without a laboratory

- NASA-TLX, raw version: mean of six subscales [R29], [R30]
- Karolinska Sleepiness Scale, 9 points [R31], validated against performance and EEG [R32]
- Self-Assessment Manikin for valence and arousal [R33]
- Instantaneous self-assessment (ISA), 1 to 5; probing too often harms the tracking task itself [R34]

Protocol: easy, medium and hard blocks in randomised order; raw TLX, SAM and KSS after each block; at most one ISA probe inside a block.

Reporting for 1 to 5 participants: per-subject plots of every block, paired differences, effect size d_z, a block-level permutation test for each subject. Small-N designs are legitimate when each participant gives many trials [R36], but the result is a feasibility check, not validation. A realistic prior from [R16] is a small effect (g about 0.15).

Participants give written consent. No raw video or key content is stored.

## 4. Fusion into operator-state indicators

Late fusion is chosen: it tolerates a missing modality [R38], and each channel stays interpretable.

Closest prior art:

- Ting et al. 2010 [R40]: Mamdani fuzzy model of operator functional state, per-subject scaling from a calibration run, 128 s moving average with 1 s step, hysteresis with a 150 s refractory period;
- Ji et al. 2006 [R41]: Bayesian network for fatigue from PERCLOS, eye closure speed, gaze, head movement and yawning;
- personal baseline: a generic stress model scored 42.5 % against over 95 % for person-specific models on SWELL [R43]; baseline normalisation improved workload classification across people [R44].

No published weights exist for face + pulse + input fusion. The weights are therefore declared design assumptions and get a sensitivity analysis.

Design choice:

1. Each feature is scored against the personal baseline with a robust z-score: z = (x − median_b) / (1.4826 · MAD_b) [R45], clipped.
2. Each channel m gives a score s_m and a quality q_m in 0..1.
3. Indicator I = Σ(w_m · q_m · s_m) / Σ(w_m · q_m). If Σ(w_m · q_m) is below a floor, the output is "insufficient data".
4. State logic: smoothing over 60 to 120 s, separate on and off thresholds, minimum duration, refractory period. Reported metric: false warnings per hour. Background: alarm fatigue [R46].

## 5. UAV operator: human factors

- 221 US military RPA mishaps, 1994 to 2003: 60.2 % involved human causal factors [R48].
- RPA crews report more fatigue than crews of manned aircraft; about half of 66 crew members met the criteria of occupationally significant fatigue [R49], [R50].
- 1 094 Predator / Reaper aircrew: main stressors are low manning, rotating shifts and long hours; 10.7 % reported high distress [R51].
- Ukraine: 225 UAS operators, fatigue worsened reaction to a moving object and short-term visual memory [R53]; long-range operators combine long monotony with bursts of load [R54].
- NASA guidelines for remote pilot stations [R55]: stations "increasingly resemble office workstations, with keyboard, mouse or trackball interface devices, and displays based on computer screens". Guideline G_11 asks to keep the pilot engaged during long low-workload periods and names eye closures and reduced control inputs as ways to detect vigilance loss. This supports both the webcam channel and the input-activity channel.
- Standards to cite: STANAG 4586, ICAO Doc 10019, ISO 9241-210, ISO 11064-4 [R58].

## 6. Input helper: technical findings

- pynput 1.8.2 (May 2026, LGPLv3) [R59]. macOS: keyboard monitoring needs the launching application to be allowed in Privacy and Security (Input Monitoring or Accessibility) [R60]. Windows: low-level hooks, no permission [R61]. Linux: X11 only, Wayland sees only Xwayland clients.
- Chrome Local Network Access [R62]: a page served from http://localhost that connects to ws://127.0.0.1 is not prompted. A public HTTPS deployment would be.
- Security [R63]: the helper binds to 127.0.0.1 only, checks the Origin header against the exact page origin, and requires a random token in the first message.
- To test on macOS 27: whether mouse monitoring needs the permission, and what `Listener.IS_TRUSTED` reports.

## 7. Expression model

### 7.1 Data

Training set: FER+ [F3], [F4].

- Images: FER2013, 35 887 grayscale 48x48 faces [F1]. The Kaggle mirror declares ODbL / DbCL [F2].
- Labels: FER+, MIT licence. Each image has vote counts of 10 taggers over 8 emotions (neutral, happiness, surprise, sadness, anger, disgust, fear, contempt) plus "unknown" and "not a face".
- Split: the FER2013 split, 28 709 / 3 589 / 3 589 rows. With a unique plurality emotion: 26 940 / 3 396 / 3 376.
- Strong imbalance in the training part: neutral 9 365, happiness 7 410, sadness 3 403, surprise 3 378, anger 2 399, fear 648, disgust 175, contempt 162.

Reference results of Barsoum et al. [F4] (VGG13, 64x64 gray, from scratch, 5 runs):

| Training target | Test accuracy |
|---|---|
| majority vote, one-hot | 83.85 ± 0.63 % |
| multi-label (share > 30 %) | 83.97 ± 0.36 % |
| probabilistic label drawing | 84.99 ± 0.37 % |
| full vote distribution, cross-entropy | 84.72 ± 0.24 % |

Soft labels are worth about one point. Larger models with face pretraining reach 87 to 89 % [F5], [F6]. From scratch at 64x64 the realistic target is 83 to 85 %.

Other datasets:

- RAF-DB [F12]: non-commercial research, by e-mail request from a university account to the authors. AffectNet+ [F13]: only a professor or lab manager can apply. Both stay optional.
- EmoNet-Face [F14]: CC BY 4.0, but synthetic images. Not used for training.

Cross-dataset test with open data: RAVDESS [F15], CC BY-NC-SA 4.0, direct download from Zenodo. 24 actors, 8 emotions, 720p video. File name fields: modality (02 = video only), vocal channel (01 = speech), emotion (01 neutral, 02 calm, 03 happy, 04 sad, 05 angry, 06 fearful, 07 disgust, 08 surprised), intensity, statement, repetition, actor.

Protocol: no fine-tuning on RAVDESS; calm is mapped to neutral, contempt is dropped from the outputs; the clip decision is the mean of frame probabilities; clip-level accuracy and macro-F1 are reported. Published reference [F16]: a frame CNN with voting gives 54.2 %, human visual-only accuracy is 75 %.

### 7.2 Architecture

| Model | Parameters | ImageNet top-1 | Note |
|---|---|---|---|
| mini-Xception [F9] | about 0.06 M | 66 % on FER2013 | tiny reference |
| MobileNetV3-Small [F19] | 2.5 M | 67.7 % | hard-swish and SE quantise badly |
| MobileNetV2 [F19] | 3.5 M | 71.9 % | ReLU6, quantises well |
| EfficientNet-Lite0 [F20] | 4.7 M | 75.1 % FP32, 74.4 % INT8 | SE removed and swish replaced for quantisation [F22] |
| ResNet-18 [F19] | 11.7 M | 69.8 % | loses under 1 point from 224 to 112 px on FER2013 [F10] |

Quantisation facts:

- INT8 loss on ImageNet: 0.22 points for MobileNetV2, 0.26 for ResNet-18, 1.04 for MobileNetV3-Large [F19];
- swish without a fix dropped EfficientNet from 75 % to 46 % after post-training quantisation [F22];
- rule of thumb: per-channel weights keep 8-bit post-training quantisation within about 2 % of float [F23];
- ONNX Runtime recommends static quantisation in QDQ format for CNNs and warns that INT8 can be slower on CPUs without VNNI or ARM dot-product [F24];
- FP16 helps on GPUs only; the CPU build has no float16 kernels [F25].

Design choice:

- main model: ReLU-only compact CNN (ResNet-style) at 64x64 gray, trained from scratch with the full vote distribution as the target;
- ablations: majority-vote target; input 48 and 96; a MobileNetV2-style variant; mini-Xception as the tiny reference;
- recipe: SGD with Nesterov momentum and cosine annealing (or AdamW), random affine, flip, random erasing, balanced sampling for rare classes, several seeds;
- export: FP32, FP16 (float32 inputs and outputs kept), INT8 static QDQ per-channel calibrated on training images;
- no distillation: the 10-tagger soft labels already play the role of a teacher.

### 7.3 Classical baselines

| Method | Data | Published result |
|---|---|---|
| HOG + linear SVM | FER2013 | 47.8 % (student poster) [F30] |
| Dense SIFT bag of visual words + SVM | FER2013 / FER+ | 66.2 % / 80.7 % [F8] |
| LBP histograms + SVM | Cohn-Kanade | 88.4 % [F31], [F32] |
| Landmark geometry + SVM | CK+ sequences | 97.4 % [F35] |
| 52 MediaPipe blendshapes + LSTM | FER2013, 3 classes only | 72.0 % [F37] |

No paper reports a 7 or 8 class blendshape classifier on FER+. "Blendshapes + small classifier on FER+" is therefore an original baseline. It is also the cheapest possible model at run time, because the blendshapes are already computed for the fatigue channel. The face-detection rate on 48x48 images has to be reported with it.

Baselines in the work, all on the FER+ split: HOG + SVM, LBP + SVM, landmark geometry + SVM, blendshapes + MLP.

### 7.4 From class probabilities to valence and arousal

V = Σ p_k · v_k, A = Σ p_k · a_k.

Anchor coordinates on a scale of −1 to 1, from the word norms of Warriner et al. [F42] rescaled as (x − 5) / 4:

| Class | Valence | Arousal |
|---|---|---|
| happiness | +0.87 | +0.26 |
| surprise | +0.61 | +0.39 |
| anger | −0.62 | +0.30 |
| fear | −0.52 | +0.29 |
| disgust | −0.42 | 0.00 |
| sadness | −0.73 | −0.38 |
| contempt | −0.45 | −0.10 |
| neutral | 0 by convention | 0 by convention |

Caveats for the report: the coordinates are ratings of words, not of faces; a weighted mean cannot leave the convex hull of the anchors, so tired and sleepy states are unreachable from basic-emotion classes. This is the formal reason why fatigue needs its own channel. Valence and arousal are shown as auxiliary indicators.

## 8. Fatigue signs from the face

Eye aspect ratio [F46]: EAR = (|p2 − p6| + |p3 − p5|) / (2 · |p1 − p4|), mean of both eyes. Fixed threshold in the paper: 0.2.

Personal thresholds work better [F47]: eye closed below 75 % of the open-eye baseline, yawn above 140 % of the baseline mouth aspect ratio, 15-frame smoothing.

PERCLOS [F49]: share of time within a minute when the eyes are at least 80 % closed (P80). Alarm levels of the CMU driver monitor [F50]: 8 % over 1 min, 10 % over 2 min, 12 % over 3 min, with a reset after each alarm. Limits: weak for an individual at fine time resolution [F51]; in a UAV landing task another eye metric tracked sleep deprivation better [F52].

Blink norms and directions:

- 17 blinks per minute at rest, 26 in conversation, 4.5 while reading [F53]; about 11.6 per minute at a screen [F54];
- high workload lowers the blink rate; fatigue raises blink rate and blink duration [F56], [F57], [F58], [F59];
- the direction depends on the cause, so only the personal baseline makes the feature usable.

Microsleep: episodes of 0.5 to 15 s with slow eye closure and no response [F60]. Video gives only the eye-closure part.

Head pose: nodding was the facial cue most correlated with fatigue in a UAV remote-pilot dataset [F63].

MediaPipe caveats [F66]: the blendshape model was trained on synthetic data for avatars, degrades in poor light and at large head angles, and is "not intended for human life-critical decisions". No published comparison of the eyeBlink blendshapes with EAR was found. Both signals are computed and compared on our own annotated clips.

Limits of a 30 fps camera: a blink of 100 to 400 ms spans 3 to 12 frames. Counting and PERCLOS are feasible, blink duration is quantised to about one frame, closing speed is not measurable.

Design choice:

- 5 s open-eye calibration; eye closed when EAR < 0.75 of the baseline (0.2 as fallback);
- blink: closure of 3 to 12 frames; long closure of 0.5 s or more is a microsleep candidate;
- PERCLOS (P80) with the levels of [F50];
- yawn: mouth aspect ratio above 1.4 of the baseline, or jawOpen above a calibrated level, held for several seconds;
- blink rate judged against the personal baseline;
- nods from head pitch.

## 9. Temporal aggregation

- Plain averaging of frame scores is a strong baseline: 48.8 % against 51.2 % for learned frame attention on AFEW [F67]; on RAVDESS voting gives 54.2 % against 55.8 % for a bi-LSTM [F16].
- Chain used here: exponential moving average (or the 1 € filter [F68]) on probabilities and landmarks, sliding-window mean (1 to 3 s for expression, 60 s for PERCLOS), then a two-threshold state machine with reset.

## 10. UAV operator: further evidence for the face channel

- 4-hour low-load control of several UAVs: operators were distracted almost half of the time [F74].
- 2-hour multi-UAS surveillance, 131 participants: vigilance decrement [F75].
- Facial-video fatigue detection for UAV remote pilots (eyes, mouth, head pose): 97.3 % on the authors' own dataset [F63]. Closest prior work to our fatigue channel.
- Systematic review of 26 eye-tracking studies of UAS operator mental load [F76].

## 11. Pulse from the face (rPPG)

### 11.1 Algorithms

The input of all three is the mean R, G, B of the skin region in every frame.

- GREEN [P1]: the G trace, band-pass, spectral peak. The baseline.
- CHROM [P2]: per window each channel is divided by its mean (Rn, Gn, Bn); Xs = 3Rn − 2Gn, Ys = 1.5Rn + Gn − 1.5Bn; both are band-passed; S = Xf − α·Yf with α = σ(Xf) / σ(Yf); Hann window and overlap-add.
- POS [P3]: the main algorithm.

POS, Algorithm 1 of [P3]:

```
l = ceil(1.6 * fs)                      # 48 frames at 30 fps
for each new frame n:
    C[n] = mean RGB over the skin region
    m = n - l + 1
    if m >= 0:
        Cn = C[m..n] / mean_t(C[m..n])  # temporal normalisation per channel
        S1 = Cn.G - Cn.B                # projection row [0, 1, -1]
        S2 = -2*Cn.R + Cn.G + Cn.B      # projection row [-2, 1, 1]
        h  = S1 + (std(S1) / std(S2)) * S2
        H[m..n] += h - mean(h)          # overlap-add
```

The window of 1.6 s holds at least one cardiac cycle for 40 to 240 bpm. The window slides by one frame. Guard against std(S2) = 0.

Reference SNR in [P3]: POS 5.16 dB, CHROM 3.86 dB, GREEN −1.90 dB.

Post-processing (as in rPPG-Toolbox [P4]):

- band-pass about 0.7 to 3.0 Hz (42 to 180 bpm);
- detrending by smoothness priors [P5] matters mainly for GREEN, since POS and CHROM normalise within 1.6 s.

Heart rate:

- spectrum of a 10 to 12 s window; the native resolution is 1/T, so 10 s gives 6 bpm;
- zero-padding only refines the grid; parabolic interpolation around the peak bin [P6]: p = 0.5·(α − γ) / (α − 2β + γ), f = (k + p)·fs / N;
- browser frame times are uneven, so the RGB trace is resampled to a uniform 30 Hz before POS.

### 11.2 Skin regions

- Best regions in a comparison of 31 MediaPipe-defined regions [P10]: both cheeks (malar), glabella, forehead. A combination of the best five beat the whole face.
- Review of 70 studies [P12]: forehead and cheeks show the best accuracy.
- Polygon vertices from [P13] (MediaPipe landmark indices):
  - forehead: 107, 66, 69, 109, 10, 338, 299, 296, 336, 9
  - left cheek: 118, 119, 100, 126, 209, 49, 129, 203, 205, 50
  - right cheek: 347, 348, 329, 355, 429, 279, 358, 423, 425, 280
- With large head yaw the far cheek is dropped [P14].

Design choice: three fixed landmark polygons, RGB mean per region, regions weighted by their signal quality.

### 11.3 Signal quality and failure modes

SNR as in rPPG-Toolbox [P4]: 10·log10 of the power within ±0.1 Hz of the heart-rate peak and of its first harmonic, divided by the remaining power in the band. In live use the peak is the estimate itself, which biases the value upward. A second check: the peak must stand well above the median spectral power.

No universal threshold is published. It is calibrated on a dataset with reference signals. Anchors [P4]: POS SNR 6.9 dB with MAE 3.7 bpm on PURE; −11.5 dB with 12.4 bpm on MMPD.

What breaks the signal:

- motion and talking: POS SNR 10.5 dB when still, 6.3 dB with head rotation, 5.1 dB when talking [P3];
- video compression: even light compression degrades it [P17]. The app reads raw camera frames, so this affects only tests on recorded video;
- automatic exposure and white balance. Manual modes are settable in Chrome [P22], not in Safari or Firefox. The app tries, and logs whether it worked.

### 11.4 Accuracy to expect

MAE / RMSE in bpm, rPPG-Toolbox benchmark [P4]:

| Dataset | GREEN | CHROM | POS |
|---|---|---|---|
| PURE | 10.09 / 23.85 | 5.77 / 14.93 | 3.67 / 11.82 |
| UBFC-rPPG | 19.73 / 31.00 | 4.06 / 8.83 | 4.08 / 7.72 |
| UBFC-Phys | 13.55 / 18.80 | 4.49 / 7.56 | 4.51 / 8.16 |
| MMPD | 21.68 / 27.69 | 13.66 / 18.76 | 12.36 / 17.71 |

Participants' own webcams through a web platform, POS [P7]: MAE 5.5 bpm against a phone finger sensor.

Target for this work: MAE of 3 to 6 bpm for a still, well-lit operator.

HRV at 30 fps [P8]: correlation with contact PPG is 0.84 for SDNN but 0.53 for RMSSD. The app reports heart rate and its change from the baseline. HRV is not used for decisions.

Prior art in the browser, for the related-work section (no code is taken): heartbeat-js [P28], vitallens.js [P29], sean-reid/pulse [P20].

### 11.5 Datasets with reference signals

| Dataset | Content | Access |
|---|---|---|
| UBFC-rPPG [P16] | 42 + 8 videos, webcam 640x480 at 30 fps, uncompressed, finger oximeter reference | direct links on the authors' page, for research |
| UBFC-Phys [P30] | 56 subjects, rest / speech / arithmetic, wristband BVP and EDA | IEEE DataPort, CC BY 4.0, free account; about 13 to 17 GB per subject |
| SCAMPS [P32] | synthetic videos with exact reference | direct links; a 10-video example of about 1.2 GB |
| PURE [P31], MMPD [P24] | | by request from an academic address |

Plan: UBFC-rPPG for the algorithm comparison, 3 to 5 subjects of UBFC-Phys for rest against stress tasks, the SCAMPS example as a smoke test.

### 11.6 Physiology behind the indicator

- Higher mental workload raises heart rate; the change from a personal baseline is the useful index, HRV results are inconsistent between studies [P33], [P34].
- Stress shows as reduced parasympathetic activity [P35].
- UAV operators: mission difficulty changed the inter-beat interval significantly (14 operators, 4 missions) [P37].
- Recommendations for baselines: within-subject design, seated rest without speaking [P39].
- Speech is a double confound: it degrades the signal and is a task in itself.

### 11.7 Reference device for the pulse channel

The app reads any strap with the standard Bluetooth Heart Rate Service (0x180D, characteristic 0x2A37) through Web Bluetooth [P47]. Works in Chrome and Edge on macOS, Windows and Android; not in Safari or Firefox. Needs HTTPS or localhost and a click.

Parsing of 0x2A37 [P50]: byte 0 holds flags; bit 0 selects a 16-bit or 8-bit heart-rate value; bit 3 means an energy field follows; bit 4 means RR intervals follow.

| Option | Price (prom.ua, 6 Dec 2026) | Logged automatically | Note |
|---|---|---|---|
| Coospo H6 chest strap | about 1 270 to 1 330 UAH | yes, Web Bluetooth | cheapest synchronised reference |
| Coospo H808S chest strap | about 1 630 UAH | yes | |
| Magene H64 / H303 | about 1 830 / 2 030 UAH | yes | |
| Coospo HW9 optical armband | about 1 650 to 1 720 UAH | yes | no chest strap needed |
| Polar H9 | about 3 200 UAH | yes | sends RR intervals |
| Polar H10 | about 4 500 to 5 200 UAH | yes | best quality, ECG-grade RR |
| Fitness band with "heart rate broadcast" (Xiaomi Smart Band, Huawei) | free if owned | probably | check with a BLE scanner that it uses service 0x180D |
| Bluetooth pulse oximeter (BerryMed BM1000, Contec CMS50) | not found | only with a custom reader | vendor protocols, not the standard service |
| Apple Watch | | no (export afterwards) | one reading per about 5 s; not owned |
| Phone app with finger on the camera | free | no | used as the reference in [P7] |
| Manual radial pulse, 30 s count | free | no | fallback |

Recommendation: Coospo H6 if a device is bought. Without a device: offline validation on UBFC-rPPG and UBFC-Phys, plus manual counts or a phone app for a few live checks. The owner decides (open point).

## 12. Engineering stack

Versions were read from npm and PyPI on 6 Dec 2026. Rows marked "measured" were run that day on the development Mac (M5 Max, macOS 27.2, headless Chrome 159 with the real GPU). The models in those runs had random weights, so the latency is valid and the accuracy was not tested.

### 12.1 Face tracking in the browser

- `@mediapipe/tasks-vision` 1.3.0, Apache-2.0. Model `face_landmarker.task`, 3.76 MB, float16. Wasm files are copied from the package into the app, nothing is loaded from a CDN at run time.
- Measured latency per frame, one face, blendshapes and pose matrix on:

| Delegate | p50 | p95 |
|---|---|---|
| CPU (wasm) | 27.2 ms | 27.9 ms |
| GPU (OffscreenCanvas in a worker) | 7.0 ms | 11 ms |

- Blendshapes and the transformation matrix add at most 0.4 ms.
- Pitfalls found by test: in a module worker `FilesetResolver.forVisionTasks(path, true)` is required, and only one task instance can be created per worker.

### 12.2 Expression model in the browser

- `onnxruntime-web` 1.31.1. The WebGPU operator table has Conv, Gemm, pooling and DequantizeLinear, but no QuantizeLinear, QLinearConv or ConvInteger.
- Measured, p50 in ms, input 112 px:

| Model | wasm, 1 thread | wasm, 4 threads | WebGPU |
|---|---|---|---|
| MobileNetV3-small FP32 | 3.29 | 1.25 | 1.54 |
| MobileNetV3-small INT8 (QDQ) | 3.29 | 1.57 | 50.4 |
| MobileNetV3-small FP16 | 3.32 | 1.24 | 1.54 |
| ResNet-18 FP32 | 28.6 | 8.48 | 2.87 |
| ResNet-18 INT8 (QDQ) | 30.6 | 9.25 | 15.0 |
| ResNet-18 FP16 | 28.7 | 8.44 | 2.71 |

Findings:

- INT8 on WebGPU is 5 to 30 times slower than FP32: quantised operators fall back to the CPU.
- INT8 on wasm gives no speed gain at 112 px. At 64 px on one thread it is about 1.5 times faster. Its sure benefit is size (6.35 MB down to 1.66 MB for MobileNetV3-small).
- FP16 gives no speed gain on this GPU and halves the download.
- A MobileNet-class model on single-thread wasm takes about 3 ms, far below the budget for 5 to 10 Hz. Neither WebGPU nor threads are required.
- Threads need cross-origin isolation headers (COOP and COEP). GitHub Pages cannot send them. The app is designed not to need them.
- Safari: use wasm with one thread on iOS (memory problems are reported with more).

### 12.3 Python toolkit

- torch 2.15.0, torchvision 0.29.2, onnx 1.23.2, onnxruntime 1.32.0, onnxscript 0.7.2, onnxconverter-common 1.16.0. All install and run on Python 3.14 arm64 (measured).
- Training on Apple Silicon (MPS): MobileNetV3-small, batch 128 at 112 px, 91 ms per step, 59 ms with float16 autocast (measured).
- Export: `torch.onnx.export` uses the dynamo exporter by default, opset 20; ONNX Runtime Web 1.31.1 loads the result (measured). `external_data=False` gives a single file.
- Quantisation: static, QDQ, per-channel, `quant_pre_process` first; calibration MinMax, Entropy or Percentile.
- FP16: `convert_float_to_float16(model, keep_io_types=True)`.
- Native CPU, one thread, 112 px (measured): MobileNetV3-small FP32 1.97 ms, INT8 0.57 ms; ResNet-18 FP32 1.87 ms, INT8 3.46 ms. The ratios depend on the CPU and do not transfer to x86 or wasm.
- CoreML provider (measured): FP16 with the MLProgram format is fastest (MobileNetV3-small 1.09 ms, ResNet-18 0.35 ms). Quantised QDQ models are slow or crash there. CoreML is benchmarked with FP32 and FP16 only.
- Latency method: 30 to 50 warm-up runs, at least 300 samples, fixed thread count, p50 / p95 / p99.

The practical conclusion for the work: "quantise to INT8 for speed" is not a universal rule. Whether it helps depends on the runtime. This becomes one of the experiments.

### 12.4 Frames, timing, camera

- `requestVideoFrameCallback` is available in Chrome, Firefox 132+ and Safari 15.4+. `MediaStreamTrackProcessor` is Chrome and Safari only. Design: one frame-source interface with two back ends, and the clock of every timestamp is recorded.
- Mean RGB of the regions: the face box is drawn downscaled to a small OffscreenCanvas (`willReadFrequently`), one `getImageData` per frame, polygon masks on the CPU.
- Colour conversion is the browser's choice: absolute RGB values are not comparable between browsers, only the pulse signal is.
- Manual exposure and white balance: Chrome only, always probed with `getCapabilities()`.
- Hidden tabs: animation frames stop and timers are throttled. The app requests a wake lock, logs visibility changes and marks gaps in the data.

### 12.5 Storage

- `@sqlite.org/sqlite-wasm` 3.54.1 with the `opfs-sahpool` VFS: runs in a worker, needs no cross-origin isolation, works in all major browsers released since March 2023, one connection only. The database file can be exported and opened directly by the Python toolkit.
- Guards: Web Locks against a second tab, `navigator.storage.persist()`.
- Volume is small: 3 600 samples per hour at 1 Hz.
- Fallback: IndexedDB through Dexie 4.

### 12.6 User interface and tooling

- Vite 8.4, Svelte 5.60 (React 19 is equally viable; with inference in workers and charts on canvas the framework matters little), TypeScript.
- Charts: uPlot 1.6 (canvas, about 48 KB; 3 600 points at 60 fps cost about 10 % CPU in the author's benchmark).
- Languages: Ukrainian and English.
- Offline: `vite-plugin-pwa` 2.0, with the wasm, model and task files in the precache.
- Phone on the local network needs HTTPS for the camera: `@vitejs/plugin-basic-ssl`, or hosting the static build on GitHub Pages.
- Web Bluetooth for the reference strap: Chrome and Edge only, needs a click.
- Tests: Vitest 5 for the signal-processing and fusion code, Playwright 1.65 with Chrome's fake camera (`--use-file-for-fake-video-capture`, .y4m or .mjpeg) for the whole pipeline and for report screenshots. The fake camera gives deterministic pixels but wall-clock timestamps, so the app also gets a file source with synthetic timestamps for reproducible pulse tests.
- Weak hardware: DevTools CPU throttling is valid for the wasm paths only; it does not slow the GPU.

### 12.7 Data access

- FER+ labels download without login from the Microsoft repository (MIT).
- FER2013 pixels: Kaggle needs an account. Hugging Face mirrors exist, but their licence tags do not establish the original terms, and the row order must match the label file. To check at build time.

## 13. Summary of the choices made in step 3

| Area | Choice |
|---|---|
| Expression data | FER+ for training, RAVDESS video for the cross-dataset test |
| Expression model | ReLU-only compact CNN, 64x64 gray, soft labels, from scratch; FP32 shipped, FP16 and INT8 studied |
| Classical baselines | HOG + SVM, LBP + SVM, landmark geometry + SVM, blendshapes + MLP |
| Fatigue signs | EAR with personal threshold, blinks, PERCLOS P80, yawns, nods |
| Pulse | POS on forehead and cheeks, 10 to 12 s spectrum, SNR gate; GREEN and CHROM for comparison |
| Pulse validation | UBFC-rPPG and part of UBFC-Phys offline; optional BLE strap live |
| Input dynamics | timing and key class only; robust features; lowest weight |
| Operator task | original MATB-genre page: tracking, alerts, commands; three load levels |
| Ground truth | raw NASA-TLX, SAM, KSS after each block |
| Fusion | robust z-scores against the personal baseline, quality-weighted late fusion, hysteresis |
| Web stack | Vite, Svelte, TypeScript, MediaPipe Tasks Vision, ONNX Runtime Web (wasm), SQLite wasm, uPlot |
| Research stack | Python with uv, PyTorch, ONNX, ONNX Runtime, scikit-learn |
