# Preparation of the report

Status: 20 Dec 2026, after the last recording. The notes, the data and the reference pool were checked against each other on this day; this file says what the report has to contain, what material exists for each part, what is still missing, which numbers are the final ones and what must stay out. It is a list for the author, who writes the report; it holds no text of the report.

## 1. What the department asks for

Course «Передові інформаційні технології», department of automated control systems, supervisor for group КНУС-12 проф. Цмоць І. Г. Topic as registered: «Методи і засоби визначення емоційного стану операторів з використання штучного інтелекту» (to be compared letter for letter with the supervisor's journal). The form of the structure is in [docs/task](../docs/task); a newer copy with the title page and the task sheet is with the author.

| Part | Pages | Must contain |
|---|---|---|
| Title page (on the form), task (on the form), contents | 1 + 1 | the task sheet of the newer form names another course and group КНУС-11 and the date 17 Dec 2026; to be corrected when it is filled in |
| Introduction | 2 to 3 | relevance, aim, object, subject, tasks, practical value |
| Chapter 1. The object, literature review and system analysis | 10 to 12 | problem tree and goal tree; analysis and choice of methods, algorithms and tools |
| Chapter 2. Conceptual model, algorithms | 8 to 10 | structural scheme with information flows; flowcharts; diagrams of the functioning (UML, IDEF, DFD); class diagram; scheme of the data store |
| Chapter 3. Software and hardware | 8 to 10 | structure of the project (component diagram); third-party libraries; program modules; user interface; alternatives considered; problems met and what was done about them |
| Chapter 4. Experimental part | 8 to 10 | instructions for the administrator (installation), the programmer (moving the project to another machine) and the user; hardware requirements; testing; the experiments; evaluation and analysis of the results |
| Conclusions | 1 to 2 | drawn from each chapter |
| References | 1 to 2 | at least 20 sources |
| Appendices | 1 to 10 | texts of program modules; tables of input and output data |
| Declaration on generative artificial intelligence | 1 | the department's form, filled in and signed by the author, at the end of the work |

Main part 40 to 45 pages on average.

Questions that the supervisor is known to ask at the defence: the topic, the content and size of the chapters, the appendices and the number of sources; the conceptual model; the goal tree and the problem tree and how they differ; the components of the system; the user interface; narrower terms of the topic.

## 2. Material for each part, and what is missing

| Part | Material that exists | Missing |
|---|---|---|
| Introduction | relevance: notes 01 (sections on who needs it and what exists), 03, the related studies at the start of 08 | aim, object, subject, tasks and practical value are written nowhere |
| 1. Review | notes 01, 03, 05 (sections 1 to 5), 06 (1 to 8), 07, the four long surveys, the reference pool (199 references, checked) | a problem tree and a goal tree; nothing in the notes is in that form |
| 1. Choice of methods | own comparison of 12 expression methods (05 section 8, `research/results/compare`), of 6 pulse methods and the quality gate (06 sections 10 and 11, `research/results/pulse`), the choice of the simulator (08) | nothing; the numbers of 05 and 06 were corrected on 20 Dec |
| 2. Conceptual model and diagrams | the system in words: experiment/README.md, experiment/protocol/README.md (design, one session, files), research/README.md | every drawing: conceptual model, structural scheme with the flows of data, flowcharts, UML or DFD diagrams, class diagram. Candidates for flowcharts: one session; the loop of a flight; the extraction of signals from the video; how a sample of the analysis is built; how a gate or a sign is settled |
| 2. Data store | the files of a participant (protocol README, "Files"): plan, session logs, video with its frame table, one folder per flight (telemetry, events, summary, ratings), the extracted signals, the flights table | a scheme of it; the SQLite scheme of note 04 was never built and must not be used |
| 3. Software | modules: experiment (session window, pilot window, flight program, simulator worlds), research/src/opstate (extraction, comparison, analysis, report page); libraries: the two pyproject files; interface: session window, pilot window, report page of a session | a component diagram; screenshots of the three interfaces (none are in the repository) |
| 3. Alternatives and problems | alternatives: notes 01 to 04 (the first plan: browser application, own network, merged indicators), 08 (simulators; ground of the hill route: mesh, heightmap, ball, slabs). Problems: 08 (pulse not measurable, a 75 GB video of a waiting window, the gamepad link, the frozen start of the autopilot, OpenCV 5.1) | nothing |
| 4. Instructions and hardware | set-up steps in experiment/README.md and research/README.md; the machine in note 01 (MacBook Pro, Apple M5 Max, 48 GB, macOS 27.2, built-in camera; an Xbox gamepad) | the three instructions as such; the requirements as a list (the lossless video takes 5 to 24 GB per session, 0.3 to 0.5 GB per minute; the videos of the eight sessions take 70.8 GB; corrected on 20 Dec, the earlier «8 to 10 GB» and «68 GB» did not match the files) |
| 4. Testing | 26 automatic tests (research/tests); test flights of an automatic pilot on every new route and the checks in the simulator (08) | nothing |
| 4. Experiments and results | the protocol; 8 sessions (section 3 below); the final analysis and its figures (`research/results/operator/viktor`, kept copy `viktor_sessions12345678`) | the figures are not validated by the author yet and are not committed |
| Appendices | the code; `recordings/viktor/flights.csv` (one row per rated flight), the tables of the analysis (`signals.csv`, `models.csv`, `tables.md`) | the choice of what to print |

The outline that the author gave on 14 Dec (related work; the local comparison; the own case with screenshots; questionnaires and data; signals against errors and how early a hit is predicted; conclusions and code) fits the department's chapters like this: parts 1 and 2 are chapter 1, part 3 is chapters 2 and 3, parts 4 and 5 are chapter 4.

## 3. The final numbers

All from the author's own recordings (`recordings/viktor`); no other person's data is in any result. Full detail and the way each number was checked are in the last entries of [08-uav-case.md](08-uav-case.md).

Recordings: 8 sessions on four occasions between 13 and 20 Dec 2026; 54 flight attempts with 167.3 min of flight (armed to disarmed); 36 measured flights with 122.6 min: 24 on the short route (12 gates), 3 each on the long, hill, tunnel and sign routes (40 gates). 40 flights are rated (4 practice, 36 measured). No video frame was dropped in any session.

| Session | Date | Route | Measured flights | Minutes | Impacts | Hits on objects | Gate errors |
|---|---|---|---|---|---|---|---|
| 1 | 13 Dec | short | 6 | 14.5 | 31 | 21 | 11 |
| 2 | 16 Dec | short | 6 | 17.0 | 23 | 14 | 6 |
| 3 | 19 Dec | short | 6 | 12.7 | 17 | 8 | 2 |
| 4 | 20 Dec | short | 6 | 12.7 | 13 | 7 | 1 |
| 5 | 20 Dec | long | 3 | 17.2 | 17 | 13 | 5 |
| 6 | 20 Dec | hills | 3 | 16.2 | 23 | 17 | 26 |
| 7 | 20 Dec | tunnel | 3 | 15.6 | 16 | 13 | 33 |
| 8 | 20 Dec | signs | 3 | 16.6 | 15 | 12 | 33 |

An impact is any impact event, also a touchdown; a hit is an impact on an object and is what the analysis predicts. The gate errors of sessions 6 to 8 are mostly gates never reached in three flights that ended early (37, 39, 42).

Analysis on eight sessions: 51 attempts and 164.8 min read; 6,382 clean moments with a face recording, 302 of them before a hit (4.7 %). A sample is a second of a flight; its signals are means over the 5 s before it, its label is a hit in the next 3 s; a second with an error in the 9 s before it is left out. Model: logistic regression (median for gaps, scaled signals, C = 0.1), tested on flights left out one at a time, intervals by bootstrap over flights.

| Signals | AUC (95 % interval) |
|---|---|
| level only | 0.50 (0.45 to 0.56) |
| face, 22 signals | 0.65 (0.60 to 0.70) |
| controls, 4 | 0.67 (0.63 to 0.71) |
| face and controls | 0.68 (0.64 to 0.72) |
| drone, 4 | 0.65 (0.60 to 0.70) |
| all, 31 | 0.70 (0.66 to 0.74) |

All signals by number of sessions, one to eight: 0.73, 0.73, 0.74, 0.74, 0.72, 0.71, 0.70, 0.70. By time from the last signal to the hit (0 to 2 s up to 6 to 8 s): 0.72, 0.67, 0.64, 0.61, 0.60, 0.59, 0.56; F1 at best 0.15 (3 s of signal; 0.14 with the default 5 s), against 0.06 for a warning given all the time (corrected 20 Dec from 0.13, read again from lead_models.csv and back_models.csv). By seconds of signal used (2, 3, 5, 8, 12): 0.76, 0.75, 0.72, 0.68, 0.66. Strongest single signals: stick deflection 0.40, stick speed 0.35, wobble 0.32, gaze spread -0.25. Errors per minute against the stress rating: rho 0.54 (0.25 to 0.76) on 40 flights. Pulse from the face: not measurable in any segment of any session.

## 4. What stays out of the report

- Software, models and papers of Russian origin: HSEmotion and EmotiEffLib with every number measured on them (notes 01 and 05), and the sources marked as such in the surveys.
- Images of KDEF (its terms do not allow publishing them). RAVDESS and SWELL-KW are under non-commercial licences; UBFC-rPPG faces only of the subjects whose consent allows display.
- Recordings, faces and answers of the second pilot.
- The numbers of the first plan (browser and CoreML latencies of 6 Dec, WebAssembly latencies of 7 Dec): they belong to a route that was dropped.
- Numbers that no result file holds, until they are computed again (list in 08, check entry, item 10).
- Literature claims that the notes mark as read in the abstract only, from a search result or from memory, until the source is opened. In the reference pool these are the entries marked [A] and [S]; in notes 06 and 07 the claims quoted from the long surveys.

## 5. Decisions that are the author's

1. Flight 42 stays in the data by the author's decision, but most of it was flown on the keyboard (08, check entry, item 7).
2. Two rules written in the journal as applied are not in the analysis: the wrong altitude answers of session 1 that the D-pad caused, and scoring the holds of session 1 again with the 6 s limit (08, check entry, item 9). They touch the bad answers and the correlations by flight, not the prediction of hits.
3. The figures of the analysis (eight, in English and Ukrainian) wait for the author's validation and are not committed.
4. The score fell from 0.74 to 0.70 as the new routes were added, most of it in the face signals (0.70 to 0.65). A fit and test per route would show whether the signals weakened or the mix got harder; not done.
5. The test across days, the pulse test with a lamp and the signs in the analysis of errors were planned and not done (08, check entry, item 12); the report either reports them as not done or they are done first.
6. What the system is called in the report and in the diagrams. Note 04 proposed «Монітор стану оператора»; what was built records and analyses after the session and does not monitor live.

## 6. Corrections after the check of the report (20 Dec 2026)

A check of the finished report against the files found these slips in the notes and in the first text; the report now carries the corrected values.

1. The model sample is 48 attempts with video, not the 36 measured flights: 36 measured flights, 3 restarted attempts of flights 13 and 14 (session 1, old rule), 4 practice flights and 5 drill attempts; 6 382 clean moments, 302 before a hit. The analysis does not filter by phase.
2. The eight sessions gave 50 attempts and 148.5 min. The folder holds 54 attempts and 167.3 min because of four free flights (18.8 min), two of them without video.
3. The level alone gives AUC 0.50 on unseen attempts, although the share of moments before a hit grows with the level (3.5 %, 4.4 %, 5.9 %; in-sample AUC 0.56). The 0.50 is deflated by leaving one attempt out: the level is constant within an attempt, and when an attempt with many hits is left out, its hits leave the training data too, so its own level gets a lower predicted rate (held-out prediction against the attempt's own hit share: rho -0.67, -0.96, -0.78 for the three levels). The level carries weak information; the earlier reading 'small against the difference between attempts' was wrong (corrected 21 Dec 2026).
4. The PX4 folder takes about 17 GB after the build (5.4 GB was the clone and the Gazebo environment).
5. `opstate.analysis.ratings` (exploratory): of 68 pairs of a face signal and a rating over 40 flights, three pass the Bonferroni correction (blink rate with NASA-TLX, rho -0.63, and with arousal, -0.52; the sadness probability of mini-Xception with arousal, 0.61).
6. The launch script of the simulator is in the repository (`experiment/sim/px4-sim.sh`).
