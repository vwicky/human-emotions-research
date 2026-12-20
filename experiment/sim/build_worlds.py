# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""Generate the course textures and the Gazebo worlds: the short route (variants a to d) here, the
long route (variants e to h) in build_long.py, which uses the pieces of this file; 4 variants x 3
levels each.

Run: uv run experiment/sim/build_worlds.py   (after fetch_textures.py)
Output: experiment/sim/models/course_assets/textures/*.png, meshes/*.obj and experiment/sim/worlds/*.sdf;
the leaf, grass, rut and sky pictures composed from the downloaded materials go to textures/acg/.
"""
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import course
import meshes

HERE = Path(__file__).resolve().parent
TEXTURES = HERE / 'models' / 'course_assets' / 'textures'
ACG = TEXTURES / 'acg'       # photo materials (fetch_textures.py)
WORLDS = HERE / 'worlds'
TEX = 'model://course_assets/textures'
FONT = '/System/Library/Fonts/Helvetica.ttc'

FRAME = 0.15          # gate bar thickness, m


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
    for i in range(1, max(len(course.BASE_GATES), len(course.LONG_GATES)) + 1):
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

    # road signs "pass on this side": a blue disc with a white arrow that points down to the side to
    # take, on a white board (the sign route)
    for name, flip in (('sign_left', False), ('sign_right', True)):
        img = Image.new('RGB', (512, 512), (245, 245, 245))
        d = ImageDraw.Draw(img)
        d.ellipse([20, 20, 492, 492], fill=(245, 245, 245), outline=(20, 20, 20), width=6)
        d.ellipse([34, 34, 478, 478], fill=(20, 80, 180))
        d.line([350, 150, 205, 295], fill=(255, 255, 255), width=58)                # the shaft, down to the left
        d.polygon([(120, 380), (150, 215), (285, 350)], fill=(255, 255, 255))      # the head
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        img.save(TEXTURES / f'{name}.png')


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


def gate_model(gate, opening, plate=True):
    """A gate on its two posts (`plate` False: without the number panel above it, for a gate under
    a low roof). Heights inside the model count from the ground under the gate centre;
    on a slope the posts reach 0.6 m into the ground, so neither of them hangs in the air."""
    w, t = opening, FRAME
    height = gate.z - gate.ground
    top = height + w / 2 + t / 2
    bottom = height - w / 2 - t / 2
    side = w / 2 + t / 2
    post_h = top + t / 2
    sunk = 0.6 if gate.ground else 0.0
    orange = material(texture='gate_frame.png')
    upright = material(texture='gate_post.png')
    links = [
        box_link('post_left', (0, side, (post_h - sunk) / 2, 0, 0, 0), (t, t, post_h + sunk), upright),
        box_link('post_right', (0, -side, (post_h - sunk) / 2, 0, 0, 0), (t, t, post_h + sunk), upright),
        box_link('bar_top', (0, 0, top, 0, 0, 0), (t, w + 2 * t, t), orange),
        box_link('number', (0, 0, top + 0.55, 0, 0, 0), (0.04, 1.0, 0.7), material(texture=f'gate_{gate.number}.png')),
    ]
    if not plate:
        links.pop()
    if bottom > 0.3:
        links.append(box_link('bar_bottom', (0, 0, bottom, 0, 0, 0), (t, w + 2 * t, t), orange))
    return (f'<model name="gate_{gate.number}"><static>true</static>'
            f'<pose>{gate.x:.3f} {gate.y:.3f} {_z(gate.ground)} 0 0 {gate.yaw:.4f}</pose>{"".join(links)}</model>')


def _z(height):
    """A height in a pose; level ground is written as before the hills came (the worlds of the short
    and the long route must come out of the build unchanged)."""
    return f'{height:.3f}' if height else '0'


def pole_model(i, x, y, ground=0.0):
    geom = '<geometry><cylinder><radius>0.25</radius><length>6</length></cylinder></geometry>'
    return (f'<model name="pole_{i}"><static>true</static><pose>{x:.3f} {y:.3f} {f"{3 + ground:.3f}" if ground else "3"} 0 0 0</pose>'
            f'<link name="link"><visual name="v">{geom}{material(texture="pole.png")}</visual>'
            f'<collision name="c">{geom}</collision></link></model>')


def sign_model(sign):
    """A road sign of the sign route: a square board on a post, its face towards the drone that comes
    along the route. On a slope the post reaches into the ground."""
    half = course.SIGN_SIZE / 2
    post = course.SIGN_CENTRE - half + 0.6
    cyl = f'<geometry><cylinder><radius>0.045</radius><length>{post:.3f}</length></cylinder></geometry>'
    face = material(texture='sign_left.png' if sign.side > 0 else 'sign_right.png')
    return (f'<model name="sign_{sign.number}"><static>true</static>'
            f'<pose>{sign.x:.3f} {sign.y:.3f} {sign.ground:.3f} 0 0 {sign.yaw:.4f}</pose>'
            f'<link name="post"><pose>0 0 {post / 2 - 0.6:.3f} 0 0 0</pose><visual name="v">{cyl}{material((0.62, 0.64, 0.66))}</visual>'
            f'<collision name="c">{cyl}</collision></link>'
            f'{box_link("plate", (0, 0, course.SIGN_CENTRE, 0, 0, 0), (0.04, course.SIGN_SIZE, course.SIGN_SIZE), face)}'
            f'{box_link("back", (0.03, 0, course.SIGN_CENTRE, 0, 0, 0), (0.02, course.SIGN_SIZE, course.SIGN_SIZE), material((0.55, 0.57, 0.60)), collide=False)}'
            '</model>')


def pad_model(name, x, y, texture):
    return (f'<model name="{name}"><static>true</static><pose>{x:.3f} {y:.3f} 0.01 0 0 0</pose>'
            f'{box_link("link", (0, 0, 0, 0, 0, 0), (3, 3, 0.02), material(texture=texture), collide=False)}</model>')


FUEL = 'https://fuel.gazebosim.org/1.0/OpenRobotics/models'   # CC0 models, cached locally


def fuel(model, name, x, y, yaw=0.0):
    return (f'<include><uri>{FUEL}/{model}</uri><name>{name}</name>'
            f'<pose>{x:.2f} {y:.2f} 0 0 0 {yaw:.2f}</pose></include>')


MESHES = HERE / 'models' / 'course_assets' / 'meshes'
_written = set()


def mesh_file(name, build):
    """Writes a generated mesh once per build and returns its model:// address."""
    if name not in _written:
        build().write(MESHES / f'{name}.obj')
        _written.add(name)
    return f'model://course_assets/meshes/{name}.obj'


def acg(asset, metalness=0.0, tint=(1, 1, 1)):
    """Photo material from ambientCG (CC0): colour, normal and roughness maps (fetch_textures.py);
    the tint darkens or colours the picture."""
    base = f'{TEX}/acg/{asset}'
    return (f'<material><diffuse>{tint[0]} {tint[1]} {tint[2]} 1</diffuse><specular>0.2 0.2 0.2 1</specular>'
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


def fence_mesh(length, posts_every=2.8):
    n = int(length // posts_every) + 1
    items = [((-length / 2 + k * length / (n - 1), 0, 0.65), (0.12, 0.12, 1.3)) for k in range(n)]
    items += [((0, 0, z), (length, 0.06, 0.14)) for z in (0.5, 1.1)]
    return _boxes(items, 1.0)


def fence_links(length):
    uri = mesh_file(f'fence_{length:.0f}', lambda: fence_mesh(length))
    return [mesh_link('fence', (0, 0, 0, 0, 0, 0), uri, acg('Planks040'),
                      [((0, 0, 0.65, 0, 0, 0), _box((length, 0.12, 1.3)))])]


def _bale_mesh():
    m = meshes.Mesh()
    m.cylinder(0.75, 1.2, 0.8, segments=24, z0=-0.6, axis='y')
    return m


def _bale_links(uri):
    return [mesh_link('bale', (0, 0, 0.75, 0, 0, 0), uri, acg('ThatchedRoof001A'),
                      [((0, 0, 0, math.pi / 2, 0, 0), _cyl(0.75, 1.2))])]


def model(name, variant, x, y, yaw, links, level=0.0):
    """A static model of the base layout, placed in a variant, on the ground at its place. `level`
    is the radius within which the ground must be level (buildings); on a slope the build fails."""
    px, py, pyaw = course.place(variant, x, y, yaw)
    if level and not is_level(x, y, level):
        raise ValueError(f'{name} at ({x:.1f}, {y:.1f}) does not stand on level ground')
    return (f'<model name="{name}"><static>true</static><pose>{px:.3f} {py:.3f} {_z(ground(x, y))} 0 0 {pyaw:.4f}</pose>'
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


def farm_extras(variant):
    """More of the farm behind the yard, inside the loop of the route and clear of it: a tool shed,
    a paddock fence behind the barn, a stack of hay bales at the barn wall."""
    extras = Group('farm_extras', variant)
    extras.visual(mesh_file('fence_14', lambda: fence_mesh(14)), acg('Planks040'), 21.0, 84.5)
    extras.solid('fence', 21.0, 84.5, 0.0, _box((14, 0.12, 1.3)), 0.65)
    for q in (14.0, 28.0):
        if not is_clear(q, 84.5):
            raise ValueError('paddock fence too close to the route')
    bale, straw = mesh_file('bale', _bale_mesh), acg('ThatchedRoof001A')
    for y, z in [(72.4, 0.75), (73.95, 0.75), (75.5, 0.75), (73.18, 2.05), (74.72, 2.05)]:
        extras.visual(bale, straw, 30.2, y, math.pi / 2, z=z)
        extras.solid('bale stack', 30.2, y, 0.9, _box((1.5, 1.2, 1.5)), z, math.pi / 2)
    shed = (6.5, 76.5)
    if not is_clear(*shed, 3.8):
        raise ValueError('tool shed too close to the route')
    links = gable_building(4.2, 5.6, 2.4, 'WoodSiding005', 'CorrugatedSteel005', 2.5, 2.0, 0.15)
    door = mesh_file('shed_door', lambda: _boxes([((0, 0, 1.0), (0.06, 1.7, 2.0))], 1.2))
    links.append(mesh_link('door', (2.13, 0, 0, 0, 0, 0), door, acg('Planks040')))
    return extras.sdf() + model('tool_shed', variant, *shed, 0.0, links)


def _crop_rows_mesh(width, length, spacing=2.2, half=0.55, height=0.36):
    """Ridges of a row crop (potatoes) along y: two sloping faces per row, low and without collision."""
    m = meshes.Mesh()
    for x in np.arange(-width / 2, width / 2 + 0.01, spacing):
        for side in (1, -1):
            m.polygon([(x + side * half, -length / 2, 0), (x + side * half, length / 2, 0), (x, length / 2, height),
                       (x, -length / 2, height)], 2.0, (side * height, 0, half))
    return m


def crop_rows(variant):
    """Rows on the crop field north of the meadow."""
    uri = mesh_file('crop_rows', lambda: _crop_rows_mesh(90.2, 98.0))
    rows = ('<link name="rows"><visual name="v"><cast_shadows>false</cast_shadows>'
            f'<geometry><mesh><uri>{uri}</uri></mesh></geometry>{acg("Grass005", tint=(0.55, 0.68, 0.40))}</visual></link>')
    return model('crop_rows', variant, (MEADOW[0] + MEADOW[2]) / 2, MEADOW[3] + 53.0, 0.0, [rows])


# ---------------------------------------------------------------- landscape
# Everything below is laid out in the base layout (variant a) and placed in each variant with
# course.place, so the four worlds are the same countryside mirrored or turned with the route.

WORLD = 320.0                               # half size of the ground, m
MEADOW = (-36.0, -26.0, 61.0, 114.0)        # x0, y0, x1, y1: the hedged meadow that holds the course
ROAD = (71.0, 77.0)                         # the country road runs north-south east of the meadow
POWER_LINE_X = 66.0
TRACK = [(71.0, 28.0), (48.0, 28.0), (40.0, 28.0), (31.0, 29.0), (25.5, 33.0), (22.8, 40.0), (22.0, 54.4)]
TRACK_SPUR = [(40.0, 28.0), (40.0, 34.6)]   # to the south door of the barn on the route
CLEAR_ROUTE, CLEAR_PAD = 8.0, 6.0           # m: nothing solid or tall closer to the route / a pad
BASE_ROUTE = [(0.0, 0.0)] + [(x, y) for x, y, _ in course.BASE_GATES] + [course.DELIVERY, course.LANDING_PAD]
PADS = [(0.0, 0.0), course.LANDING_PAD, course.DELIVERY]
KEEP_OUT = []                               # (x, y, radius): buildings on the route that scenery keeps away from
GROUND = None                               # height of the ground at a point of the base layout (None: level)


def use_route(points, pads, keep_out=(), ground=None):
    """The route that the clearance rules below refer to (base layout): the short one by default,
    the long one while build_long.py builds its worlds; and the ground of the hill route."""
    global BASE_ROUTE, PADS, KEEP_OUT, GROUND
    BASE_ROUTE, PADS, KEEP_OUT, GROUND = list(points), list(pads), list(keep_out), ground


def ground(x, y):
    """Height of the ground at a point of the base layout."""
    return GROUND(x, y) if GROUND else 0.0


def is_level(x, y, radius):
    """True when the ground is level within this radius of a point of the base layout."""
    if GROUND is None:
        return True
    here = GROUND(x, y)
    return all(abs(GROUND(x + r * math.cos(a), y + r * math.sin(a)) - here) < 0.01
               for r in (radius / 2, radius) for a in np.arange(16) * math.pi / 8)

# ground cover: material, metres per texture repeat, tint
COVER = {'meadow': ('Grass004', 4.0, (1, 1, 1)), 'mown': ('Grass004', 4.0, (0.88, 0.93, 0.80)),
         'pasture': ('Grass004', 5.0, (0.80, 0.86, 0.62)), 'verge': ('Grass001', 4.0, (1, 1, 1)),
         'crop': ('Grass005', 5.0, (0.92, 0.96, 0.85)), 'stubble': ('Ground072', 4.0, (1, 1, 1)),
         'ploughed': ('Ground048', 5.0, (0.85, 0.78, 0.72)), 'worn': ('Ground037', 4.0, (0.66, 0.70, 0.50)),
         'road': ('Road007', ROAD[1] - ROAD[0], (1, 1, 1))}
MOWN_STRIP = 5.2            # m: the meadow is mown in strips that differ a little in colour
# fields as columns between x limits, each cut at its own y limits (south to north)
FIELD_COLUMNS = [
    ((-WORLD, -170.0), (-WORLD, -190.0, -40.0, 100.0, 230.0, WORLD), ('pasture', 'crop', 'ploughed', 'pasture', 'crop')),
    ((-170.0, MEADOW[0]), (-WORLD, -160.0, MEADOW[1], MEADOW[3], 220.0, WORLD),
     ('stubble', 'ploughed', 'pasture', 'stubble', 'ploughed')),
    ((MEADOW[0], MEADOW[2]), (-WORLD, -160.0, MEADOW[1], MEADOW[3], 220.0, WORLD),
     ('ploughed', 'stubble', 'meadow', 'crop', 'pasture')),
    ((MEADOW[2], ROAD[0]), (-WORLD, WORLD), ('verge',)),
    (ROAD, (-WORLD, WORLD), ('road',)),
    ((ROAD[1], 86.0), (-WORLD, WORLD), ('verge',)),
    ((86.0, 210.0), (-WORLD, -200.0, -60.0, 90.0, 230.0, WORLD), ('pasture', 'crop', 'stubble', 'ploughed', 'crop')),
    ((210.0, WORLD), (-WORLD, -150.0, 0.0, 150.0, WORLD), ('crop', 'stubble', 'ploughed', 'pasture')),
]
# worn ground (centre, radius): gateways, barn doors, the ends of the alley
WORN = [((40.0, 30.5), 5.5), ((40.0, 57.5), 4.5), ((-10.0, 55.5), 4.0), ((-10.0, 76.5), 4.0),
        ((61.0, 28.0), 6.0), ((12.0, -26.0), 5.0), ((22.0, 48.0), 5.0), ((-36.0, 18.5), 4.5)]

SKY = 'DaySkyHDRI065A'
SKY_LOW = -12.0             # the dome reaches this far below the horizon, degrees
SKY_RADIUS = 1000.0         # inside the far limit of both cameras (1500 m)
SUN_AZIMUTH = math.atan2(-0.45, 0.40)       # the sun stands in the south-east (see WORLD_HEAD)
FOLIAGE_TILE = 1.6          # m of crown surface per repeat of the dense leaves picture
FOLIAGE = 'acg/LeafSet024/LeafSet024_foliage.png'
TUFTS = 'acg/Foliage001/Foliage001_tufts.png'
RUTS = 'acg/Ground054/Ground054_ruts.png'


def _cutouts(asset):
    """The single leaves or blades of a cut-out atlas as RGBA pictures, and their mean colour."""
    colour = np.asarray(Image.open(ACG / asset / f'{asset}_color.jpg').convert('RGB')).copy()
    alpha = np.asarray(Image.open(ACG / asset / f'{asset}_opacity.jpg').convert('L'))
    mean = colour[alpha > 200].mean(axis=0)
    colour[alpha < 100] = mean              # no dark or white fringe when the picture is scaled
    sheet = Image.fromarray(np.dstack([colour, alpha]))

    def runs(filled):
        edges = np.flatnonzero(np.diff(np.concatenate([[0], filled.astype(int), [0]])))
        return [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a > 12]

    out = []
    for x0, x1 in runs((alpha > 100).any(axis=0)):
        for y0, y1 in runs((alpha[:, x0:x1] > 100).any(axis=1)):
            out.append(sheet.crop((x0, y0, x1, y1)))
    return out, tuple(int(v) for v in mean)


def _shade(sprite, factor):
    rgb = np.asarray(sprite).astype(np.float32)
    rgb[..., :3] = np.clip(rgb[..., :3] * factor, 0, 255)
    return Image.fromarray(rgb.astype(np.uint8))


def make_foliage_textures():
    """Leaves and grass composed from the cut-out atlases: one picture with dense leaves (left
    half, repeated over crowns and hedges) and a loose leaf cluster with transparent gaps (right
    half, for the cards that break the outline); one picture with two grass tufts."""
    rng = np.random.default_rng(7)
    leaves, green = _cutouts('LeafSet024')
    size = 512

    def leaf(k, count, small, large):
        sprite = leaves[rng.integers(len(leaves))]
        scale = rng.uniform(small, large) / max(sprite.size)
        sprite = sprite.resize((max(2, int(sprite.width * scale)), max(2, int(sprite.height * scale))), Image.LANCZOS)
        sprite = sprite.rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC)
        # leaves drawn first lie deeper in the crown and are darker
        return _shade(sprite, (0.38 + 0.52 * k / count) * rng.uniform(0.85, 1.12) * np.array([0.92, 0.97, 0.80]))

    dense = Image.new('RGB', (size, size), tuple(int(v * 0.16) for v in green))
    count = 2400
    for k in range(count):
        sprite = leaf(k, count, 22, 36)
        x, y = int(rng.integers(size)), int(rng.integers(size))
        for dx in (0, -size):               # wrapped round the edges, so the picture repeats
            for dy in (0, -size):
                dense.paste(sprite, (x + dx, y + dy), sprite)

    cluster = Image.new('RGBA', (size, size), (*[int(v * 0.5) for v in green], 0))
    lobes = [(0.5 + 0.24 * math.cos(a), 0.5 + 0.24 * math.sin(a)) for a in rng.uniform(0, 6.28, 6)] + [(0.5, 0.5)] * 2
    count = 520
    for k in range(count):
        sprite = leaf(k, count, 30, 46)
        cx, cy = lobes[rng.integers(len(lobes))]
        x, y = rng.normal(cx, 0.105), rng.normal(cy, 0.105)
        if math.hypot(x - 0.5, y - 0.5) > 0.5 - 0.5 * max(sprite.size) / size - 0.01:
            continue
        cluster.alpha_composite(sprite, (int(x * size - sprite.width / 2), int(y * size - sprite.height / 2)))

    atlas = Image.new('RGBA', (2 * size, size))
    atlas.paste(dense.convert('RGBA'), (0, 0))
    atlas.paste(cluster, (size, 0))
    atlas.save(TEXTURES / FOLIAGE)

    blades, grass_green = _cutouts('Foliage001')
    stalks, _ = _cutouts('Foliage003')
    tufts = Image.new('RGBA', (2 * size, size), (*grass_green, 0))
    for half, (blade_count, stalk_count) in enumerate([(26, 0), (18, 5)]):
        picks = [(blades, rng.uniform(0.45, 0.95), 0.85) for _ in range(blade_count)]
        picks += [(stalks, rng.uniform(0.75, 0.98), 1.0) for _ in range(stalk_count)]
        for sprites, height, tint in picks:
            sprite = sprites[rng.integers(len(sprites))]
            scale = height * size / sprite.height
            sprite = sprite.resize((max(2, int(sprite.width * scale * 1.6)), int(sprite.height * scale)), Image.LANCZOS)
            sprite = _shade(sprite, tint * rng.uniform(0.8, 1.1))
            layer = Image.new('RGBA', (size, size), (*grass_green, 0))
            foot = int(size / 2 + rng.normal(0, 26))
            layer.alpha_composite(sprite, (max(0, foot - sprite.width // 2), size - sprite.height))
            layer = layer.rotate(rng.normal(0, 17), center=(foot, size), resample=Image.BICUBIC)
            tufts.alpha_composite(layer, (half * size, 0))
    tufts.save(TEXTURES / TUFTS)

    # wheel rut: bare earth with a ragged edge and grass showing through in places
    earth = Image.open(ACG / 'Ground054' / 'Ground054_color.jpg').convert('RGB').resize((256, 1024), Image.LANCZOS)
    earth = np.asarray(earth).astype(np.float32) * (0.86, 0.78, 0.66)
    v = np.linspace(0, 2 * math.pi, 1024, endpoint=False)[:, None]
    u = np.linspace(0, 1, 256)[None, :]

    def edge():                             # repeats along the rut
        return sum(rng.uniform(0.010, 0.028) * np.sin(k * v + rng.uniform(0, 6.28)) for k in (1, 2, 3, 5, 8, 13))

    inside = np.minimum(u - (0.20 + edge()), (0.80 + edge()) - u)
    spots = Image.fromarray((rng.uniform(0, 255, (48, 6))).astype(np.uint8)).resize((256, 1024), Image.BICUBIC)
    grass = np.clip((0.90 - np.asarray(spots) / 255) / 0.08, 0, 1)
    alpha = np.clip(inside / 0.06, 0, 1) * grass
    Image.fromarray(np.dstack([earth, alpha * 255]).astype(np.uint8)).save(TEXTURES / RUTS)


def make_sky_texture():
    """The upper part of the sky panorama for the sky dome; below the horizon it fades into the
    colour of the distant woods, so the land beyond the fields has no near objects. Returns the
    position of the sun in the picture (0 to 1 from the left edge)."""
    pano = np.asarray(Image.open(ACG / SKY / f'{SKY}_panorama.jpg').convert('RGB')).astype(np.float32)
    h, w = pano.shape[:2]
    rows = int(h * (90 - SKY_LOW) / 180)
    elevation = 90 - (np.arange(rows) + 0.5) * 180 / h
    woods = pano[(np.abs(elevation + 2.0) < 1.0).nonzero()[0]].mean(axis=(0, 1))
    fade = np.clip((-2.0 - elevation) / 3.0, 0, 1)[:, None, None]
    dome = pano[:rows] * (1 - fade) + woods * fade
    Image.fromarray(dome.astype(np.uint8)).save(ACG / SKY / f'{SKY}_dome.jpg', quality=92)
    _make_grey_skies(dome, elevation)
    light = pano[:h // 2].sum(axis=2)
    return float(np.nonzero(light >= light.max() - 1)[1].mean() / w)


# cloud cover of the grey skies: (brightness at the zenith, how much of the cloud shapes shows, haze over the
# far land, tint)
GREY_SKY = {'overcast': (205.0, 0.30, 0.35, (0.97, 0.99, 1.03)), 'rain': (140.0, 0.22, 0.62, (0.94, 0.98, 1.05))}
HORIZON = 0.62              # brightness of a closed cloud cover at the horizon, as a share of the zenith


def _make_grey_skies(dome, elevation):
    """Skies for overcast and rain, composed from the clear dome picture: a closed cloud layer that
    is somewhat darker towards the horizon, with the soft shapes of the clouds of the picture left
    in it; the land below the horizon is kept, grey and fading into the haze."""
    from PIL import ImageFilter
    grey = dome.mean(axis=2)
    soft = np.asarray(Image.fromarray(grey.astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32)
    up = elevation > 0
    shapes = (soft - soft[up].mean()) / (soft[up].std() + 1e-6)             # about -2 to 2
    for name, (zenith, show, haze, tint) in GREY_SKY.items():
        sine = np.sin(np.radians(np.clip(elevation, 0, 90)))[:, None]
        cover = zenith * (HORIZON + (1 - HORIZON) * sine) * (1 + show * 0.18 * shapes)
        land = grey * (zenith / 255) * 0.9 * (1 - haze) + zenith * HORIZON * haze     # the far woods under this sky
        blend = np.clip((elevation + 0.5) / 2.5, 0, 1)[:, None]              # soft line at the horizon
        picture = cover * blend + land * (1 - blend)
        rgb = np.clip(picture[..., None] * np.array(tint), 0, 255).astype(np.uint8)
        Image.fromarray(rgb).save(ACG / SKY / f'{SKY}_dome_{name}.jpg', quality=92)


def sky_model(sun_u, weather='clear'):
    """The sky as a picture on the inside of a large dome that gives off its own light and takes
    none; turned so that the sun of the picture stands where the light comes from. Overcast and
    rain have their own grey pictures on the same dome."""
    turn = SUN_AZIMUTH + 2 * math.pi * sun_u
    uri = mesh_file('sky_dome', lambda: meshes.dome(SKY_RADIUS, SKY_LOW, turn))
    picture = f'{TEX}/acg/{SKY}/{SKY}_dome{"" if weather == "clear" else "_" + weather}.jpg'
    return ('<model name="sky"><static>true</static><link name="link"><visual name="dome">'
            f'<cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
            '<material><ambient>0 0 0 1</ambient><diffuse>0 0 0 1</diffuse><specular>0 0 0 1</specular>'
            f'<emissive>1 1 1 1</emissive><pbr><metal><emissive_map>{picture}</emissive_map>'
            '<roughness>1</roughness><metalness>0</metalness></metal></pbr></material>'
            '</visual></link></model>')


def clearance(x, y):
    """Distance of a base-layout point to the ideal route and to the nearest pad, m."""
    def to_segment(a, b):
        ax, ay, bx, by = *a, *b
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        return math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
    route = min(to_segment(a, b) for a, b in zip(BASE_ROUTE, BASE_ROUTE[1:]))
    pad = min(math.dist((x, y), q) for q in PADS)
    return route, pad


def is_clear(x, y, radius=0.0):
    route, pad = clearance(x, y)
    return (route >= CLEAR_ROUTE + radius and pad >= CLEAR_PAD + radius
            and all(math.dist((x, y), (kx, ky)) >= kr + radius for kx, ky, kr in KEEP_OUT))


class Group:
    """Many static things of one world as one model: copies of shared meshes with simple
    collision shapes, given in the base layout and placed in the variant. Tall or solid things
    must keep the clearance to the route."""

    def __init__(self, name, variant):
        self.name, self.variant, self.parts = name, variant, []

    def _pose(self, x, y, z, yaw, slope):
        """Pose of a part in the variant, on the ground at its place. `slope` is the rise of the
        ground along the part's own x axis (hedges on a hillside lie along the slope)."""
        px, py, pyaw = course.place(self.variant, x, y, yaw)
        pitch = f'{-math.atan(slope):.4f}' if slope else '0'
        return f'<pose>{px:.3f} {py:.3f} {z + ground(x, y):.3f} 0 {pitch} {pyaw:.4f}</pose>'

    def visual(self, uri, mat, x, y, yaw=0.0, scale=1.0, shadows=True, z=0.0, slope=0.0):
        size = '' if scale == 1.0 else f'<scale>{scale:.3f} {scale:.3f} {scale:.3f}</scale>'
        shadow = '' if shadows else '<cast_shadows>false</cast_shadows>'
        self.parts.append(f'<visual name="v{len(self.parts)}">{self._pose(x, y, z, yaw, slope)}'
                          f'{shadow}<geometry><mesh><uri>{uri}</uri>{size}</mesh></geometry>{mat}</visual>')

    def solid(self, what, x, y, radius, geometry, z, yaw=0.0, slope=0.0):
        if not is_clear(x, y, radius):
            raise ValueError(f'{what} at ({x:.1f}, {y:.1f}) is too close to the route: {clearance(x, y)}')
        self.parts.append(f'<collision name="c{len(self.parts)}">{self._pose(x, y, z, yaw, slope)}'
                          f'<geometry>{geometry}</geometry></collision>')

    def sdf(self):
        return (f'<model name="{self.name}"><static>true</static><link name="link">'
                f'{"".join(self.parts)}</link></model>')


def foliage_material(tint=(0.80, 0.86, 0.72)):
    """Leaves: the composed leaf picture, with its transparent parts cut out."""
    return (f'<material><diffuse>{tint[0]} {tint[1]} {tint[2]} 1</diffuse><specular>0.04 0.04 0.04 1</specular>'
            f'<pbr><metal><albedo_map>{TEX}/{FOLIAGE}</albedo_map>'
            '<roughness>0.9</roughness><metalness>0</metalness></metal></pbr></material>')


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _leaves(m, rng, puffs, middle, cards, card_size):
    """Foliage of a crown, hedge or bush: lumpy balls with the dense leaves picture and, on their
    surface, cards with leaf clusters that give a loose outline. All normals lean away from
    `middle`, so the whole is lit as one rounded mass."""
    margin = 0.03

    def place_uv(flat):
        pts = np.array(flat) / FOLIAGE_TILE
        pts -= pts.min(axis=0)
        pts *= min(1.0, (1 - 2 * margin) / pts.max())
        free = 1 - 2 * margin - pts.max(axis=0)
        spot = margin + rng.uniform(0, 1, 2) * free
        return [((spot[0] + u) * 0.5, spot[1] + v) for u, v in pts]

    middle = np.asarray(middle, float)
    for center, radii in puffs:
        center, radii = np.asarray(center, float), np.asarray(radii, float)
        m.blob(center, radii, rng, place_uv, shade_from=middle, rough=0.3)
        for _ in range(cards):
            out = _unit(rng.normal(0, 1, 3))
            out[2] = abs(out[2]) if rng.uniform() < 0.8 else out[2]
            spot = center + out * radii * rng.uniform(0.82, 1.02)
            if spot[2] < 0.25:
                continue
            facing = _unit(out + rng.normal(0, 0.7, 3))
            right = _unit(np.cross(facing, rng.normal(0, 1, 3)))
            up = np.cross(right, facing)
            half = card_size * rng.uniform(0.7, 1.2) / 2
            light = _unit(_unit(spot - middle) + np.array([0, 0, 0.35]))
            m.card(spot, right * half, up * half, (0.5 + margin / 2, margin, 1 - margin / 2, 1 - margin), light)


# trees: height, crown radius, height of the lowest leaves, trunk radius, crown form
TREES = {
    'oak': dict(height=10.5, radius=4.3, clear=2.8, trunk=0.34, form='round', seed=11),
    'lime': dict(height=13.5, radius=3.6, clear=3.2, trunk=0.32, form='round', seed=12),
    'maple': dict(height=6.5, radius=2.7, clear=1.7, trunk=0.2, form='round', seed=13),
    'poplar': dict(height=17.0, radius=1.8, clear=2.2, trunk=0.3, form='column', seed=14),
}


def _tree_meshes(kind):
    """Trunk with boughs (bark) and crown (leaves) of a tree, as two meshes."""
    t = TREES[kind]
    rng = np.random.default_rng(t['seed'])
    wood, crown = meshes.Mesh(), meshes.Mesh()
    h, r, clear = t['height'], t['radius'], t['clear']
    deep = h - clear                        # height of the crown
    puffs = []
    if t['form'] == 'column':
        fork = np.array([0.0, 0.0, h - 2.5])
        for k in range(7):
            z = clear + deep * (k + 0.6) / 7.4
            wide = r * (1.0 - 0.45 * abs(k - 2.5) / 4.5) * rng.uniform(0.9, 1.1)
            puffs.append(((rng.normal(0, 0.15), rng.normal(0, 0.15), z), (wide, wide, deep / 7.4 * 1.25)))
        boughs = []
    else:
        fork = np.array([rng.normal(0, 0.15), rng.normal(0, 0.15), clear + 0.3 * deep])

        def ring(count, out, up, wide, high):
            start = rng.uniform(0, 6.28)
            return [((out * r * math.cos(start + a) + rng.normal(0, 0.06 * r), out * r * math.sin(start + a) + rng.normal(0, 0.06 * r),
                      clear + deep * (up + rng.uniform(-0.04, 0.04))),
                     (wide * r * rng.uniform(0.9, 1.15), wide * r * rng.uniform(0.9, 1.15), high * deep))
                    for a in np.arange(count) * 2 * math.pi / count]

        # a rounded crown: a wide ring of lumps below, narrower rings above, one lump in the middle
        low = ring(6, 0.56, 0.30, 0.46, 0.24)
        puffs += low + ring(5, 0.40, 0.56, 0.46, 0.24) + ring(3, 0.16, 0.80, 0.40, 0.20)
        puffs.append(((0.0, 0.0, clear + 0.5 * deep), (0.56 * r, 0.56 * r, 0.40 * deep)))
        boughs = [c for c, _ in low]
    wood.tube((0, 0, -0.1), (0, 0, 0.5), t['trunk'] * 1.45, t['trunk'], 1.5, 10)      # root flare
    wood.tube((0, 0, 0.5), fork, t['trunk'], t['trunk'] * 0.62, 1.5, 10)
    for c in boughs:
        wood.tube(fork - (0, 0, 0.6), np.array(c) * (0.8, 0.8, 1.0), t['trunk'] * 0.42, t['trunk'] * 0.16, 1.5, 6)
    _leaves(crown, rng, puffs, (0, 0, clear + 0.45 * deep), cards=10, card_size=0.45 * r + 0.9)
    return wood, crown


def _hedge_mesh(seed, length=8.0):
    """A stretch of field hedge along x, about 2 m high."""
    rng = np.random.default_rng(seed)
    m = meshes.Mesh()
    count = 8
    for k in range(count):
        x = -length / 2 + (k + 0.5) * length / count
        tall = rng.uniform(1.0, 1.35)
        puff = [((x + rng.normal(0, 0.12), rng.normal(0, 0.12), tall * 0.72), (0.86, rng.uniform(0.7, 0.95), tall))]
        _leaves(m, rng, puff, (x, 0, 0.2), cards=12, card_size=1.5)
    return m


def _bush_mesh(seed, count, size):
    rng = np.random.default_rng(seed)
    m = meshes.Mesh()
    puffs = [((rng.normal(0, 0.45 * size), rng.normal(0, 0.45 * size), size * rng.uniform(0.55, 0.75)),
              (size * rng.uniform(0.8, 1.1), size * rng.uniform(0.8, 1.1), size * rng.uniform(0.75, 1.05)))
             for _ in range(count)]
    _leaves(m, rng, puffs, (0, 0, 0.1), cards=12, card_size=1.3 * size)
    return m


class Plants:
    """Trees, hedges and bushes of one world."""

    def __init__(self, variant):
        self.rng = np.random.default_rng(2026)
        self.group = Group('plants', variant)
        self.leaf_tints = [foliage_material(t) for t in ((0.74, 0.82, 0.64), (0.64, 0.75, 0.56), (0.82, 0.85, 0.60))]
        self.bark = acg('Bark014')
        self.count = {'trees': 0, 'hedges': 0, 'bushes': 0}

    def tree(self, kind, x, y, scale=None, must=True):
        """A tree with a collision cylinder for the trunk and one for the crown; `must` False
        skips a place that is too close to the route instead of failing."""
        t = TREES[kind]
        scale = float(self.rng.uniform(0.8, 1.2)) if scale is None else scale
        reach, spread = 0.7 * t['radius'] * scale, (t['radius'] + 0.6) * scale     # collision, leaves
        if not must and not is_clear(x, y, spread):
            return False
        wood = mesh_file(f'tree_{kind}_wood', lambda: _tree_meshes(kind)[0])
        crown = mesh_file(f'tree_{kind}_crown', lambda: _tree_meshes(kind)[1])
        yaw = float(self.rng.uniform(0, 2 * math.pi))
        self.group.visual(wood, self.bark, x, y, yaw, scale)
        self.group.visual(crown, self.leaf_tints[self.rng.integers(len(self.leaf_tints))], x, y, yaw, scale)
        trunk_top, top = (t['clear'] + 1.0) * scale, t['height'] * scale
        self.group.solid(f'tree {kind}', x, y, spread, _cyl(t['trunk'] * scale + 0.08, trunk_top), trunk_top / 2)
        self.group.solid(f'tree {kind}', x, y, spread, _cyl(reach, top - trunk_top - 0.6), (top + trunk_top) / 2 - 0.3)
        self.count['trees'] += 1
        return True

    def bush(self, x, y, must=False):
        kind = int(self.rng.integers(3))
        count, size = [(3, 1.0), (2, 0.8), (4, 1.25)][kind]
        if not is_clear(x, y, 2.2 * size):
            if must:
                raise ValueError(f'bush at ({x:.1f}, {y:.1f}) is too close to the route')
            return
        uri = mesh_file(f'bush_{kind}', lambda: _bush_mesh(30 + kind, count, size))
        self.group.visual(uri, self.leaf_tints[self.rng.integers(len(self.leaf_tints))], x, y,
                          float(self.rng.uniform(0, 6.28)), float(self.rng.uniform(0.8, 1.2)))
        self.count['bushes'] += 1

    def hedge(self, start, end, gaps=()):
        """A hedge from start to end in stretches of about 8 m, without the gaps [(from, to)] given
        as distances from the start; each stretch has a box collision."""
        length = math.dist(start, end)
        ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
        yaw = math.atan2(uy, ux)
        pieces, at = [], 0.0
        for a, b in sorted(gaps) + [(length, length)]:
            if a - at > 3.0:
                pieces.append((at, a))
            at = b
        for a, b in pieces:
            n = max(1, round((b - a) / 7.6))
            step = (b - a) / n
            for k in range(n):
                d = a + (k + 0.5) * step
                x, y = start[0] + ux * d, start[1] + uy * d
                kind = int(self.rng.integers(2))
                uri = mesh_file(f'hedge_{kind}', lambda: _hedge_mesh(20 + kind))
                # stretches overlap a little and differ in height, so the hedge has no joints
                scale = float(self.rng.uniform(0.9, 1.15)) * step / 7.6
                rise = (ground(x + ux * step / 2, y + uy * step / 2) - ground(x - ux * step / 2, y - uy * step / 2)) / step
                turned = int(self.rng.integers(2))      # a stretch may stand either way round
                self.group.visual(uri, self.leaf_tints[kind], x, y, yaw + math.pi * turned, scale,
                                  slope=-rise if turned else rise)
                self.group.solid('hedge', x, y, 0.0, _box((step, 1.3, 1.9)), 0.95, yaw, slope=rise)
                for q in np.linspace(-step / 2, step / 2, 5):   # every part of the stretch keeps clear
                    if not is_clear(x + ux * q, y + uy * q, 1.0):
                        raise ValueError(f'hedge at ({x:.1f}, {y:.1f}) is too close to the route')
                self.count['hedges'] += 1

    def tree_line(self, start, end, kinds, spacing, bushes=0.5, jitter=1.5):
        """Trees along a field boundary, with bushes between some of them."""
        length = math.dist(start, end)
        n = max(1, int(length // spacing))
        for k in range(n + 1):
            d = min(length, k * length / n + self.rng.uniform(-0.2, 0.2) * spacing)
            x = start[0] + (end[0] - start[0]) * d / length + self.rng.normal(0, jitter)
            y = start[1] + (end[1] - start[1]) * d / length + self.rng.normal(0, jitter)
            self.tree(kinds[int(self.rng.integers(len(kinds)))], x, y, must=False)
            if self.rng.uniform() < bushes:
                self.bush(x + self.rng.uniform(-0.5, 0.5) * spacing, y + self.rng.uniform(-0.5, 0.5) * spacing)

    def wood(self, x, y, radius, count):
        """A small wood: trees and bushes scattered over a round patch."""
        for _ in range(count):
            r, a = radius * math.sqrt(self.rng.uniform()), self.rng.uniform(0, 6.28)
            self.tree(('oak', 'lime', 'maple', 'oak')[int(self.rng.integers(4))], x + r * math.cos(a), y + r * math.sin(a),
                      must=False)
        for _ in range(count // 2):
            r, a = radius * math.sqrt(self.rng.uniform()) * 1.15, self.rng.uniform(0, 6.28)
            self.bush(x + r * math.cos(a), y + r * math.sin(a))


def plants(variant):
    """Hedges round the meadow of the course, single trees and bushes inside it at a safe distance
    from the route, a row of poplars along the road, tree lines on field boundaries, small woods."""
    p = Plants(variant)
    x0, y0, x1, y1 = MEADOW
    p.hedge((x0, y0), (x1, y0), gaps=[(44.0, 52.0)])            # south, with a field gate
    p.hedge((x1, y0), (x1, y1), gaps=[(49.5, 58.5)])            # east, open where the track comes in
    p.hedge((x1, y1), (x0, y1))
    p.hedge((x0, y1), (x0, y0), gaps=[(92.0, 99.0)])
    # single trees in the meadow: (kind, x, y, size)
    for kind, x, y, scale in [('oak', -27, -14, 1.1), ('maple', -30, 12, 1.0), ('lime', -28, 38, 1.0),
                              ('oak', -29, 71, 1.15), ('maple', -31, 97, 0.9), ('oak', -22, 107, 0.95),
                              ('lime', 8, 108.5, 1.0), ('maple', 33, 109, 1.0), ('oak', 54, 106, 1.05),
                              ('maple', 56, 77, 0.95), ('oak', 55.5, 52, 1.0), ('lime', 55, 9, 1.0),
                              ('maple', 53, -4, 0.9), ('oak', 37, -17, 1.1), ('maple', 16, -20, 0.9),
                              ('oak', -9, -18, 1.0), ('maple', 23.5, 24.5, 0.9), ('oak', 11.5, 81.5, 0.9)]:
        p.tree(kind, x, y, scale)
    for x, y in [(-25, -17), (-31, -8), (-32, 20), (-30, 33), (-25, 44), (-32, 60), (-26, 78), (-33, 90), (-28, 104),
                 (-12, 109), (2, 110.5), (15, 109), (27, 110.5), (40, 110), (49, 109), (57, 99), (56.5, 88), (57, 70),
                 (56, 60), (57, 44), (56.5, 37), (57, 18), (56, 2), (57, -12), (50, -21), (30, -21), (22, -19),
                 (4, -21), (-3, -17), (-17, -21), (5, 80.5), (24, 82), (29, 81), (2.5, 59.5), (2.5, 56.5), (26.5, 26.0)]:
        p.bush(x, y, must=True)
    # the road: poplars on its far side, a hedge with bushes on this side of the next fields
    for y in np.arange(-300, 301, 17.0):
        p.tree('poplar', 81.5 + p.rng.normal(0, 0.3), y + p.rng.normal(0, 1.0))
    p.tree_line((88, -200), (208, -200), ('oak', 'maple'), 24)
    p.tree_line((88, -60), (208, -60), ('maple', 'lime'), 30, bushes=0.9)
    p.tree_line((88, 90), (208, 90), ('oak', 'maple'), 26, bushes=0.9)
    p.tree_line((210, -300), (210, 300), ('lime', 'oak', 'poplar'), 28)
    # west and south of the meadow
    p.tree_line((-170, -300), (-170, 300), ('oak', 'lime', 'maple'), 26)
    p.tree_line((-168, -160), (59, -160), ('oak', 'maple', 'poplar'), 24, bushes=0.8)
    p.tree_line((-168, 220), (59, 220), ('lime', 'oak'), 26, bushes=0.8)
    p.tree_line((-100, 116), (-40, 116), ('maple',), 20, bushes=1.0)
    p.tree_line((-100, -28), (-40, -28), ('maple', 'oak'), 22, bushes=1.0)
    for x, y, radius, count in [(-112, 172, 26, 12), (150, -135, 28, 12), (-250, -70, 30, 12), (165, 200, 24, 10),
                                (-105, -235, 28, 10), (20, 262, 26, 10), (262, 60, 28, 10)]:
        p.wood(x, y, radius, count)
    return p


def _in_box(x, y, box, margin=0.0):
    return box[0] - margin <= x <= box[2] + margin and box[1] - margin <= y <= box[3] + margin


def _near_path(x, y, path, distance):
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        if math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < distance:
            return True
    return False


def ground_parts(variant):
    """The ground of one world: fields, verges and the road as level patches side by side (none
    overlap), then thin overlays a few centimetres higher: worn ground at doors and gateways, the
    wheel ruts of the farm track, grass tufts in the meadow. One mesh per material."""
    rng = np.random.default_rng(40)
    patches = {kind: meshes.Mesh() for kind in COVER}

    def put(kind, corners, turn=0.0, z=0.0):
        tile = COVER[kind][1]
        cos, sin = math.cos(turn), math.sin(turn)
        if kind == 'road':
            uvs = [((x - ROAD[0]) / tile, y / tile) for x, y in corners]
        else:
            uvs = [((x * cos + y * sin) / tile, (y * cos - x * sin) / tile) for x, y in corners]
        patches[kind].flat([(*course.place(variant, x, y)[:2], z) for x, y in corners], uvs)

    for (xa, xb), cuts, kinds in FIELD_COLUMNS:
        for ya, yb, kind in zip(cuts, cuts[1:], kinds):
            if kind != 'meadow':
                put(kind, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], turn=float(rng.uniform(0, math.pi)))
                continue
            strips = round((xb - xa) / MOWN_STRIP)
            for k in range(strips):
                x0, x1 = xa + (xb - xa) * k / strips, xa + (xb - xa) * (k + 1) / strips
                put('mown' if k % 2 else 'meadow', [(x0, ya), (x1, ya), (x1, yb), (x0, yb)])
    for (cx, cy), radius in WORN:
        # an uneven outline round the centre; the patch is a fan of triangles from its centre
        angles = np.linspace(0, 2 * math.pi, 37)[:-1]
        wave = sum(rng.uniform(0.03, 0.09) * np.sin(k * angles + rng.uniform(0, 6.28)) for k in (2, 3, 4))
        rim = [(cx + radius * (0.9 + w) * math.cos(a), cy + radius * (0.9 + w) * math.sin(a)) for a, w in zip(angles, wave)]
        put('worn', [(cx, cy)] + rim + rim[:1], turn=float(rng.uniform(0, 3)), z=0.015)

    ruts = meshes.Mesh()
    for path in (TRACK, TRACK_SPUR):
        placed = [course.place(variant, x, y)[:2] for x, y in path]
        for side in (0.8, -0.8):
            ruts.strip(placed, 0.9, 3.6, 0.03, across=0.9, shift=side)

    # grass tufts: low (under 0.5 m), without collision, lit like the ground under them
    tufts = meshes.Mesh()
    yard = (course.DELIVERY[0] - 8.5, course.DELIVERY[1] - 8.5, course.DELIVERY[0] + 8.5, course.DELIVERY[1] + 8.5)
    b, a = course.BARN, course.ALLEY
    keep_out = [yard, (b['x'] - 6, b['y'] - 10, b['x'] + 6, b['y'] + 10), (a['x'] - 11, a['y'] - 9, a['x'] + 11, a['y'] + 9),
                (14, 68, 30, 80), (5, 62, 13, 73)]
    spots = [(rng.uniform(MEADOW[0] + 2, MEADOW[2] - 2), rng.uniform(MEADOW[1] + 2, MEADOW[3] - 2)) for _ in range(90)]
    made = 0
    while made < 900:
        cx, cy = spots[rng.integers(len(spots))]
        x, y = cx + rng.normal(0, 3.5), cy + rng.normal(0, 3.5)
        if (not _in_box(x, y, MEADOW, -1.5) or any(_in_box(x, y, box) for box in keep_out)
                or min(math.dist((x, y), q) for q in ((0.0, 0.0), course.LANDING_PAD)) < 3.5
                or _near_path(x, y, TRACK, 2.2) or _near_path(x, y, TRACK_SPUR, 2.2)):
            continue
        px, py = course.place(variant, x, y)[:2]
        half = rng.integers(2) * 0.5
        height, width = rng.uniform(0.30, 0.48), rng.uniform(0.55, 0.85)
        turn = rng.uniform(0, math.pi)
        for k in range(2):
            c, s = math.cos(turn + k * math.pi / 2), math.sin(turn + k * math.pi / 2)
            tufts.card((px, py, height / 2), (c * width / 2, s * width / 2, 0), (0, 0, height / 2),
                       (half + 0.01, 0.0, half + 0.49, 0.98), (0.0, 0.0, 1.0))
        made += 1

    visuals = []
    for kind, mesh in patches.items():
        uri = mesh_file(f'ground_{variant}_{kind}', lambda: mesh)
        visuals.append(f'<visual name="{kind}"><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                       f'{acg(COVER[kind][0], tint=COVER[kind][2])}</visual>')
    uri = mesh_file(f'ground_{variant}_ruts', lambda: ruts)
    visuals.append(f'<visual name="ruts"><cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                   f'<material><diffuse>1 1 1 1</diffuse><specular>0.05 0.05 0.05 1</specular>'
                   f'<pbr><metal><albedo_map>{TEX}/{RUTS}</albedo_map><roughness>0.95</roughness>'
                   f'<metalness>0</metalness></metal></pbr></material></visual>')
    uri = mesh_file(f'ground_{variant}_tufts', lambda: tufts)
    visuals.append(f'<visual name="tufts"><cast_shadows>false</cast_shadows><geometry><mesh><uri>{uri}</uri></mesh></geometry>'
                   f'<material><diffuse>0.82 0.88 0.68 1</diffuse><specular>0.03 0.03 0.03 1</specular>'
                   f'<pbr><metal><albedo_map>{TEX}/{TUFTS}</albedo_map><roughness>0.9</roughness>'
                   f'<metalness>0</metalness></metal></pbr></material></visual>')
    return ''.join(visuals)


def ground_model(variant):
    return ('<model name="ground_plane"><static>true</static><link name="link">'
            '<collision name="collision"><geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>'
            '<surface><friction><ode/></friction><bounce/><contact/></surface></collision>'
            f'{ground_parts(variant)}</link></model>')


def _power_line_meshes(spans=12, spacing=45.0, height=9.0, sag=0.9):
    """Wooden poles with a cross-arm and three wires hanging between them, along the y axis."""
    poles, wires = meshes.Mesh(), meshes.Mesh()
    ys = [(k - spans / 2) * spacing for k in range(spans + 1)]
    for y in ys:
        poles.tube((0, y, 0), (0, y, height), 0.16, 0.11, 1.5, 8, closed=True)
        poles.box((0, y, height - 0.55), (2.1, 0.12, 0.12), 1.5, skip_bottom=False)
        for dx in (-0.9, 0.0, 0.9):
            poles.tube((dx, y, height - 0.49), (dx, y, height - 0.27), 0.05, 0.04, 1.5, 6, closed=True)
    for ya, yb in zip(ys, ys[1:]):
        for dx in (-0.9, 0.0, 0.9):
            line = [(dx, ya + (yb - ya) * t, height - 0.27 - sag * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, 9)]
            for q0, q1 in zip(line, line[1:]):
                wires.tube(q0, q1, 0.03, 0.03, 1.0, 3)
    return poles, wires, ys


def power_line(variant):
    """A low-voltage line along the road, outside the meadow of the course."""
    ys = _power_line_meshes()[2]
    poles = mesh_file('power_poles', lambda: _power_line_meshes()[0])
    wires = mesh_file('power_wires', lambda: _power_line_meshes()[1])
    for y in ys:
        if not is_clear(POWER_LINE_X, y, 1.2):
            raise ValueError('power line too close to the route')
    cols = [((0, y, 4.5, 0, 0, 0), _cyl(0.16, 9.0)) for y in ys]
    wire = ('<link name="wires"><visual name="v"><cast_shadows>false</cast_shadows>'
            f'<geometry><mesh><uri>{wires}</uri></mesh></geometry>{material((0.06, 0.06, 0.07))}</visual></link>')
    return model('power_line', variant, POWER_LINE_X, 0, 0,
                 [mesh_link('poles', (0, 0, 0, 0, 0, 0), poles, acg('Bark014'), cols), wire])


def countryside(variant):
    """Farmhouses along the road, barns with silos and hay bales in the fields around the meadow
    (scenery only, far from the route)."""
    rng = np.random.default_rng(77)
    parts = []
    houses = [(98, -178), (101, -151), (97, -124), (100, -97), (98, 148), (101, 176), (97, 204), (-95, -192), (-122, -186)]
    for i, (x, y) in enumerate(houses):
        w, d, h = rng.uniform(7, 10), rng.uniform(9, 14), rng.choice([3.5, 4.0, 6.5])
        yaw = math.pi / 2 + rng.normal(0, 0.06) if x > 0 else rng.uniform(0, math.pi)
        parts.append(model(f'house_{i}', variant, x, y, yaw, house_links(w, d, h)))
    bales = Group('field_bales', variant)
    bale, straw = mesh_file('bale', _bale_mesh), acg('ThatchedRoof001A')

    def put_bale(x, y):
        yaw = float(rng.uniform(0, math.pi))
        bales.visual(bale, straw, x, y, yaw, z=0.75)
        bales.solid('bale', x, y, 0.9, _box((1.5, 1.2, 1.5)), 0.75, yaw)

    for i, (x, y) in enumerate([(-110, 40), (150, -20), (-62, 182), (-95, -120), (160, 150)]):
        yaw = float(rng.uniform(0, math.pi))
        parts.append(model(f'far_barn_{i}', variant, x, y, yaw, barn_links(9, 16, 4.5)))
        parts.append(model(f'far_silo_{i}', variant, x + 10 * math.cos(yaw), y + 10 * math.sin(yaw), 0, silo_links(2.2, 10)))
        for _ in range(5):
            r, a = rng.uniform(14, 30), rng.uniform(0, 6.28)
            put_bale(x + r * math.cos(a), y + r * math.sin(a))
    for _ in range(26):                     # bales left on the stubble field south of the meadow
        put_bale(rng.uniform(MEADOW[0] + 8, MEADOW[2] - 8), rng.uniform(-150, MEADOW[1] - 8))
    # the field gate in the south hedge of the meadow
    gate = Group('field_gate', variant)
    gate.visual(mesh_file('fence_8', lambda: fence_mesh(8.0)), acg('Planks040'), 12.0, MEADOW[1], 0.0)
    gate.solid('field gate', 12.0, MEADOW[1], 0.0, _box((8.0, 0.12, 1.3)), 0.65)
    return ''.join(parts) + bales.sdf() + gate.sdf()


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
      <ambient>{ambient} 1</ambient>
      <background>{background} 1</background>
      <shadows>true</shadows>
    </scene>
    <light type="directional" name="sunUTC">
      <pose>0 0 500 0 0 0</pose>
      <cast_shadows>{sun_shadows}</cast_shadows>
      <intensity>{sun}</intensity>
      <direction>-0.40 0.45 -0.70</direction>
      <diffuse>{sun_colour} 1</diffuse>
      <specular>{sun_specular} 1</specular>
      <attenuation><range>2000</range><linear>0</linear><constant>1</constant><quadratic>0</quadratic></attenuation>
    </light>
    <!-- light of the sky from above and light thrown back from the side away from the sun, both without
         shadows: the shaded sides of trees and buildings keep their form (the ambient light alone is flat) -->
    <light type="directional" name="sky_light">
      <pose>0 0 500 0 0 0</pose>
      <cast_shadows>false</cast_shadows>
      <intensity>{sky}</intensity>
      <direction>0 0 -1</direction>
      <diffuse>{sky_colour} 1</diffuse>
      <specular>0 0 0 1</specular>
    </light>
    <light type="directional" name="fill_light">
      <pose>0 0 500 0 0 0</pose>
      <cast_shadows>false</cast_shadows>
      <intensity>{fill}</intensity>
      <direction>0.40 -0.45 -0.45</direction>
      <diffuse>{fill_colour} 1</diffuse>
      <specular>0 0 0 1</specular>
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


# Light of the world by weather (20 Dec 2026). Clear: sun with shadows, blue sky light. Overcast: the
# sun is a weak light without shadows, most light comes evenly from the grey sky. Rain: the same,
# darker. The rain itself is drawn over the pilot's picture (pilot/console.py), not in the world.
WEATHER = {
    'clear': dict(ambient='0.38 0.40 0.45', background='0.56 0.72 0.90', sun_shadows='true', sun='1.15',
                  sun_colour='1.0 0.95 0.86', sun_specular='0.35 0.33 0.30', sky='0.30', sky_colour='0.80 0.88 1.0',
                  fill='0.22', fill_colour='1.0 0.97 0.90'),
    'overcast': dict(ambient='0.50 0.52 0.55', background='0.66 0.69 0.72', sun_shadows='false', sun='0.28',
                     sun_colour='0.90 0.92 0.95', sun_specular='0.08 0.08 0.08', sky='0.72',
                     sky_colour='0.90 0.93 0.97', fill='0.20', fill_colour='0.90 0.92 0.95'),
    'rain': dict(ambient='0.36 0.38 0.42', background='0.46 0.49 0.53', sun_shadows='false', sun='0.16',
                 sun_colour='0.85 0.88 0.93', sun_specular='0.05 0.05 0.05', sky='0.52',
                 sky_colour='0.82 0.86 0.92', fill='0.12', fill_colour='0.85 0.88 0.93'),
}


def world_head(name, weather='clear'):
    return WORLD_HEAD.format(name=name, **WEATHER[weather])


def make_world(variant, level):
    name = course.world_name(variant, level)
    lvl = course.LEVELS[level]
    greenery = plants(variant)
    parts = [world_head(name), sky_model(SUN_U), ground_model(variant), greenery.group.sdf(),
             power_line(variant), countryside(variant), crop_rows(variant), farm(variant), farm_extras(variant)]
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
    return name, greenery.count


SUN_U = 0.5


def main():
    global SUN_U
    make_textures()
    make_foliage_textures()
    SUN_U = make_sky_texture()
    for old in MESHES.glob('*.obj'):            # meshes of an earlier layout are not kept
        old.unlink()
    (HERE / 'models' / 'course_assets' / 'model.config').write_text(
        '<?xml version="1.0"?>\n<model><name>course_assets</name><version>1.0</version>'
        '<sdf version="1.9">model.sdf</sdf><description>Textures of the course worlds</description></model>\n')
    (HERE / 'models' / 'course_assets' / 'model.sdf').write_text(
        '<?xml version="1.0"?>\n<sdf version="1.9"><model name="course_assets"><static>true</static>'
        '<link name="l"/></model></sdf>\n')
    for variant in course.SHORT:
        print(f'variant {variant}: route {course.route_length(variant):.1f} m')
        for level in course.LEVELS:
            print('  ', make_world(variant, level))
    import build_long                       # the long route, with the pieces of this file
    build_long.build(SUN_U)


if __name__ == '__main__':
    import sys
    sys.modules['build_worlds'] = sys.modules['__main__']       # build_long.py imports this file by name
    main()
