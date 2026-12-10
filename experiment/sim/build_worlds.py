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

HERE = Path(__file__).resolve().parent
TEXTURES = HERE / 'models' / 'course_assets' / 'textures'
WORLDS = HERE / 'worlds'
TEX = 'model://course_assets/textures'
FONT = '/System/Library/Fonts/Helvetica.ttc'

FRAME = 0.15          # gate bar thickness, m
GROUND_TILE = 40.0    # m per ground texture tile
GROUND_TILES = 10     # tiles per side (400 m x 400 m)


# ---------------------------------------------------------------- textures

def _noise(size, scale, rng):
    """Smooth value noise in 0..1 made by up-sampling random values."""
    small = rng.random((size // scale + 2, size // scale + 2))
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255


def make_textures():
    TEXTURES.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(9)
    size = 1024

    # grass: green with large and small patches, faint mowing stripes every 5 m
    n = 0.55 * _noise(size, 64, rng) + 0.3 * _noise(size, 16, rng) + 0.15 * rng.random((size, size))
    stripes = (np.arange(size) // (size // 8)) % 2
    base = np.stack([0.24 + 0.10 * n, 0.42 + 0.16 * n, 0.16 + 0.06 * n], axis=-1)
    base *= (0.95 + 0.05 * stripes)[None, :, None]
    Image.fromarray((base.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'grass.png')

    # grass relief: a normal map from fine noise, so light catches the surface at low height
    height = 0.6 * _noise(size, 4, rng) + 0.4 * rng.random((size, size))
    gy, gx = np.gradient(height)
    normal = np.stack([-gx * 4, -gy * 4, np.ones_like(height)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(((normal * 0.5 + 0.5) * 255).astype(np.uint8)).save(TEXTURES / 'grass_normal.png')

    # gate frame: orange with black diagonal bands, as on race and inspection gates
    yy, xx = np.mgrid[0:256, 0:1024]
    band = ((xx + yy) // 64) % 2 == 0
    frame = np.where(band[..., None], np.array([255, 120, 0]), np.array([25, 25, 25])).astype(np.uint8)
    Image.fromarray(frame).save(TEXTURES / 'gate_frame.png')
    Image.fromarray(np.ascontiguousarray(np.rot90(frame))).save(TEXTURES / 'gate_post.png')

    # building facades: plaster colour with rows of windows (three colour schemes)
    for k, (wall, glass) in enumerate([((205, 196, 180), (70, 95, 120)),
                                       ((180, 120, 95), (60, 80, 100)),
                                       ((150, 160, 170), (40, 60, 85))]):
        img = Image.new('RGB', (512, 512), wall)
        d = ImageDraw.Draw(img)
        for row in range(4):
            for col in range(6):
                x0, y0 = 22 + col * 82, 30 + row * 122
                d.rectangle([x0, y0, x0 + 46, y0 + 70], fill=glass, outline=(240, 240, 240), width=4)
        img.save(TEXTURES / f'facade_{k}.png')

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

    # farm: barn planks with a door and trim, corrugated roof, silo metal, hay, yard gravel, crop fields
    planks = np.zeros((512, 512, 3), np.float32)
    grain = 0.6 * _noise(512, 8, rng) + 0.4 * rng.random((512, 512))
    planks[:] = np.array([0.50, 0.12, 0.09])
    planks *= (0.85 + 0.25 * grain)[..., None]
    planks[:, ::32] *= 0.55                                        # plank grooves
    img = Image.fromarray((planks.clip(0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 511, 16], fill=(235, 232, 225))
    d.rectangle([0, 494, 511, 511], fill=(235, 232, 225))
    d.rectangle([176, 230, 336, 494], outline=(235, 232, 225), width=10)       # door with a white X
    d.line([181, 235, 331, 489], fill=(235, 232, 225), width=10)
    d.line([331, 235, 181, 489], fill=(235, 232, 225), width=10)
    img.save(TEXTURES / 'barn_wall.png')

    yy, xx = np.mgrid[0:256, 0:512]
    wave = 0.75 + 0.25 * np.sin(xx / 512 * 2 * np.pi * 40)
    roof = np.stack([0.42 * wave, 0.44 * wave, 0.46 * wave], -1) * (0.9 + 0.1 * _noise(512, 16, rng)[:256])[..., None]
    Image.fromarray((roof.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'roof_metal.png')

    silo = np.ones((512, 512, 3), np.float32) * np.array([0.78, 0.80, 0.82])
    silo *= (0.9 + 0.1 * _noise(512, 32, rng))[..., None]
    silo[::42, :] *= 0.6                                           # ring seams
    silo[:, ::64] *= 0.8                                           # vertical seams
    streaks = _noise(512, 6, rng) * np.linspace(0.6, 1.0, 512)[:, None]   # faint weathering, more near the top
    silo *= (1 - 0.12 * (streaks > 0.7))[..., None]
    Image.fromarray((silo.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'silo.png')

    straw = 0.5 * rng.random((512, 512)) + 0.5 * _noise(512, 4, rng)
    hay = np.stack([0.80 * (0.75 + 0.3 * straw), 0.66 * (0.75 + 0.3 * straw), 0.30 * (0.7 + 0.3 * straw)], -1)
    hay *= (0.85 + 0.15 * np.sin(np.arange(512) / 3.0))[:, None, None]       # wound layers
    Image.fromarray((hay.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'hay.png')

    grit = 0.5 * rng.random((512, 512)) + 0.5 * _noise(512, 6, rng)
    gravel = np.stack([0.50 + 0.25 * grit, 0.46 + 0.22 * grit, 0.40 + 0.20 * grit], -1)
    Image.fromarray((gravel.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'gravel.png')

    img = Image.new('RGB', (512, 512), (245, 200, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 501, 501], outline=(20, 20, 20), width=24)
    d.rectangle([186, 120, 326, 250], outline=(20, 20, 20), width=14)          # a parcel
    d.line([186, 165, 326, 165], fill=(20, 20, 20), width=10)
    d.text((256, 360), 'DROP', font=ImageFont.truetype(FONT, 110), fill=(20, 20, 20), anchor='mm')
    img.save(TEXTURES / 'pad_drop.png')

    soil = 0.6 * _noise(size, 32, rng) + 0.4 * rng.random((size, size))
    rows = np.stack([0.36 + 0.08 * soil, 0.26 + 0.06 * soil, 0.17 + 0.04 * soil], -1)
    crop = (np.arange(size) % (size // 40)) < (size // 40) * 0.45       # 40 rows on a 40 m tile
    leaf = np.stack([0.22 + 0.10 * soil, 0.45 + 0.15 * soil, 0.14 + 0.05 * soil], -1)
    rows[:, crop] = leaf[:, crop]
    Image.fromarray((rows.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'crop_rows.png')

    n = 0.6 * _noise(size, 48, rng) + 0.4 * rng.random((size, size))
    wheat = np.stack([0.76 + 0.12 * n, 0.64 + 0.10 * n, 0.30 + 0.08 * n], -1)
    wheat *= (0.93 + 0.07 * ((np.arange(size) // 6) % 2))[:, None, None]
    Image.fromarray((wheat.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'wheat.png')

    # house roof: terracotta tiles in rows
    tiles = np.ones((256, 512, 3), np.float32) * np.array([0.62, 0.28, 0.18])
    tiles *= (0.85 + 0.15 * _noise(512, 16, rng)[:256])[..., None]
    tiles[::16, :] *= 0.6
    for r in range(0, 256, 16):
        tiles[r:r + 16, (np.arange(512) + (r // 16 % 2) * 12) % 24 == 0] *= 0.7
    Image.fromarray((tiles.clip(0, 1) * 255).astype(np.uint8)).save(TEXTURES / 'roof_tiles.png')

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
    half = GROUND_TILE * GROUND_TILES / 2
    tiles = []
    rng = np.random.default_rng(40)
    for i in range(GROUND_TILES):
        for j in range(GROUND_TILES):
            x = -half + GROUND_TILE * (i + 0.5)
            y = -half + GROUND_TILE * (j + 0.5)
            # farm fields around the meadow of the course: crop rows and wheat, rows in two directions
            field = abs(x) > COURSE_BOX[0] + 10 or abs(y) > COURSE_BOX[1] + 10
            kind = rng.choice(['crop_rows.png', 'wheat.png', 'grass.png'], p=[0.4, 0.35, 0.25]) if field \
                else 'grass.png'
            mat = material(texture=kind, normal='grass_normal.png' if kind == 'grass.png' else None)
            yaw = 0 if (i + j) % 2 else math.pi / 2
            tiles.append(f'<visual name="tile_{i}_{j}"><pose>{x} {y} 0 0 0 {yaw:.4f}</pose>'
                         f'<geometry><plane><normal>0 0 1</normal><size>{GROUND_TILE} {GROUND_TILE}</size></plane></geometry>'
                         f'{mat}</visual>')
    return ('<model name="ground_plane"><static>true</static><link name="link">'
            '<collision name="collision"><geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>'
            '<surface><friction><ode/></friction><bounce/><contact/></surface></collision>'
            f'{"".join(tiles)}</link></model>')


FUEL = 'https://fuel.gazebosim.org/1.0/OpenRobotics/models'   # CC0 models, cached locally
COURSE_BOX = (50.0, 90.0)   # |x|, |y| that holds the route of every variant; scenery stays outside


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
        x, y = outside_point(55, 170)
        parts.append(fuel('Oak tree' if i % 3 else 'Pine Tree', f'tree_{i}', x, y, rng.uniform(0, 6.28)))
    for i in range(9):                          # farmhouses of a village around the fields
        a = 2 * math.pi * i / 9 + 0.3
        r = rng.uniform(115, 165)
        w, d, h = rng.uniform(7, 10), rng.uniform(9, 14), rng.choice([3.5, 4.0, 6.5])
        parts.append(model(f'house_{i}', 'a', r * math.cos(a), r * math.sin(a), a + math.pi / 2,
                           barn_links(w, d, h, f'facade_{i % 3}.png', 'roof_tiles.png')))
    return ''.join(parts)


def cylinder_link(name, pose, radius, length, mat):
    geom = f'<geometry><cylinder><radius>{radius}</radius><length>{length}</length></cylinder></geometry>'
    return (f'<link name="{name}"><pose>{" ".join(f"{v:.3f}" for v in pose)}</pose>'
            f'<visual name="v">{geom}{mat}</visual><collision name="c">{geom}</collision></link>')


def sphere_link(name, pose, radius, mat):
    geom = f'<geometry><sphere><radius>{radius}</radius></sphere></geometry>'
    return (f'<link name="{name}"><pose>{" ".join(f"{v:.3f}" for v in pose)}</pose>'
            f'<visual name="v">{geom}{mat}</visual><collision name="c">{geom}</collision></link>')


def model(name, variant, x, y, yaw, links):
    """A static model of the base layout, placed in a variant."""
    px, py, pyaw = course.place(variant, x, y, yaw)
    return (f'<model name="{name}"><static>true</static><pose>{px:.3f} {py:.3f} 0 0 0 {pyaw:.4f}</pose>'
            f'{"".join(links)}</model>')


def barn_links(width, depth, wall, wall_texture='barn_wall.png', roof_texture='roof_metal.png'):
    """Barn or house with a gable roof; the ridge runs along the local y axis."""
    walls = material(texture=wall_texture)
    roof = material(texture=roof_texture)
    half = width / 2
    gable = half * math.sqrt(2)                 # a square prism turned by 45 degrees fills both gables
    slab = half * math.sqrt(2) + 0.4
    off = 0.07
    return [
        box_link('walls', (0, 0, wall / 2, 0, 0, 0), (width, depth, wall), walls),
        box_link('gable', (0, 0, wall, 0, math.pi / 4, 0), (gable, depth, gable), walls),
        box_link('roof_e', (half / 2 + off, 0, wall + half / 2 + off, 0, math.pi / 4, 0), (slab, depth + 0.6, 0.16), roof),
        box_link('roof_w', (-half / 2 - off, 0, wall + half / 2 + off, 0, -math.pi / 4, 0), (slab, depth + 0.6, 0.16), roof),
    ]


def silo_links(radius, height):
    metal = material(texture='silo.png')
    return [cylinder_link('body', (0, 0, height / 2, 0, 0, 0), radius, height, metal),
            sphere_link('dome', (0, 0, height, 0, 0, 0), radius, metal)]


def fence_links(length, posts_every=2.8):
    wood = material((0.45, 0.33, 0.22))
    n = int(length // posts_every) + 1
    links = [box_link(f'post_{k}', (-length / 2 + k * length / (n - 1), 0, 0.65, 0, 0, 0), (0.12, 0.12, 1.3), wood)
             for k in range(n)]
    links += [box_link(f'rail_{k}', (0, 0, z, 0, 0, 0), (length, 0.06, 0.12), wood) for k, z in enumerate((0.5, 1.1))]
    return links


def round_bale(name, variant, x, y, yaw=0.0):
    """A round hay bale lying on its side."""
    return model(name, variant, x, y, yaw,
                 [cylinder_link('bale', (0, 0, 0.75, math.pi / 2, 0, 0), 0.75, 1.2, material(texture='hay.png'))])


def farm(variant):
    """The delivery farm next to the route: a gravel yard with the drop pad, open towards the route
    (east in the base layout), a barn behind it, two silos, fences on the north and south, hay bales."""
    dx, dy = course.DELIVERY
    parts = [
        model('farm_yard', variant, dx, dy, 0, [box_link('ground', (0, 0, 0.004, 0, 0, 0), (15, 15, 0.008),
                                                          material(texture='gravel.png'), collide=False)]),
        model('drop_pad', variant, dx, dy, 0, [box_link('pad', (0, 0, 0.012, 0, 0, 0), (3, 3, 0.01),
                                                         material(texture='pad_drop.png'), collide=False)]),
        model('barn', variant, dx - 12, dy, 0, barn_links(10, 14, 5)),
        model('silo_1', variant, dx - 8, dy + 12, 0, silo_links(2.5, 12)),
        model('silo_2', variant, dx - 3, dy + 14, 0, silo_links(1.8, 9)),
        model('fence_n', variant, dx, dy + 8, 0, fence_links(14)),
        model('fence_s', variant, dx, dy - 8, 0, fence_links(14)),
    ]
    bales = [(-5.0, -5.5), (-3.5, -5.6), (-4.2, -6.9), (2.0, -12.0), (3.6, -12.1), (5.2, -11.8), (-16, 9), (-16, 10.6)]
    parts += [round_bale(f'bale_{k}', variant, dx + bx, dy + by) for k, (bx, by) in enumerate(bales)]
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
      <ambient>0.5 0.5 0.5 1</ambient>
      <background>0.62 0.76 0.92 1</background>
      <shadows>true</shadows>
      <sky/>
    </scene>
    <light type="directional" name="sunUTC">
      <pose>0 0 500 0 0 0</pose>
      <cast_shadows>true</cast_shadows>
      <intensity>1</intensity>
      <direction>0.4 0.3 -0.9</direction>
      <diffuse>0.9 0.9 0.88 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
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
    parts += [gate_model(g, lvl.gate_opening) for g in course.gates(variant)]
    parts += [pole_model(i + 1, x, y) for i, (x, y) in enumerate(course.poles(variant))]
    parts.append('\n  </world>\n</sdf>\n')
    WORLDS.mkdir(exist_ok=True)
    (WORLDS / f'{name}.sdf').write_text(''.join(parts))
    return name


def main():
    make_textures()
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
