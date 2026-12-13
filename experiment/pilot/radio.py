"""Radio panel (spoken and shown calls from mission control) and the radio link indicator.

Calls are spoken with the system voice (macOS `say`; without it the calls are shown only) after
a short squelch noise, like a push-to-talk radio, and kept in a message log on screen.
"""
from collections import deque
import random
import shutil
import subprocess
import time

import numpy as np
import pygame

VOICE = 'Samantha'          # English system voice on macOS
RATE = 185                  # words per minute
SAMPLE_RATE = 22050


def _sound(samples):
    data = (np.clip(samples, -1, 1) * 32767 * 0.5).astype(np.int16)
    return pygame.sndarray.make_sound(np.column_stack([data, data]))


def _squelch():
    t = np.arange(int(0.12 * SAMPLE_RATE)) / SAMPLE_RATE
    noise = np.random.default_rng(0).normal(0, 0.35, t.size)
    return _sound(noise * np.exp(-t * 18))


def _beep(freq=880.0, length=0.15):
    t = np.arange(int(length * SAMPLE_RATE)) / SAMPLE_RATE
    return _sound(np.sin(2 * np.pi * freq * t) * np.minimum(1, (length - t) * 40))


class Radio:
    def __init__(self, recorder):
        self.recorder = recorder
        self.log = deque(maxlen=6)              # (time, sender, text)
        self.queue = deque()
        self.speaker = None
        self.has_voice = shutil.which('say') is not None
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, channels=2)
            self.squelch, self.beep = _squelch(), _beep()
        except pygame.error:
            self.squelch = self.beep = None

    def call(self, text, sender='CONTROL'):
        """A call from mission control: shown at once, spoken in turn."""
        now = time.time()
        self.log.append((now, sender, text))
        self.queue.append(text)
        self.recorder.event('radio_call', sender=sender, text=text)

    def reply(self, text):
        self.log.append((time.time(), 'YOU', text))
        self.recorder.event('radio_reply', text=text)

    def update(self):
        if self.speaker is not None and self.speaker.poll() is None:
            return
        self.speaker = None
        if self.queue:
            text = self.queue.popleft()
            if self.squelch:
                self.squelch.play()
            if self.has_voice:
                self.speaker = subprocess.Popen(['say', '-v', VOICE, '-r', str(RATE), text],
                                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    @property
    def speaking(self):
        return self.speaker is not None and self.speaker.poll() is None

    def stop(self):
        if self.speaker is not None and self.speaker.poll() is None:
            self.speaker.terminate()


class LinkIndicator:
    """Radio link quality as a ground station shows it: normally 85 to 98 %, low and red in an alarm."""

    def __init__(self, beep):
        self.beep = beep
        self.quality = 95.0
        self.alarmed = False
        self._last_beep = 0.0

    def alarm(self, on):
        self.alarmed = on

    def update(self, dt):
        target = random.uniform(20, 32) if self.alarmed else random.uniform(85, 98)
        self.quality += (target - self.quality) * min(1.0, dt * 2)
        now = time.time()
        if self.alarmed and self.beep and now - self._last_beep > 2.0:
            self.beep.play()
            self._last_beep = now
