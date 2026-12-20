"""The course definition, the flight plan and the event planning of the experiment (short and long route)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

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


# ---------------------------------------------------------------- the hill route (variants i to l)

def test_hill_route_is_the_long_route_on_hills():
    assert course.route("i") == "hills" and course.long_layout("i") and not course.long_layout("a")
    for flat, hilly in zip(course.LONG, course.HILLS):
        a, b = course.gates(flat), course.gates(hilly)
        assert [(g.x, g.y, g.yaw) for g in a] == [(g.x, g.y, g.yaw) for g in b]
        # a gate keeps its height above the ground under it
        assert all(abs((h.z - h.ground) - f.z) < 1e-9 for f, h in zip(a, b))
        assert all(abs(h.ground - course.ground(hilly, h.x, h.y)) < 1e-9 for h in b)
        assert course.route_length(flat) == course.route_length(hilly)
        assert course.level(hilly, "hard") == course.level(flat, "hard")
    on_slope = [g.number for g in course.gates("i") if g.ground > 0.5]
    assert 20 <= len(on_slope) <= 30                    # most of the route goes over hills
    assert all(g.ground == 0 for v in course.SHORT + course.LONG for g in course.gates(v))


def test_ground_is_the_same_hill_in_every_layout():
    for x, y in [(106.0, 46.0), (-84.0, 212.0), (0.0, 0.0), (-150.0, 20.0)]:
        here = course.hills_at(x, y)
        for variant in course.HILLS:
            px, py, _ = course.place(variant, x, y)
            assert abs(course.ground(variant, px, py) - here) < 1e-9
    assert course.ground("e", 106.0, 46.0) == 0.0 and course.ground("a", 106.0, 46.0) == 0.0
    cx, cy, foot, height = course.HILL_DOMES[0]
    assert abs(course.hills_at(cx, cy) - height) < 1e-9
    assert course.hills_at(cx + foot + 0.01, cy) == 0.0
    assert 0 < course.hills_at(cx + foot - 1.0, cy) < 0.5
    nx, ny, nz = course.hill_normal(cx + 20.0, cy)
    assert nx > 0 and ny == 0 and abs(nx * nx + nz * nz - 1) < 1e-9
    assert course.hill_normal(0.0, 0.0) == (0.0, 0.0, 1.0)


def test_pads_and_buildings_stand_on_level_ground():
    def level(x, y, radius):
        return all(course.hills_at(x + r * math.cos(a), y + r * math.sin(a)) == 0
                   for r in (0.0, radius / 2, radius) for a in np.arange(24) * math.pi / 12)

    assert level(0.0, 0.0, 10.0) and level(*course.LONG_LANDING_PAD, 8.0)
    assert level(course.LONG_DELIVERY[0] + 9.0, course.LONG_DELIVERY[1] + 4.0, 26.0)        # the delivery farm
    for n, radius in [(n, 19.0) for n in course.LONG_BARNS] + [(n, 18.0) for n in course.LONG_ALLEYS] \
            + [(n, 13.0) for n in course.LONG_SILOS]:
        assert level(*course.LONG_GATES[n - 1][:2], radius), n
    domes = course.HILL_DOMES
    for i, a in enumerate(domes):                       # no two hills run into each other
        assert all(math.dist(a[:2], b[:2]) > a[2] + b[2] for b in domes[:i])
        assert a[2] / math.sqrt(course.dome_ball(a[2], a[3]) ** 2 - a[2] ** 2) < 0.35    # slope at the foot


def test_added_hill_sessions_have_their_own_rotation():
    plan = _plan()
    protocol.extend_plan(plan, seed=1, route="long")
    seen = set()
    for k in range(4):
        added = protocol.extend_plan(plan, seed=10 + k, route="hills")
        assert len(added) == 3 and {f.route for f in added} == {"hills"}
        assert {f.course for f in added} <= set(course.HILLS) and {f.level for f in added} == set(protocol.LEVELS)
        seen |= {(f.level, f.course) for f in added}
    assert len(seen) == 12                              # every level on every hill layout once


def test_height_above_the_ground_on_the_hill_route():
    pytest.importorskip("pymavlink")                    # the flight program's own environment has it
    from flight import bridge
    state = bridge.VehicleState()
    state.position = np.array([106.0, 46.0, 7.0])
    state.ground = course.ground("i", 106.0, 46.0)
    assert abs(state.height - 2.5) < 1e-9
    assert "height" in bridge.TELEMETRY_FIELDS


# ---------------------------------------------------------------- the tunnel route (variants m to p)

def test_tunnel_route_is_the_hill_route_with_a_tunnel():
    assert course.route("m") == "tunnel" and course.long_layout("m") and course.hilly("m")
    assert not course.tunnels("i") and list(course.tunnels("m")) == [37]
    for hilly, tunnel in zip(course.HILLS, course.TUNNEL):
        a, b = course.gates(hilly), course.gates(tunnel)
        for g, t in zip(a, b):
            assert (g.x, g.y, g.ground) == (t.x, t.y, t.ground)
            if t.number != 37:
                assert (g.z, g.yaw) == (t.z, t.yaw)
        assert b[36].z == 2.5 and a[36].z == 5.0            # the gate in the tunnel stands low
        assert course.in_building(tunnel) == course.in_building(hilly) | {37}
        assert course.ground(tunnel, a[3].x, a[3].y) == course.ground(hilly, a[3].x, a[3].y) > 0
    # the gate in the tunnel faces along the tunnel's middle part, in every layout
    for variant in course.TUNNEL:
        g = course.gates(variant)
        before, gate, after = g[35], g[36], g[37]
        along = math.atan2(after.y - before.y, after.x - before.x)
        assert abs(math.remainder(gate.yaw - along, 2 * math.pi)) < 1e-9


def test_tunnel_geometry():
    t = course.LONG_TUNNELS[37]
    line = course.tunnel_line(37)
    assert abs(sum(math.dist(a, b) for a, b in zip(line, line[1:])) - (t["arm_in"] + t["middle"] + t["arm_out"])) < 1e-9
    assert line[1] == (-t["middle"] / 2, 0.0) and line[2] == (t["middle"] / 2, 0.0)
    mirrored = course.tunnel_line(37, side=-1)
    assert all(abs(a[0] - b[0]) < 1e-12 and abs(a[1] + b[1]) < 1e-12 for a, b in zip(line, mirrored))
    for level in ("easy", "medium", "hard"):
        width = course.level("m", level).tunnel_width
        left, right = course.tunnel_outline(37, width)
        for k in range(3):                                  # the same width inside along every part
            (ax, ay), (bx, by) = line[k], line[k + 1]
            length = math.dist((ax, ay), (bx, by))
            for points, sign in ((left, 1), (right, -1)):
                for px, py in (points[k], points[k + 1]):
                    off = ((px - ax) * -(by - ay) + (py - ay) * (bx - ax)) / length
                    assert abs(off - sign * width / 2) < 1e-9
        # level ground under the tunnel and 3 m around it, clear of the buildings before it
        outer = course.tunnel_in_base(37, sum(course.tunnel_outline(37, width + 6.0), []))
        assert all(course.hills_at(x, y) == 0 for x, y in outer)
        assert min(math.dist(p, course.LONG_GATES[34][:2]) for p in outer) > 25
    # the way in and the way out point at the gates before and after
    base = course.tunnel_in_base(37, line)
    for (ax, ay), (bx, by), gate in ((base[1], base[0], 36), (base[2], base[3], 38)):
        gx, gy, _ = course.LONG_GATES[gate - 1]
        turn = math.remainder(math.atan2(gy - by, gx - bx) - math.atan2(by - ay, bx - ax), 2 * math.pi)
        assert abs(math.degrees(turn)) < 12
    assert t["height"] > t["gate_height"] + 3.0 / 2 + 0.3   # the widest gate fits under the roof


def test_added_tunnel_sessions():
    plan = _plan()
    added = protocol.extend_plan(plan, seed=2, route="tunnel")
    assert len(added) == 3 and {f.route for f in added} == {"tunnel"} and {f.course for f in added} <= set(course.TUNNEL)


# ---------------------------------------------------------------- the sign route (variants q to t)

def test_sign_route_is_the_tunnel_route_with_signs():
    assert course.route("q") == "signs" and course.long_layout("q") and course.hilly("q") and list(course.tunnels("q")) == [37]
    assert not course.signs("m") and not course.signs("a")
    for tunnel, signs in zip(course.TUNNEL, course.SIGNS):
        assert course.gates(tunnel) == course.gates(signs) and course.poles(tunnel) == course.poles(signs)
        placed = course.signs(signs)
        assert [s.number for s in placed] == [1, 2, 3, 4]
        gate, drop = course.gates(signs)[39], course.delivery(signs)
        length = math.dist((gate.x, gate.y), drop)
        for s, along in zip(placed, course.LONG_SIGNS["at"]):
            # on the straight way from gate 40 to the delivery point, facing along it
            assert abs(math.dist((gate.x, gate.y), (s.x, s.y)) - along) < 1e-9
            assert abs(math.dist((s.x, s.y), drop) - (length - along)) < 1e-9
            assert abs(math.remainder(s.yaw - math.atan2(drop[1] - gate.y, drop[0] - gate.x), 2 * math.pi)) < 1e-9
            assert abs(s.ground - course.ground(signs, s.x, s.y)) < 1e-12
        mirror = course.VARIANTS[signs][0]
        assert [s.side for s in placed] == [(-x if mirror else x) for x in course.LONG_SIGNS["sides"]]
        assert math.dist((placed[-1].x, placed[-1].y), drop) > 12          # room to land in the yard


def test_signs_are_settled_like_gates():
    pytest.importorskip("pymavlink")
    from flight import bridge

    def fly(variant, track):
        tracker = bridge.SignTracker(variant)
        for k, (x, y, height) in enumerate(track):
            tracker.update(float(k), np.array([x, y, 3.0]), height)
        return [(e.sign, e.result) for e in tracker.events]

    def beside(sign, back, left):
        return (sign.x + back * math.cos(sign.yaw) - left * math.sin(sign.yaw),
                sign.y + back * math.sin(sign.yaw) + left * math.cos(sign.yaw))

    for variant in ("q", "r"):
        signs = course.signs(variant)
        weave = [(*beside(s, back, 1.5 * s.side), 2.5) for s in signs for back in (-2.0, 2.0)]
        assert fly(variant, weave) == [(1, "passed"), (2, "passed"), (3, "passed"), (4, "passed")]
        left = [(*beside(s, back, 1.5), 2.5) for s in signs for back in (-2.0, 2.0)]             # always on the left
        assert [r for _, r in fly(variant, left)] == [("passed" if s.side > 0 else "wrong_side") for s in signs]
        high = [(*beside(s, back, 1.5 * s.side), 6.0) for s in signs for back in (-2.0, 2.0)]
        assert [r for _, r in fly(variant, high)] == ["over"] * 4
        late = [(*beside(s, back, 1.5 * s.side), 2.5) for s in signs[2:] for back in (-2.0, 2.0)]    # joins at sign 3
        assert fly(variant, late) == [(1, "missed"), (2, "missed"), (3, "passed"), (4, "passed")]
        far = [(*beside(s, back, 20.0), 2.5) for s in signs for back in (-2.0, 2.0)]             # passes 20 m to the side
        assert fly(variant, far) == []
    assert fly("m", [(60.0, -80.0, 2.0), (70.0, -50.0, 2.0)]) == []


def test_added_sign_sessions():
    plan = _plan()
    added = protocol.extend_plan(plan, seed=2, route="signs")
    assert len(added) == 3 and {f.route for f in added} == {"signs"} and {f.course for f in added} <= set(course.SIGNS)
