"""Simple OBJ meshes for the course worlds, with texture coordinates in metres.

Gazebo's box, cylinder and plane shapes stretch one texture image over a whole face, so a
40 m grass tile or a 14 m barn wall gets one blurred picture. These meshes repeat the texture at
its real size instead (for example every 3 m for grass), and each surface exists once, so no two
faces lie on top of each other (no flickering).
"""
import math
from pathlib import Path

import numpy as np


class Mesh:
    def __init__(self):
        self.v, self.vt, self.vn, self.f = [], [], [], []

    def _add(self, points, uvs, normal):
        base_v, base_t = len(self.v), len(self.vt)
        self.vn.append(normal)
        n = len(self.vn)
        self.v += [tuple(p) for p in points]
        self.vt += [tuple(t) for t in uvs]
        idx = [(base_v + k + 1, base_t + k + 1, n) for k in range(len(points))]
        for k in range(1, len(points) - 1):
            self.f.append((idx[0], idx[k], idx[k + 1]))

    def polygon(self, points, tile, normal=None, origin=None, u_axis=None):
        """A flat convex polygon (counter-clockwise seen from outside); texture mapped in metres
        along u_axis and the in-plane axis perpendicular to it."""
        p = np.array(points, float)
        if normal is None:
            normal = np.cross(p[1] - p[0], p[2] - p[0])
        normal = np.asarray(normal, float) / np.linalg.norm(normal)
        if np.cross(p[1] - p[0], p[2] - p[0]) @ normal < 0:
            p = p[::-1]                    # counter-clockwise seen from the normal side (front face)
        if u_axis is None:
            up = np.array([0, 0, 1.0])
            u_axis = np.cross(up, normal) if abs(normal[2]) < 0.9 else np.array([1.0, 0, 0])
        u = np.asarray(u_axis, float) / np.linalg.norm(u_axis)
        v = np.cross(normal, u)
        o = p[0] if origin is None else np.asarray(origin, float)
        uvs = [((q - o) @ u / tile, (q - o) @ v / tile) for q in p]
        self._add(p, uvs, tuple(normal))

    def box(self, center, size, tile, skip_bottom=True):
        cx, cy, cz = center
        hx, hy, hz = (s / 2 for s in size)
        c = [(cx + sx * hx, cy + sy * hy, cz + sz * hz)
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        # corners: 0 ---, 1 +--, 2 -+-, 3 ++-, 4 --+, 5 +-+, 6 -++, 7 +++
        faces = [((4, 5, 7, 6), (0, 0, 1)), ((1, 3, 7, 5), (1, 0, 0)), ((2, 0, 4, 6), (-1, 0, 0)),
                 ((3, 2, 6, 7), (0, 1, 0)), ((0, 1, 5, 4), (0, -1, 0))]
        if not skip_bottom:
            faces.append(((0, 2, 3, 1), (0, 0, -1)))
        for quad, n in faces:
            self.polygon([c[k] for k in quad], tile, n)

    def cylinder(self, radius, height, tile, segments=32, z0=0.0, caps=True, axis='z'):
        ring = [(radius * math.cos(2 * math.pi * k / segments), radius * math.sin(2 * math.pi * k / segments))
                for k in range(segments + 1)]
        circumference = 2 * math.pi * radius
        for k in range(segments):
            (x0, y0), (x1, y1) = ring[k], ring[k + 1]
            pts = [(x0, y0, z0), (x1, y1, z0), (x1, y1, z0 + height), (x0, y0, z0 + height)]
            u0, u1 = circumference * k / segments / tile, circumference * (k + 1) / segments / tile
            uvs = [(u0, 0), (u1, 0), (u1, height / tile), (u0, height / tile)]
            mid = (k + 0.5) / segments * 2 * math.pi
            self._add([_axis(q, axis) for q in pts], uvs, _axis((math.cos(mid), math.sin(mid), 0), axis))
        if caps:
            for z, sign in ((z0 + height, 1), (z0, -1)):
                pts = [(x, y, z) for x, y in (ring[:-1] if sign > 0 else ring[-2::-1])]
                uvs = [(x / tile, y / tile) for x, y, _ in pts]
                self._add([_axis(q, axis) for q in pts], uvs, _axis((0, 0, sign), axis))

    def cone(self, radius, height, tile, z0, segments=32, overhang=0.0):
        r = radius + overhang
        apex = (0.0, 0.0, z0 + height)
        slant = math.hypot(r, height)
        for k in range(segments):
            a0, a1 = 2 * math.pi * k / segments, 2 * math.pi * (k + 1) / segments
            p0 = (r * math.cos(a0), r * math.sin(a0), z0)
            p1 = (r * math.cos(a1), r * math.sin(a1), z0)
            mid = (a0 + a1) / 2
            n = (height * math.cos(mid), height * math.sin(mid), r)
            u0, u1 = r * a0 / tile, r * a1 / tile
            self._add([p0, p1, apex], [(u0, 0), (u1, 0), ((u0 + u1) / 2, slant / tile)], tuple(np.array(n) / np.linalg.norm(n)))

    def smooth(self, points, uvs, normals):
        """A convex polygon with its own normal at every corner (rounded shapes, foliage)."""
        base_v, base_t, base_n = len(self.v), len(self.vt), len(self.vn)
        self.v += [tuple(p) for p in points]
        self.vt += [tuple(t) for t in uvs]
        self.vn += [tuple(n) for n in normals]
        idx = [(base_v + k + 1, base_t + k + 1, base_n + k + 1) for k in range(len(points))]
        for k in range(1, len(points) - 1):
            self.f.append((idx[0], idx[k], idx[k + 1]))

    def flat(self, points, uvs):
        """A level convex polygon facing up, with given texture coordinates (ground, roads)."""
        p = [tuple(q) for q in points]
        area = sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p)))
        if area < 0:                       # mirrored layouts turn the order round
            p, uvs = p[::-1], list(uvs)[::-1]
        self._add(p, uvs, (0.0, 0.0, 1.0))

    def tube(self, p0, p1, r0, r1, tile, segments=8, closed=False):
        """A round, tapered bar from p0 to p1 (trunks, branches, poles, wires), smoothly shaded."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        axis = p1 - p0
        length = np.linalg.norm(axis)
        axis = axis / length
        side = np.cross(axis, (0, 0, 1.0)) if abs(axis[2]) < 0.95 else np.array([1.0, 0, 0])
        side = side / np.linalg.norm(side)
        other = np.cross(axis, side)
        around = 2 * math.pi * max(r0, r1)
        ring = [math.cos(2 * math.pi * k / segments) * side + math.sin(2 * math.pi * k / segments) * other
                for k in range(segments + 1)]
        for k in range(segments):
            n0, n1 = ring[k], ring[k + 1]
            u0, u1 = around * k / segments / tile, around * (k + 1) / segments / tile
            self.smooth([p0 + r0 * n0, p0 + r0 * n1, p1 + r1 * n1, p1 + r1 * n0],
                        [(u0, 0), (u1, 0), (u1, length / tile), (u0, length / tile)], [n0, n1, n1, n0])
        if closed:
            top = [p1 + r1 * n for n in ring[:-1]]
            self.smooth(top, [(q[0] / tile, q[1] / tile) for q in top], [axis] * segments)

    def blob(self, center, radii, rng, place_uv, shade_from=None, rough=0.22):
        """A lumpy ball (tree crown part, bush): a 80-face ball with randomly moved corners.
        place_uv(triangle in its own plane, metres) returns the texture coordinates of a face;
        the normals lean towards the direction from shade_from, so that several blobs are lit as
        one crown."""
        center, radii = np.asarray(center, float), np.asarray(radii, float)
        corners, faces = _ball()
        scale = 1 + rough * rng.uniform(-1, 1, len(corners))
        pts = center + corners * scale[:, None] * radii
        normals = corners / radii
        if shade_from is not None:
            out = pts - np.asarray(shade_from, float)
            out /= np.linalg.norm(out, axis=1)[:, None]
            normals = normals / np.linalg.norm(normals, axis=1)[:, None] + out
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        for a, b, c in faces:
            tri = pts[[a, b, c]]
            e1 = tri[1] - tri[0]
            x_axis = e1 / np.linalg.norm(e1)
            n = np.cross(e1, tri[2] - tri[0])
            y_axis = np.cross(n / np.linalg.norm(n), x_axis)
            flat = [((q - tri[0]) @ x_axis, (q - tri[0]) @ y_axis) for q in tri]
            self.smooth(tri, place_uv(flat), normals[[a, b, c]])

    def card(self, center, right, up, uv, normal):
        """A flat cut-out picture seen from both sides (leaf clusters, grass): centre, half-size
        vectors, texture rectangle (u0, v0, u1, v1) and the normal used for lighting on both sides."""
        c, r, u = np.asarray(center, float), np.asarray(right, float), np.asarray(up, float)
        pts = [c - r - u, c + r - u, c + r + u, c - r + u]
        u0, v0, u1, v1 = uv
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.smooth(pts, uvs, [normal] * 4)
        self.smooth(pts[::-1], uvs[::-1], [normal] * 4)

    def strip(self, path, width, tile, z, across=None, shift=0.0):
        """A level ribbon along a path (tracks, wheel ruts): texture every `tile` metres along it;
        across it once over `across` metres (default: the same tile). `shift` moves the ribbon to
        the left of the path."""
        src = np.array(path, float)
        p, left = src.copy(), []
        for k in range(len(src)):
            d_in = src[k] - src[k - 1] if k > 0 else src[1] - src[0]
            d_out = src[k + 1] - src[k] if k < len(src) - 1 else d_in
            d_in, d_out = d_in / np.linalg.norm(d_in), d_out / np.linalg.norm(d_out)
            n_in, n_out = np.array([-d_in[1], d_in[0]]), np.array([-d_out[1], d_out[0]])
            miter = n_in + n_out
            miter = miter / np.linalg.norm(miter)
            miter = miter / max(0.5, miter @ n_in)
            left.append(miter * (width / 2))
            p[k] = src[k] + miter * shift
        along = 0.0
        for k in range(len(p) - 1):
            step = np.linalg.norm(p[k + 1] - p[k])
            v0, v1 = along / tile, (along + step) / tile
            u1 = width / (across or tile)
            quad = [(*(p[k] - left[k]), z), (*(p[k + 1] - left[k + 1]), z), (*(p[k + 1] + left[k + 1]), z),
                    (*(p[k] + left[k]), z)]
            self._add(quad, [(u1, v0), (u1, v1), (0, v1), (0, v0)], (0.0, 0.0, 1.0))
            along += step

    def write(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = ['# generated by experiment/sim/meshes.py']
        index = {}
        for key, fmt, rows in (('v', '{:.3f} {:.3f} {:.3f}', self.v), ('vt', '{:.4f} {:.4f}', self.vt),
                               ('vn', '{:.3f} {:.3f} {:.3f}', self.vn)):
            seen, index[key] = {}, []
            for row in rows:               # equal corners are written once
                text = fmt.format(*row)
                if text not in seen:
                    seen[text] = len(seen) + 1
                    lines.append(f'{key} {text}')
                index[key].append(seen[text])
        lines += ['f ' + ' '.join(f'{index["v"][a - 1]}/{index["vt"][b - 1]}/{index["vn"][c - 1]}' for a, b, c in face)
                  for face in self.f]
        path.write_text('\n'.join(lines) + '\n')


def _axis(p, axis):
    """Cylinders are built along z; 'y' lays one on its side along y (hay bales)."""
    x, y, z = p
    return (x, z, -y) if axis == 'y' else (x, y, z)


def gable_walls(width, depth, wall, tile):
    """Four walls and the two gable triangles of a building with a 45 degree roof (ridge along y)."""
    m = Mesh()
    hw, hd = width / 2, depth / 2
    ridge = wall + hw
    m.polygon([(hw, -hd, 0), (hw, hd, 0), (hw, hd, wall), (hw, -hd, wall)], tile, (1, 0, 0))
    m.polygon([(-hw, hd, 0), (-hw, -hd, 0), (-hw, -hd, wall), (-hw, hd, wall)], tile, (-1, 0, 0))
    m.polygon([(hw, hd, 0), (-hw, hd, 0), (-hw, hd, wall), (0, hd, ridge), (hw, hd, wall)], tile, (0, 1, 0))
    m.polygon([(-hw, -hd, 0), (hw, -hd, 0), (hw, -hd, wall), (0, -hd, ridge), (-hw, -hd, wall)], tile, (0, -1, 0))
    return m


def open_barn(width, depth, wall, door_width, door_height, tile, thick=0.2):
    """A barn that can be flown through: side walls and two gable ends with a door opening each
    (ridge and flight direction along y). Every wall has an outer and an inner face, so the walls
    are visible from inside, and the door openings have jambs of the wall thickness."""
    m = Mesh()
    hw, hd, hdw = width / 2, depth / 2, door_width / 2
    ridge = wall + hw
    for side in (1, -1):
        # side walls, outside and inside
        for x, n in ((side * hw, side), (side * (hw - thick), -side)):
            m.polygon([(x, -hd, 0), (x, hd, 0), (x, hd, wall), (x, -hd, wall)], tile, (n, 0, 0), origin=(x, -hd, 0))
        # gable ends with the door, outside and inside
        for y, n, inset in ((side * hd, side, 0.0), (side * (hd - thick), -side, thick)):
            w = hw - inset
            o = (-hw, y, 0)
            m.polygon([(-w, y, 0), (-hdw, y, 0), (-hdw, y, wall), (-w, y, wall)], tile, (0, n, 0), origin=o)
            m.polygon([(hdw, y, 0), (w, y, 0), (w, y, wall), (hdw, y, wall)], tile, (0, n, 0), origin=o)
            m.polygon([(-hdw, y, door_height), (hdw, y, door_height), (hdw, y, wall), (-hdw, y, wall)], tile,
                      (0, n, 0), origin=o)
            m.polygon([(-w, y, wall), (w, y, wall), (0, y, ridge - inset)], tile, (0, n, 0), origin=o)
        # door jambs and lintel underside
        y0, y1 = sorted((side * hd, side * (hd - thick)))
        for x, n in ((hdw, -1), (-hdw, 1)):
            m.polygon([(x, y0, 0), (x, y1, 0), (x, y1, door_height), (x, y0, door_height)], tile, (n, 0, 0))
        m.polygon([(-hdw, y0, door_height), (hdw, y0, door_height), (hdw, y1, door_height), (-hdw, y1, door_height)],
                  tile, (0, 0, -1))
    return m


def gable_roof(width, depth, wall, tile, eave=0.45, gable=0.35, thick=0.12):
    """Two roof slabs over gable_walls, with overhangs; texture lines run down the slope."""
    m = Mesh()
    hw, hd = width / 2, depth / 2 + gable
    ridge = wall + width / 2
    lift = thick * math.sqrt(2)            # the slab sits on the wall top edge
    for side in (1, -1):
        x_e, z_e = side * (hw + eave), wall - eave
        top = [(0, -hd, ridge + lift), (0, hd, ridge + lift), (x_e, hd, z_e + lift), (x_e, -hd, z_e + lift)]
        if side < 0:
            top = [top[1], top[0], top[3], top[2]]
        n_top = np.array([side * 1.0, 0, 1.0]) / math.sqrt(2)
        m.polygon(top, tile, n_top, u_axis=(0, 1, 0))
        under = [(q[0], q[1], q[2] - lift) for q in reversed(top)]
        m.polygon(under, tile, -n_top, u_axis=(0, 1, 0))
        for y in (hd, -hd):                # slab ends at the gables
            a, b = (0, y, ridge), (x_e, y, z_e)
            end = [a, b, (b[0], y, b[2] + lift), (0, y, ridge + lift)]
            n = (0, 1 if y > 0 else -1, 0)
            if (side > 0) == (y > 0):
                end = end[::-1]
            m.polygon(end, tile, n)
        eave_edge = [(x_e, -hd, z_e), (x_e, hd, z_e), (x_e, hd, z_e + lift), (x_e, -hd, z_e + lift)]
        if side < 0:
            eave_edge = eave_edge[::-1]
        m.polygon(eave_edge, tile, (side, 0, 0))
    return m


def ground(tiles, tile_size, tile):
    """Flat ground from square tiles given by their centres; texture every `tile` metres."""
    m = Mesh()
    h = tile_size / 2
    for x, y in tiles:
        m.polygon([(x - h, y - h, 0), (x + h, y - h, 0), (x + h, y + h, 0), (x - h, y + h, 0)], tile, (0, 0, 1),
                  origin=(0, 0, 0), u_axis=(1, 0, 0))
    return m


def _ball():
    """Corners (unit vectors) and faces of a ball of 80 triangles: an icosahedron divided once."""
    t = (1 + math.sqrt(5)) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
         (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11),
         (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(q, float) / math.sqrt(1 + t * t) for q in v]
    middle, faces = {}, []

    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in middle:
            m = v[a] + v[b]
            v.append(m / np.linalg.norm(m))
            middle[key] = len(v) - 1
        return middle[key]

    for a, b, c in f:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        faces += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    return np.array(v), faces


def dome(radius, low, turn, segments=48, rings=14):
    """The sky seen from inside: a ball section from `low` degrees (below the horizon) up to the
    zenith. The picture is a panorama strip: u runs clockwise seen from above, starting at the
    angle `turn` (rad), v from the lower edge to the zenith."""
    m = Mesh()
    lo = math.radians(low)

    def corner(i, j):
        u, v = i / segments, j / rings
        a, e = turn - 2 * math.pi * u, lo + (math.pi / 2 - lo) * v
        p = (radius * math.cos(e) * math.cos(a), radius * math.cos(e) * math.sin(a), radius * math.sin(e))
        return p, (u, v), tuple(-q / radius for q in p)

    for i in range(segments):
        for j in range(rings):
            quad = [corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)]
            m.smooth(*zip(*quad))
    return m
