"""Pilot console: camera view with a flight display, radio panel, link indicator and stick input.

The view is the drone's own camera (first person) or a chase camera behind it (third person).
Switch with V, the button in the top right corner, or the triangle button of the gamepad.

Keyboard: T take off, L land, P Position mode, Esc end the flight, R restart (session only),
          Enter full screen and back, M sound on and off.
          Arrows forward/back/left/right, W/S climb/descend, A/D yaw.
          Space acknowledge, F spot a target, 1/2/3 report the altitude band.
Gamepad (mode 2): left stick climb and yaw, right stick forward and sideways;
          Menu/Options take off, View/Create land, Y/triangle switch view, X/square restart (session
          only), RB or A/cross acknowledge, LB or B/circle spot, D-pad down/right/up altitude band 1/2/3.
          A gamepad that connects or drops during the flight is picked up; the keyboard takes over.
"""
import math
import random
import threading
import time
import warnings

import numpy as np
import pygame
from pygame._sdl2 import controller
from gz.msgs10.image_pb2 import Image as GzImage
from gz.transport13 import Node

from pilot.distractions import ALT_BANDS, BRIEFINGS, BUTTONS, DRILL_TITLES, HINTS, feedback
from pilot.weather import Rain
from pilot.sound import FlightSound
from sim.director import CHASE_TOPIC

SEND_HZ = 50
FORCED_DESCENT_FLOOR = 1.5   # m; a forced descent stops above this height, so it never lands the drone
RAMP = 2.5              # keyboard stick ramp, units per second
DEADZONE = 0.06
FG = (235, 238, 242)
DIM = (150, 156, 165)
ACCENT = (255, 150, 30)
GOOD, BAD = (90, 210, 120), (240, 80, 70)

KEY_ACTIONS = {pygame.K_SPACE: 'ack', pygame.K_f: 'spot',
               pygame.K_1: 'band1', pygame.K_2: 'band2', pygame.K_3: 'band3'}
# The thumbs stay on the sticks in flight, so the shoulder buttons (index fingers) answer as well.
PAD_ACTIONS = {pygame.CONTROLLER_BUTTON_A: 'ack', pygame.CONTROLLER_BUTTON_B: 'spot',
               pygame.CONTROLLER_BUTTON_RIGHTSHOULDER: 'ack', pygame.CONTROLLER_BUTTON_LEFTSHOULDER: 'spot',
               pygame.CONTROLLER_BUTTON_DPAD_DOWN: 'band1', pygame.CONTROLLER_BUTTON_DPAD_RIGHT: 'band2',
               pygame.CONTROLLER_BUTTON_DPAD_UP: 'band3',
               # LEFT answers like DOWN: in the first full session the pad reported LEFT 28 times and DOWN
               # once while the pilot meant DOWN, and every one of those answers was lost
               pygame.CONTROLLER_BUTTON_DPAD_LEFT: 'band1'}
PAD_BUTTONS = {pygame.CONTROLLER_BUTTON_A: 'A', pygame.CONTROLLER_BUTTON_B: 'B', pygame.CONTROLLER_BUTTON_X: 'X',
               pygame.CONTROLLER_BUTTON_Y: 'Y', pygame.CONTROLLER_BUTTON_BACK: 'View',
               pygame.CONTROLLER_BUTTON_GUIDE: 'Home', pygame.CONTROLLER_BUTTON_START: 'Menu',
               pygame.CONTROLLER_BUTTON_LEFTSTICK: 'left stick press',
               pygame.CONTROLLER_BUTTON_RIGHTSTICK: 'right stick press',
               pygame.CONTROLLER_BUTTON_LEFTSHOULDER: 'LB', pygame.CONTROLLER_BUTTON_RIGHTSHOULDER: 'RB',
               pygame.CONTROLLER_BUTTON_DPAD_UP: 'D-pad up', pygame.CONTROLLER_BUTTON_DPAD_DOWN: 'D-pad down',
               pygame.CONTROLLER_BUTTON_DPAD_LEFT: 'D-pad left', pygame.CONTROLLER_BUTTON_DPAD_RIGHT: 'D-pad right'}
PAD_TRIGGERS = {pygame.CONTROLLER_AXIS_TRIGGERLEFT: 'LT', pygame.CONTROLLER_AXIS_TRIGGERRIGHT: 'RT'}
ACTION_TEXT = {'ack': 'ACKNOWLEDGED', 'spot': 'TARGET MARKED',
               'band1': 'ALTITUDE BAND 1 REPORTED', 'band2': 'ALTITUDE BAND 2 REPORTED',
               'band3': 'ALTITUDE BAND 3 REPORTED'}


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
            return pygame.image.frombuffer(self.frame, self.size, 'RGB')   # frame bytes are immutable


class Sticks:
    """Keyboard (ramped) or gamepad input as pitch, roll, climb, yaw in -1..1."""

    def __init__(self):
        controller.init()
        self.pad = None
        if controller.get_count() > 0:
            self.connect(0)
        self.value = [0.0, 0.0, 0.0, 0.0]

    def connect(self, index):
        """Use the gamepad at this device index (a Bluetooth pad may connect after the window opens)."""
        self.pad = controller.Controller(index)
        self.pad_id = self.pad.as_joystick().get_instance_id()

    def lost(self, instance_id):
        """True if the gamepad in use is gone; the keyboard then takes over."""
        if self.pad is not None and instance_id == self.pad_id:
            self.pad = None
            return True
        return False

    @property
    def device(self):
        return self.pad.name if self.pad is not None else 'keyboard'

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
    def __init__(self, world, drone_model, mav, director, flight, radio, link, distractions, title,
                 session=False, drill=None, briefing=None, free=False, restartable=True, weather='clear', seed=0):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 840), pygame.RESIZABLE)
        pygame.display.set_caption(title)
        self.font = pygame.font.SysFont('menlo', 20)
        self.small = pygame.font.SysFont('menlo', 16)
        self.big = pygame.font.SysFont('menlo', 34, bold=True)
        self.huge = pygame.font.SysFont('menlo', 64, bold=True)
        self.node = Node()
        fpv = f'/world/{world}/model/{drone_model}/link/camera_link/sensor/camera/image'
        self.feeds = {'fpv': CameraFeed(self.node, fpv), 'chase': CameraFeed(self.node, CHASE_TOPIC)}
        self.view = 'fpv'
        self.mav, self.director, self.flight = mav, director, flight
        self.radio, self.link, self.distractions = radio, link, distractions
        self.sticks = Sticks()
        self.flight.recorder.event('input', device=self.sticks.device)
        self.button = pygame.Rect(0, 0, 0, 0)
        self.done = False
        self.warning = None                     # (text, since)
        self.toast = None                       # (text, since)
        self._video, self._video_key = None, None
        self.help = False                       # key help panel (H)
        self.session = session                  # session mode: no scores, the window closes after landing
        self.drill = drill                      # number of the training drill, or None
        self.briefing = briefing                # key of the briefing shown before take-off, or None
        self.free = free                        # a free flight: no task shown
        self.restartable = restartable          # False in a measured flight: a crash ends it, no second try
        self._triggers = {}                     # trigger axis -> pressed (logged like buttons)
        self.sound = FlightSound(world)         # motor hum and impact sounds (the radio opened the mixer)
        self._impacts_heard = 0
        self.coaching = None                    # training: (title, text, colour, until) shown below the alert
        self._drill_intro = False
        self._escape_at = 0.0
        self._restart_at = 0.0
        self.restart = False                    # the pilot asked to restart the flight (session only)
        self.noise = None                       # (start, end) of a video interference (D9)
        self.rain = Rain(seed) if weather == 'rain' else None    # drawn over the camera picture (pilot/weather.py)
        self.hold_until, self.hold_reason = 0.0, ''   # consequence: sticks locked, the drone hovers
        self.lost_until = 0.0                   # consequence: no picture
        self.descent_until = None               # consequence: forced descent in Land mode
        self._noise_tiles, self._noise_size = [], None
        self._disarm_sent = 0.0
        mav.request_interval(245, 5)            # EXTENDED_SYS_STATE (landed state) at 5 Hz

    def warn(self, text):
        self.warning = (text, time.time())

    def _log_input(self, e):
        """Every gamepad button and keyboard key, down and up, as it was pressed (the sticks are in
        the telemetry). The triggers are axes; they count as pressed beyond half way."""
        log = self.flight.recorder.event
        if e.type in (pygame.CONTROLLERBUTTONDOWN, pygame.CONTROLLERBUTTONUP):
            log('button', device='pad', name=PAD_BUTTONS.get(e.button, f'button {e.button}'),
                down=e.type == pygame.CONTROLLERBUTTONDOWN)
        elif e.type in (pygame.KEYDOWN, pygame.KEYUP):
            log('button', device='keys', name=pygame.key.name(e.key), down=e.type == pygame.KEYDOWN)
        elif e.type == pygame.CONTROLLERAXISMOTION and e.axis in PAD_TRIGGERS:
            pressed = e.value > 16000
            if pressed != self._triggers.get(e.axis, False):
                self._triggers[e.axis] = pressed
                log('button', device='pad', name=PAD_TRIGGERS[e.axis], down=pressed)

    def toggle_fullscreen(self):
        """Full screen and back (Enter). display.toggle_fullscreen() reported a failure and gave an
        odd size on this Mac; the window object switches cleanly and keeps the window size."""
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            window = pygame.Window.from_display_module()
        full = not pygame.display.is_fullscreen()
        if full:
            window.set_fullscreen(True)
        else:
            window.set_windowed()
        self.flight.recorder.event('fullscreen', on=full)

    def toggle_view(self):
        self.view = 'chase' if self.view == 'fpv' else 'fpv'
        self.flight.recorder.event('view', view=self.view)

    def interference(self, duration):
        now = time.time()
        self.noise = (now, now + duration)

    # -- training: hints before an event is answered and feedback after it
    @property
    def device(self):
        return 'pad' if self.sticks.pad is not None else 'keys'

    def coach(self, what, d):
        names = BUTTONS[self.device]
        if what == 'hint':
            title, text = (t.format(variant=d.variant.upper(), **names) for t in HINTS[d.kind])
            if d.kind == 'D2':                  # the answer for the height the drone has right now
                text = self._band_hint
            self.coaching = (title, text, ACCENT, math.inf)       # stays until the event is settled
        else:
            line = feedback(d, self.device)
            if line:
                text, good = line
                self.coaching = (text, '', GOOD if good else BAD, time.time() + (3.0 if good else 6.0))
            elif self.coaching and self.coaching[3] == math.inf:
                self.coaching = None

    def _band_hint(self):
        z = self.mav.state.height
        band = next(k for k, (lo, hi) in enumerate(ALT_BANDS) if lo <= z < hi)
        names = BUTTONS[self.device]
        return f'ALT is {max(z, 0):.1f} m now: press {names["band"][band]}\n{names["bands"]}'

    def _draw_briefing(self):
        """Before the take-off of a training flight: what will happen and what answers it."""
        w, h = self.screen.get_size()
        names = BUTTONS[self.device]
        title, points = BRIEFINGS[self.briefing]
        width = min(w - 120, 980)
        rows = [(title, self.big, ACCENT, 14)]
        for point in points:
            lines = self._wrap(point.format(**names), self.font, width - 28)
            rows += [(('-  ' if k == 0 else '   ') + line, self.font, FG, 12 if k == len(lines) - 1 else 2)
                     for k, line in enumerate(lines)]
        start = f'Press {names["takeoff"]} to take off'
        rows.append((start[0].upper() + start[1:] + '.   Enter on the keyboard: full screen.', self.font, GOOD, 0))
        height = sum(font.get_height() + gap for _, font, _, gap in rows) + 40
        rect = pygame.Rect(0, 0, width + 56, height)
        rect.center = (w // 2, h // 2 + 30)
        self._panel(rect, 235)
        pygame.draw.rect(self.screen, ACCENT, rect, 2, border_radius=10)
        y = rect.top + 20
        for line, font, colour, gap in rows:
            self.screen.blit(font.render(line, True, colour), (rect.left + 28, y))
            y += font.get_height() + gap

    # -- consequences of unanswered distractions
    def hold(self, seconds, reason):
        self.hold_until, self.hold_reason = time.time() + seconds, reason

    def video_lost(self, seconds):
        self.lost_until = time.time() + seconds

    def forced_descent(self, seconds):
        if self.mav.state.height > FORCED_DESCENT_FLOOR:
            self.mav.land()
            self.descent_until = time.time() + seconds

    def ask_restart(self):
        """Restart needs a second press within 2 s; the session window then starts the flight again."""
        if not self.session:
            self.toast = ('RESTART WORKS IN A SESSION', time.time())
            return
        if not self.restartable:
            self.toast = ('NO RESTART IN A MEASURED FLIGHT', time.time())
            self.flight.recorder.event('restart_refused')
            return
        now = time.time()
        if now - self._restart_at > 2:
            self._restart_at = now
            self.toast = ('PRESS R / X AGAIN TO RESTART THE FLIGHT', now)
            return
        self.restart = True
        self.flight.recorder.event('restart_requested')
        self.done = True

    def action(self, name):
        self.distractions.respond(time.time(), name)
        self.toast = (ACTION_TEXT[name], time.time())

    # -- drawing
    def _text(self, text, pos, colour=FG, font=None, anchor='topleft', panel=True, alpha=150):
        img = (font or self.font).render(text, True, colour)
        rect = img.get_rect(**{anchor: pos})
        if panel:
            bg = pygame.Surface((rect.width + 16, rect.height + 8), pygame.SRCALPHA)
            bg.fill((10, 12, 16, alpha))
            self.screen.blit(bg, (rect.x - 8, rect.y - 4))
        self.screen.blit(img, rect)
        return rect

    def _draw_video(self):
        w, h = self.screen.get_size()
        feed = self.feeds[self.view]
        key = (self.view, feed.count, w, h)
        if key != self._video_key:           # scale only when a new frame or a new window size arrives
            frame = feed.surface()
            if frame is not None:
                fw, fh = frame.get_size()
                scale = max(w / fw, h / fh)      # fill the window; the edges are cropped
                self._video = pygame.transform.scale(frame, (int(fw * scale), int(fh * scale)))
            else:
                self._video = None
            self._video_key = key
        self.screen.fill((14, 16, 20))
        if time.time() < self.lost_until:               # consequence: the link is gone, no picture
            self._text('NO VIDEO - LINK LOST', (w // 2, h // 2), anchor='center', font=self.big, colour=BAD)
            return
        if self._video is None:
            self._text('waiting for camera ...', (w // 2, h // 2), anchor='center')
            return
        self.screen.blit(self._video, self._video.get_rect(center=(w // 2, h // 2)))
        if self.rain:
            self.rain.draw(self.screen, time.time(), self.director.wind_state.speed)
        if self.noise and self.noise[0] <= time.time() < self.noise[1]:
            self._draw_interference(w, h)
        if self.view == 'fpv':
            cx, cy = w // 2, h // 2
            pygame.draw.line(self.screen, FG, (cx - 18, cy), (cx - 6, cy), 2)
            pygame.draw.line(self.screen, FG, (cx + 6, cy), (cx + 18, cy), 2)
            pygame.draw.line(self.screen, FG, (cx, cy - 18), (cx, cy - 6), 2)

    def _draw_interference(self, w, h):
        """D9: blur, static and torn lines over the picture; the flight display stays readable."""
        start, end = self.noise
        now = time.time()
        k = min(1.0, (now - start) / 0.2, (end - now) / 0.2)          # 0.2 s fade in and out
        quarter = pygame.transform.scale(self.screen, (max(1, w // 4), max(1, h // 4)))   # fast shrink first
        small = pygame.transform.smoothscale(quarter, (max(1, w // 28), max(1, h // 28)))
        blurred = pygame.transform.smoothscale(small, (w, h))
        blurred.set_alpha(int(255 * k))
        self.screen.blit(blurred, (0, 0))
        if self._noise_size != (w, h):
            tw, th = max(1, w // 3), max(1, h // 3)
            self._noise_tiles = []
            for _ in range(4):
                grey = np.random.randint(0, 256, (tw, th), dtype=np.uint8)
                tile = pygame.surfarray.make_surface(np.repeat(grey[:, :, None], 3, axis=2))
                self._noise_tiles.append(pygame.transform.scale(tile, (w, h)))
            self._noise_size = (w, h)
        tile = random.choice(self._noise_tiles)
        tile.set_alpha(int(185 * k))
        self.screen.blit(tile, (0, 0))
        for _ in range(4):                                            # torn horizontal bands
            y, bh = random.randrange(0, h), random.randrange(3, 24)
            band = self.screen.subsurface((0, min(y, h - bh), w, bh)).copy()
            self.screen.blit(band, (random.randrange(-60, 60), min(y, h - bh)))

    # -- layout: flight state top left, timer and next target top centre, link and battery top right,
    #    one alert banner below them, short confirmations below the centre, radio bottom right
    def _panel(self, rect, alpha=150, colour=(10, 12, 16)):
        surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (*colour, alpha), surf.get_rect(), border_radius=10)
        self.screen.blit(surf, rect.topleft)

    def _lines(self, lines, pos, anchor='topleft', alpha=150, pad=12, gap=4):
        """A panel holding several (text, font, colour) lines; returns its rectangle."""
        imgs = [(font or self.font).render(text, True, colour) for text, font, colour in lines]
        width = max(img.get_width() for img in imgs) + 2 * pad
        height = sum(img.get_height() for img in imgs) + gap * (len(imgs) - 1) + 2 * pad
        rect = pygame.Rect(0, 0, width, height)
        setattr(rect, anchor, pos)
        self._panel(rect, alpha)
        y = rect.top + pad
        for img in imgs:
            x = rect.centerx - img.get_width() // 2 if anchor in ('midtop', 'midbottom', 'center') else rect.left + pad
            self.screen.blit(img, (x, y))
            y += img.get_height() + gap
        return rect

    @staticmethod
    def _wrap(text, font, width):
        words, lines, line = text.split(), [], ''
        for word in words:
            trial = f'{line} {word}'.strip()
            if font.size(trial)[0] <= width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        return lines + ([line] if line else [])

    def _alert(self, now):
        """The single most important message, or None: (text, colour)."""
        s, f = self.mav.state, self.flight
        if f.sim_error:
            return 'SIMULATOR ERROR', BAD
        if f.crash_ended:
            return 'CRASH - THE FLIGHT HAS ENDED', BAD
        if f.flipped and not f.finished:
            how = (f'{BUTTONS[self.device]["restart"].upper()} TO RESTART' if self.session and self.restartable
                   else 'ESC TWICE TO END THE FLIGHT')
            return f'DRONE FLIPPED - {how}', BAD
        if self.descent_until is not None:
            return 'BATTERY CRITICAL - FORCED DESCENT', BAD
        if now < self.hold_until:
            return f'{self.hold_reason} - STICKS LOCKED ({self.hold_until - now:.0f} s)', (200, 90, 40)
        if 0 <= s.battery <= 15 and any(d.kind == 'D1' for d in self.distractions.active):
            return 'LOW BATTERY', BAD       # until it is acknowledged; the BAT readout stays red afterwards
        left = f.yard_time_left
        if left is not None:
            return f'LOAD DELIVERED - TAKE OFF: W or T  ({left:.0f} s)', (40, 150, 80)
        if f.notice and now - f.notice[1] < 6:
            return 'PX4: ' + f.notice[0], (240, 170, 60)
        if self.drill and s.armed and self._drill_complete():
            where = 'COME BACK AND LAND ON THE H PAD' if self.drill == 1 else 'LAND'
            return f'DRILL COMPLETE - {where}: {BUTTONS[self.device]["land"]}', (40, 150, 80)
        return None

    def _drill_complete(self):
        if self.drill == 1:
            return self.flight.tracker.next_gate is None
        return self.distractions.all_done and (self.coaching is None or self.coaching[3] != math.inf)

    def _draw_hud(self):
        w, h = self.screen.get_size()
        s, f, now = self.mav.state, self.flight, time.time()
        speed = math.hypot(s.velocity[0], s.velocity[1])

        # top left: flight state
        self._lines([(f'{s.mode}   {"ARMED" if s.armed else "DISARMED"}', self.font, ACCENT if s.armed else FG),
                     (f'ALT {s.height:5.1f} m   SPD {speed:4.1f} m/s', self.font, FG)], (16, 14))

        # top centre: timer, next target, gates
        t = now - f.t_armed if f.t_armed and not f.finished else 0
        nxt = f.tracker.next_gate
        target = f'GATE {nxt}' if nxt else ('DELIVERY  farm yard' if f.delivered_at is None and self.drill != 1
                                             else 'LAND  H')
        sign = f.signs.next_sign
        if not nxt and sign is not None and f.delivered_at is None:      # the sign route: the signs before the yard
            target = f'SIGN {sign.number}  PASS {"LEFT" if sign.side > 0 else "RIGHT"}'
        passed = sum(e.result == 'passed' for e in f.tracker.events)
        missed = sum(e.result == 'missed' for e in f.tracker.events)
        if f.sign_note:
            self.toast, f.sign_note = (f.sign_note[0], now), None
        clock = (f'{int(t // 60):02d}:{int(t % 60):02d}', self.small, DIM)
        if self.free:
            top = self._lines([clock, ('FREE FLIGHT', self.big, FG)], (w // 2, 14), anchor='midtop')
        else:
            top = self._lines([clock, (target, self.big, FG),
                               (f'passed {passed}   missed {missed}', self.small, BAD if missed else GOOD)],
                              (w // 2, 14), anchor='midtop')

        # top right: link, battery, view button
        blink = self.link.alarmed and int(now * 3) % 2 == 0
        link_colour = (BAD if blink else (255, 140, 120)) if self.link.alarmed else GOOD
        right = self._lines([(f'LINK {self.link.quality:3.0f}%' + ('  LOW' if self.link.alarmed else ''), self.font,
                              link_colour),
                             (f'BAT  {s.battery:3d}%' if s.battery >= 0 else 'BAT   --', self.font,
                              BAD if 0 <= s.battery <= 15 else FG),
                             (('VIEW FPV' if self.view == 'fpv' else 'VIEW 3RD') + '  [V]', self.small, DIM),
                             ('INPUT ' + ('PAD' if self.sticks.pad is not None else 'KEYS'), self.small, DIM)],
                            (w - 16, 14), anchor='topright')
        self.button = right

        # one alert banner below the top row
        alert = self._alert(now)
        if alert:
            text, colour = alert
            img = self.big.render(text, True, (255, 255, 255))
            rect = img.get_rect(midtop=(w // 2, top.bottom + 14)).inflate(36, 16)
            self._panel(rect, 210, colour)
            self.screen.blit(img, img.get_rect(center=rect.center))
            below = rect.bottom
        else:
            below = top.bottom

        # right edge: seconds left to answer the open event (asked for by the author, 13 Dec 2026)
        count = self.distractions.countdown(now) if not self.flight.finished else None
        if count:
            label, left = count
            colour = BAD if left <= 3 else ACCENT
            number = self.huge.render(str(max(1, math.ceil(left))), True, (255, 255, 255))
            caption = self.small.render(label, True, (255, 255, 255))
            rect = pygame.Rect(0, 0, max(number.get_width(), caption.get_width()) + 40,
                               number.get_height() + caption.get_height() + 22)
            rect.midright = (w - 16, int(h * 0.42))
            self._panel(rect, 215, tuple(int(c * 0.55) for c in colour))
            pygame.draw.rect(self.screen, colour, rect, 3, border_radius=10)
            self.screen.blit(caption, caption.get_rect(midtop=(rect.centerx, rect.top + 8)))
            self.screen.blit(number, number.get_rect(midbottom=(rect.centerx, rect.bottom - 6)))

        # training: what happened and which button answers it, or how the answer went
        if self.coaching and now > self.coaching[3]:
            self.coaching = None
        if self.coaching:
            title, text, colour, _ = self.coaching
            text = text() if callable(text) else text
            width = min(int(w * 0.8), 1000)
            rows = [(line, self.big, (255, 255, 255)) for line in self._wrap(title, self.big, width)]
            rows += [(line, self.font, (255, 255, 255)) for part in text.split('\n')
                     for line in self._wrap(part, self.font, width)]
            height = sum(font.get_height() + 4 for _, font, _ in rows) + 20
            rect = pygame.Rect(0, 0, max(font.size(line)[0] for line, font, _ in rows) + 48, height)
            rect.midtop = (w // 2, below + 14)
            self._panel(rect, 225, tuple(int(c * 0.55) for c in colour))
            pygame.draw.rect(self.screen, colour, rect, 3, border_radius=10)
            y = rect.top + 10
            for line, font, fg in rows:
                img = font.render(line, True, fg)
                self.screen.blit(img, img.get_rect(midtop=(w // 2, y)))
                y += font.get_height() + 4

        # short confirmations of the pilot's own actions, below the centre
        if self.toast and now - self.toast[1] < 2.0:
            self._lines([(self.toast[0], self.small, ACCENT)], (w // 2, int(h * 0.64)), anchor='midtop', alpha=170)

        self._draw_radio(w, h, now)
        if self.help:
            self._lines([('KEYS', self.small, DIM),
                         ('T take off    L land    W/S climb    A/D turn    arrows fly', self.small, FG),
                         ('Space acknowledge    F mark target    1 2 3 altitude band', self.small, FG),
                         ('V view    Enter full screen    M sound    R R restart    Esc Esc end flight    H hide', self.small, FG),
                         ('PAD  left stick climb/turn   right stick fly   Menu take off   View land', self.small, FG),
                         ('     RB/A acknowledge   LB/B mark target   D-pad down/left, right, up: band 1 2 3   Y view   X X restart', self.small, FG)],
                        (16, h - 16), anchor='bottomleft', alpha=190)
        else:
            self._lines([('H  keys', self.small, DIM)], (16, h - 16), anchor='bottomleft', alpha=110, pad=8)

    def _draw_radio(self, w, h, now):
        """Radio box, bottom right: the last three messages, wrapped; the newest call highlighted."""
        width = min(460, int(w * 0.38))
        inner = width - 24
        blocks = []
        for t, sender, text in list(self.radio.log)[-3:]:
            fresh = now - t < 8 and sender != 'YOU'
            colour = ACCENT if fresh else (FG if now - t < 30 else DIM)
            head = self.small.render(f'{time.strftime("%H:%M:%S", time.localtime(t))}  {sender}', True, DIM)
            body = [self.small.render(line, True, colour) for line in self._wrap(text, self.small, inner)]
            blocks.append((head, body))
        title = self.small.render('RADIO', True, DIM)
        height = 12 + title.get_height() + 6 + sum(
            hd.get_height() + 2 + sum(b.get_height() for b in body) + 8 for hd, body in blocks) + 4
        rect = pygame.Rect(w - 16 - width, h - 16 - height, width, height)
        self._panel(rect, 150)
        y = rect.top + 12
        self.screen.blit(title, (rect.left + 12, y))
        y += title.get_height() + 6
        for head, body in blocks:
            self.screen.blit(head, (rect.left + 12, y))
            y += head.get_height() + 2
            for img in body:
                self.screen.blit(img, (rect.left + 12, y))
                y += img.get_height()
            y += 8

    def _draw_summary(self, summary):
        w, h = self.screen.get_size()
        if self.session:
            # scores are shown only after the rating, so they do not colour it
            lines = ['FLIGHT COMPLETE', 'rate the flight in the session window']
            for i, line in enumerate(lines):
                self._text(line, (w // 2, h // 3 + i * 56), anchor='midtop', font=self.big if i == 0 else self.font)
            return
        lines = [
            'FLIGHT COMPLETE',
            f'gates passed {summary["gates_passed"]} of {summary["gates_total"]}',
            f'time {summary["flight_time_s"]:.1f} s' if summary['flight_time_s'] else '',
            f'mean distance from route {summary["route_dev_mean_m"]:.2f} m' if summary['route_dev_mean_m'] else '',
            f'impacts {summary["impacts"]}   landed on pad {"yes" if summary["landed_on_pad"] else "no"}',
            f'radio and alarms answered {summary["distractions_success"]} of {summary["distractions_presented"]}',
            'press Esc to close',
        ]
        for i, line in enumerate(l for l in lines if l):
            self._text(line, (w // 2, h // 4 + i * 46), anchor='midtop', font=self.big if i == 0 else self.font)

    # -- main loop
    def run(self, finish):
        """finish() is called once when the flight ends and returns the summary to show."""
        clock = pygame.time.Clock()
        summary, t_summary = None, None
        while not self.done:
            dt = clock.tick(SEND_HZ) / 1000
            self.screen = pygame.display.get_surface()      # its size changes with full screen and resizing
            for e in pygame.event.get():
                self._log_input(e)
                if e.type == pygame.QUIT:
                    self.done = True
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        # in a session an armed flight ends only on a second Esc within 2 s
                        if self.session and self.mav.state.armed and time.time() - self._escape_at > 2:
                            self._escape_at = time.time()
                            self.toast = ('PRESS ESC AGAIN TO END THE FLIGHT', time.time())
                        else:
                            self.done = True
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.toggle_fullscreen()
                    elif e.key == pygame.K_m:
                        on = self.sound.toggle()
                        self.flight.recorder.event('sound', on=on)
                        self.toast = ('SOUND ON' if on else 'SOUND OFF', time.time())
                    elif e.key == pygame.K_v:
                        self.toggle_view()
                    elif e.key == pygame.K_h:
                        self.help = not self.help
                    elif e.key == pygame.K_t:
                        self.mav.takeoff()
                    elif e.key == pygame.K_l:
                        self.mav.land()
                    elif e.key == pygame.K_p:
                        self.mav.position_mode()
                    elif e.key == pygame.K_r and summary is None:
                        self.ask_restart()
                    elif e.key in KEY_ACTIONS and summary is None:
                        self.action(KEY_ACTIONS[e.key])
                elif e.type == pygame.MOUSEBUTTONDOWN and self.button.collidepoint(e.pos):
                    self.toggle_view()
                elif e.type == pygame.CONTROLLERDEVICEADDED and self.sticks.pad is None:
                    self.sticks.connect(e.device_index)
                    self.flight.recorder.event('input', device=self.sticks.device)
                    self.toast = ('GAMEPAD CONNECTED', time.time())
                elif e.type == pygame.CONTROLLERDEVICEREMOVED and self.sticks.lost(e.instance_id):
                    self.flight.recorder.event('input', device=self.sticks.device)
                    self.toast = ('GAMEPAD LOST - KEYBOARD CONTROL', time.time())
                elif e.type == pygame.CONTROLLERBUTTONDOWN:
                    if e.button == pygame.CONTROLLER_BUTTON_Y:
                        self.toggle_view()
                    elif e.button == pygame.CONTROLLER_BUTTON_START:
                        self.mav.takeoff()
                    elif e.button == pygame.CONTROLLER_BUTTON_BACK:
                        self.mav.land()
                    elif e.button == pygame.CONTROLLER_BUTTON_X and summary is None:
                        self.ask_restart()
                    elif e.button in PAD_ACTIONS and summary is None:
                        self.action(PAD_ACTIONS[e.button])

            now = time.time()
            self.mav.poll()
            sticks = self.sticks.update(dt)             # the pilot's input, always logged
            locked = now < self.hold_until or self.descent_until is not None
            self.mav.sticks(*((0.0, 0.0, 0.0, 0.0) if locked else sticks))
            s = self.mav.state
            if self.descent_until is not None and (now > self.descent_until or s.height < FORCED_DESCENT_FLOOR):
                self.descent_until = None
                self.mav.position_mode()                # control returns to the pilot
            if summary is None:
                if s.mode == 'LOITER' and s.armed and self.flight.t_armed and self.descent_until is None:
                    self.mav.position_mode()        # after the automatic takeoff, hand over to the pilot
                if s.mode == 'POSCTL' and s.armed:
                    self.distractions.begin(now)
                    if self.drill and not self._drill_intro:
                        self._drill_intro = True
                        self.coaching = (*DRILL_TITLES[self.drill], ACCENT, now + 9.0)
                self.flight.step(sticks, self.director.wind_state, self.view)
                if self.flight.just_delivered:
                    self.flight.just_delivered = False
                    if s.mode != 'POSCTL':
                        self.mav.position_mode()    # after a landing in Land mode, back to manual flight
                if self.flight.end_requested and s.armed and now - self._disarm_sent > 1:
                    # the flight ends after landing (PX4's auto-disarm is off); a flipped drone is not
                    # 'landed' for PX4, so the end after a crash is forced
                    self.mav.disarm(force=self.flight.crash_ended)
                    self._disarm_sent = now
                speed = math.hypot(s.velocity[0], s.velocity[1])
                self.distractions.update(now, {
                    'x': round(float(s.position[0]), 2), 'y': round(float(s.position[1]), 2),
                    'z': round(float(s.position[2]), 2), 'height': round(s.height, 2), 'speed': round(speed, 2),
                    'next_gate': self.flight.tracker.next_gate or 0, 'view': self.view}, self.flight.progress)
                if self.flight.sim_error:
                    self.toast = ('SIMULATOR ERROR - THE FLIGHT IS STOPPED', now)
                    self.done = True
                # after a crash the flight is closed even if PX4 refuses to disarm the flipped drone
                if self.flight.finished or (self.flight.crash_ended and now - self.flight.crash_ended_at > 4):
                    summary, t_summary = finish(), now
            elif self.session and now - t_summary > 2.5:
                self.done = True
            self.radio.update()
            self.link.update(dt)
            self.sound.update(dt, s.armed and not self.flight.finished, s.landed == 1,
                              max(abs(s.attitude[0]), abs(s.attitude[1])), sticks[2], self.radio.speaking)
            if self.flight.impacts > self._impacts_heard:
                self._impacts_heard = self.flight.impacts
                thing, material, distance = self.sound.impact(s.position, s.accel, s.height)
                self.flight.recorder.event('impact_object', object=thing, material=material,
                                           distance=None if distance is None else round(distance, 2))
            self._draw_video()
            self._draw_hud()
            if self.briefing and self.flight.t_armed is None:
                self._draw_briefing()
            if summary:
                self._draw_summary(summary)
            pygame.display.flip()
        self.radio.stop()
        self.sound.stop()
        pygame.quit()
        return summary
