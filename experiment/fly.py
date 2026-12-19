"""Run one flight on the course: pilot console, distractions, sim director and flight recorder.

Start the simulator with the matching world first (without the Gazebo window, which would slow
the simulation down; the console shows the views), and open QGroundControl:
    HEADLESS=1 ~/tools/px4-sim.sh gz_x500_mono_cam course_a_medium
then
    GZ_IP=127.0.0.1 experiment/.venv/bin/python experiment/fly.py --course a --level medium --participant P01 --flight 5

Training flights (--phase drill or practice with --stage 1 to 4) coach the pilot. Results go to recordings/<participant>/<time>_f<flight>_<course>_<level>/
(not in git). In a session the session window (session/app.py) starts this script with --session
and its own --folder.
"""
import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from flight.bridge import Flight, FlightRecorder, MavLink  # noqa: E402
from pilot.console import Console  # noqa: E402
from pilot.distractions import DRILL_GATES, Context, DistractionManager  # noqa: E402
from pilot.radio import LinkIndicator, Radio  # noqa: E402
from sim import course  # noqa: E402
from sim.director import SimDirector  # noqa: E402

BATTERY_DRAIN_S = 600      # simulated full discharge time: a flight uses 15 to 25 % of the battery
SHORT_ROUTE_M = 318.0      # the route the discharge time was set for; a longer route gets a larger battery
BATTERY_FLOOR_PCT = 50
SDLOG_ARMED_ONLY = 0       # PX4 writes its own flight log (ULog) only while armed (default: from boot)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--course', choices=sorted(course.VARIANTS), default='a',
                    help='a to d: the short route (12 gates); e to h: the long route (40 gates)')
    ap.add_argument('--level', choices=list(course.LEVELS), default='medium')
    ap.add_argument('--participant', default='P00')
    ap.add_argument('--flight', type=int, default=0, help='flight number in the plan (0: outside a plan)')
    ap.add_argument('--seed', type=int, default=None, help='seed of wind and distractions (default: random, logged)')
    ap.add_argument('--out', default=str(HERE.parent / 'recordings'))
    ap.add_argument('--folder', default=None, help='exact result folder (set by the session window)')
    ap.add_argument('--phase', choices=['drill', 'practice', 'measured', 'free'], default='measured',
                    help='drill: one group of events with hints; practice: a full flight with feedback after '
                         'errors; measured: no coaching; free: no task and no events')
    ap.add_argument('--stage', type=int, default=None, help='number of the drill or practice flight, 1 to 4')
    ap.add_argument('--triplet', type=int, default=None, help='triplet number of a measured flight')
    ap.add_argument('--session', action='store_true', help='session mode: no scores shown, closes after landing')
    args = ap.parse_args()

    world = course.world_name(args.course, args.level)
    seed = args.seed if args.seed is not None else int(time.time()) % 100000
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    folder = Path(args.folder) if args.folder else \
        Path(args.out) / args.participant / f'{stamp}_f{args.flight:02d}_{args.course}_{args.level}'
    level = course.level(args.course, args.level)
    # the same share of the battery per flight on the long route as on the short one
    drain = BATTERY_DRAIN_S * max(1.0, course.route_length(args.course) / SHORT_ROUTE_M)

    print(f'connecting to PX4 and Gazebo world {world} ...', flush=True)
    mav = MavLink()
    if not mav.wait_autopilot():
        sys.exit('no PX4 heartbeat on udp 14540: is the simulator running?')
    mav.param_set('SIM_BAT_DRAIN', drain)
    mav.param_set('SIM_BAT_MIN_PCT', BATTERY_FLOOR_PCT)
    mav.param_set_int('SDLOG_MODE', SDLOG_ARMED_ONLY)     # stored by PX4, used from its next start
    mav.param_set('COM_DISARM_LAND', 0.0)     # no auto-disarm: the delivery landing must not end the flight
    plan_shown = mav.upload_plan(args.course)   # the course as a plan on the ground station's map
    director = SimDirector(world, level, seed=seed)
    director.start()

    meta = {
        'participant': args.participant, 'flight': args.flight, 'onboarding': args.phase != 'measured',
        'phase': args.phase, 'stage': args.stage, 'triplet': args.triplet,
        'course': args.course, 'level': args.level, 'world': world, 'seed': seed,
        'route': course.route(args.course), 'route_m': round(course.route_length(args.course), 1),
        'weather': level.weather,
        'gate_opening_m': level.gate_opening, 'wind_mean_ms': level.wind_mean, 'gust_peak_ms': level.gust_peak,
        'wind_direction_rad': director.wind.direction, 'drone_model': director.model, 'started': stamp,
        'plan_on_map': plan_shown,
    }
    recorder = FlightRecorder(folder, meta)
    drill = args.stage if args.phase == 'drill' else None
    # a measured flight is flown once: a crash ends it and is its result (decided 14 Dec 2026)
    measured = args.phase == 'measured'
    flight = Flight(mav, args.course, args.level, recorder, gates_limit=DRILL_GATES.get(drill),
                    crash_ends=measured)
    radio = Radio(recorder)
    link = LinkIndicator(radio.beep)
    console = None
    ctx = Context(mav=mav, tracker=flight.tracker, director=director, radio=radio, link=link,
                  warn=lambda text: console.warn(text), interference=lambda d: console.interference(d),
                  hold=lambda sec, why: console.hold(sec, why), video_lost=lambda sec: console.video_lost(sec),
                  forced_descent=lambda sec: console.forced_descent(sec),
                  coach=lambda what, d: console.coach(what, d), upset=lambda: flight.in_upset)
    distractions = DistractionManager(args.level, args.phase, args.stage, np.random.default_rng(seed + 1), ctx,
                                      recorder, flight.route_length,
                                      gates_end=course.gates_end(args.course) if course.route(args.course) == 'long'
                                      else None)
    console = Console(world, director.model, mav, director, flight, radio, link, distractions,
                      title=f'Pilot console - flight {args.flight}' if args.session else
                      f'Pilot console - course {args.course.upper()}, {args.level}, flight {args.flight}',
                      session=args.session, drill=drill,
                      briefing=drill or (args.phase if args.phase in ('practice', 'free') else None),
                      free=args.phase == 'free', restartable=not measured, weather=level.weather, seed=seed)

    result = {}

    def finish():
        if not result:
            distractions.end(time.time())
            summary = flight.summary()
            summary.update(distractions.summary())
            summary['gate_errors'] = summary['gates_missed'] - len(summary['skipped_gates_instructed'])
            # 'landed': ended by disarming after landing; 'stopped': window closed while airborne or before takeoff
            # 'restart': the pilot restarted the flight (session mode)
            # 'sim_error': the physics failed (impossible speed); a technical end, the flight is repeated
            # 'crashed': the drone stayed flipped in a measured flight; the flight counts as flown
            summary['ended_by'] = ('sim_error' if flight.sim_error else 'restart' if console.restart
                                   else 'crashed' if flight.crash_ended
                                   else 'landed' if flight.finished else 'stopped')
            result.update(summary)
        return result

    try:
        console.run(finish)
    finally:
        director.stop()
        mav.param_set('SIM_BAT_DRAIN', BATTERY_DRAIN_S)
        mav.param_set('SIM_BAT_MIN_PCT', BATTERY_FLOOR_PCT)
    summary = finish()
    records = distractions.records()
    if records:
        fields = list(dict.fromkeys(k for r in records for k in r))
        with open(folder / 'distractions.csv', 'w', newline='') as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)
    recorder.close(summary)
    print(json.dumps(summary, indent=2))
    print('saved to', folder)


if __name__ == '__main__':
    main()
