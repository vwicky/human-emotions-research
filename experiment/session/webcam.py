"""Webcam capture for a session: lossless video (FFV1, 640x480, 30 fps) and a time for every frame.

Decided 10 Dec 2026: the video is lossless, because codec compression is one of the main threats to
the pulse signal from the face (notes/surveys/pulse-accuracy.md); all signals are extracted
afterwards. Changed 16 Dec 2026: one file per session as before, but frames are written only during
the rest and the flights; between them the recording is paused (pause_recording, resume_recording),
so a break of any length adds nothing to the file. The pauses show as gaps in the frame times.

Two threads: the capture thread reads frames and stamps them with the host clock on arrival
(the clock of the flight logs); the writer thread encodes them, so a slow encode never delays
a read. frames.csv lists every written frame with its capture number and host time, so dropped
or late frames are visible.
"""
import csv
import queue
import threading
import time

import cv2
import numpy as np

WIDTH, HEIGHT, FPS = 640, 480, 30
FOURCC = 'FFV1'
QUEUE_FRAMES = 300           # 10 s of frames may wait for the encoder before frames are dropped


class Webcam:
    def __init__(self, index=0):
        self.index = index
        self.cap = None
        self.running = False
        self.latest = None               # (frame, host_time, capture_number)
        self.lock = threading.Lock()
        self.count = 0
        self.times = []                  # arrival times of the last frames, for the rate
        self.queue = None
        self.paused = False              # recording, but no frames are written (between flights)
        self.writer_thread = None
        self.stats = None

    # ------------------------------------------------------------ capture
    def open(self):
        self.cap = cv2.VideoCapture(self.index, cv2.CAP_AVFOUNDATION)
        if not self.cap.isOpened():
            self.cap = None
            return False
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, FPS)
        self.running = True
        self.thread = threading.Thread(target=self._capture, daemon=True)
        self.thread.start()
        return True

    def _capture(self):
        while self.running:
            ok, frame = self.cap.read()
            now = time.time()
            if not ok:
                time.sleep(0.01)
                continue
            if frame.shape[1] != WIDTH or frame.shape[0] != HEIGHT:
                frame = cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
            self.count += 1
            with self.lock:
                self.latest = (frame, now, self.count)
                self.times = (self.times + [now])[-60:]
            q = self.queue
            if q is not None and not self.paused:
                try:
                    q.put_nowait((self.count, now, frame))
                except queue.Full:
                    self.stats['dropped'] += 1

    def frame(self):
        with self.lock:
            return self.latest

    @property
    def rate(self):
        with self.lock:
            t = self.times
        return (len(t) - 1) / (t[-1] - t[0]) if len(t) > 10 and t[-1] > t[0] else 0.0

    def close(self):
        self.stop_recording()
        self.running = False
        if self.cap is not None:
            self.thread.join(2)
            self.cap.release()
            self.cap = None

    # ------------------------------------------------------------ recording
    def start_recording(self, video_path, frames_path):
        writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*FOURCC), FPS, (WIDTH, HEIGHT))
        if not writer.isOpened():
            raise RuntimeError(f'cannot write {video_path}')
        self.stats = {'file': str(video_path), 'frames': 0, 'dropped': 0, 'started': time.time(),
                      'recorded_s': 0.0, 'pauses': 0}
        self.paused = False
        self._span = time.time()            # start of the stretch being written
        q = queue.Queue(maxsize=QUEUE_FRAMES)
        self.writer_thread = threading.Thread(target=self._write, args=(q, writer, frames_path), daemon=True)
        self.writer_thread.start()
        self.queue = q

    def _write(self, q, writer, frames_path):
        with open(frames_path, 'w', newline='') as fh:
            rows = csv.writer(fh)
            rows.writerow(['frame', 'capture_number', 'host_time'])
            while True:
                item = q.get()
                if item is None:
                    break
                number, t, frame = item
                writer.write(frame)
                rows.writerow([self.stats['frames'], number, f'{t:.4f}'])
                self.stats['frames'] += 1
                if self.stats['frames'] % FPS == 0:
                    fh.flush()                  # a crash loses at most a second of frame times
        writer.release()

    def pause_recording(self):
        """Stops writing frames and keeps the file open. True if the recording was running."""
        if self.queue is None or self.paused:
            return False
        self.paused = True
        self.stats['recorded_s'] += time.time() - self._span
        self.stats['pauses'] += 1
        return True

    def resume_recording(self):
        """Writes frames again after a pause. True if the recording was paused."""
        if self.queue is None or not self.paused:
            return False
        self._span = time.time()
        self.paused = False
        return True

    def stop_recording(self):
        """Finishes the file and returns the recording statistics (None if not recording)."""
        q = self.queue
        if q is None:
            return None
        if not self.paused:
            self.stats['recorded_s'] += time.time() - self._span
        self.paused = False
        self.queue = None
        q.put(None)                         # waits for the encoder to empty the queue
        self.writer_thread.join()
        s = self.stats
        s['ended'] = time.time()
        s['duration_s'] = round(s['ended'] - s['started'], 1)
        s['recorded_s'] = round(s['recorded_s'], 1)         # without the pauses
        s['mean_fps'] = round(s['frames'] / s['recorded_s'], 2) if s['recorded_s'] else 0
        return s

    @property
    def recording(self):
        """A file is open (frames are written only while it is not paused)."""
        return self.queue is not None

    @property
    def writing(self):
        return self.queue is not None and not self.paused


# ---------------------------------------------------------------- camera list

def cameras():
    """[(opencv_index, name)]. OpenCV 4 numbers the AVFoundation cameras in the order of their
    unique IDs, not in the system order, so an iPhone (Continuity Camera) can come before the
    built-in camera; the list is rebuilt the same way to show names."""
    try:
        import AVFoundation as AV
        devices = AV.AVCaptureDevice.devicesWithMediaType_(AV.AVMediaTypeVideo)
        ordered = sorted(devices, key=lambda d: str(d.uniqueID()))
        return [(i, str(d.localizedName())) for i, d in enumerate(ordered)]
    except Exception:
        return [(i, f'Camera {i}') for i in range(3)]


def default_camera(cams):
    """The built-in camera: the experiment uses the computer's own camera, not a phone."""
    for index, name in cams:
        if 'macbook' in name.lower() or 'facetime' in name.lower():
            return index
    for index, name in cams:
        if 'iphone' not in name.lower():
            return index
    return cams[0][0] if cams else 0


# ---------------------------------------------------------------- camera check

_faces = None


def check_frame(frame):
    """Face box, its width in pixels and its mean brightness (0 to 255), for the camera check."""
    global _faces
    if _faces is None:
        _faces = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    found = _faces.detectMultiScale(grey, scaleFactor=1.15, minNeighbors=5, minSize=(60, 60))
    if len(found) == 0:
        return None
    x, y, w, h = max(found, key=lambda r: r[2] * r[3])
    return {'box': (int(x), int(y), int(w), int(h)), 'width': int(w),
            'brightness': float(np.mean(grey[y:y + h, x:x + w]))}
