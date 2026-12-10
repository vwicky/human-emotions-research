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
5. Full silent webcam videos of the flights are kept (they do not count against the dataset budget), so signals can be re-extracted later.
6. Signals are kept separate by source and never merged into one score: webcam (pose, face landmarks, emotions, fatigue signs, pulse with a quality mark) and gamepad (stick and button streams).
7. Pilot view (10 Dec): first-person camera streamed into QGroundControl (model `x500_mono_cam`, forward camera 1280x960, 100° field of view; PX4's GstCameraSystem plugin in the Gazebo server config sends H.264 over RTP to UDP 5600, software x264 on this Mac). Checked: the stream arrives (about 160 packets/s on the empty world).
8. Course world (10 Dec, proposal accepted in principle): own Gazebo world in the repo with start pad, numbered gates at different heights, a slalom, landing pad, textured ground; difficulty by wind, gusts and gate size; 3 to 4 course variants of equal length; errors computed by the bridge from the known gate geometry.
9. Distractions (10 Dec): added, real-like and logged; catalogue and open choices in [../experiment/distractions/README.md](../experiment/distractions/README.md).

## Decisions on the flight protocol (10 Dec 2026)

Details in [../experiment/protocol/README.md](../experiment/protocol/README.md).

1. Design: randomised block design. Measured flights in triplets (easy, medium, hard once each, random order inside the triplet); the course variant rotates so that over four triplets every level meets every variant once. Recommended by the survey (notes 07, surveys/load-validation.md section 3): it balances learning and time by construction and supports a per-person randomisation test.
2. Amount: the author flies 4 practice flights and 4 triplets (12 measured flights) in 2 sessions on different days; each friend flies 4 practice flights and 2 triplets in one session.
3. Ratings after every flight, practice included: a stress rating 0 to 100 and the raw NASA-TLX. KSS at the start and end of each session.
4. A 2-minute rest recording at the start of each session as the personal baseline for the webcam signals.
5. Session screens in a PySide6 window, the first part of the monitoring app; webcam recording is added to it later. The pilot window stays as it is.
6. Own choices made while building, open to change: the level is not shown before a flight; scores are shown only after the rating; every flight gets a fresh simulator; technical early ends are repeated with the same settings and the attempt is marked void.

## Decisions on the session video (10 Dec 2026)

1. Format: lossless FFV1, 640x480, 30 frames/s, the format of the UBFC data used for the pulse comparison. Reason: compression raises the pulse error from 1.8 bpm (raw) to 3.4 bpm already at x264 CRF 18 on a still subject (notes/surveys/pulse-accuracy.md). About 0.4 GB per minute.
2. Span: the whole session in one file, from the start of the rest to the last KSS, with a host-clock time for every frame; segments are cut with the session log.
3. Processing: offline only. During a session only video and frame times are saved, after a camera check; all webcam signals are extracted afterwards.
4. Camera: the computer's built-in camera, chosen by name (the author's question: why would a phone be used at all; it should not).

## Decisions after the first free flights (10 Dec 2026)

Questions of the author after flying: a restart button, why QGroundControl shows Zurich, whether the physics are right, better graphics with farms and missions, video interference.

1. Map location: PX4's default world sits at ETH Zurich (47.398, 8.546), where PX4 was developed, and the course worlds had copied it; the simulated GPS and the QGroundControl map follow the world. Moved to an open meadow near Zubra, south-east of Lviv (49.776414, 24.065552, 290 m), picked from satellite tiles of four candidate fields for open space and farm buildings nearby.
2. Restart: a new attempt from the start pad with a fresh simulator; the restarted attempt is kept with its errors; the number of restarts is an extra error measure.
3. Physics, as explained to the author: rigid-body multirotor with the Holybro X500 motor model in Gazebo and the real PX4 controller; Position mode limits speed to 10 m/s and tilt to 35 degrees, which is how operator drones fly; simplified: no ground effect, no battery sag, simple collisions, no damage. In the author's free flight: 90 % of the time below 5.3 m/s, at most 9.2 m/s; the flight ended flipped (178 degrees) after 4 impacts.
4. Scene: own low-poly farm models (barn, silo, hay bales, fences, crop field) and one delivery stop in every course variant (land in the farm yard, wait 3 s, take off and continue), equal in length and difficulty; the frame rate is measured after the change.
5. D9 video interference: random, reported with the acknowledge key, separate from the link alarm (details in experiment/distractions/README.md).

## PX4 setup log

- 10 Dec 2026. This Mac: Apple M5 Max, 48 GB, macOS 27.2, Python 3.14 (all needed libraries have wheels for it). PX4 docs: macOS (Apple Silicon) is a supported development environment with Gazebo Harmonic installed by `Tools/setup/macos.sh --sim-tools` through pixi (conda-forge); jMAVSim is no longer listed; SIH is a headless alternative. Difficulty candidate: the Gazebo `windy` world (`make px4_sitl gz_x500_windy`) or own worlds with set wind.
- QGroundControl 5.1.5 (notarized, Developer ID) installed in `~/tools/qgc/QGroundControl.app`. PX4-Autopilot cloned into `~/tools/PX4-Autopilot` (2.9 GB with submodules).
- PX4 version: the main branch pinned at commit `84eb51320a` (9 Dec 2026, `v1.18.0-beta1-1974`), not the v1.18.0 release. Reason: v1.18.0 installs Gazebo from Homebrew, which its own maintainers replaced with a locked conda-forge environment (pixi) because Homebrew updates kept breaking Gazebo's dependencies; the pixi route is the one PX4 CI tests on Apple Silicon. Setup: `ulimit -S -n 2048; ./Tools/setup/macos.sh --sim-tools`, log in `~/tools/px4_setup.log`. XQuartz (Gazebo display) needs the author's admin password.
- Setup needed two things the script does not do: Command Line Tools 27.2 (Homebrew refused 26.6; installed by the author with `sudo softwareupdate`) and `pkg-config` (`brew install pkgconf`, needed by the GStreamer camera plugin; PX4 CI runners have it preinstalled). Gazebo environment: 2.5 GB. `make px4_sitl` builds 1892 targets in a few minutes.
- Start: `~/tools/px4-sim.sh [gz_x500]`. It keeps the PX4 shell's input open but silent; with input from /dev/null the shell spins and writes tens of MB of prompts per minute.
- MAVLink check (offboard port, `udpin:0.0.0.0:14540`, pymavlink): ATTITUDE 100 Hz, HIGHRES_IMU and GLOBAL_POSITION_INT 50 Hz, LOCAL_POSITION_NED and ODOMETRY 30 Hz, VFR_HUD, ATTITUDE_TARGET, POSITION_TARGET_LOCAL_NED 10 Hz, SYSTEM_TIME 1 Hz. SYSTEM_TIME carries Unix time that matches the host clock, so the bridge stamps every message with the host clock on receipt. Stick input is not streamed by default; PX4 has a MANUAL_CONTROL stream that the bridge can request (MAV_CMD_SET_MESSAGE_INTERVAL), and the flight log (ULog) records `manual_control_setpoint` in any case.
- QGroundControl connects on its own (UDP 14550); PX4 then reports "Ready for takeoff".
- Pitfalls found on 10 Dec: (1) pausing or resetting the world in the Gazebo window stops PX4's sensor data (lockstep); after a reset PX4 reports "No valid data from Accel 0" and must be restarted together with Gazebo. The Gazebo window is only a view for the operator. (2) PX4 arms only with a ground station on its GCS link, so QGroundControl must be running; a GCS heartbeat sent on the offboard port does not count. (3) Other components (gimbal, camera, QGC) also send heartbeats on the offboard port; the bridge must lock on the heartbeat with autopilot PX4 and component 1.
- Keyboard control (no gamepad yet): `~/tools/px4-keyboard.py` (pygame + pymavlink) sends MANUAL_CONTROL at 50 Hz; with `COM_RC_IN_MODE = 1` in SITL PX4 takes it as stick input (`manual_control_setpoint`, data_source 3). Scripted test: takeoff to 2.2 m, Position mode, 3 s of 0.6 stick moved 6.2 m forward and 6.1 m right, climb stick 4.7 m up, landing and disarm. The same pygame tool can read the DualSense later.
- 10 Dec, course built: `experiment/sim/course.py` (single source of the gate geometry for the generator and the bridge), `build_worlds.py` (textures + 12 worlds: variants a to d x easy, medium, hard; route 147.2 m in every variant; 8 gates, 4 slalom poles, start and landing pads, 40 trees and 10 buildings outside the route), `install.sh` (links the worlds into PX4). Start: `~/tools/px4-sim.sh gz_x500_mono_cam course_a_medium`. The first-person stream shows the course (frame decoded with GStreamer `vtdec`).
- Wind: PX4's `windy` world sets a wind vector, but the x500 links do not enable wind, so it has no effect on the drone. The course applies wind and gusts as forces on the drone body through Gazebo's ApplyLinkWrench system, driven by a small "sim director" in Python (Gazebo's own Python bindings in the pixi environment). The same director spawns the D6 targets. Every applied force is logged, so the disturbance is a known cause.
- Gazebo prints "Unable to load Ogre Plugin [.../lib/OGRE-Next]" at start; rendering and the camera still work (harmless).
- 10 Dec, sim director, bridge and pilot console (`experiment/`, see its README). Findings: (1) Gazebo's persistent wrenches add up, and a clear sent with a new wrench is processed after it, so the director sends only the change of the force (tested: +12 N, +12 N lifts the 2.1 kg drone, -24 N releases it). (2) The gz-transport Python bindings keep the interpreter lock during service calls; with subscriptions in the same process this deadlocks, so all service calls (chase camera pose, markers) run in a separate worker process. (3) The drone velocity for the drag force is computed with simulation timestamps; host arrival times bunch up and gave force spikes of 11 N. (4) Wind force: 0.5 x 1.225 x 0.15 m^2 x |v_rel| v_rel on the drone body, applied only when airborne; on the medium level the wind ran 1.8 to 5.1 m/s with forces up to 3.8 N. (5) Fuel houses and gas station render black with ogre2 on macOS; buildings are now own boxes with generated facades; CC0 Fuel oak and pine trees and cones render well. (6) PX4's mono-camera drone sees its own propeller; the course worlds now contain the drone `x500_fpv` (camera 0.20 m forward, 0.34 m up) and PX4 attaches to it with PX4_GZ_MODEL_NAME (airframe 4010). Test flight: gate 1 passed 0.61 m from the centre, both cameras at 30 frames/s, D6 marker visible in the first-person view.
- 10 Dec, speed. The pilot reported heavy lag. Real-time factor (RTF) measurements: 0.10 with the Gazebo window open (it renders the scene a second time and competes with the camera sensors that the lockstep simulation waits for); 0.97 to 0.99 headless. The second, growing cause: every persistent wrench sent by the director stays in Gazebo's list and is summed each physics step; after a few minutes RTF fell to 0.17, and clearing the list brought it back to 0.96 at once. The director now clears the list once a second and sets the current force as one entry. Cameras reduced to 800x600 (drone, own camera link in x500_fpv) and 640x480 (chase); the console scales a frame only when a new one arrives. Result: RTF 0.98 during a full test with both cameras streaming to Python (about 27 frames/s), wind and distractions running. The simulator is started with HEADLESS=1.
- 10 Dec, distractions implemented (D1 to D6, D8) with the radio panel; scripted test with a simulated pilot: D8, D2, D6, D1, D4, D3 success (response 0.8 to 2.5 s), D5 unresolved because the test flight ended before the gate. Details in experiment/distractions/README.md.
- 10 Dec, session mode. The author's first test flight (course A, medium) lasted 29 s and ended on top of gate 1 (impact at 3.8 m, then the landing detector disarmed). It showed two storage problems: the console wrote telemetry for the 7 hours it was open before takeoff (222 MB), and PX4's own log ran from boot (SITL default) and grew to 5.4 GB over the day. Now telemetry is written only while armed and PX4 logs only while armed (SDLOG_MODE 0). Simulator restart measured: ready for takeoff 21 to 28 s after the start, stopped in 0.6 s; the launcher may exit before the Gazebo server, so the stop waits for the whole process group. End-to-end test of the session window with a scripted pilot (takeoff and landing sent on PX4's second MAVLink port): plan, KSS, rest, simulator start, flight, automatic close after landing, rating, results table; the next world was already starting during the rating.
- 10 Dec, session video. OpenCV 4.14 (below 5, as pinned) captures and writes FFV1; the Qt camera module is not in PySide6-Essentials. Finding: OpenCV numbers AVFoundation cameras in the order of their unique IDs, so the author's iPhone (Continuity Camera) was camera 0, ahead of the MacBook Pro camera; it delivered 24 frames/s and black frames while the phone was locked. The window now lists cameras by name (pyobjc AVFoundation, sorted the same way) and selects the built-in one. MacBook Pro camera at 640x480: 30.0 frames/s. End-to-end test with a flight: 337 s of video, 10 100 frames, no gaps, no black frames, 407 MB per minute, maximum frame interval 86 ms. The frame list is flushed every second; closing the window ends the file cleanly (125 of 125 frames decoded in the close test).
- 10 Dec, location, restart, D9. Worlds rebuilt; the simulated GPS reports 49.7764139, 24.0655518, 290.2 m. Found while testing: a crashed test left launcher scripts (`px4-sim.sh` with its `tail`) alive, and the next PX4 hung during start-up; the clean-up now also stops launchers, with patterns that match only the launcher's own command lines. D9 drawing costs about 3 ms per frame; plan check over 500 draws per level: no D9 closer than 8 s to another onset.
- 10 Dec, farm and delivery. Own low-poly models from SDF primitives with generated textures: barn (gable roof from a square prism turned by 45 degrees and two roof slabs), two silos, fences, round hay bales, a gravel yard with the DROP pad; crop-row and wheat fields on the ground tiles outside the course area; five distant farms; the office blocks replaced by farmhouses with tiled roofs. The yard is 14 m west of the route after gate 8 (base layout), open towards the route; the route is now 166.3 m in every variant. Speed with the farm: real-time factor 0.993, drone camera 30.1 frames/s. Delivery rule: on the ground within 4 m of the drop pad for 3 s; PX4's auto-disarm after landing is switched off and the pilot window disarms 3 s after any other landing. Scripted test: touchdown 0.07 m from the drop pad, delivered after 3 s, take-off, landing 0.04 m from the H pad, the flight ended by itself.
- 10 Dec, author's free flight on course A, medium, with delivery and D9. First attempt: QGroundControl had closed, so PX4 refused to arm and the pilot window looked frozen; the restart (R twice) worked. Second attempt: gates 1 to 5 passed, 6 and 7 missed, 8 passed in about 95 s; the yard was overflown at 4.4 m without landing; after 518 s a hit on gate 4 at about 7 m/s made the physics fail (vertical speed 21 771 m/s, frozen state). Added: a physics failure check (speed above 60 m/s or non-finite position ends the flight as `sim_error`, the session marks the attempt void and repeats it), PX4 warnings (severity warning or worse, e.g. arming refusals) shown in the pilot window. QGroundControl closed by itself three times during the day without a crash report; the session window reopens it when PX4 waits for a ground station.
- 10 Dec, scene quality after the author's remarks (overlapping textures, wish for nicer textures and light). Causes: objects were built from overlapping boxes (the barn's gable block shared its end faces with the walls, so the two surfaces flickered), and Gazebo's primitive shapes stretch one texture image over a whole face (one picture per 40 m ground tile). Now: own OBJ meshes (`sim/meshes.py`) with texture coordinates in metres (grass every 3 m, siding 2.5 m, tiles 1.6 m) and each surface only once; CC0 photo materials from ambientCG with colour, normal and roughness maps (Grass004, Gravel043, WoodSiding005, CorrugatedSteel005, Plaster001, RoofingTiles012A, Ground048, ThatchedRoof001A, Planks040), fetched by a script and kept out of git; farmhouses with windows and doors. Pitfalls: Gazebo's renderer caches textures by file name, so maps named alike (color.jpg) all showed the first one (grass); metal materials look black without a sky reflection map, so the steel is almost matt (metalness 0.15). Light: sun from the south-east (the sides seen from the route are lit), warmer sun colour, brighter ambient. Speed unchanged: real-time factor 0.996, drone camera 30.1 frames/s.
