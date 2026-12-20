# UAV operator experiment

| Path | Content |
|---|---|
| [sim/course.py](sim/course.py) | course geometry of five routes. Short: 12 gates, a barn that is flown through, slalom, an alley between two sheds, delivery yard, pads; variants a to d. Long: 40 gates over 1.2 km, two barns, two alleys, a gap between two silos, two slaloms; variants e to h. Hills: the long route on ground with thirteen low round hills (26 of the 40 gates stand on a slope); variants i to l; `ground(variant, x, y)` gives the height of the ground. Tunnel: the hill route with a concrete tunnel of 24.5 m with two bends around gate 37; variants m to p. Signs: the tunnel route with four road signs to pass on the side their arrow shows, on a gravel lane from gate 40 to the delivery yard; variants q to t. Levels easy, medium, hard; on the long and the hill route the level also sets the weather |
| [sim/build_worlds.py](sim/build_worlds.py) | generates the textures and the 12 Gazebo worlds of the short route: course, farm with the delivery yard, hedged meadow, fields, road with power line, trees and hedges, sky dome; the light and the sky for clear, overcast and rain |
| [sim/build_long.py](sim/build_long.py) | the 12 worlds each of the long route, the hill route, the tunnel route and the sign route with their countryside, built with the pieces of build_worlds.py (which calls it); on the hill route the fields are cut into small faces on the hills, and for the physics each hill is tiled with flat slabs |
| [sim/meshes.py](sim/meshes.py) | generated meshes (ground, gable buildings, silos, bales, fences) with textures repeated at real size |
| [sim/fetch_textures.py](sim/fetch_textures.py) | downloads the photo materials of the scenery (ambientCG, CC0) |
| [sim/make_drone.py](sim/make_drone.py) | builds the course drone from PX4's X500: propeller guard instead of propeller collisions, forward camera |
| [sim/install.sh](sim/install.sh) | links the worlds and models into a PX4-Autopilot checkout |
| [sim/director.py](sim/director.py) | wind and gusts on the drone, chase camera, target markers |
| [flight/bridge.py](flight/bridge.py) | MAVLink link, gate tracking, error measures, flight recorder |
| [pilot/console.py](pilot/console.py) | pilot window: first-person or chase view, flight display, radio panel, link indicator, stick and response input |
| [pilot/distractions.py](pilot/distractions.py) | distraction schedule, types and scoring; training drills with hints and feedback |
| [pilot/weather.py](pilot/weather.py) | rain drawn over the camera picture in rain flights: haze, streaks, drops on the lens; `python experiment/pilot/weather.py <picture> <out.png>` draws it over a still picture |
| [pilot/padcheck.py](pilot/padcheck.py) | gamepad check before a flight: sticks and buttons live |
| [pilot/radio.py](pilot/radio.py) | spoken radio calls, message log, link indicator |
| [pilot/sound.py](pilot/sound.py) | synthesised sound of the flight: motor hum that follows the thrust, impact sounds by the material of what was hit; `python experiment/pilot/sound.py` plays a sound check |
| [fly.py](fly.py) | runs one flight |
| [session/app.py](session/app.py) | session window: participant plan, sleepiness, rest recording, flights, ratings |
| [session/protocol.py](session/protocol.py) | flight plan (drills, practice flights, triplets, variant rotation), rating scales, results table |
| [session/webcam.py](session/webcam.py) | camera list by name, lossless session video with a time for every frame, face check |
| [session/simulator.py](session/simulator.py) | starts and stops PX4 with Gazebo for each flight, opens QGroundControl |
| [protocol](protocol/README.md) | flight protocol |
| [distractions](distractions/README.md) | catalogue of distractions |

## Setup

1. PX4-Autopilot with the macOS simulation tools (see notes/08-uav-case.md, "PX4 setup log"). The session window starts the simulator with `~/tools/px4-sim.sh`: copy [sim/px4-sim.sh](sim/px4-sim.sh) there (`cp experiment/sim/px4-sim.sh ~/tools/`). The paths to PX4, QGroundControl and this script are at the top of [session/simulator.py](session/simulator.py).
2. `uv run experiment/sim/fetch_textures.py` (CC0 photo materials and a sky panorama from ambientCG; 72 MB kept, about 190 MB downloaded on a first run, not in git; it must run first, because the build composes the leaf, grass, rut and sky pictures from the downloads), then `uv run experiment/sim/build_worlds.py` and `experiment/sim/install.sh`.
3. Environment with the Gazebo Python bindings of the PX4 setup:
   `uv venv --python <PX4>/Tools/setup/macos/.pixi/envs/default/bin/python3.13 --system-site-packages experiment/.venv`
   and `uv pip install --python experiment/.venv/bin/python pygame-ce pymavlink numpy pyside6-essentials "opencv-python<5" pyobjc-framework-AVFoundation`.
4. Camera access for the app that starts the window (System Settings, Privacy & Security, Camera).

## A session

`experiment/.venv/bin/python experiment/session/app.py`

The window creates or opens the participant's plan and leads through the session (see [protocol](protocol/README.md)). It starts the simulator for every flight by itself and opens QGroundControl; nothing else needs to be started.

## One flight without a session

1. Start the simulator on the chosen world without the Gazebo window: `HEADLESS=1 ~/tools/px4-sim.sh gz_x500_mono_cam course_a_medium`. The Gazebo window slows the simulation to about a tenth of real time on this Mac; the pilot console shows both views.
2. Open QGroundControl (PX4 arms only with a ground station connected).
3. `GZ_IP=127.0.0.1 experiment/.venv/bin/python experiment/fly.py --course a --level medium --participant P01 --flight 5`. A training drill: add `--phase drill --stage 2` (1 flying, 2 alarms, 3 radio, 4 targets) on the easy level; a practice flight with feedback after errors: `--phase practice --stage 1`.

The flight is saved to `recordings/<participant>/<time>_f<flight>_<course>_<level>/`: `flight.json` (settings, wind seed), `telemetry.csv` (about 50 rows/s: position, attitude, rates, sticks, wind, next gate, distance from the route, view), `events.jsonl` (arming, gates, impacts, view changes, PX4 messages, radio calls, distractions), `distractions.csv` and `summary.json` (error measures and distraction results). Telemetry covers the armed time only.
