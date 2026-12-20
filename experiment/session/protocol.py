"""Flight protocol: per-person plan, rating scales and the per-person results table.

Design (decided 10 and 13 Dec 2026, see experiment/protocol/README.md):
- training, logged but not analysed: four short drills on the easy course (flying, alarms, radio,
  targets) with hints on the screen, then four practice flights (easy, medium, hard, hard) like
  the measured ones, with feedback after errors;
- measured flights in triplets: easy, medium and hard once each, in random order inside the
  triplet (randomised block design); the course variant rotates so that over four triplets every
  level is flown on every variant exactly once;
- main operator: 4 triplets in 2 sessions; guest pilot: 2 triplets in 1 session; when a plan is
  flown, further sessions can be added to it without training: 2 triplets on the short route
  (19 Dec 2026) or 1 triplet on the long route of 40 gates (20 Dec 2026; a flight took the author 5
  to 7 minutes, and the level also sets the weather), or 1 triplet on the hill route (the long
  route on ground with hills, 20 Dec 2026) or on the tunnel route (the hill route with a tunnel
  around gate 37, 20 Dec 2026) or on the sign route (the tunnel route with four road signs to
  weave between before the delivery yard, 20 Dec 2026);
- after each practice and measured flight a stress rating, valence and arousal and the raw
  NASA-TLX (none after a drill); KSS at the start and end of a session; a short questionnaire
  after the last flight of a session;
- a free flight (no task, no events) can be flown and is recorded at any time, outside the plan;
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
LONG_VARIANTS = ('e', 'f', 'g', 'h')       # the long route, the same four layouts (sim/course.py)
HILL_VARIANTS = ('i', 'j', 'k', 'l')       # the hill route: the long route on ground with hills
TUNNEL_VARIANTS = ('m', 'n', 'o', 'p')     # the tunnel route: the hill route with a tunnel around gate 37
SIGN_VARIANTS = ('q', 'r', 's', 't')       # the sign route: the tunnel route with road signs before the delivery yard
ROUTE_VARIANTS = {'short': VARIANTS, 'long': LONG_VARIANTS, 'hills': HILL_VARIANTS, 'tunnel': TUNNEL_VARIANTS,
                  'signs': SIGN_VARIANTS}
# The session window and the questionnaires are in Ukrainian (decided 13 Dec 2026; the pilots are
# Ukrainian speakers), the pilot window and the radio stay in English. The scales are the author's
# own translations of the English originals; no validated Ukrainian versions were at hand.
DRILLS = ('керування', 'тривоги', 'радіо', 'цілі')       # one drill each, on the easy course
PRACTICE_LEVELS = ('easy', 'medium', 'hard', 'hard')
LEVEL_NAMES = {'easy': 'легкий', 'medium': 'середній', 'hard': 'складний'}

# sessions as lists of blocks: 'training', 'trial' or a triplet number; rest_s: the rest recording
PROFILES = {
    'main': {'label': 'Основний оператор: 4 вправи, 4 тренувальні польоти, 4 трійки у 2 сесіях',
             'sessions': [['training', 1, 2], [3, 4]], 'rest_s': 120},
    'guest': {'label': 'Гість: 4 вправи, 4 тренувальні польоти, 2 трійки в 1 сесії',
              'sessions': [['training', 1, 2]], 'rest_s': 120},
    # a short check of the whole chain: one full flight with events, ratings and the questionnaire
    'trial': {'label': 'Проба: 30 с спокою і один повний політ середнього рівня',
              'sessions': [['trial']], 'rest_s': 30},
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
    route: str = 'short'        # 'short': 12 gates (courses a to d); 'long': 40 gates (e to h); 'hills' (i to l), 'tunnel' (m to p) and 'signs' (q to t): 40 gates

    @property
    def rated(self):
        return self.phase in ('practice', 'measured')

    @property
    def title(self):
        if self.phase == 'drill':
            return f'вправа {self.stage}: {DRILLS[self.stage - 1]}'
        if self.phase == 'practice':
            return f'тренувальний політ {self.stage}'
        if self.phase == 'free':
            return 'вільний політ'
        return f'трійка {self.triplet}' if self.triplet else 'пробний політ'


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
            if block == 'trial':
                number += 1
                flights.append(PlannedFlight(number, s, 'measured', None, 'medium', variants[0],
                                             rng.randrange(100_000)))
                continue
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


EXTRA_TRIPLETS = 2          # an added session: two more triplets, like session 2 of the main operator
LONG_TRIPLETS = 1           # an added session on the long or the hill route: one triplet, three flights of 5 to 7 minutes


def _rotation(plan):
    """The course order and the triplet cycle of a plan, drawn again from its seed as in make_plan."""
    rng = random.Random(plan['plan_seed'])
    variants = list(VARIANTS)
    rng.shuffle(variants)
    cycles = list(range(4))
    rng.shuffle(cycles)
    return variants, cycles


def extend_plan(plan, triplets=None, seed=None, route='short'):
    """Adds one more session of measured triplets to a plan (decided 19 Dec 2026: the author flies
    more sessions for more data). No training and no practice. Returns the new flights.

    Short route: the rotation of the plan goes on, so triplet 5 flies the level and course pairs
    of triplet 1, triplet 6 those of triplet 2, in a new random order and with new seeds for wind
    and events. Long route and hill route (20 Dec 2026): the same rotation on their own four layouts,
    counted over the triplets of that route only, so four triplets of a route fly every level on
    every layout once."""
    if route not in ROUTE_VARIANTS:
        raise ValueError(f'unknown route {route}')
    triplets = triplets if triplets is not None else (EXTRA_TRIPLETS if route == 'short' else LONG_TRIPLETS)
    seed = seed if seed is not None else random.SystemRandom().randrange(1_000_000)
    rng = random.Random(seed)
    variants, cycles = _rotation(plan)
    variants = [ROUTE_VARIANTS[route][VARIANTS.index(v)] for v in variants]
    number = max(f['flight'] for f in plan['flights'])
    last = max((f['triplet'] or 0) for f in plan['flights'])
    # place in the rotation: the triplets of this route flown so far
    done = len({f['triplet'] for f in plan['flights'] if f['triplet'] and f.get('route', 'short') == route})
    session = plan['sessions'] + 1
    added = []
    for k, block in enumerate(range(last + 1, last + 1 + triplets)):
        t = cycles[(done + k) % 4]
        pairs = [(level, variants[(t + i) % 4]) for i, level in enumerate(LEVELS)]
        rng.shuffle(pairs)
        for level, variant in pairs:
            number += 1
            added.append(PlannedFlight(number, session, 'measured', block, level, variant, rng.randrange(100_000),
                                       route=route))
    plan['flights'] += [asdict(f) for f in added]
    plan['sessions'] = session
    plan.setdefault('added_sessions', []).append({
        'session': session, 'seed': seed, 'created': datetime.now().isoformat(timespec='seconds'),
        'triplets': list(range(last + 1, last + 1 + triplets)), 'route': route})
    return added


# ---------------------------------------------------------------- ratings

# every scale: (key, title, question, low end, high end[, lowest value, highest value, step])
STRESS = ('stress', 'Стрес', 'Наскільки сильний стрес ви відчували під час цього польоту?',
          'Зовсім ні', 'Надзвичайно сильний')

# Valence and arousal as in the Self-Assessment Manikin (Bradley and Lang 1994), 9 points, worded
# without the pictures; used per task in StressID, AVCAffe and SWELL-KW.
VALENCE = ('valence', 'Настрій', 'Як ви почувалися під час цього польоту: неприємно чи приємно?',
           '1 дуже неприємно', '9 дуже приємно', 1, 9, 1)
AROUSAL = ('arousal', 'Збудження', 'Наскільки спокійно чи збуджено ви почувалися під час цього польоту?',
           '1 дуже спокійно', '9 дуже збуджено', 1, 9, 1)

# raw NASA-TLX (Hart and Staveland 1988), items of the NASA paper form, 0 to 100 in steps of 5
TLX = [
    ('mental', 'Розумове навантаження', 'Наскільки розумово напруженим було завдання?',
     'Дуже низьке', 'Дуже високе'),
    ('physical', 'Фізичне навантаження', 'Наскільки фізично напруженим було завдання?',
     'Дуже низьке', 'Дуже високе'),
    ('temporal', 'Часовий тиск', 'Наскільки поспішним або квапливим був темп завдання?',
     'Дуже низький', 'Дуже високий'),
    ('performance', 'Успішність', 'Наскільки успішно ви виконали те, що від вас вимагалося?',
     'Ідеально', 'Невдача'),
    ('effort', 'Зусилля', 'Наскільки важко вам довелося працювати, щоб досягти свого рівня виконання?',
     'Дуже малі', 'Дуже великі'),
    ('frustration', 'Фрустрація',
     'Наскільки невпевнено, знеохочено, роздратовано, напружено та прикро ви почувалися?',
     'Дуже мало', 'Дуже сильно'),
]

# Karolinska Sleepiness Scale (Akerstedt and Gillberg 1990), version with all nine steps labelled
KSS_QUESTION = 'Наскільки сонно ви почувалися протягом останніх 5 хвилин?'
KSS = [
    'Надзвичайно бадьоро',
    'Дуже бадьоро',
    'Бадьоро',
    'Досить бадьоро',
    'Ні бадьоро, ні сонно',
    'Є деякі ознаки сонливості',
    'Сонно, але не доводиться докладати зусиль, щоб не заснути',
    'Сонно, доводиться докладати зусиль, щоб не заснути',
    'Дуже сонно, великі зусилля, щоб не заснути, боротьба зі сном',
]

# Questions after the last flight of a session (decided 13 Dec 2026): the session as a whole,
# the hardest kind of event, discomfort and a free comment.
SESSION_SCALES = [
    ('session_stress', 'Стрес за всю сесію', 'Наскільки стресовою була сесія загалом?',
     'Зовсім ні', 'Надзвичайно'),
    ('session_effort', 'Зусилля за всю сесію', 'Наскільки виснажливою була сесія загалом?',
     'Зовсім ні', 'Надзвичайно'),
]
HARDEST = ('hardest_event', 'Що заважало найбільше?', [
    ('D8', 'Тривога зв\'язку'),
    ('D1', 'Попередження про низький заряд'),
    ('D9', 'Перешкоди відео'),
    ('D2', 'Запит висоти від диспетчера'),
    ('D4', 'Команда утримувати позицію'),
    ('D5', 'Закриті ворота'),
    ('D6', 'Ціль (рожева куля)'),
    ('wind', 'Вітер'),
    ('course', 'Самі ворота, комора та провулок'),
    ('none', 'Нічого з переліченого'),
])
DISCOMFORT = ('discomfort', 'Чи відчували ви під час сесії щось із цього?', [
    ('eyes', 'Втома очей'),
    ('dizziness', 'Запаморочення або нудота'),
    ('headache', 'Головний біль'),
    ('hands', 'Напруга в руках'),
    ('none', 'Нічого з переліченого'),
])
COMMENT = ('comment', 'Коментар (за бажанням): що було незрозуміло, що варто змінити?')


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
        self.give_consent(consent)

    @property
    def can_add_session(self):
        """A plan with triplets that is flown to the end can get one more session."""
        return (self.plan is not None and self.next_flight() is None
                and any(f['triplet'] for f in self.plan['flights']))

    def add_session(self, route='short'):
        added = extend_plan(self.plan, route=route)
        self.plan_path.write_text(json.dumps(self.plan, indent=2))
        return added

    # -- consent to the recording: needed before a free flight too, so it has its own file
    @property
    def consent(self):
        path = self.dir / 'consent.json'
        if path.exists():
            return json.loads(path.read_text())
        return (self.plan or {}).get('consent')

    def give_consent(self, consent):
        self.dir.mkdir(parents=True, exist_ok=True)
        (self.dir / 'consent.json').write_text(json.dumps(consent, indent=2))

    @property
    def rest_s(self):
        return PROFILES[self.plan['profile']].get('rest_s', 120)

    def free_flight(self):
        """A free flight: no task, no events; flight number 0, on the easy course A."""
        return PlannedFlight(0, 0, 'free', None, 'easy', 'a', random.SystemRandom().randrange(100_000))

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
                        'distraction_response_mean_s', 'false_responses', 'false_alarm', 'false_wrong_button',
                        'false_after_event', 'false_upset', 'consequences', 'wind_direction_rad',
                        'gates_total', 'route_m', 'weather', 'wind_mean_ms', 'gust_peak_ms',
                        'signs_total', 'signs_passed', 'signs_wrong_side', 'signs_over', 'signs_missed'):
                row[key] = summary.get(key)
            row['stress'] = ratings['stress']
            row['valence'], row['arousal'] = ratings.get('valence'), ratings.get('arousal')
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
    """Users with a plan or a consent to recording (free flights only)."""
    root = Path(root)
    return sorted(p.name for p in root.iterdir()
                  if (p / 'plan.json').exists() or (p / 'consent.json').exists()) if root.exists() else []


def clean_name(text):
    """A username as a folder name: letters (any alphabet), digits, hyphen and underscore."""
    name = ''.join(c if c.isalnum() or c in '-_' else '_' for c in text.strip())
    return name.strip('_')
