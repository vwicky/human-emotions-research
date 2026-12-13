"""Session window: participant plan, sleepiness rating, rest recording, flights and ratings.

    experiment/.venv/bin/python experiment/session/app.py

For every flight the window starts PX4 and Gazebo on the flight's world (without the Gazebo
window), runs the pilot console (fly.py) in session mode, and asks the stress and NASA-TLX
ratings when the pilot window closes. While the pilot rates, the next world is already starting.
Everything goes to recordings/<participant>/ (see protocol.py); session_<n>.jsonl keeps the
times of the rest, flights and ratings on the host clock, the same clock as the flight logs.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import cv2
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox, QFrame, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPushButton, QRadioButton,
    QScrollArea, QSlider, QStackedWidget, QStyle, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

EXPERIMENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXPERIMENT))

from session import protocol  # noqa: E402
from session.simulator import Simulator, open_qgc, qgc_running  # noqa: E402
from session.webcam import HEIGHT, WIDTH, Webcam, cameras, check_frame, default_camera  # noqa: E402
from sim import course  # noqa: E402

RECORDINGS = EXPERIMENT.parent / 'recordings'
POLL_MS = 500

ACCENT = '#ff961e'
STYLE = f"""
* {{ font-family: 'SF Pro Text', 'Helvetica Neue', 'Segoe UI', sans-serif; font-size: 15px; color: #e8ebf0; }}
QMainWindow, QWidget#page {{ background: #12151a; }}
QLabel#title {{ font-size: 28px; font-weight: 600; }}
QLabel#subtitle {{ font-size: 17px; color: #9aa1ab; }}
QLabel#dim {{ color: #8a919b; }}
QLabel#status {{ font-size: 17px; color: {ACCENT}; }}
QLabel#big {{ font-size: 44px; font-weight: 600; }}
QFrame#card {{ background: #1b1f26; border: 1px solid #262b34; border-radius: 12px; }}
QPushButton {{ background: #252a33; border: 1px solid #323844; border-radius: 8px; padding: 9px 18px; }}
QPushButton:hover {{ background: #2d333e; }}
QPushButton:disabled {{ color: #5c636e; background: #1b1f26; }}
QPushButton#primary {{ background: {ACCENT}; color: #14110c; border: none; font-weight: 600; }}
QPushButton#primary:hover {{ background: #ffa940; }}
QPushButton#primary:disabled {{ background: #4a3a26; color: #8b7a63; }}
QPushButton#kss {{ text-align: left; padding: 11px 16px; }}
QPushButton#kss:checked {{ background: {ACCENT}; color: #14110c; }}
QComboBox {{ background: #1b1f26; border: 1px solid #323844; border-radius: 8px; padding: 7px 10px; min-width: 140px; }}
QComboBox QAbstractItemView {{ background: #1b1f26; selection-background-color: #2d333e; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 18px; height: 18px; }}
QTableWidget {{ background: #1b1f26; border: 1px solid #262b34; border-radius: 10px; gridline-color: #262b34; }}
QHeaderView::section {{ background: #1b1f26; color: #8a919b; border: none; border-bottom: 1px solid #262b34; padding: 6px; }}
QTableWidget::item {{ padding: 4px; }}
QScrollArea {{ border: none; background: transparent; }}
QSlider::groove:horizontal {{ height: 6px; background: #2a303a; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: #2a303a; border-radius: 3px; }}
QSlider::handle:horizontal {{ width: 22px; height: 22px; margin: -8px 0; border-radius: 11px; background: {ACCENT}; }}
QSlider[touched="false"]::handle:horizontal {{ background: transparent; border: none; }}
"""


def label(text, name=None, wrap=False):
    w = QLabel(text)
    if name:
        w.setObjectName(name)
    w.setWordWrap(wrap)
    return w


def button(text, primary=False):
    b = QPushButton(text)
    if primary:
        b.setObjectName('primary')
    b.setCursor(Qt.PointingHandCursor)
    return b


def page():
    w = QWidget()
    w.setObjectName('page')
    lay = QVBoxLayout(w)
    lay.setContentsMargins(48, 36, 48, 36)
    lay.setSpacing(14)
    return w, lay


def card():
    f = QFrame()
    f.setObjectName('card')
    lay = QVBoxLayout(f)
    lay.setContentsMargins(22, 18, 22, 18)
    lay.setSpacing(10)
    return f, lay


# ---------------------------------------------------------------- rating slider

class ClickSlider(QSlider):
    """A click anywhere on the groove puts the handle there. No handle is drawn until the first
    click, so an unanswered scale does not suggest a middle value."""

    def __init__(self):
        super().__init__(Qt.Horizontal)
        self.setRange(0, 20)                 # 0 to 100 in steps of 5, the NASA-TLX scale
        self.setValue(10)
        self.touched = False
        self.setProperty('touched', False)
        self.setCursor(Qt.PointingHandCursor)
        self.on_touch = []                   # callbacks after every touch

    def _touch(self):
        if not self.touched:
            self.touched = True
            self.setProperty('touched', True)
            self.style().unpolish(self)
            self.style().polish(self)
        for callback in self.on_touch:
            callback()

    def mousePressEvent(self, event):
        span = self.width() - 22
        value = QStyle.sliderValueFromPosition(self.minimum(), self.maximum(),
                                               int(event.position().x()) - 11, span)
        self.setValue(value)
        self._touch()
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        super().keyPressEvent(event)
        self._touch()


class RatingRow(QWidget):
    def __init__(self, key, title, question, low, high):
        super().__init__()
        self.key = key
        lay = QGridLayout(self)
        lay.setContentsMargins(0, 6, 0, 6)
        lay.setVerticalSpacing(4)
        head = label(f'<b>{title}</b>&nbsp;&nbsp;<span style="color:#9aa1ab">{question}</span>', wrap=True)
        self.value = label('', 'status')
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.value.setMinimumWidth(48)
        self.slider = ClickSlider()
        self.slider.valueChanged.connect(self._show)
        self.slider.on_touch.append(self._show)
        lay.addWidget(head, 0, 0, 1, 3)
        lay.addWidget(self.slider, 1, 0, 1, 3)
        lay.addWidget(label(low, 'dim'), 2, 0)
        lay.addWidget(label(high, 'dim'), 2, 2, Qt.AlignRight)
        lay.addWidget(self.value, 0, 3, 2, 1)
        lay.setColumnStretch(1, 1)

    def _show(self):
        if self.slider.touched:
            self.value.setText(str(self.get()))

    def get(self):
        return self.slider.value() * 5


# ---------------------------------------------------------------- rest screen

class RestView(QWidget):
    """Fixation cross and a small countdown."""

    def __init__(self):
        super().__init__()
        self.remaining = 0
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet('background: #12151a;')

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(QPen(QColor('#e8ebf0'), 4))
        p.drawLine(w // 2 - 22, h // 2, w // 2 + 22, h // 2)
        p.drawLine(w // 2, h // 2 - 22, w // 2, h // 2 + 22)
        p.setPen(QColor('#5c636e'))
        p.setFont(QFont('Helvetica Neue', 15))
        m, s = divmod(max(0, int(round(self.remaining))), 60)
        p.drawText(QRectF(0, h - 120, w, 30), Qt.AlignCenter,
                   f'Sit still, relax and look at the cross. Breathe normally.   {m}:{s:02d}')


# ---------------------------------------------------------------- main window

TASK = ('<b>Task.</b> Take off and fly through gates 1 to 12 in order. Gate 4 stands inside a barn: fly in '
        'through one door and out through the other. Pass the slalom poles on alternating sides. Gate 9 stands '
        'in an alley between two sheds. Then deliver the load: land on the yellow DROP pad in the farm yard, wait '
        'until DELIVERED shows (3 s), take off and land on the H pad. Answer the radio and the alarms.<br><br>')
DRILL_TASKS = {
    1: ('<b>Drill 1: flying.</b> Take off, fly through gates 1 to 3, turn back and land on the H pad. '
        'Nothing else happens in this drill.<br><br>'),
    2: ('<b>Drill 2: alarms.</b> Keep flying the gates. Three kinds of alarm appear: the link alarm (top right, '
        'beeping), video interference and the low battery warning. All three are answered with the acknowledge '
        'button. The first alarms come with a hint on the screen, the later ones without. An alarm that is not '
        'answered costs you the picture or the control for a few seconds. When the drill is complete, land.<br><br>'),
    3: ('<b>Drill 3: radio.</b> Keep flying the gates. Control calls you: report your altitude band (the altitude '
        'is shown top left), hold position (let go of the sticks until Control says resume), and skip a closed '
        'gate (fly around it). The first calls come with a hint. When the drill is complete, land.<br><br>'),
    4: ('<b>Drill 4: targets.</b> Keep flying the gates. A pink ball appears ahead for a few seconds: mark it '
        'with the target button while you can see it. When the drill is complete, land.<br><br>'),
}
CONTROLS = ('<b>Gamepad.</b> Left stick climb and turn · right stick fly · Menu take off · View land · '
            'RB (or A) acknowledge · LB (or B) mark target · D-pad down, right, up altitude band below 3 m, '
            '3 to 5 m, above 5 m · Y first-person or chase view<br><br>'
            '<b>Keys.</b> T take off · L land · arrows fly · W, S climb · A, D turn · Space acknowledge · '
            'F mark target · 1, 2, 3 altitude band · V view<br><br>'
            'The window closes by itself after landing. After a crash, X twice (keyboard: R twice) restarts the '
            'flight from the start pad. Esc twice ends a flight early.')


class SessionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Flight session')
        self.resize(980, 860)
        self.participant = None
        self.session = None
        self.current = None              # PlannedFlight being flown or rated
        self.folder = None
        self.fly = None                  # pilot console process
        self.fly_log = None
        self.sim = Simulator(RECORDINGS / 'sim.log')
        self.sim_flight = None           # flight number the running simulator was started for
        self.rest_end = None
        self.rating_shown = None

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.pages = {}
        self.cam = None
        self.check = None
        for name in ('home', 'camera', 'kss', 'rest', 'flight', 'rating', 'result', 'done'):
            builder = getattr(self, f'_build_{name}')
            self.pages[name] = builder()
            self.stack.addWidget(self.pages[name])
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(POLL_MS)
        self.preview_timer = QTimer(self)
        self.preview_timer.timeout.connect(self._preview)
        self._refresh_home()

    def show_page(self, name):
        self.stack.setCurrentWidget(self.pages[name])

    # ------------------------------------------------------------ home
    def _build_home(self):
        w, lay = page()
        lay.addWidget(label('Flight session', 'title'))
        lay.addWidget(label('UAV operator experiment: training drills and practice flights, then measured flights '
                            'in triplets with ratings after every flight.', 'subtitle', wrap=True))
        c, cl = card()
        row = QHBoxLayout()
        row.addWidget(label('Participant'))
        self.who = QComboBox()
        self.who.setEditable(True)
        self.who.currentTextChanged.connect(self._refresh_home)
        row.addWidget(self.who)
        row.addStretch(1)
        cl.addLayout(row)
        self.new_box = QWidget()
        nl = QVBoxLayout(self.new_box)
        nl.setContentsMargins(0, 4, 0, 0)
        nl.addWidget(label('New participant: choose the plan and confirm consent. The flight order is drawn once.',
                           'dim', wrap=True))
        self.profile = QButtonGroup(self)
        for i, (key, prof) in enumerate(protocol.PROFILES.items()):
            r = QRadioButton(prof['label'])
            r.setProperty('profile', key)
            r.setChecked(i == 0)
            self.profile.addButton(r)
            nl.addWidget(r)
        self.consent = QCheckBox('The participant has read the information sheet and signed the consent form '
                                 '(silent webcam video, kept on this computer only)')
        nl.addWidget(self.consent)
        self.create = button('Create plan', primary=True)
        self.create.clicked.connect(self._create)
        nl.addWidget(self.create, alignment=Qt.AlignLeft)
        cl.addWidget(self.new_box)
        lay.addWidget(c)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(['Flight', 'Session', 'Phase', 'Course', 'Level',
                                              'Gates', 'Time, s', 'Stress'])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        lay.addWidget(self.table, 1)
        lay.addWidget(label('The level of a flight is shown only after it is flown.', 'dim'))
        row = QHBoxLayout()
        self.plan_info = label('', 'dim')
        row.addWidget(self.plan_info)
        row.addStretch(1)
        self.start = button('Start session', primary=True)
        self.start.clicked.connect(self._start_session)
        row.addWidget(self.start)
        lay.addLayout(row)
        return w

    def _refresh_home(self):
        if self.who.count() == 0:
            self.who.blockSignals(True)
            self.who.addItems(protocol.participants(RECORDINGS) or ['P00'])
            self.who.blockSignals(False)
        current = self.who.currentText().strip()
        self.participant = protocol.Participant(RECORDINGS, current) if current else None
        has_plan = bool(self.participant and self.participant.plan)
        self.new_box.setVisible(bool(current) and not has_plan)
        self.table.setRowCount(0)
        self.start.setEnabled(False)
        self.plan_info.setText('')
        if not has_plan:
            return
        p = self.participant
        flights = p.flights
        self.table.setRowCount(len(flights))
        for r, f in enumerate(flights):
            folder = p.result(f.flight)
            summary, ratings = {}, {}
            if folder:
                if (folder / 'summary.json').exists():
                    summary = json.loads((folder / 'summary.json').read_text())
                if (folder / 'ratings.json').exists():
                    ratings = json.loads((folder / 'ratings.json').read_text())
            cells = [str(f.flight), str(f.session), f.title, f.course.upper(),
                     f.level if folder or f.phase == 'drill' else '·',
                     f'{summary.get("gates_passed", "")}' if folder else '',
                     f'{summary["flight_time_s"]:.0f}' if summary.get('flight_time_s') else '',
                     str(ratings.get('stress', ''))]
            for c, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignCenter)
                if folder:
                    item.setForeground(QColor('#8a919b'))
                self.table.setItem(r, c, item)
        nxt = p.next_flight()
        done = sum(p.done(f.flight) for f in flights)
        self.plan_info.setText(f'{done} of {len(flights)} flights done · plan drawn {p.plan["created"][:10]}')
        if nxt:
            self.start.setText(f'Start session {nxt.session} of {p.plan["sessions"]}')
            self.start.setEnabled(True)
        else:
            self.start.setText('All sessions done')

    def _create(self):
        if not self.consent.isChecked():
            QMessageBox.warning(self, 'Consent', 'Consent must be confirmed before the plan is created.')
            return
        profile = self.profile.checkedButton().property('profile')
        name = self.who.currentText().strip()
        self.participant = protocol.Participant(RECORDINGS, name)
        self.participant.create(profile, {'confirmed': True,
                                          'time': time.strftime('%Y-%m-%dT%H:%M:%S')})
        if self.who.findText(name) < 0:
            self.who.addItem(name)
        self._refresh_home()

    # ------------------------------------------------------------ session flow
    def _start_session(self):
        p = self.participant
        self.session = p.next_session()
        p.log(self.session, 'session_start', participant=p.id)
        open_qgc()
        self.current = p.next_flight(self.session)
        self._start_sim(self.current)            # warms up during the camera check, KSS and rest
        self._show_camera()

    # ------------------------------------------------------------ camera check
    def _build_camera(self):
        w, lay = page()
        lay.addWidget(label('Camera check', 'title'))
        lay.addWidget(label('The whole session is recorded as silent, lossless video on this computer. '
                            'Sit as you will sit when flying.', 'subtitle', wrap=True))
        row = QHBoxLayout()
        self.preview = QLabel()
        self.preview.setFixedSize(WIDTH, HEIGHT)
        self.preview.setStyleSheet('background: #0b0d10; border-radius: 10px;')
        self.preview.setAlignment(Qt.AlignCenter)
        row.addWidget(self.preview)
        side = QVBoxLayout()
        side.addWidget(label('Camera'))
        self.cam_pick = QComboBox()
        self.cam_pick.currentIndexChanged.connect(self._open_camera)
        side.addWidget(self.cam_pick)
        self.check_text = label('', wrap=True)
        self.check_text.setMinimumWidth(220)
        side.addWidget(self.check_text)
        side.addStretch(1)
        row.addLayout(side, 1)
        lay.addLayout(row)
        lay.addWidget(label('Good: the face is in the middle, about a third of the picture wide, evenly lit '
                            'from the front, no window or lamp behind. Keep the light the same for the whole '
                            'session.', 'dim', wrap=True))
        lay.addStretch(1)
        buttons = QHBoxLayout()
        skip = button('Continue without video')
        skip.clicked.connect(lambda: self._camera_done(False))
        buttons.addWidget(skip)
        buttons.addStretch(1)
        self.cam_next = button('Continue', primary=True)
        self.cam_next.clicked.connect(lambda: self._camera_done(True))
        buttons.addWidget(self.cam_next)
        lay.addLayout(buttons)
        return w

    def _show_camera(self):
        self.show_page('camera')
        cams = cameras()
        self.cam_pick.blockSignals(True)
        self.cam_pick.clear()
        for index, name in cams:
            self.cam_pick.addItem(name, index)
        self.cam_pick.setCurrentIndex(max(0, self.cam_pick.findData(default_camera(cams))))
        self.cam_pick.blockSignals(False)
        self._open_camera()
        self.preview_timer.start(66)

    def _open_camera(self):
        if self.cam is not None:
            self.cam.close()
        self.cam = Webcam(self.cam_pick.currentData())
        self.check, self._check_at = None, 0.0
        if not self.cam.open():
            self.cam = None
            self.preview.setText('No picture from this camera.\nAllow camera access for the app that started\n'
                                 'this window (System Settings, Privacy & Security, Camera).')
        self.cam_next.setEnabled(self.cam is not None)

    def _preview(self):
        if self.cam is None:
            self.check_text.setText('')
            return
        item = self.cam.frame()
        if item is None:
            return
        frame = item[0].copy()
        if time.time() - self._check_at > 0.3:
            self.check, self._check_at = check_frame(frame), time.time()
        c = self.check
        if c:
            x, y, w, h = c['box']
            cv2.rectangle(frame, (x, y), (x + w, y + h), (30, 150, 255), 2)
        image = QImage(frame.data, WIDTH, HEIGHT, 3 * WIDTH, QImage.Format_BGR888)
        self.preview.setPixmap(QPixmap.fromImage(image))
        lines = [f'{self.cam.rate:.0f} frames/s']
        if c is None:
            lines.append('<span style="color:#ff6b5e">No face found</span>')
        else:
            size = 'good' if 120 <= c['width'] <= 330 else ('too small, move closer' if c['width'] < 120
                                                             else 'too large, move back')
            light = 'good' if 70 <= c['brightness'] <= 190 else ('too dark' if c['brightness'] < 70
                                                                 else 'too bright')
            lines += [f'Face width {c["width"]} px: {size}', f'Face brightness {c["brightness"]:.0f}: {light}']
        self.check_text.setText('<br>'.join(lines))

    def _camera_done(self, with_video):
        self.preview_timer.stop()
        info = {'with_video': with_video}
        if with_video and self.cam is not None:
            info.update(camera=self.cam_pick.currentText(), camera_index=self.cam.index, rate=round(self.cam.rate, 1),
                        face_width=self.check['width'] if self.check else None,
                        face_brightness=round(self.check['brightness'], 1) if self.check else None)
        elif self.cam is not None:
            self.cam.close()
            self.cam = None
        self.participant.log(self.session, 'camera_check', **info)
        self._ask_kss('start')

    def _ask_kss(self, when):
        self.kss_when = when
        self.kss_title.setText('Before the flights' if when == 'start' else 'After the flights')
        for b in self.kss_buttons.buttons():
            b.setChecked(False)
        self.kss_next.setEnabled(False)
        self.show_page('kss')

    def _build_kss(self):
        w, lay = page()
        self.kss_title = label('', 'title')
        lay.addWidget(self.kss_title)
        lay.addWidget(label('How sleepy have you felt during the last 5 minutes?', 'subtitle'))
        self.kss_buttons = QButtonGroup(self)
        for i, text in enumerate(protocol.KSS, start=1):
            b = QPushButton(f'{i}    {text}')
            b.setObjectName('kss')
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self.kss_buttons.addButton(b, i)
            lay.addWidget(b)
        self.kss_buttons.idClicked.connect(lambda _: self.kss_next.setEnabled(True))
        lay.addStretch(1)
        self.kss_next = button('Continue', primary=True)
        self.kss_next.clicked.connect(self._kss_done)
        lay.addWidget(self.kss_next, alignment=Qt.AlignRight)
        return w

    def _kss_done(self):
        value = self.kss_buttons.checkedId()
        self.participant.log(self.session, 'kss', when=self.kss_when, value=value)
        if self.kss_when == 'start':
            self._start_rest()
        else:
            self._stop_video()
            self.participant.log(self.session, 'session_end')
            self.participant.write_table()
            self.show_page('done')

    def _build_rest(self):
        self.rest_view = RestView()
        return self.rest_view

    def _start_rest(self):
        self.rest_end = time.time() + protocol.REST_S
        self.rest_view.remaining = protocol.REST_S
        self._start_video()
        self.participant.log(self.session, 'rest_start', duration_s=protocol.REST_S)
        self.show_page('rest')
        self.showFullScreen()

    def _start_video(self):
        if self.cam is None or self.cam.recording:
            return
        stamp = time.strftime('%Y%m%d-%H%M%S')
        base = self.participant.dir / f'session_{self.session}_{stamp}'
        self.cam.start_recording(base.with_suffix('.mkv'), base.parent / f'{base.name}_frames.csv')
        self.participant.log(self.session, 'video_start', file=base.name + '.mkv')

    def _stop_video(self):
        if self.cam is None:
            return
        stats = self.cam.stop_recording()
        if stats:
            stats['file'] = Path(stats['file']).name
            self.participant.log(self.session, 'video_end', **stats)
        self.cam.close()
        self.cam = None

    def _rest_done(self):
        self.rest_end = None
        self.participant.log(self.session, 'rest_end')
        self.showNormal()
        self._show_flight()

    # ------------------------------------------------------------ flight
    def _build_flight(self):
        w, lay = page()
        self.flight_title = label('', 'title')
        self.flight_sub = label('', 'subtitle')
        lay.addWidget(self.flight_title)
        lay.addWidget(self.flight_sub)
        c, cl = card()
        self.task_text = label('', wrap=True)
        cl.addWidget(self.task_text)
        lay.addWidget(c)
        self.flight_status = label('', 'status', wrap=True)
        lay.addWidget(self.flight_status)
        lay.addStretch(1)
        row = QHBoxLayout()
        self.repeat_btn = button('Restart simulator')
        self.repeat_btn.clicked.connect(lambda: self._start_sim(self.current))
        row.addWidget(self.repeat_btn)
        row.addStretch(1)
        self.fly_btn = button('Start flight', primary=True)
        self.fly_btn.clicked.connect(self._launch_flight)
        row.addWidget(self.fly_btn)
        lay.addLayout(row)
        return w

    def _show_flight(self):
        p, f = self.participant, self.current
        total = len(p.flights)
        self.flight_title.setText(f'Flight {f.flight} of {total}')
        phase = {'drill': f'training · {f.title}', 'practice': f'training · practice flight {f.stage} of 4',
                 'measured': f'measured flight · triplet {f.triplet}'}[f.phase]
        self.flight_sub.setText(f'Session {f.session} · {phase} · course {f.course.upper()}')
        self.task_text.setText((DRILL_TASKS[f.stage] if f.phase == 'drill' else TASK) + CONTROLS)
        if self.sim_flight != f.flight:
            self._start_sim(f)
        self.show_page('flight')
        self._update_flight_status()

    def _start_sim(self, f):
        self.sim.log_path = self.participant.dir / 'logs' / f'sim_f{f.flight:02d}.log'
        self.sim.start(course.world_name(f.course, f.level))
        self.sim_flight = f.flight

    def _update_flight_status(self):
        if self.fly is not None:
            self.flight_status.setText('Flying. The pilot window is open.')
            self.fly_btn.setEnabled(False)
            self.repeat_btn.setEnabled(False)
            return
        status = self.sim.status()
        text = {
            'off': 'The simulator is off.',
            'starting': f'Starting the simulator ({time.time() - (self.sim.started or time.time()):.0f} s, '
                        'usually about 25 s) ...',
            'no_gcs': 'PX4 waits for QGroundControl. Open QGroundControl (it connects by itself).',
            'ready': 'Ready.' + (f'   Camera recording, {self.cam.rate:.0f} frames/s.'
                                 if self.cam is not None and self.cam.recording else ''),
            'failed': f'The simulator stopped. See {self.sim.log_path.name} and press Restart simulator.',
        }[status]
        if status == 'no_gcs' and not qgc_running():
            open_qgc()
        self.flight_status.setText(text)
        self.fly_btn.setEnabled(status == 'ready')
        self.repeat_btn.setEnabled(True)

    def _launch_flight(self):
        p, f = self.participant, self.current
        self.folder = p.new_folder(f)
        self.folder.mkdir(parents=True)
        args = [sys.executable, '-u', str(EXPERIMENT / 'fly.py'), '--course', f.course, '--level', f.level,
                '--participant', p.id, '--flight', str(f.flight), '--seed', str(f.seed),
                '--folder', str(self.folder), '--phase', f.phase, '--session']
        if f.stage is not None:
            args += ['--stage', str(f.stage)]
        if f.triplet is not None:
            args += ['--triplet', str(f.triplet)]
        self.fly_log = open(self.folder / 'fly.log', 'w')
        env = dict(os.environ, GZ_IP='127.0.0.1')
        self.fly = subprocess.Popen(args, stdout=self.fly_log, stderr=subprocess.STDOUT, env=env,
                                    cwd=str(EXPERIMENT.parent))
        p.log(self.session, 'flight_start', flight=f.flight, folder=self.folder.name,
              level=f.level, course=f.course, phase=f.phase, triplet=f.triplet, world=self.sim.world)
        self._update_flight_status()

    def _flight_ended(self):
        code = self.fly.returncode
        self.fly = None
        self.fly_log.close()
        p, f = self.participant, self.current
        summary_path = self.folder / 'summary.json'
        summary = json.loads(summary_path.read_text()) if summary_path.exists() else None
        p.log(self.session, 'flight_end', flight=f.flight, exit_code=code,
              ended_by=summary.get('ended_by') if summary else None)
        self.raise_()
        self.activateWindow()
        # the simulator of this flight keeps running until the next one starts: it takes the plan of
        # the next course for the map of QGroundControl (see simulator.py)
        self.sim_flight = None
        if summary is None:
            self._void('the pilot console stopped with an error (see fly.log)')
            QMessageBox.warning(self, 'Flight not recorded',
                                'The pilot console stopped without saving a result. The attempt is marked void; '
                                'the simulator restarts for the same flight.')
            self._show_flight()
            return
        if summary.get('ended_by') == 'restart':
            # kept as data: the attempt counts as a restart of this flight, the flight starts again
            self.folder.rename(self.folder.with_name(self.folder.name + '_restarted'))
            p.log(self.session, 'flight_restart', flight=f.flight, crashed=summary.get('crashed'),
                  flight_time_s=summary.get('flight_time_s'), gates_passed=summary.get('gates_passed'))
            self._show_flight()
            return
        if summary.get('ended_by') == 'sim_error':
            self._void('the simulator physics failed (impossible speed)')
            QMessageBox.information(self, 'Simulator error',
                                    'The simulator physics failed during this flight (usually after a fast hit on a '
                                    'gate). The attempt is kept as void and the flight starts again.')
            self._show_flight()
            return
        if summary.get('ended_by') != 'landed' or summary.get('flight_time_s') is None:
            box = QMessageBox(self)
            box.setWindowTitle('Flight ended early')
            box.setText('The flight ended before landing.\n\nRepeat it if the cause was technical '
                        '(the simulator, the window, a wrong key). Keep it if it ended in flight.')
            repeat = box.addButton('Repeat flight', QMessageBox.AcceptRole)
            box.addButton('Keep as flown', QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() is repeat:
                self._void('repeated after an early end')
                self._show_flight()
                return
        if not f.rated:                 # a drill: no rating, the result at once, with the choice to fly it again
            self.summary = summary
            self._show_result()
            return
        self._prewarm_next()
        self._show_rating(summary)

    def _void(self, reason):
        (self.folder / 'void.txt').write_text(reason + '\n')
        self.folder.rename(self.folder.with_name(self.folder.name + '_void'))
        self.participant.log(self.session, 'flight_void', flight=self.current.flight, reason=reason)

    def _prewarm_next(self):
        """Starts the next flight's world while the pilot rates this one."""
        nxt = next((g for g in self.participant.flights
                    if g.session == self.session and g.flight > self.current.flight
                    and not self.participant.done(g.flight)), None)
        if nxt:
            self._start_sim(nxt)

    # ------------------------------------------------------------ rating
    def _build_rating(self):
        w, lay = page()
        lay.addWidget(label('Rate the flight you just flew', 'title'))
        lay.addWidget(label('Click on each scale where it fits. A scale without a handle is not yet answered.',
                            'subtitle'))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        inner.setObjectName('page')
        il = QVBoxLayout(inner)
        il.setContentsMargins(0, 0, 12, 0)
        self.rows = [RatingRow(*protocol.STRESS)]
        il.addWidget(self.rows[0])
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet('color: #262b34;')
        il.addWidget(sep)
        il.addWidget(label('NASA Task Load Index', 'dim'))
        for item in protocol.TLX:
            self.rows.append(RatingRow(*item))
            il.addWidget(self.rows[-1])
        il.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        self.rate_btn = button('Save rating', primary=True)
        self.rate_btn.clicked.connect(self._save_rating)
        for r in self.rows:
            r.slider.on_touch.append(self._rating_ready)
        lay.addWidget(self.rate_btn, alignment=Qt.AlignRight)
        return w

    def _show_rating(self, summary):
        self.summary = summary
        for r in self.rows:
            r.slider.blockSignals(True)
            r.slider.setValue(10)
            r.slider.blockSignals(False)
            r.slider.touched = False
            r.slider.setProperty('touched', False)
            r.slider.style().unpolish(r.slider)
            r.slider.style().polish(r.slider)
            r.value.setText('')
        self.rate_btn.setEnabled(False)
        self.rating_shown = time.time()
        self.show_page('rating')

    def _rating_ready(self):
        self.rate_btn.setEnabled(all(r.slider.touched for r in self.rows))

    def _save_rating(self):
        values = {r.key: r.get() for r in self.rows}
        tlx = {key: values[key] for key, *_ in protocol.TLX}
        ratings = {'stress': values['stress'], 'tlx': tlx, 'tlx_raw': protocol.tlx_raw(tlx),
                   'rated_at': time.time(), 'rating_time_s': round(time.time() - self.rating_shown, 1)}
        (self.folder / 'ratings.json').write_text(json.dumps(ratings, indent=2))
        self.participant.log(self.session, 'rating', flight=self.current.flight, **ratings)
        self.participant.write_table()
        self._show_result()

    # ------------------------------------------------------------ result
    def _build_result(self):
        w, lay = page()
        self.result_title = label('', 'title')
        lay.addWidget(self.result_title)
        c, cl = card()
        self.result_text = label('', wrap=True)
        self.result_text.setStyleSheet('font-size: 18px; line-height: 150%;')
        cl.addWidget(self.result_text)
        lay.addWidget(c)
        lay.addStretch(1)
        row = QHBoxLayout()
        self.again_btn = button('Fly this drill again')
        self.again_btn.clicked.connect(self._repeat_drill)
        row.addWidget(self.again_btn)
        row.addStretch(1)
        self.next_btn = button('Next flight', primary=True)
        self.next_btn.clicked.connect(self._next)
        row.addWidget(self.next_btn)
        lay.addLayout(row)
        return w

    def _repeat_drill(self):
        """The drill is flown again; the attempt just flown is kept with the suffix _repeated."""
        self.folder.rename(self.folder.with_name(self.folder.name + '_repeated'))
        self.participant.log(self.session, 'drill_repeated', flight=self.current.flight)
        self._show_flight()

    def _show_result(self):
        s, f = self.summary, self.current
        self.again_btn.setVisible(f.phase == 'drill')
        if f.phase == 'drill':
            self.result_title.setText(f'{f.title.capitalize()} done')
            shown, right = s.get('distractions_presented', 0), s.get('distractions_success', 0)
            lines = [f'Gates passed: {s["gates_passed"]}',
                     f'Time: {s["flight_time_s"]:.0f} s' if s.get('flight_time_s') else '',
                     f'Answered correctly: {right} of {shown}' if shown else '',
                     ('Fly it again if the answers are not yet automatic; otherwise go on.' if shown
                      else 'Fly it again if the controls are not yet comfortable; otherwise go on.')]
            self.result_text.setText('<br>'.join(line for line in lines if line))
            self.next_btn.setText('Next flight')
            self.show_page('result')
            return
        self.result_title.setText(f'Flight {f.flight} done')
        skipped = len(s.get('skipped_gates_instructed') or [])
        lines = [
            f'Gates passed: {s["gates_passed"]} of {s["gates_total"]}'
            + (f' ({skipped} skipped on instruction)' if skipped else ''),
            f'Time: {s["flight_time_s"]:.0f} s' if s.get('flight_time_s') else 'Time: -',
            f'Mean distance from the route: {s["route_dev_mean_m"]:.1f} m' if s.get('route_dev_mean_m') else '',
            f'Impacts: {s["impacts"]}   Upsets (recovered): {s.get("upsets", 0)}' + ('   · crashed' if s.get('crashed') else ''),
            ('Delivery: done, ' + f'{s["delivery_offset_m"]:.1f} m from the drop pad centre'
             if s.get('delivered') else 'Delivery: not done'),
            f'Landed on the pad: {"yes" if s.get("landed_on_pad") else "no"}',
            f'Radio and alarms answered: {s.get("distractions_success", 0)} of {s.get("distractions_presented", 0)}',
        ]
        self.result_text.setText('<br>'.join(line for line in lines if line))
        nxt = self.participant.next_flight(self.session)
        self.next_btn.setText('Next flight' if nxt else 'Finish session')
        self.show_page('result')

    def _next(self):
        if not self.current.rated and not (self.folder / 'done.json').exists():
            (self.folder / 'done.json').write_text(json.dumps({'closed_at': time.time()}))
            self.participant.log(self.session, 'drill_done', flight=self.current.flight)
        nxt = self.participant.next_flight(self.session)
        if nxt:
            self.current = nxt
            self._show_flight()
        else:
            self.sim.stop()
            self.sim_flight = None
            self._ask_kss('end')

    # ------------------------------------------------------------ done
    def _build_done(self):
        w, lay = page()
        lay.addWidget(label('Session complete', 'title'))
        lay.addWidget(label('Thank you. The results are saved in the participant folder.', 'subtitle'))
        lay.addStretch(1)
        b = button('Back to the plan', primary=True)
        b.clicked.connect(lambda: (self._refresh_home(), self.show_page('home')))
        lay.addWidget(b, alignment=Qt.AlignRight)
        return w

    # ------------------------------------------------------------ timer
    def _tick(self):
        if self.rest_end is not None:
            self.rest_view.remaining = self.rest_end - time.time()
            self.rest_view.update()
            if self.rest_view.remaining <= 0:
                self._rest_done()
            return
        if self.fly is not None and self.fly.poll() is not None:
            self._flight_ended()
            return
        if self.stack.currentWidget() is self.pages['flight']:
            self._update_flight_status()

    def keyPressEvent(self, event):
        # the experimenter can end the rest early with Esc (logged)
        if event.key() == Qt.Key_Escape and self.rest_end is not None:
            self.participant.log(self.session, 'rest_cut', remaining_s=round(self.rest_end - time.time(), 1))
            self._rest_done()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        if self.fly is not None and self.fly.poll() is None:
            if QMessageBox.question(self, 'Flight running', 'A flight is running. Stop it and quit?') \
                    != QMessageBox.Yes:
                event.ignore()
                return
            if self.fly is not None:            # the flight may have ended while the question was open
                self.fly.terminate()
        self.preview_timer.stop()
        if self.participant is not None and self.session is not None:
            self._stop_video()
        elif self.cam is not None:
            self.cam.close()
        self.sim.stop()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    w = SessionWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
