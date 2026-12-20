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

The tunnel route (decided 20 Dec 2026, variants m to p) is the hill route with a tunnel around
gate 37: about 25 m of concrete tunnel with two bends, so the way out is not seen from the way in.
Gate 37 stands in its middle, lower than on the other routes. The hill route stays as it was flown
in session 6.

The sign route (decided 20 Dec 2026, variants q to t) is the tunnel route with four road signs on
the way from gate 40 down to the delivery yard. They stand on the line of the route, so the pilot
has to weave; each one shows with an arrow on which side to pass it, left and right in turn. A
sign is settled like a gate (passed, wrong side, flown over, missed). The tunnel route stays as it
was flown in session 7.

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

# The tunnel of the tunnel route, by gate number. The gate stands in the middle of a straight middle
# part that lies along the line from the gate before to the gate after; an arm joins at each end,
# turned by `bend` towards the gate it leads to (the route turns by 47 degrees at gate 37, the tunnel
# takes this turn in two bends). The place is the one stretch of the route with level ground and
# room: late in the flight (87 % of the route), between the alley at gate 35 and the last hill.
LONG_TUNNELS = {37: {'middle': 8.0, 'arm_in': 10.0, 'arm_out': 6.5, 'bend': math.radians(23.5),
                     'height': 4.4, 'wall': 0.3, 'gate_height': 2.5}}
TUNNEL_MARGIN = 2.0     # m: the tunnel is this much wider inside than the gate opening of the level
TUNNEL_GATES = [(x, y, LONG_TUNNELS[n + 1]['gate_height'] if n + 1 in LONG_TUNNELS else z)
                for n, (x, y, z) in enumerate(LONG_GATES)]
TUNNEL_FIXED_YAW = {**LONG_FIXED_YAW, **{n: _line_yaw(LONG_GATES, n) for n in LONG_TUNNELS}}


# The road signs of the sign route: on the straight way from a gate to the delivery point, at these
# distances from the gate (m), each to be passed on the given side (1: on its left, -1: on its
# right, seen along the way). The first two stand on the slope of the last hill.
LONG_SIGNS = {'after': 40, 'at': (9.0, 18.5, 28.0, 37.5), 'sides': (1, -1, 1, -1)}
SIGN_CENTRE = 2.6       # m: height of the middle of a sign plate above the ground
SIGN_SIZE = 0.9         # m: width and height of a sign plate
SIGN_OVER = 4.5         # m above the ground: a sign crossed higher than this was flown over, not passed
SIGN_NEAR = 8.0         # m to the side: a crossing farther from a sign than this does not settle it


def tunnel_line(number, side=1):
    """Centre line of a tunnel in its own frame (the gate at the origin, x along the middle part):
    way in, first bend, second bend, way out. `side` -1 gives the mirrored tunnel."""
    t = LONG_TUNNELS[number]
    half, c, s = t['middle'] / 2, math.cos(t['bend']), side * math.sin(t['bend'])
    return [(-half - t['arm_in'] * c, -t['arm_in'] * s), (-half, 0.0), (half, 0.0),
            (half + t['arm_out'] * c, -t['arm_out'] * s)]


def tunnel_outline(number, width, side=1):
    """The two sides of a tunnel in its own frame: the centre line moved by half the width to the
    left and to the right, with mitred corners at the bends. Returns (left, right) point lists."""
    line = tunnel_line(number, side)
    sides = []
    for sign in (1, -1):
        points = []
        for k, (x, y) in enumerate(line):
            dirs = []
            for a, b in ((k - 1, k), (k, k + 1)):
                if 0 <= a and b < len(line):
                    dx, dy = line[b][0] - line[a][0], line[b][1] - line[a][1]
                    length = math.hypot(dx, dy)
                    dirs.append((-dy / length, dx / length))        # to the left of the travel
            nx, ny = sum(d[0] for d in dirs), sum(d[1] for d in dirs)
            scale = 1.0 / (nx * dirs[0][0] + ny * dirs[0][1])       # mitre: the offset from both parts stays the same
            points.append((x + sign * width / 2 * nx * scale, y + sign * width / 2 * ny * scale))
        sides.append(points)
    return sides


def tunnel_in_base(number, points):
    """Points of a tunnel's own frame in the base layout."""
    gx, gy, _ = LONG_GATES[number - 1]
    h = TUNNEL_FIXED_YAW[number]
    return [(gx + x * math.cos(h) - y * math.sin(h), gy + x * math.sin(h) + y * math.cos(h)) for x, y in points]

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
    # the tunnel route: the hill route with a tunnel around gate 37
    'm': (False, False),
    'n': (True, False),
    'o': (False, True),
    'p': (True, True),
    # the sign route: the tunnel route with road signs before the delivery yard
    'q': (False, False),
    'r': (True, False),
    's': (False, True),
    't': (True, True),
}
SHORT, LONG, HILLS, TUNNEL = ('a', 'b', 'c', 'd'), ('e', 'f', 'g', 'h'), ('i', 'j', 'k', 'l'), ('m', 'n', 'o', 'p')
SIGNS = ('q', 'r', 's', 't')
ROUTES = {'short': SHORT, 'long': LONG, 'hills': HILLS, 'tunnel': TUNNEL, 'signs': SIGNS}


def route(variant):
    """'short' (12 gates, variants a to d), 'long' (40 gates, e to h), 'hills' (the long route on
    ground with hills, i to l), 'tunnel' (the hill route with a tunnel, m to p) or 'signs' (the
    tunnel route with road signs, q to t)."""
    return next(name for name, variants in ROUTES.items() if variant in variants)


def long_layout(variant):
    """True for the routes that use the layout of 40 gates (all but the short one)."""
    return variant in VARIANTS and variant not in SHORT


def hilly(variant):
    """True for the routes on ground with hills (hills, tunnel and signs)."""
    return variant in HILLS or variant in TUNNEL or variant in SIGNS


def tunnels(variant):
    """The tunnels of a variant by gate number (on the tunnel route and the sign route)."""
    return LONG_TUNNELS if variant in TUNNEL or variant in SIGNS else {}


def ground(variant, x, y):
    """Height of the ground at a point of the world of a variant, m above the start pad."""
    if not hilly(variant):
        return 0.0
    return hills_at(*_transform(x, y, *VARIANTS[variant]))      # the placing is its own inverse


def _base(variant):
    """Gates, yaw of the gates in buildings, poles, landing pad and delivery of the base layout."""
    if tunnels(variant):
        return TUNNEL_GATES, TUNNEL_FIXED_YAW, LONG_POLES, LONG_LANDING_PAD, LONG_DELIVERY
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

    @property
    def tunnel_width(self):
        return self.gate_opening + TUNNEL_MARGIN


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


@dataclass(frozen=True)
class Sign:
    number: int
    x: float
    y: float
    yaw: float            # direction of travel past the sign, rad
    side: int             # 1: pass on its left, -1: on its right (seen along the travel)
    ground: float         # height of the ground under it


def signs(variant):
    """The road signs of a variant in flight order (none but on the sign route)."""
    if variant not in SIGNS:
        return []
    mirror, turn = VARIANTS[variant]
    gx, gy, _ = LONG_GATES[LONG_SIGNS['after'] - 1]
    dx, dy = LONG_DELIVERY
    length = math.dist((gx, gy), (dx, dy))
    ux, uy = (dx - gx) / length, (dy - gy) / length
    result = []
    for k, (along, side) in enumerate(zip(LONG_SIGNS['at'], LONG_SIGNS['sides'])):
        x, y, yaw = place(variant, gx + along * ux, gy + along * uy, math.atan2(uy, ux))
        # in a mirrored layout left and right change places
        result.append(Sign(k + 1, x, y, yaw, -side if mirror else side, ground(variant, x, y)))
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
