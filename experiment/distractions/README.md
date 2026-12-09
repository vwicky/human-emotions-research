# Distractions during measured flights

Status: proposal of 10 Dec 2026, waiting for the author's decisions (section 6).

Distractions are secondary tasks and events that a real UAV operator meets during a mission: vehicle warnings, radio calls, airspace advisories, changes of the mission and things to spot through the camera. They raise the load in a controlled, logged way, so that flight errors and the operator's signals can be compared with a known cause.

## 1. Principles

1. Real-like. Every distraction copies something that happens in real UAV operations, uses the same channel (ground station warning, radio call, camera view) and asks for the same kind of response.
2. Measurable. Each one has a defined onset, a required response and a rule for success, so the response time and the outcome are computed, not judged.
3. Logged. Every event is written to the session log with the host clock, next to the webcam, gamepad and flight data.
4. Safe for the flight logic. A distraction never takes the drone out of the operator's control by surprise, unless that is the stated purpose of the event type (see D7, optional).
5. Randomised. Times and types are drawn per flight from the level's schedule, with a minimum gap, so the operator cannot predict them.

## 2. Catalogue

| ID | Name | Channel | What happens | Required response | Success rule |
|---|---|---|---|---|---|
| D1 | Low battery warning | PX4 → QGroundControl (real vehicle warning, spoken by QGC) | the simulated battery is drained faster, PX4 raises its low battery warning | acknowledge with the "ack" key, keep flying | acknowledged within 10 s |
| D2 | Altitude report request | radio call from "mission control" (spoken + shown in the app) | "Drone one, report altitude" | press the key of the matching altitude band (for example 1: below 5 m, 2: 5 to 10 m, 3: above 10 m) | band matches telemetry at the moment of the answer; answered within 10 s |
| D3 | Airspace advisory | radio call | "Manned aircraft north of you, descend below 5 metres" (or "climb above 10") | change height as told and hold it | telemetry inside the band within 8 s and held for 5 s |
| D4 | Hold instruction | radio call | "Hold position for five seconds" | stop and hover | horizontal speed below 0.5 m/s within 4 s, held 5 s |
| D5 | Mission change | radio call | "Skip gate five" or "Fly gate four again" | change the route | from the gate log: the skipped gate is not passed, or the repeated gate is passed again |
| D6 | Target spotting | camera view (Gazebo spawns a coloured marker near the route) | a marker appears for a few seconds within the field of view | press the "spot" key | pressed while the marker is visible; false presses counted |
| D7 | GPS degradation (optional) | PX4 failure injection → QGC | GPS is switched off for some seconds, PX4 falls back to altitude mode and the drone drifts | keep the drone stable by hand, continue when Position mode returns | no crash, distance drifted |
| D8 | Link quality alarm | the app's status panel (MATB-style system monitoring) | the radio link indicator turns red | press the "ack" key | acknowledged within 10 s; false alarms not counted as errors |

Wind gusts are part of the difficulty level, not a distraction: they act on the drone, not on the operator's attention.

## 3. Schedule per level

| Level | Distractions per flight | Types drawn from | Minimum gap |
|---|---|---|---|
| easy | 0 to 1 | D1, D2, D6, D8 | 30 s |
| medium | 2 to 3 | D1 to D6, D8 | 20 s |
| hard | 4 to 5 | all chosen types | 12 s |

The first distraction comes not earlier than 15 s after takeoff. Onboarding flights include one of each type, so the operator learns the responses before the measured flights.

## 4. What is logged per event

`event_id, flight_id, type, variant, onset_time, channel, prompt_text, required_response, response_time, response_value, outcome (success / wrong / late / missed), flight_state_at_onset (position, height, speed, current gate), notes`

Times use the host clock, the same as all other signals. The log is a table in the session database and is exported as CSV with each flight.

## 5. How each channel is produced

- PX4 events (D1, D7): parameters and failure injection through the MAVLink bridge (`SIM_BAT_DRAIN`, battery warning only, no automatic return; `failure gps off` with `SYS_FAILURE_EN`). QGroundControl shows and speaks the warning as on a real vehicle.
- Radio calls (D2 to D5): the app shows the message in a radio panel and speaks it with the system voice.
- Camera targets (D6): the bridge asks Gazebo to create and remove a small model near the route.
- Status panel (D8): drawn by the app.
- Responses: keys in the keyboard phase; gamepad buttons once the DualSense is used (for example ✕ ack, ○ spot, D-pad for altitude bands).

## 6. Decisions needed

1. Which types to keep. Proposal: D1 to D6 and D8; D7 only if the author wants a hard event that takes control away.
2. Language of the radio calls: English (as in real aviation radio) or Ukrainian.
3. Spoken calls (system voice) or text only. Proposal: spoken and shown, as on a real radio with a message log.
4. Whether distractions are tied to the difficulty level (proposal above) or are a separate factor crossed with wind (more flights needed).
