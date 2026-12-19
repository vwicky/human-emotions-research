"""The course definition, the flight plan and the event planning of the experiment (short and long route)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

EXPERIMENT = Path(__file__).resolve().parents[2] / "experiment"
sys.path.insert(0, str(EXPERIMENT))
sys.path.insert(0, str(EXPERIMENT / "sim"))

import course  # noqa: E402
from pilot import distractions  # noqa: E402
from session import protocol  # noqa: E402


def test_short_route_is_unchanged():
    assert [len(course.gates(v)) for v in course.SHORT] == [12] * 4
    assert {round(course.route_length(v), 1) for v in course.SHORT} == {317.9}
    assert course.level("a", "hard") == course.LEVELS["hard"] and course.LEVELS["hard"].weather == "clear"
    assert course.in_building("a") == {4, 9}


def test_long_route_layouts():
    lengths = {round(course.route_length(v), 1) for v in course.LONG}
    assert len(lengths) == 1 and 1100 < lengths.pop() < 1300          # the four layouts are equally long
    for v in course.LONG:
        gates = course.gates(v)
        assert len(gates) == 40 and course.route(v) == "long"
        steps = [math.dist((a.x, a.y), (b.x, b.y)) for a, b in zip(gates, gates[1:])]
        assert min(steps) > 20 and max(steps) < 60
        for n in course.in_building(v):                              # straight in and straight out
            before, gate, after = gates[n - 2], gates[n - 1], gates[n]
            assert math.isclose((before.x + after.x) / 2, gate.x, abs_tol=0.01)
            assert math.isclose((before.y + after.y) / 2, gate.y, abs_tol=0.01)
            way = math.atan2(after.y - before.y, after.x - before.x)
            assert abs(math.atan2(math.sin(way - gate.yaw), math.cos(way - gate.yaw))) < 1e-6
    assert course.in_building("e") == {7, 14, 21, 26, 35}
    assert 0.90 < course.gates_end("e") < 0.93


def test_long_route_does_not_come_back_on_itself():
    pts = [(0.0, 0.0)] + [(g.x, g.y) for g in course.gates("e")] + [course.delivery("e"), course.landing_pad("e")]

    def distance(p, a, b):
        t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))
        return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))

    closest = min(distance(pts[i], pts[j], pts[j + 1]) for i in range(len(pts)) for j in range(len(pts) - 1)
                  if abs(i - j) > 3 and abs(i - j - 1) > 3)
    assert closest > 15


def test_weather_goes_with_the_level_on_the_long_route():
    assert [course.level("e", name).weather for name in ("easy", "medium", "hard")] == ["clear", "overcast", "rain"]
    assert course.level("e", "hard").wind_mean > course.LEVELS["hard"].wind_mean
    assert course.level("g", "medium").gate_opening == course.LEVELS["medium"].gate_opening


def _plan():
    plan = protocol.make_plan("p", "main", seed=3)
    assert all(f.get("route", "short") == "short" for f in plan["flights"])
    return plan


def test_added_long_sessions_cover_every_level_on_every_layout():
    plan = _plan()
    old = json.loads(json.dumps(plan["flights"]))
    pairs = []
    for k in range(4):
        added = protocol.extend_plan(plan, route="long", seed=k)
        assert len(added) == 3 and {f.level for f in added} == {"easy", "medium", "hard"}
        assert all(f.route == "long" and f.course in protocol.LONG_VARIANTS and f.phase == "measured" for f in added)
        pairs += [(f.level, f.course) for f in added]
    assert len(set(pairs)) == 12
    assert plan["flights"][:len(old)] == old and plan["sessions"] == 6
    # the short rotation goes on from where it was, whatever was flown on the long route in between
    short = protocol.extend_plan(plan, seed=9)
    cells = lambda block: {(f["level"], f["course"]) for f in plan["flights"] if f["triplet"] == block}  # noqa: E731
    assert len(short) == 6 and cells(short[0].triplet) == cells(1) and cells(short[-1].triplet) == cells(2)


def test_events_of_a_long_flight():
    length, end = course.route_length("e"), course.gates_end("e")
    scale = length / distractions.SCHEDULE_ROUTE_M
    for level, (lo, hi, _, gap) in distractions.SCHEDULE.items():
        for seed in range(40):
            events = distractions.plan(level, "measured", None, np.random.default_rng(seed), length, gates_end=end)
            main = [at for at, kind, _ in events if kind != "D9"]
            assert round(lo * scale) <= len(main) <= round(hi * scale)
            assert all(b - a >= gap - 1e-6 for a, b in zip(main, main[1:]))
            assert all(distractions.ROUTE_FIRST * length <= at <= (end + 0.02) * length for at, _, _ in events)
            assert sum(kind == "D1" for _, kind, _ in events) <= 1          # the battery fails once


def test_events_of_a_short_flight_are_planned_as_before():
    events = distractions.plan("hard", "measured", None, np.random.default_rng(7), 317.9)
    assert 6 <= sum(kind != "D9" for _, kind, _ in events) <= 7
    assert all(at <= distractions.ROUTE_LAST * 317.9 for at, _, _ in events)
