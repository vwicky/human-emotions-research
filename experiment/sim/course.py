"""Course definition shared by the world generator and the flight bridge.

The route: start pad, gates 1 to 4, slalom, gates 5 to 8, delivery in a farm yard (land, wait
3 s, take off), landing pad. One base layout is turned into four variants of equal length
(as is, mirrored, turned by 180 degrees, turned and mirrored). Difficulty levels change
the gate opening and the wind; the distraction schedule lives in the app.

Coordinates are Gazebo world coordinates (ENU, metres): x east, y north, z up.
The drone spawns at the origin, on the start pad, facing east.
"""
from dataclasses import dataclass
import math

# Gate centre (x, y, height) of the base layout, in flight order.
BASE_GATES = [
    (12.0, 0.0, 2.5),
    (24.0, 6.0, 3.5),
    (34.0, 16.0, 4.5),
    (36.0, 30.0, 3.0),
    (36.0, 66.0, 2.5),
    (24.0, 74.0, 4.0),
    (10.0, 70.0, 5.0),
    (2.0, 58.0, 3.0),
]
# Slalom poles between gates 4 and 5: the operator passes them on alternating sides.
BASE_POLES = [(33.0, 38.0), (39.0, 44.0), (33.0, 50.0), (39.0, 56.0)]
LANDING_PAD = (0.0, 44.0)
# Delivery stop after gate 8: the centre of the drop pad in a farm yard open towards the route.
DELIVERY = (-14.0, 52.0)
DELIVERY_RADIUS = 4.0   # m: a landing this close to the drop pad counts as the delivery (yard size)
DELIVERY_DWELL = 3.0    # s on the ground for the load to be set down

VARIANTS = {          # (mirror y, turn by 180 degrees)
    'a': (False, False),
    'b': (True, False),
    'c': (False, True),
    'd': (True, True),
}


@dataclass(frozen=True)
class Level:
    name: str
    gate_opening: float   # inner width and height of a gate, m
    wind_mean: float      # steady wind, m/s
    gust_peak: float      # largest gust added to the mean, m/s


LEVELS = {
    'easy': Level('easy', gate_opening=3.0, wind_mean=0.0, gust_peak=0.0),
    'medium': Level('medium', gate_opening=2.5, wind_mean=3.0, gust_peak=3.0),
    'hard': Level('hard', gate_opening=2.0, wind_mean=5.0, gust_peak=6.0),
}


@dataclass(frozen=True)
class Gate:
    number: int
    x: float
    y: float
    z: float
    yaw: float            # direction of travel through the gate, rad (0 = east)


def _transform(x, y, mirror, turn):
    if mirror:
        y = -y
    if turn:
        x, y = -x, -y
    return x, y


def gates(variant):
    """Gates of a variant, with each gate facing along the path through it."""
    mirror, turn = VARIANTS[variant]
    points = [(*_transform(x, y, mirror, turn), z) for x, y, z in BASE_GATES]
    result = []
    for i, (x, y, z) in enumerate(points):
        prev_x, prev_y = (0.0, 0.0) if i == 0 else points[i - 1][:2]
        next_x, next_y = (x, y) if i == len(points) - 1 else points[i + 1][:2]
        heading_in = math.atan2(y - prev_y, x - prev_x)
        heading_out = math.atan2(next_y - y, next_x - x) if i < len(points) - 1 else heading_in
        # mean of the two headings, so the gate stands square to the turn
        yaw = math.atan2(math.sin(heading_in) + math.sin(heading_out),
                         math.cos(heading_in) + math.cos(heading_out))
        result.append(Gate(i + 1, x, y, z, yaw))
    return result


def poles(variant):
    mirror, turn = VARIANTS[variant]
    return [_transform(x, y, mirror, turn) for x, y in BASE_POLES]


def landing_pad(variant):
    mirror, turn = VARIANTS[variant]
    return _transform(*LANDING_PAD, mirror, turn)


def delivery(variant):
    mirror, turn = VARIANTS[variant]
    return _transform(*DELIVERY, mirror, turn)


def place(variant, x, y, yaw=0.0):
    """An object of the base layout (position and heading) in a variant."""
    mirror, turn = VARIANTS[variant]
    x, y = _transform(x, y, mirror, turn)
    if mirror:
        yaw = -yaw
    if turn:
        yaw += math.pi
    return x, y, yaw


def route_length(variant):
    """Length of the ideal route: start, gate centres, delivery, landing pad (horizontal, m)."""
    pts = ([(0.0, 0.0)] + [(g.x, g.y) for g in gates(variant)] + [delivery(variant)]
           + [landing_pad(variant)])
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def world_name(variant, level):
    return f'course_{variant}_{level}'
