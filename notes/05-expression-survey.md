# Expression channel: survey of methods, datasets and ready-made models

Status: survey of 7 Dec 2026; the decisions were taken on 10 Dec 2026 and are in sections 6 and 7, the own comparison in section 8. Checked against the result files on 20 Dec 2026.

Read this first (20 Dec 2026). Not done, although sections 3 to 5 plan it: the extra datasets ExpW, JAFFE, CREMA-D, YawDD, UTA-RLDD and the request for RAF-DB; an own small model as the contribution and research questions 2 and 3 (replaced by decision A6: no own training). The two HSEmotion rows in the table of ready-made models, with their latencies, come from a trial of 7 Dec before the author excluded software of Russian origin (decision A5): they do not go into the report. The latencies in the survey tables (WebAssembly under Node) and those in section 8 (native ONNX Runtime) are different measurements; only section 8 is a result of the work. KDEF: its terms of use do not allow publishing its images, so no KDEF face goes into a figure. The FER2013 pixels were taken from a mirror on Hugging Face; the original terms of FER2013 were not checked beyond what 03 says. Sizes differ slightly between lines of this file (RAVDESS 24.8 or 25.6 GB, KDEF 0.6 or 0.51 GB, the budget used 7.5 or 4 GB); the ViT file is 344.7 MB.

This file replaces the choices made too early in [03-deep-research.md](03-deep-research.md), section 7, and in [04-implementation-plan.md](04-implementation-plan.md), section 3.

Read level of sources: F full text opened, A abstract only, X DOI confirmed but text not opened, G grey literature (thesis, course report).

## 1. Classical methods

A classical method has two halves: hand-designed features turn the face image into numbers, a shallow classifier maps the numbers to an expression.

### 1.1 Feature families

| Family | Methods | How it works | Feature size |
|---|---|---|---|
| Gradient appearance | HOG, dense SIFT with bag of visual words (BOVW), PHOG | histograms of gradient orientations in small cells; BOVW quantises local descriptors into "visual words" | HOG 900 to 6 000; BOVW about 300 000 sparse |
| Texture appearance | LBP, LPQ, LDP, LTP, Gabor filter banks | LBP codes each pixel by comparing it with its 8 neighbours and histograms the codes per grid cell; Gabor filters the face at several scales and orientations | LBP 2 500 to 5 900; Gabor 4 000 and more |
| Holistic subspace | PCA (eigenfaces), LDA (fisherfaces), ICA, NMF | the whole face as one vector, projected onto a small learned basis | 6 to 150 |
| Geometric | landmark coordinates, distances and angles; action units; MediaPipe blendshapes | shape of the face, independent of lighting | 23 to 1 434 |
| Motion | LBP-TOP, optical flow, motion history | change between frames; needs video, does not apply to still images | |

### 1.2 Published results

Same data and same classifier (head-to-head):

| Dataset, classifier | Results | Source |
|---|---|---|
| RAF-DB, SVM | Gabor 77.28 %, HOG 74.35 %, LBP 72.71 %; CNNs of 2017: 55.6 to 74.2 % (mean diagonal) | Li, Deng, Du 2017 [F] |
| SFEW 2.0 validation | SIFT 39.3, HOG 39.1, LBP 36.3, LPQ 34.4; 23 geometric features 46.1 on the aligned subset | Kaya et al. 2015 [F] |
| CK+ 6 classes, RBF SVM | HOG 95.8, LBP 91.7; per-frame time HOG 0.24 ms, LBP 0.40 ms | Carcagnì et al. 2015 [F] |
| CK, Gabor at 48x48 | linear SVM 88.0, RBF SVM 89.1, PCA + LDA 80.7, PCA + linear SVM 75.5 | Bartlett et al. 2005 [F] |
| FER2013 | SIFT + multiple kernel learning 67.48 (4th place in the 2013 contest; CNN winner 71.16; human 65 ± 5) | Goodfellow et al. 2013 [F] |
| FER2013 / FER+ | dense SIFT BOVW + linear SVM 65.70 / 79.60 (80.65 with flips); VGG13 84.38 on FER+ | Georgescu et al. 2019 [F] |
| AffectNet | HOG + PCA + linear SVM 0.60 against AlexNet 0.72 | Mollahosseini et al. 2019 [F] |
| FER2013, MediaPipe landmarks | random forest 53 %, SVM 46 %, k-NN 42 %; the mesh fails on 19 % of images even after upscaling | MSc thesis [G] |
| FER2013, raw-pixel PCA | k-NN 40 %, random forest 45 %, XGBoost 48 % | course report [G] |
| FER2013 (3 classes), blendshapes + LSTM | 72 % | Attrah 2025 [F] |

No peer-reviewed HOG, LBP or PCA result on FER+ was found. No 7 or 8 class result for blendshapes exists.

The gap between conditions, stated in the literature (Sariyanidi et al. 2015 [F]): recognition of posed emotions is "considered as a solved problem" with simple classifiers "above 90 percent", while such solutions "are often insufficient for everyday life settings". Classical methods reach 34 to 67 % on SFEW, FER2013 and AffectNet.

### 1.3 Classifiers

- SVM is the default and wins most comparisons: over LDA by 5 to 8 points on RAF-DB, over PCA + LDA by 7 points on CK.
- Linear and RBF kernels differ by about 1 point (88.0 against 89.1).
- k-NN is weakest on raw features; random forest and boosting are competitive on low-dimensional landmark or PCA features.

### 1.4 Availability

scikit-image: `hog`, `local_binary_pattern`, `filters.gabor`, SIFT. scikit-learn: PCA, LDA, SVC, LinearSVC. MediaPipe 1.3: 478 landmarks, 52 blendshapes. No maintained Python implementation was found for LPQ, LDP, LTP or PHOG.

Local probe (6 Dec 2026): MediaPipe found a face on 188 of 200 FER2013 images upscaled to 256 px with detection confidence 0.3.

## 2. Datasets

About 60 datasets were checked. The candidates that matter:

| Dataset | Size | Labels | Label quality | Access |
|---|---|---|---|---|
| FER2013 + FER+ | 35 887 images, 48x48 gray | 8 emotions + unknown + not a face | 10 taggers per image | open today |
| RAF-DB | 29 672 web images, colour | 7 basic + 12 compound | about 40 annotators per image | e-mail from a university account; "free for professors and researcher scientists" |
| AffectNet+ | about 1 M | 8 emotions, valence, arousal | 1 annotator per image; 60.7 % agreement on a double-annotated part | professor or lab head only; the original AffectNet is no longer distributed |
| ExpW | 91 793 faces | 7 emotions | not stated | open, direct link, about 8 GB |
| KDEF | 4 900 images, 70 actors, 5 angles | 7 posed | lab | register on the site |
| JAFFE | 213 images, 10 women | 7 posed | 60 raters | open on Zenodo |
| CK+ | 593 sequences, 123 people | 7 + action units | lab | faculty only |
| RAVDESS | 7 356 clips, 24 actors, 720p frontal | 8 emotions | 10 ratings per clip | open, CC BY-NC-SA 4.0, 24.8 GB in full |
| CREMA-D | 7 442 clips, 91 actors aged 20 to 74 | 6 emotions | 2 443 raters | open, ODbL, 7.6 GB |
| DFEW, FERV39k, MAFW, Aff-Wild2 | movie and web video | 7 to 11 classes | 10 to 11 labels per clip | by request; Aff-Wild2 takes about 14 days |
| YawDD | 351 in-car videos | yawning | | free account, CC BY 4.0, 4.9 GB |
| UTA-RLDD | 180 ten-minute videos of 60 people at a phone or webcam | alert / low vigilance / drowsy | | open, 111 GB in full |

Findings:

- No public facial dataset exists for control rooms, air traffic or UAV operators.
- Copies of RAF-DB, AffectNet and CK+ on Kaggle and Hugging Face are unofficial, usually downsized or re-split, with licence tags chosen by the uploader. Results on them are not comparable with published numbers.
- Label noise: human accuracy on the original FER2013 labels is 65 ± 5 %. An audit judged 35 % of sampled RAF-DB images and 46.5 % of AffectNet images to be posed (arXiv:2507.10755).
- Bias over the main web sets: more than half of the faces are White, 62.6 % are men, 98.6 % are aged 16 to 53 (arXiv:2502.11049).
- Closest to a workstation webcam: UTA-RLDD (people at a screen), then RAVDESS and CREMA-D (frontal, seated, acted), then frontal KDEF and CK+ (posed peaks).

Realistic within a week:

| Use | Available today | To request in parallel |
|---|---|---|
| Training | FER2013 + FER+, ExpW | RAF-DB (supervisor's e-mail) |
| Cross-dataset image test | KDEF, JAFFE | CK+ (supervisor) |
| Video test | RAVDESS, CREMA-D | DFEW, FERV39k |
| Blink, yawn, drowsiness | YawDD, part of UTA-RLDD | NTHU-DDD |

## 3. Ready-made models

Timed locally on 7 Dec 2026 (M5 Max, ONNX Runtime Web 1.31.1 wasm under Node, per face, 1 thread / 4 threads). Accuracy figures are the authors' own, on different test sets, and are not comparable with each other.

| Model | Origin | Trained on | Classes | Parameters, size | Authors' accuracy | Latency | Licence | Browser |
|---|---|---|---|---|---|---|---|---|
| FER+ VGG13 (ONNX Model Zoo, `emotion-ferplus-8`) | Microsoft Research | FER+ | 8 | 8.76 M, 35 MB | 84.99 % on FER+ test (paper) | 46 / 8.2 ms | MIT | yes, verified |
| DeepFace emotion model | S. Serengil | FER2013 | 7 | 1.49 M, 5.9 MB | 57.4 % on FER2013 | 1.2 / 0.5 ms | MIT code | yes, verified |
| mini-Xception (`fer`, face_classification) | Hochschule Bonn-Rhein-Sieg | FER2013 | 7 | about 60 k, under 1 MB | 66 % on FER2013 | not timed | MIT | needs conversion |
| ViT-base fine-tunes (trpakov and others) | individuals | FER2013 | 7 | 85.8 M, 343 MB | 71 % on FER2013 | 594 / 160 ms | Apache-2.0 | loads, too slow |
| HSEmotion / EmotiEffLib `enet_b0_8` | HSE University, Sber AI Lab (Russia); Russian Science Foundation grant | AffectNet | 8 | 4.0 M, 16 MB | 61 to 62 % on AffectNet-8 | 28 / 9.2 ms | Apache-2.0 | yes, verified |
| HSEmotion `mbf_va_mtl` | same | AffectNet | 8 + valence, arousal | 2.05 M | | 17 / 5.4 ms | Apache-2.0 | yes, verified |
| DDAMFN++ | Beijing Institute of Technology and others | RAF-DB, AffectNet | 7 or 8 | 4.1 M, 17.5 MB | 92.0 % RAF-DB, 64.7 % AffectNet-8 | not timed | no licence file | needs conversion |
| OpenFace 3.0 | CMU | AffectNet | 8 | 29.4 M (whole system) | 0.60 on AffectNet-8 | not timed | academic non-commercial | needs conversion |
| LibreFace 2.0 | USC | AffectNet | 8 | 22.5 M | 82.8 % RAF-DB | not timed | research non-commercial | needs conversion |
| Py-Feat v2 multitask | Dartmouth | AffectNet, RAF-DB, FER+, ExpW | 7 + V/A + AUs | about 30 M, 167 MB | 0.869 RAF-DB | not timed | non-commercial research | heavy |
| POSTER++ | Hangzhou Dianzi University | RAF-DB, AffectNet | 7 or 8 | 43.7 M | 92.2 % RAF-DB | not timed | MIT | needs conversion |

Comparability problems:

- FER2013 models have 7 classes and noisy single labels; FER+ models have 8 classes.
- Some published numbers are inflated: one Hugging Face model reports 91 % on a test set with 3 596 images per class, more than FER2013 holds for rare classes, which implies oversampling before the split.
- The INT8 versions gave no speed-up on wasm for either VGG13 or ViT.
- A fair common evaluation: score every model against FER+ majority labels on the FER2013 private test split; for 7-class models leave out images labelled contempt; add a second test set from another capture condition; report accuracy, macro-F1 and calibration.

Gaps checked as claims:

| Claim | Verdict |
|---|---|
| No reusable model is fast and accurate enough for the browser | mostly closed on laptops; phones unmeasured |
| No model below 1 M parameters trained on FER+ exists | open |
| Released small models use noisy single labels | open (only VGG13 uses the vote distributions) |
| No browser latency numbers are published | open |
| Probabilities are uncalibrated | open, but recalibrating a ready model is the cheap rival |
| No 8-class output | closed |
| Training is not reproducible | open: the FER+ code is in an archived framework |

An own model will not beat AffectNet-pretrained models on accuracy. The defensible contribution is a small model trained on FER+ soft labels with measured browser latency, judged against the ready models.

Candidate research questions:

1. Reuse against train: under deployment conditions (webcam crop, browser, 5 to 10 Hz), which ready model is best on accuracy against latency, and does an own model reach that front?
2. Size saturation: what is the smallest model within 2 points of the 8.76 M VGG13 on FER+?
3. Soft labels and calibration: does training on vote distributions give better-calibrated probabilities than majority labels, and does it beat temperature scaling of a ready model?

## 4. Recommendation for the classical features

| Family | Pick | Why |
|---|---|---|
| Gradient | HOG + SVM | first or second in every head-to-head, one function call |
| Texture | LBP + SVM | the canonical baseline, fast |
| Geometric | MediaPipe landmarks (distances and angles) + SVM | ties directly to the live pipeline |
| Holistic (optional fourth) | PCA + LDA + SVM | cheap to add, shows the oldest approach, likely the weakest |

Possible upgrades: dense SIFT with BOVW in place of HOG (the strongest known classical method on FER+, several times the work); blendshapes as a second geometric variant (no published 7 or 8 class result).

One SVM for all feature sets keeps the comparison fair.

## 5. Open questions (parked on 7 Dec 2026)

To be decided by the author together with the questions of the pulse and the session-evaluation surveys, before step 2.

1. Features. Accept HOG, LBP and landmark geometry? Add the holistic family (PCA + LDA) as a fourth? The author's view so far: one method from each family; the holistic family needs a clearer explanation first.
2. Training data. FER+ now. Can the supervisor send one e-mail from a university address to request RAF-DB as a second, cleaner set?
3. Test data. KDEF (posed, frontal, free registration) as the different-condition image test and RAVDESS for video?
4. Ready models to compare. Microsoft FER+ VGG13, DeepFace, mini-Xception, a ViT fine-tune from Hugging Face, and DDAMFN++ or OpenFace 3.0. Any to add or drop?
5. EmotiEffLib / HSEmotion (Russian origin). Exclude entirely, or measure only as a reference point?
6. Research question. "Reuse against train" as the frame, with "how small can the model get" as the part where an own model is trained. Does that fit? The author asked for a justification of training an own model: the open gaps are in section 3.

## 6. Decisions

Decided 10 Dec 2026.

1. A1. All four classical families: gradient (HOG), texture (LBP), geometric (landmark distances and angles), holistic (PCA + LDA). Each is evaluated on its own, with its own result row, so every number can be traced to one approach. No combined classical feature vector.
2. A2. Training and test data: FER2013 images with the FER+ labels (about 0.2 GB). RAF-DB is not requested.
3. A3. Tests on other conditions: KDEF (4900 JPEG images, about 0.6 GB, terms of use accepted on kdef.se before download) and a subset of RAVDESS video (the full video set is 25.6 GB, about 0.55 GB per actor and modality).
4. A4. Ready models: FER+ VGG13 ONNX (35 MB), DeepFace expression model (5 MB), mini-Xception (under 1 MB), ViT fine-tune trpakov/vit-face-expression (343 MB).
5. A5. EmotiEffLib / HSEmotion excluded. No Russian software, approaches or papers are used anywhere in the work.
6. A6. No own model training by default. The ready models and the classical approaches are compared first; if they are good enough, nothing is trained. Training an own model is mentioned in the report as a possible extension only.
7. Storage budget: datasets 10 GB in total (all channels), models and their runtimes 6 to 7 GB in total. Own flight recordings do not count against it. The SWELL-KW files stay on disk (needed for a separate research) and are not counted either.
8. Dataset split (confirmed 10 Dec): FER2013 + FER+ labels in full, KDEF in full, RAVDESS speech video of 4 actors (2 male, 2 female; video-only files kept), UBFC-rPPG part 2 of 6 subjects. About 7.5 GB.
8a. KDEF received 10 Dec (original KDEF & AKDEF, the version other papers report on; KDEF-cropped, -dyn and -chimeric not used): 4900 KDEF images, 70 people x 7 emotions x 5 angles (980 frontal), 0.51 GB with AKDEF. Two files have broken names in the original archive (`AM31H.JPG`, `AF31V.JPG`); the loader skips or maps them. Data budget used so far: FER 0.13 GB, RAVDESS 1.1 GB, UBFC-rPPG 2.3 GB, KDEF 0.51 GB, about 4 GB of 10.
9. One of the contributions of the work: all approaches (classical features, ready models, pulse methods) are compared locally on the same data and hardware, with accuracy, size and latency. (20 Dec: size and latency exist for the expression methods only; for the pulse methods only error and SNR were measured.)
10. No TensorFlow anywhere. The DeepFace and mini-Xception Keras models are converted to ONNX once, and everything runs on ONNX Runtime (PyTorch only where a model needs it for conversion).

## 7. Decisions on the comparison protocol (10 Dec 2026)

1. Order: the local comparison runs first; the extraction of the session videos is built afterwards with the chosen model (author's choice; a model-independent first pass was offered).
2. Session extraction: MediaPipe Face Landmarker (478 landmarks, 52 blendshapes, head pose), full mesh stored per frame; MediaPipe Pose Landmarker added for the upper body.
3. KDEF: front and half profiles (2 938 images evaluated: 980 front and 1 958 half; corrected 20 Dec from 2 940); full profiles left out, since no tracker or expression model handles them.
4. RAVDESS: frames at 5 per second (every 6th), the clip's emotion is the highest mean probability over its frames; calm is mapped to neutral.
5. Classical features: each with a linear and an RBF SVM, tuned on the FER2013 public test split.
6. Test protocol from section 3: FER+ majority labels on the FER2013 private test split; 7-class models scored without the contempt images; accuracy, macro-F1, calibration (ECE), model size, latency.
7. Go-ahead for the downloads of the four ready models (about 390 MB) and about 45 minutes of computing in stages.

## 8. Results of the local comparison (10 Dec 2026)

Full table: [../research/results/compare/summary.md](../research/results/compare/summary.md). Accuracy over 7 classes; a missed face counts as an error; latency for one face on this Mac (M5 Max, ONNX Runtime on the CPU, 1 thread).

| Method | FER+ test | KDEF front | KDEF half | RAVDESS clip | Size | Latency |
|---|---|---|---|---|---|---|
| FER+ VGG13 | 83.8 % (ECE 0.018) | 57.2 % | 40.0 % | 37.1 % | 35 MB | 1.6 ms |
| ViT (trpakov) | 68.0 % (ECE 0.228) | 75.6 % | 64.6 % | 58.3 % | 345 MB | 49 ms (27 ms on 4 threads) |
| mini-Xception | 67.4 % (ECE 0.056) | 67.0 % | 48.6 % | 49.6 % | 0.28 MB | 0.38 ms |
| DeepFace | 58.3 % (ECE 0.268) | 51.8 % | 36.6 % | 40.4 % | 6 MB | 0.34 ms |
| Geometry + RBF SVM | 73.4 % (79.1 % where a face was found, 92.8 % of images) | 41.2 % | 32.4 % | 32.5 % | 91 MB | 7.3 ms + 3.4 ms tracker |
| HOG + RBF SVM | 73.1 % | 31.7 % | 21.0 % | 30.0 % | 157 MB | 13.2 ms |
| LBP + RBF SVM | 72.4 % | 32.9 % | 20.2 % | 29.2 % | 382 MB | 19.9 ms |
| Geometry + linear SVM | 71.6 % | 36.5 % | 31.2 % | 25.4 % | 0.09 MB | 0.08 ms |
| LBP + linear SVM | 64.4 % | 34.4 % | 19.0 % | 32.1 % | 0.19 MB | 0.21 ms |
| HOG + linear SVM | 60.2 % | 28.6 % | 14.0 % | 28.7 % | 0.08 MB | 0.21 ms |
| PCA + LDA + RBF SVM | 52.1 % | 14.5 % | 14.9 % | 18.8 % | 3.9 MB | 0.83 ms |
| PCA + LDA + linear SVM | 49.7 % | 13.8 % | 14.5 % | 18.8 % | 1.5 MB | 0.14 ms |

Checks of the converted models: each reaches its authors' accuracy on FER+ (VGG13 83.8 % against 85.0 %, DeepFace 58.3 % against 57.4 %, mini-Xception 67.4 % against 66 %, ViT 68.0 % against 71 %), so the conversions without TensorFlow are taken as correct. (Corrected 20 Dec: the result file has one value for the ViT, 68.0 %. The check is looser than it reads: the own figures are on FER+ majority labels with 7 classes, the authors' figures of DeepFace, mini-Xception and the ViT are on the original FER2013 labels.)

Findings:
1. In-domain accuracy does not predict accuracy on other faces. VGG13 is best on FER+ and well calibrated, but falls to 57 % on front KDEF and 37 % on RAVDESS; the classical methods with RBF kernels reach 72 to 73 % on FER+ (above three ready models) and fall to 15 to 41 % elsewhere, near chance (14 %) for PCA + LDA and on half profiles.
2. The ViT generalises best (75.6 % front KDEF, 58.3 % RAVDESS, next to a published frame-voting baseline of 54.2 %, which is not comparable: the own figure is 7 classes on 4 actors and 240 clips, the published one 8 classes on all actors), at 1 200 times the size of mini-Xception and about 130 times its latency; its probabilities are overconfident (ECE 0.228).
3. mini-Xception is the best trade-off: second on both other-condition sets, 0.28 MB, 0.38 ms, ECE 0.056.
4. Among the classical families, geometry is the most robust off FER (41 % front KDEF, 31 to 32 % half profiles), and the only one whose accuracy holds on half profiles; HOG and LBP depend on FER's framing and grey 48 px look.
5. The RBF kernel adds 8 to 13 points on FER+ over the linear one for HOG and LBP (LBP 64.4 to 72.4 %, HOG 60.2 to 73.1 %; the literature reported about 1 point), at about 2 000 times the size for HOG and LBP (157 MB against 0.08 MB, 382 MB against 0.19 MB of support vectors; about 1 070 times for geometry) and 50 to 100 times the latency. (Corrected 20 Dec from "7 to 13 points" and "1 000 times".)

## 9. Session extraction (10 Dec 2026)

ViT and mini-Xception both run on the session videos (author's choice, 10 Dec 2026): the ViT is the most accurate on webcam-like faces, mini-Xception the candidate for a live app; running both shows on own sessions whether the small model is enough. Pipeline: `research/src/opstate/extract/session.py` (MediaPipe face mesh and upper body, emotions at 5 per second on the same 1.2 face crops as the comparison, pulse, fatigue and strain signals; about a third of the video's length on this Mac). Two fixes after the first test recording: blinks are detected as short peaks of the eyeBlink score (a fixed 0.5 threshold missed most blinks, the score's 99th percentile was 0.52), and eye closure for PERCLOS is relative to the person's own score range; body motion uses the shoulders only (the hands are out of the laptop camera's view, visibility about 0.1). Result on the test recording: 3 to 5 blinks per minute during flights, about 300 ms each.
