# Flight protocol

Decided 10 Dec 2026 together with the author; training and the course layout extended 13 Dec 2026. Implemented in [../session/protocol.py](../session/protocol.py) (plan, scales, results table) and [../session/app.py](../session/app.py) (session window).

## Design

The randomised unit is the flight. Measured flights come in triplets: easy, medium and hard once each, in random order inside the triplet (a randomised block design). This balances learning, fatigue and time of day across the levels by construction, and it allows a per-person randomisation test over the 6^k possible orders (k triplets), for example Page's L for the ordered hypothesis easy < medium < hard (see notes/07 and its survey, section 3).

The four course variants (a to d, the same route length) rotate with the levels: triplet t flies level i on variant (t + i) mod 4, after a random relabelling of the variants and a random order of the triplets. Over four triplets every level is flown on every variant exactly once, so a variant cannot stand in for a level.

| Plan | Training | Measured flights | Sessions |
|---|---|---|---|
| Main operator (the author) | 4 drills and 4 practice flights (flights 1 to 8) | 4 triplets, 12 flights | 2, on different days: training + triplets 1 and 2, then triplets 3 and 4 |
| Guest pilot (friends) | 4 drills and 4 practice flights | 2 triplets, 6 flights | 1 |

When a plan is flown to the end, the window offers one more session (added 19 Dec 2026, for more data of the same pilot): two further triplets, six measured flights, no training. The rotation of the plan goes on, so triplet 5 flies the level and course pairs of triplet 1 and triplet 6 those of triplet 2, in a new random order and with new seeds for wind and events. The added session is written into `plan.json` (`added_sessions`) and into the session log (`session_added`).

A simulator start that freezes (its log silent for 75 s) is stopped and made again by the window, twice at most; each such new start is written into the session log as `sim_restart` with the flight, the attempt and the last line of the simulator log.

Training (extended on 13 Dec 2026) has two steps. Four short drills on the easy course teach the controls and the responses one group at a time (flying, alarms, radio, targets), with hints on the screen and feedback after every answer; they have no ratings and can be flown again. Four practice flights (easy, medium, hard, hard) are full flights with ratings, with feedback only after an error (see [../distractions/README.md](../distractions/README.md), section 3b). Training may rise in difficulty step by step because it is not analysed: it is logged and excluded, so learning is not mistaken for load. The measured flights keep the random order inside each triplet; a fixed order from easy to hard would rise together with fatigue and practice and could not be told apart from them.

All levels fly the same route (decided 13 Dec 2026): a level changes the gate opening, with it the barn doors and the alley, the wind and the number of events, but not the number of gates or the length of the route, so errors and ratings compare directly across levels.

The flight order is drawn once when the participant's plan is created and stored in `plan.json` with its seed, so it can be shown and checked later.

## The long route (added 20 Dec 2026)

After four sessions on the short route the author knew its four layouts: 31, 23, 17 and 13 impacts in the six measured flights of sessions 1 to 4. A second route was added to bring unknown ground and more load: 40 gates over about 1.2 km (the short one has 12 gates over 318 m), in four layouts e to h made like a to d (as is, mirrored, turned, turned and mirrored). On it stand two barns that are flown through (gates 7 and 26), two alleys between sheds (gates 14 and 35), a gap between two silos (gate 21) and two slaloms of five poles (after gates 10 and 30); the delivery farm comes after gate 40. A flight takes about 9 minutes.

| Level on the long route | Gate opening | Wind (mean, largest gust) | Weather |
|---|---|---|---|
| easy | 3.0 m | none | clear |
| medium | 2.5 m | 3.5 m/s, 3.5 m/s | overcast: grey sky, even light without shadows |
| hard | 2.0 m | 6.0 m/s, 6.5 m/s | rain: dark sky, haze, streaks and drops on the lens in the pilot's picture |

The weather goes with the level and is not a factor of its own: a level stays one bundle of load (opening, wind, events and now weather), the triplet design and the analysis stay as they are, and a separate weather factor would need nine kinds of flight of 9 minutes each. The rain and the clouds load the eyes only; the wind moves the drone. Events are planned as on the short route with the same number per metre of route (so about 3.8 times as many per flight), up to shortly after the last gate; the simulated battery is larger by the same factor.

A session on the long route is one triplet: three measured flights, easy, medium and hard in random order, without training (the author's first three took 278, 330 and 425 s, not the 9 minutes estimated). It is offered next to the short session when a plan is flown to the end. The rotation over the layouts is the one of the plan, counted over the long triplets only, so four long sessions fly every level on every layout once. The short route stays for the training and as its own set of flights; in the analysis a level of the long route is a stratum of its own.

## The hill route (added 20 Dec 2026)

The author asked for ground with hills. The hill route is the long route (the same 40 gates, buildings, slaloms, levels and weather) on land with thirteen low round hills: eight on the route (3 to 5.5 m high, 64 to 100 m across at the foot, slopes up to about 23 % at the foot), one wooded hill inside the loop and four higher ones outside. 26 of the 40 gates stand on a slope; a gate keeps its height above the ground under it. The pads, the buildings on the route and the delivery farm stand on level ground. It is a route of its own (courses i to l), so the long route stays as it was flown in session 5.

What it asks of the pilot: in Position mode PX4 holds the height above the start, not above the ground, so the pilot climbs before a hill and descends behind it; and the gates behind a crest are hidden until the drone is over it. The pilot window shows the height above the ground under the drone (ALT), and the altitude call (D2), the traffic advisory (D3) and the forced descent use this height. Telemetry has a new column `height` (above the ground) next to `z` (above the start); on the other routes the two are equal.

Why round hills: the simulator of this setup cannot collide with a free surface. A triangle-mesh ground stops the physics, and a heightmap lies in the wrong place (bodies hang above it or fall through; tested 20 Dec 2026). A hill is therefore the cap of a ball, a closed formula shared by the picture, the placing of gates, trees and hedges, and the flight program. For the physics a ball itself is not safe either: a box that meets it with a corner falls through, and the drone is made of boxes. So each hill is tiled with flat slabs (8 m on the route, 16 m away from it), within 4 cm of the round form on the route.

A session on the hill route is one triplet, like on the long route, with its own rotation over the four layouts; in the analysis its levels are strata of their own.

## The tunnel route (added 20 Dec 2026)

The author asked for a tunnel as the next element. The tunnel route is the hill route with a concrete tunnel around gate 37 (courses m to p; the hill route stays as it was flown in session 6). The tunnel is 24.5 m long: a way in of 10 m, a straight middle part of 8 m with gate 37 in its middle, and a way out of 6.5 m, joined by two bends of 23.5 degrees, so the way out is not seen from the way in. Inside it is 2 m wider than the gate opening of the level (5.0, 4.5 and 4.0 m) and 4.4 m high; gate 37 stands at 2.5 m instead of 5 m and has no number panel. Each mouth has an orange frame. Right behind the way out the last hill begins, with gate 38 on its slope.

Why there: a crash ends a measured flight, so the tunnel stands late in the route (87 % of its length), where a crash costs little of the flight; and it is the one stretch with level ground and room, between the alley at gate 35 and the last hill. The route turns by 47 degrees at gate 37, and the tunnel takes this turn in its two bends. The wind acts inside the tunnel as outside (as in the barns); events can fall inside it.

A session on the tunnel route is one triplet with its own rotation over the four layouts; in the analysis its levels are strata of their own.

## The sign route (added 20 Dec 2026)

The author asked for road signs to weave between as the next element. The sign route is the tunnel route with four road signs on the way from gate 40 down the last hill to the delivery yard (courses q to t; the tunnel route stays as it was flown in session 7). A gravel lane marks the way. The signs stand on the lane, 9, 18.5, 28 and 37.5 m behind gate 40, so a straight flight is blocked; the first two stand on the slope. Each sign is a board of 0.9 m with a blue disc and a white arrow that points down to the side on which to pass it, left and right in turn (in the mirrored layouts right and left). The pilot window names the next sign and its side.

Unlike the slalom poles, the signs are settled like gates. A sign is settled when the drone crosses the line through it, square to the lane, within 8 m of it: `passed` on the side of the arrow, `wrong_side`, or `over` when it was crossed more than 4.5 m above the ground (the board ends at 3.05 m). A sign that was never crossed is `missed`. Each one is an event `sign` in `events.jsonl` (with the side asked for, the distance to the side and the height), and the summary of a flight has `signs_total`, `signs_passed`, `signs_wrong_side`, `signs_over` and `signs_missed`. The analysis of errors does not use them yet.

Why there: it is the one leg of the route with room (53 m without a gate), and it lies after the last gate, so a crash at a sign costs almost none of the flight. The leg after the delivery was left free for the landing.

A session on the sign route is one triplet with its own rotation over the four layouts; in the analysis its levels are strata of their own.

## Users, free flights and the session window

Added 13 Dec 2026 at the author's request. The session window starts with the username, so recordings of different people cannot be mixed up: the name (letters of any alphabet, digits, hyphen, underscore) is the name of the folder under `recordings/`. A new user confirms the consent to the recording once (`consent.json`). Then there are two ways on:

- Free flight: no task, no radio, no alarms, on the easy course A without wind, to learn the controls. It is recorded like the other flights (webcam video `session_free_<time>.mkv`, flight folder with number 00, log `session_free.jsonl`), has no ratings and can be flown any number of times.
- Recorded session: the plan of the user (drawn at the first start from the chosen profile) with drills, practice flights and measured flights. Besides the two plans of the table above there is a trial plan for checking the whole chain: 30 s of rest and one full flight of the medium level with ratings and the questionnaire.

The window and the questionnaires are in Ukrainian, because the pilots are Ukrainian speakers; the pilot window and the radio stay in English, as aviation radio is. The scales are the author's own translations of the English originals (no validated Ukrainian versions were at hand).

After a recording the window can process it (the extraction of `research/src/opstate/extract/session.py`, about a third of the video's length) and open the report page of the user in the browser (`research/src/opstate/report`); both can also be started from the first page for a user who has recordings.

## One session

0. Camera check: live picture of the built-in camera with the face found, its size and brightness. The camera is chosen by name; the computer's own camera is used, not a phone (an iPhone nearby appears as a Continuity Camera and may even come first in OpenCV's numbering).
1. Sleepiness, Karolinska Sleepiness Scale (KSS, 1 to 9).
2. Rest recording: 2 minutes sitting still in front of a fixation cross. It gives a personal baseline for the webcam signals (pulse, face). The experimenter can cut it short with Esc; that is logged.
3. Flights. Before each flight the window shows the task and the keys, but not the level. The pilot window opens, the pilot takes off, flies gates 1 to 12 in order (gate 4 inside a barn that is flown through from door to door, the slalom, gate 9 in an alley between two sheds), delivers the load in the farm yard (lands within 4 m of the DROP pad and stays 3 s on the ground, then takes off again) and lands on the H pad. PX4's own disarm after landing is switched off (COM_DISARM_LAND 0) so the delivery landing does not end the flight; the pilot window ends the flight 3 s after a landing anywhere else (30 s more are allowed in the yard after the delivery; the banner counts them down and names the keys W and T) and closes by itself.
4. After each practice and measured flight, before any score is shown: a stress rating (0 to 100), valence and arousal (1 to 9) and the six raw NASA-TLX scales (0 to 100 in steps of 5). The scales start without a handle, so no middle value is suggested. Then the flight's scores are shown.
5. After the last flight of the session a short questionnaire: stress and effort of the session as a whole (0 to 100), the kind of event that disturbed most (one of the seven event types, the wind, the course itself, or none), discomfort (eye strain, dizziness or nausea, headache, tension in the hands, none) and a free comment. Saved as `session_<n>_questionnaire.json` and in the session log.
6. KSS again at the end.

Timing (second course layout, to be confirmed by the first full session): a drill takes 1 to 2 minutes, a flight about 3 minutes, the rating about 40 s. Each flight gets a fresh simulator on its own world (started in about 25 s); the next world starts while the pilot rates, so a flight cycle takes about 4 to 5 minutes. Session 1 of the main plan (training and two triplets) takes about 55 to 60 minutes, session 2 about 30, the guest session about 55 to 60.

## Video

Each session has one silent, lossless video that holds the rest and the flights; between them the recording is paused, so the rating pages and any break add nothing to the file (changed 16 Dec 2026; before that the whole session was recorded from the start of the rest to the last KSS). The format is FFV1 in Matroska, 640x480, 30 frames/s, the format of the UBFC-rPPG data the pulse methods are compared on. Lossless, because codec compression is one of the main threats to the pulse from the face (notes/surveys/pulse-accuracy.md). Every frame is stamped with the host clock on arrival and listed in `<video>_frames.csv` (frame, capture number, host time); the frame rate written in the file header is nominal, the real times are in the list. The pauses show as gaps in that list and as `video_pause` and `video_resume` in the session log. The flights and the rest are cut from the video with the times in `session_<n>.jsonl`. No signal is computed during the session; all are extracted afterwards, so the methods can be compared and re-run and the simulator keeps its speed.

Measured on 10 Dec 2026 with the MacBook Pro camera: 30.0 frames/s over 337 s with the simulator flying, no frame lost, about 0.4 GB per minute (about 18 GB for a 45-minute session), a fifth of one CPU core for the encoder.

## Rules

- A measured flight is flown once (decided 14 Dec 2026 with the author, after the first full session). It cannot be restarted: R or X only shows NO RESTART IN A MEASURED FLIGHT and is logged as `restart_refused`. When the drone stays tilted beyond 70 degrees for 3 s (it lies on its side or back and will not fly again), the flight ends by itself: event `crash_end`, a forced disarm, `ended_by` "crashed" and `crash_ended` true in the summary. The flight is rated like any other; the crash is its result, and the events and gates that did not come are counted as not presented and missed. The reason: in the first session one hard flight ended in a crash and was kept as flown, while two others were restarted and flown again with the same events, so the ratings covered different things. Drills, practice flights and free flights keep the restart.
- Restart (drills, practice and free flights): after a crash or a hopeless start the pilot presses R twice (gamepad: X twice) within 2 s; when the drone has stayed flipped for 3 s the pilot window says so (DRONE FLIPPED - X TWICE TO RESTART). The attempt is kept with the suffix `_restarted` (its errors stay in the data), the same flight starts again from the start pad with a fresh simulator and the same settings, and the rating comes once after the final attempt. `flights.csv` gets the number of restarts and whether a restarted attempt had crashed.
- A flight that ends early for a technical reason (simulator, window, a wrong key) is repeated with the same settings; the attempt is kept with the suffix `_void` and the reason. A flight that ends early in the air because of the pilot is kept as flown.
- Esc ends a flight only when pressed twice within 2 seconds.
- Enter switches the pilot window to full screen and back (logged as a `fullscreen` event). The switch takes about half a second, during which the window does not react, so it is best done before take-off.
- QGroundControl must be open (PX4 arms only with a ground station); the session window opens it.
- PX4 writes its own flight log (ULog) only while armed (parameter SDLOG_MODE 0, set by fly.py).

## Files

`recordings/<participant>/` (local, not in git):

| File | Content |
|---|---|
| `plan.json` | plan, seed, consent confirmation |
| `session_<n>.jsonl` | session events on the host clock: start, camera check, KSS, video start, pause, resume and end, rest start and end, flight start and end, ratings, void attempts |
| `session_<n>_<time>.mkv`, `..._frames.csv` | session video and the time of every frame |
| `<time>_f<NN>_<course>_<level>/` | one flight attempt: `flight.json`, `telemetry.csv`, `events.jsonl` (with every gamepad button and keyboard key as a `button` event), `distractions.csv`, `summary.json`, `ratings.json` (a drill or free flight: `done.json` instead), `fly.log` |
| `consent.json`, `session_<n>_questionnaire.json` | the consent of the user; the answers after the session |
| `session_free.jsonl`, `session_free_<time>.mkv` | log and videos of the free flights |
| `extract/`, `report/`, `process.log` | signals extracted from the videos, the report page, the output of the last processing |
| `logs/sim_f<NN>.log` | PX4 and Gazebo output for the flight |
| `flights.csv` | one row per flown practice or measured flight: plan, error measures, distraction results, stress, TLX, KSS of the session; the input of the analysis |

## Scales

- Stress: "How stressed did you feel during this flight?", not at all to extremely.
- Valence and arousal: the two scales of the Self-Assessment Manikin (Bradley and Lang 1994), 9 points, worded without the pictures ("unpleasant to pleasant", "calm to excited"); used per task in StressID, AVCAffe and SWELL-KW. They give the emotion classifiers a self-report to be compared with.
- NASA-TLX, raw (unweighted mean of six subscales; Hart and Staveland 1988, Hart 2006): mental demand, physical demand, temporal demand, performance (perfect to failure), effort, frustration; item wording of the NASA paper form.
- KSS (Akerstedt and Gillberg 1990), version with all nine steps labelled.
