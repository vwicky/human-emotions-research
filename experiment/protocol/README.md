# Flight protocol

Decided 10 Dec 2026 together with the author. Implemented in [../session/protocol.py](../session/protocol.py) (plan, scales, results table) and [../session/app.py](../session/app.py) (session window).

## Design

The randomised unit is the flight. Measured flights come in triplets: easy, medium and hard once each, in random order inside the triplet (a randomised block design). This balances learning, fatigue and time of day across the levels by construction, and it allows a per-person randomisation test over the 6^k possible orders (k triplets), for example Page's L for the ordered hypothesis easy < medium < hard (see notes/07 and its survey, section 3).

The four course variants (a to d, the same route length) rotate with the levels: triplet t flies level i on variant (t + i) mod 4, after a random relabelling of the variants and a random order of the triplets. Over four triplets every level is flown on every variant exactly once, so a variant cannot stand in for a level.

| Plan | Practice flights | Measured flights | Sessions |
|---|---|---|---|
| Main operator (the author) | 4 (flights 1 to 4) | 4 triplets, 12 flights | 2, on different days: practice + triplets 1 and 2, then triplets 3 and 4 |
| Guest pilot (friends) | 4 | 2 triplets, 6 flights | 1 |

Practice flights run on easy, easy, medium and hard and introduce the distractions step by step (see [../distractions/README.md](../distractions/README.md)). They are logged and excluded from the analysis, so learning is not mistaken for load.

The flight order is drawn once when the participant's plan is created and stored in `plan.json` with its seed, so it can be shown and checked later.

## One session

0. Camera check: live picture of the built-in camera with the face found, its size and brightness. The camera is chosen by name; the computer's own camera is used, not a phone (an iPhone nearby appears as a Continuity Camera and may even come first in OpenCV's numbering).
1. Sleepiness, Karolinska Sleepiness Scale (KSS, 1 to 9).
2. Rest recording: 2 minutes sitting still in front of a fixation cross. It gives a personal baseline for the webcam signals (pulse, face). The experimenter can cut it short with Esc; that is logged.
3. Flights. Before each flight the window shows the task and the keys, but not the level. The pilot window opens, the pilot takes off, flies gates 1 to 8 in order and the slalom, delivers the load in the farm yard (lands within 4 m of the DROP pad and stays 3 s on the ground, then takes off again) and lands on the H pad. PX4's own disarm after landing is switched off (COM_DISARM_LAND 0) so the delivery landing does not end the flight; the pilot window ends the flight 3 s after a landing anywhere else (30 s more are allowed in the yard after the delivery; the banner counts them down and names the keys W and T) and closes by itself.
4. After each flight, before any score is shown: a stress rating (0 to 100) and the six raw NASA-TLX scales (0 to 100 in steps of 5). The scales start without a handle, so no middle value is suggested. Then the flight's scores are shown.
5. KSS again at the end.

Timing: a flight takes about 1.5 to 2.5 minutes, the rating about 40 s. Each flight gets a fresh simulator on its own world (started in about 25 s); the next world starts while the pilot rates, so a flight cycle takes about 3 to 4 minutes. Session 1 of the main plan takes about 45 minutes, session 2 about 25, the guest session about 45.

## Video

The whole session is recorded from the start of the rest to the last KSS as silent, lossless video: FFV1 in Matroska, 640x480, 30 frames/s, the format of the UBFC-rPPG data the pulse methods are compared on. Lossless, because codec compression is one of the main threats to the pulse from the face (notes/surveys/pulse-accuracy.md). Every frame is stamped with the host clock on arrival and listed in `<video>_frames.csv` (frame, capture number, host time); the frame rate written in the file header is nominal, the real times are in the list. The flights, the rest and the ratings are cut from the video with the times in `session_<n>.jsonl`. No signal is computed during the session; all are extracted afterwards, so the methods can be compared and re-run and the simulator keeps its speed.

Measured on 10 Dec 2026 with the MacBook Pro camera: 30.0 frames/s over 337 s with the simulator flying, no frame lost, about 0.4 GB per minute (about 18 GB for a 45-minute session), a fifth of one CPU core for the encoder.

## Rules

- Restart: after a crash or a hopeless start the pilot presses R twice (gamepad: Square twice) within 2 s. The attempt is kept with the suffix `_restarted` (its errors stay in the data), the same flight starts again from the start pad with a fresh simulator and the same settings, and the rating comes once after the final attempt. `flights.csv` gets the number of restarts and whether a restarted attempt had crashed.
- A flight that ends early for a technical reason (simulator, window, a wrong key) is repeated with the same settings; the attempt is kept with the suffix `_void` and the reason. A flight that ends early in the air because of the pilot is kept as flown.
- Esc ends a flight only when pressed twice within 2 seconds.
- QGroundControl must be open (PX4 arms only with a ground station); the session window opens it.
- PX4 writes its own flight log (ULog) only while armed (parameter SDLOG_MODE 0, set by fly.py).

## Files

`recordings/<participant>/` (local, not in git):

| File | Content |
|---|---|
| `plan.json` | plan, seed, consent confirmation |
| `session_<n>.jsonl` | session events on the host clock: start, camera check, KSS, video start and end, rest start and end, flight start and end, ratings, void attempts |
| `session_<n>_<time>.mkv`, `..._frames.csv` | session video and the time of every frame |
| `<time>_f<NN>_<course>_<level>/` | one flight attempt: `flight.json`, `telemetry.csv`, `events.jsonl`, `distractions.csv`, `summary.json`, `ratings.json`, `fly.log` |
| `logs/sim_f<NN>.log` | PX4 and Gazebo output for the flight |
| `flights.csv` | one row per flown flight: plan, error measures, distraction results, stress, TLX, KSS of the session; the input of the analysis |

## Scales

- Stress: "How stressed did you feel during this flight?", not at all to extremely.
- NASA-TLX, raw (unweighted mean of six subscales; Hart and Staveland 1988, Hart 2006): mental demand, physical demand, temporal demand, performance (perfect to failure), effort, frustration; item wording of the NASA paper form.
- KSS (Akerstedt and Gillberg 1990), version with all nine steps labelled.
