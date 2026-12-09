# UAV operator case

Status: first look 9 Dec 2026, decisions 10 Dec 2026 (section at the end). The literature part is a quick search, not a full survey.

## Idea from the author

Collect webcam (face, landmarks, head pose, emotion, blinks, pulse from the face), keyboard, mouse and application events in a local app. Fly a drone in a simulator as the operator (the author, possibly 2 or 3 friends). Show with simple statistics (correlation, linear and logistic regression) that the collected signals explain flight errors and/or stress. Optionally a small model at the end.

## Closest published work

| Work | What it has | What it lacks |
|---|---|---|
| Wojciechowski, Wojtowicz, Błaszczyk 2025, IJOMEH, UAV simulator, 14 pilots | ECG and respiration against mission difficulty; mean RR 1004 ms (low) vs 859 ms (high) | no camera, no input dynamics |
| "The eyes and hearts of UAV pilots", arXiv 2210.14910 (2022) | real flights, gaze, HRV, frontal camera | field, wearables |
| UAV operator fatigue from face, Electronic Research Archive 31(1), 2023 | own dataset, head pose, eye and mouth ratios, SVM, about 97 % | fatigue only, no errors |
| Mental workload for pilot-UAV teaming, PMC8417701 (2021) | physiological workload estimation, 14 people | wearables |
| Stress profile of RPA crews, 2 h mission, PMC5949534 (2018) | autonomic stress during a long mission | wearables |
| MOCAS, IEEE TAC 2025, arXiv 2210.03065 | 21 people, webcam face video, mouse, wearables, NASA-TLX, CCTV monitoring of robots | not flying; EULA access, 722 GB |
| RW4T (2024, HRI) | simulated drone tasks, chest sensor, eye tracker, workload, performance | no face video found |

No study found that uses only a webcam plus keyboard, mouse and window events against simulator flight errors. This is the gap the case can fill.

## Simulator candidates

| Option | Cost | Realism | Error data | Notes |
|---|---|---|---|---|
| PX4 SITL + jMAVSim or Gazebo + QGroundControl | free, open | real autopilot and real ground station | full telemetry over MAVLink (pymavlink, MAVSDK): position, attitude, deviation from route, crashes | QGC flies with gamepad or on-screen sticks; build on this Mac needs a check |
| Own browser drone task | free | low to medium | anything we log | full control of difficulty, simplest to link with the app |
| OpenMATB 1.5 | free, open | abstract aircraft operator multitask | built-in performance logs | standard workload research tool, not a drone |
| Closed FPV sims (Liftoff, Uncrashed, DRL) | paid | high | none, screen only | not suitable for error logging |

## Methodological points to settle

- Difficulty must be imposed and randomised in blocks, so errors vary for a known reason and not with learning or time of day; a practice phase first.
- If the drone is flown with the keyboard, keyboard features are the control itself (circularity). Fly with a gamepad and keep keyboard and mouse for ground-station or secondary tasks.
- One person: single-case design, block-level statistics, randomisation tests; friends as a small replication.
- Shared clock between the app and the simulator log.

## Decisions (10 Dec 2026)

1. Role in the work. The UAV case gives the work its purpose: the review and the app lead to a check on one concrete task that the collected signals explain operator errors and stress. Simple statistics (correlation, linear and logistic regression), a small model only if time remains.
2. Related work. The papers in the table above go into the related work section, including the result that heart rate rises with mission difficulty (Wojciechowski et al. 2025).
3. Simulator. PX4 SITL with QGroundControl. The author gave full permission to install and set it up. Flight data is read over MAVLink.
4. Controls. The drone is flown with a PS5 DualSense gamepad. Keyboard, mouse and application events are still collected by the app.
5. Feature sets. The app collects the full set F: webcam (face expression, emotion, fatigue signs, head and upper body pose, pulse from the face), gamepad, keyboard, mouse, applications. The UAV case uses the subset F_UAV, made of all webcam features and the gamepad log. Keyboard and mouse are kept out of the case analysis because they are not the control there.
6. Protocol. Onboarding first: 3 to 4 flights per person, logged but excluded from the analysis, so learning is not mistaken for load. Measured flights start from the 5th flight. Difficulty is imposed and randomised across measured flights; the levels and the number of flights are fixed in the protocol design.
7. Targets. Errors: crashes, distance from the route, drone jiggle (attitude and position oscillation), missed gates, time to finish. Second target: the operator's own stress rating after each flight.
8. Participants. The author as the main operator, 2 to 3 friends as a small replication, about 3 to 4 people in total. Consent is collected; videos are recorded without sound and stay local; only numbers and the author's own face appear in the report.
9. Clock. One shared time base for the app and the simulator log (to be checked in the PX4 setup).
10. Deadline. The 13 Dec date is not binding; the work follows the plan above (open question D1 closed).

## Decisions on the app (10 Dec 2026)

1. The app becomes a local cross-platform Python application instead of a browser app. Reason: it has to bridge to the open-source flight software (MAVLink), and one Python program for the webcam, input capture and the bridge is simpler.
2. A small Python bridge reads PX4 telemetry over MAVLink.
3. The app gets a flight session mode: onboarding flights, measured flights, a stress rating after each flight.
4. GUI: PySide6 (Qt), with its own style sheet so it does not look like a default Python window.
5. Signals are kept separate by source and never merged into one score: webcam (pose, face landmarks, emotions, fatigue signs, pulse with a quality mark) and gamepad (stick and button streams).

## PX4 setup log

- 10 Dec 2026. This Mac: Apple M5 Max, 48 GB, macOS 27.2, Python 3.14 (all needed libraries have wheels for it). PX4 docs: macOS (Apple Silicon) is a supported development environment with Gazebo Harmonic installed by `Tools/setup/macos.sh --sim-tools` through pixi (conda-forge); jMAVSim is no longer listed; SIH is a headless alternative. Difficulty candidate: the Gazebo `windy` world (`make px4_sitl gz_x500_windy`) or own worlds with set wind.
- QGroundControl 5.1.5 (notarized, Developer ID) installed in `~/tools/qgc/QGroundControl.app`. PX4-Autopilot cloned into `~/tools/PX4-Autopilot` (2.9 GB with submodules).
- PX4 version: the main branch pinned at commit `84eb51320a` (9 Dec 2026, `v1.18.0-beta1-1974`), not the v1.18.0 release. Reason: v1.18.0 installs Gazebo from Homebrew, which its own maintainers replaced with a locked conda-forge environment (pixi) because Homebrew updates kept breaking Gazebo's dependencies; the pixi route is the one PX4 CI tests on Apple Silicon. Setup: `ulimit -S -n 2048; ./Tools/setup/macos.sh --sim-tools`, log in `~/tools/px4_setup.log`. XQuartz (Gazebo display) needs the author's admin password.
