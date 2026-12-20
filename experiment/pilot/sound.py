"""Sound of the flight: the hum of the motors and the sound of hitting things.

Asked for by the author on 13 Dec 2026. Everything is synthesised at start-up, no sound files.

Motors. A quadcopter sounds like four propellers at slightly different speeds: the blade-pass tone
of each (two blades, about 180 Hz at hover for a drone of this size) with its harmonics, plus the
rush of air. Pitch and loudness follow the thrust, which is estimated from what the console knows:
the tilt (a tilted drone needs more thrust to hold its height) and the climb stick. The mixer cannot
bend the pitch of a playing sound, so a row of loops at rising pitch plays all the time and only the
two nearest to the wanted pitch are audible (cross-faded).

Impacts. The world file lists every solid thing with its place and size; the thing nearest to the
drone at an impact gives the material, and each material has its own sound: metal rings (gates,
poles, silos, steel roofs), wood knocks (the barn walls, fences, tree trunks, power poles),
masonry thumps (plastered sheds and houses, tiled roofs), foliage rustles (hedges, tree crowns),
straw and the ground thud softly. The object and material of every impact are logged.
"""
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
import pygame

RATE = 22050
HOVER_HZ = 180.0            # blade-pass tone at hover
STEPS = 13                  # motor loops from LOW to HIGH times the hover pitch
LOW, HIGH = 0.70, 1.60
MOTOR_VOLUME = 0.30
DUCKED = 0.5                # motor volume while the radio speaks
NEAR = 1.6                  # m: an impact belongs to a thing this close to the drone's centre
WORLDS = Path(__file__).resolve().parent.parent / 'sim' / 'worlds'


def _sound(samples, gain=0.6):
    data = (np.clip(samples * gain, -1, 1) * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.ascontiguousarray(np.column_stack([data, data])))


def _noise_loop(n, low, high, rng):
    """Noise between two frequencies that repeats without a click (built in the frequency domain)."""
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    spectrum = np.where((freqs >= low) & (freqs <= high), 1.0, 0.0) * np.exp(1j * rng.uniform(0, 2 * np.pi, freqs.size))
    x = np.fft.irfft(spectrum, n)
    return x / np.abs(x).max()


def _motor_loop(pitch, rng):
    n = RATE                                    # one second; whole numbers of Hz repeat exactly
    t = np.arange(n) / RATE
    x = np.zeros(n)
    for detune in (-0.031, -0.011, 0.013, 0.027):       # four motors, never at the same speed
        f = round(HOVER_HZ * pitch * (1 + detune))
        for h in range(1, 9):
            x += np.sin(2 * np.pi * f * h * t + rng.uniform(0, 2 * np.pi)) / h ** 1.15
    x /= np.abs(x).max()
    x += 0.30 * _noise_loop(n, 700 * pitch, 5200, rng)   # air
    return _sound(x / np.abs(x).max(), 0.55)


def _decay(freqs, decays, length, rng, noise=0.0, noise_band=(1500, 8000), noise_decay=40.0):
    """A struck thing: partials that die away, with a short burst of noise for the contact."""
    n = int(length * RATE)
    t = np.arange(n) / RATE
    x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t * d)
            for (f, a), d in zip(freqs, decays))
    if noise:
        x = x + noise * _noise_loop(n, *noise_band, rng) * np.exp(-t * noise_decay)
    x *= np.minimum(1.0, t * 800)               # 1 ms attack, no click
    return _sound(x / np.abs(x).max(), 0.8)


def _impact_sounds(rng):
    bar = (1.0, 2.76, 5.40, 8.93)               # partials of a struck metal bar
    return {
        'metal': _decay([(520 * k, a) for k, a in zip(bar, (1, 0.7, 0.5, 0.3))], (5, 6, 8, 11), 1.1, rng, 0.5),
        'hollow metal': _decay([(170 * k, a) for k, a in zip(bar, (1, 0.8, 0.5, 0.3))], (3, 3.5, 5, 7), 1.6, rng, 0.4),
        'wood': _decay([(150, 1), (310, 0.7), (540, 0.4)], (28, 35, 50), 0.30, rng, 0.6, (300, 2500), 70),
        'masonry': _decay([(85, 1), (140, 0.5)], (30, 40), 0.25, rng, 0.5, (150, 1200), 60),
        'foliage': _decay([(200, 0.1)], (30,), 0.45, rng, 1.0, (2500, 9000), 9),
        'straw': _decay([(70, 1)], (25,), 0.30, rng, 0.8, (800, 4000), 25),
        'ground': _decay([(60, 1), (95, 0.5)], (20, 26), 0.35, rng, 0.35, (100, 700), 40),
    }


# ---------------------------------------------------------------- what stands where

def _matrix(pose):
    x, y, z, roll, pitch, yaw = pose
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    m = np.eye(4)
    m[:3, :3] = [[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                 [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                 [-sp, cp * sr, cp * cr]]
    m[:3, 3] = (x, y, z)
    return m


def _pose(element):
    text = element.findtext('pose')
    return [float(v) for v in text.split()] if text else [0.0] * 6


def _material(model, link, radius):
    """Material of a collision shape from the names the world generator gives."""
    if model.startswith(('gate', 'alley_canopy')):
        return 'metal'
    if model.startswith(('pole', 'sign')):
        return 'metal'
    if 'silo' in model:
        return 'hollow metal'
    if model.startswith(('route_barn', 'barn', 'far_barn', 'tool_shed')):
        return 'hollow metal' if link == 'roof' else 'wood'       # steel roofs on wooden walls
    if model.startswith(('alley_shed', 'house', 'route_tunnel')):
        return 'masonry'                                          # plastered walls, tiled roofs; the concrete tunnel
    if model.startswith(('fence', 'field_gate', 'farm_extras', 'power_line')):
        return 'wood'
    if 'bale' in model:
        return 'straw'
    if model.startswith('plants'):
        # hedges are boxes; of the cylinders the thin ones are trunks, the wide ones crowns
        return 'wood' if radius is not None and radius < 0.6 else 'foliage'
    return 'wood'


def solids(world):
    """Collision shapes of a course world: (model, material, inverse transform, kind, size)."""
    path = WORLDS / f'{world}.sdf'
    found = []
    if not path.exists():
        return found
    # the world file is written by this project's own generator (sim/build_worlds.py), not received
    for model in ET.parse(path).getroot().iter('model'):
        name = model.get('name')
        if name.startswith(('ground_plane', 'x500', 'sky')):
            continue
        base = _matrix(_pose(model))
        for link in model.findall('link'):
            link_m = base @ _matrix(_pose(link))
            for col in link.findall('collision'):
                m = np.linalg.inv(link_m @ _matrix(_pose(col)))
                box, cyl = col.find('geometry/box/size'), col.find('geometry/cylinder')
                link_name = re.sub(r'[_\d]+$', '', link.get('name'))
                if box is not None:
                    size = np.array([float(v) for v in box.text.split()]) / 2
                    found.append((name, _material(name, link_name, None), m, 'box', size))
                elif cyl is not None:
                    r, length = float(cyl.findtext('radius')), float(cyl.findtext('length'))
                    found.append((name, _material(name, link_name, r), m, 'cylinder', (r, length / 2)))
    return found


def nearest(found, position):
    """(distance, model, material) of the collision shape nearest to a point, or None."""
    p = np.append(np.asarray(position, float), 1.0)
    best = None
    for name, material, m, kind, size in found:
        q = (m @ p)[:3]
        if kind == 'box':
            d = float(np.linalg.norm(np.maximum(np.abs(q) - size, 0)))
        else:
            d = math.hypot(max(math.hypot(q[0], q[1]) - size[0], 0), max(abs(q[2]) - size[1], 0))
        if best is None or d < best[0]:
            best = (d, name, material)
    return best


# ---------------------------------------------------------------- the sound itself

class FlightSound:
    def __init__(self, world):
        self.ok = pygame.mixer.get_init() is not None
        self.on = True
        self.solids = solids(world)
        self._pitch = 0.0                       # position in the row of motor loops
        self._volume = 0.0
        if not self.ok:
            return
        rng = np.random.default_rng(7)
        pygame.mixer.set_num_channels(STEPS + 12)
        pygame.mixer.set_reserved(STEPS)
        self.pitches = [LOW * (HIGH / LOW) ** (k / (STEPS - 1)) for k in range(STEPS)]
        self.loops = [_motor_loop(p, rng) for p in self.pitches]
        self.channels = [pygame.mixer.Channel(k) for k in range(STEPS)]
        for channel, loop in zip(self.channels, self.loops):
            channel.set_volume(0.0)
            channel.play(loop, loops=-1)
        self.impacts = _impact_sounds(rng)

    def toggle(self):
        self.on = not self.on
        return self.on

    def update(self, dt, armed, on_ground, tilt, climb, ducked):
        """Motor pitch and loudness for this moment. tilt in rad, climb stick -1 to 1."""
        if not self.ok:
            return
        if armed:
            thrust = 0.45 if on_ground else min(2.2, max(0.5, (1 + 0.35 * climb) / max(math.cos(tilt), 0.45)))
            pitch = math.sqrt(thrust)           # propeller speed goes with the root of the thrust
            target = (STEPS - 1) * math.log(min(max(pitch, LOW), HIGH) / LOW) / math.log(HIGH / LOW)
            volume = MOTOR_VOLUME * (0.55 + 0.45 * min(thrust, 1.6) / 1.6) * (DUCKED if ducked else 1.0)
        else:
            target, volume = 0.0, 0.0
        if not self.on:
            volume = 0.0
        k = min(1.0, dt / 0.12)
        self._pitch += (target - self._pitch) * k
        self._volume += (volume - self._volume) * k
        lower = min(int(self._pitch), STEPS - 2)
        part = self._pitch - lower
        for i, channel in enumerate(self.channels):
            if i == lower:
                channel.set_volume(self._volume * math.cos(part * math.pi / 2))
            elif i == lower + 1:
                channel.set_volume(self._volume * math.sin(part * math.pi / 2))
            else:
                channel.set_volume(0.0)

    def impact(self, position, accel, height=None):
        """Play the sound of what was hit; returns (object, material, distance) for the log.
        `height` is the height above the ground (the z of the position when not given)."""
        hit = nearest(self.solids, position)
        if hit is not None and hit[0] <= NEAR:
            distance, name, material = hit
        else:
            # nothing solid nearby: a touchdown or a fall on the ground; anything else gets a plain knock
            on_ground = (position[2] if height is None else height) < 1.0
            distance, name, material = (hit[0] if hit else None), ('ground' if on_ground else 'unknown'), \
                ('ground' if on_ground else 'wood')
        if self.ok and self.on:
            sound = self.impacts[material]
            sound.set_volume(min(1.0, max(0.35, 0.45 + 0.35 * math.log10(max(accel, 25.0) / 25.0))))
            sound.play()
        return name, material, distance

    def stop(self):
        if self.ok:
            for channel in self.channels:
                channel.stop()


def demo():
    """Sound check without the simulator: python experiment/pilot/sound.py"""
    import time
    pygame.mixer.init(frequency=RATE, channels=2)
    sound = FlightSound('course_a_easy')
    steps = [('idle on the ground', True, 0.0, 0.0, 2.0), ('hover', False, 0.0, 0.0, 3.0), ('climb', False, 0.0, 1.0, 2.0),
             ('fast forward (tilted)', False, math.radians(35), 0.0, 3.0), ('descent', False, 0.0, -1.0, 2.0),
             ('hover', False, 0.0, 0.0, 1.5)]
    for label, on_ground, tilt, climb, seconds in steps:
        print('motors:', label, flush=True)
        end = time.time() + seconds
        while time.time() < end:
            sound.update(0.02, True, on_ground, tilt, climb, False)
            time.sleep(0.02)
    for material, clip in sound.impacts.items():
        print('impact:', material, flush=True)
        clip.play()
        end = time.time() + 1.8
        while time.time() < end:
            sound.update(0.02, True, False, 0.0, 0.0, False)
            time.sleep(0.02)
    sound.stop()


if __name__ == '__main__':
    demo()
