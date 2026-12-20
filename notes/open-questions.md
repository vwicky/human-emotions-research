# Open questions before step 2

Read this first (20 Dec 2026): every question below is closed. The column "Recommendation" is the proposal made before the decision and differs from the decision for A2, A4, A6, B4, B5, B6, C5, C6 and C7; the decisions are in the "Decisions" sections of notes 05, 06 and 07 and in notes 08. Whether the own recordings count against the 10 GB budget was answered: they do not (notes 05 and 08).

Status: 7 Dec 2026, updated 10 Dec 2026. All questions raised by the three surveys, in one place. Each is decided by the author; the recommendation is a proposal. Decisions are then written into the "Decisions" section of the survey they belong to.

Update 10 Dec 2026: the UAV case ([08-uav-case.md](08-uav-case.md)) settles C2, C3, C4 and D1 and changes C1. Their rows are marked below.

Update 10 Dec 2026 (second): A1 to A6, B1 to B3, B5, C5 to C7 decided; see the "Decisions" sections of notes 05, 06 and 07. Still open: B4 (pulse data within the 10 GB budget), B6 (needs explanation), confirmation of the phone-app pulse experiment.

Update 10 Dec 2026 (third): B4, B6 and the phone-app experiment decided. All survey questions are closed. Still open: whether the own flight recordings count against the 10 GB dataset budget.

## A. Expression channel ([05-expression-survey.md](05-expression-survey.md))

| No. | Question | Recommendation |
|---|---|---|
| A1 | Classical features: one per family. Gradient HOG, texture LBP, geometric landmark distances and angles. Add the holistic family (PCA + LDA) as a fourth? | the three, plus holistic as a cheap fourth |
| A2 | Training data: FER+ now. Request RAF-DB through the supervisor's university e-mail? | FER+; request RAF-DB only if the supervisor agrees quickly |
| A3 | Test data from another condition: KDEF (posed images) and RAVDESS (video)? | yes |
| A4 | Ready-made models to compare: FER+ VGG13, DeepFace, mini-Xception, a ViT fine-tune, DDAMFN++ or OpenFace 3.0. Add or drop any? | the first four, one of the last two if conversion works |
| A5 | EmotiEffLib / HSEmotion (Russian origin): exclude, or measure as a reference point only? | author's call |
| A6 | Research question: reuse against train, with "how small can the model get" as the part where an own model is trained? | yes |

## B. Pulse from the face ([06-pulse-survey.md](06-pulse-survey.md))

| No. | Question | Recommendation |
|---|---|---|
| B1 | Main question: accuracy against coverage of a quality gate (with window length and time to first reading), plus reuse against build? Or fitness for purpose first? | accuracy against coverage as the main one |
| B2 | Classical set, one per family: GREEN, ICA, POS, LGI or OMIT, with CHROM next to POS? | yes |
| B3 | Ready-made systems: open-rppg and ME-rPPG (both Chinese academic projects), VitalLens on own recordings only? | open-rppg; ME-rPPG if time allows; no VitalLens |
| B4 | Data: UBFC-rPPG part 2 in full (30.8 GB) or about 10 subjects first? Send the PURE request from the university address? | 10 subjects first; send the PURE request |
| B5 | Reference sensor: USB fingertip oximeter (Contec CMS50E), a band already owned, a phone app, or none? | the USB oximeter if it can arrive in time |
| B6 | Role of pulse in the indicators: slow low-weight trend inside the fusion, or shown next to the indicators without fusing? | slow trend with a quality gate, and report honestly whether it adds anything |

## C. Evaluation against load ([07-load-evaluation-survey.md](07-load-evaluation-survey.md))

| No. | Question | Recommendation |
|---|---|---|
| C1 | Wording of the claim: "the indicator is sensitive to imposed load, in a pre-specified order, under randomised presentation", tested first on camera channels only, the full fusion second? | changed 10 Dec: the targets are flight errors and the stress rating, with imposed difficulty as the design; exact wording in the protocol design |
| C2 | Size of the session experiment: minimal (2 days, about 2.5 h) or fuller (3 to 4 days, about 7 h)? Which extra parts: mental arithmetic at constant task settings, fatigue sessions, pulse reference? | settled 10 Dec: replaced by the flight protocol (onboarding, then measured flights) |
| C3 | Load generator: own task page, or the ready OpenMATB (runs in a browser since version 1.5)? | settled 10 Dec: PX4 SITL + QGroundControl |
| C4 | Keyboard and mouse features: counts per minute as in SWELL-KW, timing statistics, pointer reversals; kept out of the main claim because the task produces them; idle share for empty windows? | settled 10 Dec: collected by the app, outside the UAV subset; the gamepad log takes their place there |
| C5 | Offline test on other people: SWELL-KW (7.5 GB, 25 people, feature-level fusion of face, heart and input)? Request SENSE-42? | SWELL-KW yes; SENSE-42 request costs nothing |
| C6 | Fatigue: an evening session with KSS and a reaction-time test, or fatigue indicators implemented and described without validation? | implemented, with one descriptive evening session if time remains |
| C7 | Role of the expression model: valence only, while strain takes effort-related facial actions (brow lowering, eye squint) from the blendshapes? | yes |

## D. Scope

| No. | Question | Recommendation |
|---|---|---|
| D1 | The deadline is about 13 Dec 2026. Three research tracks, the app, the session experiment and the report do not all fit at full depth. Which track is the deep one and which are kept short? | settled 10 Dec: the date is not binding, the work follows the agreed plan |

Update 14 Dec 2026: the phone-app pulse experiment and the SWELL-KW offline test (C5) with keyboard and mouse logging outside the flights (C4) are dropped by the author's decision; SWELL-KW stays in the review. Still to do: the pulse test with a lamp in front of the face (notes/08, 14 Dec).
