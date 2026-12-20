# Distractions during measured flights

Status: decided 10 Dec 2026 (section 6); schedule scaled and training added 13 Dec 2026 (sections 3 and 3b).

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
| D4 | Hold instruction | radio call | "Hold position for five seconds" | stop and hover | horizontal speed below 0.5 m/s within 6 s, held 5 s |
| D5 | Mission change | radio call | "Skip gate five" or "Fly gate four again" | change the route | from the gate log: the skipped gate is not passed, or the repeated gate is passed again |
| D6 | Target spotting | camera view (Gazebo spawns a coloured marker near the route) | a marker appears for a few seconds within the field of view | press the "spot" key | pressed while the marker is visible; false presses counted |
| D7 | GPS degradation (optional) | PX4 failure injection → QGC | GPS is switched off for some seconds, PX4 falls back to altitude mode and the drone drifts | keep the drone stable by hand, continue when Position mode returns | no crash, distance drifted |
| D8 | Link quality alarm | the app's status panel (MATB-style system monitoring) | the radio link indicator turns red | press the "ack" key | acknowledged within 10 s; false alarms not counted as errors |
| D9 | Video interference | the camera view (analog video dropout) | the picture turns to static and blur for 1 to 4 s; the flight display stays readable | keep the drone steady, report with the "ack" key | acknowledged within 5 s after the picture returns (an ack during the interference also counts) |

Wind gusts are part of the difficulty level, not a distraction: they act on the drone, not on the operator's attention.

## 3. Schedule per level

| Level | Distractions per flight | Types drawn from | Minimum gap along the route |
|---|---|---|---|
| easy | 1 to 2 | D1, D2, D6, D8 | 60 m |
| medium | 3 to 4 | D1, D2, D4, D5, D6, D8 | 35 m |
| hard | 6 to 7 | D1, D2, D4, D5, D6, D8 | 20 m |

Video interference (D9) is drawn on top of this: 0 to 1 events on easy, 1 to 2 on medium, 2 to 3 on hard, each at least 12 m of route away from any other event. When a hard flight gets more events than there are types, the extra ones repeat a type other than D1 (the battery fails once per flight).

Events are placed along the route, not on the clock (decided 13 Dec 2026 with the author). Each event gets a point of the route, drawn at random between 5 % and 80 % of its length (16 to 254 m of 318 m; the gates end at 78 %), and starts when the pilot reaches that point. The reason: in the first gamepad flights the author flew the course in about 90 s, far faster than with the keyboard, and events planned on the clock for later never came (the low battery alarm of drill 2, the second hold call of drill 3). With events on the route every pilot gets the same events of a flight whatever the speed, so the number of events depends on the level only; the time between events then differs between pilots and is logged. Route progress is computed by the flight bridge: the leg follows from the gates already settled (and the delivery), the place on the leg from the drone's position projected on it; it never decreases and is written to the telemetry as `route_m`. Two events start at least 5 s apart, so a fast pilot does not get two at once. A target shown again after a miss (section 3a) comes by time, 8 s later. Only one radio exchange (D2 to D5) runs at a time; the next one waits.

On the hill route (added 20 Dec 2026) every height in an event is the height above the ground under the drone, which is what the pilot window shows as ALT: the bands of the altitude call (D2), the limit of the traffic advisory (D3), the floor of the forced descent and the height of the markers to spot (D6).

On the long route and the hill route (added 20 Dec 2026, see the protocol) the same schedule is used with the counts multiplied by the length of the route over 318 m, so the number of events per metre is the same: 4 to 8 on easy, 11 to 15 on medium, 23 to 27 on hard, and 0 to 4, 4 to 8 and 8 to 11 video interferences. The events lie between 5 % of the route and shortly after its last gate (93 %), with the same smallest distances between them; the points are drawn directly with these distances, because drawing whole schedules until one fits almost never succeeds for so many events.

## 3a. Consequences in the flight

Decided 10 Dec 2026 by the author after free flights in which distractions were simply ignored: an unanswered (or wrongly answered) distraction has an effect on the flight, as it would in a real operation. The miss is still recorded as the outcome; the consequence is logged as its own `consequence` event and counted in the flight summary (`consequences`).

| Distraction | Trigger | Consequence |
|---|---|---|
| D1 low battery | not acknowledged within 10 s | forced descent: Land mode for 4 s (stops above 1.5 m, never lands the drone), banner BATTERY CRITICAL |
| D2 altitude report | no answer within 12 s, or a wrong band | Control: "No reply (or: altitude does not match). Hold position."; control hold: the pilot's sticks are locked for 5 s, the drone hovers |
| D4 hold position | not holding 9 s after the call | Control: "I say again, hold position."; control hold 5 s |
| D5 skip gate | the closed gate is flown through | Control: "Gate N was closed. Hold position."; control hold 5 s |
| D6 target | not marked while visible | Control: "Target missed. Look again."; the target is shown once more 8 s later |
| D8 link alarm | not acknowledged within 10 s | link lost: no picture for 3 s |
| D9 video interference | not reported within 5 s after the picture returns | link lost: no picture for 3 s |

The pilot's own stick input is logged during a control hold, so the attempts to move are visible in the data.

## 3b. Training

Decided 13 Dec 2026 by the author after the first gamepad flights, in which no distraction was answered because the responses were not yet known. Training comes before the measured flights and is not analysed.

Four drills on the easy course, each about 1 to 2 minutes, teach one group of events:

| Drill | Content | Events (point of the route, m; h: with a hint) |
|---|---|---|
| 1. Flying | take off, gates 1 to 3, back to the H pad | none |
| 2. Alarms | link alarm, video interference, low battery | D8 h 20, D9 h 55, D1 h 90, D8 125, D9 160 |
| 3. Radio | altitude report, hold position, skip a gate | D2 h 20, D4 h 60, D5 h 100, D2 140, D4 180 |
| 4. Targets | target marker | D6 h 20, D6 h 60, D6 100 |

Before the take-off of a drill or practice flight the pilot window shows a briefing: what will happen, how each event looks and what answers it, with the buttons of the device in use (for the altitude report: "the D-pad: DOWN if ALT is below 3 m, RIGHT if it is 3 to 5 m, UP if it is above 5 m. Example: ALT 4.2 m, press RIGHT"). It disappears at take-off.

An event with a hint shows a panel below the alert banner with what happened and which button answers it, named for the device in use (for example "LINK ALARM (top right, beeping). Acknowledge it: press RB"); the panel stays until the event is settled. The hint of the altitude report names the answer for the height the drone has at that moment ("ALT is 4.2 m now: press D-pad RIGHT"). The later events of a drill come without a hint. Every event of a drill is followed by feedback: CORRECT with the response time, or TOO LATE, WRONG or MISSED with a one-line reminder of the response. The consequences of section 3a apply in drills too. When all events are settled the banner says DRILL COMPLETE and the pilot lands; a drill can be flown again from the session window, and the earlier attempt is kept with the suffix `_repeated`. No ratings are asked after a drill.

Then four practice flights like the measured ones (easy, medium, hard, hard), with ratings. The first three show every type between them (flight 1: D8, D2, D9; flight 2: D6, D4, D1, D9; flight 3: D5, D2, D6, D8, D4 and D9 twice), the fourth is drawn like a measured hard flight. There are no hints; feedback appears only after an error. Measured flights have no coaching at all.

## 3c. Countdown

Added 13 Dec 2026 at the author's request, after a video interference was reported about one second too late. While an event is open, a box at the right edge of the pilot window counts the seconds left until its consequence (red for the last three): ANSWER for the alarms and the altitude report (10 or 12 s), REPORT for the 5 s after the picture has returned from an interference, STOP for the 9 s after a hold call and HOLD for the 5 s the drone has to stay still. The target (D6) has no countdown, because noticing it is the task, and neither has the closed gate (D5), which has no time limit. The countdown is shown in all flights, training and measured, so the task is the same in both. It makes an open event hard to overlook, so for the events with a countdown the response time carries more information than the count of misses.

## 4. What is logged per event

Each flight folder gets `distractions.csv` and matching `distraction` lines in `events.jsonl`: index, type, variant, prompt, required response, planned point of the route, issued time, onset time (when the operator can perceive it), response time, response value, outcome, and the flight state at onset (position, height, speed, next gate, view). Outcomes: success, wrong, late (right response after the deadline), missed, unresolved (D5 when the flight ended before the gate), not_presented. Answers given with no open distraction are logged as `false_response`. Radio calls and read-backs are logged as `radio_call` and `radio_reply`.

Times use the host clock, the same as all other signals. The flight summary adds the counts per outcome, the mean response time, the number of false responses (in total and by kind, section 4a) and `gate_errors` (missed gates without the ones skipped on instruction).

## 4a. Changes after the first full session (14 Dec 2026)

Decided with the author after his session 1 (63 min, 14 flights).

Hold limit. The time allowed to stop after "Hold position" (D4) is 6 s instead of 4 s. In that session 5 of 7 holds were late with stopping times of 4.5 to 9.1 s: from 6 m/s in a wind of 5 to 6 m/s the drone needs 3 to 4 s to stop, and a gust pushes the speed over 0.5 m/s again. The consequence still comes 9 s after the call. Flights recorded under the old limit are scored again from `response_time_s`, which is the time to the stop and does not depend on the limit.

False presses by kind. A press that answers nothing was counted as one number, but of the 86 such presses of that session (all attempts) only 9 were false alarms: 44 came while the drone lay flipped after a crash, 22 were another event's button and 11 were second presses. Each `false_response` event now has a `context`, and the summary has one count per kind next to the total:

| Context | Summary field | Meaning |
|---|---|---|
| `alarm` | `false_alarm` | nothing was open and the drone was under control: a false alarm in the strict sense |
| `wrong_button` | `false_wrong_button` | an event was open, but another button answers it (for example acknowledge pressed on an altitude or hold call) |
| `after_event` | `false_after_event` | within 3 s after an event was settled: a second press or a late answer |
| `upset` | `false_upset` | the drone was tilted beyond 70 degrees and not yet recovered: the pilot tries every button after a crash |

The order of the checks is upset, wrong button, after event, alarm. Earlier recordings are classified the same way from their event logs.

## 5. How each channel is produced

- D1: at the start of a flight the bridge sets PX4's simulated battery to a slow drain (`SIM_BAT_DRAIN` 600 s, floor `SIM_BAT_MIN_PCT` 50 %). At the onset the floor drops to 10 % (above the critical 7 %, below the low 15 %) and the drain to 10 s, so the charge crosses 15 % within seconds; PX4 raises its low battery warning, QGroundControl speaks it, the console shows LOW BATTERY. `COM_LOW_BAT_ACT` stays 0 (warning only). The onset is the moment the reported charge reaches 15 %.
- D2 to D5: calls from "Control" to "Drone one", spoken with the macOS voice Samantha after a short squelch noise and shown in the radio panel with time stamps (newest highlighted). Read-backs of the operator are shown as "YOU". On a system without `say` the calls are shown only.
- D3: climb above 6 m or descend below 2 m (random), held 5 s; then "traffic clear, resume own navigation".
- D4: hold position, horizontal speed below 0.5 m/s for 5 s; then "resume own navigation".
- D5: skip the gate after the next one; not issued when fewer than two gates remain.
- D6: the sim director places a magenta sphere 12 to 20 m ahead of the drone, up to 4 m to the side, 1 to 4 m high, removed after 6 s.
- D8: the console's LINK indicator falls from 85 to 98 % to 20 to 32 %, turns red, blinks and beeps every 2 s until acknowledged.
- D9: the console draws the camera picture strongly blurred (shrunk to 1/28 and enlarged), covered with grey static and torn horizontal bands, with a 0.2 s fade in and out; the flight display, radio panel and indicators stay on top. It costs about 3 ms per drawn frame and does not touch the simulation. Separate from D8 by decision, so the two effects can be told apart in the data.

Responses:

| Action | Keyboard | Gamepad (Xbox layout) |
|---|---|---|
| acknowledge (D1, D8, D9) | Space | RB or A |
| spot a target (D6) | F | LB or B |
| altitude band 1 (below 3 m), 2 (3 to 5 m), 3 (above 5 m) (D2) | 1, 2, 3 | D-pad down or left, right, up |

The shoulder buttons were added after the first gamepad flight (13 Dec 2026): with both thumbs on the sticks the pilot pressed no face button during the flight and all five distractions were missed. Button presses before the drone is handed to the pilot are logged as `button_test`, not as false responses.

Code: [pilot/distractions.py](../pilot/distractions.py) (schedule, types, scoring) and [pilot/radio.py](../pilot/radio.py) (radio panel, voice, link indicator).

## 6. Decisions (10 Dec 2026)

1. Types kept: D1 to D6 and D8. D7 (GPS degradation) is not used.
2. Radio calls are in English, as in real aviation radio.
3. Radio calls are spoken by the system voice and shown in the app's radio panel with a message log.
4. Distractions are tied to the difficulty level (schedule in section 3), not a separate factor.
5. Added later the same day at the author's request: D9 video interference, at random times, reported by the pilot with the acknowledge key (not tied to the link alarm).
6. D3 (airspace advisory) dropped the same evening by the author after flying it: ignoring the call had no effect on the flight, so it was a call to ignore rather than a task. Its code stays for reference; it is no longer scheduled.
7. Consequences in the flight for unanswered distractions (section 3a), decided by the author after free flights.
