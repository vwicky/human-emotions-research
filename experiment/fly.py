"""Run one flight on the course: pilot console, sim director and flight recorder.

Start the simulator with the matching world first, for example
    ~/tools/px4-sim.sh gz_x500_mono_cam course_a_medium
then
    experiment/.venv/bin/python experiment/fly.py --course a --level medium --participant P01 --flight 5

Results go to recordings/<participant>/<time>_f<flight>_<course>_<level>/ (not in git).
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from flight.bridge import Flight, FlightRecorder, MavLink  # noqa: E402
from pilot.console import Console  # noqa: E402
from sim import course  # noqa: E402
from sim.director import SimDirector  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--course', choices=sorted(course.VARIANTS), default='a')
    ap.add_argument('--level', choices=list(course.LEVELS), default='medium')
    ap.add_argument('--participant', default='P00')
    ap.add_argument('--flight', type=int, default=0, help='flight number; 1 to 4 are onboarding')
    ap.add_argument('--seed', type=int, default=None, help='wind seed (default: random, logged)')
    ap.add_argument('--out', default=str(HERE.parent / 'recordings'))
    args = ap.parse_args()

    world = course.world_name(args.course, args.level)
    seed = args.seed if args.seed is not None else int(time.time()) % 100000
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    folder = Path(args.out) / args.participant / f'{stamp}_f{args.flight:02d}_{args.course}_{args.level}'
    level = course.LEVELS[args.level]

    print(f'connecting to PX4 and Gazebo world {world} ...', flush=True)
    mav = MavLink()
    if not mav.wait_autopilot():
        sys.exit('no PX4 heartbeat on udp 14540: is the simulator running?')
    director = SimDirector(world, level, seed=seed)
    director.start()

    meta = {
        'participant': args.participant, 'flight': args.flight, 'onboarding': 1 <= args.flight <= 4,
        'course': args.course, 'level': args.level, 'world': world, 'wind_seed': seed,
        'gate_opening_m': level.gate_opening, 'wind_mean_ms': level.wind_mean, 'gust_peak_ms': level.gust_peak,
        'wind_direction_rad': director.wind.direction, 'drone_model': director.model, 'started': stamp,
    }
    recorder = FlightRecorder(folder, meta)
    flight = Flight(mav, args.course, args.level, recorder)
    console = Console(world, director.model, mav, director, flight,
                      title=f'Pilot console - course {args.course.upper()}, {args.level}')
    try:
        summary = console.run()
    finally:
        director.stop()
    summary = summary or flight.summary()
    recorder.close(summary)
    print(json.dumps(summary, indent=2))
    print('saved to', folder)


if __name__ == '__main__':
    main()
