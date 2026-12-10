# Pulse from the face: survey of methods, accuracy, datasets and tools

Status: survey of 7 Dec 2026. Decisions are pending and are recorded in the last section once taken together with the author.

Question to frame: how good is pulse measured from the face by a camera, and is it good enough for an operator-state monitor?

Full material with all tables and numbered sources:

- [surveys/pulse-accuracy.md](surveys/pulse-accuracy.md): methods, head-to-head numbers, failure factors, real-world evidence, quality indices, gaps (62 sources);
- [surveys/pulse-datasets-tools.md](surveys/pulse-datasets-tools.md): 45 datasets with access conditions, open-source tools, commercial products, cheap reference sensors.

Numbers below come from those two files; read marks (full text, abstract, snippet, memory) are kept there. Anything marked there as snippet or memory has to be opened before it is cited in the report.

## 1. Methods

### 1.1 Classical (no training)

All start from the mean colour of the skin in every frame.

| Family | Methods | Idea |
|---|---|---|
| Single channel | GREEN (2008) | the green channel alone, band-pass, spectral peak |
| Blind source separation | ICA (2010), PCA (2011) | unmix the R, G, B traces, pick the most periodic component |
| Skin reflection model | CHROM (2013), PBV (2014), POS (2017) | fixed colour projections that cancel light and motion changes |
| Subspace and data-driven | 2SR (2016), LGI (2018), OMIT (2023) | follow the colour subspace of skin pixels over time |
| Pipeline improvements | Face2PPG (2023), WaveHRV (2023) | region selection, tracking, adaptive narrow filtering on top of POS-class signals |

No training-free projection has displaced POS or CHROM since 2017; progress is in region selection and post-filtering. An independent comparison of eight methods over rest, gym, talking and head rotation found POS, LGI and OMIT the best. The rPPG-Toolbox ships GREEN, ICA, CHROM, LGI, PBV, POS and OMIT.

### 1.2 Neural

| Model | Parameters | Input | Speed as reported |
|---|---|---|---|
| PhysNet (2019) | 0.77 M | clip, 72x72 | 273 ms per 160-frame clip, laptop CPU |
| TS-CAN (2020) | 2 to 7.5 M | 36x36 | 6 ms per frame on a device |
| EfficientPhys (2023) | 2.2 M | 72x72 | 40 ms per frame on a Raspberry Pi 4B (POS: 27 ms) |
| PhysFormer (2022) | about 7 M | 160x128x128 | 450 ms per clip, laptop CPU |
| RhythmFormer (2024) | 3.25 M | 160x128x128 | GPU only |
| PhysMamba (2024) | 0.56 M | 128x128x128 | not given |
| FactorizePhys (2024) | 52 K | 160x72x72 | 97 ms per clip, laptop CPU |
| FacePhys (2026) | not stated, 3.6 MB | not stated | 9.46 ms per frame, browser demo |

Label-free training (Contrast-Phys, SiNC) matches the supervised versions and shares their cross-dataset weakness. Closed models: VitalLens 2.0 (API only), Google's model (unreleased).

## 2. How accurate

### 2.1 Classical against neural on unseen data (MAE, bpm)

Leave-one-dataset-out benchmark of 2026: networks trained on three datasets, tested on the fourth.

| Method | UBFC-rPPG | PURE | MMPD |
|---|---|---|---|
| POS | 4.08 | 3.67 | 12.36 |
| PhysNet | 2.53 | 7.65 | 12.65 |
| RhythmFormer | 3.64 | 9.05 | 11.43 |
| PhysFormer | 6.84 | 10.89 | 11.33 |
| EfficientPhys | 8.52 | 7.99 | 15.01 |
| PhysMamba | 5.98 | 13.39 | 17.10 |

POS wins or ties: on PURE against every single network above; on UBFC-Phys (speech, arithmetic) 4.5 against 4.8 to 11.9 for fifteen neural rows of the rPPG-Toolbox; under unseen sensor noise (4.4 against 14.5 for EfficientPhys).

POS loses: against networks trained on a similar dataset (4.0 against 1.0 to 2.1 on UBFC-rPPG); with large motion (17.8 against 4.6 for VitalLens); on dark skin (10.6 against 1.7); for heart-rate variability.

### 2.2 What breaks it

| Factor | Effect |
|---|---|
| Talking | UBFC-Phys rest / speech / arithmetic: POS 6.0 / 15.6 / 14.7 bpm |
| Motion | MMPD, POS: still 9.7, walking 17.1 bpm |
| Light | illumination variance is the largest factor of the SNR; monitor flicker degrades the signal severely |
| Skin tone | POS SNR 0 to 1.8 dB for Fitzpatrick I to V, minus 5.6 dB for VI |
| Video compression | still subject: raw 1.8 bpm, x264 CRF 24 4.4, CRF 36 9.9 |
| Window length | error at 2 s is 7 times the whole-video error; 10 s clips are 1.9 to 2.7 bpm worse than 45 to 100 s |
| Frame rate, resolution, distance | not limiting at 30 fps and arm's length for the mean heart rate |
| Auto exposure, beard, make-up | no quantified evidence found |

### 2.3 Outside the laboratory

- Google 2025, 205 people, 185 970 phone videos, network with a confidence gate: laboratory MAE 4.09 bpm with 77.7 % of readings kept; free living 3.6 to 4.6 bpm with 43.1 % kept; limits of agreement about −11 to +10 bpm.
- POS through a browser platform, supervised daylight, Logitech C920: bias −1.5 bpm, limits −7.4 to +4.4.
- Uncontrolled daylight webcam set (2025): POS 7.6 bpm.
- A commercial facial-analysis product (2019): limits −26 to +46 bpm, "unreliable for monitoring individuals".
- Standards used as a yardstick: mean absolute percentage error below 10 % (consumer devices), RMS difference of 3 bpm or less (regulatory practice). Camera methods meet them on average in good conditions, not for single readings.
- Beyond the mean heart rate: SDNN over a still minute is an estimate; RMSSD and LF/HF are weak (r 0.45 to 0.59); SpO2 and blood pressure from a webcam are not measurements.

### 2.4 Use for operator state: signal against error

- No camera-pulse study on pilots, UAV operators or control rooms was found. Nearest: 16 train traffic controllers in a simulator with POS, 7 unusable, AUC 0.51 to 0.54 on the colour camera.
- A 2026 scoping review of 20 stress and workload studies: only 5 validate the camera signal against a reference; classifiers "may exploit task-correlated artifacts". One paper classifies stress better from the camera signal than from the contact sensor it approximates.
- Size of the real effect: n-back while driving 70.5, 73.6, 78.3, 79.4 bpm (N = 121, ECG); MATB high against low load about 1.3 bpm; mental arithmetic and Stroop about 4 to 7 bpm; quiet arithmetic may give no change.
- Size of the error: 1 to 4 bpm at best, 5 to 8 bpm in ordinary rooms for a single 10 s window.

The effect of load on heart rate is at or below the error of a single camera reading. Averaging helps only if the error does not depend on the condition, and it does: movement, speech and screen changes come with the load. No paper quantifies this directly.

## 3. Evaluation practice

Metrics in use: MAE, RMSE, MAPE, Pearson r, SNR, Bland-Altman bias and limits of agreement, share of windows within 3 or 5 bpm, coverage after a quality gate.

Pitfalls with evidence:

- the same method on the same dataset gives 2.5 to 9.75 bpm (POS on UBFC-rPPG) depending on the pipeline around it;
- reference signals are noisy (up to 4.3 bpm) and shifted in time (more than 0.5 s in part of UBFC-rPPG);
- a predictor of the mean heart rate beats POS on one dataset, so MAE alone can mislead;
- tuning on test data, choosing the region with the help of the reference, silent exclusion of 22 to 57 % of clips;
- time to first reading is never reported.

Quality indices beyond the spectral SNR: spectral peak ratio and entropy, waveform skewness and kurtosis, template matching of beats, agreement between face regions, agreement between algorithms, learned quality models. Selection by SNR alone was worse than a plain mean in one cross-dataset study, and periodic motion gives a high SNR at the wrong frequency.

## 4. Gaps

| Gap | State |
|---|---|
| Accuracy against coverage curve of a quality gate for a classical method | not published; one operating point of a proprietary network exists |
| Does a webcam pipeline reproduce the within-person change of heart rate between rest and task | not reported |
| Error during keyboard and mouse work | no dataset and no number |
| The browser as an instrument: frame timing, dropped frames | not reported |
| Classical against small neural models under a real-time browser budget | numbers exist for native code only |
| Time to first reading, short windows | not reported |

## 5. Datasets

Downloadable today without a signature:

| Dataset | Content | Size | Access |
|---|---|---|---|
| UBFC-rPPG, part 2 | 42 people play a time-pressured mathematical game at a computer; Logitech C920, 640x480, 30 fps, uncompressed; finger oximeter waveform (Contec CMS50E) | 30.8 GB in four parts; subject folders also listed | direct links |
| UBFC-rPPG, part 1 | 8 videos | 7.1 GB | direct links |
| UBFC-Phys | 56 people; rest, speech, arithmetic; wristband pulse wave | 12.9 to 17.0 GB per subject | free IEEE account, CC BY 4.0, per-subject files |
| TU Eindhoven benchmark | ECG reference; lighting, motion and high heart-rate blocks | 18.0 GB, one archive | direct |
| rPPG-10 (Lisbon, 2025) | 26 people, 10 min each, 64x64 region crops, ECG | small | direct |
| SCAMPS | synthetic | 1.2 GB sample | direct |
| MR-NIRP, LGI-PPGI, Toadstool | near-infrared and car; 6 subjects; gaming with a wristband | up to 35.6 GB | direct, some links may be dead |

By e-mail from a university address, no faculty signature stated: PURE (the second standard benchmark), ECG-Fitness, VicarPPG-2, UCLA-rPPG, BUAA-MIHR, Vital Videos.

Faculty or staff signature required: MMPD (mini version 48 GB, the standard hard benchmark), RLAP (642 GB, desk tasks), iBVP (about 400 GB, easy and hard arithmetic), COHFACE, VIPL-HR, MMSE-HR, V4V, DDPM, LADH, SUMS, StressID.

Flagged and not used: MCD-rPPG (collected mainly in Russia).

Findings:

- UBFC-rPPG and PURE are the pair nearly every paper reports, so numbers on them are comparable with the literature.
- No open dataset combines typing or mouse use, raw webcam video and a pulse wave. The closest open one is UBFC-rPPG part 2 (a game at a computer).
- UBFC-Phys is the only open set with rest against stress tasks, but its stress tasks are spoken, which confounds the error with the condition.

## 6. Open-source and closed alternatives

| Tool | Origin | Licence (code / weights) | What it offers | Use for us |
|---|---|---|---|---|
| rPPG-Toolbox | Univ. of Washington | Responsible AI source licence / not stated | 7 classical methods, 10 networks, 36 checkpoints; pins Python 3.8 and CUDA | reference implementation of POS to check ours against |
| open-rppg | CCNU, China | MIT / terms of the original papers | pip package, Python 3.9 to 3.13; FacePhys, ME-chunk, PhysNet, TS-CAN and others, real time from a webcam | ready-made neural models on the same videos |
| ME-rPPG | China | MIT | ONNX model of 2.5 MB plus state, working browser demo | a reused model inside the same web app |
| pyVHR | Univ. of Milan | GPL-3.0 | classical and neural pipelines; main branch needs CUDA | reference only |
| heartbeat-js | Australia | GPL-3.0 | browser, opencv.js | related work |
| VitalLens | Rouast Labs, Australia | MIT clients, closed cloud model | API key; free tier 20 000 frames per month (about 11 min); 40x40 face frames leave the machine | upper reference on own recordings only |
| NeuroKit2, HeartPy | | MIT | processing of the reference pulse wave | yes |

Commercial products with regulatory clearance exist for a still, seated person only (NuraLogix, June 2026, 2.5 bpm; Presage; FaceHeart). None has a self-service developer tier except VitalLens, which states it is not a medical device.

## 7. Reference measurement without a chest strap

| Option | Price | Gives | Note |
|---|---|---|---|
| Contec CMS50E or CMS50D+ fingertip oximeter with USB | about 25 to 45 EUR | pulse wave at 60 Hz, live, through open Python readers | the same device that produced the reference in UBFC-rPPG, PURE and other datasets |
| BerryMed BM1000C fingertip oximeter, Bluetooth | similar | pulse wave at 100 Hz, published protocol, Python package | |
| Fitness band with standard heart-rate broadcast (Xiaomi Smart Band 10, Huawei, Amazfit Helio Strap, Garmin) | free if owned | averaged heart rate at 1 Hz | wrist error of several bpm at rest; Samsung has no broadcast |
| Chest strap (Coospo H6, Magene H303; Polar H10) | about 25 to 30 EUR; about 90 EUR | heart rate and RR intervals | only the Polar is independently validated |
| Phone app with a finger on the camera (OpenPPG for iOS, Lens HRV for Android) | free | CSV with pulse wave and peaks | occupies one hand, so rest only; 0.78 bpm against ECG on 5 people |
| Filming an oximeter display | free | heart rate per second | no published precedent |

A fingertip sensor occupies a finger of one hand. During the operator task it has to sit on a finger that does not press keys, or the reference is recorded only in blocks where one hand is free.

## 8. Candidate research questions

| No. | Question | Needs | Cost |
|---|---|---|---|
| P1 | Accuracy against coverage: how much accuracy does a quality gate buy and what share of readings does it cost? Gates: spectral SNR, peak ratio or entropy, agreement between regions, agreement between POS and CHROM. Together with window length against time to first reading against error | UBFC-rPPG part 2 offline; no participants | download of 8 to 31 GB, 1 to 1.5 days |
| P2 | Reuse against build: own POS against classical relatives (GREEN, ICA, CHROM, LGI or OMIT) and against ready-made neural models (open-rppg, ME-rPPG) on the same videos, accuracy against latency | same data; installing open-rppg | 1 day |
| P3 | Fitness for purpose: does the camera reproduce the within-person change of heart rate between rest and task, and how does its error differ between the two? | a reference sensor and own sessions; offline part on a few UBFC-Phys subjects | sensor purchase; 13 to 17 GB per subject |
| P4 | The browser as an instrument: how uneven is frame timing and does it change the result? Synthetic jitter and frame drops on replayed video | no participants | 0.5 day |

## 9. Decisions

Decided 10 Dec 2026, items marked open still wait for the author.

1. B1. Main question: accuracy against coverage of a quality gate. In addition, an own small experiment, reported in an appendix: pulse from the webcam methods against a phone app that measures pulse from a finger on the phone camera, in a separate calm sitting session (spot readings every minute or so), not during flights. Confirmed 10 Dec 2026, done if time allows.
2. B2. Classical set GREEN, ICA, POS, LGI or OMIT, CHROM next to POS (taken as accepted, no objection raised).
3. B3. Ready systems open-rppg and ME-rPPG are checked. No VitalLens (cloud).
4. B4. UBFC-rPPG part 2, 6 subjects (about 4.4 GB of the 10 GB dataset budget). The dataset folder holds an `Agreement.xlsx` with consent per subject: subjects 21 and 27 must not appear in any publication, several others did not agree to share. Chosen: subjects 1, 3, 4, 5, 8, 9, all with consent to share and to show their image. Downloaded by the author through the browser (Drive blocked automated downloads). The videos are uncompressed AVI, 640x480, about 29.5 fps, 46 to 68 s, 8.8 GB in total; they were repacked losslessly to FFV1 in MKV (2.3 GB), and every frame was compared with the original: 10 304 frames, 0 different. The ground truth has one PPG and HR sample per frame; mean HR per subject 98 to 112 bpm. OpenCV 5.1 on Python 3.14 crashes on these files (SIGBUS); OpenCV 4.14 reads them, so the project pins OpenCV below 5.
5. B5. No reference hardware (no oximeter, no band). The only possible reference is a phone finger app (item 1).
6. B6. No merged indicator. Signals stay separate, grouped by input source: the webcam gives pose, face landmarks, emotions, fatigue signs and pulse; the gamepad gives its own input streams. Pulse is one webcam signal among the others and carries a quality mark; readings below the gate are left out.

## 10. Pulse pipeline check on UBFC-rPPG (10 Dec 2026)

`research/src/opstate/extract/rppg.py` and `ubfc.py`. MediaPipe face mesh, skin regions forehead and both cheeks (area-weighted mean colour), resampled to 30 Hz, 10 s windows every 1 s, band 0.7 to 3.0 Hz, periodogram peak. 6 subjects, 291 windows, against the oximeter heart rate of the same window:

| Method | MAE, bpm | RMSE | within 5 bpm | median SNR, dB |
|---|---|---|---|---|
| POS | 4.68 | 7.17 | 69.4 % | 3.47 |
| CHROM | 4.81 | 7.26 | 67.0 % | 1.73 |
| LGI | 4.89 | 7.46 | 66.7 % | 2.53 |
| OMIT | 4.89 | 7.46 | 66.7 % | 2.53 |
| ICA | 7.40 | 14.22 | 65.3 % | 0.06 |
| GREEN | 8.65 | 14.74 | 59.8 % | -1.40 |

POS on the forehead alone 4.87, on the cheeks alone 4.89 bpm. In the range the survey found for single 10 s windows (5 to 8 bpm in ordinary rooms, 1 to 4 at best), so the implementation is sound. LGI and OMIT coincide because after temporal normalisation both remove almost the same colour direction (as in the pyVHR reference code). All windows with their quality indices are in `research/results/pulse/ubfc_windows.csv` for the quality-gate study (B1).

First session-like recording (the author at the MacBook Pro camera, 5.6 min, test of the session window): median POS SNR -1.3 dB against 3.5 dB on UBFC, forehead and cheeks disagree by a median of 11 bpm, 23 to 28 % of the windows above 0 dB. The pulse from the work's own camera and room is weaker than on UBFC; the quality gate will decide how much of it is usable.
