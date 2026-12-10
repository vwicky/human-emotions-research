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
    for i in range(GROUND_TILES):
        for j in range(GROUND_TILES):
            x = -half + GROUND_TILE * (i + 0.5)
            y = -half + GROUND_TILE * (j + 0.5)
            tiles.append(f'<visual name="tile_{i}_{j}"><pose>{x} {y} 0 0 0 0</pose>'
                         f'<geometry><plane><normal>0 0 1</normal><size>{GROUND_TILE} {GROUND_TILE}</size></plane></geometry>'
                         f'{material(texture="grass.png", normal="grass_normal.png")}</visual>')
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
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        r = rng.uniform(115, 165)
        w, d, h = rng.uniform(10, 22), rng.uniform(10, 18), rng.choice([6.0, 9.0, 12.0, 18.0])
        facade = material(texture=f'facade_{i % 3}.png')
        roof = material((0.32, 0.30, 0.30))
        parts.append(
            f'<model name="building_{i}"><static>true</static>'
            f'<pose>{r * math.cos(a):.2f} {r * math.sin(a):.2f} 0 0 0 {a + math.pi / 2:.2f}</pose>'
            f'{box_link("walls", (0, 0, h / 2, 0, 0, 0), (w, d, h), facade)}'
            f'{box_link("roof", (0, 0, h + 0.15, 0, 0, 0), (w + 0.4, d + 0.4, 0.3), roof)}</model>')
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
    parts = [WORLD_HEAD.format(name=name), ground_model(), scenery()]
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
