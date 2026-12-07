# Survey: do the channels follow load, how input dynamics are fused, open datasets, software alternatives

Date of survey: 7 Dec 2026. Scope: face from a webcam, camera pulse (rPPG), keyboard and mouse dynamics, for a browser-based monitor of a UAV operator's state.

## 0. How to read this file, and its limits

Read marks on every source: F = full text or page opened, A = abstract or bibliographic record only, S = search snippet only, M = memory, unchecked.

Source labels: P = Parts 1 and 2 (list in section 5.1), D = datasets (5.2), S = software (5.3).

Limits that matter:

1. Parts 1 and 2 were built from known primary pages, DOIs and PubMed records. No keyword search was made for 2023 to 2026 papers there, so the coverage of very recent work there is thin and several classic items are marked A or M.
2. Several publishers refused automated access (ScienceDirect, MDPI, IEEE Xplore, SAGE, Springer, Wiley, OpenReview, PMC in part). For those papers only the abstract or memory is available. In particular the numeric d values of Hughes et al. 2019 sit in the paywalled full text and were not obtained. They are not invented here.
3. No dataset was downloaded and no access form was submitted. For SWELL-KW only the public file listing (metadata) was read.
4. In the source list of section 5.1 the read mark describes how the findings were obtained. Bibliographic details (full author lists, volume, pages) were partly completed from memory and should be checked against the DOI before they go into a reference list.
5. Parts 3 and 4 were collected separately under the same rules; their tables keep their own read marks.
6. Sources in Russian were not used. One dataset of Russian origin is named in section 3.6 and was neither opened nor used.

## Part 1. Does each channel respond to mental load?

### 1.1 Reviews and meta-analyses (what they allow one to say)

| Review | Corpus | What it gives | Mark |
|---|---|---|---|
| Hughes, Hancock, Marlow, Stowers, Salas 2019, Human Factors 61(3):393-414 [P1] | Meta-analysis of cardiac measures under task-load manipulations (Morris and DeShon procedure, sample-weighted Cohen's d) | Several cardiac metrics respond to workload; HRV measures are sensitive to task load, event rate and task duration. The d values are in the full text only and were not obtained | A |
| Tao et al. 2019, IJERPH 16(15):2716 [P2] | 91 studies, 78 physiological measures; domains: aviation 35, driving 11, nuclear 6, domain-free lab 24, unspecified 15 | Counts of significant against non-significant reports per measure (table below) | F (first 200k characters of the full-text XML) |
| Charles and Nixon 2019, Applied Ergonomics 74:221-232 [P3] | 58 journal articles; ECG, respiration, skin, blood pressure, ocular | "No single measure that clearly discriminates mental workload"; measures separate task type and task load, in some cases difficulty; they differ in sensitivity to sudden against gradual load changes; advice to triangulate | A |
| Ayres, Lee, Paas, van Merriënboer 2021, Frontiers in Psychology 12:702538 [P4] | 33 within-subject experiments 2016 to 2020 with varied task complexity | Share of "collections" with at least one significant difference (table below); subjective ratings are still the most sensitive | F |
| Diarra, Theurel, Paty 2025, Frontiers in Neuroergonomics [P5] | 35 real-world studies | Direction per study; "no perfect measure", "studies converge on the necessity of a multimodal approach"; no pooled effect sizes | F (first half) |
| Debie et al. 2021, IEEE Trans. Cybernetics 51(3):1542-1555 [P6] | Review of multimodal fusion for workload | Single sensors work in controlled conditions; fusion is argued for mainly on robustness (corrupted, interrupted or delayed data) and real-world performance is called suboptimal. No pooled gain figure in the abstract | A |
| Abe 2023, Sleep Advances 4(1):zpad006 [P7] | Narrative review of PERCLOS | PERCLOS rises with sleep deprivation, sleep restriction and night time; it was not affected in moderate drowsiness, in older adults and in aviation-related tasks; no single index is optimal | A |

Counts from Tao et al. 2019 [P2] (reports, not studies):

| Measure | Reports | Significant | Share | Direction with higher load |
|---|---|---|---|---|
| Heart rate | 36 | 25 | 69 % (text says 67 %) | up |
| Inter-beat interval | 19 | 13 | 68 % | down |
| SDNN | 10 | 9 | 90 % | down |
| RMSSD | 9 | 7 | 78 % | down in the primary studies named in [P5]; the wording in [P2] is ambiguous |
| pNN50 | 11 | 7 | 64 % | down |
| HF power | 18 | 12 | 67 % | down |
| LF/HF | 16 | 12 | 75 % | up |
| Blink rate | 17 | 12 | 71 % | down under high visual load |
| Blink duration | 12 | 7 | 58 % | down |
| Pupil diameter | 14 | 11 | 79 % | up |
| Fixation duration | 11 | 8 | 73 % | down |
| All eye measures | 89 | 60 | 67 % | mixed |

PERCLOS and eye closure do not appear in the Tao table at all: they are fatigue measures, not workload measures.

Counts from Ayres et al. 2021 [P4] ("collections" with at least one significant difference between complexity levels):

| Measure | Collections | Significant | Agreed with performance |
|---|---|---|---|
| Subjective ratings | 32 | 30 (94 %) | 25 (78 %) |
| Eye measures, all | 23 | 20 (87 %) | 18 (78 %) |
| Blink rate | 6 | 6 (100 %) | 5 (83 %) |
| Pupil diameter | 11 | 8 (73 %) | 7 (64 %) |
| Heart and respiration, all | 22 | 15 (68 %) | 14 (64 %) |
| Heart rate | 7 | 6 (86 %) | 5 (71 %) |
| HRV | 8 | 4 (50 %) | 4 (50 %) |
| Skin (GSR) | 13 | 11 (85 %) | 8 (62 %) |
| Brain (EEG and others) | 34 | 23 (68 %) | 11 (32 %) |

### 1.2 Table per signal: direction, size, strength of evidence

| Signal | Direction under higher load | Size found in sources opened | Strength | Sources |
|---|---|---|---|---|
| Heart rate (contact) | Up with task load in most studies | About two thirds of reports significant [P2]; 6 of 7 collections [P4]. Simulated pilot-UAV teaming, N = 14: significant rise low to high load, values normalised to rest, no bpm given [P8]. N-back under threat: HR up with n level [P9]. Counter-examples: 1 h task switching, N = 19: 82 (9) bpm at rest against 79 to 81 bpm in the task, so no rise [P10]; web question answering in 5 to 17 s trials, N = 29: HR not significant for time pressure (p = 0.141) or difficulty (p = 0.558) [P11]; camera measurement at rest against cognitive stress, N = 10: HR not different [P12] | Moderate. Direction is consistent, size is small. A verified bpm contrast for MATB was not found in the opened sources; from memory lab contrasts are of the order of a few bpm (roughly 2 to 8), mark M | P1 A, P2 F, P4 F, P8 F, P9 A, P10 F, P11 F, P12 A |
| HRV time domain (SDNN, RMSSD, pNN50) | Down | SDNN significant in 9 of 10 reports [P2]; task switching: RMSSD 20 (9) to 14 (6) ms, about minus 30 %, SDNN-like index 57 to 39 ms, about minus 32 %, largest in the first 10 min and partly recovering by 55 min [P10]; pilot-UAV: SDNN down, p < 0.05 [P8]; but HRV only 4 of 8 in [P4] and not significant in short trials [P11] | Moderate for rest against task and for minutes-long blocks; weak for seconds-long windows. Confounded by respiration and speech [P13] | P2, P4, P8, P10, P11, P13 A |
| HRV frequency domain | HF down, LF/HF up | HF 12 of 18, LF/HF 12 of 16 reports [P2]; HF 186 to 98 ms² in [P10], LF/HF not significant there; camera-based normalised LF and breathing rate higher under cognitive stress, N = 10, person-independent accuracy 85 % [P12] | Moderate to weak; needs windows of minutes and clean beats, which is the hard case for rPPG | P2, P10, P12 |
| Camera pulse (rPPG) as carrier of the above | Same physiology, larger error | FaceReader rPPG against ECG, 24 subjects: bias 9.8 bpm, limits of agreement minus 26 to plus 46 bpm, ICC 0.75, agreement called poor [S53]. So webcam error can exceed the expected load effect of a few bpm | Weak for absolute bpm differences between load levels; better used as within-person trend with a signal-quality gate | S53 F, P12 A |
| Blink rate | Down with visual load; up with time on task, fatigue and (in some tasks) memory load | 12 of 17 reports [P2]; 6 of 6 collections [P4]; flight simulator, N = 12: blink interval longer and blink duration shorter with more visual information, while a harder memory task shortened the blink interval [P13]; web QA: blink count down under time pressure and up with difficulty, both p < 0.02 [P11]; vigilance, N = 19: blink frequency and duration up with time on task as performance fell [P14]; blink latency not significant in [P8] | Good, the most consistent of the cheap measures, but the sign depends on the task (visual against memory against fatigue), so it must be interpreted per task | P2, P4, P8, P11, P13 A, P14 A |
| Blink duration | Down with visual load; up with fatigue | 7 of 12 reports [P2]; [P13], [P14] | Moderate; needs frame rate of 30 fps or more to resolve 100 to 400 ms blinks | P2, P13, P14 |
| PERCLOS, eye closure | No evidence of response to workload; up with drowsiness | Rises with sleep deprivation; not affected in moderate drowsiness, older adults and aviation-related tasks [P7]; under 14 to 28 h awake with a UAV landing task, N = 10, approximate entropy of eye metrics followed performance loss more closely than PERCLOS [P15] | Good as a late drowsiness marker, absent as a load marker. In a 20 to 40 min session with a rested student it will mostly stay flat | P7 A, P15 A |
| Yawning | Up with drowsiness, rare events | No quantitative review was opened. From memory: a few events per hour at most, so a counter, not a continuous indicator | Weak (M) | M |
| Head movement and posture | Leaning and less movement with effort; nods with drowsiness | In SWELL posture features were reported as the most informative modality for stress against neutral (M, [P17]); Kapoor and Picard 2005, as cited in [P16]: posture gave the best unimodal accuracy (80 %) for interest in a learning task. Webcam gives only face size (distance) and head pose, not full posture | Weak to moderate; few studies; office tasks, not control tasks | P16 F (secondary), P17 M |
| Facial expressions and action units | Basic-emotion output hardly moves; brow lowering (AU4), lid tightening (AU7), upper lip raiser, cheek raiser are the plausible effort cues | SWELL, N = 25: with higher mental effort "moderate correlations" with looking more disgusted and sad and with LidTightener, UpperLipRaiser, BrowLowerer, CheekRaiser (exploratory) [P16]; MOCAS, N = 21, 3 classes (chance 33 %): AU features 43.0 % within trials and 26.9 % leave-one-subject-out, eye aspect ratio 44.0 % and 22.3 % [P18]; FaceReader 7 against human FACS coding: 80 % of posed emotions correct, mean AU F1 0.63 [S54]; Dinges et al. 2005, as cited in [P16]: high and low stressor conditions separated by mouth and eyebrow activity | Weak. Person-specific and not transferable across people; the classifier label "valence" is not a load measure | P16 F, P18 F, S54 F |
| Keyboard, new beyond the known list | Counts of activity rise with time pressure; timing features unstable | SWELL: time pressure gave significantly more keystrokes than neutral; interruptions gave more application changes and left clicks [P16]. Hernandez 2014, N = 24: typing pressure higher under stress in more than 79 % of people, but no significant difference in number of characters, task duration or typing speed [P19]. Field, 36 employees, 8 weeks: generic models ρ = 0.078 to 0.096 against self-reported stress, personalised 0.188 to 0.296 [P20] | Weak for generic models, usable only per person | P16 F, P19 F, P20 A |
| Mouse, new beyond the known list | More path, more direction reversals with difficulty; fewer hovers under time pressure | Web QA, N = 29, mixed models: time pressure lowered hovers and hover time (p < 0.001) and raised total distance (p = 0.002); difficulty raised y-flips (p = 0.001), hovers, hover time and distance [P11]. Capacitive mouse contact rose under stress in 75 % of people [P19] | Weak to moderate, task-bound; in a control task the mouse is also the performance channel | P11 F, P19 F |
| Task performance | Down with load | N-back: performance degraded with n level [P9]; pilots: HR and HRV separated sub-standard from good approaches [P21]; COG-BCI validated at subjective, behavioural and physiological level [P22]; [P4]: subjective ratings matched performance in 78 % of collections | Strong; the reference against which the other channels should be compared | P4 F, P9 A, P21 A, P22 A |

Reading of the table for this course work. The strongest and cheapest signals for load are task performance, blink rate and, for blocks of minutes, HRV in the time domain and heart rate. PERCLOS, yawns and nods are fatigue signals and should not be expected to follow load in a short session. The emotion label of an expression model has almost no evidence as a load indicator.

### 1.3 Fusion against the best single channel

| Study | N, task | Channels | Best single | Fusion | Gain | Mark |
|---|---|---|---|---|---|---|
| Singh, Chanel, Roy 2021, Front. Hum. Neurosci. [P8] | 14, simulated flight with 3 UAVs, low against high | EEG, ECG, eye tracking | ECG 73.7 % (within subject) | EEG + ECG 74.8 %; all three 74.6 % | About 1 point. With time-separated test sets everything fell to 54 to 60 % and ECG alone was best (59.7 %) | F |
| Bhatti et al. 2024, CLARE [P23] | 24, MATB-II, load self-reported every 10 s | ECG, EDA, EEG, gaze | ECG 78.5 % (10-fold); EEG 67.8 % (leave-one-subject-out) | All four 85.6 % and 72.7 % | Plus 7 and plus 5 points of accuracy | F |
| Jo et al. 2024, MOCAS [P18] | 21, CCTV monitoring, 3 classes | EEG, BVP, HR, IBI, GSR, face AUs, eye aspect ratio | EEG band power 69.8 % within trials, 37.6 % across subjects | 72.3 % and 46.1 % | Plus 2.5 and plus 8.6 points; face AUs alone at chance across subjects | F |
| Albuquerque et al. 2020, WAUC [P24] | 48, MATB-II low against high | EEG, ECG, breathing, GSR, BVP, temperature | Mixed subjects AUC: breathing 0.913, ECG 0.778, EEG 0.774 | 0.993 mixed; 0.561 leave-one-subject-out | Large within mixed splits, none across subjects (0.50 to 0.56) | F |
| Shayesteh et al. 2023, as reported in [P5] | not opened | EEG, PPG, EDA | EEG 72 % | 86 % (the review also prints 78 %) | Plus 6 to 14 points | F (secondary) |
| Naegelin et al. 2023, J. Biomed. Inform. [P25] | 90, simulated group office | Mouse, keyboard, HRV | Mouse + keyboard, F1 0.625 for 3 stress levels | Adding HRV did not make it the better set; authors conclude input features may suit office stress detection better than HRV | Not positive | A |
| Naegelin et al. 2025 preprint [P20] | 36 employees, 8 weeks | Mouse, keyboard, HRV | Personalised, mouse + keyboard ρ = 0.188 | Personalised, optimised feature sets ρ = 0.296; generic 0.078 to 0.096 | Personalisation matters more than the set of channels | A |
| Liu et al. 2026 preprint [P11] | 29, web question answering, 4 classes (chance 25 %) | Mouse, eye, ECG, EDA in one feature vector | not reported per channel | 46 to 48 % accuracy, macro F1 0.31 to 0.32 across subjects | Not measurable | F |
| Koldijk, Neerincx, Kraaij 2018, IEEE TAFFC [P17] | 25, SWELL | Computer logs, FaceReader, posture, physiology | Posture | About 90 % stress against neutral with all modalities | Small over posture alone | M |

What this says. Fusion usually helps by a few points (2 to 8) when the channels are physiological and of comparable quality, and helps little when one channel dominates. The dominant channels are ECG and EEG; face AUs and input dynamics are the weakest in every study that reports them separately. Results obtained with mixed-subject splits do not survive leave-one-subject-out or time-separated testing: there accuracy falls to near chance (WAUC, MOCAS, Singh). For the course work the honest expectation is therefore: within one person a fused indicator can follow the load level; a generic model across people cannot be claimed from a week of data.

### 1.4 The exact combination: camera face + camera pulse + keyboard and mouse

No peer-reviewed study that fuses exactly these three channels was found, and the software search found no open project of any maturity that does (only hobby repositories with 0 to 3 stars) [S50, S51]. Nearest neighbours:

| Work | Face from camera | Pulse | Keyboard and mouse | Note |
|---|---|---|---|---|
| SWELL-KW, Koldijk et al. 2014, 2018 [P16, P17] | FaceReader features | contact ECG | uLog counts | plus Kinect posture; the reference design |
| SENSE-42, Zhang et al. 2025 [D4 to D8] | raw webcam video | contact ECG | per-frame mouse and keyboard status | dataset only; no fusion paper was read |
| MOCAS [P18] | AUs, eye aspect ratio | wrist BVP | mouse recorded, not used | no keyboard |
| Naegelin et al. 2023, 2025 [P25, P20] | none | HRV | yes | office stress |
| Liu et al. 2026 [P11] | none (eye tracker) | ECG | mouse | web tasks |
| McDuff et al. 2014 [P12]; COGCAM 2016 (M) | none | camera rPPG | none | camera pulse under cognitive stress |
| Giannakakis et al. 2017, Biomed. Signal Process. Control (M) | eye, mouth, head motion cues | camera-based heart activity | none | face + camera pulse for stress, no input channel |
| edBB 2019 [D14] | webcam | smartwatch | yes | e-learning, no load labels |

So the combination is an unoccupied low-cost niche, and its weakest link in the literature is cross-person validity, not the idea of fusion.

## Part 2. How keyboard and mouse dynamics are added

### 2.1 Recipes in the literature

| Study | Features | Window | Per-user normalisation | Model | No-input windows | Fusion with other channels | Mark |
|---|---|---|---|---|---|---|---|
| SWELL-KW, Koldijk et al. 2014 [P16] | 12 counts per minute. Mouse: MouseActivity (all mouse events), LeftClicks, MouseWheel. Keyboard: KeyStrokes, ShortcutKeys, DirectionKeys, Characters, CharactersRatio (characters / keystrokes), ErrorKeys (Backspace, Delete, Ctrl+Z), ErrorKeyRatio (error keys / (characters + spaces)). Applications: AppChanges, TabfocusChange | 1 min, all channels aggregated to the same minute | not in the dataset paper | not in the dataset paper | Counts are simply zero | Early fusion: one vector per minute with 40 face, 88 posture, 3 physiology features. HR quality rule: minutes with an R-R gap above 1.2 s or below 0.5 s are excluded | F |
| Koldijk et al. 2018 [P17] | same feature set | 1 min | subgroup and personal models help (the known 95 % against 42.5 %) | SVM best for stress against neutral; tree and regression models for mental effort | n/a | Early fusion; posture strongest, face useful for mental effort | M |
| Naegelin et al. 2023 [P25] | mouse, keyboard and HRV feature sets (lists in the full text, not opened) | not in the abstract | not in the abstract | SVM, random forest, gradient boosting; 10-fold CV; SHAP | not in the abstract | Feature-level combinations of sets; mouse + keyboard best (F1 0.625) | A |
| Naegelin et al. 2025 [P20] | mouse movement, keystroke dynamics, HRV, also as feature time series | working hours, 8 weeks | separate model per participant, blocked CV | Elastic Net, random forest, XGBoost, RNN | not stated | Feature level; personalised ρ 0.19 to 0.30, generic about 0.1 | A |
| Liu et al. 2026 [P11] | Mouse per question: y-flips (vertical direction reversals), hovers (stationary longer than 500 ms, excluding initial latency), total hover time, total distance; trajectories time-normalised with the mousetrap package | one trial, 5 to 17 s | z-score per subject for every feature | SVM, k-NN, random forest; 10-fold and leave-one-subject-out with nested grid search | not addressed | Early fusion in one vector with eye, ECG, EDA | F |
| Hernandez et al. 2014 [P19] | Maximum pressure per keystroke (0 to 254, 50 Hz) from a pressure-sensitive keyboard; mean of a 13 x 15 capacitive grid of a touch mouse (120 Hz) | whole task (3 to 5 min); resampling showed about 30 % of the data (about 1 min of typing, a few seconds of mouse) is enough for most people | within-subject comparison of distributions | Wilcoxon rank-sum per person | n/a | none; EDA wristband only as a check, with no significant difference | F |
| Pepa et al. 2021, IEEE Trans. Consumer Electronics 67(1) [P26] | keyboard and mouse dynamics collected in the wild by a logging app | not verified | not verified | from memory: 62 users, three stress levels, about 76 % for keyboard and 63 % for mouse | not verified | keyboard and mouse modelled separately | M |
| Androutsou et al. 2023, Electronics 12(11):2528 [P27] | office set-up joining input behaviour with a physiological sensor | not verified | not verified | not verified | not verified | publisher page returned 403; no details can be given | M |
| Sağbaş et al. 2020, J. Med. Syst. 44:68 [P28] | not keystroke timing: 112 features from accelerometer and gyroscope while typing on a smartphone | 5, 10, 15 s | not stated | C4.5 74.26 %, Bayesian network 67.86 %, kNN 87.56 % (46 people, stress against calm) | n/a | none | A |
| Carneiro et al. 2012, Expert Syst. Appl. 39(18) [P29] | touch intensity, touch duration, acceleration, amount of movement, accuracy on touch devices | not verified | per-user comparison with own baseline | non-parametric tests, decision tree | not verified | several behavioural sensors, feature level | M |
| Wampfler et al. 2022, CHI [P30] | smartphone touch heat maps and typing features with phone sensors, in the wild | typing sessions | not verified | deep network on 2-D heat maps | not verified | early fusion | M |
| Freihaut and Göritz 2021 data [D15] | keyboard typing, lab and online | per task | n/a | n/a | n/a | open data, 9.3 MB, AGPL-3.0 | F (record) |

What the recipes have in common:

1. Counts and rates per fixed window (SWELL: 1 min) are the only features that are robust to sparse input. Timing statistics (dwell, flight, pause distribution) need enough events and are the first to fail in a control task with little typing.
2. Per-user normalisation is the single most important step: z-score per person [P11], personal models [P20, P17], or a within-person comparison against an own calm baseline [P19, P29]. Generic models are near chance in the field [P20].
3. Fusion with physiology is almost always early (one feature vector per window). Late fusion and explicit quality weighting are argued for in the fusion review [P6] on robustness grounds but are rarely implemented in the input-dynamics papers.
4. None of the papers opened states a minimum number of events per window or a rule for windows without input. This is a real gap, so any rule in the course work is a design decision of the author, not a literature value. A defensible rule: keep count features (zero is information, and an "idle fraction" is itself a feature), mark timing features as missing below a chosen event count, and let the fusion drop or down-weight the channel when it is missing.

### 2.2 Continuous-task input measures from aviation and driving human factors

| Measure | Definition | Evidence | Mark |
|---|---|---|---|
| Control input activity | Number or rate of control movements, standard deviation of control deflection, input power | Classic pilot workload indicator (for example Casali and Wierwille 1983 and later flight simulator studies); in MODALSIM94 flight control variables are logged with 0-, 1-, 2-back load [D47] | M, D47 F |
| Reversal rate | Count per minute of direction reversals of the control larger than a gap threshold (steering wheel: Markkula and Engström 2006) | Rises with visual and cognitive secondary load in driving; the mouse analogue is "y-flips", which rose with difficulty in [P11] | M, P11 F |
| Steering or control entropy | Entropy of the prediction error of the control signal from its own recent past (Nakayama et al. 1999; Boer 2000) | Rises with secondary task load; needs a continuous control signal at a fixed sample rate | M |
| Tracking error | RMS deviation in a compensatory tracking task | The MATB tracking sub-task logs it; it is performance, not input dynamics | S1 F |
| Eye-metric entropy | Approximate entropy | Followed fatigue-related performance loss better than PERCLOS in a UAV task set [P15] | A |

For a ground control station page with a pointer-driven tracking or waypoint task these are the most natural "input" features: pointer speed, path length, reversal rate and control entropy are all computable from pointer coordinates sampled at a fixed rate.

### 2.3 What a browser can compute

| Feature | Browser, key and pointer events only | Needs native hooks or special hardware |
|---|---|---|
| Keystroke count, rate, bursts, pauses, idle fraction | Yes (keydown and keyup timestamps from performance.now) | |
| Dwell time, flight time, digraph latency | Yes, within the focused page | System-wide capture across applications |
| Key classes: characters, error keys (Backspace, Delete), shortcuts, arrows (the SWELL set) | Yes (key and code fields; store only the class for privacy) | |
| Error-key ratio, characters ratio | Yes | |
| Typing pressure [P19] | No | Pressure-sensitive keyboard |
| Pointer path length, speed, acceleration, jerk, pauses, hovers, direction reversals, click count, click duration, wheel events | Yes (pointermove with getCoalescedEvents for sub-frame samples; a secure context is required and support is not universal [P31]) | |
| Fitts-type measures (time to target, overshoot) | Yes, if the page knows the targets | |
| Mouse grip or contact area [P19] | No (PointerEvent.pressure is fixed at 0.5 with a button pressed and 0 otherwise for a mouse [P32]) | Capacitive mouse |
| Application changes, window switches (SWELL AppChanges) | Only blur, focus and visibility changes of the own tab | OS-level logger such as uLog |
| Input outside the page (other windows, other tabs) | No | OS-level hooks |
| Control entropy, reversal rate | Yes, from resampled pointer coordinates | |

Practical consequences: the full SWELL keyboard and mouse set except AppChanges is reproducible in a browser; the two features with the clearest effect in Hernandez 2014 are not; and all features exist only while the task page has focus, which is acceptable when the task page is the ground control station.

## Part 3. Open datasets for testing a fusion offline

Abbreviations: RAW = raw face video distributed; FEAT = only extracted facial features; KB/M = keyboard and mouse logs; n/s = not stated on the pages opened.

### 3.1 All three channels, or two of them including keyboard and mouse

| Dataset, year, origin | N; tasks | Face video | Contact pulse | KB/M | Labels | Access today | Size, licence | Src |
|---|---|---|---|---|---|---|---|---|
| SWELL-KW, 2014, Radboud Univ. and TNO, Netherlands | 25; about 3 h of office work in 3 conditions (neutral, time pressure, e-mail interruptions) plus relax | FEAT only: FaceReader logs (head orientation 3, facial movements 10, AUs 19, emotions 8), per frame and per minute. No video in the deposit | Raw Mobi ECG and skin conductance (75 .S00 files, raw and filtered) plus HR and RMSSD per minute | Yes: 76 raw uLog XML files plus per-minute features | Condition; NASA-TLX, RSME, SAM, perceived stress per block | Direct download, all 919 files public, no access request (a guestbook prompt may appear). DANS Data Station SSH, https://doi.org/10.17026/dans-x55-69zp, version 4.1 of 4 Jun 2025 | 22.6 GB listed; the whole set zipped is 7.5 GB; raw physiology 12.1 GB, FaceReader 1.0 GB, uLog 0.4 GB. CC BY-NC-SA 4.0 | D1, D2, P16 |
| SENSE-42 (HCI-SENSE-42), 2025, Queen Mary Univ. of London, UK | 42; one 2 h session in a simulated desktop OS (file management, typing, browsing, app switching) | RAW webcam video for consenting participants (41 per a snippet); resolution and fps n/s | 3-lead ECG; respiration; 32-channel EEG | Yes: per-frame mouse and keyboard status in PsychoPy logs, synchronised to a 144 Hz monitor | Every 5 min: KSS, NASA-TLX items, attentiveness; ESS and PSQI traits | Restricted. Request through a Zenodo account with institutional e-mail or verifiable identity; 13 conditions accepted on submission; no signature step stated; review time n/s; access lasts 1 year. https://zenodo.org/records/20328099 | n/s. Zenodo label CC BY 4.0, limited in practice by the access conditions | D4 to D8 |
| MOCAS, 2022 (TAFFC 2024), Purdue Univ., USA | 21; simulated CCTV monitoring, 9 conditions | RAW in the ROSbag2 set (some faces blurred); FEAT in the pre-processed set (AUs, eye aspect ratio, expressions) | Empatica E4 BVP, HR, IBI; EDA; EEG | Mouse position and clicks only, plus screen recording; no keyboard | NASA-TLX, ISA, SAM, task score | Signed EULA e-mailed to the lab, then Zenodo request; raw data by a separate Purdue Box invitation. https://zenodo.org/records/7023242 | Raw 722.4 GB; pre-processed 51.9 GB CSV or 32.8 GB pickle. CC BY 4.0 label | D9, D10 |
| Naegelin et al., 2023, ETH Zurich, Switzerland | 90; simulated group office | none | HRV | Yes | Stress condition, self-reports | Public deposit not found | n/s | D11 |
| "One does not fit all", 2025 preprint, ETH Zurich | 36 employees; 8 weeks in the field | none | cardiac, HRV | Yes | Self-reported stress | Authors state the dataset is shared openly; repository not located | n/s | D12, P20 |
| Liu et al., 2026, LMU Munich and others, Germany | 29; web question answering, difficulty x time pressure | none (eye tracker) | ECG, EDA | Mouse only | Condition and self-report | Dataset section of the paper not read | n/s | D13, P11 |
| edBB, 2019 | 20; remote-education tasks | Webcam and other cameras | Smartwatch | Yes | No workload labels | Announced; no procedure on the page | n/s | D14 |
| Freihaut and Göritz, 2021 | lab and online typing studies | none | none | Keyboard typing data | Stress | Open, https://zenodo.org/record/4445197 | 9.3 MB; AGPL-3.0 | D15 |
| EmoSurv, 2020 | 124; typing before and after emotion induction | none | none | Keystroke timing | 5 emotions, not stress | IEEE DataPort, free account; DOI 10.21227/eae6-pk42 | n/s; non-commercial research | D16 |

### 3.2 Face video plus a pulse reference, no keyboard or mouse

| Dataset, year, origin | N; tasks | Face video | Contact pulse | Labels | Access today | Size, licence | Src |
|---|---|---|---|---|---|---|---|
| UBFC-Phys, 2021, Univ. Bourgogne Franche-Comté, France | 56; rest, speech, arithmetic (TSST-inspired) | RAW, one .avi per task | Wristband BVP 64 Hz, EDA 4 Hz | Task; self-reported anxiety before and after | Open Access on IEEE DataPort with a free IEEE account; scripted download reported to fail, manual per-file download works. https://ieee-dataport.org/node/3658 | 56 per-subject zips of 12.85 to 16.98 GB, about 790 GB in total. CC BY 4.0 | D17, D18 |
| StressID, 2023, Inria, France | 65; 11 tasks (emotional clips, cognitive tasks, public speaking) | RAW RGB plus audio | ECG, EDA, respiration | Self-rated stress, relaxation, arousal, valence per task | Licence form signed by a person with a permanent academic position, sent from a professional e-mail. https://project.inria.fr/stressid | n/s; non-commercial research | D19 |
| EmpathicSchool, 2022 (Sci. Data 2025), Univ. of Louisiana at Lafayette, USA, and Tampere Univ., Finland | 30; 9 tasks (presentation, timed IQ or Stroop, rest, music, videos) | RAW 1080p 30 fps for consenting participants, plus landmarks and expression probabilities | E4 BVP, HR, IBI, EDA | Self-reported stress every 2 min; NASA-TLX for S7 to S30 | Restricted Zenodo; request form with a Data Usage Agreement; no supervisor signature mentioned. https://doi.org/10.5281/zenodo.15556502 | n/s; research use | D20, D21 |
| UL-DD, 2025, same group | 19; alert against sleepy, 40 min sessions | Facial video (3D, IR), posture video | HR, SpO2, EDA | KSS every 4 min | Restricted Zenodo; institutional e-mail and a consent sentence; no signed paperwork mentioned. https://zenodo.org/records/17978727 | n/s; research use | D22 |
| K-EmoCon, 2020, KAIST, South Korea | 16 paired debates of about 10 min | Audiovisual | E4, Polar, EEG | Emotions only | Two forms plus a Zenodo request. https://zenodo.org/records/3931963 | n/s | D23 |
| ADABase, 2022, Fraunhofer IIS, Germany | 30 public of 51; n-back and driving simulator, single and dual task | FEAT only (AUs, body landmarks) | ECG, PPG, EDA, EMG, respiration | NASA-TLX, performance | Zenodo request; permanent academic position and institutional e-mail required. https://adabase-dataset.github.io | n/s; academic EULA | D24 |
| SenseCobot, 2024, UNIMORE and Univ. of Bologna, Italy | 21; learning to program a cobot | "Facial emotions"; raw video not confirmed | ECG, BVP, EDA, EEG | NASA-TLX | Open, https://zenodo.org/record/10124005 | 2.0 GB; CC BY 4.0 | D25 |
| BESST, 2024, Brno Univ. of Technology, Czechia | 90; Reading Span and cold-water hand immersion | Video | ECG, EDA, temperature | Stress conditions | Licence from the faculty required. https://speech.fit.vutbr.cz/software/besst | n/s | D26 |
| ForDigitStress, 2023 | 40; digital job interview | Video (landmarks, eye tracking) | PPG, EDA | Continuous stress annotations | Request to authors (snippet) | n/s | D27 |
| BioVid, 2013, OVGU Magdeburg and Ulm Univ., Germany | 87 to 90; heat pain, no workload | RAW | ECG, GSR, EMG | Pain level | Agreement signed by an advisor with a permanent position | n/s | D28 |
| DROZY, 2016, Univ. of Liège, Belgium | 14; repeated PVT under sleep deprivation | NIR face video (snippet) | PSG including ECG | KSS, PVT reaction times | Licence agreement on ORBi (pages timed out). https://orbi.uliege.be/handle/2268/191620 | n/s; research only | D29 |
| MuSE, 2020, Univ. of Michigan, USA | 28; stressed against non-stressed sessions | Video excluded from the public release | n/s | Stress, emotion | Features and anonymised data only | n/s | D30 |

### 3.3 Face video only (fatigue, drowsiness, cognitive load)

| Dataset, year, origin | N; tasks | Face video | Labels | Access today | Size, licence | Src |
|---|---|---|---|---|---|---|
| UTA-RLDD, 2019, Univ. of Texas at Arlington, USA | 60; 180 self-recorded videos of about 10 min | RAW, phone or webcam | Alert, low vigilant, drowsy (KSS-based) | Direct Google Drive folder from https://sites.google.com/view/utarldd/home | 111.3 GB; no formal licence, citation rules | D31 |
| AVCAffe, 2022, Queen's Univ., Canada | 106; paired remote-work tasks over video calls | RAW 640x360 clips, face crops, audio | Self-reported cognitive load (NASA-TLX dimensions), arousal, valence | Borealis request with institutional e-mail; approval 5 to 7 days; access valid 30 days. https://github.com/pritamqu/AVCAffe | 34.7 GB plus 41.7 GB face crops | D32 |
| DMD, 2020, Vicomtech, Spain | real-car driving with a drowsiness subset | RAW RGB | Yawning, microsleep, gaze, distraction | Download form, link by e-mail; academic use. https://dmd.vicomtech.org/ | about 25 TB raw overall; CC BY-NC-ND 4.0 | D33 |
| NTHU-DDD, 2016, National Tsing Hua Univ., Taiwan | 36 (snippet) | RAW (M) | Drowsiness, yawning, nodding (M) | Not verified, server refused the connection | n/s | D34 |
| CogBeacon, 2019, Univ. of Texas at Arlington, USA | 19, 76 sessions; Wisconsin Card Sorting | FEAT only: 68 keypoints at 2 fps; Muse EEG | Fatigue self-report button, performance | Direct, GitHub | n/s; MIT | D35 |

### 3.4 Physiology-only workload and stress sets (for pulse and HRV against load)

| Dataset, year, origin | N; tasks | Pulse and other signals | Labels | Access today | Size, licence | Src |
|---|---|---|---|---|---|---|
| CLARE, 2024, Queen's Univ., Canada | 24; MATB-II, 4 x 9 min | ECG, EDA, EEG, gaze | Self-reported load every 10 s | Public on Borealis, guestbook. https://doi.org/10.5683/SP3/H0AELT | 840 MB; CC BY-NC 4.0 | D36, D37 |
| CL-Drive, 2023, same group | 21; driving simulator, 9 levels | ECG, EDA, EEG, gaze | Load every 10 s | Borealis DOI 10.5683/SP3/JJ2YZZ (record not opened) | n/s | D38 |
| WAUC, 2020, INRS, Canada | 48; MATB-II at 3 physical activity levels | ECG, BVP, EEG, GSR, respiration | NASA-TLX, Borg | http://musaelab.ca/resources/ (403 on the day of the survey) | n/s | D39 |
| COG-BCI, 2022, ISAE-SUPAERO, France | 29 x 3 sessions; MATB, N-back, PVT, Flanker | EEG, ECG | Task level, RSME, KSS | Open, https://zenodo.org/records/7413650 | 31.7 GB; CC BY 4.0 | D40 |
| Passive BCI Hackathon MATB, 2021, ISAE-SUPAERO, France | 15 x 3 sessions; MATB-II, 3 levels | EEG only | Workload level | Open, https://zenodo.org/records/5055046 | 2.7 GB; CC BY-SA 4.0 | D41 |
| MAUS, 2021, National Taiwan Univ. | 22; N-back | ECG, fingertip and wrist PPG, GSR | NASA-TLX, PSQI | IEEE DataPort open access, DOI 10.21227/q4td-yd35 | 77.7 MB; CC BY 4.0 | D42 |
| CLAS, Technical Univ. of Varna | 62; math, logic, Stroop, emotional stimuli | ECG, PPG, EDA | Task blocks | IEEE DataPort open access | 3.31 GB; CC BY 4.0 | D43 |
| CogLoad and Snake, 2020 | 23 + 23; six PC tasks, smartphone game | Wristband HR, RR, GSR | NASA-TLX | Direct archive per the paper, link not verified | n/s | D44 |
| COLET, 2022, FORTH, Greece | 47; visual search, 4 levels | none (eye tracking only) | NASA-TLX | Open, https://zenodo.org/records/7766785 | 791 MB; CC BY 4.0 | D45 |
| WESAD, 2018 | 15; baseline, stress, amusement | Chest ECG, wrist BVP, EDA, EMG | Condition, self-reports | Direct, UCI repository | n/s | D46 |
| MODALSIM94, Fraunhofer IKS and TUM, Germany | 94; flight simulator with 0-, 1-, 2-back | Pulse sensor, respiration, eye tracking, flight control variables | NASA-TLX, SART, KSS, Samn-Perelli | Open zip, https://fordatis.fraunhofer.de/handle/fordatis/502 | 1.9 GB; CC BY-NC-SA 4.0 | D47 |
| Neuro stress resilience HCI, 2026, Oklahoma State Univ., USA | 35; MATB-II with ATC communication stressor | E4 BVP, EDA, EEG, fNIRS, eye tracking, performance logs | Condition, CD-RISC | Open, https://physionet.org/content/neuro-stress-resilience-hci/1.0.0/ | 4.6 GB zip; ODbL 1.0 | D48 |
| Stress-Predict, 2022, Univ. of Galway, Ireland | 35; Stroop, TSST, hyperventilation | E4 BVP, HR | Stress against rest | Direct, GitHub | n/s | D49 |
| EmoPairCompete, 2024, DTU, Denmark | team and competitive puzzle solving | E4 signals | Frustration, emotion questionnaires | Open, https://zenodo.org/records/11151714 | 59.1 MB; CC BY 4.0 | D50 |
| AffectiveROAD, MIT Media Lab, USA | driving | n/s | n/s | Direct zip | n/s | D51 |
| MMSD, 2022 | 74 | ECG, PPG, EDA, EMG | Stress | Download route not found | n/s | D52 |

### 3.5 rPPG sets: do they contain load or stress conditions?

| Dataset, origin | Load or stress conditions | Access | Src |
|---|---|---|---|
| UBFC-Phys, France | Yes (speech, arithmetic) | see 3.2 | D17 |
| iBVP, 2024, UCL, UK | Yes: easy and difficult math tasks plus breathing and head movement; 124 sessions of 3 min; RGB and thermal with ear PPG | EULA completed by an academic supervisor; about 400 GB | D53 |
| RLAP, 2023, Central China Normal Univ., China | Partly: 58 students; learning tasks, puzzle game, reading; webcam plus oximeter BVP | Download route not found | D54 |
| UBFC-rPPG, France | A subset recorded during a time-pressured arithmetic game; no load labels | 42 videos public (snippet) | D55 |
| MMPD, 2023, Tsinghua Univ., China | No | Request must come from faculty; 370 GB or 48 GB mini | D56 |
| VIPL-HR, ICT CAS, China | No | Agreement signed by full-time staff | D57 |
| BP4D+, Binghamton Univ., USA | Emotion tasks only | Students not eligible; shipped on a hard drive | D58 |

### 3.6 Not found or not verified

No open video dataset of UAV operators or air traffic controllers was found. A 2025 paper with 19 UAV and 7 UGV subjects appeared only as a snippet with modalities unknown; Singh et al. 2021 shows no data release [D59]. MDPSD and WorkStress3D are snippet-only [D60]. An operator-fatigue set of Russian origin, OperatorEYEVP, exists (M); it was neither opened nor used.

### 3.7 Plain answers

1. Is there an open dataset on which face + pulse + input fusion can be tested? Not with raw face video under open download. SWELL-KW is the only fully open set with all three kinds of channel, but the face is FaceReader output (AUs, emotions, head orientation) and the pulse is contact ECG, so face-feature + HRV + keyboard and mouse fusion can be tested on 25 people against condition and NASA-TLX, while rPPG, blink detection and PERCLOS of the own pipeline cannot. Whether the frame-level FaceReader logs contain an eye-closure field usable for blink rate must be checked in the files. SENSE-42 is the only set found with raw webcam video, ECG and keyboard and mouse logs together (42 people, KSS and NASA-TLX every 5 min), but access is by request with unknown turnaround and unknown size.
2. Which set allows the largest part without a signature? UBFC-Phys: raw face video with synchronised BVP for 56 people in rest, speech and arithmetic. On a subset of 8 to 12 subjects (roughly 110 to 170 GB) one can test rPPG heart rate against BVP per task (MAE, correlation), face indicators per task, and rest against arithmetic classification with leave-one-subject-out for face alone, rPPG alone and fused. It has no fatigue labels and no input logs. UTA-RLDD (direct, one fold is a fraction of 111 GB) covers PERCLOS, blink and yawn indicators against drowsiness classes.
3. Obtainable in 1 to 2 days without a supervisor's signature: SWELL-KW, UBFC-Phys, UTA-RLDD, COG-BCI, Passive BCI Hackathon MATB, CLARE, COLET, MAUS, CLAS, WESAD, MODALSIM94, the PhysioNet stress-resilience set, SenseCobot, EmoPairCompete, Stress-Predict, CogBeacon, Freihaut keyboard data. Request without signature but with uncertain timing: SENSE-42, UL-DD, EmpathicSchool, K-EmoCon, DMD, AVCAffe. Signature needed: StressID, ADABase, BioVid, iBVP, MMPD, VIPL-HR, BP4D+, MOCAS (signed EULA), BESST.

A realistic offline plan for one week: (a) SWELL-KW per-minute features for three-channel fusion with leave-one-subject-out and personal models, with ECG-HRV standing in for rPPG; (b) a UBFC-Phys subset for the camera-specific part (rPPG error under task, face indicators at rest against arithmetic); (c) optionally one UTA-RLDD fold for the fatigue indicators. The own recordings then only need to show within-person tracking.

## Part 4. Software alternatives

### 4.1 Task batteries and load generators

| Tool | Licence | Platform | macOS | Logging and export | Activity | Origin | Src |
|---|---|---|---|---|---|---|---|
| OpenMATB | CeCILL 2.1 (free, GPL-compatible family) | Python 3.10+, pyglet; since v1.5 also runs in a browser through Pyodide (Chrome or Edge recommended) | Yes from source; the prebuilt installer is Windows only | Session CSV, replayable; scenario is plain text lines such as `0:00:00;sysmon;start`; LSL through pylsl; the web build downloads session files or sends them to JATOS, DataPipe or WebDAV | Release 1.5.2 on 21 Oct 2026; last commit 4 Nov 2026; 72 stars | INU Champollion, Albi, France (institution name M); Cegarra et al. 2020, Behav. Res. Methods 52:1980-1990 | S1 F, S2 A |
| NASA MATB-II | "General Public Release" in the NASA catalogue; not open source | C++, Windows XP, Vista, 7 | No | Event and performance logs, no summary file | Guide NASA/TM-2011-217164 (2011) | NASA Langley, USA. Obtained through the "Request Software" button at https://software.nasa.gov/software/LAR-17835-1; eligibility not stated; form not submitted | S3 F, S4 F |
| AF-MATB | Reports are public release; software route not found | n/s | n/s | Event log to be parsed | Miller 2010; Miller et al. 2014 | AFRL 711 HPW, USA | S5 S, S6 F |
| USAARL MATB | Not open; from the authors on request | MATLAB App Designer, standalone through MATLAB Runtime, Windows, Linux, Mac | Yes per the paper | Excel, MATLAB, CSV; LSL | Vogl et al. 2024, Front. Neuroergonomics 5 | US Army Aeromedical Research Lab | S6 F |
| ICU / matbii | GPL-3.0 | Python 3.7+ re-implementation with event API | n/s | Event stream | last commit 21 Nov 2024; 0 to 2 stars | Royal Holloway, UK (M) | S7 F |
| Browser or JavaScript MATB | none found | A GitHub repository search for MATB in JavaScript and TypeScript returned no implementation; the only working browser MATB is OpenMATB's own Pyodide build | | | | | S9 F, S1 F |
| jsPsych | MIT | JavaScript, browser | Yes | `jsPsych.data.get().csv()` or `.json()`, response time per trial | v8.4.0 on 14 Nov 2026; 1248 stars | de Leeuw 2014; Vassar College, USA (M) | S10 F, S13 F |
| jsPsych n-back | MIT | `@jspsych-contrib/plugin-spatial-nback` v1.1.0 and the ready timeline `@jspsych-timelines/spatial-nback` v0.3.0 | Yes | through jsPsych | commits Jul to Sep 2026 | community | S11 F, S12 F |
| jsPsych PVT | No PVT plugin in jspsych-contrib or jspsych-timelines. Closest: gmilab/webpvt, a 5 min PVT-B in plain HTML5 and JS, no licence file, v1.0.0 Mar 2025 | browser | Yes | not checked | 0 stars | Canada (M) | S14 F |
| PsyToolkit | Free for non-commercial education and research; no open-source licence named | Browser, server-hosted, v3.7.8 | Yes | Text and CSV or Excel download; data stored on PsyToolkit servers | Site updated 4 Dec 2026 | G. Stoet, UK; library has 2-back and PVT-B | S15 F |
| PEBL | GPL | C++ engine with PEBL scripts, more than 100 tests; WebAssembly hub with about 80 tests | No build for 2.4 on macOS; legacy 2.1 or online | per-test data files | 2.4 in Apr 2026 | S. T. Mueller, Michigan Tech, USA (M) | S16 F |
| lab.js | Apache-2.0 | Browser study builder and JS library | Yes | CSV and JSON download (M) | last commit 30 Oct 2025; 294 stars | F. Henninger, Germany (M) | S17 F |
| PsychoPy, PsychoJS, Pavlovia | PsychoPy GPL-3, PsychoJS MIT; Pavlovia hosting paid | Python desktop and JS | Yes | CSV per session | PsychoPy 2026.2.5 (Nov 2026) | Univ. of Nottingham, Open Science Tools, UK (M) | S18 F, S19 S |
| Gorilla | Closed, pay per participant | Browser SaaS | Yes | CSV | | Cauldron Science, UK (M) | S19 S |
| RESCHU | Patented, licensed through MIT TLO; unlicensed HTML copies on GitHub (2017, 2018) | Java original (M) | n/s | n/s | dormant | MIT, USA | S20 F, S22 F |
| RESCHU-SA | No code link on the lab page | | | | | Duke CPSL, USA | S21 F |
| SCOUT | No public download found | Multi-UAV supervisory testbed | | | papers 2015 to 2016 | US Naval Research Laboratory | S23 A |
| Vigilant Spirit Control Station | Through AFRL Information Transfer Agreements | Multi-UAS control station testbed | | | | AFRL 711 HPW, USA | S24 S |
| OpenAMASE | USAF Open Source Agreement v1.0 | UAV mission simulation, not a workload testbed by itself | n/s | n/s | last commit 22 Oct 2026; 92 stars | AFRL, USA | S25 F |
| QGroundControl with PX4 SITL | Apache-2.0 and GPLv3 dual (M) | Real ground control station, Qt | Yes (M) | flight logs, no operator scoring | daily builds | Dronecode community | S26 F |

### 4.2 Open-source monitoring systems and components

| Tool | Signals | Licence | Activity | Origin | Src |
|---|---|---|---|---|---|
| openpilot driver monitoring | IR driver camera model: face orientation and position, eye and blink probabilities, sunglasses, phone, sleepProb; policy thresholds in code (for example `_EYE_THRESHOLD = 0.65`, `_BLINK_THRESHOLD = 0.865`) | MIT | Release 0.11.2 on 23 Oct 2026; 64.3k stars | comma.ai, USA | S27 F |
| OpenDBM | Offline digital biomarkers from video and audio: facial activity, movement, voice | AGPL 3.0 | last commit 10 Feb 2023; 72 stars | AiCure, USA | S28 F |
| OpenFace 2.0 | Landmarks, head pose, AUs, gaze | Academic or non-profit non-commercial research only | Release 2.2.0 in 2019; last commit May 2021; 7806 stars | CMU, Cambridge, USC | S29 F |
| OpenFace 3.0 | Landmarks, AUs, gaze, emotion | Academic non-commercial research only | last commit 10 Jun 2025; 203 stars | CMU MultiComp Lab, USA | S30 F |
| py-feat | Face detection, landmarks, AUs, emotions | MIT | v2.1.5 on 8 Oct 2026; 403 stars | Cosan Lab, Dartmouth, USA (M) | S31 F |
| LibreFace (2.0) | AUs, expressions, gaze | USC research licence | last commit 19 Jun 2026; 265 stars | USC ICT, USA | S32 F |
| MediaPipe Face Landmarker | 478 3-D landmarks, 52 blendshape scores (jawOpen, eyeBlinkLeft and so on), head transform; web package `@mediapipe/tasks-vision` | Apache-2.0 | MediaPipe 1.3.0 on 3 Dec 2026; 38k stars | Google, USA | S33 F |
| Drowsiness detectors on GitHub | akshaybahadur21/Drowsiness_Detection (dlib eye aspect ratio; MIT; 544 stars); msindev/Driver-Drowsiness-Detector (186 stars; no licence file); Boubker10/SafeDriveVision (MIT; 82 stars); Tandon-A/Drowsiness-Detection-Mediapipe (MIT; 30 stars) | see left | tutorial level, no validation reported | individuals | S34 F |
| rPPG-Toolbox | Training and evaluation of supervised and unsupervised rPPG, offline, PyTorch | Responsible AI Source Code License v1.1 with use restrictions | last commit 15 Sep 2025; 1270 stars | UbiComp Lab, Univ. of Washington, USA (M) | S35 F |
| pyVHR | Classical and deep rPPG pipeline | GPL-3.0 | Release 2.0 Jan 2023; 600 stars | PHuSe Lab, Univ. of Milan, Italy (M) | S36 F |
| PhysioKit | Not rPPG: contact PPG, EDA, respiration through Arduino | MIT | last commit Jun 2024 | UCL, UK | S37 F |
| open-rppg and FacePhys-Demo | Python rPPG inference toolbox (HR, HRV, signal quality index); FacePhys-Demo is an on-device browser PWA with HR and HRV | open-rppg MIT with an extra notice; FacePhys-Demo licence unclear | both last commit 23 Nov 2026 | Kegang Wang et al., China | S38 F |
| VitalLens | HR, RR, HRV; the clients run G, POS, CHROM locally, the VitalLens model only through an API key | Clients MIT; model is a hosted API with a free plan | vitallens.js v0.6.0 on 3 Dec 2026 | Rouast Labs, Australia | S39 F |
| yarppg | Real-time webcam rPPG, Python | MIT | v1.0 Oct 2024 | S. Proell | S40 F |
| heartbeat-js and other browser rPPG | heartbeat-js (GPL-3.0, 112 stars); ubicomplab/rppg-web (no licence file, 2021); Elata SDK (MIT, WASM); thearn/webcam-pulse-detector (Python, Apache-2.0, 3236 stars) | see left | see left | Australia; USA | S41 F, S42 F |
| WebGazer.js | Webcam gaze in the browser | GPLv3 | 3.5.3 on 24 Feb 2026; updates no longer guaranteed | Brown University, USA | S43 F |
| SSI and NOVA | Real-time multimodal recording and recognition pipelines (Windows, C++); annotation and ML interface | NOVA GPL-3.0; SSI no licence file at root | commits Feb 2026 | Univ. of Augsburg, Germany (M) | S44 F |
| OpenSense | Real-time multimodal acquisition and analysis (Windows) | USC research licence | Release 3.4.0 May 2025 | USC ICT, USA | S45 F |
| Sensus, mindLAMP | Mobile sensing platforms, not webcam | Apache-2.0; AGPL-3 | 2023; 2026 | Univ. of Virginia (M); BIDMC, USA | S46 F |
| SWELL-KW set-up (reference design) | uLog computer logging, FaceReader, Kinect posture, Mobi HR, HRV and skin conductance | Dataset open; the tools are closed (Noldus) | 2014 | Radboud Univ. and TNO, Netherlands | S47 F, P16 F |
| Mousetrap | Mouse-tracking analysis (R package), used in [P11] | GPL-3.0 | 3.2.3 Jan 2024 | Kieslich and Henninger, Germany (M) | S48 F |
| ActivityWatch aw-watcher-input | Counts of key presses and mouse movement per interval, explicitly not a keylogger | ActivityWatch MPL-2.0 | last commit 17 Nov 2026; 174 stars | community | S49 F |
| Combined webcam + input projects | WellMind (Windows, facial expression + typing, 2 stars); stress-detection-ai (0 stars); Cognitive-Load-Estimator (webcam blink and gaze + scroll and keystroke, 1 star); rPPG-Focus-Monitor (browser rPPG + MediaPipe, 3 stars) | mostly none | hobby level, no validation | individuals | S50 F, S51 F |

Plain answer: no open browser-based project that joins webcam face metrics, rPPG and keyboard and mouse dynamics for stress or workload, with any adoption or validation, was found. No tool in 4.1 or 4.2 was identified as being of Russian origin (origins marked M are unverified).

Licence traps: OpenFace 2 and 3, LibreFace and OpenSense are research-only; rPPG-Toolbox carries a Responsible AI licence; WebGazer, pyVHR and heartbeat-js are GPL-3; OpenDBM is AGPL-3.

### 4.3 Closed systems and research programmes

| System or programme | Vendor, country | Signals | Users | How validation is reported | Src |
|---|---|---|---|---|---|
| FaceReader | Noldus, Netherlands (M) | Expressions, valence and arousal, AUs, gaze, head orientation, HR, HRV and breathing rate from face video | Behaviour and market researchers | Vendor: "around 99 %" on basic expressions. Independent: Skiendziel, Roesch, Schultheiss 2019, PLoS ONE: 80 % of posed emotions correct, mean AU F1 0.63. rPPG: Benedetto et al. 2019, PLoS ONE: 24 subjects, bias 9.8 bpm, limits of agreement minus 26 to plus 46 bpm, ICC 0.75 | S52 F, S53 F, S54 F |
| iMotions Lab | iMotions A/S, Denmark (M), subsidiary of Smart Eye | AFFDEX or Realeyes facial coding, webcam eye tracking, webcam respiration | Academic and commercial researchers | Respiration: vendor white paper, ICC 0.815 against a belt. AFFDEX: Kulke et al. 2020, Front. Psychol.: r = 0.76 to 0.79 with EMG on posed expressions, n = 20 | S56 F, S57 F |
| Smart Eye and Affectiva | Smart Eye AB, Sweden | IR camera: eye closure, blink, gaze, head, posture, phone use | Car makers, fleets | Regulatory compliance claims (Euro NCAP, EU GSR) and deployment counts; no papers on the page | S58 F |
| Seeing Machines Guardian and aviation line | Seeing Machines, Australia (M) | In-cab IR sensor: head position, gaze, eye closure, microsleep; aviation: eye tracking in simulators, pilot alertness, operator alertness for ATC | Truck fleets, airlines, air navigation providers | "Reduces fatigue-related events by more than 94 %" without a study on the page; field study Fitzharris et al. 2017, Traffic Inj. Prev. | S59 F and A |
| Tobii Autosense | Tobii, Sweden (M) | Driver and occupant monitoring: drowsiness, distraction | Car makers | Customer logos only | S60 F |
| Optalert | Optalert, Australia | Glasses with infrared reflectance oculography; Johns Drowsiness Scale 0 to 10, updated each minute | Mining, transport | "Commercially validated"; peer-reviewed vendor-authored paper Johns et al. 2007, Somnologie | S61 F and A |
| Cat DSS, Hexagon OAS | Caterpillar (USA), Hexagon (Sweden) | In-cab camera eye closure and head pose with a monitoring centre | Mining haul trucks | pages did not load | M |
| SmartCap / LifeBand | Australia (M) | EEG headband fatigue score | Mining, trucking | site unreachable | M |
| Fatigue Science Readi | Canada | Predictive score from schedules and optional sleep data | Mining, fleets | Customer metrics (37 % fewer camera fatigue events) | S62 F |
| Pulsar Informatics | USA (M) | Schedule-based fatigue meters, PVT | Airlines, trucking | No studies on the page; Mollicone et al. 2019, Accid. Anal. Prev. | S63 F and A |
| Predictive Safety AlertMeter | USA | 45 to 60 s individually baselined cognitive test; biomathematical model | Mining, oil and gas | Averages without method | S64 F |
| Blueskeye AI | UK | Face and voice: AUs, gaze, emotion against own baseline, on device | Automotive, health | Certifications; a "science" link | S65 F |
| Collins, Honeywell, Thales pilot state monitoring | USA, USA, France | Camera eye tracking and wearable concepts | Airlines | not verified | M |
| AFRL operator functional state and adaptive aiding | US Air Force Research Laboratory | EEG, ECG, EOG, respiration with an artificial neural network; adaptive aiding in a UAV task | UAV operators (research) | Wilson and Russell 2007, Human Factors 49(6):1005-1018: physiology-driven aiding improved performance, more with individual criteria than with group criteria; McKinley et al. 2011 (eye metrics for fatigue) | S66 A, P15 A |
| DARPA Augmented Cognition | USA | EEG, fNIRS, pupil, HRV gauges | Military operators | St. John et al. 2004, Int. J. Hum.-Comput. Interact. | S68 A |
| NRL SCOUT studies | US Naval Research Lab | Pupil, gaze, behaviour in multi-UAV supervision | UAV operators (research) | Monfort, Sibley, Coyne 2016: 78 % workload classification per 60 s (snippet) | S23 A and S |
| NASA Crew State Monitoring | NASA Langley | EEG, ECG, respiration, GSR, eye tracking | Airline pilots in training | Harrivel et al. 2017, AIAA | S69 A |
| SESAR STRESS, MINIMA; HAIKU | Deep Blue (Italy), DLR (Germany); EU funding | Neurophysiological indexes of stress, workload, vigilance; adaptive automation; HAIKU includes drone operators | Air traffic controllers, pilots | Borghini et al. 2020, Sci. Rep.; Di Flumeri et al. 2019, Front. Hum. Neurosci. (14 controllers, EEG-driven adaptive automation) | S70 F, S71 A |
| NATO HFM operator functional state; ARL; Dstl; EDA; Ukrainian work | | | | nothing verified | M |

How closed vendors validate: mostly marketing figures, regulatory compliance and customer event-reduction percentages. Where independent peer-reviewed checks exist they are sobering (FaceReader emotions 80 %, AU F1 0.63, rPPG bias 9.8 bpm; AFFDEX only on posed expressions). Military and air-traffic research validates on EEG, ECG and eye-tracker data with classifiers and adaptive aiding, not on webcam plus input dynamics.

### 4.4 Conclusions for the course work

1. Load generator: OpenMATB 1.5.2 is realistic for one student on macOS in a week (free licence, runs from source with Python 3.10+, and since v1.5 also in the browser, so it can run next to the monitor page; text scenarios, CSV session logs). For simple calibrated tasks jsPsych with the ready spatial n-back timeline is the lightest route; a PVT has to be an own page.
2. NASA MATB-II is Windows only and needs a NASA request; AF-MATB, USAARL MATB, SCOUT, Vigilant Spirit and RESCHU are not obtainable within a week.
3. There is no open-source analogue of the whole system; the nearest are the SWELL recording design, the Windows frameworks SSI/NOVA and OpenSense, and browser components (MediaPipe Face Landmarker plus an on-device rPPG such as POS or CHROM).

## 5. Sources

### 5.1 Parts 1 and 2 (P)

P1. Hughes A. M., Hancock G. M., Marlow S. L., Stowers K., Salas E. 2019. Cardiac measures of cognitive workload: a meta-analysis. Human Factors 61(3):393-414. DOI 10.1177/0018720819830553. PubMed 30822151. A (abstract through the PubMed API; full text paywalled, d values not obtained)
P2. Tao D., Tan H., Wang H., Zhang X., Qu X., Zhang T. 2019. A systematic review of physiological measures of mental workload. IJERPH 16(15):2716. DOI 10.3390/ijerph16152716. https://pmc.ncbi.nlm.nih.gov/articles/PMC6696017/ F (full-text XML from Europe PMC, first 200k characters; discussion not read)
P3. Charles R. L., Nixon J. 2019. Measuring mental workload using physiological measures: a systematic review. Applied Ergonomics 74:221-232. DOI 10.1016/j.apergo.2018.08.028. Free copy: https://dspace.lib.cranfield.ac.uk/handle/1826/14683 (returned 403). A
P4. Ayres P., Lee J. Y., Paas F., van Merriënboer J. J. G. 2021. The validity of physiological measures to identify differences in intrinsic cognitive load. Frontiers in Psychology 12:702538. https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2021.702538/full F (first 100k characters, tables included)
P5. Diarra M., Theurel J., Paty B. 2025. Systematic review of neurophysiological assessment techniques and metrics for mental workload evaluation in real-world settings. Frontiers in Neuroergonomics. https://www.frontiersin.org/journals/neuroergonomics/articles/10.3389/fnrgo.2025.1584736/full F (first half)
P6. Debie E., Fernandez Rojas R., Fidock J., Barlow M., Kasmarik K., Anavatti S., Garratt M., Abbass H. A. 2021. Multimodal fusion for objective assessment of cognitive workload: a review. IEEE Trans. Cybernetics 51(3):1542-1555. DOI 10.1109/TCYB.2019.2939399. PubMed 31545761. A
P7. Abe T. 2023. PERCLOS-based technologies for detecting drowsiness: current evidence and future directions. Sleep Advances 4(1):zpad006. DOI 10.1093/sleepadvances/zpad006. PMC10108649. A
P8. Singh G., Chanel C. P. C., Roy R. N. 2021. Mental workload estimation based on physiological features for pilot-UAV teaming applications. Frontiers in Human Neuroscience 15:692878. https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2021.692878/full F (first 100k characters)
P9. Mandrick K., Peysakhovich V., Rémy F., Lepron E., Causse M. 2016. Neural and psychophysiological correlates of human performance under stress and high mental workload. Biological Psychology 121:62-73. DOI 10.1016/j.biopsycho.2016.10.002. A
P10. Delliaux S., Delaforge A., Deharo J.-C., Chaumet G. 2019. Mental workload alters heart rate variability, lowering non-linear dynamics. Frontiers in Physiology 10:565. https://www.frontiersin.org/articles/10.3389/fphys.2019.00565/full F (first 100k characters; the abstract calls heart rate "unchanged" while the table shows a small significant period effect)
P11. Liu A., Chiossi F., Henninger F., Andersen L. B., Wistuba T., Greven S., Kreuter F., Draxler F. 2026. Physiological and behavioral modeling of stress and cognitive load in web-based question answering. arXiv:2601.17890. https://arxiv.org/html/2601.17890v1 F (first 100k characters)
P12. McDuff D., Gontarek S., Picard R. 2014. Remote measurement of cognitive stress via heart rate variability. Proc. IEEE EMBC 2014. DOI 10.1109/EMBC.2014.6944243. A
P13. Veltman J. A., Gaillard A. W. K. 1998. Physiological workload reactions to increasing levels of task difficulty. Ergonomics 41(5):656-669. DOI 10.1080/001401398186829. A
P14. McIntire L. K., McKinley R. A., Goodyear C., McIntire J. P. 2014. Detection of vigilance performance using eye blinks. Applied Ergonomics 45(2):354-362. DOI 10.1016/j.apergo.2013.04.020. A
P15. McKinley R. A., McIntire L. K., Schmidt R., Repperger D. W., Caldwell J. A. 2011. Evaluation of eye metrics as a detector of fatigue. Human Factors 53(4):403-414. DOI 10.1177/0018720811411297. A
P16. Koldijk S., Sappelli M., Verberne S., Neerincx M. A., Kraaij W. 2014. The SWELL knowledge work dataset for stress and user modeling research. Proc. ICMI 2014. DOI 10.1145/2663204.2663257. PDF: http://cs.ru.nl/~skoldijk/Papers/ICMI%202014%20paper_final_cr.pdf F (whole paper read); dataset page http://cs.ru.nl/~skoldijk/SWELL-KW/Dataset.html F
P17. Koldijk S., Neerincx M. A., Kraaij W. 2018. Detecting work stress in offices by combining unobtrusive sensors. IEEE Trans. Affective Computing 9(2):227-239. DOI 10.1109/TAFFC.2016.2610975. M (publisher page returned empty content)
P18. Jo W., Wang R., Sun S., Senthilkumaran R. K., Foti D., Min B.-C. 2024. MOCAS: a multimodal dataset for objective cognitive workload assessment on simultaneous tasks. IEEE Trans. Affective Computing. arXiv:2210.03065. https://arxiv.org/html/2210.03065v2 F (first 100k characters)
P19. Hernandez J., Paredes P., Roseway A., Czerwinski M. 2014. Under pressure: sensing stress of computer users. Proc. CHI 2014. DOI 10.1145/2556288.2557165. https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/UnderPressure.pdf F (whole paper read)
P20. Naegelin M., Weibel R. P., Kerr J. I., von Wangenheim F., Schinazi V. R., La Marca R., Hoelscher C., Nater U. M., Ferrario A. 2025. One does not fit all: detecting work-related stress from mouse, keyboard, and cardiac data in the field. medRxiv. DOI 10.1101/2025.08.02.25332538. https://sciety.org/articles/activity/10.1101/2025.08.02.25332538 A
P21. Mansikka H., Simola P., Virtanen K., Harris D., Oksama L. 2016. Fighter pilots' heart rate, heart rate variation and performance during instrument approaches. Ergonomics 59(10):1344-1352. DOI 10.1080/00140139.2015.1136699. A. Also Mansikka H., Virtanen K., Harris D. 2019. Ergonomics 62(2):246-254. DOI 10.1080/00140139.2018.1471159. A
P22. Hinss M. F., Jahanpour E. S., Somon B., Pluchon L., Dehais F., Roy R. N. 2023. Open multi-session and multi-task EEG cognitive dataset for passive brain-computer interface applications. Scientific Data 10:85. DOI 10.1038/s41597-022-01898-y. A
P23. Bhatti A., Angkan P., Behinaein B., Mahmud Z., Rodenburg D., Braund H., Mclellan P. J., Ruberto A., Harrison G., Wilson D., Szulewski A., Howes D., Etemad A., Hungler P. 2024. CLARE: cognitive load assessment in realtime with multimodal data. arXiv:2404.17098. https://arxiv.org/html/2404.17098v2 F
P24. Albuquerque I., Tiwari A., Parent M., Cassani R., Gagnon J.-F., Lafond D., Tremblay S., Falk T. H. 2020. WAUC: a multi-modal database for mental workload assessment under physical activity. Frontiers in Neuroscience 14:549524. https://www.frontiersin.org/articles/10.3389/fnins.2020.549524/full F (first 100k characters)
P25. Naegelin M., Weibel R. P., Kerr J. I., Schinazi V. R., La Marca R., von Wangenheim F., Hoelscher C., Ferrario A. 2023. An interpretable machine learning approach to multimodal stress detection in a simulated office environment. J. Biomedical Informatics 139:104299. DOI 10.1016/j.jbi.2023.104299. PubMed 36720332. A
P26. Pepa L., Sabatelli A., Ciabattoni L., Monteriù A., Lamberti F., Morra L. 2021. Stress detection in computer users from keyboard and mouse dynamics. IEEE Trans. Consumer Electronics 67(1):12-19. DOI 10.1109/TCE.2020.3045228. M (publisher page returned empty content; numbers from memory)
P27. Androutsou T., Angelopoulos S., Hristoforou E., Matsopoulos G. K., Koutsouris D. D. 2023. Automated multimodal stress detection in computer office workspace. Electronics 12(11):2528. DOI 10.3390/electronics12112528. M (publisher returned 403)
P28. Sağbaş E. A., Korukoglu S., Balli S. 2020. Stress detection via keyboard typing behaviors by using smartphone sensors and machine learning techniques. J. Medical Systems 44:68. DOI 10.1007/s10916-020-1530-z. PubMed 32072331. A
P29. Carneiro D., Castillo J. C., Novais P., Fernández-Caballero A., Neves J. 2012. Multimodal behavioral analysis for non-invasive stress detection. Expert Systems with Applications 39(18):13376-13389. DOI 10.1016/j.eswa.2012.05.065. M
P30. Wampfler R., Klingler S., Solenthaler B., Schinazi V. R., Gross M., Holz C. 2022. Affective state prediction from smartphone touch and sensor data in the wild. Proc. CHI 2022. DOI 10.1145/3491102.3501835. M
P31. MDN Web Docs. PointerEvent: getCoalescedEvents() method. https://developer.mozilla.org/en-US/docs/Web/API/PointerEvent/getCoalescedEvents F
P32. MDN Web Docs. PointerEvent: pressure property. https://developer.mozilla.org/en-US/docs/Web/API/PointerEvent/pressure F
P33. Alberdi A., Aztiria A., Basarab A. 2016. Towards an automatic early stress recognition system for office environments based on multimodal measurements: a review. J. Biomedical Informatics 59:49-75. DOI 10.1016/j.jbi.2015.11.007. A ("an automatic, continuous and unobtrusive early stress detection method does not exist yet")
P34. Memory-only items named in the text, all M: Koldijk 2018 numbers; Giannakakis et al. 2017, Biomed. Signal Process. Control 31:89-101; McDuff et al. 2016, COGCAM, Proc. CHI; Casali and Wierwille 1983; Nakayama et al. 1999, SAE 1999-01-0892; Boer 2000; Markkula and Engström 2006; Kapoor and Picard 2005 and Dinges et al. 2005 (both read only as cited in P16).

### 5.2 Datasets (D)

D1. DANS Data Station SSH, SWELL-KW record and API file listing (version 4.1). https://doi.org/10.17026/dans-x55-69zp F
D2. SWELL-KW dataset page. https://cs.ru.nl/~skoldijk/SWELL-KW/Dataset.html F
D3. Kaggle "SWELL dataset". https://www.kaggle.com/datasets/qiriro/swell-heart-rate-variability-hrv M
D4. Zhang, Bai, Beyer, Noreika. SENSE-42 Zenodo record, 2025. https://zenodo.org/records/20328099 F
D5. HCI-SENSE-42 repository. https://github.com/Catherine9811/HCI-SENSE-42 F
D6. SENSE-42 code record. https://zenodo.org/records/20473861 F
D7. Zhang et al. A multimodal human-computer interaction dataset for neurocognitive user state evaluation. bioRxiv 2025, DOI 10.1101/2025.09.03.673947 A
D8. Figshare+ "HCI-SENSE-42 Raw webcam video recordings". https://plus.figshare.com/articles/media/HCI-SENSE-42_Raw_webcam_video_recordings/29973202/1 S
D9. Jo et al., MOCAS, arXiv 2210.03065. https://arxiv.org/html/2210.03065v2 F
D10. MOCAS Zenodo record. https://zenodo.org/records/7023242 F
D11. Naegelin et al. 2023, DOI 10.1016/j.jbi.2023.104299 S
D12. "One does not fit all", medRxiv 2025. https://sciety.org/articles/activity/10.1101/2025.08.02.25332538 A
D13. Liu et al., arXiv 2601.17890. https://arxiv.org/abs/2601.17890 A
D14. edBB, arXiv 1912.04786. https://arxiv.org/abs/1912.04786 A
D15. Freihaut and Göritz, study material, Zenodo 2021. https://zenodo.org/record/4445197 F
D16. EmoSurv (IEEE DataPort, DOI 10.21227/eae6-pk42); Killourhy-Maxion benchmark, https://www.cs.cmu.edu/~keystroke S
D17. Meziati Sabour, Benezeth et al., UBFC-Phys, IEEE TAFFC. https://ieee-dataport.org/node/3658 F
D18. UBFC-Phys project page. https://sites.google.com/view/ybenezeth/ubfc-phys F
D19. Chaptoukaev et al., StressID, NeurIPS 2023 Datasets and Benchmarks. https://project.inria.fr/stressid F
D20. EmpathicSchool, arXiv 2209.13542 (Sci. Data 2025, DOI 10.1038/s41597-025-05812-0). https://arxiv.org/html/2209.13542v2 F
D21. EmpathicSchool Zenodo record. https://zenodo.org/records/15556502 F
D22. UL-DD Zenodo record; arXiv 2507.13403. https://zenodo.org/records/17978727 F
D23. Park et al., K-EmoCon, 2020. https://zenodo.org/records/3931963 F
D24. Oppelt et al., ADABase, Sensors 23(1):340. https://adabase-dataset.github.io F
D25. SenseCobot. https://zenodo.org/record/10124005 F
D26. Pešán et al., BESST, Interspeech 2024. https://fit.vut.cz/research/product/808 F
D27. ForDigitStress, arXiv 2303.07742. https://arxiv.org/abs/2303.07742 A
D28. BioVid Heat Pain Database. https://www.nit.ovgu.de/BioVid.html F
D29. Massoz et al., DROZY, WACV 2016. https://orbi.uliege.be/handle/2268/191620 S
D30. Jaiswal et al., MuSE, LREC 2020. https://aclanthology.org/2020.lrec-1.187 S
D31. Ghoddoosian et al., UTA-RLDD, CVPRW 2019. https://sites.google.com/view/utarldd/home F
D32. Sarkar et al., AVCAffe, AAAI 2023. https://github.com/pritamqu/AVCAffe F
D33. Ortega et al., DMD, ECCV Workshops 2020. https://dmd.vicomtech.org/ F
D34. NTHU-DDD. https://cv.cs.nthu.edu.tw/php/callforpaper/datasets/DDD/ S and M
D35. Papakostas et al., CogBeacon. https://github.com/MikeMpapa/CogBeacon-MultiModal_Dataset_for_Cognitive_Fatigue F
D36. Bhatti, Angkan et al., CLARE, arXiv 2404.17098. https://arxiv.org/html/2404.17098v2 F
D37. CLARE on Borealis. https://doi.org/10.5683/SP3/H0AELT F
D38. Angkan et al., CL-Drive, arXiv 2304.04273. https://github.com/prithila05/cl-drive F
D39. Albuquerque et al., WAUC. https://pmc.ncbi.nlm.nih.gov/articles/PMC7736238 F
D40. Hinss et al., COG-BCI. https://zenodo.org/records/7413650 F
D41. Hinss, Darmet, Somon et al., Passive BCI competition dataset. https://zenodo.org/records/5055046 F
D42. Beh, Wu, Wu, MAUS. https://ieee-dataport.org/open-access/maus-dataset-mental-workload-assessment-n-back-task-using-wearable-sensor F
D43. Markova, CLAS. https://ieee-dataport.org/open-access/database-cognitive-load-affect-and-stress-recognition F
D44. Gjoreski et al., Applied Sciences 10(11):3843. https://www.mdpi.com/2076-3417/10/11/3843 S
D45. Ktistakis et al., COLET. https://zenodo.org/records/7766785 F
D46. Schmidt et al., WESAD. https://archive.ics.uci.edu/dataset/465/wesad+wearable+stress+and+affect+detection F
D47. MODALSIM94. https://fordatis.fraunhofer.de/handle/fordatis/502 F
D48. Neurophysiological Dataset of Stress Resilience During HCI, PhysioNet 2026. https://physionet.org/content/neuro-stress-resilience-hci/1.0.0/ F
D49. Iqbal et al., Stress-Predict. https://pmc.ncbi.nlm.nih.gov/articles/PMC9654418 F
D50. Das et al., EmoPairCompete. https://zenodo.org/records/11151714 F
D51. AffectiveROAD. https://www.media.mit.edu/tools/affectiveroad/ F
D52. Benchekroun et al., MMSD, HEALTHINF 2022. https://www.scitepress.org/Papers/2022/109854/ S
D53. Joshi and Cho, iBVP. https://github.com/PhysiologicAILab/iBVP-Dataset F
D54. Wang et al., RLAP / PhysBench, arXiv 2305.04161. https://arxiv.org/html/2305.04161v3 F
D55. UBFC-rPPG (Bobbia et al.) S
D56. Tang et al., MMPD. https://github.com/McJackTang/MMPD_rPPG_dataset F
D57. VIPL-HR. https://vipl.ict.ac.cn/resources/databases/201811/t20181129_32716.html F
D58. BP4D+. https://www.cs.binghamton.edu/~lijun/Research/3DFE/3DFE_Analysis.html F
D59. J. Intell. Robot. Syst. 2025, https://link.springer.com/article/10.1007/s10846-025-02295-4 ; Singh et al. 2021, DOI 10.3389/fnhum.2021.692878 S
D60. MDPSD (Chen et al., BigData 2020); WorkStress3D (Data in Brief 54, 2024, 110303) S

### 5.3 Software (S)

S1. https://github.com/juliencegarra/OpenMATB (README, LICENSE, releases, commits) F
S2. Cegarra et al. 2020, https://doi.org/10.3758/s13428-020-01364-w A
S3. https://software.nasa.gov/software/LAR-17835-1 F
S4. Santiago-Espada et al. 2011, NASA/TM-2011-217164, https://ntrs.nasa.gov/citations/20110014456 F (record page)
S5. https://apps.dtic.mil/sti/pdfs/ADA611870.pdf S
S6. Vogl et al. 2024, https://pmc.ncbi.nlm.nih.gov/articles/PMC11688364/ F
S7. https://github.com/dicelab-rhul/ICU , https://github.com/dicelab-rhul/matbii F
S9. GitHub repository search for MATB (with language filters) F
S10. https://github.com/jspsych/jsPsych F; de Leeuw 2014, https://doi.org/10.3758/s13428-014-0458-y A
S11. https://github.com/jspsych/jspsych-contrib F
S12. https://github.com/jspsych/jspsych-timelines F
S13. https://www.jspsych.org/latest/overview/data/ F
S14. https://github.com/gmilab/webpvt F
S15. https://www.psytoolkit.org/ (copyright, FAQ, experiment library) F
S16. https://pebl.sourceforge.net/ , https://github.com/stmueller/pebl F
S17. https://lab.js.org/ , https://github.com/FelixHenninger/lab.js F
S18. https://github.com/psychopy/psychopy , https://github.com/psychopy/psychojs F
S19. https://support.gorilla.sc/support/pricing-faq , https://psychopy.org/pricing.html S
S20. https://tlo.mit.edu/industry-entrepreneurs/available-technologies/research-environment-supervisory-control-unmanned F
S21. https://cpsl.pratt.duke.edu/research/hol F
S22. https://github.com/HaibeiZhu/RESCHU , https://github.com/chronologos/RESCHU F
S23. Sibley et al. 2016, https://doi.org/10.1007/978-3-319-39952-2_21 ; Monfort, Sibley, Coyne 2016, https://doi.org/10.1117/12.2219703 A and S
S24. https://corescholar.libraries.wright.edu/isap_2009/67 S
S25. https://github.com/afrl-rq/OpenAMASE F
S26. https://github.com/mavlink/qgroundcontrol F
S27. https://github.com/commaai/openpilot (LICENSE, cereal/log.capnp, selfdrive/monitoring/policy.py) F
S28. https://github.com/AiCure/open_dbm F
S29. https://github.com/TadasBaltrusaitis/OpenFace F
S30. https://github.com/CMU-MultiComp-Lab/OpenFace-3.0 F; https://arxiv.org/abs/2506.02891 A
S31. https://github.com/cosanlab/py-feat F
S32. https://github.com/ihp-lab/LibreFace F
S33. https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker F
S34. https://github.com/akshaybahadur21/Drowsiness_Detection and the three other repositories named in the table F
S35. https://github.com/ubicomplab/rPPG-Toolbox F
S36. https://github.com/phuselab/pyVHR F
S37. https://github.com/PhysiologicAILab/PhysioKit F
S38. https://github.com/KegangWangCCNU/open-rppg , https://github.com/KegangWangCCNU/FacePhys-Demo F
S39. https://www.rouast.com/api/ , https://github.com/Rouast-Labs/vitallens.js F
S40. https://github.com/SamProell/yarppg F
S41. https://github.com/prouast/heartbeat-js F
S42. https://github.com/ubicomplab/rppg-web , https://github.com/Elata-Biosciences/elata-bio-sdk , https://github.com/thearn/webcam-pulse-detector F
S43. https://webgazer.cs.brown.edu/ F
S44. https://github.com/hcmlab/ssi , https://github.com/hcmlab/nova F
S45. https://github.com/intelligent-human-perception-laboratory/OpenSense F
S46. https://github.com/predictive-technology-laboratory/sensus , https://github.com/BIDMCDigitalPsychiatry/LAMP-dashboard F
S47. http://cs.ru.nl/~skoldijk/SWELL-KW/Dataset.html F
S48. https://github.com/PascalKieslich/mousetrap F
S49. https://github.com/ActivityWatch/aw-watcher-input F
S50. https://github.com/nadeerathilakarathna/WellMind , https://github.com/alvinsalil7c-oss/stress-detection-ai , https://github.com/talkwithharsh/Cognitive-Load-Estimator- , https://github.com/hanamitsu/873ch.rPPG-Focus-Monitor F
S51. GitHub repository searches for "keystroke dynamics stress", "mouse dynamics stress", "cognitive load webcam", "operator fatigue webcam" F
S52. https://www.noldus.com/facereader F
S53. Benedetto et al. 2019, PLoS ONE, https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0225592 F
S54. Skiendziel, Roesch, Schultheiss 2019, PLoS ONE, https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0223905 F
S55. Lewinski, den Uyl, Butler 2014, https://doi.org/10.1037/npe0000028 A
S56. https://imotions.com/products/imotions-lab/modules/fea-facial-expression-analysis/ , https://imotions.com/products/imotions-lab/modules/webcam-respiration/ F
S57. Kulke, Feyerabend, Schacht 2020, https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2020.00329/full F; Stöckli et al. 2018, https://doi.org/10.3758/s13428-017-0996-1 A
S58. https://smarteye.se/solutions/automotive/driver-monitoring-system/ F
S59. https://seeingmachines.com/products/fleet/ , https://seeingmachines.com/industry-applications/aviation/ F; Fitzharris et al. 2017, https://doi.org/10.1080/15389588.2017.1306855 A
S60. https://www.tobii.com/products/automotive F
S61. https://www.optalert.com/ F; Johns et al. 2007, https://doi.org/10.1007/s11818-007-0311-y A
S62. https://www.fatiguescience.com/ F
S63. https://www.pulsarinformatics.com/ F; Mollicone et al. 2019, https://doi.org/10.1016/j.aap.2018.03.004 A
S64. https://www.predictivesafety.com/ F
S65. https://www.blueskeye.com/ F
S66. Wilson and Russell 2007, https://pubmed.ncbi.nlm.nih.gov/18074700/ A; Wilson and Russell 2003, https://doi.org/10.1518/hfes.45.4.635.27088 A
S68. St. John et al. 2004, https://doi.org/10.1207/s15327590ijhc1702_2 A
S69. Harrivel et al. 2017, https://doi.org/10.2514/6.2017-1135 A
S70. https://cordis.europa.eu/project/id/699381 , https://cordis.europa.eu/project/id/699282 , https://cordis.europa.eu/project/id/101075332 F
S71. Borghini et al. 2020, https://doi.org/10.1038/s41598-020-65610-z ; Di Flumeri et al. 2019, https://doi.org/10.3389/fnhum.2019.00296 A
S73. Pages that failed to open (claims left as M): Cat DSS, Hexagon OAS, SmartCap, Collins news, DTIC ADA585921 and ADA611870, NATO HFM-104 PDF.
