"""Rain over the pilot's picture (decided 20 Dec 2026).

The weather of a flight is a property of its level on the long route (sim/course.py). The light
and the sky are part of the world; the rain itself is drawn here, over the camera picture and
under the flight display, because it is what the camera of the drone would show: a grey veil
that takes contrast from the picture, streaks of falling rain, and drops on the lens that
appear, run down a little and fade. The rain loads the eyes only; the wind of the level is what
moves the drone. Stronger wind slants the streaks and brings more rain.

Check without the simulator: python experiment/pilot/weather.py <picture> <out.png>
"""
import math

import numpy as np
import pygame

VEIL = (150, 156, 164)          # colour of the rain haze
VEIL_ALPHA = 46                 # of 255: how much of the picture the haze takes
STREAKS = 260                   # for a window of 1200 x 840, scaled with the area
DROPS = 16


class Rain:
    def __init__(self, seed=0, strength=1.0):
        self.rng = np.random.default_rng(seed)
        self.strength = strength
        self._size = None
        self._last = None

    def _reset(self, w, h):
        self._size = (w, h)
        n = max(40, int(STREAKS * self.strength * w * h / (1200 * 840)))
        r = self.rng
        self.x, self.y = r.uniform(0, w, n), r.uniform(0, h, n)
        self.depth = r.uniform(0.35, 1.0, n)            # near streaks are longer, faster and brighter
        self.drops = [self._drop(w, h, age=float(r.uniform(0, 3))) for _ in range(DROPS)]
        self.veil = pygame.Surface((w, h), pygame.SRCALPHA)
        self.veil.fill((*VEIL, int(VEIL_ALPHA * min(1.3, self.strength))))
        self.layer = pygame.Surface((w, h), pygame.SRCALPHA)

    def _drop(self, w, h, age=0.0):
        r = self.rng
        return {'x': float(r.uniform(0, w)), 'y': float(r.uniform(0, h * 0.9)), 'r': float(r.uniform(7, 20)) * h / 840,
                'age': age, 'life': float(r.uniform(2.5, 5.0)), 'run': float(r.uniform(4, 22))}

    def draw(self, screen, now, wind_speed=0.0):
        """Draws the rain over what is on the screen; wind_speed in m/s slants the streaks."""
        w, h = screen.get_size()
        if self._size != (w, h):
            self._reset(w, h)
        dt = 0.0 if self._last is None else min(0.1, max(0.0, now - self._last))
        self._last = now
        screen.blit(self.veil, (0, 0))
        layer = self.layer
        layer.fill((0, 0, 0, 0))
        slant = 0.10 + 0.035 * wind_speed               # sideways travel per unit of fall
        fall = 1500.0 * h / 840                          # px/s for the nearest streaks
        self.y += fall * self.depth * dt
        self.x += fall * self.depth * dt * slant
        below = self.y > h
        if below.any():
            k = int(below.sum())
            self.y[below] = self.rng.uniform(-40, 0, k)
            self.x[below] = self.rng.uniform(-slant * h, w, k)
            self.depth[below] = self.rng.uniform(0.35, 1.0, k)
        length = 26.0 * h / 840
        for x, y, d in zip(self.x, self.y, self.depth):
            ln = length * d
            pygame.draw.line(layer, (214, 222, 232, int(70 + 95 * d)), (x, y), (x - slant * ln, y - ln), 1 if d < 0.8 else 2)
        for i, drop in enumerate(self.drops):
            drop['age'] += dt
            if drop['age'] > drop['life']:
                self.drops[i] = drop = self._drop(w, h)
            k = drop['age'] / drop['life']
            alpha = math.sin(math.pi * min(1.0, k * 1.15)) ** 0.6     # quick in, slow out
            x, y, r = drop['x'], drop['y'] + drop['run'] * drop['age'], drop['r']
            # a drop on the lens: a soft bright smear with a darker lower edge
            pygame.draw.ellipse(layer, (225, 232, 240, int(52 * alpha)), (x - r, y - r * 1.15, 2 * r, 2.3 * r))
            pygame.draw.ellipse(layer, (60, 66, 76, int(46 * alpha)), (x - r * 0.8, y + r * 0.35, 1.6 * r, 0.8 * r))
            pygame.draw.ellipse(layer, (245, 248, 252, int(95 * alpha)), (x - r * 0.45, y - r * 0.75, 0.6 * r, 0.5 * r))
        screen.blit(layer, (0, 0))


def demo(picture, out):
    """The rain drawn over a still picture, as a check without the simulator."""
    pygame.init()
    base = pygame.image.load(picture)
    screen = pygame.Surface((1200, 840))
    rain = Rain(seed=3)
    for step in range(40):                               # let the streaks spread out
        screen.blit(pygame.transform.smoothscale(base, (1200, 840)), (0, 0))
        rain.draw(screen, step / 30, wind_speed=8.0)
    pygame.image.save(screen, out)


if __name__ == '__main__':
    import sys
    demo(sys.argv[1], sys.argv[2])
