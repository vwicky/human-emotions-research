# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""Generate the course textures and the Gazebo worlds (4 variants x 3 levels).

Run: uv run experiment/sim/build_worlds.py
Output: experiment/sim/models/course_assets/textures/*.png and experiment/sim/worlds/*.sdf
"""
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import course
import meshes

HERE = Path(__file__).resolve().parent
TEXTURES = HERE / 'models' / 'course_assets' / 'textures'
WORLDS = HERE / 'worlds'
TEX = 'model://course_assets/textures'
FONT = '/System/Library/Fonts/Helvetica.ttc'

FRAME = 0.15          # gate bar thickness, m
GROUND_TILE = 40.0    # m per ground texture tile
GROUND_TILES = 10     # tiles per side (400 m x 400 m)


# ---------------------------------------------------------------- textures

def make_textures():
    """Drawn textures for the course objects (gates, pads, poles); the scenery uses photo
    materials (fetch_textures.py)."""
    TEXTURES.mkdir(parents=True, exist_ok=True)

    # gate frame: orange with black diagonal bands, as on race and inspection gates
    yy, xx = np.mgrid[0:256, 0:1024]
    band = ((xx + yy) // 64) % 2 == 0
    frame = np.where(band[..., None], np.array([255, 120, 0]), np.array([25, 25, 25])).astype(np.uint8)
    Image.fromarray(frame).save(TEXTURES / 'gate_frame.png')
    Image.fromarray(np.ascontiguousarray(np.rot90(frame))).save(TEXTURES / 'gate_post.png')

    font = ImageFont.truetype(FONT, 300)
    small_font = ImageFont.truetype(FONT, 120)

    # gate number panels
    for i in range(1, len(course.BASE_GATES) + 1):
        img = Image.new('RGB', (512, 360), (20, 24, 30))
        d = ImageDraw.Draw(img)
        d.rectangle([8, 8, 503, 351], outline=(255, 140, 0), width=14)
        d.text((256, 180), str(i), font=font, fill=(255, 255, 255), anchor='mm')
        img.save(TEXTURES / f'gate_{i}.png')

    # start and landing pads
    for name, label, colour in [('pad_start', 'START', (40, 110, 200)), ('pad_land', 'H', (200, 60, 40))]:
        img = Image.new('RGB', (512, 512), (235, 235, 235))
        d = ImageDraw.Draw(img)
        d.ellipse([24, 24, 488, 488], outline=colour, width=28)
        d.text((256, 262), label, font=font if label == 'H' else small_font, fill=colour, anchor='mm')
        img.save(TEXTURES / f'{name}.png')

    # drop pad of the delivery yard
    img = Image.new('RGB', (512, 512), (245, 200, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 501, 501], outline=(20, 20, 20), width=24)
    d.rectangle([186, 120, 326, 250], outline=(20, 20, 20), width=14)          # a parcel
    d.line([186, 165, 326, 165], fill=(20, 20, 20), width=10)
    d.text((256, 360), 'DROP', font=ImageFont.truetype(FONT, 110), fill=(20, 20, 20), anchor='mm')
    img.save(TEXTURES / 'pad_drop.png')

    # slalom pole: red and white bands
    img = Image.new('RGB', (64, 512), (240, 240, 240))
    d = ImageDraw.Draw(img)
    for k in range(0, 512, 128):
        d.rectangle([0, k, 63, k + 63], fill=(210, 30, 30))
    img.save(TEXTURES / 'pole.png')


# ---------------------------------------------------------------- SDF pieces

def material(rgb=None, texture=None, normal=None):
    if texture:
        normal_map = f'<normal_map>{TEX}/{normal}</normal_map>' if normal else ''
        return (f'<material><diffuse>1 1 1 1</diffuse><specular>0.1 0.1 0.1 1</specular>'
                f'<pbr><metal><albedo_map>{TEX}/{texture}</albedo_map>{normal_map}'
                f'<roughness>0.9</roughness><metalness>0</metalness></metal></pbr></material>')
    r, g, b = rgb
    return (f'<material><ambient>{r} {g} {b} 1</ambient><diffuse>{r} {g} {b} 1</diffuse>'
            f'<specular>0.2 0.2 0.2 1</specular></material>')


def box_link(name, pose, size, mat, collide=True):
    geom = f'<geometry><box><size>{size[0]:.3f} {size[1]:.3f} {size[2]:.3f}</size></box></geometry>'
    col = f'<collision name="c">{geom}</collision>' if collide else ''
    return (f'<link name="{name}"><pose>{" ".join(f"{v:.3f}" for v in pose)}</pose>'
            f'<visual name="v">{geom}{mat}</visual>{col}</link>')


def gate_model(gate, opening):
    w, t = opening, FRAME
    top = gate.z + w / 2 + t / 2
    bottom = gate.z - w / 2 - t / 2
    side = w / 2 + t / 2
    post_h = top + t / 2
    orange = material(texture='gate_frame.png')
    upright = material(texture='gate_post.png')
    links = [
        box_link('post_left', (0, side, post_h / 2, 0, 0, 0), (t, t, post_h), upright),
        box_link('post_right', (0, -side, post_h / 2, 0, 0, 0), (t, t, post_h), upright),
        box_link('bar_top', (0, 0, top, 0, 0, 0), (t, w + 2 * t, t), orange),
        box_link('number', (0, 0, top + 0.55, 0, 0, 0), (0.04, 1.0, 0.7), material(texture=f'gate_{gate.number}.png')),
    ]
    if bottom > 0.3:
        links.append(box_link('bar_bottom', (0, 0, bottom, 0, 0, 0), (t, w + 2 * t, t), orange))
    return (f'<model name="gate_{gate.number}"><static>true</static>'
            f'<pose>{gate.x:.3f} {gate.y:.3f} 0 0 0 {gate.yaw:.4f}</pose>{"".join(links)}</model>')


def pole_model(i, x, y):
    geom = '<geometry><cylinder><radius>0.25</radius><length>6</length></cylinder></geometry>'
    return (f'<model name="pole_{i}"><static>true</static><pose>{x:.3f} {y:.3f} 3 0 0 0</pose>'
            f'<link name="link"><visual name="v">{geom}{material(texture="pole.png")}</visual>'
            f'<collision name="c">{geom}</collision></link></model>')


def pad_model(name, x, y, texture):
    return (f'<model name="{name}"><static>true</static><pose>{x:.3f} {y:.3f} 0.01 0 0 0</pose>'
            f'{box_link("link", (0, 0, 0, 0, 0, 0), (3, 3, 0.02), material(texture=texture), collide=False)}</model>')


def ground_model():
    """Meadow in the course area, ploughed and stubble fields around it; photo materials repeated
    every few metres on generated meshes (no plane is stretched over a whole tile)."""
    half = GROUND_TILE * GROUND_TILES / 2
    rng = np.random.default_rng(40)
    tiles = {'grass': [], 'soil': [], 'stubble': []}
    for i in range(GROUND_TILES):
        for j in range(GROUND_TILES):
            x = -half + GROUND_TILE * (i + 0.5)
            y = -half + GROUND_TILE * (j + 0.5)
            field = abs(x) > COURSE_BOX[0] + 10 or abs(y) > COURSE_BOX[1] + 10
            kind = str(rng.choice(['soil', 'stubble', 'grass'], p=[0.35, 0.35, 0.3])) if field else 'grass'
            tiles[kind].append((x, y))
    visuals = []
    for kind, (asset, tile) in {'grass': ('Grass004', 3.0), 'soil': ('Ground048', 4.0),
                                'stubble': ('ThatchedRoof001A', 3.0)}.items():
        uri = mesh_file(f'ground_{kind}', lambda: meshes.ground(tiles[kind], GROUND_TILE, tile))
        visuals.append(f'<visual name="{kind}"><geometry><mesh><uri>{uri}</uri></mesh></geometry>{acg(asset)}</visual>')
    return ('<model name="ground_plane"><static>true</static><link name="link">'
            '<collision name="collision"><geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>'
            '<surface><friction><ode/></friction><bounce/><contact/></surface></collision>'
            f'{"".join(visuals)}</link></model>')


FUEL = 'https://fuel.gazebosim.org/1.0/OpenRobotics/models'   # CC0 models, cached locally
COURSE_BOX = (60.0, 110.0)  # |x|, |y| that holds the route of every variant; scenery stays outside


def fuel(model, name, x, y, yaw=0.0):
    return (f'<include><uri>{FUEL}/{model}</uri><name>{name}</name>'
            f'<pose>{x:.2f} {y:.2f} 0 0 0 {yaw:.2f}</pose></include>')


def scenery():
    """Trees and buildings around the course, for depth and motion cues; none near any route."""
    rng = np.random.default_rng(2026)

    def outside_point(r_min, r_max):
        while True:
            r, a = rng.uniform(r_min, r_max), rng.uniform(0, 2 * math.pi)
            x, y = r * math.cos(a), r * math.sin(a)
            if abs(x) > COURSE_BOX[0] or abs(y) > COURSE_BOX[1]:
                return x, y

    parts = []
    for i in range(70):
        x, y = outside_point(65, 180)
        parts.append(fuel('Oak tree' if i % 3 else 'Pine Tree', f'tree_{i}', x, y, rng.uniform(0, 6.28)))
    for i in range(9):                          # farmhouses of a village around the fields
        a = 2 * math.pi * i / 9 + 0.3
        r = rng.uniform(130, 175)               # outside the course box at every angle
        w, d, h = rng.uniform(7, 10), rng.uniform(9, 14), rng.choice([3.5, 4.0, 6.5])
        parts.append(model(f'house_{i}', 'a', r * math.cos(a), r * math.sin(a), a + math.pi / 2,
                           house_links(w, d, h)))
    return ''.join(parts)


MESHES = HERE / 'models' / 'course_assets' / 'meshes'
_written = set()


def mesh_file(name, build):
    """Writes a generated mesh once per build and returns its model:// address."""
    if name not in _written:
        build().write(MESHES / f'{name}.obj')
        _written.add(name)
    return f'model://course_assets/meshes/{name}.obj'


def acg(asset, metalness=0.0):
    """Photo material from ambientCG (CC0): colour, normal and roughness maps (fetch_textures.py)."""
    base = f'{TEX}/acg/{asset}'
    return (f'<material><diffuse>1 1 1 1</diffuse><specular>0.2 0.2 0.2 1</specular>'
            f'<pbr><metal><albedo_map>{base}/{asset}_color.jpg</albedo_map>'
            f'<normal_map>{base}/{asset}_normal.jpg</normal_map>'
            f'<roughness_map>{base}/{asset}_roughness.jpg</roughness_map><metalness>{metalness}</metalness></metal></pbr>'
            f'</material>')


def _pose(pose):
    return ' '.join(f'{v:.3f}' for v in pose)


def mesh_link(name, pose, uri, mat, collisions=()):
    """A link with a mesh visual and simple collision shapes [(pose, geometry xml)]."""
    cols = ''.join(f'<collision name="c{k}"><pose>{_pose(cp)}</pose><geometry>{geom}</geometry></collision>'
                   for k, (cp, geom) in enumerate(collisions))
    return (f'<link name="{name}"><pose>{_pose(pose)}</pose>'
            f'<visual name="v"><geometry><mesh><uri>{uri}</uri></mesh></geometry>{mat}</visual>{cols}</link>')


def _box(size):
    return f'<box><size>{size[0]:.3f} {size[1]:.3f} {size[2]:.3f}</size></box>'


def _cyl(radius, length):
    return f'<cylinder><radius>{radius:.3f}</radius><length>{length:.3f}</length></cylinder>'


def gable_building(width, depth, wall, wall_asset, roof_asset, wall_tile, roof_tile, roof_metal=0.0):
    """Walls with two gables and a 45 degree roof with overhangs (ridge along the local y axis)."""
    key = f'{width:.1f}x{depth:.1f}x{wall:.1f}'
    walls = mesh_file(f'walls_{key}_{wall_tile}', lambda: meshes.gable_walls(width, depth, wall, wall_tile))
    roof = mesh_file(f'roof_{key}_{roof_tile}', lambda: meshes.gable_roof(width, depth, wall, roof_tile))
    half = width / 2
    slab = (half + 0.45) * math.sqrt(2)
    roof_cols = [((side * (half / 2 + 0.2), 0, wall + half / 2 - 0.1, 0, side * math.pi / 4, 0),
                  _box((slab, depth + 0.7, 0.2))) for side in (1, -1)]
    return [mesh_link('walls', (0, 0, 0, 0, 0, 0), walls, acg(wall_asset),
                      [((0, 0, wall / 2, 0, 0, 0), _box((width, depth, wall)))]),
            mesh_link('roof', (0, 0, 0, 0, 0, 0), roof, acg(roof_asset, roof_metal), roof_cols)]


def barn_links(width, depth, wall):
    links = gable_building(width, depth, wall, 'WoodSiding005', 'CorrugatedSteel005', 2.5, 2.0, 0.15)
    door = mesh_file('barn_door', lambda: _boxes([((0, 0, 1.9), (0.08, 3.4, 3.8))], 1.2))
    links.append(mesh_link('door', (width / 2 + 0.04, 0, 0, 0, 0, 0), door, acg('Planks040')))
    return links


def open_barn_links(width, depth, wall, door_width, door_height, thick=0.2):
    """The barn on the route: flown through from one gable door to the other (along its y axis).
    Collisions: the walls as separate boxes around the two door openings, the gables as steps."""
    key = f'{width:.1f}x{depth:.1f}x{wall:.1f}'
    walls = mesh_file(f'open_barn_{key}_d{door_width:.1f}',
                      lambda: meshes.open_barn(width, depth, wall, door_width, door_height, 2.5, thick))
    roof = mesh_file(f'roof_{key}_2.0', lambda: meshes.gable_roof(width, depth, wall, 2.0))
    floor = mesh_file(f'barn_floor_{key}', lambda: _boxes([((0, 0, 0.015), (width - 2 * thick, depth, 0.03))], 2.0))
    hw, hd, hdw = width / 2, depth / 2, door_width / 2
    cols = [((side * (hw - thick / 2), 0, wall / 2, 0, 0, 0), _box((thick, depth, wall))) for side in (1, -1)]
    for end in (1, -1):
        y = end * (hd - thick / 2)
        for side in (1, -1):
            cols.append(((side * (hw + hdw) / 2, y, wall / 2, 0, 0, 0), _box((hw - hdw, thick, wall))))
        cols.append(((0, y, (door_height + wall) / 2, 0, 0, 0), _box((door_width, thick, wall - door_height))))
        steps = 4
        for k in range(steps):
            cols.append(((0, y, wall + hw * (k + 0.5) / steps, 0, 0, 0),
                         _box((width * (1 - (k + 0.5) / steps), thick, hw / steps))))
    slab = (hw + 0.45) * math.sqrt(2)
    roof_cols = [((side * (hw / 2 + 0.2), 0, wall + hw / 2 - 0.1, 0, side * math.pi / 4, 0),
                  _box((slab, depth + 0.7, 0.2))) for side in (1, -1)]
    return [mesh_link('walls', (0, 0, 0, 0, 0, 0), walls, acg('WoodSiding005'), cols),
            mesh_link('roof', (0, 0, 0, 0, 0, 0), roof, acg('CorrugatedSteel005', 0.15), roof_cols),
            mesh_link('floor', (0, 0, 0, 0, 0, 0), floor, acg('Planks040'))]


def route_buildings(variant, lvl):
    """The buildings the route goes through: the barn around gate 4 and the alley around gate 9
    (two sheds and a canopy between their roofs). Door and alley width follow the level."""
    b, a = course.BARN, course.ALLEY
    parts = [model('route_barn', variant, b['x'], b['y'], 0,
                   open_barn_links(b['width'], b['depth'], b['wall'], lvl.door_width, b['door_height']))]
    offset = lvl.alley_width / 2 + a['shed_width'] / 2
    for name, side in (('west', -1), ('east', 1)):
        parts.append(model(f'alley_shed_{name}', variant, a['x'] + side * offset, a['y'], 0,
                           gable_building(a['shed_width'], a['length'], a['wall'], 'Plaster001',
                                          'RoofingTiles012A', 2.0, 1.6)))
    # the canopy rests on the two roofs, which reach its height this far behind the alley walls
    reach = a['canopy'] - a['wall']
    span = lvl.alley_width + 2 * reach + 0.6
    canopy = mesh_file(f'alley_canopy_{span:.1f}', lambda: _boxes([((0, 0, 0), (span, a['length'], 0.12))], 2.0))
    parts.append(model('alley_canopy', variant, a['x'], a['y'], 0,
                       [mesh_link('canopy', (0, 0, a['canopy'], 0, 0, 0), canopy, acg('CorrugatedSteel005', 0.15),
                                  [((0, 0, 0, 0, 0, 0), _box((span, a['length'], 0.12)))])]))
    return ''.join(parts)


def house_links(width, depth, wall):
    links = gable_building(width, depth, wall, 'Plaster001', 'RoofingTiles012A', 2.0, 1.6)
    glass = material((0.10, 0.13, 0.17))
    frame = material((0.92, 0.92, 0.90))
    n = max(2, int(depth // 2.6))
    floors = [1.5] + ([4.4] if wall > 5 else [])
    for side in (1, -1):
        for k in range(n):
            y = -depth / 2 + (k + 0.5) * depth / n
            for f, z in enumerate(floors):
                links.append(box_link(f'frame_{side}_{k}_{f}', (side * (width / 2 + 0.02), y, z, 0, 0, 0),
                                      (0.04, 1.15, 1.35), frame, collide=False))
                links.append(box_link(f'glass_{side}_{k}_{f}', (side * (width / 2 + 0.045), y, z, 0, 0, 0),
                                      (0.02, 0.95, 1.15), glass, collide=False))
    links.append(box_link('door', (0, depth / 2 + 0.03, 1.05, 0, 0, 0), (1.1, 0.06, 2.1),
                          material((0.35, 0.22, 0.14)), collide=False))
    return links


def _boxes(items, tile):
    m = meshes.Mesh()
    for center, size in items:
        m.box(center, size, tile, skip_bottom=False)
    return m


def silo_links(radius, height):
    def build():
        m = meshes.Mesh()
        m.cylinder(radius, height, 1.2, segments=40, caps=False)
        m.cone(radius, radius * 0.45, 1.2, height, segments=40, overhang=0.15)
        return m
    uri = mesh_file(f'silo_{radius:.1f}x{height:.1f}', build)
    # matt metal: there is no sky reflection map, so a mirror-like metal would look black
    return [mesh_link('silo', (0, 0, 0, 0, 0, 0), uri, acg('CorrugatedSteel005', 0.15),
                      [((0, 0, height / 2, 0, 0, 0), _cyl(radius, height)),
                       ((0, 0, height + radius * 0.2, 0, 0, 0), _cyl(radius * 0.6, radius * 0.4))])]


def fence_links(length, posts_every=2.8):
    n = int(length // posts_every) + 1
    items = [((-length / 2 + k * length / (n - 1), 0, 0.65), (0.12, 0.12, 1.3)) for k in range(n)]
    items += [((0, 0, z), (length, 0.06, 0.14)) for z in (0.5, 1.1)]
    uri = mesh_file(f'fence_{length:.0f}', lambda: _boxes(items, 1.0))
    return [mesh_link('fence', (0, 0, 0, 0, 0, 0), uri, acg('Planks040'),
                      [((0, 0, 0.65, 0, 0, 0), _box((length, 0.12, 1.3)))])]


def _bale_mesh():
    m = meshes.Mesh()
    m.cylinder(0.75, 1.2, 0.8, segments=24, z0=-0.6, axis='y')
    return m


def _bale_links(uri):
    return [mesh_link('bale', (0, 0, 0.75, 0, 0, 0), uri, acg('ThatchedRoof001A'),
                      [((0, 0, 0, math.pi / 2, 0, 0), _cyl(0.75, 1.2))])]


def round_bale(name, variant, x, y, yaw=0.0):
    """A round hay bale lying on its side."""
    return model(name, variant, x, y, yaw, _bale_links(mesh_file('bale', _bale_mesh)))


def model(name, variant, x, y, yaw, links):
    """A static model of the base layout, placed in a variant."""
    px, py, pyaw = course.place(variant, x, y, yaw)
    return (f'<model name="{name}"><static>true</static><pose>{px:.3f} {py:.3f} 0 0 0 {pyaw:.4f}</pose>'
            f'{"".join(links)}</model>')


FARM_YAW = -math.pi / 2     # the yard opens to the south, where the route comes from and leaves


def farm(variant):
    """The delivery farm inside the loop of the route: a gravel yard with the drop pad, open towards
    the route (local +x, turned to the south), a barn behind it, two silos, fences on both sides,
    hay bales. Positions are given in the farm's own frame and turned by FARM_YAW."""
    dx, dy = course.DELIVERY
    cos, sin = math.cos(FARM_YAW), math.sin(FARM_YAW)

    def at(name, lx, ly, links, yaw=0.0):
        return model(name, variant, dx + lx * cos - ly * sin, dy + lx * sin + ly * cos, FARM_YAW + yaw, links)

    yard = mesh_file('yard', lambda: _boxes([((0, 0, 0.01), (15, 15, 0.02))], 2.0))
    bale = mesh_file('bale', _bale_mesh)
    parts = [
        at('farm_yard', 0, 0, [mesh_link('ground', (0, 0, 0, 0, 0, 0), yard, acg('Gravel043'))]),
        at('drop_pad', 0, 0, [box_link('pad', (0, 0, 0.03, 0, 0, 0), (3, 3, 0.01),
                                       material(texture='pad_drop.png'), collide=False)]),
        at('barn', -12, 0, barn_links(10, 14, 5)),
        at('silo_1', -8, -12, silo_links(2.5, 12)),
        at('silo_2', -3, -14, silo_links(1.8, 9)),
        at('fence_n', 0, 8, fence_links(14)),
        at('fence_s', 0, -8, fence_links(14)),
    ]
    bales = [(-5.0, -5.5), (-3.5, -5.6), (-4.2, -6.9), (2.0, -12.0), (3.6, -12.1), (5.2, -11.8), (-16, -9), (-16, -10.6)]
    parts += [at(f'bale_{k}', bx, by, _bale_links(bale)) for k, (bx, by) in enumerate(bales)]
    return ''.join(parts)


def far_farms():
    """Barns, silos and bale rows in the fields outside the course area (scenery only)."""
    rng = np.random.default_rng(77)
    parts = []
    for i, (x, y) in enumerate([(-120, 40), (110, -60), (60, 150), (-80, -150), (150, 110)]):
        yaw = float(rng.uniform(0, math.pi))
        parts.append(model(f'far_barn_{i}', 'a', x, y, yaw, barn_links(9, 16, 4.5)))
        parts.append(model(f'far_silo_{i}', 'a', x + 10 * math.cos(yaw), y + 10 * math.sin(yaw), 0,
                           silo_links(2.2, 10)))
        for k in range(6):
            bx, by = x + rng.uniform(-30, 30), y + rng.uniform(-30, 30)
            if abs(bx) > COURSE_BOX[0] + 5 or abs(by) > COURSE_BOX[1] + 5:
                parts.append(round_bale(f'far_bale_{i}_{k}', 'a', bx, by, float(rng.uniform(0, math.pi))))
    return ''.join(parts)


def pad_cones(prefix, x, y):
    return ''.join(fuel('Construction Cone', f'{prefix}_cone_{k}', x + dx, y + dy)
                   for k, (dx, dy) in enumerate([(2.2, 2.2), (2.2, -2.2), (-2.2, 2.2), (-2.2, -2.2)]))


WORLD_HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by experiment/sim/build_worlds.py; do not edit by hand. -->
<sdf version="1.9">
  <world name="{name}">
    <physics type="ode">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>250</real_time_update_rate>
    </physics>
    <gravity>0 0 -9.8</gravity>
    <magnetic_field>6e-06 2.3e-05 -4.2e-05</magnetic_field>
    <atmosphere type="adiabatic"/>
    <scene>
      <grid>false</grid>
      <ambient>0.52 0.53 0.56 1</ambient>
      <background>0.56 0.72 0.90 1</background>
      <shadows>true</shadows>
      <sky/>
    </scene>
    <light type="directional" name="sunUTC">
      <pose>0 0 500 0 0 0</pose>
      <cast_shadows>true</cast_shadows>
      <intensity>1.15</intensity>
      <direction>-0.40 0.45 -0.70</direction>
      <diffuse>1.0 0.95 0.86 1</diffuse>
      <specular>0.35 0.33 0.30 1</specular>
      <attenuation><range>2000</range><linear>0</linear><constant>1</constant><quadratic>0</quadratic></attenuation>
    </light>
    <!-- open meadow near Zubra, south-east of Lviv (satellite check 10 Dec 2026); the simulated GPS
         and the QGroundControl map use this place -->
    <spherical_coordinates>
      <surface_model>EARTH_WGS84</surface_model>
      <world_frame_orientation>ENU</world_frame_orientation>
      <latitude_deg>49.776414</latitude_deg>
      <longitude_deg>24.065552</longitude_deg>
      <elevation>290</elevation>
    </spherical_coordinates>
"""


def make_world(variant, level):
    name = course.world_name(variant, level)
    lvl = course.LEVELS[level]
    parts = [WORLD_HEAD.format(name=name), ground_model(), scenery(), far_farms(), farm(variant)]
    parts.append(pad_model('pad_start', 0, 0, 'pad_start.png'))
    parts.append(pad_model('pad_land', *course.landing_pad(variant), 'pad_land.png'))
    parts.append(pad_cones('start', 0, 0))
    # the drone is part of the world; PX4 attaches to it (PX4_GZ_MODEL_NAME=x500_fpv_0)
    parts.append('<include><uri>model://x500_fpv</uri><name>x500_fpv_0</name><pose>0 0 0 0 0 0</pose></include>')
    parts.append(pad_cones('land', *course.landing_pad(variant)))
    parts.append(route_buildings(variant, lvl))
    parts += [gate_model(g, lvl.gate_opening) for g in course.gates(variant)]
    parts += [pole_model(i + 1, x, y) for i, (x, y) in enumerate(course.poles(variant))]
    parts.append('\n  </world>\n</sdf>\n')
    WORLDS.mkdir(exist_ok=True)
    (WORLDS / f'{name}.sdf').write_text(''.join(parts))
    return name


def main():
    make_textures()
    for old in MESHES.glob('*.obj'):            # meshes of an earlier layout are not kept
        old.unlink()
    (HERE / 'models' / 'course_assets' / 'model.config').write_text(
        '<?xml version="1.0"?>\n<model><name>course_assets</name><version>1.0</version>'
        '<sdf version="1.9">model.sdf</sdf><description>Textures of the course worlds</description></model>\n')
    (HERE / 'models' / 'course_assets' / 'model.sdf').write_text(
        '<?xml version="1.0"?>\n<sdf version="1.9"><model name="course_assets"><static>true</static>'
        '<link name="l"/></model></sdf>\n')
    for variant in course.VARIANTS:
        print(f'variant {variant}: route {course.route_length(variant):.1f} m')
        for level in course.LEVELS:
            print('  ', make_world(variant, level))


if __name__ == '__main__':
    main()
