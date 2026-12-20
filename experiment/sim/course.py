"""Course definition shared by the world generator and the flight bridge.

The route (second layout, 13 Dec 2026): start pad, gates 1 to 3, gate 4 inside a barn that is
flown through from door to door, slalom, gates 5 to 8, gate 9 in an alley between two sheds, gates
10 to 12, delivery in a farm yard (land, wait 3 s, take off), landing pad. One base layout is
turned into four variants of equal length (as is, mirrored, turned by 180 degrees, turned and
mirrored). All difficulty levels fly the same route: a level changes the gate opening, with it
the width of the barn doors and of the alley, and the wind; the distraction schedule lives in
the app.

A second, long route (decided 20 Dec 2026, variants e to h): 40 gates over about 1.2 km in a
larger piece of the same countryside, with two barns and two alleys to fly through, a gap between
two silos and two slaloms. It is flown like the short one; its levels also set the weather (clear
and calm, overcast with wind, rain with strong wind). The short route stays as it is: training
and the flights of sessions 1 to 4 are on it.

The hill route (decided 20 Dec 2026, variants i to l) is the long route on ground with hills: low
round hills rise from the level land, and some gates stand on their slopes. Everything else is
as on the long route, which stays as it was flown in session 5. A gate keeps its height above the
ground under it, so its height in the world is the ground plus that height.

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


# ---------------------------------------------------------------- the long route (variants e to h)
# Gate centres drawn once from a smooth loop through hand-placed turning points (20 Dec 2026): 42
# points at equal steps, two left out where the slaloms stand; the gates inside buildings moved to
# the middle between their neighbours, so the way in and out is straight. Heights set by hand.
LONG_GATES = [
    (37.0, 1.5, 2.5),
    (62.5, 8.0, 3.5),
    (85.5, 20.5, 4.5),
    (104.5, 39.0, 3.5),
    (116.0, 62.5, 4.0),         # 5
    (121.0, 88.5, 3.0),
    (122.0, 114.75, 2.5),       # 7, inside the first barn
    (123.0, 141.0, 3.0),
    (117.5, 167.0, 4.5),
    (104.5, 189.5, 5.5),        # 10, then the first slalom
    (58.5, 214.0, 4.0),
    (32.5, 219.0, 5.0),
    (7.5, 228.0, 3.5),
    (-17.5, 234.75, 2.5),       # 14, in the first alley
    (-42.5, 241.5, 3.5),        # 15
    (-68.0, 235.0, 5.0),
    (-90.5, 222.0, 6.0),
    (-97.0, 198.0, 4.5),
    (-92.0, 172.5, 3.0),
    (-112.5, 157.0, 4.0),       # 20
    (-131.0, 140.0, 3.5),       # 21, between the two silos
    (-149.5, 123.0, 5.0),
    (-144.0, 97.5, 3.5),
    (-138.5, 72.5, 5.5),
    (-149.5, 48.5, 3.5),        # 25
    (-150.25, 22.5, 2.5),       # 26, inside the second barn
    (-151.0, -3.5, 3.0),
    (-163.5, -27.0, 4.5),
    (-172.0, -51.5, 6.0),
    (-166.0, -77.0, 4.5),       # 30, then the second slalom
    (-128.0, -112.0, 3.0),
    (-103.0, -120.0, 4.5),
    (-76.5, -118.5, 6.0),
    (-53.0, -107.5, 3.5),
    (-45.0, -83.0, 2.5),        # 35, in the second alley
    (-37.0, -58.5, 3.5),
    (-12.5, -51.0, 5.0),
    (9.5, -63.5, 3.0),
    (29.0, -81.0, 4.5),
    (55.0, -84.0, 5.5),         # 40
]
LONG_POLES = [(93.5, 192.0), (89.5, 201.0), (80.0, 199.0), (76.5, 208.0), (67.0, 206.0),
              (-156.0, -82.0), (-154.5, -91.5), (-145.0, -92.5), (-143.5, -102.0), (-134.0, -102.5)]
LONG_LANDING_PAD = (30.0, -16.0)
LONG_DELIVERY = (77.0, -36.0)
# Buildings of the long route by gate number; each stands at its gate, along the line from the gate
# before to the gate after. Sizes as on the short route.
LONG_BARNS = {7: {'width': 10.0, 'depth': 18.0, 'wall': 5.0, 'door_height': 4.2},
              26: {'width': 10.0, 'depth': 18.0, 'wall': 5.0, 'door_height': 4.2}}
LONG_ALLEYS = {14: {'length': 16.0, 'shed_width': 6.0, 'wall': 4.0, 'canopy': 5.6},
               35: {'length': 16.0, 'shed_width': 6.0, 'wall': 4.0, 'canopy': 5.6}}
LONG_SILOS = {21: {'radius': 2.5, 'height': 12.0}}       # one silo on each side of the gate
SILO_MARGIN = 2.0       # m: the gap between the silos is this much wider than the gate opening


def _line_yaw(points, number):
    """Direction of travel through a gate that stands in a building: from the gate before to the gate after."""
    (ax, ay, _), (bx, by, _) = points[number - 2], points[number]
    return math.atan2(by - ay, bx - ax)


LONG_FIXED_YAW = {n: _line_yaw(LONG_GATES, n) for n in (*LONG_BARNS, *LONG_ALLEYS, *LONG_SILOS)}

# ---------------------------------------------------------------- the hills (variants i to l)
# Round hills of the base layout: centre, radius of the foot and height, m. Each hill is the cap of a
# large ball buried in the level land, so its height at a point is a closed formula that the picture,
# the placing of everything that stands on it and the flight program share. The simulator used here
# cannot collide with a free surface (a triangle mesh stops the physics, a heightmap lies in the wrong
# place; tested 20 Dec 2026), so for the physics a hill is tiled with flat slabs (build_long.py), a
# few centimetres off the round form. The hills keep clear of the pads, of the buildings on the route
# and of the delivery farm, which stand on level ground (checked when the worlds are built). The first
# nine lie on the route or inside its loop, the last four away from it.
HILL_DOMES = [
    # on the route
    (106.0, 46.0, 50.0, 4.5),       # gates 3 to 6
    (108.0, 172.0, 39.0, 4.0),      # gates 8 to 10 and the start of the first slalom
    (28.0, 214.0, 32.0, 3.0),       # gates 12 and 13
    (-84.0, 212.0, 48.0, 5.5),      # gates 16 to 19
    (-146.0, 94.0, 35.0, 4.0),      # gates 22 to 24
    (-168.0, -52.0, 44.0, 5.0),     # gates 28 to 30
    (-92.0, -124.0, 40.0, 4.0),     # gates 32 and 33
    (30.0, -78.0, 38.0, 4.0),       # gates 38 to 40
    # around it: a wooded hill inside the loop and higher ones outside
    (-20.0, 110.0, 58.0, 7.0),
    (270.0, 95.0, 50.0, 7.0),
    (-20.0, -215.0, 60.0, 9.0),
    (-190.0, 262.0, 52.0, 8.0),
    (-255.0, 150.0, 65.0, 10.0),
]


def dome_ball(foot, height):
    """Radius of the ball whose cap of this height has this foot radius."""
    return (foot * foot + height * height) / (2.0 * height)


def hills_at(x, y):
    """Height of the hill ground at a point of the base layout, m (0 on the level land)."""
    best = 0.0
    for cx, cy, foot, height in HILL_DOMES:
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        if d2 < foot * foot:
            ball = dome_ball(foot, height)
            best = max(best, math.sqrt(ball * ball - d2) - (ball - height))
    return best


def hill_normal(x, y):
    """Unit vector square to the hill ground at a point of the base layout (up on the level land)."""
    best, normal = 0.0, (0.0, 0.0, 1.0)
    for cx, cy, foot, height in HILL_DOMES:
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        if d2 < foot * foot:
            ball = dome_ball(foot, height)
            up = math.sqrt(ball * ball - d2)
            if up - (ball - height) > best:
                best, normal = up - (ball - height), ((x - cx) / ball, (y - cy) / ball, up / ball)
    return normal


VARIANTS = {          # (mirror y, turn by 180 degrees)
    'a': (False, False),
    'b': (True, False),
    'c': (False, True),
    'd': (True, True),
    # the long route, laid out the same four ways
    'e': (False, False),
    'f': (True, False),
    'g': (False, True),
    'h': (True, True),
    # the hill route: the long route on ground with hills
    'i': (False, False),
    'j': (True, False),
    'k': (False, True),
    'l': (True, True),
}
SHORT, LONG, HILLS = ('a', 'b', 'c', 'd'), ('e', 'f', 'g', 'h'), ('i', 'j', 'k', 'l')
ROUTES = {'short': SHORT, 'long': LONG, 'hills': HILLS}


def route(variant):
    """'short' (12 gates, variants a to d), 'long' (40 gates, e to h) or 'hills' (the long route on
    ground with hills, i to l)."""
    return 'hills' if variant in HILLS else 'long' if variant in LONG else 'short'


def long_layout(variant):
    """True for the routes that use the layout of 40 gates (long and hills)."""
    return variant in LONG or variant in HILLS


def ground(variant, x, y):
    """Height of the ground at a point of the world of a variant, m above the start pad."""
    if variant not in HILLS:
        return 0.0
    return hills_at(*_transform(x, y, *VARIANTS[variant]))      # the placing is its own inverse


def _base(variant):
    """Gates, yaw of the gates in buildings, poles, landing pad and delivery of the base layout."""
    if long_layout(variant):
        return LONG_GATES, LONG_FIXED_YAW, LONG_POLES, LONG_LANDING_PAD, LONG_DELIVERY
    return BASE_GATES, FIXED_YAW, BASE_POLES, LANDING_PAD, DELIVERY


@dataclass(frozen=True)
class Level:
    name: str
    gate_opening: float   # inner width and height of a gate, m
    wind_mean: float      # steady wind, m/s
    gust_peak: float      # largest gust added to the mean, m/s
    weather: str = 'clear'    # clear, overcast or rain: light and sky of the world, rain in the pilot's picture

    @property
    def door_width(self):
        return self.gate_opening + DOOR_MARGIN

    @property
    def alley_width(self):
        return self.gate_opening + ALLEY_MARGIN

    @property
    def silo_gap(self):
        return self.gate_opening + SILO_MARGIN


LEVELS = {
    'easy': Level('easy', gate_opening=3.0, wind_mean=0.0, gust_peak=0.0),
    'medium': Level('medium', gate_opening=2.5, wind_mean=3.0, gust_peak=3.0),
    'hard': Level('hard', gate_opening=2.0, wind_mean=5.0, gust_peak=6.0),
}
# The long route: the same gate openings; the weather goes with the level (decided 20 Dec 2026). The
# wind of the hard level is stronger than on the short route (mean 6 against 5, gusts 6.5 against 6).
LONG_LEVELS = {
    'easy': Level('easy', gate_opening=3.0, wind_mean=0.0, gust_peak=0.0, weather='clear'),
    'medium': Level('medium', gate_opening=2.5, wind_mean=3.5, gust_peak=3.5, weather='overcast'),
    'hard': Level('hard', gate_opening=2.0, wind_mean=6.0, gust_peak=6.5, weather='rain'),
}


def level(variant, name):
    """The level of a flight: the route decides what a level means."""
    return (LONG_LEVELS if long_layout(variant) else LEVELS)[name]


@dataclass(frozen=True)
class Gate:
    number: int
    x: float
    y: float
    z: float              # height of the gate centre in the world
    yaw: float            # direction of travel through the gate, rad (0 = east)
    ground: float = 0.0   # height of the ground under the gate (z minus this is its height above the ground)


def _transform(x, y, mirror, turn):
    if mirror:
        y = -y
    if turn:
        x, y = -x, -y
    return x, y


def gates(variant):
    """Gates of a variant, with each gate facing along the path through it."""
    mirror, turn = VARIANTS[variant]
    base_gates, fixed_yaw = _base(variant)[:2]
    points = [(*_transform(x, y, mirror, turn), z) for x, y, z in base_gates]
    result = []
    for i, (x, y, z) in enumerate(points):
        prev_x, prev_y = (0.0, 0.0) if i == 0 else points[i - 1][:2]
        next_x, next_y = (x, y) if i == len(points) - 1 else points[i + 1][:2]
        heading_in = math.atan2(y - prev_y, x - prev_x)
        heading_out = math.atan2(next_y - y, next_x - x) if i < len(points) - 1 else heading_in
        # mean of the two headings, so the gate stands square to the turn
        yaw = math.atan2(math.sin(heading_in) + math.sin(heading_out),
                         math.cos(heading_in) + math.cos(heading_out))
        if i + 1 in fixed_yaw:
            yaw = fixed_yaw[i + 1] * (-1 if mirror else 1) + (math.pi if turn else 0.0)
        under = ground(variant, x, y)
        result.append(Gate(i + 1, x, y, z + under, yaw, under))
    return result


def poles(variant):
    mirror, turn = VARIANTS[variant]
    return [_transform(x, y, mirror, turn) for x, y in _base(variant)[2]]


def landing_pad(variant):
    mirror, turn = VARIANTS[variant]
    return _transform(*_base(variant)[3], mirror, turn)


def delivery(variant):
    mirror, turn = VARIANTS[variant]
    return _transform(*_base(variant)[4], mirror, turn)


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


def gates_end(variant):
    """Share of the route length at which the last gate stands (after it: delivery and landing)."""
    pts = ([(0.0, 0.0)] + [(g.x, g.y) for g in gates(variant)] + [delivery(variant)] + [landing_pad(variant)])
    legs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    return sum(legs[:-2]) / sum(legs)


def in_building(variant):
    """Numbers of the gates that stand inside a building or between two (they cannot be flown around)."""
    return set(_base(variant)[1])


def world_name(variant, level):
    return f'course_{variant}_{level}'
