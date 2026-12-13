"""Course definition shared by the world generator and the flight bridge.

The route (second layout, 13 Dec 2026): start pad, gates 1 to 3, gate 4 inside a barn that is
flown through from door to door, slalom, gates 5 to 8, gate 9 in an alley between two sheds, gates
10 to 12, delivery in a farm yard (land, wait 3 s, take off), landing pad. One base layout is
turned into four variants of equal length (as is, mirrored, turned by 180 degrees, turned and
mirrored). All difficulty levels fly the same route: a level changes the gate opening, with it
the width of the barn doors and of the alley, and the wind; the distraction schedule lives in
the app.

Coordinates are Gazebo world coordinates (ENU, metres): x east, y north, z up.
The drone spawns at the origin, on the start pad, facing east.
"""
from dataclasses import dataclass
import math

# Gate centre (x, y, height) of the base layout, in flight order.
BASE_GATES = [
    (14.0, 0.0, 2.5),
    (28.0, 8.0, 3.5),
    (40.0, 22.0, 4.5),
    (40.0, 44.0, 2.5),      # inside the barn
    (40.0, 88.0, 3.0),
    (26.0, 98.0, 4.5),
    (10.0, 96.0, 5.5),
    (-8.0, 88.0, 3.0),      # lined up with the alley
    (-10.0, 66.0, 2.5),     # in the alley
    (-8.0, 46.0, 4.0),
    (4.0, 32.0, 3.0),
    (18.0, 38.0, 4.5),
]
# Gates inside buildings stand square to the building, not to the turn of the route.
FIXED_YAW = {4: math.pi / 2, 9: -math.pi / 2}
# Slalom poles between gates 4 and 5: the operator passes them on alternating sides.
BASE_POLES = [(37.0, 60.0), (43.0, 66.0), (37.0, 72.0), (43.0, 78.0)]
LANDING_PAD = (2.0, 16.0)
# Delivery stop after gate 12: the centre of the drop pad in a farm yard inside the loop of the route.
DELIVERY = (22.0, 62.0)
DELIVERY_RADIUS = 4.0   # m: a landing this close to the drop pad counts as the delivery (yard size)
DELIVERY_DWELL = 3.0    # s on the ground for the load to be set down

# Buildings on the route (base layout). The barn is flown through along y, from the south door to
# the north door, with gate 4 in its middle. The alley runs along y between two sheds, with gate 9
# in its middle and a canopy over it.
BARN = {'x': 40.0, 'y': 44.0, 'width': 10.0, 'depth': 18.0, 'wall': 5.0, 'door_height': 4.2}
ALLEY = {'x': -10.0, 'y': 66.0, 'length': 16.0, 'shed_width': 6.0, 'wall': 4.0, 'canopy': 5.6}
DOOR_MARGIN = 2.0       # m: a barn door is this much wider than the gate opening of the level
ALLEY_MARGIN = 1.5      # m: the alley is this much wider than the gate opening of the level

# Where the world origin lies on the Earth (the simulated GPS): an open meadow near Zubra, south-east
# of Lviv; the same values stand in the world files. Height above sea level in metres.
ORIGIN = (49.776414, 24.065552, 290.0)


def to_global(x, y):
    """Latitude and longitude of a point of the world (flat Earth around the origin)."""
    lat0, lon0, _ = ORIGIN
    return (lat0 + math.degrees(y / 6378137.0),
            lon0 + math.degrees(x / (6378137.0 * math.cos(math.radians(lat0)))))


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

    @property
    def door_width(self):
        return self.gate_opening + DOOR_MARGIN

    @property
    def alley_width(self):
        return self.gate_opening + ALLEY_MARGIN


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
        if i + 1 in FIXED_YAW:
            yaw = FIXED_YAW[i + 1] * (-1 if mirror else 1) + (math.pi if turn else 0.0)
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
