"""The worlds of the long route (variants e to h, 3 levels each; decided 20 Dec 2026) and of the
hill route (variants i to l: the same route and countryside on ground with hills, course.HILL_DOMES)
and of the tunnel route (variants m to p: the hill route with a tunnel around gate 37) and of the
sign route (variants q to t: the tunnel route with four road signs on a gravel lane from gate 40
to the delivery yard).

Called by build_worlds.py, whose pieces it uses: materials, buildings, plants, the clearance
rules and the world header. The countryside is a larger piece of the same kind of land as on the
short route: a patchwork of fields with hedges and tree lines, small woods, a road with poplars
and a power line in the east, farms. It is laid out in the base layout (variant e) and placed in
each variant with course.place.

On the route: two barns that are flown through (gates 7 and 26), two alleys between sheds (gates
14 and 35), a gap between two silos (gate 21), two slaloms of five poles (after gates 10 and 30),
the delivery farm after gate 40. Door, alley and gap width follow the level, as on the short
route. The weather of the level sets the light and the sky of the world (build_worlds.WEATHER).

On the hill route everything stands on the ground at its place (build_worlds.ground). The fields are
cut into small faces where a hill lies; for the physics a hill is tiled with flat slabs.
Buildings need level ground: those on the route and the farm stop the build on a slope, far barns
and houses on a slope are left out.
"""
import math

import numpy as np

import build_worlds as bw
import course
import meshes

WORLD = bw.WORLD
ROUTE = [(0.0, 0.0)] + [(x, y) for x, y, _ in course.LONG_GATES] + [course.LONG_DELIVERY, course.LONG_LANDING_PAD]
PADS = [(0.0, 0.0), course.LONG_LANDING_PAD, course.LONG_DELIVERY]
ROAD = (184.0, 190.0)                       # the country road runs north-south east of the route
POWER_LINE_X = 178.0
FARM_BARN = (course.LONG_DELIVERY[0] + 14.0, course.LONG_DELIVERY[1] + 2.0)

# fields as columns between x limits, each cut at its own y limits (south to north)
FIELD_COLUMNS = [
    ((-WORLD, -235.0), (-WORLD, -150.0, 10.0, 170.0, WORLD), ('crop', 'pasture', 'stubble', 'ploughed')),
    ((-235.0, -95.0), (-WORLD, -160.0, -20.0, 105.0, 195.0, WORLD), ('stubble', 'meadow', 'pasture', 'crop', 'pasture')),
    ((-95.0, 20.0), (-WORLD, -140.0, -30.0, 60.0, 150.0, 260.0, WORLD),
     ('ploughed', 'pasture', 'meadow', 'stubble', 'meadow', 'crop')),
    ((20.0, 150.0), (-WORLD, -110.0, -40.0, 70.0, 160.0, 250.0, WORLD),
     ('crop', 'pasture', 'meadow', 'stubble', 'pasture', 'ploughed')),
    ((150.0, ROAD[0]), (-WORLD, WORLD), ('verge',)),
    (ROAD, (-WORLD, WORLD), ('road',)),
    ((ROAD[1], 199.0), (-WORLD, WORLD), ('verge',)),
    ((199.0, WORLD), (-WORLD, -180.0, -40.0, 100.0, 240.0, WORLD), ('pasture', 'crop', 'stubble', 'ploughed', 'crop')),
]
GRASS = ('meadow', 'pasture')               # fields where grass tufts grow
# farm tracks from the road: to the delivery farm and to the first barn of the route
TRACKS = [[(ROAD[0], -30.0), (150.0, -30.0), (112.0, -33.0), (97.0, -34.0)],
          [(ROAD[0], 108.0), (150.0, 108.0), (136.0, 110.0)]]


def _gate(number):
    """Centre and direction of travel of a gate that stands in a building (base layout)."""
    x, y, _ = course.LONG_GATES[number - 1]
    return x, y, course.LONG_FIXED_YAW[number]


def _beside(number, forward=0.0, left=0.0):
    x, y, h = _gate(number)
    return x + forward * math.cos(h) - left * math.sin(h), y + forward * math.sin(h) + left * math.cos(h)


# scenery keeps this far from the buildings on the route and from the delivery farm (x, y, radius)
KEEP_OUT = ([(*_gate(n)[:2], 15.0) for n in course.LONG_BARNS] + [(*_gate(n)[:2], 17.0) for n in course.LONG_ALLEYS]
            + [(*_gate(n)[:2], 13.0) for n in course.LONG_SILOS] + [(*FARM_BARN, 20.0)])


def keep_out(variant):
    """The places scenery keeps away from in a variant: the tunnel route adds its tunnel."""
    return KEEP_OUT + [(*course.LONG_GATES[n - 1][:2], 17.0) for n in course.tunnels(variant)]


def cover_at(x, y):
    for (xa, xb), cuts, kinds in FIELD_COLUMNS:
        if xa <= x < xb:
            for ya, yb, kind in zip(cuts, cuts[1:], kinds):
                if ya <= y < yb:
                    return kind
    return None


# ---------------------------------------------------------------- buildings on the route

def route_buildings(variant, lvl):
    parts = []
    for n, b in course.LONG_BARNS.items():
        x, y, h = _gate(n)
        parts.append(bw.model(f'route_barn_{n}', variant, x, y, h - math.pi / 2,
                              bw.open_barn_links(b['width'], b['depth'], b['wall'], lvl.door_width, b['door_height']),
                              level=19.0))
    for n, a in course.LONG_ALLEYS.items():
        x, y, h = _gate(n)
        yaw = h - math.pi / 2               # the sheds stand along the way through, as on the short route
        offset = lvl.alley_width / 2 + a['shed_width'] / 2
        for name, side in (('left', 1), ('right', -1)):
            parts.append(bw.model(f'alley_shed_{n}_{name}', variant, *_beside(n, left=side * offset), yaw,
                                  bw.gable_building(a['shed_width'], a['length'], a['wall'], 'Plaster001',
                                                    'RoofingTiles012A', 2.0, 1.6), level=10.0))
        reach = a['canopy'] - a['wall']
        span = lvl.alley_width + 2 * reach + 0.6
        canopy = bw.mesh_file(f'alley_canopy_{span:.1f}',
                              lambda: bw._boxes([((0, 0, 0), (span, a['length'], 0.12))], 2.0))
        parts.append(bw.model(f'alley_canopy_{n}', variant, x, y, yaw,
                              [bw.mesh_link('canopy', (0, 0, a['canopy'], 0, 0, 0), canopy,
                                            bw.acg('CorrugatedSteel005', 0.15),
                                            [((0, 0, 0, 0, 0, 0), bw._box((span, a['length'], 0.12)))])]))
    for n, s in course.LONG_SILOS.items():
        for name, side in (('left', 1), ('right', -1)):
            parts.append(bw.model(f'gap_silo_{n}_{name}', variant, *_beside(n, left=side * (lvl.silo_gap / 2 + s['radius'])),
                                  0.0, bw.silo_links(s['radius'], s['height']), level=8.0))
    for n in course.tunnels(variant):
        side = -1 if course.VARIANTS[variant][0] else 1         # a mirrored layout has the mirrored tunnel
        outline = sum(course.tunnel_outline(n, lvl.tunnel_width + 6.0), [])
        if any(bw.ground(x, y) for x, y in course.tunnel_in_base(n, outline)):
            raise ValueError(f'the tunnel at gate {n} does not stand on level ground')
        x, y, _ = course.LONG_GATES[n - 1]
        parts.append(bw.model(f'route_tunnel_{n}', variant, x, y, course.TUNNEL_FIXED_YAW[n],
                              tunnel_links(n, lvl.tunnel_width, side)))
    return ''.join(parts)


def tunnel_links(number, width, side):
    """The tunnel on the route in its own frame (the gate at the origin, x along the middle part):
    concrete walls and a flat roof along the bent centre line, dark inside, with a floor and an
    orange frame round each mouth. Collisions: one box per wall and per roof part."""
    t = course.LONG_TUNNELS[number]
    wall, high = t['wall'], t['height']
    line = course.tunnel_line(number, side)
    inner = course.tunnel_outline(number, width, side)
    outer = course.tunnel_outline(number, width + 2 * wall, side)
    middle = course.tunnel_outline(number, width + wall, side)
    key = f'tunnel_{number}_w{width:.1f}_{"mirrored" if side < 0 else "base"}'

    def inside():
        m = meshes.Mesh()
        for k in range(len(line) - 1):
            for points, sign in zip(inner, (1, -1)):        # the walls, seen from inside
                (ax, ay), (bx, by) = points[k], points[k + 1]
                length = math.hypot(bx - ax, by - ay)
                normal = (-sign * -(by - ay) / length, -sign * (bx - ax) / length, 0)
                m.polygon([(ax, ay, 0), (bx, by, 0), (bx, by, high), (ax, ay, high)], 3.0, normal)
            quad = [inner[0][k], inner[0][k + 1], inner[1][k + 1], inner[1][k]]
            m.polygon([(x, y, high) for x, y in quad], 3.0, (0, 0, -1), origin=(0, 0, high), u_axis=(1, 0, 0))
        return m

    def floor():
        m = meshes.Mesh()
        for k in range(len(line) - 1):
            quad = [inner[0][k], inner[0][k + 1], inner[1][k + 1], inner[1][k]]
            m.polygon([(x, y, 0.02) for x, y in quad], 3.0, (0, 0, 1), origin=(0, 0, 0.02), u_axis=(1, 0, 0))
        return m

    def outside():
        m = meshes.Mesh()
        for k in range(len(line) - 1):
            for points, sign in zip(outer, (1, -1)):        # the walls, seen from outside
                (ax, ay), (bx, by) = points[k], points[k + 1]
                length = math.hypot(bx - ax, by - ay)
                normal = (sign * -(by - ay) / length, sign * (bx - ax) / length, 0)
                m.polygon([(ax, ay, 0), (bx, by, 0), (bx, by, high + wall), (ax, ay, high + wall)], 3.0, normal)
            quad = [outer[0][k], outer[0][k + 1], outer[1][k + 1], outer[1][k]]
            m.polygon([(x, y, high + wall) for x, y in quad], 3.0, (0, 0, 1), origin=(0, 0, high + wall), u_axis=(1, 0, 0))
        for k, away in ((0, -1), (len(line) - 1, 1)):       # the wall ends and the lintel at the two mouths
            a, b = line[k - 1 if k else 0], line[k if k else 1]
            length = math.dist(a, b)
            normal = (away * (b[0] - a[0]) / length, away * (b[1] - a[1]) / length, 0)
            for i in (0, 1):
                (ax, ay), (bx, by) = inner[i][k], outer[i][k]
                m.polygon([(ax, ay, 0), (bx, by, 0), (bx, by, high + wall), (ax, ay, high + wall)], 3.0, normal)
            (ax, ay), (bx, by) = inner[0][k], inner[1][k]
            m.polygon([(ax, ay, high), (bx, by, high), (bx, by, high + wall), (ax, ay, high + wall)], 3.0, normal)
        return m

    cols = []
    for k in range(len(line) - 1):
        heading = math.atan2(line[k + 1][1] - line[k][1], line[k + 1][0] - line[k][0])
        for points in middle:
            (ax, ay), (bx, by) = points[k], points[k + 1]
            cols.append((((ax + bx) / 2, (ay + by) / 2, (high + wall) / 2, 0, 0, heading),
                         bw._box((math.hypot(bx - ax, by - ay) + 0.05, wall, high + wall))))
        corners = [outer[0][k], outer[0][k + 1], outer[1][k + 1], outer[1][k]]
        long = max(math.dist(outer[i][k], outer[i][k + 1]) for i in (0, 1))
        cols.append(((sum(x for x, _ in corners) / 4, sum(y for _, y in corners) / 4, high + wall / 2, 0, 0, heading),
                     bw._box((long, width + 2 * wall, wall))))
    links = [bw.mesh_link('walls', (0, 0, 0, 0, 0, 0), bw.mesh_file(f'{key}_outside', outside),
                          bw.acg('Concrete034', tint=(0.92, 0.92, 0.90)), cols),
             bw.mesh_link('inside', (0, 0, 0, 0, 0, 0), bw.mesh_file(f'{key}_inside', inside),
                          bw.acg('Concrete034', tint=(0.50, 0.50, 0.52))),
             bw.mesh_link('floor', (0, 0, 0, 0, 0, 0), bw.mesh_file(f'{key}_floor', floor),
                          bw.acg('Concrete034', tint=(0.36, 0.36, 0.36)))]
    orange = bw.material(texture='gate_frame.png')
    for name, k, away in (('in', 0, -1), ('out', len(line) - 1, 1)):       # an orange frame marks each mouth
        a, b = line[k - 1 if k else 0], line[k if k else 1]
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        ox, oy = away * 0.07 * math.cos(heading), away * 0.07 * math.sin(heading)
        for i, tag in ((0, 'left'), (1, 'right')):
            x, y = middle[i][k]
            links.append(bw.box_link(f'mouth_{name}_{tag}', (x + ox, y + oy, (high + wall) / 2, 0, 0, heading),
                                     (0.12, wall + 0.06, high + wall + 0.06), orange, collide=False))
        x, y = line[k]
        links.append(bw.box_link(f'mouth_{name}_top', (x + ox, y + oy, high + wall / 2, 0, 0, heading),
                                 (0.12, width + 2 * wall + 0.06, wall + 0.06), orange, collide=False))
    return links


# ---------------------------------------------------------------- the delivery farm

def farm(variant):
    """The delivery farm after gate 40: a gravel yard with the drop pad, open to the south-west and
    north-west, where the route comes in and leaves; the barn, two silos, a paddock fence and hay
    bales stand behind it, to the east."""
    dx, dy = course.LONG_DELIVERY
    bx, by = FARM_BARN
    yard = bw.mesh_file('yard', lambda: bw._boxes([((0, 0, 0.01), (15, 15, 0.02))], 2.0))
    bale = bw.mesh_file('bale', bw._bale_mesh)

    def at(name, x, y, links, yaw=0.0):
        return bw.model(name, variant, x, y, yaw, links, level=8.0)

    parts = [
        at('farm_yard', dx, dy, [bw.mesh_link('ground', (0, 0, 0, 0, 0, 0), yard, bw.acg('Gravel043'))]),
        at('drop_pad', dx, dy, [bw.box_link('pad', (0, 0, 0.03, 0, 0, 0), (3, 3, 0.01),
                                            bw.material(texture='pad_drop.png'), collide=False)]),
        at('barn', bx, by, bw.barn_links(10, 14, 5), math.pi),          # its door faces the yard
        at('silo_1', bx - 3.0, by + 15.0, bw.silo_links(2.5, 12)),
        at('silo_2', bx + 4.0, by + 17.0, bw.silo_links(1.8, 9)),
        at('fence_e', bx + 9.0, by, bw.fence_links(14), math.pi / 2),
        at('fence_s', bx + 2.0, by - 11.0, bw.fence_links(14)),
    ]
    bales = [(bx + 7.0, by + 9.0), (bx + 8.6, by + 9.2), (bx + 7.7, by + 10.6), (bx - 2.0, by - 9.0),
             (bx - 0.4, by - 9.2), (bx + 6.5, by - 8.5)]
    parts += [at(f'bale_{k}', x, y, bw._bale_links(bale)) for k, (x, y) in enumerate(bales)]
    return ''.join(parts)


# ---------------------------------------------------------------- plants

def _gaps(start, end, margin=3.0):
    """Stretches of a line (distances from its start) that come too close to the route, a pad or a
    building on the route: a hedge is left open there."""
    length = math.dist(start, end)
    ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
    gaps, open_at = [], None
    for d in np.arange(0.0, length + 0.5, 1.0):
        bad = not bw.is_clear(start[0] + ux * d, start[1] + uy * d, margin)
        if bad and open_at is None:
            open_at = d
        if not bad and open_at is not None:
            gaps.append((max(0.0, open_at - 1.0), d + 1.0))
            open_at = None
    if open_at is not None:
        gaps.append((max(0.0, open_at - 1.0), length))
    return gaps


def plants(variant):
    """A hedge round the start meadow, tree lines on other field boundaries, poplars along the
    road, small woods inside and outside the loop of the route, and single trees and bushes near
    the route as landmarks; everything keeps the clearance to the route by itself."""
    p = bw.Plants(variant)
    rng = np.random.default_rng(88)

    def hedge(start, end):
        p.hedge(start, end, gaps=_gaps(start, end))

    # the start meadow (x -95 to 20, y -30 to 60) and the field north of it
    for a, b in [((-95, -30), (20, -30)), ((20, -30), (20, 60)), ((20, 60), (-95, 60)), ((-95, 60), (-95, -30)),
                 ((-95, 150), (20, 150)), ((20, 70), (150, 70)), ((-235, -20), (-95, -20))]:
        hedge(a, b)
    # tree lines on field boundaries
    for a, b, kinds, spacing in [
            ((-235, -300), (-235, 300), ('oak', 'lime', 'maple'), 30),
            ((150, -300), (150, 300), ('lime', 'oak'), 32),
            ((-95, 150), (-95, 300), ('oak', 'maple'), 30),
            ((-95, -300), (-95, -30), ('maple', 'oak'), 30),
            ((20, -300), (20, -30), ('oak', 'lime'), 32),
            ((20, 160), (150, 160), ('maple', 'lime'), 30),
            ((-235, 105), (-95, 105), ('oak', 'maple'), 30),
            ((-235, 195), (-95, 195), ('lime', 'oak'), 32),
            ((-235, -160), (-95, -160), ('oak', 'maple', 'poplar'), 28),
            ((-95, -140), (20, -140), ('maple', 'oak'), 28),
            ((20, -110), (150, -110), ('oak', 'lime'), 30),
            ((-95, 260), (150, 250), ('lime', 'oak', 'maple'), 30),
            ((199, -180), (300, -180), ('oak', 'maple'), 32), ((199, 100), (300, 100), ('maple', 'lime'), 32)]:
        p.tree_line(a, b, kinds, spacing, bushes=0.7)
    for y in np.arange(-300, 301, 18.0):    # the road: poplars on its far side
        p.tree('poplar', 203.5 + p.rng.normal(0, 0.3), y + p.rng.normal(0, 1.0))
    # small woods: inside the loop of the route and around it
    for x, y, radius, count in [(18, 118, 30, 13), (-42, 96, 22, 8), (62, 132, 20, 7), (-200, 140, 24, 9),
                                (-205, -105, 26, 9), (-20, -190, 28, 10), (95, -170, 26, 9), (-150, 250, 24, 8),
                                (95, 285, 24, 8), (258, -60, 28, 9), (255, 180, 26, 8)]:
        p.wood(x, y, radius, count)
    # landmarks near the route: single trees and bushes 12 to 32 m beside it
    legs = list(zip(ROUTE, ROUTE[1:]))
    for k in range(150):
        (ax, ay), (bx, by) = legs[int(rng.integers(len(legs)))]
        t, side = rng.uniform(), rng.choice([-1, 1]) * rng.uniform(12, 32)
        length = math.dist((ax, ay), (bx, by))
        x = ax + (bx - ax) * t - (by - ay) / length * side
        y = ay + (by - ay) * t + (bx - ax) / length * side
        if cover_at(x, y) in ('road', 'verge', None) or abs(x) > WORLD - 10 or abs(y) > WORLD - 10:
            continue
        if k % 3 == 0:
            p.tree(('oak', 'maple', 'lime', 'maple')[int(rng.integers(4))], x, y, must=False)
        else:
            p.bush(x, y)
    return p


# ---------------------------------------------------------------- ground

def _worn(variant):
    """Worn ground (centre, radius): the doors of the barns, the ends of the alleys, the silo gap,
    the way into the farm yard, and the way into the tunnel (its way out lies at the foot of a hill)."""
    spots = []
    for n in course.tunnels(variant):
        (ax, ay), (bx, by) = course.tunnel_in_base(n, course.tunnel_line(n)[:2])
        back = 2.0 / math.dist((ax, ay), (bx, by))
        spots.append(((ax - (bx - ax) * back, ay - (by - ay) * back), 4.0))
    for n, b in course.LONG_BARNS.items():
        spots += [(_beside(n, forward=side * (b['depth'] / 2 + 4.0)), 5.0) for side in (1, -1)]
    for n, a in course.LONG_ALLEYS.items():
        spots += [(_beside(n, forward=side * (a['length'] / 2 + 2.5)), 4.0) for side in (1, -1)]
    spots += [(_gate(n)[:2], 5.0) for n in course.LONG_SILOS]
    dx, dy = course.LONG_DELIVERY
    spots += [((dx - 8.0, dy - 9.0), 5.0), ((dx - 10.0, dy + 5.0), 5.0), ((FARM_BARN[0] + 1.0, FARM_BARN[1] - 4.0), 6.0)]
    return spots


def ground_parts(variant):
    """Fields, verges and the road as level patches side by side; on top, a few centimetres higher,
    worn ground, the ruts of the farm tracks and grass tufts in the grass fields near the route.
    Built like the ground of the short route (build_worlds.ground_parts)."""
    rng = np.random.default_rng(41)
    patches = {kind: meshes.Mesh() for kind in bw.COVER}
    mirrored = course.VARIANTS[variant][0]

    def put(kind, corners, turn=0.0, z=0.0):
        tile = bw.COVER[kind][1]
        cos, sin = math.cos(turn), math.sin(turn)

        def uv(x, y):
            if kind == 'road':
                return (x - ROAD[0]) / tile, y / tile
            return (x * cos + y * sin) / tile, (y * cos - x * sin) / tile

        if bw.GROUND is None or len(corners) != 4:
            if bw.GROUND and max(bw.ground(x, y) for x, y in corners) > 0:
                raise ValueError(f'a {kind} patch at {corners[0]} lies on a hill')
            patches[kind].flat([(*course.place(variant, x, y)[:2], z) for x, y in corners], [uv(x, y) for x, y in corners])
            return
        (xa, ya), (xb, yb) = corners[0], corners[2]         # a field: level faces, and small ones on the hills
        for x0, y0, x1, y1, hill in _cells(xa, ya, xb, yb):
            cell = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            if not hill:
                patches[kind].flat([(*course.place(variant, x, y)[:2], z) for x, y in cell], [uv(x, y) for x, y in cell])
                continue
            points = [(*course.place(variant, x, y)[:2], z + bw.ground(x, y)) for x, y in cell]
            normals = [_placed_normal(variant, x, y) for x, y in cell]
            uvs = [uv(x, y) for x, y in cell]
            if mirrored:                    # mirrored layouts turn the order round
                points, normals, uvs = points[::-1], normals[::-1], uvs[::-1]
            patches[kind].smooth(points, uvs, normals)

    for (xa, xb), cuts, kinds in FIELD_COLUMNS:
        for ya, yb, kind in zip(cuts, cuts[1:], kinds):
            if kind != 'meadow':
                put(kind, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], turn=float(rng.uniform(0, math.pi)))
                continue
            strips = round((xb - xa) / bw.MOWN_STRIP)
            for k in range(strips):
                x0, x1 = xa + (xb - xa) * k / strips, xa + (xb - xa) * (k + 1) / strips
                put('mown' if k % 2 else 'meadow', [(x0, ya), (x1, ya), (x1, yb), (x0, yb)])
    for (cx, cy), radius in _worn(variant):
        angles = np.linspace(0, 2 * math.pi, 37)[:-1]
        wave = sum(rng.uniform(0.03, 0.09) * np.sin(k * angles + rng.uniform(0, 6.28)) for k in (2, 3, 4))
        rim = [(cx + radius * (0.9 + w) * math.cos(a), cy + radius * (0.9 + w) * math.sin(a)) for a, w in zip(angles, wave)]
        put('worn', [(cx, cy)] + rim + rim[:1], turn=float(rng.uniform(0, 3)), z=0.015)

    ruts = meshes.Mesh()
    for path in TRACKS:
        placed = [course.place(variant, x, y)[:2] for x, y in path]
        for side in (0.8, -0.8):
            ruts.strip(placed, 0.9, 3.6, 0.03, across=0.9, shift=side)
        if any(bw.ground(x, y) for (ax, ay), (bx, by) in zip(path, path[1:])
               for x, y in zip(np.linspace(ax, bx, 20), np.linspace(ay, by, 20))):
            raise ValueError('a farm track crosses a hill')

    # the sign route: a gravel lane from behind gate 40 down the hill to the farm yard; the signs stand on it
    lane = meshes.Mesh()
    if course.signs(variant):
        (gx, gy, _), (dx, dy) = course.LONG_GATES[course.LONG_SIGNS['after'] - 1], course.LONG_DELIVERY
        length = math.dist((gx, gy), (dx, dy))
        ux, uy = (dx - gx) / length, (dy - gy) / length
        steps = np.arange(4.0, length - 8.4, 1.0)

        def edge(along, left):
            x, y = gx + along * ux - left * uy, gy + along * uy + left * ux
            return (*course.place(variant, x, y)[:2], bw.ground(x, y) + 0.04), (along / 2.0, left / 2.0), _placed_normal(variant, x, y)

        for a, b in zip(steps, steps[1:]):
            quad = [edge(a, -1.2), edge(b, -1.2), edge(b, 1.2), edge(a, 1.2)]
            if mirrored:
                quad = quad[::-1]
            lane.smooth(*zip(*quad))

    # grass tufts in clusters beside the route, in the grass fields only
    tufts = meshes.Mesh()
    legs = list(zip(ROUTE, ROUTE[1:]))
    spots = []
    while len(spots) < 220:
        (ax, ay), (bx, by) = legs[int(rng.integers(len(legs)))]
        t, side = rng.uniform(), rng.uniform(-30, 30)
        length = math.dist((ax, ay), (bx, by))
        spots.append((ax + (bx - ax) * t - (by - ay) / length * side, ay + (by - ay) * t + (bx - ax) / length * side))
    dx, dy = course.LONG_DELIVERY
    yard = (dx - 8.5, dy - 8.5, dx + 8.5, dy + 8.5)
    made = tries = 0
    while made < 1500 and tries < 60000:
        tries += 1
        cx, cy = spots[rng.integers(len(spots))]
        x, y = cx + rng.normal(0, 3.5), cy + rng.normal(0, 3.5)
        if (cover_at(x, y) not in GRASS or bw._in_box(x, y, yard)
                or min(math.dist((x, y), q) for q in PADS[:2]) < 3.5
                or any(math.dist((x, y), (kx, ky)) < kr - 3.0 for kx, ky, kr in bw.KEEP_OUT)
                or any(bw._near_path(x, y, path, 2.2) for path in TRACKS)
                or (course.signs(variant) and bw._near_path(x, y, [course.LONG_GATES[course.LONG_SIGNS['after'] - 1][:2],
                                                                   course.LONG_DELIVERY], 2.4))):
            continue
        px, py = course.place(variant, x, y)[:2]
        half = rng.integers(2) * 0.5
        height, width = rng.uniform(0.30, 0.48), rng.uniform(0.55, 0.85)
        turn = rng.uniform(0, math.pi)
        for k in range(2):
            c, s = math.cos(turn + k * math.pi / 2), math.sin(turn + k * math.pi / 2)
            tufts.card((px, py, height / 2 + bw.ground(x, y)), (c * width / 2, s * width / 2, 0), (0, 0, height / 2),
                       (half + 0.01, 0.0, half + 0.49, 0.98), (0.0, 0.0, 1.0))
        made += 1

    visuals = []
    for kind, mesh in patches.items():
        uri = bw.mesh_file(f'ground_{variant}_{kind}', lambda: mesh)
        visuals.append(f'<visual name="{kind}"><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                       f'{bw.acg(bw.COVER[kind][0], tint=bw.COVER[kind][2])}</visual>')
    uri = bw.mesh_file(f'ground_{variant}_ruts', lambda: ruts)
    visuals.append(f'<visual name="ruts"><cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                   f'<material><diffuse>1 1 1 1</diffuse><specular>0.05 0.05 0.05 1</specular>'
                   f'<pbr><metal><albedo_map>{bw.TEX}/{bw.RUTS}</albedo_map><roughness>0.95</roughness>'
                   f'<metalness>0</metalness></metal></pbr></material></visual>')
    if lane.f:
        uri = bw.mesh_file(f'ground_{variant}_lane', lambda: lane)
        visuals.append(f'<visual name="lane"><cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                       f'{bw.acg("Gravel043")}</visual>')
    uri = bw.mesh_file(f'ground_{variant}_tufts', lambda: tufts)
    visuals.append(f'<visual name="tufts"><cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                   f'<material><diffuse>0.82 0.88 0.68 1</diffuse><specular>0.03 0.03 0.03 1</specular>'
                   f'<pbr><metal><albedo_map>{bw.TEX}/{bw.TUFTS}</albedo_map><roughness>0.9</roughness>'
                   f'<metalness>0</metalness></metal></pbr></material></visual>')
    return ''.join(visuals)


def _cells(xa, ya, xb, yb, step=4.0):
    """A field as faces (x0, y0, x1, y1, on a hill): whole where the land is level, cut down to
    `step` metres where a hill lies, so the faces follow its round form."""
    on_hill = any((min(max(cx, xa), xb) - cx) ** 2 + (min(max(cy, ya), yb) - cy) ** 2 < foot * foot
                  for cx, cy, foot, _ in course.HILL_DOMES)
    if not on_hill:
        yield xa, ya, xb, yb, False
    elif xb - xa <= step and yb - ya <= step:
        yield xa, ya, xb, yb, True
    elif xb - xa >= yb - ya:
        yield from _cells(xa, ya, (xa + xb) / 2, yb, step)
        yield from _cells((xa + xb) / 2, ya, xb, yb, step)
    else:
        yield from _cells(xa, ya, xb, (ya + yb) / 2, step)
        yield from _cells(xa, (ya + yb) / 2, xb, yb, step)


def _placed_normal(variant, x, y):
    """The direction square to the ground at a point of the base layout, in the variant."""
    nx, ny, nz = course.hill_normal(x, y)
    mirror, turn = course.VARIANTS[variant]
    if mirror:
        ny = -ny
    if turn:
        nx, ny = -nx, -ny
    return nx, ny, nz


HILL_TILE = 8.0             # m: size of the flat pieces a hill is made of for the physics
FAR_HILL_TILE = 16.0        # the hills away from the route (the last ones of course.HILL_DOMES) get larger pieces
ROUTE_HILLS = 9             # so many hills of course.HILL_DOMES lie on the route or inside its loop


def hill_collisions(variant):
    """The hills for the physics: each one tiled with flat slabs that lie on its round form.

    The simulator cannot collide with a free surface, and a ball does not hold a box that meets it
    with a corner (the drone is made of boxes; tested 20 Dec 2026: such boxes fall through). Boxes on
    boxes are safe. A slab touches the hill so that it lies as much below the round form in its middle
    as above it at its corners: 4 cm with 8 m slabs on a ball of 200 m, 16 cm with the 16 m slabs
    of the far hills."""
    parts = []
    mirror, turn = course.VARIANTS[variant]
    thick = 1.0
    for k, (cx, cy, foot, height) in enumerate(course.HILL_DOMES):
        ball = course.dome_ball(foot, height)
        tile = HILL_TILE if k < ROUTE_HILLS else FAR_HILL_TILE
        n = math.ceil(foot / tile)
        for i in range(-n, n):
            for j in range(-n, n):
                ox, oy = (i + 0.5) * tile, (j + 0.5) * tile         # the slab's middle, from the hill's middle
                nearest = math.hypot(max(abs(ox) - tile / 2, 0.0), max(abs(oy) - tile / 2, 0.0))
                if nearest >= foot:
                    continue
                up = math.sqrt(ball * ball - ox * ox - oy * oy)     # the ball goes on below the level land
                gx, gy = -ox / up, -oy / up                         # rise of the round form along x and y
                top = up - (ball - height) - tile * tile / (8 * ball)
                norm = math.sqrt(gx * gx + gy * gy + 1.0)
                x, y, z = cx + ox + gx / norm * thick / 2, cy + oy + gy / norm * thick / 2, top - thick / (2 * norm)
                px, py = course.place(variant, x, y)[:2]
                if mirror:
                    gy = -gy
                if turn:
                    gx, gy = -gx, -gy
                pitch = math.atan(-gx)
                roll = math.atan(gy * math.cos(pitch))
                size = (tile * math.sqrt(1 + gx * gx) + 0.05, tile * math.sqrt(1 + gy * gy) + 0.05, thick)
                parts.append(f'<collision name="hill_{k}_{len(parts)}"><pose>{px:.3f} {py:.3f} {z:.3f} {roll:.4f} {pitch:.4f} 0</pose>'
                             f'<geometry>{bw._box(size)}</geometry></collision>')
    return ''.join(parts)


def ground_model(variant):
    return ('<model name="ground_plane"><static>true</static><link name="link">'
            '<collision name="collision"><geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>'
            '<surface><friction><ode/></friction><bounce/><contact/></surface></collision>'
            f'{hill_collisions(variant) if bw.GROUND else ""}{ground_parts(variant)}</link></model>')


# ---------------------------------------------------------------- the land around

def power_line(variant):
    """The low-voltage line along the road, far from the route."""
    ys = bw._power_line_meshes()[2]
    poles = bw.mesh_file('power_poles', lambda: bw._power_line_meshes()[0])
    wires = bw.mesh_file('power_wires', lambda: bw._power_line_meshes()[1])
    for y in ys:
        if not bw.is_clear(POWER_LINE_X, y, 1.2):
            raise ValueError('power line too close to the route')
    cols = [((0, y, 4.5, 0, 0, 0), bw._cyl(0.16, 9.0)) for y in ys]
    wire = ('<link name="wires"><visual name="v"><cast_shadows>false</cast_shadows>'
            f'<geometry><mesh><uri>{wires}</uri></mesh></geometry>{bw.material((0.06, 0.06, 0.07))}</visual></link>')
    return bw.model('power_line', variant, POWER_LINE_X, 0, 0,
                    [bw.mesh_link('poles', (0, 0, 0, 0, 0, 0), poles, bw.acg('Bark014'), cols), wire])


def countryside(variant):
    """Farmhouses along the road, barns with silos inside and outside the loop of the route, hay
    bales on the stubble fields (scenery, clear of the route)."""
    rng = np.random.default_rng(78)
    parts = []
    houses = [(212, -250), (215, -222), (211, -128), (214, -96), (212, 20), (215, 52), (211, 150), (214, 182), (212, 272),
              (-262, -210), (-270, 60)]
    for i, (x, y) in enumerate(houses):
        w, d, h = rng.uniform(7, 10), rng.uniform(9, 14), rng.choice([3.5, 4.0, 6.5])
        yaw = math.pi / 2 + rng.normal(0, 0.06) if x > 0 else rng.uniform(0, math.pi)
        if bw.is_level(x, y, 11.0):
            parts.append(bw.model(f'house_{i}', variant, x, y, yaw, bw.house_links(w, d, h)))
    bales = bw.Group('field_bales', variant)
    bale, straw = bw.mesh_file('bale', bw._bale_mesh), bw.acg('ThatchedRoof001A')

    def put_bale(x, y):
        if not bw.is_clear(x, y, 0.9):
            return
        yaw = float(rng.uniform(0, math.pi))
        bales.visual(bale, straw, x, y, yaw, z=0.75)
        bales.solid('bale', x, y, 0.9, bw._box((1.5, 1.2, 1.5)), 0.75, yaw)

    for i, (x, y) in enumerate([(-30, 30), (55, 100), (-60, 190), (-205, 40), (-200, -230), (70, -210), (262, 30)]):
        if not bw.is_clear(x, y, 14.0):
            raise ValueError(f'far barn at ({x}, {y}) is too close to the route')
        yaw = float(rng.uniform(0, math.pi))
        sx, sy = x + 12 * math.cos(yaw), y + 12 * math.sin(yaw)
        if bw.is_level(x, y, 12.0):
            parts.append(bw.model(f'far_barn_{i}', variant, x, y, yaw, bw.barn_links(9, 16, 4.5)))
            if bw.is_clear(sx, sy, 3.0) and bw.is_level(sx, sy, 4.0):
                parts.append(bw.model(f'far_silo_{i}', variant, sx, sy, 0, bw.silo_links(2.2, 10)))
        for _ in range(5):
            r, a = rng.uniform(16, 30), rng.uniform(0, 6.28)
            put_bale(x + r * math.cos(a), y + r * math.sin(a))
    for (xa, xb), cuts, kinds in FIELD_COLUMNS:         # bales left on the stubble fields
        for ya, yb, kind in zip(cuts, cuts[1:], kinds):
            if kind == 'stubble':
                for _ in range(int((xb - xa) * (yb - ya) / 900)):
                    put_bale(rng.uniform(xa + 8, xb - 8), rng.uniform(max(ya, -WORLD + 20) + 8, min(yb, WORLD - 20) - 8))
    return ''.join(parts) + bales.sdf()


# ---------------------------------------------------------------- worlds

def make_world(variant, level, sun_u):
    name = course.world_name(variant, level)
    lvl = course.LONG_LEVELS[level]
    for x, y in PADS:
        if not bw.is_level(x, y, 8.0):
            raise ValueError(f'the pad at ({x}, {y}) does not stand on level ground')
    greenery = plants(variant)
    parts = [bw.world_head(name, lvl.weather), bw.sky_model(sun_u, lvl.weather), ground_model(variant),
             greenery.group.sdf(), power_line(variant), countryside(variant), farm(variant)]
    parts.append(bw.pad_model('pad_start', 0, 0, 'pad_start.png'))
    parts.append(bw.pad_model('pad_land', *course.landing_pad(variant), 'pad_land.png'))
    parts.append(bw.pad_cones('start', 0, 0))
    parts.append('<include><uri>model://x500_fpv</uri><name>x500_fpv_0</name><pose>0 0 0 0 0 0</pose></include>')
    parts.append(bw.pad_cones('land', *course.landing_pad(variant)))
    parts.append(route_buildings(variant, lvl))
    parts += [bw.gate_model(g, lvl.gate_opening, plate=g.number not in course.tunnels(variant))
              for g in course.gates(variant)]
    parts += [bw.pole_model(i + 1, x, y, course.ground(variant, x, y)) for i, (x, y) in enumerate(course.poles(variant))]
    parts += [bw.sign_model(sign) for sign in course.signs(variant)]
    parts.append('\n  </world>\n</sdf>\n')
    (bw.WORLDS / f'{name}.sdf').write_text(''.join(parts))
    return name, greenery.count


def build(sun_u):
    short = (bw.BASE_ROUTE, bw.PADS, bw.KEEP_OUT)
    try:
        for variant in course.LONG + course.HILLS + course.TUNNEL + course.SIGNS:
            bw.use_route(ROUTE, PADS, keep_out(variant), ground=course.hills_at if course.hilly(variant) else None)
            print(f'variant {variant}: route {course.route_length(variant):.1f} m')
            for level in course.LONG_LEVELS:
                print('  ', make_world(variant, level, sun_u))
    finally:
        bw.use_route(*short)
