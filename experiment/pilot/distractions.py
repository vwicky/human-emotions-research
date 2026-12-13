"""Distractions during a flight: schedule, the types, their scoring and the training programme.

The catalogue, the schedule per level and the success rules are described in
experiment/distractions/README.md. Every distraction has an onset (the moment the operator can
perceive it), a required response and an outcome: success, wrong, late or missed.
"""
from dataclasses import dataclass, field
import math

# Measured flights. level: (fewest, most, types, minimum gap in s)
SCHEDULE = {
    'easy': (1, 2, ['D1', 'D2', 'D6', 'D8'], 30.0),
    'medium': (3, 4, ['D1', 'D2', 'D4', 'D5', 'D6', 'D8'], 20.0),
    'hard': (6, 7, ['D1', 'D2', 'D4', 'D5', 'D6', 'D8'], 12.0),
}
# D9 (video interference) is drawn separately: (fewest, most) per flight
INTERFERENCE = {'easy': (0, 1), 'medium': (1, 2), 'hard': (2, 3)}
INTERFERENCE_GAP = 8.0  # s between a D9 onset and any other onset
# D3 (airspace advisory) was dropped on 10 Dec 2026 by the author: ignoring it had no effect on the flight
FIRST_ONSET = 15.0      # s after the hand-over to the pilot
WINDOW = 150.0          # s within which onsets are drawn (a flight of the course takes about 3 minutes)
CALLSIGN = 'Drone one'

# Training (decided 13 Dec 2026). Drills teach one group of events each on the easy course:
# (onset s after the hand-over, type, hint shown). An event with a hint shows what happened and
# which button answers it; the later ones of a drill come without it. Every answer gets feedback.
DRILLS = {
    1: [],                                                              # flying only
    2: [(12, 'D8', True), (30, 'D9', True), (50, 'D8', False), (68, 'D9', False), (88, 'D1', True)],   # alarms
    3: [(12, 'D2', True), (36, 'D4', True), (60, 'D5', True), (84, 'D2', False), (108, 'D4', False)],  # radio
    4: [(12, 'D6', True), (30, 'D6', True), (48, 'D6', False)],                                          # targets
}
DRILL_TITLES = {
    1: ('DRILL 1: FLYING', 'Fly through gates 1 to 3, then come back and land on the H pad'),
    2: ('DRILL 2: ALARMS', 'Keep flying the gates. Alarms will appear: answer each one'),
    3: ('DRILL 3: RADIO', 'Keep flying the gates. Control will call you on the radio'),
    4: ('DRILL 4: TARGETS', 'Keep flying the gates. Mark every target marker you see'),
}
DRILL_GATES = {1: 3}    # a drill that uses only the first gates of the course
# Practice flights are full flights; the first three show every type between them, the fourth is
# drawn like a measured flight of its level. No hints, feedback only after an error.
PRACTICE = {1: ['D8', 'D2', 'D9'], 2: ['D6', 'D4', 'D1', 'D9'], 3: ['D5', 'D2', 'D6', 'D8', 'D4', 'D9', 'D9']}

ALT_BANDS = [(-math.inf, 3.0), (3.0, 5.0), (5.0, math.inf)]   # answer keys 1, 2, 3 (on the ground PX4 may report -0.0 m)

# Coaching texts: what happened and what answers it; {ack}, {spot}, {bands} name the buttons of the
# device in use (gamepad or keyboard).
BUTTONS = {
    'pad': {'ack': 'RB', 'spot': 'LB', 'bands': 'D-pad  DOWN below 3 m   RIGHT 3 to 5 m   UP above 5 m',
            'land': 'View button'},
    'keys': {'ack': 'SPACE', 'spot': 'F', 'bands': 'keys  1 below 3 m   2 3 to 5 m   3 above 5 m', 'land': 'L'},
}
HINTS = {
    'D1': ('LOW BATTERY WARNING', 'Acknowledge it: press {ack}'),
    'D2': ('CONTROL ASKS YOUR ALTITUDE  (see ALT, top left)', '{bands}'),
    'D4': ('CONTROL: HOLD POSITION', 'Let go of the sticks and hover until Control says resume'),
    'D5': ('CONTROL: {variant} IS CLOSED', 'Fly around it, not through it, and go on to the next gate'),
    'D6': ('TARGET MARKER AHEAD  (pink ball)', 'Mark it: press {spot} while you can see it'),
    'D8': ('LINK ALARM  (top right, beeping)', 'Acknowledge it: press {ack}'),
    'D9': ('VIDEO INTERFERENCE', 'Report it: press {ack}, at the latest 5 s after the picture is back'),
}
REMINDERS = {
    'D1': 'a low battery warning is acknowledged with {ack}',
    'D2': 'the altitude is reported with the {bands}',
    'D4': 'on "hold position" let go of the sticks until Control says resume',
    'D5': 'a closed gate is flown around, not through',
    'D6': 'a target marker is marked with {spot} while it is visible',
    'D8': 'a link alarm is acknowledged with {ack}',
    'D9': 'video interference is reported with {ack}',
}


def plan(level, phase, stage, rng):
    """Onset offsets (s after hand-over), types and hint flags for one flight."""
    if phase == 'drill':
        return [(float(t), kind, hint) for t, kind, hint in DRILLS[stage]]
    lo, hi, pool, gap = SCHEDULE[level]
    if phase == 'practice' and stage in PRACTICE:
        kinds = [k for k in PRACTICE[stage] if k != 'D9']
        n_noise = PRACTICE[stage].count('D9')
    else:
        n = int(rng.integers(lo, hi + 1))
        kinds = [str(k) for k in rng.choice(pool, size=min(n, len(pool)), replace=False)]
        # more events than types: the extra ones repeat a type, but the battery fails only once
        kinds += [str(k) for k in rng.choice([k for k in pool if k != 'D1'], size=n - len(kinds))]
        n_noise = int(rng.integers(INTERFERENCE[level][0], INTERFERENCE[level][1] + 1))
    times = _draw_times(len(kinds), gap, rng)
    events = list(zip(times, kinds))
    # interference is drawn after the others and kept INTERFERENCE_GAP away from every onset
    for _ in range(n_noise):
        taken = [t for t, _ in events]
        for _ in range(1000):
            t = float(rng.uniform(FIRST_ONSET, FIRST_ONSET + WINDOW))
            if all(abs(t - u) >= INTERFERENCE_GAP for u in taken):
                events.append((t, 'D9'))
                break
    return [(t, kind, False) for t, kind in sorted(events)]


def _draw_times(n, gap, rng):
    if n == 0:
        return []
    for _ in range(5000):
        times = sorted(rng.uniform(FIRST_ONSET, FIRST_ONSET + WINDOW, size=n))
        if all(b - a >= gap for a, b in zip(times, times[1:])):
            return [float(t) for t in times]
    return [FIRST_ONSET + i * gap for i in range(n)]


def feedback(d, device):
    """Coaching line after an event: (text, good). None when there is nothing to say."""
    names = BUTTONS[device]
    rt = '' if d.response_time is None else f' ({d.response_time:.1f} s)'
    if d.outcome == 'success':
        return ('CORRECT: gate skipped' if d.kind == 'D5' else f'CORRECT{rt}'), True
    if d.outcome == 'late':
        return f'TOO LATE{rt}: answer within {d.deadline:.0f} s', False
    if d.outcome == 'wrong':
        what = {'D2': f'WRONG BAND: {d.response_value}', 'D5': f'{d.variant.upper()} WAS CLOSED'}.get(d.kind, 'WRONG')
        return f'{what} - {REMINDERS[d.kind].format(**names)}', False
    if d.outcome == 'missed':
        return f'MISSED - {REMINDERS[d.kind].format(**names)}', False
    return None


@dataclass
class Distraction:
    """Base: one presented distraction and its result."""
    kind: str
    planned: float                       # planned offset after hand-over, s
    index: int = 0
    variant: str = ''
    prompt: str = ''
    required: str = ''
    issued: float | None = None          # host time when it was triggered
    onset: float | None = None           # host time when the operator can perceive it
    response_time: float | None = None   # s from onset to the response
    response_value: str = ''
    outcome: str = ''                    # success, wrong, late, missed, not_presented
    state_at_onset: dict = field(default_factory=dict)
    done: bool = False
    answers_to: tuple = ()               # input actions this distraction takes
    deadline: float = 10.0               # s from onset for a timely response
    give_up: float = 20.0                # s from onset after which it counts as missed
    penalty_at: float | None = None      # s from onset: the consequence fires if there is no answer by then
    penalized: bool = False              # the consequence has fired
    hint: bool = False                   # training: show what happened and which button answers it
    hinted: bool = False

    def start(self, ctx):
        self.issued = self.onset = ctx.now

    def update(self, ctx):
        self._check_penalty(ctx)
        if self.onset is not None and ctx.now - self.onset > self.give_up:
            self.finish(ctx, 'missed')

    # -- consequences in the flight (decided 10 Dec 2026): an unanswered or wrongly answered
    #    distraction has an effect on the flight, so ignoring it is not free
    def consequence(self, ctx):
        pass

    def _check_penalty(self, ctx):
        if (self.penalty_at is not None and self.onset is not None and not self.done
                and ctx.now - self.onset > self.penalty_at):
            self._penalize(ctx)

    def _penalize(self, ctx):
        if self.penalized or ctx.ending:
            return
        what = self.consequence(ctx)
        if what is None:                    # this case has no consequence
            return
        self.penalized = True
        ctx.log('consequence', index=self.index, kind=self.kind, effect=what)

    def respond(self, ctx, action):
        """Return True if the action was taken by this distraction."""
        return False

    def finish(self, ctx, outcome, value=''):
        self.outcome, self.response_value, self.done = outcome, value, True
        if outcome in ('success', 'wrong', 'late') and self.response_time is None and self.onset:
            self.response_time = ctx.now - self.onset
        if outcome in ('missed', 'wrong'):
            self._penalize(ctx)

    def timed(self, ctx):
        return 'success' if ctx.now - self.onset <= self.deadline else 'late'

    def record(self):
        return {
            'index': self.index, 'kind': self.kind, 'variant': self.variant, 'prompt': self.prompt,
            'required': self.required, 'planned_offset_s': round(self.planned, 2),
            'issued': self.issued, 'onset': self.onset,
            'response_time_s': None if self.response_time is None else round(self.response_time, 3),
            'response_value': self.response_value, 'outcome': self.outcome, 'consequence': self.penalized,
            'hint': self.hint,
            **self.state_at_onset,
        }


class LowBattery(Distraction):
    """D1: PX4's own low battery warning (QGroundControl speaks it); acknowledge."""

    def __init__(self, **kw):
        super().__init__(kind='D1', prompt='PX4 low battery warning', required='ack',
                         answers_to=('ack',), penalty_at=10.0, **kw)

    def consequence(self, ctx):
        ctx.forced_descent(4.0)
        return 'forced descent 4 s'

    def start(self, ctx):
        self.issued = ctx.now
        ctx.mav.param_set('SIM_BAT_MIN_PCT', 10.0)   # above critical (7 %), below low (15 %)
        ctx.mav.param_set('SIM_BAT_DRAIN', 10.0)     # the remaining charge falls within seconds

    def update(self, ctx):
        if self.onset is None:
            if 0 <= ctx.mav.state.battery <= 15:
                self.onset = ctx.now
                ctx.warn('LOW BATTERY')
            elif ctx.now - self.issued > 30:
                self.finish(ctx, 'not_presented')
            return
        super().update(ctx)

    def respond(self, ctx, action):
        if self.onset is None or action != 'ack':
            return False
        self.finish(ctx, self.timed(ctx), 'ack')
        return True


class AltitudeReport(Distraction):
    """D2: radio call 'report altitude'; answer with the band key 1, 2 or 3."""

    def __init__(self, **kw):
        super().__init__(kind='D2', prompt=f'{CALLSIGN}, Control. Report altitude.',
                         required='band key 1 (<3 m), 2 (3-5 m), 3 (>5 m)',
                         answers_to=('band1', 'band2', 'band3'), deadline=12.0, penalty_at=12.0, **kw)

    def consequence(self, ctx):
        why = 'Altitude does not match.' if self.outcome == 'wrong' else 'No reply.'
        ctx.radio.call(f'{CALLSIGN}, Control. {why} Hold position.')
        ctx.hold(5.0, 'CONTROL HOLD')
        return 'control hold 5 s'

    def start(self, ctx):
        super().start(ctx)
        ctx.radio.call(self.prompt)

    def respond(self, ctx, action):
        if action not in self.answers_to:
            return False
        band = int(action[-1])
        z = ctx.mav.state.position[2]
        lo, hi = ALT_BANDS[band - 1]
        ctx.radio.reply(f'{CALLSIGN}, altitude band {band}.')
        if lo <= z < hi:
            self.finish(ctx, self.timed(ctx), f'band {band} at {z:.1f} m')
        else:
            self.finish(ctx, 'wrong', f'band {band} at {z:.1f} m')
        return True


class _HoldTask(Distraction):
    """Base for instructions checked from telemetry: reach a condition and hold it for some time."""
    hold = 5.0
    clear_text = ''

    def condition(self, ctx):
        raise NotImplementedError

    def start(self, ctx):
        super().start(ctx)
        self._since = None
        ctx.radio.call(self.prompt)

    def update(self, ctx):
        if self.condition(ctx):
            if self._since is None:
                self._since = ctx.now
            if ctx.now - self._since >= self.hold:
                self.response_time = self._since - self.onset
                outcome = 'success' if self.response_time <= self.deadline else 'late'
                self.finish(ctx, outcome, f'held {self.hold:.0f} s')
                ctx.radio.call(self.clear_text)
                return
        else:
            self._since = None
            self._check_penalty(ctx)        # no consequence while the pilot is already doing what was asked
        if ctx.now - self.onset > self.give_up:
            self.finish(ctx, 'missed')
            ctx.radio.call(self.clear_text)


class Airspace(_HoldTask):
    """D3: traffic advisory; climb above or descend below a height and hold it."""

    def __init__(self, rng, **kw):
        climb = bool(rng.integers(0, 2))
        self.limit = 6.0 if climb else 2.0
        self.above = climb
        text = ('Climb and maintain above six metres.' if climb else 'Descend and maintain below two metres.')
        super().__init__(kind='D3', variant='climb' if climb else 'descend',
                         prompt=f'{CALLSIGN}, Control. Traffic alert, manned aircraft crossing. {text}',
                         required=f'height {">" if climb else "<"} {self.limit:.0f} m, held 5 s',
                         deadline=10.0, give_up=25.0, **kw)
        self.clear_text = f'{CALLSIGN}, traffic clear. Resume own navigation.'

    def condition(self, ctx):
        z = ctx.mav.state.position[2]
        return z > self.limit if self.above else z < self.limit


class Hold(_HoldTask):
    """D4: hold position; horizontal speed below 0.5 m/s for 5 s."""

    def __init__(self, **kw):
        super().__init__(kind='D4', prompt=f'{CALLSIGN}, Control. Hold position.',
                         required='speed < 0.5 m/s, held 5 s', deadline=4.0, give_up=20.0, penalty_at=9.0, **kw)
        self.clear_text = f'{CALLSIGN}, resume own navigation.'

    def consequence(self, ctx):
        ctx.radio.call(f'{CALLSIGN}, Control. I say again, hold position.')
        ctx.hold(5.0, 'CONTROL HOLD')
        return 'control hold 5 s'

    def condition(self, ctx):
        v = ctx.mav.state.velocity
        return math.hypot(v[0], v[1]) < 0.5


class SkipGate(Distraction):
    """D5: mission change, skip the gate after the next one; checked from the gate log."""

    def __init__(self, **kw):
        super().__init__(kind='D5', deadline=math.inf, give_up=math.inf, **kw)
        self.gate = None

    def start(self, ctx):
        super().start(ctx)
        nxt = ctx.tracker.next_gate
        total = len(ctx.tracker.gates)
        if nxt is None or nxt + 1 > total - 1:      # too late in the course to change the mission
            self.finish(ctx, 'not_presented')
            return
        self.gate = nxt + 1
        self.variant = f'gate {self.gate}'
        self.prompt = f'{CALLSIGN}, Control. Mission change: skip gate {self.gate}.'
        self.required = f'gate {self.gate} not passed'
        ctx.radio.call(self.prompt)

    def update(self, ctx):
        if ctx.tracker.current >= self.gate:          # the tracker has settled this gate
            passed = any(e.gate == self.gate and e.result == 'passed' for e in ctx.tracker.events)
            self.finish(ctx, 'wrong' if passed else 'success', 'passed' if passed else 'skipped')

    def consequence(self, ctx):
        ctx.radio.call(f'{CALLSIGN}, Control. Gate {self.gate} was closed. Hold position.')
        ctx.hold(5.0, 'CONTROL HOLD')
        return 'control hold 5 s'

    def close(self, ctx):
        """The flight ended before the gate was reached: not an error of the operator."""
        if not self.done:
            self.finish(ctx, 'unresolved')


class Target(Distraction):
    """D6: a marker appears ahead in the camera view for a few seconds; press 'spot'."""
    visible = 6.0
    grace = 1.0

    def __init__(self, retry=False, **kw):
        super().__init__(kind='D6', prompt='target marker ahead' + (' (again)' if retry else ''),
                         required='spot while visible', answers_to=('spot',), deadline=7.0, give_up=7.0, **kw)
        self.retry = retry

    def consequence(self, ctx):
        if self.retry:
            return None                     # a target shown again is not shown a third time
        ctx.radio.call(f'{CALLSIGN}, Control. Target missed. Look again.')
        ctx.retask('D6', 8.0)
        return 'target again in 8 s'

    def start(self, ctx):
        self.issued = ctx.now
        self.name = f'target_{self.index}'
        pos = ctx.director.spawn_target(self.name)
        if pos is None:
            self.finish(ctx, 'not_presented')
            return
        self.onset = ctx.now
        self.variant = 'at {:.1f} {:.1f} {:.1f}'.format(*pos)

    def update(self, ctx):
        if ctx.now - self.onset > self.visible:
            ctx.director.remove_target(self.name)
        if ctx.now - self.onset > self.visible + self.grace:
            self.finish(ctx, 'missed')

    def respond(self, ctx, action):
        if action != 'spot':
            return False
        ctx.director.remove_target(self.name)
        self.finish(ctx, 'success', 'spot')
        return True


class LinkAlarm(Distraction):
    """D8: the radio link indicator drops and turns red with a beep; acknowledge."""

    def __init__(self, **kw):
        super().__init__(kind='D8', prompt='link quality alarm', required='ack',
                         answers_to=('ack',), penalty_at=10.0, **kw)

    def consequence(self, ctx):
        ctx.video_lost(3.0)
        return 'video lost 3 s'

    def start(self, ctx):
        super().start(ctx)
        ctx.link.alarm(True)

    def update(self, ctx):
        super().update(ctx)
        if self.done:
            ctx.link.alarm(False)

    def respond(self, ctx, action):
        if action != 'ack':
            return False
        ctx.link.alarm(False)
        self.finish(ctx, self.timed(ctx), 'ack')
        return True


class Interference(Distraction):
    """D9: the video turns to static and blur for 1 to 4 s; report it with 'ack' within 5 s after it ends."""
    report_after = 5.0

    def __init__(self, rng, **kw):
        self.duration = float(rng.uniform(1.0, 4.0))
        super().__init__(kind='D9', prompt='video interference', variant=f'{self.duration:.1f} s',
                         required='ack within 5 s after the picture returns', answers_to=('ack',),
                         deadline=self.duration + self.report_after,
                         give_up=self.duration + self.report_after, **kw)

    def start(self, ctx):
        super().start(ctx)
        ctx.interference(self.duration)

    def respond(self, ctx, action):
        if action != 'ack':
            return False
        self.finish(ctx, 'success', 'ack during' if ctx.now - self.onset < self.duration else 'ack')
        return True

    def consequence(self, ctx):
        ctx.video_lost(3.0)
        return 'video lost 3 s'


FACTORY = {'D1': LowBattery, 'D2': AltitudeReport, 'D3': Airspace, 'D4': Hold,
           'D5': SkipGate, 'D6': Target, 'D8': LinkAlarm, 'D9': Interference}


@dataclass
class Context:
    """What a distraction may use: the vehicle, the course progress and the console outputs."""
    mav: object
    tracker: object
    director: object
    radio: object
    link: object
    warn: object
    interference: object = None          # interference(duration): static and blur over the video
    hold: object = None                  # hold(seconds, reason): the pilot's sticks are locked, the drone hovers
    video_lost: object = None            # video_lost(seconds): no picture
    forced_descent: object = None        # forced_descent(seconds): Land mode for a while (stops above 1.5 m)
    retask: object = None                # retask(kind, delay): set by the manager
    log: object = None                   # log(event, **data): set by the manager
    coach: object = None                 # training: coach('hint', d) and coach('result', d) show a coaching line
    ending: bool = False                 # the flight is over: no more consequences
    now: float = 0.0


class DistractionManager:
    def __init__(self, level, phase, stage, rng, ctx, recorder):
        self.ctx, self.recorder = ctx, recorder
        # training: a drill coaches every event, a practice flight only the errors
        self.coaching = {'drill': 'all', 'practice': 'errors'}.get(phase)
        self.pending = []
        for i, (offset, kind, hint) in enumerate(plan(level, phase, stage, rng)):
            cls = FACTORY[kind]
            kw = {'planned': offset, 'index': i + 1, 'hint': hint}
            self.pending.append(cls(rng=rng, **kw) if cls in (Airspace, Interference) else cls(**kw))
        self.active, self.finished = [], []
        self.t0 = None
        self.false_responses = []
        self.count = len(self.pending)
        ctx.retask, ctx.log = self._retask, recorder.event
        recorder.event('distraction_plan', plan=[(round(d.planned, 1), d.kind) for d in self.pending])

    def begin(self, now):
        """Hand-over to the pilot: onsets count from here."""
        if self.t0 is None:
            self.t0 = now

    def update(self, now, state_snapshot):
        if self.t0 is None:
            return
        self.ctx.now = now
        radio_busy = any(d.kind in ('D2', 'D3', 'D4', 'D5') for d in self.active)
        while self.pending and now - self.t0 >= self.pending[0].planned:
            d = self.pending[0]
            if radio_busy and d.kind in ('D2', 'D3', 'D4', 'D5'):
                break                                   # one radio exchange at a time
            self.pending.pop(0)
            d.state_at_onset = state_snapshot
            d.start(self.ctx)
            self.recorder.event('distraction_start', index=d.index, kind=d.kind, variant=d.variant, prompt=d.prompt)
            if not d.done:
                self.active.append(d)
            else:
                self._close(d)
        for d in list(self.active):
            if not d.done:
                d.update(self.ctx)
            if d.hint and not d.hinted and d.onset is not None and not d.done and self.ctx.coach:
                d.hinted = True
                self.ctx.coach('hint', d)
            if d.done:
                self.active.remove(d)
                self._close(d)

    @property
    def all_done(self):
        """Every planned event has been shown and settled (the end of a drill)."""
        return self.t0 is not None and not self.pending and not self.active

    def _retask(self, kind, delay):
        """A consequence that adds one more distraction of a kind (a target shown again)."""
        self.count += 1
        offset = self.ctx.now - self.t0 + delay
        d = Target(planned=offset, index=self.count, retry=True) if kind == 'D6' else FACTORY[kind](planned=offset, index=self.count)
        self.pending.append(d)
        self.pending.sort(key=lambda x: x.planned)
        self.recorder.event('distraction_added', index=d.index, kind=kind, planned_offset_s=round(offset, 2))

    def respond(self, now, action):
        if self.t0 is None:                             # before the hand-over: the pilot tries the buttons
            self.recorder.event('button_test', action=action)
            return None
        self.ctx.now = now
        for d in self.active:                           # oldest first
            if not d.done and action in d.answers_to and d.respond(self.ctx, action):
                return d
        self.false_responses.append((now, action))
        self.recorder.event('false_response', action=action)
        return None

    def _close(self, d):
        self.finished.append(d)
        self.recorder.event('distraction', **d.record())
        if self.ctx.coach and not self.ctx.ending and (
                self.coaching == 'all' or (self.coaching == 'errors' and d.outcome in ('wrong', 'late', 'missed'))):
            self.ctx.coach('result', d)

    def end(self, now):
        self.ctx.now = now
        self.ctx.ending = True
        for d in self.active:
            if isinstance(d, SkipGate):
                d.close(self.ctx)
            elif not d.done:
                d.finish(self.ctx, 'missed' if d.onset else 'not_presented')
            self._close(d)
        for d in self.pending:
            d.outcome = 'not_presented'
            self._close(d)
        self.active, self.pending = [], []

    def summary(self):
        presented = [d for d in self.finished if d.outcome != 'not_presented']
        times = [d.response_time for d in presented if d.response_time is not None]
        count = {k: sum(d.outcome == k for d in presented)
                 for k in ('success', 'wrong', 'late', 'missed', 'unresolved')}
        return {
            'distractions_presented': len(presented),
            **{f'distractions_{k}': v for k, v in count.items()},
            'distraction_response_mean_s': float(sum(times) / len(times)) if times else None,
            'false_responses': len(self.false_responses),
            'consequences': sum(d.penalized for d in self.finished),
            'skipped_gates_instructed': [d.gate for d in presented if d.kind == 'D5' and d.outcome == 'success'],
        }

    def records(self):
        return [d.record() for d in self.finished]
