"""Flight protocol: per-person plan, rating scales and the per-person results table.

Design (decided 10 and 13 Dec 2026, see experiment/protocol/README.md):
- training, logged but not analysed: four short drills on the easy course (flying, alarms, radio,
  targets) with hints on the screen, then four practice flights (easy, medium, hard, hard) like
  the measured ones, with feedback after errors;
- measured flights in triplets: easy, medium and hard once each, in random order inside the
  triplet (randomised block design); the course variant rotates so that over four triplets every
  level is flown on every variant exactly once;
- main operator: 4 triplets in 2 sessions; guest pilot: 2 triplets in 1 session;
- after each practice and measured flight a stress rating and the raw NASA-TLX (none after a
  drill); KSS at the start and end of a session;
- a 2-minute rest recording at the start of each session.
"""
from dataclasses import asdict, dataclass
from datetime import datetime
import csv
import json
from pathlib import Path
import random

LEVELS = ('easy', 'medium', 'hard')
VARIANTS = ('a', 'b', 'c', 'd')
DRILLS = ('Flying', 'Alarms', 'Radio', 'Targets')       # one drill each, on the easy course
PRACTICE_LEVELS = ('easy', 'medium', 'hard', 'hard')
REST_S = 120

# sessions as lists of blocks: 'practice' or a triplet number
PROFILES = {
    'main': {'label': 'Main operator: 4 drills, 4 practice flights, 4 triplets in 2 sessions',
             'sessions': [['training', 1, 2], [3, 4]]},
    'guest': {'label': 'Guest pilot: 4 drills, 4 practice flights, 2 triplets in 1 session',
              'sessions': [['training', 1, 2]]},
}


@dataclass
class PlannedFlight:
    flight: int
    session: int
    phase: str              # drill, practice or measured
    triplet: int | None
    level: str
    course: str
    seed: int
    stage: int | None = None    # number of the drill or practice flight, 1 to 4

    @property
    def rated(self):
        return self.phase != 'drill'

    @property
    def title(self):
        if self.phase == 'drill':
            return f'drill {self.stage}: {DRILLS[self.stage - 1].lower()}'
        return f'practice {self.stage}' if self.phase == 'practice' else f'triplet {self.triplet}'


def make_plan(participant, profile, seed=None):
    """Draws the flight order for one person. The draw is stored, so it is done once."""
    seed = seed if seed is not None else random.SystemRandom().randrange(1_000_000)
    rng = random.Random(seed)
    variants = list(VARIANTS)
    rng.shuffle(variants)
    # triplet t flies level i on variant (t + i) mod 4: four triplets cover all 12 pairs once
    cycles = list(range(4))
    rng.shuffle(cycles)
    flights, number = [], 0
    for s, blocks in enumerate(PROFILES[profile]['sessions'], start=1):
        for block in blocks:
            if block == 'training':
                for i in range(len(DRILLS)):
                    number += 1
                    flights.append(PlannedFlight(number, s, 'drill', None, 'easy', variants[0],
                                                 rng.randrange(100_000), i + 1))
                for i, level in enumerate(PRACTICE_LEVELS):
                    number += 1
                    flights.append(PlannedFlight(number, s, 'practice', None, level,
                                                 variants[i % 4], rng.randrange(100_000), i + 1))
                continue
            t = cycles[block - 1]
            pairs = [(level, variants[(t + i) % 4]) for i, level in enumerate(LEVELS)]
            rng.shuffle(pairs)
            for level, variant in pairs:
                number += 1
                flights.append(PlannedFlight(number, s, 'measured', block, level, variant,
                                             rng.randrange(100_000)))
    return {
        'participant': participant, 'profile': profile, 'plan_seed': seed,
        'created': datetime.now().isoformat(timespec='seconds'),
        'sessions': len(PROFILES[profile]['sessions']),
        'flights': [asdict(f) for f in flights],
    }


# ---------------------------------------------------------------- ratings

STRESS = ('stress', 'Stress', 'How stressed did you feel during this flight?', 'Not at all', 'Extremely')

# raw NASA-TLX (Hart and Staveland 1988), item wording of the NASA paper form, 0 to 100 in steps of 5
TLX = [
    ('mental', 'Mental demand', 'How mentally demanding was the task?', 'Very low', 'Very high'),
    ('physical', 'Physical demand', 'How physically demanding was the task?', 'Very low', 'Very high'),
    ('temporal', 'Temporal demand', 'How hurried or rushed was the pace of the task?', 'Very low', 'Very high'),
    ('performance', 'Performance',
     'How successful were you in accomplishing what you were asked to do?', 'Perfect', 'Failure'),
    ('effort', 'Effort',
     'How hard did you have to work to accomplish your level of performance?', 'Very low', 'Very high'),
    ('frustration', 'Frustration',
     'How insecure, discouraged, irritated, stressed, and annoyed were you?', 'Very low', 'Very high'),
]

# Karolinska Sleepiness Scale (Akerstedt and Gillberg 1990), version with all nine steps labelled
KSS = [
    'Extremely alert',
    'Very alert',
    'Alert',
    'Rather alert',
    'Neither alert nor sleepy',
    'Some signs of sleepiness',
    'Sleepy, but no effort to keep awake',
    'Sleepy, some effort to keep awake',
    'Very sleepy, great effort to keep awake, fighting sleep',
]


def tlx_raw(values):
    """Raw TLX: the unweighted mean of the six subscales."""
    return sum(values[key] for key, *_ in TLX) / len(TLX)


# ---------------------------------------------------------------- storage

class Participant:
    """recordings/<id>/: plan.json, session_<n>.jsonl logs, one folder per flight attempt, flights.csv."""

    def __init__(self, root, participant):
        self.id = participant
        self.dir = Path(root) / participant
        self.plan_path = self.dir / 'plan.json'
        self.plan = json.loads(self.plan_path.read_text()) if self.plan_path.exists() else None

    def create(self, profile, consent):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.plan = make_plan(self.id, profile)
        self.plan['consent'] = consent
        self.plan_path.write_text(json.dumps(self.plan, indent=2))

    @property
    def flights(self):
        return [PlannedFlight(**f) for f in self.plan['flights']]

    def attempts(self, number):
        """Result folders of one flight number, oldest first (a void attempt ends in _void, a restarted
        one in _restarted, a drill flown again in _repeated)."""
        return sorted(self.dir.glob(f'*_f{number:02d}_*'))

    def result(self, number):
        """The valid attempt of a flight: the last one that is not void and has a rating (a drill
        has no rating; it is closed with done.json when the pilot goes on)."""
        for folder in reversed(self.attempts(number)):
            if not folder.name.endswith(('_void', '_restarted', '_repeated')) and (
                    (folder / 'ratings.json').exists() or (folder / 'done.json').exists()):
                return folder
        return None

    def done(self, number):
        return self.result(number) is not None

    def next_flight(self, session=None):
        for f in self.flights:
            if (session is None or f.session == session) and not self.done(f.flight):
                return f
        return None

    def next_session(self):
        f = self.next_flight()
        return f.session if f else None

    def new_folder(self, f):
        stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        return self.dir / f'{stamp}_f{f.flight:02d}_{f.course}_{f.level}'

    def log(self, session, event, **data):
        record = {'host_time': datetime.now().timestamp(), 'event': event, **data}
        with open(self.dir / f'session_{session}.jsonl', 'a') as fh:
            fh.write(json.dumps(record) + '\n')
        return record

    def session_kss(self, session):
        path = self.dir / f'session_{session}.jsonl'
        kss = {}
        if path.exists():
            for line in path.read_text().splitlines():
                r = json.loads(line)
                if r['event'] == 'kss':
                    kss[r['when']] = r['value']
        return kss

    def write_table(self):
        """flights.csv: one row per practice or measured flight that has a valid attempt; plan,
        errors, ratings. Drills are not in the table."""
        rows = []
        for f in self.flights:
            folder = self.result(f.flight)
            if folder is None or not f.rated:
                continue
            summary = json.loads((folder / 'summary.json').read_text()) if (folder / 'summary.json').exists() else {}
            ratings = json.loads((folder / 'ratings.json').read_text())
            kss = self.session_kss(f.session)
            restarted = [a for a in self.attempts(f.flight) if a.name.endswith('_restarted')]
            crashed_before = any(json.loads((a / 'summary.json').read_text()).get('crashed')
                                 for a in restarted if (a / 'summary.json').exists())
            row = {'participant': self.id, **asdict(f), 'folder': folder.name,
                   'kss_start': kss.get('start'), 'kss_end': kss.get('end'),
                   'restarts': len(restarted), 'crashed_before_restart': crashed_before}
            for key in ('ended_by', 'flight_time_s', 'gates_passed', 'gates_missed', 'gate_errors',
                        'mean_gate_offset_m', 'route_dev_mean_m', 'route_dev_max_m', 'jiggle_rate_rms_deg_s',
                        'max_tilt_deg', 'impacts', 'upsets', 'crashed', 'delivered', 'delivery_offset_m', 'delivery_time_s',
                        'landing_distance_m', 'landed_on_pad',
                        'distractions_presented', 'distractions_success', 'distractions_wrong',
                        'distractions_late', 'distractions_missed', 'distractions_unresolved',
                        'distraction_response_mean_s', 'false_responses', 'consequences', 'wind_direction_rad'):
                row[key] = summary.get(key)
            row['stress'] = ratings['stress']
            for key, *_ in TLX:
                row[f'tlx_{key}'] = ratings['tlx'][key]
            row['tlx_raw'] = ratings['tlx_raw']
            rows.append(row)
        if rows:
            with open(self.dir / 'flights.csv', 'w', newline='') as fh:
                writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        return rows


def participants(root):
    root = Path(root)
    return sorted(p.name for p in root.iterdir() if (p / 'plan.json').exists()) if root.exists() else []
