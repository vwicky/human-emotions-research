# How good is pulse measured from the face by a camera? Literature and evidence survey

Prepared 7 Dec 2026 for a course work on a browser-based operator-state monitor (ordinary webcam, 30 fps, 640x480 to 720p).

Reading marks used for every source in the list at the end:

- F: full text opened and the cited numbers read in it
- F*: full text opened, only the cited passages or tables were read
- A: abstract only
- S: search snippet only
- M: recalled from memory, not seen in a source during this survey

Numbers in the text carry the source number in square brackets. Anything marked M or S should be re-checked before it goes into the report.

Scope note. GREEN, CHROM and POS formulas, the rPPG-Toolbox unsupervised rows, the POS SNR figures of Wang et al. 2017, the web-platform study with POS at MAE 5.5 bpm (Di Lernia et al. 2024) and the HRV correlations at 30 fps (SDNN 0.84, RMSSD 0.53) are treated as known and are only referenced. Datasets are named only as the place where a number was measured.

Limits of this survey. The last third was done without free web search, by opening already identified primary sources directly. The topics that are thin for this reason are listed in section 10. No dataset, model weight or other large file was downloaded.

---

## 1. Method landscape

### 1.1 Classical (training-free) signal-processing methods

| Year | Method | Authors, venue | Idea in one line | Mark |
|---|---|---|---|---|
| 2008 | GREEN | Verkruysse, Svaasand, Nelson, Optics Express | Spatial mean of the green channel, band-pass, spectral peak | known |
| 2010/2011 | ICA | Poh, McDuff, Picard, Optics Express 2010 and IEEE TBME 2011 | Blind source separation of the R, G, B traces, pick the most periodic component | F* [59], M |
| 2011 | PCA | Lewandowska et al., FedCSIS | Principal components of the colour traces instead of ICA | M |
| 2013 | CHROM | de Haan and Jeanne, IEEE TBME | Chrominance difference signals that cancel specular reflection under a standardised skin tone | known |
| 2014 | PBV | de Haan and van Leest, Physiological Measurement | Projection on the fixed "blood volume pulse signature" vector in RGB | F* [59], M |
| 2014 | Li et al. | Li, Chen, Zhao, Pietikainen, CVPR | Green trace plus illumination rectification from the background (adaptive filter) and removal of non-rigid motion segments | F [41] |
| 2016 | 2SR, also written SSR | Wang, Stuijk, de Haan, IEEE TBME | Spatial Subspace Rotation: tracks the rotation of the skin-pixel colour subspace over time. 2SR and SSR are two names of the same algorithm | M |
| 2017 | POS | Wang, den Brinker, Stuijk, de Haan, IEEE TBME | Projection on the plane orthogonal to the skin tone, alpha tuning, overlap-add | known |
| 2018 | LGI | Pilz et al., CVPR Workshops | Local Group Invariance: feature space invariant to local transformations, for "in the wild" video | F* [59], M |
| 2020 | FaceRPPG | Gudi, Bittner, van Gemert, Applied Sciences | Full real-time unsupervised pipeline: active appearance model, skin pixels, POS, rhythmic motion suppression, narrow-band filtering for HRV | F [39] |
| 2023 | OMIT (Face2PPG) | Alvarez Casado and Bordallo Lopez, IEEE JBHI | Orthogonal Matrix Image Transformation by QR decomposition, plus a pipeline with rigid mesh normalisation and dynamic region selection | F* [58] |
| 2023 | WaveHRV | Odinaev et al., Bioengineering | POS followed by a wavelet scattering transform and adaptive narrow band-pass per window, built for inter-beat intervals | F [34] |
| 2026 | Superpixel 2SR/CHROM with peak enhancement | Neskovic and Miljkovic, arXiv | Superpixel regions, Lp-norm or fractional-order-derivative peak enhancement, SNR gate on 20 s segments, tested in a driving simulator | F* [44] |

Remarks.

- The rPPG-Toolbox ships GREEN, ICA, CHROM, LGI, PBV, POS and OMIT as its unsupervised set [59].
- An independent comparison of eight construction methods (POS, LGI, CHROM, OMIT, GREEN, ICA, PCA, PBV) over rest, gym, talking and head rotation found POS, LGI and OMIT the best in all categories [55] (A).
- A systematic review of 70 studies on face regions reports that forehead and cheeks are the preferred regions and that multi-region schemes help, with diminishing returns above about 60 patches [28].
- No new training-free colour-space method has displaced POS or CHROM since 2017. The progress in unsupervised pipelines is in region selection, tracking and post-filtering, not in the projection itself. This is my reading of the benchmark tables below, not a statement found in one source.

### 1.2 Supervised neural methods

Parameter counts depend on the input size and on the implementation, so two papers often print different values for the same model. Both are given where they differ.

| Model | Year, venue | Idea | Parameters | Input | Reported speed | Weights and licence |
|---|---|---|---|---|---|---|
| DeepPhys | 2018, ECCV | Two-branch 2D CNN: motion branch on normalised frame differences, appearance branch gives attention masks | 1.98 M [3], 7.50 M [4][16] | 36x36 in early work, 72x72 in the toolbox | 9.09 ms per frame on Raspberry Pi 4B at 36x36 [8] | Pretrained checkpoints with inference configs in rPPG-Toolbox, Responsible AI Source Code License v1.1 [59] |
| PhysNet | 2019, BMVC | 3D CNN encoder-decoder over a clip | 0.77 M [2][3][4] | clip of 128 to 160 frames, 72x72 (toolbox) or 32x32 [8] | 272.9 ms per 160-frame clip on a laptop Core i7 CPU, 1.36 ms on a laptop GPU [2]. 9.69 ms per frame on Raspberry Pi 4B [8] | As above [59] |
| TS-CAN, MTTS-CAN | 2020, NeurIPS | Temporal shift modules replace 3D convolutions, attention from the appearance branch, multi-task pulse and respiration | 1.98 M [3], 3.91 M [17], 7.50 M [4] | 36x36 [12] | 6 ms per frame on-device [12], more than 150 fps on a mobile CPU (M). 63 ms per frame on Raspberry Pi 4B including preprocessing [11] | As above [59] |
| EfficientPhys | 2023, WACV | End to end, no preprocessing: difference layer and batch norm inside the net, TSM and self-attention | 2.16 M at 72x72 [2], 1.91 M [3], 7.4 M [4] | N x 72x72x3 [11] | 40 ms per frame on Raspberry Pi 4B against 27 ms for POS on the same board [11]. 371 ms per clip on a laptop CPU [2] | As above [59] |
| PhysFormer | 2022, CVPR | Video transformer with temporal-difference attention | 7.03 M and 47.01 GFLOPs in the paper [13], 7.38 M in [2][3] | 160 x 128x128 [13] | 450 ms per clip on a laptop CPU [2], 150 ms per frame on Raspberry Pi 4B [8] | As above [59] |
| BigSmall | 2024, WACV | Two branches for pulse, respiration and facial action units, wrapped TSM | 2.14 M, 154 M FLOPs [14] | Big 144x144, Small 9x9 [14] | not read | In rPPG-Toolbox [59] |
| RhythmFormer | 2024, arXiv (journal version later, M) | Hierarchical transformer with periodic sparse attention | 3.25 M, 240.6 M MACs per frame at 128x128 [3] | 160 x 128x128 [3] | 6.3 to 9.4 thousand frames per second on a GPU [3] | Repo has pretrained inference configs [F, repo README]. No licence file found at the path I tried |
| PhysMamba | 2024, arXiv | SlowFast temporal-difference Mamba (state space) | 0.56 M, 47.3 G MACs [4] | 128 x 128x128 [4] | not reported in [4] | Code in repo and in rPPG-Toolbox [59] |
| FactorizePhys | 2024, NeurIPS | Small 3D CNN, attention by non-negative matrix factorisation (FSAM), which can be dropped at inference | 51,840 (base) to 52,168 (with FSAM) [2] | 160 x 72x72 [2] | 96.8 ms per clip on a laptop Core i7 CPU, 1.94 ms on a laptop GPU [2] | Repo has pretrained inference configs [F, repo README]. Paper states the intention to release under a Responsible AI licence for academic purposes [2] |
| Seq-rPPG | 2023, PhysBench | 1D convolutions over an 8x8 downsampled face | 0.26 M FLOPs per frame [8] | 8x8 | 0.36 ms per frame on Raspberry Pi 4B [8] | PhysBench repo, being reorganised as of 23 Nov 2026 [F, repo README] |
| physFSUNet | 2025, arXiv | 3D CNN with differential frame fusion and attention | 769 K class [16] | not read | not read | not checked |
| PhysFlow | 2026, arXiv | Rectified flow in the frequency domain | 3.86 M, 27.75 GFLOPs [17] | not read | 13.63 ms, best of ten models in its own table [17] | not checked |
| PhysAgent | 2026, arXiv | Not a model but a fusion layer: clusters the heart-rate hypotheses of several base models and lets a multimodal LLM judge pick one | n/a | n/a | not a real-time design | not checked |
| FacePhys | 2026, NeurIPS | Linear time-invariant state space model, streams the waveform frame by frame, handles irregular sampling | not stated | not stated | 9.46 ms per frame and 3.6 MB memory in the abstract [52]. The browser demo runs in LiteRT and WebAssembly, about 4 MB model, about 5 ms latency per its README [52] | Demo code under MIT with a privacy addendum. Weights "may be subject to separate licenses" [52] |

### 1.3 Self-supervised and label-free neural methods

| Model | Year, venue | Idea | Notes |
|---|---|---|---|
| Contrast-Phys, Contrast-Phys+ | 2022 ECCV, 2024 IEEE TPAMI | 3D CNN outputs a spatio-temporal rPPG block. Contrastive loss on power spectra: samples from the same clip attract, from different clips repel | Input T x 128x128. 802 fps on a GPU. Code under MIT [10] |
| SiNC | 2023, CVPR | Non-contrastive: losses directly on the spectrum (band limits, sparsity, batch variance), no negative pairs | Input 64x64, 120 frames. Can be trained on non-rPPG video [9] |
| Stent et al. | 2021, V4V winner | Self-supervised learning from unlabelled video | Best V4V score, cMAE 9.22 bpm [38] |

SiNC against supervised training with the same architecture, cross-dataset MAE in bpm [9]:

| Train | Test | SiNC | Contrast-Phys | PhysNet supervised |
|---|---|---|---|---|
| PURE | UBFC-rPPG | 6.64 | 10.22 | 7.02 |
| UBFC-rPPG | PURE | 4.02 | 19.61 | 3.81 |
| DDPM | UBFC-rPPG | 0.88 | 1.14 | 1.11 |
| DDPM | PURE | 3.12 | 13.02 | 1.46 |

The label-free models reach the level of their supervised twins, and they inherit the same cross-dataset weakness. Training SiNC on 34,029 compressed celebrity videos failed to converge, which the authors attribute to compression [9].

### 1.4 Large-data and commercially backed models

| System | Owner | What is public | Evidence |
|---|---|---|---|
| VitalLens 1.0 | Rouast Labs | EfficientNetV2-based network, 18 ms per frame on an RTX 3080, no weights [6] | HR MAE 0.71 bpm on a set with little movement (VV-Medium), 4.62 bpm on a set with subject and camera motion (PROSIT) [6] |
| VitalLens 2.0 | Rouast Labs | Trained on 1,413 people (44.6 h). Architecture, parameter count and speed not disclosed. Available only through a paid API [5] | HR MAE 1.57 bpm, SDNN MAE 10.18 ms on 422 people from six sources [5] |
| PHRM | Google Research | Network with a confidence output, 8 s clips, not released [18] | 185,970 videos of 205 people. MAE 4.09 bpm in the laboratory and 3.59 to 4.58 bpm in free living, after a confidence gate that keeps 77.7 % and 43.1 % of the videos [18] |
| Anura Mobile Core SDK | NuraLogix | Closed. FDA 510(k) K253650 of June 2026 for spot pulse rate and breathing rate in still, seated adults [22] | Pulse rate RMSD 2.5 bpm in 57 people [22] |
| Binah.ai SDK | Binah.ai | Closed, company reports only [53] | Mean RR interval within 25 ms in 96.7 % of measurements, participants told to remove glasses and not to move or talk [53] |
| Shen.AI Vitals | MX Labs | Closed, cloud inference in the tested version [35] | MAE 0.14 bpm (60 s), 0.23 (10 s), 0.45 (4 s) in 35 still adults at about 1,700 lux, company funded [35] |

---

## 2. Head-to-head numbers, classical against neural

### 2.1 rPPG-Toolbox, supervised rows (MAE in bpm) [1]

Test sets in columns. A dash means the test set was the training set. Unsupervised rows are repeated only as the reference line.

| Method | Trained on | PURE | UBFC-rPPG | UBFC-Phys | MMPD |
|---|---|---|---|---|---|
| CHROM | none | 5.77 | 3.98 | 4.49 | 13.66 |
| POS | none | 3.67 | 4.00 | 4.51 | 12.36 |
| TS-CAN | UBFC-rPPG | 3.69 | - | 5.13 | 14.00 |
| TS-CAN | PURE | - | 1.29 | 5.72 | 13.93 |
| TS-CAN | SCAMPS | 4.66 | 3.62 | 5.55 | 19.05 |
| PhysNet | UBFC-rPPG | 8.06 | - | 5.79 | 9.47 |
| PhysNet | PURE | - | 0.98 | 4.78 | 13.93 |
| PhysNet | SCAMPS | 13.30 | 5.40 | 8.53 | 20.78 |
| PhysFormer | UBFC-rPPG | 12.92 | - | 6.63 | 12.10 |
| PhysFormer | PURE | - | 1.44 | 6.04 | 14.57 |
| PhysFormer | SCAMPS | 26.58 | 4.56 | 11.91 | 22.69 |
| DeepPhys | UBFC-rPPG | 5.54 | - | 6.62 | 17.49 |
| DeepPhys | PURE | - | 1.21 | 8.42 | 16.92 |
| DeepPhys | SCAMPS | 3.95 | 3.10 | 4.75 | 15.22 |
| EfficientPhys | UBFC-rPPG | 5.47 | - | 4.93 | 13.78 |
| EfficientPhys | PURE | - | 2.07 | 5.31 | 14.03 |
| EfficientPhys | SCAMPS | 10.24 | 12.64 | 6.97 | 20.41 |

Protocol: video-level heart rate, predicted waveform band-passed at 0.75 to 2.5 Hz, FFT or peak detection [1].

Reading of the table. POS is beaten clearly in one column only, UBFC-rPPG with a model trained on PURE. On PURE no first-generation model trained on UBFC-rPPG beats POS (TS-CAN ties at 3.69 against 3.67). On PURE none of the ten neural rows (trained on UBFC-rPPG or on synthetic SCAMPS) is below POS. On UBFC-Phys, where people talk and do arithmetic, POS and CHROM at 4.5 bpm are better than all fifteen neural rows (the closest are DeepPhys trained on SCAMPS at 4.75 and PhysNet trained on PURE at 4.78). On MMPD everything is poor and POS at 12.36 is better than thirteen of fifteen neural rows (only PhysNet at 9.47 and PhysFormer at 12.10, both trained on UBFC-rPPG, are lower).

### 2.2 Newer models under the same protocol (MAE in bpm)

| Method | Trained on | PURE | UBFC-rPPG | MMPD | Source |
|---|---|---|---|---|---|
| POS | none | 3.67 | 4.08 | 12.34 | [3] |
| RhythmFormer | UBFC-rPPG | 0.97 | - | 9.08 | [3] |
| RhythmFormer | PURE | - | 0.89 | 8.98 | [3] |
| PhysMamba | UBFC-rPPG | 1.20 | - | 11.96 | [4] |
| physFSUNet | PURE | - | 1.23 | 7.58 | [16] |
| physFSUNet | UBFC-rPPG | not tested | - | 8.54 | [16] |
| FactorizePhys | UBFC-rPPG | 0.48 | - | not tested | [2] |
| FactorizePhys | PURE | - | 1.04 | not tested | [2] |
| FactorizePhys | SCAMPS (synthetic) | 5.43 | 1.17 | not tested | [2] |
| FactorizePhys | iBVP | 0.60 | 1.04 | not tested | [2] |
| EfficientPhys | SCAMPS | 6.21 | 2.18 | not tested | [2] |
| PhysNet | SCAMPS | 26.74 | 11.24 | not tested | [2] |

Two cautions. RhythmFormer and PhysMamba used the compressed mini-MMPD [3][4]. The values of older baselines move between papers under what is nominally the same protocol: EfficientPhys trained on UBFC-rPPG and tested on PURE is 5.47 in [1] and 4.71 in [2].

The 2024 generation does beat POS on PURE and UBFC-rPPG by a wide margin (0.5 to 1.2 bpm against 3.7 to 4.1). On MMPD the best cross-dataset neural result is 7.58 bpm [16], better than POS at 12.3 but still an unusable number.

### 2.3 A 2026 leave-one-dataset-out benchmark [15]

PhysAgent, Table 2: base models trained on three datasets and tested on the fourth (UBFC-rPPG, PURE, BUAA-MIHR, MMPD). The classical rows are training-free and come from Table 1 of the same paper. MAE in bpm.

| Method | to UBFC-rPPG | to PURE | to MMPD |
|---|---|---|---|
| POS | 4.08 | 3.67 | 12.36 |
| CHROM | 4.06 | 5.77 | 13.66 |
| PhysNet | 2.53 | 7.65 | 12.65 |
| PhysFormer | 6.84 | 10.89 | 11.33 |
| EfficientPhys | 8.52 | 7.99 | 15.01 |
| RhythmFormer | 3.64 | 9.05 | 11.43 |
| PhysMamba | 5.98 | 13.39 | 17.10 |
| PHASE-Net | 9.67 | 16.48 | 11.62 |
| Uniform mean of the models | 6.18 | 9.26 | 10.98 |
| SNR-weighted or max-SNR fusion | 5.62 to 7.11 | 12.55 to 13.38 | 17.41 to 18.61 |
| PhysAgent (LLM-judged fusion) | 1.71 | 4.90 | 10.23 |

This is the strongest recent evidence on the question "does a neural model trained elsewhere beat POS". With multi-source training and an unseen target, POS beats every single neural model on PURE, sits third of seven on UBFC-rPPG and in the middle on MMPD. Even the agentic fusion does not beat POS on PURE.

### 2.4 Other benchmarks

PhysBench [8], HR MAE in bpm, with HRV errors in ms:

| Method | Trained on | UBFC HR | PURE HR | PURE SDNN | PURE RMSSD |
|---|---|---|---|---|---|
| POS | none | 2.54 | 0.402 | 64.3 | 127 |
| CHROM | none | 6.10 | 2.76 | 47.4 | 73.4 |
| Seq-rPPG | RLAP | 0.918 | 0.318 | 11.2 | 17.7 |
| PhysNet | RLAP | 0.962 | 0.420 | 21.3 | 38.3 |
| TS-CAN | RLAP | 1.11 | 2.19 | 74.8 | 120 |
| PhysNet | UBFC | - | 8.82 | 59.6 | 96.5 |
| TS-CAN | UBFC | - | 16.1 | 96.9 | 156 |
| Seq-rPPG | UBFC | - | 21.5 | 83.2 | 116 |

For the mean heart rate on PURE, POS at 0.40 bpm equals the best neural models and is 20 to 50 times better than the same models trained on UBFC, whose labels are offset from the video by more than 0.5 s in part of the set [8]. For HRV the picture reverses: the POS waveform gives 5 to 10 times larger SDNN and RMSSD errors than a well-trained network.

VitalLens benchmarks (vendor-run, closed model) [5][6]:

| Method | Combined test set, 422 people: HR MAE | pulse SNR dB | SDNN MAE ms | RMSSD MAE ms | PROSIT (motion) HR MAE | VV-Africa (dark skin) HR MAE |
|---|---|---|---|---|---|---|
| G | 12.33 | -8.20 | 58.12 | 81.29 | 27.71 | 24.50 |
| CHROM | 3.26 | 1.87 | 30.23 | 48.87 | 24.06 | 18.90 |
| POS | 4.03 | 2.68 | 50.56 | 80.09 | 17.79 | 10.63 |
| DeepPhys | 5.17 | 3.43 | 26.57 | 40.65 | 29.53 | 26.79 |
| MTTS-CAN | 2.17 | 7.47 | 19.58 | 31.73 | 13.90 | 5.79 |
| EfficientPhys | 2.96 | 7.16 | 19.34 | 31.38 | not listed | not listed |
| VitalLens 1.0 | 2.13 | 9.88 | 20.55 | 33.17 | 4.62 | 1.71 |
| VitalLens 2.0 | 1.57 | 13.52 | 10.18 | 16.45 | 3.22 | 1.37 |

The first four numeric columns are from the 2025 report [5]. The last two columns come from the 2023 report [6] for all methods except VitalLens 2.0, whose values are from Table 4 of [5]. The two reports use different test splits, so the last two columns are only indicative.

CHILL, 45 people, bright and dark, resting and elevated heart rate [32], MAE in bpm:

| Method | PURE | COHFACE | CHILL |
|---|---|---|---|
| DeepPhys (10-fold within dataset) | 3.1 | 4.4 | 9.1 |
| TS-CAN | 10.1 | 4.1 | 3.2 |
| PhysNet | 4.0 | 1.6 | 4.1 |
| rPPGNet | 8.8 | 3.4 | 2.0 |
| GREEN | 10.1 | 7.1 | 2.6 |
| CHROM | 8.9 | 10.2 | 1.8 |
| POS | 7.5 | 11.8 | 1.1 |
| ICA | 4.9 | 7.4 | 5.4 |
| Dummy (always the training mean) | 15.6 | 9.7 | 10.8 |

On the new dataset POS was the best of eight methods. Cross-dataset, TS-CAN trained on COHFACE or PURE reached 1.07 and 1.15 bpm on CHILL, DeepPhys 1.38 to 2.84, PhysNet 7.86 and rPPGNet 18.06 [32]. Note the dummy row: on COHFACE both POS and CHROM are worse than always answering the mean.

Vision-for-Vitals challenge 2021 [38]: heart rate scored at frame level (cMAE). Winner 9.22 bpm, second 9.37, third 10.15, GREEN baseline 15.45. Only four teams took part, all in the heart-rate track.

Gao et al. 2022 [36], 8 s sliding windows, MAE in bpm: CHROM 4.62 on average over four sets, POS 6.89, a learned LSTM with quality attention 4.68. The authors conclude that supervised models win when training and test conditions match and lose to unsupervised methods across datasets.

Nguyen et al. 2023 [42], pretrained EfficientPhys against POS under synthetic degradation, MAE in bpm on UCLA-rPPG: clean 0.57 against 1.46, Gaussian noise 14.54 against 4.4, face mask 13.13 against 2.92, sunglasses mask 1.29 against 1.46, blur 0.53 against 1.48.

RePSS challenges (2020, 2021, 2024): not opened, see section 10.

### 2.5 Where POS wins and where it loses

| Situation | Verdict | Evidence |
|---|---|---|
| Still subject, good light, uncompressed video, mean heart rate | POS is within about 0.4 to 4 bpm and equal to the best networks in some pipelines | PURE 0.40 [8], 3.67 [1]. CHILL 1.1 [32] |
| Neural model trained on one small dataset, tested on another | POS usually wins or ties, except against the 2024 generation on PURE and UBFC-rPPG | [1][8][15] |
| Multi-source training, unseen target | POS first on PURE, middle of the field on UBFC-rPPG and MMPD | [15] |
| Talking and mental arithmetic in front of a webcam | POS and CHROM at 4.5 bpm are at least as good as first-generation networks. All methods reach 15 bpm on the speech and arithmetic parts when scored per task | [1][42] |
| Input degradations not seen in training (sensor noise, occlusion) | POS degrades more gracefully | [42] |
| Models trained on synthetic faces only (SCAMPS) | On PURE POS wins against all of them, FactorizePhys included (3.67 against 5.43). On UBFC-rPPG the result is mixed: TS-CAN 3.62, DeepPhys 3.10 and FactorizePhys 1.17 are below POS at 4.00 | [1][2] |
| Large head and camera motion | POS loses badly to large-data models: 17.79 against 4.62 bpm | [6] |
| Dark skin (Fitzpatrick 5 and 6) | POS loses to large-data models: 10.63 against 1.71 bpm. Against small-data networks the result is mixed | [6][7][19] |
| Waveform quality, inter-beat intervals, HRV | POS loses by a factor of 3 to 10 | [5][8] |
| Same-dataset training and testing | POS loses on every dataset, most visibly on MMPD (3.07 against 12.34) | [3] |
| Cost | 27 ms per frame for POS against 40 ms for EfficientPhys on a Raspberry Pi 4B. In a real pipeline face finding dominates: 31.9 of 32.9 ms per frame in [39] | [11][39] |

---

## 3. What breaks it

| Factor | Quantified effect | Source |
|---|---|---|
| Head motion | PURE-trained TS-CAN on MMPD: stationary 5.91, rotation 8.92, talking 8.32, walking 27.21 bpm. POS: 9.70, 7.50, 8.05, 17.05 | [7] |
| Head motion | Pulse SNR falls by 14.4 dB per unit of a 0 to 1 movement index on the motion test set of VitalLens | [6] |
| Head motion | Nodding hurts more than head shaking. A rhythmic-motion suppression stage cuts the error markedly under movement and by about 0.05 bpm when the subject is still | [39] |
| Talking | UBFC-Phys tasks T1, T2, T3 (rest, speech, arithmetic; the task meaning is from memory, M): POS 6.03, 15.57, 14.65 bpm. EfficientPhys 4.35, 15.32, 15.65 bpm | [42] |
| Talking | RR-interval MAE with POS: head fixed 23.9 ms, free but still 26.1 ms, speaking 53.9 ms. Correlation of LF/HF with ECG 0.976, 0.643, 0.047 (three subjects) | [29] |
| Talking and rotation | Learned model on webcam data: rest 1.37, talking 3.00, rotation 3.11 bpm | [36] |
| Facial expressions | Qualitative only: listed as a cause of non-rigid motion noise. No number found | [41][39] |
| Illumination change | Largest single factor in the VitalLens regressions: minus 22 to 26 dB of pulse SNR per unit of a 0 to 1 illuminance-variance index | [6] |
| Low light | CHILL bright against dark: only GREEN and ICA degraded significantly, POS, CHROM and the networks did not | [32] |
| Low light | RR-interval error highest at 100 lux and lowest at 500 lux and above, overexposure above 700 lux (three subjects) | [29] |
| Light type on MMPD | POS: LED-high 7.26, incandescent 8.24, LED-low 9.76, natural 10.71 bpm | [7] |
| Saturation | Bright frontal light worsened results in VIPL-HR, probably by pixel saturation | [39] |
| Screen light | "Constantly flickering illumination from a computer monitor" degrades performance severely (MoLi-PPG) | [39] |
| Screen light | Video watching in MAHNOB-HCI: early methods RMSE 13.6 to 25.9 bpm, with background-based illumination rectification and motion removal 7.62 bpm | [41] |
| Skin tone | Pulse SNR in dB for Fitzpatrick I to VI. POS: 0.05, 0.70, 1.07, 1.49, 1.76, -5.58. CHROM: -0.16, 0.38, 0.37, 1.42, 1.06, -4.34. Attention network: 2.48, 3.54, 3.04, 4.57, -0.02, -10.35 | [19] |
| Skin tone | CHROM heart-rate MAE for types I to VI: 3.42, 4.09, 4.23, 2.14, 3.23, 13.58 bpm | [19] |
| Skin tone | MMPD, POS: type 3 5.76, type 4 9.06, type 5 12.78, type 6 11.17 bpm. TS-CAN trained on PURE: 3.06, 8.94, 12.39, 15.43 | [7] |
| Skin tone | VitalLens regression: type 5 costs 2.6 dB, type 6 costs 8.0 dB of pulse SNR | [6] |
| Skin tone | Google free-living: share of videos with a valid reading 58 %, 45 %, 25 % from the lightest to the darkest group. MAPE 5.04, 5.12, 7.84 % | [18] |
| Video compression | ICA on a still subject, pulse-rate error against ECG: raw 1.78 bpm, x264 CRF 12 2.31, CRF 18 3.35, CRF 24 4.38, CRF 30 7.01, CRF 36 9.93. SNR from -7.8 dB raw to -13.3 dB at CRF 36 | [20] |
| Video compression | With random head motion: raw 1.18 bpm, CRF 1 already 4.02, CRF 12 6.85, CRF 24 8.31 | [20] |
| Video compression | H.265 on PURE: error grows by about 0.3 bpm while bitrate falls from 26 to 0.26 Mbps | [39] |
| Video compression | Networks trained at the same or a stronger compression level than the test video recover much of the loss | [21] |
| Frame rate | 120 to 30 fps and 658x492 to 329x246: little change in mean absolute error | [50] (S) |
| Frame rate | HRV: theoretical peak timing error plus or minus 16.6 ms at 30 fps, plus or minus 5 ms at 100 fps. LF and HF correlations above 0.9 at 30 fps and above, lower at 15 fps | [29] |
| Frame rate | Upsampling COHFACE from 20 to 30 fps for a network: MAE 1.17 to 1.54 bpm | [3] |
| Resolution | Networks work on 36x36 to 128x128 crops, Seq-rPPG on 8x8. Mean heart rate needs very few pixels | [8][12] |
| Distance | 35 cm against 50 cm from a C920 webcam: no effect (F(1,16) = 0.154, p = 0.70) | [26] |
| Distance | The only subject without a single valid reading in the Google laboratory study sat far from the camera | [18] |
| Distance | Commercial operating range 30 to 91 cm, lighting above 100 lux | [22] |
| Camera | A modern webcam can match an HD camera. A phone front camera was the worst in VIPL-HR | [39] |
| Auto exposure, white balance | No controlled measurement found. Public datasets and research rigs fix exposure and gain. The Google study ran with auto exposure, auto focus and auto white balance on and names exposure optimisation as future work | [18][39] |
| Glasses | Synthetic sunglasses mask: POS 9.75 to 12.38 bpm on UBFC-rPPG, unchanged on UCLA-rPPG (1.46). EfficientPhys 5.11 to 5.39 on UBFC-rPPG and 0.57 to 1.29 on UCLA-rPPG | [42] |
| Glasses | A vendor protocol asks participants to take glasses off | [53] |
| Beard, facial hair | Qualitative only: named as a source of individual differences. Removing non-skin and oblique pixels changes MAE by 0.1 to 0.2 bpm | [57][61] |
| Make-up | Qualitative only in what I could open: heavy make-up "may obstruct measurement of the PPG signal entirely". A dedicated study on foundation exists (Wang and Shan, about 2020) | [57], M |
| Elevated heart rate | Most methods worse above 90 bpm. PhysNet trained on PURE: median error shift of 13.55 bpm between low and high heart rate | [32] |
| Heart-rate range | A webcam product overestimated low and underestimated high rates. The disagreement with ECG grew with the heart rate, about 5 bpm at 70 bpm and about 17 bpm at 80 bpm (the sign convention was not clear in my reading) | [27] |
| Window length | PURE: error over 2 s windows is 7 times the whole-video error, growth is roughly exponential as the window shrinks | [39] |
| Window length | Webcam through a browser: 10 s recordings have 1.95 bpm more absolute error than 45 s and 2.69 bpm more than 100 s | [26] |
| Window length | Commercial app on still subjects: MAE 0.14 bpm at 60 s, 0.23 at 10 s, 0.45 at 4 s | [35] |
| Window length | HRV: SDNN error falls quickly from 100 to about 400 frames, then flattens | [8] |
| Window length | Frame-level scoring on spontaneous video: best 9.22 bpm | [38] |

Things to take from the table for a laptop operator. The dominant threats are talking, changing light (including the screen) and codec compression in the capture path, in that order of evidence strength. Frame rate, resolution and distance at 30 fps, 640x480 and arm's length are not limiting for the mean heart rate. Skin type VI is a hard limit for POS-class methods.

---

## 4. Evidence outside the laboratory

### 4.1 Systematic reviews and meta-analyses

| Review | Scope | Result | Mark |
|---|---|---|---|
| Bautista et al. 2023, J Clin Transl Sci [23] | Contactless PPG in clinical settings, 12 studies, 654 participants | Four studies, 148 patients, against ECG: pooled mean bias -0.13 bpm (95 % CI -1.22 to 0.96). No pooled result for respiration or SpO2. No clinical study of blood pressure | F |
| Pham et al. 2022, J Clin Monit Comput [24] | Consumer-grade contactless monitors, 26 studies, 14 in a Bland-Altman meta-analysis | Heart rate judged accurate against medical devices. Most studies small and laboratory based | S |
| Paediatric companion review 2023 (same group as [23]) | Neonates, 10 studies | Pooled bias -0.25 bpm, limits of agreement -1.83 to 1.32 | S |
| Bondarenko, Menon, Elgendi 2025, npj Digit Med [28] | Face regions, 70 studies | No pooling. Benchmarks are controlled and skewed to light skin and young adults | F |
| Nasser, Baslyman, Elferik 2026, Front Digit Health [31] | rPPG for stress and workload, 20 studies | Only 5 of 20 report any agreement with a reference sensor. Details in section 6 | F |

I found no meta-analysis that pools MAE or limits of agreement for webcam heart rate in non-clinical settings. The pooled bias near zero in [23] says nothing about the spread, and the review does not report pooled limits of agreement in the text.

### 4.2 Studies with consumer cameras in realistic settings

| Study | Setting | Method | Result |
|---|---|---|---|
| Liao et al. 2025, Google [18] | 101 people, own phones, 26 models, free living, ECG reference | Proprietary network with confidence gate, 8 s clips | Valid reading in 43.1 % of 158,471 videos. MAE 3.59 bpm per video, 4.58 per person. MAPE 6.09 %. Bias 0.64, limits of agreement -11.3 to 10.3 bpm |
| Same [18] | 103 people in the laboratory, five lighting conditions, rest and after exercise | Same | Valid reading in 77.7 % of 1,750 videos (78.4 % at rest, 62.1 % after exercise). MAE 4.09 bpm, MAPE 5.65 %, limits -12.9 to 11.5 bpm |
| Di Lernia et al. 2024 [25] | 15 people at home, own webcams, browser recording | POS | Known to the author: MAE 5.50 bpm, r 0.58, 29 % of videos excluded |
| Finotti, Di Lernia, Tsakiris 2026, Behav Res Methods [26] | 18 people, Logitech C920 through a browser platform, daylight, ECG | POS, offline in MATLAB | ICC 0.96, r 0.97, bias -1.49 bpm, limits of agreement -7.36 to 4.37 bpm. 10 s clips significantly worse than 45 s and 100 s |
| Benedetto et al. 2019, PLoS ONE [27] | 24 people at a screen, rest and Go/No-Go blocks, C920 at 720p | Noldus FaceReader rPPG | Bias 9.8 bpm, limits about -26 to +46 bpm, ICC 0.75. "Unreliable for monitoring individuals", "lack of responsiveness to changing heart rate" |
| Rodrigues and Garcia 2025, Data in Brief [33] | 26 students, 10 min each, Microsoft webcam 720p, daylight, ECG | Toolbox methods, 30 s windows | POS 7.59 bpm (MAPE 9.82 %, r 0.43), GREEN 7.57, ICA 7.61, CHROM 10.05 |
| Heusch, Anjos, Marcel 2017 [40] | COHFACE, compressed webcam video | CHROM, 2SR, Li et al. | "None of the selected algorithms is precise enough to be used in a real-world scenario" |
| Sun et al. 2023, via [31] | Online meetings | rPPG plus behaviour cues | Heart-rate MAE 5.13 bpm against contact PPG (A, through the review) |
| Talukdar et al. 2023, Cureus [54] | 90 people, 330 videos, three skin-tone groups | Vendor method | MAE 3 bpm, no trend with skin tone claimed (A, vendor affiliated) |

The pattern over these studies: with an ordinary webcam and no control over the person, a classical method gives 5 to 8 bpm MAE and limits of agreement of the order of plus or minus 10 bpm or wider. With an experimenter who watches the light and a still participant the same POS pipeline gives 1.5 bpm bias and limits of about minus 7 to plus 4 bpm.

### 4.3 Accuracy standards

| Standard | Criterion | Do camera methods meet it |
|---|---|---|
| ANSI/CTA-2065 (2018), consumer heart-rate monitors | MAPE below 10 %, as cited in [18]. The standard is based on ANSI/AAMI EC13 [18] | Yes for gated large-data systems: 5.65 to 6.09 % [18]. Yes for POS on easy sets (MAPE 3.9 to 7.3 % on UBFC-rPPG, PURE, UBFC-Phys [1]). Borderline on a daylight webcam set: POS 9.82 %, CHROM 13.12 % [33]. No on MMPD: 14.43 % [1] |
| ANSI/AAMI EC13 and IEC 60601-2-27, cardiac monitors | plus or minus 10 % or plus or minus 5 bpm, whichever is greater (M, not opened) | Only as a mean. The limits of agreement of every real-world study above exceed plus or minus 5 bpm, so a single reading is not guaranteed to comply |
| "MAPE within 5 %" | Used in [11] with a reference to ANSI and CTA | Met by PURE-trained networks on UBFC-rPPG [11] |
| FDA 510(k) practice for camera pulse rate | RMSD at most 3 bpm, the claim of the predicate and the study goal in [22] | Met by one commercial SDK at 2.5 bpm in still, seated subjects at 30 to 91 cm and more than 100 lux [22] |
| Vendor criteria | Mean RR interval within 25 ms in 90 % of measurements [53] | Vendor reports 96.7 % [53] |

The text of CTA-2065 and of the AAMI and IEC standards was not opened. The thresholds above are as quoted by [18], [11] and [22], or from memory where marked.

---

## 5. Beyond the mean heart rate

| Quantity | What the evidence says | Sources |
|---|---|---|
| HRV, time domain | Possible with a still subject, good light and a window of a minute or more. SDNN MAE 10.18 ms and RMSSD MAE 16.45 ms for the best closed model, against 50.56 and 80.09 ms for POS in the same test [5]. A POS pipeline built for beats reaches SDNN 6 to 17 ms and RMSSD 10 to 22 ms after cleaning the reference [34]. RMSSD is always worse than SDNN: r 0.59 against 0.83 [34], 0.45 against 0.90 during a Stroop task [31] | [5][34][31] |
| HRV, under realistic behaviour | Speaking destroys it: LF/HF correlation 0.047 [29]. In a driving simulator the best case SDNN MAE is 61 ms and RMSSD 81 ms [44]. On a motion set SDNN MAE is 27 ms even for the best model [5] | [29][44][5] |
| HRV, limits by design | At 30 fps a beat can be placed only within plus or minus 16.6 ms without interpolation [29]. A scoping review asks for at least 120 s windows for RMSSD and SDNN and restricts windows under 60 s to heart rate and coarse trends [31] | [29][31] |
| Respiration rate | From the pulse waveform it is weaker than from chest or head motion. MAE 1.08 breaths per minute on still subjects and 3.04 with motion [5]. An FDA-cleared SDK reached RMSD 2.3 against a goal of 2 and measures "upper body movements" rather than rPPG [22]. Research pipelines before any filtering: 3.0 to 4.9 breaths per minute across three datasets [37] | [5][22][37] |
| SpO2 | Not reliable from an RGB webcam. It needs two well separated wavelengths and calibration with induced desaturation. The clinical review found too little to pool [23]. A 2025 real-time system paper admits its validation covered only the narrow normal range [62] | [23][62] |
| Blood pressure | Not reliable. In a careful analysis the error of PPG and rPPG networks follows the distribution of the training data and grows towards less frequent values, so a low mean error is largely prediction of the population mean [45]. No clinical validation study exists in the review [23]. The 2026 FDA clearance of a product that markets blood pressure covers pulse rate and breathing rate only [22] | [45][23][22] |

Honest summary: with an ordinary webcam the mean heart rate is a measurement, SDNN over a minute of stillness is an estimate, RMSSD and LF/HF are weak, respiration is usable only at rest, SpO2 and blood pressure are not measurements.

---

## 6. Use for operator state

### 6.1 Studies with camera-based pulse

| Study | Setting and data | rPPG method | What was measured | Result |
|---|---|---|---|---|
| McDuff, Gontarek, Picard 2014, EMBC [48] | 10 people, rest against mental arithmetic, five-band camera at 3 m | ICA family | HR, HRV, breathing rate | Heart rate not significantly different. LF/HF and breathing rate higher under stress. Classifier 85 % with HRV and breathing, 60 % with heart rate alone (S, and A through [31]) |
| McDuff et al. 2016, CHI, COGCAM [47] | 10 people, computer tasks (ball control, card sorting), camera at 3 m | as above | HR, HRV, breathing | HRV change a better indicator than heart rate or breathing rate (A) |
| Bousefsaf et al. 2013 and 2014, via [31] | Webcam, mental stress and workload tasks | own | HRV, PRV | Separated stress from baseline in controlled conditions (A through review) |
| Hillege et al. 2020, HCII [43] | 16 expert train traffic controllers in a simulator, colour camera at 720p and 60 fps plus infrared camera | POS on the forehead | Workload classes from heart-rate features, leave-subjects-out | Only 9 of 16 participants usable. AUC with the colour camera 0.51 to 0.54, with infrared 0.52 to 0.64. Barely above chance |
| Benedetto et al. 2019 [27] | 24 people, rest and Go/No-Go at a screen, webcam | Commercial | Agreement with ECG | Limits about -26 to +46 bpm, no responsiveness to heart-rate change |
| UBFC-Phys dataset paper 2021, via [31] | 56 people, rest, speech, arithmetic | not read | Stress recognition from remote PRV | 85.48 % (A through review) |
| Fontes et al. 2024, Sensors [30] | UBFC-Phys | pyVHR CHROM and POS | Stress classes by 1D CNN | 95.83 % on rPPG heart rate, 83.33 % on the contact signal. Augmentation before the split, no statement of subject independence |
| Odinaev et al. 2023 [34] and via [31] | 14 people, Stroop task, 60 fps uncompressed | POS with wavelet filtering | HRV agreement | SDNN r 0.90, RMSSD 0.45, LF/HF 0.40 |
| Neskovic and Miljkovic 2026 [44] | 29 people, baseline and driving simulator, ECG | 2SR, CHROM, POS, PCA on superpixels, SNR gate on 20 s segments | Pulse rate and HRV | Best MAE 1.92 bpm, SDNN MAE 61 ms. The region is chosen with the help of the reference error, which is optimistic |
| Sun et al. 2023, via [31] | Online meetings | rPPG and behaviour | Stress classes | HR MAE 5.13 bpm against contact PPG |

No study with camera-based pulse on pilots, UAV operators, air traffic controllers or control-room staff was found. The nearest is the railway controller study [43].

A result that should make a reader suspicious appears in [30]: the camera signal classifies stress better than the contact sensor it tries to approximate. The scoping review names the mechanism: "classification models may exploit task-correlated artifacts rather than genuine cardiovascular variability" [31]. In UBFC-Phys the stress tasks are speech and arithmetic said aloud, and section 3 shows that speech alone raises the rPPG error from about 5 to about 15 bpm [42].

### 6.2 The size of the signal

| Source | Manipulation | Heart-rate change |
|---|---|---|
| Mehler et al. 2009 [46], 121 young drivers, ECG | n-back task while driving | Baseline 70.5, 0-back 73.6, 1-back 78.3, 2-back 79.4 bpm. Steps of 3.1, 4.8 and 1.1 bpm, 8.9 bpm in total |
| McDuff et al. 2014 [48] | Mental arithmetic, silent, seated | No significant heart-rate change (S) |
| Acharya et al. 2025 [32] | Light exercise before recording | Mean 76.2 at rest, 87.3 elevated |
| Hughes et al. 2019, Human Factors [49] | Meta-analysis of cardiac workload measures | Reports standardised effects, HRV more sensitive than heart rate. The bpm figure was not accessible (S) |

So the effect of mental load on heart rate is of the order of 1 to 5 bpm per load step and under 10 bpm from rest to high load, and it can be absent in quiet seated tasks.

### 6.3 Signal against error

The error figures for a webcam and POS-class methods from sections 2 to 4: MAE 1 to 4 bpm at best, 5 to 8 bpm in ordinary rooms, limits of agreement from about plus or minus 6 to plus or minus 12 bpm for a single window.

Own back-of-envelope calculation (not from a source). If the error of one window has a standard deviation s and windows are independent, the difference between two condition means, each over n windows, has a standard error of s times the square root of 2/n. To see a 3 bpm step at two standard errors:

| Limits of agreement of one window | s | Windows needed per condition |
|---|---|---|
| -7.4 to 4.4 bpm, supervised webcam recording [26] | about 3 bpm | 8 |
| plus or minus 11 to 12 bpm, gated phone readings in free living [18] | about 6 bpm | 32 |
| -26 to +46 bpm, ungated commercial webcam product [27] | about 18 bpm | about 290 |

So averaging can in principle recover a workload step of a few bpm. Three things prevent the simple picture from holding.

1. The error is not independent of the condition. Talking, facial movement and screen changes come with the high-load condition and raise the error exactly there [42][29].
2. The error is not zero-mean. Proportional bias (overestimating low and underestimating high heart rates) compresses real differences [27]. A spectral peak that locks on a motion or flicker frequency gives a stable wrong answer that averaging does not remove [44].
3. The error is not symmetric across people. Dark skin, glasses and beards lower the SNR and shift coverage [18][19].

I did not find a paper that sets the workload-induced heart-rate change against the rPPG error budget in numbers. The closest statements are the "lack of responsiveness" finding of [27], the review conclusion that only 5 of 20 stress and workload studies validate their rPPG signal at all [31], and the recommendation in [31] to abstain when too few usable segments remain. This is a real gap and a possible contribution (section 9).

---

## 7. Evaluation practice

### 7.1 Metrics in use

| Metric | Where used | Note |
|---|---|---|
| MAE, RMSE, MAPE, Pearson r of heart rate | Everywhere [1][2][3] | Usually one value per video |
| SNR of the waveform around the reference heart rate and its first harmonic | [1][2][21] | Needs the reference heart rate, so it is an evaluation metric and not a run-time quality index |
| MACC, maximum amplitude of cross-correlation with the reference waveform | [2] | Waveform fidelity |
| Bland-Altman bias and limits of agreement | Clinical and psychology papers [18][26][27], default plots in the toolbox [59] | Limits corrected for repeated measures in [18][27] |
| ICC, Passing-Bablok regression | [26][27] | Detects proportional bias |
| Frame-level cMAE, cRMSE, cR | V4V [38] | Heart rate must be right continuously |
| Inter-beat-interval based score | Second RePSS challenge, as described in [38] | Not opened directly |
| Share of readings within a tolerance | Within 1 bpm: 100 %, 99.8 %, 94.5 % at 60, 10 and 4 s [35]. Within 25 ms of mean RR interval [53] | Rare in academic papers |
| Coverage, success rate after a quality gate | 77.7 % and 43.1 % [18] | Rare. Exclusions are usually reported as a preprocessing detail: 29 % of videos [25], 7 of 16 participants [43] |
| RMSD against a fixed bound | 2.5 against 3 bpm [22] | Regulatory |
| Dummy baseline | Mean predictor [32], constant 75 bpm [39] | Rare and very informative |
| Time to first reading | Not found as a reported metric in any source opened | Gap |

Window practice: whole video [1], 30 s non-overlapping [33], 20 s [44], 16 s [39], 10 s, 8 s sliding [36][18], 4 s [35], per frame [38].

### 7.2 Known pitfalls

| Pitfall | Evidence |
|---|---|
| Whole-video heart rate hides short-term failure | Error at 2 s windows is 7 times the whole-video error on PURE [39]. Best frame-level result in a challenge 9.22 bpm [38] |
| Noisy or shifted reference | Raw reference against hand-cleaned beats differs by up to 4.33 bpm in heart rate and by up to 19 ms in RMSSD depending on the dataset, while on one benchmark the two best published methods are only 0.3 bpm apart [39]. Label offsets above 0.5 s in part of UBFC and in VIPL-HR, under 0.2 s in MMPD [8]. Synchronisation uncertainty up to 500 ms in a 2025 webcam set [33] |
| Evaluator's freedom in the reference pipeline | Filtering and peak detection of the reference are chosen by the evaluated party [39]. Undocumented harmonic removal in a published code base changed RMSE [9] |
| Same method, same dataset, different pipeline | POS on UBFC-rPPG: 2.54 [8], 3.52 [11], 4.00 [1], 9.75 bpm [42] |
| Band-pass doubles as a prior | The 0.75 to 2.5 Hz band limits answers to 45 to 150 bpm [1]. Narrow heart-rate distributions let a constant predictor score well: dummy MAE 9.7 bpm on COHFACE beats POS and CHROM there [32] |
| Compressed video | COHFACE and MAHNOB-HCI are heavily compressed and unsupervised methods fail on them [39][40]. Several 2024 papers use the compressed mini-MMPD [3][4] |
| Tuning on the test data | Parameters of published baselines "tuned directly on the test data". With a proper train and test split CHROM reached a correlation with the reference of only 0.14 on MAHNOB-HCI and 0.43 on COHFACE (studio light) [40] |
| Oracle choices inside the pipeline | Region selection by lowest error against the reference [44]. "GT" selection rows in [37] are labelled as upper bounds, which is the correct way to present them |
| Leakage between subjects | Augmentation before the split and no subject-independent protocol [30]. Most studies in the stress field do not report subject-independent evaluation [31] |
| Unequal weight of subjects | Averaging per chunk favours subjects with more data. Per-individual averaging is used in [5] and [18] |
| Silent exclusions | 29 % of videos [25], 44 % of participants [43], 22 to 57 % of clips [18] |
| Training and test conditions too close | All benchmark datasets are indoor, mostly young adults, mostly light skin [28]. Performance drops above 90 bpm, which the common sets hardly contain [32] |

---

## 8. Signal quality indices other than the spectral SNR

| Index | How it works | Evidence in rPPG |
|---|---|---|
| Learned quality score | A second LSTM predicts the quality of each sample and weights the heart-rate estimates | Quality scores fall from rest (0.53) to talking (0.34) to rotation (0.27) together with rising error. The weighted model is no better than plain CHROM on average (4.68 against 4.62 bpm) [36] |
| Network confidence output | The model emits a confidence with each 8 s estimate, readings below a threshold are dropped | The only large coverage-and-accuracy evidence: MAE 4.09 bpm at 77.7 % coverage in the laboratory, 3.59 to 4.58 bpm at 43.1 % in free living, coverage 58 % to 25 % by skin tone. "Videos with lower errors tended to have higher confidence scores" [18] |
| Battery of ten statistical indices (SNR, kurtosis, skewness, Hjorth parameters and others) with a learned error predictor | Predict the error of each segment, then filter or fuse | For respiration, as I read the filter-rate table, discarding 50 % of segments with the learned gate lowers MAE from 3.11 to 2.29 breaths per minute on one set and from 4.41 to 3.90 on COHFACE. The oracle gate would reach 1.05 and 1.45. The best index subset "varies across datasets and scenarios" [37] |
| Peak and template criteria | Keep beats by prominence, width, periodicity against a running frequency estimate, plausible interval range | Inside the HRV pipelines of [5], [34], [39]. A blood-pressure study keeps only cardiac cycles that match a template [S] |
| Skewness, kurtosis, entropy of the waveform | Shape statistics | Skewness was the best single index for contact PPG (Elgendi 2016, S). Entropy and kurtosis gates with a 0.8 template-correlation check appear in PPG restoration work [S] |
| Agreement between regions | Discard face regions whose signal disagrees with the global one | Face2PPG region selection [58]. Multi-region schemes summarised in [28] |
| Agreement between algorithms or models | Cluster the estimates of several extractors and trust consistent ones | Cross-dataset, plain SNR weighting and max-SNR selection were worse than the uniform mean (average MAE 10.7 against 7.4 bpm), an LLM-judged clustering reached 4.8 [15] |
| SNR threshold on fixed segments | Keep 20 s segments above an SNR level | Used in [44], with the warning (after Benezeth et al.) that periodic motion yields a high SNR at the wrong frequency |
| Quality labels in data | Per-sample signal-quality labels | iBVP dataset, listed in [59] |
| Video-level quality | Score the video before extraction | rPPG-VQA 2026, used to select training data [S] |
| Operational gates in products | Stillness, distance and light checks, "as long as the signal passes quality checks" | [22][53] |
| Recommended practice | Apply an SQI or SNR threshold before HRV extraction and abstain when the share of usable segments is too low | [31] |

What is missing. I found no published accuracy-against-coverage curve for the heart rate of a POS-class method, with any quality index, on any dataset. The evidence is one operating point of a proprietary network [18], one filter-rate table for respiration [37] and several statements that a gate "helps". The finding that SNR-based selection can be worse than no selection across datasets [15] and the high-SNR-wrong-frequency warning [44] mean that the usual spectral SNR gate should not be assumed to work.

---

## 9. Gaps and candidate research questions

Gaps that the sources above leave open:

1. Accuracy-against-coverage curves of quality gates for classical methods (section 8).
2. The signal-against-error question for workload (section 6.3): nobody reports whether a webcam pipeline reproduces the within-person change of heart rate between rest and task.
3. Behaviour typical for a computer operator: typing, mouse work, looking between screens, speaking on a radio. Datasets contain "talking" and "head rotation" but not keyboard-and-mouse work, and none of the opened sources reports error during it.
4. The browser as a measurement instrument: frame timing, dropped frames, the codec and auto-exposure path of getUserMedia. One 2024 paper doubts whether "low-quality videos recorded using pre-set JavaScript-based browser software" are sufficient [25, S for this sentence]. FacePhys addresses irregular sampling by design but its abstract gives no jitter measurement [52]. Hobby write-ups report that browser HRV was far off against ECG [S, grey literature].
5. Classical against small neural models under a real-time browser budget. The numbers exist only for Raspberry Pi and laptop CPUs in native code [2][8][11]. A browser demo of a neural model exists since late 2026 [52].
6. Time to first reading and short-window behaviour as a product metric (section 7.1).
7. Effect of webcam auto exposure and white balance: no controlled number found (section 3).

Candidate research questions for a one-week course work that runs POS-class algorithms live in a browser:

| No. | Question | What is needed | Why it is an honest contribution |
|---|---|---|---|
| RQ1 | How much accuracy does a quality gate buy and at what loss of coverage? Compare spectral SNR, spectral peak ratio or entropy, agreement between face regions and agreement between POS and CHROM as gates. Report MAE, RMSE and share of windows within 5 bpm as a function of the share of windows kept | A reference sensor with a time stamp (chest strap or finger pulse oximeter with a data export), 8 to 12 people for 10 minutes each, or as a fallback replay of UBFC-rPPG or PURE videos into the browser as a virtual camera. Windows of 10 s with 1 s stride | No such curve was found for classical methods. [15] and [44] give a reason to expect that SNR alone is not the best gate |
| RQ2 | How irregular is frame timing in a browser and does it matter? Log capture time stamps per frame under idle and loaded CPU in two browsers. Then compare heart rate and inter-beat intervals computed with resampling on real time stamps against the assumption of a uniform 30 fps. Add synthetic jitter and frame drops to a replayed video to obtain a dose-response curve | No participants for the replay part. A dataset video with reference, a virtual camera, a logging hook on the frame callback | Not reported in any opened source. Directly relevant to the stated platform |
| RQ3 | Does the pipeline reproduce the within-person heart-rate change between rest and a keyboard-and-mouse task, and how does the error change between the two? Report bias and limits of agreement per condition and the regression of the camera change on the reference change | 8 to 12 people, 5 min rest, 5 min silent task (typing or a tracking task), optionally 5 min task with speech, reference sensor | Addresses the signal-against-error gap and the missing operator behaviour. A negative result is also a result here |
| RQ4 | Under a fixed real-time budget in the browser, what do a classical method and a small neural model cost and deliver? Measure milliseconds per frame, CPU load and dropped frames for POS in JavaScript or WebAssembly against one small network run with a browser runtime, on the same replayed videos | A network with usable weights and licence (FactorizePhys at 52 K parameters or the FacePhys demo model are the natural candidates, licence terms to be checked first), a replay set | Latency figures exist only for native code. The accuracy part can be limited to one replay set to fit the week |
| RQ5 | What is the trade-off between window length, time to first reading and error for the live pipeline? MAE and share within 5 bpm for 4, 8, 10, 16 and 30 s windows, with and without the gate from RQ1 | Same recordings as RQ1 | Repeats the finding of [39] for a browser pipeline and adds the time-to-first-reading metric that the literature does not report |

RQ1 and RQ5 share one data collection and fit one week together. RQ2 needs no participants. RQ3 is the one closest to the stated application and the one with the highest risk of an inconclusive answer with ten people.

---

## 10. What was not verified

- RePSS challenges (2020, 2021, 2024): results not opened. Only the description of their metrics inside [38] was read.
- Text of ANSI/CTA-2065, ANSI/AAMI EC13 and IEC 60601-2-27: not opened. Thresholds are as cited by other papers or from memory, marked in section 4.3.
- Make-up, beards, automatic exposure and white balance: the dedicated searches could not be run. Only qualitative statements were available.
- Hughes et al. 2019 meta-analysis, McDuff et al. 2014, Blackford and Estepp 2015, Pham et al. 2022, Bae et al. 2022: search snippets or abstracts only.
- Original papers of Verkruysse, Poh, Lewandowska, de Haan, Wang (2SR), Pilz: not opened in this survey, one-line descriptions are from memory.
- DeepPhys and PhysNet original papers were opened but their numbers were not used. Their parameter counts come from later papers.
- Appendix tables of the rPPG-Toolbox paper (RMSE, Pearson) were not read. RMSE and r for the same protocol were taken from [3].
- The FactorizePhys table for the iBVP test set came through garbled and is not used.
- Independent validation of NuraLogix and Binah.ai products: none found. The figures are from a regulatory summary and from company reports.

### Flagged and not used

- Egorov et al. 2025, "Gaze into the Heart: A Multi-View Video Dataset for rPPG and Health Biomarkers Estimation", arXiv:2508.17924. Authors are from Sber AI Lab (Moscow), Samara State Medical University and ISP RAS. It contains a cross-dataset table with POS, OMIT and several networks. Following the rule on sources it is not used for any claim in this report.

---

## Sources

| No. | Source | Mark |
|---|---|---|
| 1 | Liu X., Narayanswamy G., Paruchuri A., Zhang X., Tang J., Zhang Y., Sengupta R., Patel S., Wang Y., McDuff D. rPPG-Toolbox: Deep Remote PPG Toolbox. NeurIPS 2023 Datasets and Benchmarks. https://arxiv.org/abs/2210.00716 | F (main text and Table 2, appendix not read) |
| 2 | Joshi J., Agaian S., Cho Y. FactorizePhys: Matrix Factorization for Multidimensional Attention in Remote Physiological Sensing. NeurIPS 2024. https://arxiv.org/abs/2411.01542 | F (Tables 2 and 9) |
| 3 | Zou B. et al. RhythmFormer: Extracting Patterned rPPG Signals based on Periodic Sparse Attention. arXiv:2402.12788, 2024. https://arxiv.org/abs/2402.12788 | F |
| 4 | Luo C. et al. PhysMamba: Efficient Remote Physiological Measurement with SlowFast Temporal Difference Mamba. arXiv:2409.12031, 2024. https://arxiv.org/abs/2409.12031 | F |
| 5 | Rouast P. VitalLens 2.0: High-Fidelity rPPG for Heart Rate Variability Estimation from Face Video. arXiv:2510.27028, 2025. https://arxiv.org/abs/2510.27028 | F |
| 6 | Rouast P. VitalLens: Take A Vital Selfie. arXiv:2312.06892, 2023. https://arxiv.org/abs/2312.06892 | F |
| 7 | Tang J., Chen K., Wang Y., Shi Y., Patel S., McDuff D., Liu X. MMPD: Multi-Domain Mobile Video Physiology Dataset. IEEE EMBC 2023. https://arxiv.org/abs/2302.03840 | F |
| 8 | Wang K. et al. PhysBench: A Benchmark Framework for rPPG with a New Dataset and Baseline. arXiv:2305.04161, 2023. https://arxiv.org/abs/2305.04161 | F |
| 9 | Speth J., Vance N., Flynn P., Czajka A. Non-Contrastive Unsupervised Learning of Physiological Signals from Video (SiNC). CVPR 2023. https://arxiv.org/abs/2303.07944 | F |
| 10 | Sun Z., Li X. Contrast-Phys, ECCV 2022, https://arxiv.org/abs/2208.04378 and Contrast-Phys+, IEEE TPAMI 2024, https://arxiv.org/abs/2309.06924. Code licence: https://github.com/zhaodongsun/contrast-phys | F* |
| 11 | Liu X., Hill B., Jiang Z., Patel S., McDuff D. EfficientPhys: Enabling Simple, Fast and Accurate Camera-Based Cardiac Measurement. WACV 2023. https://arxiv.org/abs/2110.04447 | F |
| 12 | Liu X., Fromm J., Patel S., McDuff D. Multi-Task Temporal Shift Attention Networks for On-Device Contactless Vitals Measurement. NeurIPS 2020. https://arxiv.org/abs/2006.03790 | F* |
| 13 | Yu Z. et al. PhysFormer: Facial Video-based Physiological Measurement with Temporal Difference Transformer. CVPR 2022. https://arxiv.org/abs/2111.12082 | F* |
| 14 | Narayanswamy G. et al. BigSmall: Efficient Multi-Task Learning for Disparate Spatial and Temporal Physiological Measurements. WACV 2024. https://arxiv.org/abs/2303.11573 | F* |
| 15 | Yang Y., Zhao B., Cao J., Ma H., Sun Y., Wang W., Yu Z. PhysAgent: A Multi-Agent Framework for Reliable Remote Heart Rate Estimation. arXiv:2608.00066, 2026. https://arxiv.org/abs/2608.00066 | F (Tables 1 to 4 and 6) |
| 16 | Cen K., Fu C.-H., Hong H. Robust and Generalizable Heart Rate Estimation via Deep Learning for Remote Photoplethysmography in Complex Scenarios. arXiv:2507.07795, 2025. https://arxiv.org/abs/2507.07795 | F (tables) |
| 17 | Li Z., Qian J., Shao H., Luo L., Yang J. PhysFlow: Frequency Decoupled with Dual-Field Rectified Flow for Remote Photoplethysmography. arXiv:2606.23226, 2026. https://arxiv.org/abs/2606.23226 | F* (efficiency table) |
| 18 | Liao S., Di Achille P., Wu J., Borac S., Wang J., Liu X. et al. (Google Research). Passive Heart Rate Monitoring During Smartphone Use in Everyday Life. arXiv:2503.03783, 2025. https://arxiv.org/abs/2503.03783 | F |
| 19 | Nowara E., McDuff D., Veeraraghavan A. A Meta-Analysis of the Impact of Skin Type and Gender on Non-contact Photoplethysmography Measurements. CVPR Workshops 2020. https://openaccess.thecvf.com/content_CVPRW_2020/html/w19/Nowara_A_Meta-Analysis_of_the_Impact_of_Skin_Tone_and_Gender_CVPRW_2020_paper.html | F |
| 20 | McDuff D., Blackford E., Estepp J. The Impact of Video Compression on Remote Cardiac Pulse Measurement Using Imaging Photoplethysmography. IEEE FG 2017. https://www.microsoft.com/en-us/research/uploads/prod/2020/11/McDuff_2017_Impact2.pdf | F |
| 21 | Nowara E., McDuff D., Veeraraghavan A. Systematic analysis of video-based pulse measurement from compressed videos. Biomedical Optics Express 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC7899506/ | F* (abstract and introduction) |
| 22 | U.S. FDA. 510(k) Summary K253650, NuraLogix Anura Mobile Core SDK, 11 June 2026. https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253650.pdf | F |
| 23 | Bautista M., Kowal M., Cave D., Downey C., Jayne D. Clinical applications of contactless photoplethysmography for monitoring in adults: a systematic review and meta-analysis. J Clin Transl Sci 2023;7:e129. https://pmc.ncbi.nlm.nih.gov/articles/PMC10260340/ | F |
| 24 | Pham C. et al. Effectiveness of consumer-grade contactless vital signs monitors: a systematic review and meta-analysis. J Clin Monit Comput 2022. https://pubmed.ncbi.nlm.nih.gov/34240262/ | S |
| 25 | Di Lernia D., Finotti G., Tsakiris M., Riva G., Naber M. Remote photoplethysmography (rPPG) in the wild: Remote heart rate imaging via online webcams. Behav Res Methods 2024;56:6904. https://doi.org/10.3758/s13428-024-02398-0 | F |
| 26 | Finotti G., Di Lernia D., Tsakiris M. Validation of web-based remote photoplethysmography for heart rate measurement using standardized online infrastructure against ECG benchmarks. Behav Res Methods 2026. https://doi.org/10.3758/s13428-026-03098-7 , https://pmc.ncbi.nlm.nih.gov/articles/PMC13407969/ | F |
| 27 | Benedetto S., Caldato C., Greenwood D., Bartoli N., Pensabene V., Actis P. Remote heart rate monitoring: Assessment of the Facereader rPPG by Noldus. PLoS ONE 2019;14:e0225592. https://pmc.ncbi.nlm.nih.gov/articles/PMC6874325/ | F |
| 28 | Bondarenko M., Menon C., Elgendi M. The role of face regions in remote photoplethysmography for contactless heart rate monitoring. npj Digital Medicine 2025;8:479. https://doi.org/10.1038/s41746-025-01814-9 | F |
| 29 | Tohma A., Nishikawa M., Hashimoto T., Yamazaki Y., Sun G. Evaluation of Remote Photoplethysmography Measurement Conditions toward Telemedicine Applications. Sensors 2021;21:8357. https://pmc.ncbi.nlm.nih.gov/articles/PMC8704576/ | F |
| 30 | Fontes L., Machado P., Vinkemeier D., Yahaya S., Bird J., Ihianle I. Enhancing Stress Detection: A Comprehensive Approach through rPPG Analysis and Deep Learning Techniques. Sensors 2024;24:1096. https://pmc.ncbi.nlm.nih.gov/articles/PMC10892284/ | F |
| 31 | Nasser A., Baslyman M., Elferik S. When is rPPG physiologically valid for stress and workload monitoring? A PRISMA-ScR scoping review. Frontiers in Digital Health 2026;8. https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1855425/full | F (supplementary table not available) |
| 32 | Acharya B., Saakyan W., Hammer B., Drimalla H. The reliability of remote photoplethysmography under low illumination and elevated heart rates. npj Digital Medicine 2025. https://www.nature.com/articles/s41746-025-02192-y | F |
| 33 | Rodrigues G., Garcia N. Evaluating remote photoplethysmography: A 10-minute video dataset in uncontrolled lighting. Data in Brief 2025;61:111888. https://pmc.ncbi.nlm.nih.gov/articles/PMC12311941/ | F |
| 34 | Odinaev I., Wong K., Chin J., Goyal R., Chan T., So R. Robust Heart Rate Variability Measurement from Facial Videos. Bioengineering 2023;10:851. https://pmc.ncbi.nlm.nih.gov/articles/PMC10376629/ | F |
| 35 | Pstras L., Okupnik T., Ponikowska B., Paleczny B. Facial video photoplethysmography for measuring average and quasi-instantaneous heart rate: a pilot validation study. Frontiers in Physiology 2025;16. https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2025.1638809/full | F (company funded) |
| 36 | Gao H., Wu X., Geng J., Lv Y. Remote Heart Rate Estimation by Signal Quality Attention Network. CVPR Workshops 2022. https://openaccess.thecvf.com/content/CVPR2022W/CVPM/papers/Gao_Remote_Heart_Rate_Estimation_by_Signal_Quality_Attention_Network_CVPRW_2022_paper.pdf | F |
| 37 | Nguyen N., Alvarez Casado C., Nguyen L., Lage Canellas M., Bordallo Lopez M. Quality-Aware Framework for Video-Derived Respiratory Signals. arXiv:2512.14093, 2025. https://arxiv.org/abs/2512.14093 | F* |
| 38 | Revanur A., Li Z., Ciftci U., Yin L., Jeni L. The First Vision For Vitals (V4V) Challenge for Non-Contact Video-Based Physiological Estimation. ICCV Workshops 2021. https://arxiv.org/abs/2109.10471 | F* |
| 39 | Gudi A., Bittner M., van Gemert J. Real-Time Webcam Heart-Rate and Variability Estimation with Clean Ground Truth for Evaluation. Applied Sciences 2020;10:8630. https://arxiv.org/abs/2012.15846 | F |
| 40 | Heusch G., Anjos A., Marcel S. A Reproducible Study on Remote Heart Rate Measurement. arXiv:1709.00962, 2017. https://arxiv.org/abs/1709.00962 | F* |
| 41 | Li X., Chen J., Zhao G., Pietikainen M. Remote Heart Rate Measurement From Face Videos Under Realistic Situations. CVPR 2014. https://openaccess.thecvf.com/content_cvpr_2014/papers/Li_Remote_Heart_Rate_2014_CVPR_paper.pdf | F* |
| 42 | Nguyen N., Nguyen L., Alvarez Casado C., Silven O., Bordallo Lopez M. Non-Contact Heart Rate Measurement from Deteriorated Videos. arXiv:2304.14789, 2023. https://arxiv.org/abs/2304.14789 | F (tables) |
| 43 | Hillege R., Lo J., Janssen C., Romeijn N. The Mental Machine: Classifying Mental Workload State from Unobtrusive Heart Rate-Measures Using Machine Learning. HCII 2020 (Adaptive Instructional Systems). https://repository.tudelft.nl/file/File_f32d1e6c-9fb7-46e5-89dd-f769fd1dac81 | F* (author list beyond the first author from memory) |
| 44 | Neskovic D., Miljkovic N. A Signal Extraction Approach for Remote Heart Rate Variability Assessment Using Proxy Measure in a Driving Simulator. arXiv:2605.24525, 2026. https://arxiv.org/abs/2605.24525 | F* (abstract and methods) |
| 45 | Schrumpf F., Frenzel P., Aust C., Osterhoff G., Fuchs M. Assessment of deep learning based blood pressure prediction from PPG and rPPG signals. CVPR Workshops 2021. https://arxiv.org/abs/2104.09313 | A |
| 46 | Mehler B., Reimer B., Coughlin J., Dusek J. Impact of Incremental Increases in Cognitive Workload on Physiological Arousal and Performance in Young Adult Drivers. Transportation Research Record 2009;2138:6. https://escholarship.org/uc/item/24v2r5n3 | F (results section and Table 2 read; author list beyond the first author from memory) |
| 47 | McDuff D., Hernandez J., Gontarek S., Picard R. COGCAM: Contact-free Measurement of Cognitive Stress During Computer Tasks with a Digital Camera. CHI 2016. https://doi.org/10.1145/2858036.2858247 , https://hdl.handle.net/1721.1/138061 | A |
| 48 | McDuff D., Gontarek S., Picard R. Remote measurement of cognitive stress via heart rate variability. IEEE EMBC 2014. https://www.media.mit.edu/publications/remote-measurement-of-cognitive-stress-via-heart-rate-variability | S |
| 49 | Hughes A., Hancock G., Marlow S., Stowers K., Salas E. Cardiac Measures of Cognitive Workload: A Meta-Analysis. Human Factors 2019;61:393. https://doi.org/10.1177/0018720819830553 | S |
| 50 | Blackford E., Estepp J. Effects of frame rate and image resolution on pulse rate measured using multiple camera imaging photoplethysmography. Proc. SPIE 9417, 2015. https://doi.org/10.1117/12.2083940 | S |
| 51 | Bae S. et al. Prospective validation of smartphone-based heart rate and respiratory rate measurement algorithms. Communications Medicine 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9053269/ (heart rate there is from the fingertip, only respiration is from face and chest video) | S |
| 52 | Tang J., Wang K., Wang Y., Liu X., Fan Y., Ji J., Shi Y., McDuff D. FacePhys: State of the Heart Learning. NeurIPS 2026. https://neurips.cc/virtual/2026/loc/paris/poster/150724 . Demo: https://github.com/KegangWangCCNU/FacePhys-Demo | A (poster abstract), F (demo README) |
| 53 | Binah.ai. HRV Accuracy Report of SDK 5.4, MED-000022 Rev 1. https://www.binah.ai/wp-content/uploads/2024/02/MED-000022-HRV-Accuracy-Report-of-SDK-5.4-Rev1.pdf | F* (company report) |
| 54 | Talukdar D., De Deus L. et al. The Evaluation of Remote Monitoring Technology Across Participants With Different Skin Tones. Cureus 2023. https://doi.org/10.7759/cureus.45075 | A |
| 55 | Haugg F., Elgendi M., Menon C. Effectiveness of Remote PPG Construction Methods: A Preliminary Analysis. Bioengineering 2022;9:485. https://doi.org/10.3390/bioengineering9100485 | A |
| 56 | Wang W., den Brinker A., Stuijk S., de Haan G. Algorithmic Principles of Remote PPG. IEEE TBME 2017. https://doi.org/10.1109/TBME.2016.2609282 | known to the author |
| 57 | McDuff D. Camera Measurement of Physiological Vital Signs. ACM Computing Surveys 2023. https://arxiv.org/abs/2111.11547 | F* (single passages) |
| 58 | Alvarez Casado C., Bordallo Lopez M. Face2PPG: An Unsupervised Pipeline for Blood Volume Pulse Extraction From Faces. IEEE JBHI 2023. https://arxiv.org/abs/2202.04101 | F* (abstract and method summary) |
| 59 | rPPG-Toolbox repository, README and LICENSE (Responsible AI Source Code License v1.1), read 7 Dec 2026. https://github.com/ubicomplab/rPPG-Toolbox . Also READMEs of https://github.com/PhysiologicAILab/FactorizePhys , https://github.com/zizheng-guo/RhythmFormer , https://github.com/KegangWangCCNU/PhysBench | F |
| 60 | ANSI/CTA-2065 (2018) Physical Activity Monitoring for Heart Rate, and ANSI/AAMI EC13:2002 Cardiac monitors, heart rate meters, and alarms | not opened, cited through [18] |
| 61 | Rohr M., Witulla P., Hoog Antink C. Skin Reflection Angle Useful for Region of Interest Selection in Camera-based Heart Rate Estimation? Computing in Cardiology (year not checked) | F* (text copy found in the shared scratchpad) |
| 62 | Design, Implementation and Evaluation of a Real-Time Remote Photoplethysmography (rPPG) Acquisition System for Non-Invasive Vital Sign Monitoring. arXiv:2508.18787, 2025. https://arxiv.org/abs/2508.18787 (authors not noted) | S |
