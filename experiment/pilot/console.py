"""Pilot console: camera view with a flight display, view switch and stick input.

The view is the drone's own camera (first person) or a chase camera behind it (third person).
Switch with V, the button in the top right corner, or the triangle button of the gamepad.

Keyboard: T take off, L land, P Position mode, Esc end the flight.
          Arrows forward/back/left/right, W/S climb/descend, A/D yaw.
Gamepad (mode 2): left stick climb and yaw, right stick forward and sideways;
          Options take off, Create land, triangle switch view.
"""
import math
import threading
import time

import pygame
from pygame._sdl2 import controller
from gz.msgs10.image_pb2 import Image as GzImage
from gz.transport13 import Node

from sim.director import CHASE_TOPIC

SEND_HZ = 50
RAMP = 2.5              # keyboard stick ramp, units per second
DEADZONE = 0.06
FG = (235, 238, 242)
ACCENT = (255, 150, 30)
GOOD, BAD = (90, 210, 120), (240, 80, 70)


class CameraFeed:
    """Keeps the latest frame of a Gazebo camera topic."""

    def __init__(self, node, topic):
        self.frame, self.size, self.count = None, (0, 0), 0
        self._lock = threading.Lock()
        node.subscribe(GzImage, topic, self._on_image)

    def _on_image(self, msg):
        with self._lock:
            self.frame, self.size = bytes(msg.data), (msg.width, msg.height)
            self.count += 1

    def surface(self):
        with self._lock:
            if self.frame is None:
                return None
            return pygame.image.frombuffer(self.frame, self.size, 'RGB').copy()


class Sticks:
    """Keyboard (ramped) or gamepad input as pitch, roll, climb, yaw in -1..1."""

    def __init__(self):
        controller.init()
        self.pad = controller.Controller(0) if controller.get_count() > 0 else None
        self.value = [0.0, 0.0, 0.0, 0.0]

    @staticmethod
    def _axis(pad, axis, invert=False):
        v = pad.get_axis(axis) / 32767
        v = 0.0 if abs(v) < DEADZONE else v
        return -v if invert else v

    def update(self, dt):
        if self.pad is not None:
            p = self.pad
            self.value = [self._axis(p, pygame.CONTROLLER_AXIS_RIGHTY, True),
                          self._axis(p, pygame.CONTROLLER_AXIS_RIGHTX),
                          self._axis(p, pygame.CONTROLLER_AXIS_LEFTY, True),
                          self._axis(p, pygame.CONTROLLER_AXIS_LEFTX)]
            return self.value
        k = pygame.key.get_pressed()
        target = [k[pygame.K_UP] - k[pygame.K_DOWN], k[pygame.K_RIGHT] - k[pygame.K_LEFT],
                  k[pygame.K_w] - k[pygame.K_s], k[pygame.K_d] - k[pygame.K_a]]
        step = RAMP * dt
        self.value = [min(v + step, t) if v < t else max(v - step, t) for v, t in zip(self.value, target)]
        return self.value


class Console:
    def __init__(self, world, drone_model, mav, director, flight, title):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 900), pygame.RESIZABLE)
        pygame.display.set_caption(title)
        self.font = pygame.font.SysFont('menlo', 20)
        self.big = pygame.font.SysFont('menlo', 34, bold=True)
        self.node = Node()
        fpv = f'/world/{world}/model/{drone_model}/link/camera_link/sensor/camera/image'
        self.feeds = {'fpv': CameraFeed(self.node, fpv), 'chase': CameraFeed(self.node, CHASE_TOPIC)}
        self.view = 'fpv'
        self.mav, self.director, self.flight = mav, director, flight
        self.sticks = Sticks()
        self.button = pygame.Rect(0, 0, 0, 0)
        self.done = False

    def toggle_view(self):
        self.view = 'chase' if self.view == 'fpv' else 'fpv'
        self.flight.recorder.event('view', view=self.view)

    # -- drawing
    def _text(self, text, pos, colour=FG, font=None, anchor='topleft', panel=True):
        img = (font or self.font).render(text, True, colour)
        rect = img.get_rect(**{anchor: pos})
        if panel:
            bg = pygame.Surface((rect.width + 16, rect.height + 8), pygame.SRCALPHA)
            bg.fill((10, 12, 16, 150))
            self.screen.blit(bg, (rect.x - 8, rect.y - 4))
        self.screen.blit(img, rect)
        return rect

    def _draw_video(self):
        w, h = self.screen.get_size()
        frame = self.feeds[self.view].surface()
        self.screen.fill((14, 16, 20))
        if frame is None:
            self._text('waiting for camera ...', (w // 2, h // 2), anchor='center')
            return
        fw, fh = frame.get_size()
        scale = min(w / fw, h / fh)
        img = pygame.transform.smoothscale(frame, (int(fw * scale), int(fh * scale)))
        self.screen.blit(img, img.get_rect(center=(w // 2, h // 2)))
        if self.view == 'fpv':
            cx, cy = w // 2, h // 2
            pygame.draw.line(self.screen, FG, (cx - 18, cy), (cx - 6, cy), 2)
            pygame.draw.line(self.screen, FG, (cx + 6, cy), (cx + 18, cy), 2)
            pygame.draw.line(self.screen, FG, (cx, cy - 18), (cx, cy - 6), 2)

    def _draw_hud(self):
        w, h = self.screen.get_size()
        s, f = self.mav.state, self.flight
        self._text(f'{s.mode}   {"ARMED" if s.armed else "DISARMED"}', (16, 14), ACCENT if s.armed else FG)
        t = time.time() - f.t_armed if f.t_armed and not f.finished else 0
        self._text(f'{int(t // 60):02d}:{int(t % 60):02d}', (w // 2, 14), anchor='midtop', font=self.big)
        label = 'VIEW  FPV' if self.view == 'fpv' else 'VIEW  3RD PERSON'
        self.button = self._text(label + '   [V]', (w - 16, 14), anchor='topright')
        speed = math.hypot(s.velocity[0], s.velocity[1])
        self._text(f'ALT {s.position[2]:5.1f} m   SPD {speed:4.1f} m/s', (16, h - 16), anchor='bottomleft')
        passed = sum(e.result == 'passed' for e in f.tracker.events)
        missed = sum(e.result == 'missed' for e in f.tracker.events)
        nxt = f.tracker.next_gate
        self._text(f'GATE {nxt if nxt else "LAND"}', (w // 2, h - 52), anchor='midbottom', font=self.big)
        self._text(f'passed {passed}   missed {missed}', (w // 2, h - 16), anchor='midbottom',
                   colour=BAD if missed else GOOD)
        if s.battery >= 0:
            self._text(f'BAT {s.battery:3d}%', (w - 16, h - 16), anchor='bottomright',
                       colour=BAD if s.battery < 25 else FG)

    def _draw_summary(self, summary):
        w, h = self.screen.get_size()
        lines = [
            'FLIGHT COMPLETE',
            f'gates passed {summary["gates_passed"]} of {summary["gates_total"]}',
            f'time {summary["flight_time_s"]:.1f} s' if summary['flight_time_s'] else '',
            f'mean distance from route {summary["route_dev_mean_m"]:.2f} m' if summary['route_dev_mean_m'] else '',
            f'impacts {summary["impacts"]}   landed on pad {"yes" if summary["landed_on_pad"] else "no"}',
            'press Esc to close',
        ]
        for i, line in enumerate(l for l in lines if l):
            self._text(line, (w // 2, h // 3 + i * 46), anchor='midtop', font=self.big if i == 0 else self.font)

    # -- main loop
    def run(self):
        clock = pygame.time.Clock()
        summary = None
        while not self.done:
            dt = clock.tick(SEND_HZ) / 1000
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.done = True
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        self.done = True
                    elif e.key == pygame.K_v:
                        self.toggle_view()
                    elif e.key == pygame.K_t:
                        self.mav.takeoff()
                    elif e.key == pygame.K_l:
                        self.mav.land()
                    elif e.key == pygame.K_p:
                        self.mav.position_mode()
                elif e.type == pygame.MOUSEBUTTONDOWN and self.button.collidepoint(e.pos):
                    self.toggle_view()
                elif e.type == pygame.CONTROLLERBUTTONDOWN:
                    if e.button == pygame.CONTROLLER_BUTTON_Y:
                        self.toggle_view()
                    elif e.button == pygame.CONTROLLER_BUTTON_START:
                        self.mav.takeoff()
                    elif e.button == pygame.CONTROLLER_BUTTON_BACK:
                        self.mav.land()

            self.mav.poll()
            sticks = self.sticks.update(dt)
            self.mav.sticks(*sticks)
            s = self.mav.state
            if s.mode == 'LOITER' and s.armed and self.flight.t_armed and summary is None:
                self.mav.position_mode()        # after the automatic takeoff, hand over to the pilot
            if summary is None:
                self.flight.step(sticks, self.director.wind_state, self.view)
                if self.flight.finished:
                    summary = self.flight.summary()
            self._draw_video()
            self._draw_hud()
            if summary:
                self._draw_summary(summary)
            pygame.display.flip()
        pygame.quit()
        return summary
