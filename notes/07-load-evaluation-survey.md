# Do the combined indicators follow the operator's real load: survey of evidence, metrics and evaluation designs

Status: survey of 7 Dec 2026; the decisions were taken on 10 Dec 2026 (last section). Checked on 20 Dec 2026.

Read this first (20 Dec 2026). Sections on handling and statistics are proposals of the survey, not what was done. Not done: Page's L test, NAP and sign-flip tests; an analysis plan fixed before recording (the windows were chosen after a scan on the same data, notes 08); the same time of day for sessions; a mental-arithmetic control; dropping the first 60 s; the block design of section 10 with ISA probes and a strain indicator per block. Done instead: the flight protocol (experiment/protocol/README.md), flight errors and ratings as targets, rank correlations with intervals over flights, a logistic regression tested on flights left out. SWELL-KW was looked at (the table of the first look has no script or result file behind it) and its offline test was dropped on 14 Dec; it stays in the review only.

Full material with all tables and numbered sources:

- [surveys/load-validation.md](surveys/load-validation.md): meanings of "real load", published validation designs, statistics for one participant, metrics, pitfalls, fatigue and stress induction, a proposed pipeline (80 sources);
- [surveys/load-channels-datasets.md](surveys/load-channels-datasets.md): evidence per channel, fusion results, recipes for keyboard and mouse dynamics, open datasets, software alternatives.

Numbers below come from those two files; read marks are kept there. Anything marked there as snippet or memory has to be opened before it is cited in the report.

## 1. What "real load" can mean

| Meaning | Reference | Property |
|---|---|---|
| Imposed demand | the load level set by the task script | the only one that is manipulated and can be randomised, so the only one that supports a causal claim |
| Performance | tracking error, reaction time, misses | objective, but can stay flat while effort rises |
| Subjective load | NASA-TLX, ISA, RSME | cheap, prone to expectation |
| Physiological reference | contact heart rate, pupil | needs a sensor |
| Fatigue | time on task, KSS, psychomotor vigilance task (PVT) | a different state, needs its own design |

These measures often disagree (dissociation is documented since 1988; a study of 150 people found no general workload factor). The defensible wording of the claim: the indicator is sensitive to imposed task demand, in a pre-specified order, under randomised presentation. Agreement with performance and self-rating is supporting evidence. Sensitivity is not diagnosticity: a rise in hard blocks does not show that the indicator measures strain and not hand movement, visual demand or elapsed time.

ISO 10075-3 names the property one person can support: relative generalizability, meaning that the rank order of conditions replicates.

## 2. Does each channel respond to load

| Signal | Direction under load | Evidence | Strength |
|---|---|---|---|
| Task performance | worse | consistent | strong; it is the reference |
| Heart rate | up | significant in 25 of 36 reports and 6 of 7 reports in two reviews; MATB high against low about 1.3 bpm; n-back while driving +3.1, +7.8, +8.9 bpm; counter-examples exist | moderate, small effect |
| HRV, time domain | down | 9 of 10 reports for SDNN; RMSSD about −30 % in a one-hour task | moderate for blocks of minutes |
| Camera pulse | as heart rate, with more error | error of a single reading can exceed the load effect | weak for absolute values; within-person trend only |
| Blink rate | down with visual load, up with memory load and fatigue | 12 of 17 and 6 of 6 reports; the sign depends on the task | best cheap signal, the sign has to be fixed per task in advance |
| Blink duration | down with visual load, up with fatigue | 7 of 12 reports | moderate |
| PERCLOS, yawns, nods | no response to load; up with drowsiness | absent from workload reviews; weak in mild fatigue | fatigue only |
| Facial expression | the emotion label barely moves; brow lowering (AU4), lid tightening (AU7) and upper-lip raising correlate with effort | action units scored 26.9 % across subjects at a chance of 33 % in one dataset | weak, person-specific |
| Keyboard | more keystrokes under time pressure; no change of typing speed in one controlled study | generic models ρ about 0.08 to 0.10, personal models 0.19 to 0.30 in the field | weak unless personalised |
| Mouse | more path and more reversals with difficulty | task-bound | weak to moderate |

Consequences:

- strain should lean on performance-independent camera signals with a known direction: blink rate (sign fixed for this visual task), heart-rate trend, effort-related facial actions;
- PERCLOS, yawns and nods belong to fatigue and will likely stay silent in a short session of a rested person;
- the output of a basic-emotion classifier is not expected to follow load. Its place is valence, which this experiment does not manipulate.

Fusion against the best single channel: gains of 2 to 8 points when the channels are physiological; about 1 point when one channel dominates (pilot and UAV teaming: ECG 73.7 %, fused 74.8 %). Results collapse when the test data are another person or another time: AUC 0.99 to 0.56; 74.8 % to 59.6 %; 85 % on random windows against 43 % on a new participant. Personalisation matters more than the set of channels.

The exact combination (face by camera, pulse by camera, keyboard and mouse) was not found in any peer-reviewed study or mature open project.

## 3. How keyboard and mouse dynamics are added

Recipes in the literature:

| Source | Features | Window | Combination |
|---|---|---|---|
| SWELL-KW (2014) | counts per minute: mouse activity, clicks, wheel; keystrokes, characters, shortcut keys, direction keys, error keys (Backspace, Delete, Ctrl+Z) and their ratio; application changes | 1 min | one feature vector with face, posture and physiology (early fusion) |
| Liu et al. (2026) | vertical reversals of the pointer, hovers longer than 500 ms, hover time, total distance | one trial of 5 to 17 s | z-score per person; SVM, k-NN, random forest; early fusion |
| Naegelin et al. (2023, 2025) | keyboard and mouse features with HRV | minutes | personal models, blocked validation |
| Hernandez et al. (2014) | typing pressure, mouse contact area | about 1 min | needs special hardware |
| Aviation and driving human factors | control activity, reversal rate, control or steering entropy | continuous | maps onto pointer coordinates |

Common pattern: counts and timing statistics per fixed window, normalised per person. No source states a minimum number of events per window or a rule for empty windows.

Computable in a browser from key and pointer events: all SWELL features except application changes; dwell and flight times; pointer speed, path length, pauses, reversals, entropy. Not available: typing pressure, grip, input outside the page, application switches (the helper covers input outside the page).

Open design points: window length; minimum events for timing features; what an empty window means (idle share as a feature, timing features marked missing, channel weight reduced).

## 4. Pitfalls

| Pitfall | Handling |
|---|---|
| Circularity: the task produces the keyboard and mouse channel and also the performance reference | main claim on camera channels only; full fusion reported as secondary; trivial baselines (event rate, input activity, head motion, elapsed time); an added mental task at constant hand and screen activity |
| Movement in hard blocks degrades camera pulse and blink detection | signal quality reported per load level; rejection rule fixed in advance; no speech; contact reference if available |
| Order, learning, carry-over | practice before recording, then frozen settings; randomised triplets; same time of day; first 60 s of a block dropped; rests of 90 to 120 s |
| Blinking depends on visual demand | sign fixed in advance; blink duration and PERCLOS kept for fatigue |
| Windows inside a block are not independent | statistics on block means; permutation of block labels; never random splits of windows (they overestimate accuracy by 8 to 25 points) |
| The participant is the author | hidden seeded order, indicators hidden during the session, scripted protocol, analysis plan committed before recording, all sessions reported; the felt load cannot be hidden and is stated as a limit |

## 5. Statistics valid for one participant

| Question | Unit | Method | Minimum |
|---|---|---|---|
| Easy < medium < hard | block means in randomised triplets | exact randomisation test with Page's L | 3 triplets (smallest p 0.0046); 6 or more advised |
| Easy against hard | pairs inside triplets | sign-flip randomisation test | 5 pairs for one-sided p 0.031 |
| Size of the effect | block means | NAP (equals the AUC over blocks), Tau = 2·NAP − 1, block-bootstrap interval | 5 blocks per level |
| Window-level AUC | windows | permutation of block labels, leave-one-triplet-out | |
| Coupling with tracking error or ISA | windows inside blocks | common within-block slope, block-level permutation | 12 or more blocks |
| Replication | day | the same test per day | 3 days |

Reporting frame: SCRIBE 2016 for single-case experiments.

## 6. Metrics for a continuous indicator

- Primary: order test over triplets (Page's L), NAP easy against hard.
- Fusion against each single channel and against trivial baselines, with the same metric. If input activity alone separates the levels as well as the fused indicator, the system sees the task and not the operator.
- Agreement with performance inside blocks; agreement of block means with ISA or NASA-TLX.
- Response lag after a load change (rare in the literature).
- Warnings: false warnings per hour of easy blocks, time in each state per level. Not found in any source; proposed here.
- Stability: effect per day; thresholds set on day 1 and applied on later days.

## 7. Fatigue and stress

- Fatigue without sleep loss: sessions at different times of day (KSS about 3 to 4 at mid-day against about 6 at 22:00), a monotonous block of 30 to 40 min. References: KSS before and after, a 3-minute PVT.
- A browser PVT is valid only as a before-and-after contrast on the same hardware: browser reaction times are 71 to 87 ms late.
- PERCLOS was validated under 42 hours without sleep and is weak in mild fatigue, so a null result in a rested person is likely.
- Heart-rate effects of load alone are small (section 2). An added mental task raises them: silent arithmetic or n-back at constant task settings.

## 8. Datasets for an offline test with more than one person

| Dataset | People | Face | Pulse | Keyboard and mouse | Labels | Access, size |
|---|---|---|---|---|---|---|
| SWELL-KW (Netherlands, 2014) | 25, about 3 h of office work in 3 conditions | features only (action units, emotions, head orientation from a commercial tool), no video | raw ECG | raw logs and per-minute features | condition, NASA-TLX, RSME | direct download, 7.5 GB zipped, CC BY-NC-SA |
| SENSE-42 (UK, 2025) | 42, 2 h of desktop work | raw webcam video | ECG | per-frame mouse and keyboard | KSS and NASA-TLX every 5 min | request through Zenodo, no signature stated, timing and size unknown |
| MOCAS (USA) | 21, CCTV monitoring | raw (722 GB) or features | wristband | mouse only | NASA-TLX, ISA | signed agreement |
| UBFC-Phys (France, 2021) | 56 | raw | wristband | none | rest, speech, arithmetic | free account, 13 to 17 GB per subject |
| UTA-RLDD (USA) | 60 | raw | none | none | drowsiness classes | direct, 111 GB in folds |
| COG-BCI, CLARE and others | 15 to 94 | none | ECG or PPG | none | MATB and n-back levels | open, up to 32 GB |

No open dataset allows a test of face video + camera pulse + input together. SWELL-KW allows a three-channel fusion at feature level on 25 people (facial action units + heart rate and HRV from ECG + keyboard and mouse), with tests on unseen people and with personal models. It cannot test the own pulse, blink or PERCLOS code. SENSE-42 has everything, but the access time is unknown. One operator-fatigue set of Russian origin was neither opened nor used.

### 8.1 First look at SWELL-KW (9 Dec 2026)

Source: DANS Data Station SSH, DOI 10.17026/dans-x55-69zp, version 4.1; the archive record is urn:nbn:nl:ui:13-kwrv-3e. All 919 files are public (22.6 GB; no video). Fetched: the per-minute feature tables, questionnaires and documentation, 27 files, 33 MB, checked against the repository's SHA-1 values, kept in `research/data/raw/swell_kw` (not tracked by git).

| Table | Columns |
|---|---|
| Computer interaction (16) | mouse activity, left, right and double clicks, wheel, drag, mouse distance; keystrokes, characters, special keys, direction keys, error keys, shortcut keys, spaces; application changes, tab focus changes |
| Face (40) | tracking quality; neutral, happy, sad, angry, surprised, scared, disgusted; valence; head orientation on 3 axes; mouth open, eyes closed, eyebrows, gaze direction; 19 action units, among them AU4 brow lowerer, AU7 lid tightener, AU43 eyes closed |
| Physiology (3) | heart rate, RMSSD, skin conductance level |
| Posture (88) | Kinect distance, joint angles and their deviations |
| Questionnaires | NASA-TLX, mental effort, emotion, perceived stress per condition; not opened yet |

Size: 25 participants, 3 139 minutes: relax 451, neutral 1 028, interruptions 996, time pressure 664 (per person about 18, 40, 40 and 27 minutes).

Missing values: heart rate and RMSSD exist for 47 % of the minutes, skin conductance for 82 %, face features for 94 %.

Raw means over all people, without a personal baseline (a look at the data, not a result):

| Feature | Relax | Neutral | Interruptions | Time pressure |
|---|---|---|---|---|
| Heart rate, bpm | 71.5 | 75.8 | 73.2 | 72.5 |
| Keystrokes per minute | 0 | 78 | 83 | 100 |
| Error keys per minute | 0 | 8.6 | 9.3 | 10.4 |
| Share of "neutral" expression | 0.73 | 0.73 | 0.73 | 0.71 |
| Valence | −0.02 | −0.05 | −0.05 | −0.06 |
| AU4 brow lowerer | 0.20 | 0.22 | 0.22 | 0.23 |
| AU43 eyes closed | 0.07 | 0.34 | 0.35 | 0.37 |

Observations: input features move with time pressure; the emotion label and valence do not; heart rate is not higher under the stressors than in the neutral condition. The jump of "eyes closed" from 0.07 at rest to about 0.35 during work is probably the gaze going down to the keyboard, read by the tool as closed eyes (own interpretation, to be checked). The same effect would distort an own PERCLOS measure in a typing task.

## 9. Software alternatives

- OpenMATB 1.5.2: free licence (CeCILL 2.1), Python 3.10+, runs on macOS from source and since version 1.5 in a browser, text scenarios, CSV logs. NASA MATB-II is Windows only and needs a request. No JavaScript MATB exists.
- jsPsych (MIT) has a spatial n-back; no PVT plug-in.
- No mature open project joins webcam face, camera pulse and input.
- Closed systems (facial analysis suites, driver monitoring) publish marketing figures; independent checks are sobering (action-unit F1 0.63; pulse bias 9.8 bpm for one product). Military and aviation research on operator state uses EEG, ECG and eye trackers, not a webcam with input.

## 10. A proposed evaluation pipeline

Common to both versions: triplets of blocks (easy, medium, hard) in a hidden random order; baseline rest of 5 min; ISA in the rests; performance and ISA as the check that the manipulation worked; primary outcome is the camera-only strain indicator per block; primary test is Page's L; effect size NAP.

| | Minimal | Fuller |
|---|---|---|
| Days | 2 | 3 to 4 |
| Sessions | 2 x about 60 min, each 3 triplets of 4-min blocks | 3 x about 75 min, each 3 triplets of 5-min blocks |
| Blocks | 18 (6 per level) | 27 (9 per level) |
| Extra parts | none | contact pulse reference; 6 pairs of blocks at fixed task settings with and without silent mental arithmetic; 2 fatigue sessions (mid-day and about 22:00) with KSS, PVT and a monotonous block |
| Participant time | about 2.5 h with practice | about 7 h (5.2 h without the fatigue part) |

Claimable: in one trained and informed participant, the camera indicator ranked the imposed load in the pre-specified order, replicated on k of k days, with stated agreement or dissociation against performance and self-rating; the fused indicator did or did not add to single channels and trivial baselines.

Not claimable: validity for other people; overload thresholds; that the indicator measures strain and not task correlates (unless the mental-arithmetic part supports it); drowsiness detection accuracy; validity of valence; absence of expectancy.

## 11. Decisions

Decided 10 Dec 2026.

1. The evaluation moves to the UAV operator case ([08-uav-case.md](08-uav-case.md)). C1 is reworded there (targets: flight errors and the stress rating, imposed difficulty as the design); C2, C3 and C4 are replaced by the flight protocol, PX4 SITL with QGroundControl and the feature subset.
2. C5. SWELL-KW is described in the review as an important multimodal dataset, but it is not used in the experiments, so the reader's attention stays on the UAV case.
3. C6. Fatigue indicators are implemented and described, without validation.
4. C7. The expression model reports emotions; strain is measured with effort-related facial movements (brow lowering, eye narrowing) from the face landmarker blendshapes.
