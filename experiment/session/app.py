"""Session window: username, free flight or recorded session, ratings and the report.

    experiment/.venv/bin/python experiment/session/app.py

A user enters a name and chooses a free flight (no task, no events, to learn the controls) or the
recorded session of the plan (drills, practice flights, measured flights). Both are recorded:
webcam video and flight data. For every flight the window starts PX4 and Gazebo on the flight's
world (without the Gazebo window), runs the pilot console (fly.py) in session mode, and asks the
ratings when the pilot window closes (stress, valence, arousal, NASA-TLX; none after a drill or
a free flight). After the last flight of a session come a short questionnaire and the sleepiness
rating; then the recording can be processed (signals from the video) and shown as a report page.
Everything goes to recordings/<user>/ (see protocol.py); session_<n>.jsonl keeps the times of the
rest, flights and ratings on the host clock, the same clock as the flight logs. The window and the
questionnaires are in Ukrainian, the pilot window and the radio in English.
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
    QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox, QFrame, QGraphicsDropShadowEffect, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QRadioButton,
    QScrollArea, QSlider, QStackedWidget, QStyle, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

EXPERIMENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXPERIMENT))

from session import protocol  # noqa: E402
from session.simulator import Simulator, open_qgc, qgc_running  # noqa: E402
from session.webcam import HEIGHT, WIDTH, Webcam, cameras, check_frame, default_camera  # noqa: E402
from sim import course  # noqa: E402

RECORDINGS = EXPERIMENT.parent / 'recordings'
RESEARCH_PYTHON = EXPERIMENT.parent / 'research' / '.venv' / 'bin' / 'python'    # extraction and report
POLL_MS = 500

# Light theme (asked for by the author, 13 Dec 2026), one look with the report page: a blue accent
# on white cards over a pale page. The system font is used (no family is named).
ACCENT = '#1f6fd0'
ACCENT_DARK = '#1859a8'
ACCENT_SOFT = '#e8f1fc'
ACCENT_TEXT = ACCENT_DARK
TEXT, DIM, FAINT = '#16191d', '#5b6370', '#a2a9b3'
PAGE, CARD, LINE = '#f4f6f9', '#ffffff', '#dfe3e9'
STYLE = f"""
* {{ font-size: 15px; color: {TEXT}; }}
QMainWindow, QWidget#page {{ background: {PAGE}; }}
QWidget#header {{ background: {CARD}; border-bottom: 1px solid {LINE}; }}
QLabel#brand {{ font-size: 15px; font-weight: 600; }}
QLabel#user {{ color: {ACCENT_DARK}; background: {ACCENT_SOFT}; border-radius: 11px; padding: 3px 12px; font-weight: 600; }}
QLabel#step {{ color: {FAINT}; padding: 4px 2px; }}
QLabel#stepNow {{ color: {ACCENT_DARK}; font-weight: 600; padding: 4px 2px; border-bottom: 2px solid {ACCENT}; }}
QLabel#stepDone {{ color: {DIM}; padding: 4px 2px; }}
QLabel#title {{ font-size: 30px; font-weight: 650; }}
QLabel#subtitle {{ font-size: 17px; color: {DIM}; }}
QLabel#dim {{ color: {DIM}; }}
QLabel#status {{ font-size: 16px; color: {ACCENT_TEXT}; }}
QLabel#big {{ font-size: 44px; font-weight: 600; }}
QLabel#section {{ font-size: 13px; font-weight: 600; color: {DIM}; }}
QFrame#card {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; }}
QFrame#choice {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; }}
QFrame#choice[hover="true"] {{ border: 1px solid {ACCENT}; background: #fbfdff; }}
QFrame#choice[main="true"] {{ background: {ACCENT}; border: 1px solid {ACCENT}; }}
QFrame#choice[main="true"][hover="true"] {{ background: {ACCENT_DARK}; border: 1px solid {ACCENT_DARK}; }}
QFrame#choice[off="true"] {{ background: #eceff3; border: 1px solid {LINE}; }}
QLabel#choiceTitle {{ font-size: 19px; font-weight: 650; background: transparent; }}
QLabel#choiceText {{ color: {DIM}; background: transparent; }}
QPushButton {{ background: {CARD}; border: 1px solid #c9ced6; border-radius: 9px; padding: 9px 18px; }}
QPushButton:hover {{ background: #eef1f5; }}
QPushButton:disabled {{ color: {FAINT}; background: #eceff3; border-color: {LINE}; }}
QPushButton#primary {{ background: {ACCENT}; color: #ffffff; border: none; font-weight: 600; padding: 10px 22px; }}
QPushButton#primary:hover {{ background: {ACCENT_DARK}; }}
QPushButton#primary:disabled {{ background: #c3d6ee; color: #f2f6fb; }}
QPushButton#kss {{ text-align: left; padding: 12px 18px; border-radius: 10px; }}
QPushButton#kss:hover {{ border-color: {ACCENT}; }}
QPushButton#kss:checked {{ background: {ACCENT}; color: #ffffff; border-color: {ACCENT}; font-weight: 600; }}
QComboBox {{ background: {CARD}; border: 1px solid #c9ced6; border-radius: 9px; padding: 8px 12px; min-width: 140px; font-size: 16px; }}
QComboBox:focus {{ border: 1px solid {ACCENT}; }}
QComboBox QAbstractItemView {{ background: {CARD}; selection-background-color: {ACCENT_SOFT}; selection-color: {TEXT}; }}
QPlainTextEdit {{ background: {CARD}; border: 1px solid #c9ced6; border-radius: 9px; padding: 6px; }}
QPlainTextEdit:focus {{ border: 1px solid {ACCENT}; }}
QCheckBox, QRadioButton {{ spacing: 9px; padding: 3px 0; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: 18px; height: 18px; }}
QTableWidget {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 12px; gridline-color: #edf0f3; }}
QHeaderView::section {{ background: {CARD}; color: {DIM}; border: none; border-bottom: 1px solid {LINE}; padding: 8px 6px;
                        font-size: 13px; font-weight: 600; }}
QTableWidget::item {{ padding: 5px; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #c9ced6; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QSlider::groove:horizontal {{ height: 8px; background: #dde1e7; border-radius: 4px; }}
QSlider::sub-page:horizontal {{ background: #dde1e7; border-radius: 4px; }}
QSlider[touched="true"]::sub-page:horizontal {{ background: #9cc3f0; border-radius: 4px; }}
QSlider::handle:horizontal {{ width: 20px; height: 20px; margin: -8px 0; border-radius: 12px; background: {ACCENT};
                             border: 2px solid #ffffff; }}
QSlider[touched="false"]::handle:horizontal {{ background: transparent; border: none; }}
QMessageBox {{ background: {PAGE}; }}
"""
STEPS = ['Камера', 'Сонливість', 'Відпочинок', 'Польоти', 'Анкета', 'Звіт']
PAGE_STEP = {'camera': 0, 'kss': 1, 'rest': 2, 'flight': 3, 'rating': 3, 'result': 3, 'questions': 4, 'done': 5}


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
    lay.setContentsMargins(56, 34, 56, 34)
    lay.setSpacing(16)
    return w, lay


def soften(widget):
    """A soft shadow under a card."""
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(28)
    shadow.setOffset(0, 4)
    shadow.setColor(QColor(20, 40, 80, 22))
    widget.setGraphicsEffect(shadow)
    return widget


def card():
    f = QFrame()
    f.setObjectName('card')
    lay = QVBoxLayout(f)
    lay.setContentsMargins(24, 20, 24, 20)
    lay.setSpacing(10)
    return soften(f), lay


def comma(value, digits=1):
    """A number with a decimal comma, as Ukrainian text needs."""
    return f'{value:.{digits}f}'.replace('.', ',')


class ChoiceCard(QFrame):
    """A large clickable card with a title and a line of text (the two ways on from the first page)."""

    def __init__(self, title, text, on_click, main=False):
        super().__init__()
        self.setObjectName('choice')
        self.setProperty('main', main)
        self.setProperty('hover', False)
        self.setProperty('off', False)
        self.on_click = on_click
        self.main = main
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(6)
        self.title = label(title, 'choiceTitle')
        self.text = label(text, 'choiceText', wrap=True)
        lay.addWidget(self.title)
        lay.addWidget(self.text)
        lay.addStretch(1)
        self.setMinimumHeight(118)
        self.setCursor(Qt.PointingHandCursor)
        soften(self)
        self._paint()

    def _paint(self):
        on = self.isEnabled()
        white = self.main and on
        self.title.setStyleSheet(f'color: {"#ffffff" if white else (TEXT if on else FAINT)};')
        self.text.setStyleSheet(f'color: {"#dbe9fb" if white else (DIM if on else FAINT)};')
        self.setProperty('off', not on)
        self.style().unpolish(self)
        self.style().polish(self)

    def set_text(self, text):
        self.text.setText(text)

    def setEnabled(self, on):
        super().setEnabled(on)
        self.setCursor(Qt.PointingHandCursor if on else Qt.ArrowCursor)
        self._paint()

    def enterEvent(self, event):
        self.setProperty('hover', self.isEnabled())
        self._paint()

    def leaveEvent(self, event):
        self.setProperty('hover', False)
        self._paint()

    def mouseReleaseEvent(self, event):
        if self.isEnabled() and self.rect().contains(event.position().toPoint()):
            self.on_click()


# ---------------------------------------------------------------- rating slider

class ClickSlider(QSlider):
    """A click anywhere on the groove puts the handle there. No handle is drawn until the first
    click, so an unanswered scale does not suggest a middle value."""

    def __init__(self, lowest=0, highest=100, step=5):
        super().__init__(Qt.Horizontal)
        self.step = step                     # default: 0 to 100 in steps of 5, the NASA-TLX scale
        self.setRange(lowest // step, highest // step)
        self.reset()
        self.touched = False
        self.setProperty('touched', False)
        self.setCursor(Qt.PointingHandCursor)
        self.on_touch = []                   # callbacks after every touch

    def reset(self):
        """Back to unanswered: no handle, the value in the middle until the first click."""
        self.blockSignals(True)
        self.setValue((self.minimum() + self.maximum()) // 2)
        self.blockSignals(False)
        self.touched = False
        self.setProperty('touched', False)
        self.style().unpolish(self)
        self.style().polish(self)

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
    def __init__(self, key, title, question, low, high, lowest=0, highest=100, step=5):
        super().__init__()
        self.key = key
        lay = QGridLayout(self)
        lay.setContentsMargins(0, 6, 0, 6)
        lay.setVerticalSpacing(4)
        head = label(f'<b>{title}</b>&nbsp;&nbsp;<span style="color:{DIM}">{question}</span>', wrap=True)
        self.value = label('', 'status')
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.value.setMinimumWidth(48)
        self.slider = ClickSlider(lowest, highest, step)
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
        return self.slider.value() * self.slider.step

    def reset(self):
        self.slider.reset()
        self.value.setText('')


# ---------------------------------------------------------------- rest screen

class RestView(QWidget):
    """Fixation cross and a small countdown."""

    def __init__(self):
        super().__init__()
        self.remaining = 0
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f'background: {PAGE};')

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(QPen(QColor(TEXT), 4))
        p.drawLine(w // 2 - 22, h // 2, w // 2 + 22, h // 2)
        p.drawLine(w // 2, h // 2 - 22, w // 2, h // 2 + 22)
        p.setPen(QColor(DIM))
        p.setFont(QFont('Helvetica Neue', 15))
        m, s = divmod(max(0, int(round(self.remaining))), 60)
        p.drawText(QRectF(0, h - 120, w, 30), Qt.AlignCenter,
                   f'Сидіть спокійно, розслабтеся і дивіться на хрестик. Дихайте як звичайно.   {m}:{s:02d}')


# ---------------------------------------------------------------- main window

TASK = ('<b>Завдання.</b> Злетіть і пролетіть крізь ворота 1–12 по черзі. Ворота 4 стоять усередині комори: '
        'влетіть в одні двері й вилетіть в інші. Стовпчики слалому оминайте по черзі з різних боків. Ворота 9 '
        'стоять у провулку між двома сараями. Потім доставте вантаж: сядьте на жовтий майданчик DROP на подвір’ї '
        'ферми, дочекайтеся напису DELIVERED (3 с), злетіть і сядьте на майданчик H. Відповідайте на радіо та '
        'тривоги.<br><br>')
LONG_TASK = ('<b>Завдання (довга траса).</b> Злетіть і пролетіть крізь ворота 1–40 по черзі; політ триває '
             '5–7 хвилин. Ворота 7 і 26 стоять усередині комор: влетіть в одні двері й вилетіть в інші. '
             'Ворота 14 і 35 стоять у провулках між сараями, ворота 21 між двома силосними баштами. Після воріт '
             '10 і 30 стоять стовпчики слалому: оминайте їх по черзі з різних боків. Після воріт 40 доставте '
             'вантаж: сядьте на жовтий майданчик DROP на подвір’ї ферми, дочекайтеся напису DELIVERED (3 с), '
             'злетіть і сядьте на майданчик H. Погода залежить від польоту: ясно, хмарно з вітром або дощ із '
             'сильним вітром. Відповідайте на радіо та тривоги.<br><br>')
HILLS_NOTE = ('<b>Траса з пагорбами.</b> Це довга траса на місцевості з пагорбами: частина воріт стоїть на '
              'схилах, а за гребенем пагорба наступних воріт спершу не видно. Апарат сам тримає висоту над рівнем '
              'старту, а не над землею, тому перед пагорбом треба набирати висоту, а за ним знижуватися. '
              'ALT у вікні пілота показує висоту над землею під апаратом.<br><br>')
TUNNEL_NOTE = ('<b>Траса з тунелем.</b> Це траса з пагорбами, на якій ворота 37 стоять усередині бетонного тунелю '
               'завдовжки близько 25 м. Тунель має два повороти, тому з входу виходу не видно: влетіть у вхід з '
               'помаранчевою рамкою, пролетіть крізь ворота 37 і вилетіть з іншого боку. Ворота 37 тут низькі '
               '(2,5 м), стеля тунелю на висоті 4,4 м. Одразу за виходом починається пагорб з воротами 38.<br><br>')
SIGNS_NOTE = ('<b>Траса зі знаками.</b> Це траса з тунелем, на якій після воріт 40 до подвір’я ферми веде гравійна '
              'доріжка з чотирма дорожніми знаками. Знаки стоять просто на доріжці: кожен має синє коло з білою '
              'стрілкою, що показує, з якого боку його оминути (ліворуч і праворуч по черзі). Летіть між знаками '
              'нижче 4,5 м над землею: знак, над яким ви пролетіли, не зараховується. Перші два знаки стоять на '
              'схилі пагорба. Вгорі вікна пілота видно наступний знак і бік (PASS LEFT або PASS RIGHT).<br><br>')
DRILL_TASKS = {
    1: ('<b>Вправа 1: керування.</b> Злетіть, пролетіть крізь ворота 1–3, розверніться і сядьте на майданчик H. '
        'Більше в цій вправі нічого не відбувається.<br><br>'),
    2: ('<b>Вправа 2: тривоги.</b> Летіть крізь ворота. З’являються три види тривог: тривога зв’язку (праворуч '
        'угорі, зі звуком), завади у відео і попередження про низький заряд. На всі три відповідають кнопкою '
        'підтвердження. Перші тривоги мають підказку на екрані, наступні йдуть без неї. Тривога без відповіді '
        'на кілька секунд забирає зображення або керування. Коли вправу завершено, сідайте.<br><br>'),
    3: ('<b>Вправа 3: радіо.</b> Летіть крізь ворота. Диспетчер викликає вас: повідомити діапазон висоти '
        '(висота показана ліворуч угорі), утримувати позицію (відпустіть стіки, доки диспетчер не скаже resume) '
        'і пропустити закриті ворота (облетіть їх). Перші виклики мають підказку. Коли вправу завершено, '
        'сідайте.<br><br>'),
    4: ('<b>Вправа 4: цілі.</b> Летіть крізь ворота. Попереду на кілька секунд з’являється рожева куля: '
        'позначте її кнопкою цілі, поки бачите. Коли вправу завершено, сідайте.<br><br>'),
}
FREE_TASK = ('<b>Вільний політ.</b> Літайте як завгодно: без завдання, без радіо і без тривог. Спробуйте ворота, '
             'комору і провулок, якщо хочете. Політ записується, як і інші, і закінчується через 3 с після '
             'посадки.<br><br>')
CONTROLS = ('<b>Джойстик.</b> Лівий стік: висота і поворот · правий стік: рух · Menu: зліт · View: посадка · '
            'RB (або A): підтвердити · LB (або B): позначити ціль · хрестовина вниз (або ліворуч), праворуч, угору: висота '
            'нижче 3 м, 3–5 м, вище 5 м · Y: вид з апарата або ззаду<br><br>'
            '<b>Клавіатура.</b> T зліт · L посадка · стрілки: рух · W, S: висота · A, D: поворот · '
            'пробіл: підтвердити · F: позначити ціль · 1, 2, 3: діапазон висоти · V: вид · Enter: на весь '
            'екран<br><br>'
            'Вікно пілота закривається саме після посадки. Esc двічі завершує політ достроково.')
RESTART_RULE = {
    True: '<br><br><b>Після аварії.</b> X двічі (на клавіатурі R двічі) починає політ знову зі старту.',
    False: '<br><br><b>Після аварії.</b> Вимірюваний політ не перезапускається: якщо апарат перекинувся, політ '
           'закінчується, і ви оцінюєте його як звичайно. Аварія теж є результатом.',
}
PHASE_NAMES = {'drill': 'вправа', 'practice': 'тренувальний', 'measured': 'вимірюваний', 'free': 'вільний'}


class SessionWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Сесія польотів')
        self.resize(980, 860)
        self.participant = None
        self.session = None
        self.current = None              # PlannedFlight being flown or rated
        self.folder = None
        self.fly = None                  # pilot console process
        self.fly_log = None
        self.sim = Simulator(RECORDINGS / 'sim.log')
        self.sim_flight = None           # flight number the running simulator was started for
        self.sim_stalls = 0              # frozen starts of this simulator already written to the session log
        self.rest_end = None
        self.rating_shown = None
        self.free = False                # a free flight is running (outside the plan)
        self._users_listed = False
        self.post = None                 # extraction or report process after a recording
        self.post_steps = []

        self.stack = QStackedWidget()
        self.header = QWidget()
        self.header.setObjectName('header')
        self.header.setAttribute(Qt.WA_StyledBackground, True)
        head = QHBoxLayout(self.header)
        head.setContentsMargins(56, 12, 56, 10)
        head.setSpacing(14)
        head.addWidget(label('Сесія польотів', 'brand'))
        self.user_chip = label('', 'user')
        head.addWidget(self.user_chip)
        head.addStretch(1)
        self.step_labels = [label(text, 'step') for text in STEPS]
        for step in self.step_labels:
            head.addWidget(step)
        body = QWidget()
        body.setObjectName('page')
        column = QVBoxLayout(body)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(self.header)
        column.addWidget(self.stack, 1)
        self.setCentralWidget(body)
        self.pages = {}
        self.cam = None
        self.check = None
        for name in ('home', 'camera', 'kss', 'rest', 'flight', 'rating', 'result', 'questions', 'done'):
            builder = getattr(self, f'_build_{name}')
            self.pages[name] = builder()
            self.stack.addWidget(self.pages[name])
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(POLL_MS)
        self.preview_timer = QTimer(self)
        self.preview_timer.timeout.connect(self._preview)
        self.show_page('home')
        self._refresh_home()

    def show_page(self, name):
        self.stack.setCurrentWidget(self.pages[name])
        # the header: hidden on the first page and during the rest (a bare screen), steps of a session
        self.header.setVisible(name not in ('home', 'rest'))
        self.user_chip.setText(self.participant.id if self.participant else '')
        now = PAGE_STEP.get(name, -1)
        if name == 'kss' and getattr(self, 'kss_when', 'start') == 'end':
            now = 4
        for k, step in enumerate(self.step_labels):
            # a free flight has only the camera check, the flight and the report
            step.setVisible(not self.free or k in (0, 3, 5))
            step.setObjectName('stepNow' if k == now else ('stepDone' if k < now else 'step'))
            step.style().unpolish(step)
            step.style().polish(step)

    # ------------------------------------------------------------ home
    def _build_home(self):
        w, lay = page()
        lay.addWidget(label('Сесія польотів', 'title'))
        lay.addWidget(label('Експеримент з оператором БпЛА. Введіть ім’я користувача і виберіть: вільний політ або '
                            'записана сесія. Записуються обидва варіанти.', 'subtitle', wrap=True))
        c, cl = card()
        row = QHBoxLayout()
        row.addWidget(label('Ім’я користувача'))
        self.who = QComboBox()
        self.who.setEditable(True)
        self.who.setMinimumWidth(260)
        self.who.lineEdit().setPlaceholderText('наприклад viktor')
        self.who.editTextChanged.connect(lambda _: self._refresh_home())
        row.addWidget(self.who)
        row.addStretch(1)
        cl.addLayout(row)
        self.who_note = label('', 'dim', wrap=True)
        cl.addWidget(self.who_note)
        self.consent = QCheckBox('Я прочитав(ла) інформаційний лист і погоджуюся на запис '
                                 '(відео з вебкамери без звуку, зберігається лише на цьому комп’ютері)')
        self.consent.stateChanged.connect(lambda _: self._update_buttons())
        cl.addWidget(self.consent)
        self.new_box = QWidget()
        nl = QVBoxLayout(self.new_box)
        nl.setContentsMargins(0, 4, 0, 0)
        nl.addWidget(label('План записаної сесії (порядок польотів розігрується один раз):', 'dim', wrap=True))
        self.profile = QButtonGroup(self)
        for i, (key, prof) in enumerate(protocol.PROFILES.items()):
            r = QRadioButton(prof['label'])
            r.setProperty('profile', key)
            r.setChecked(i == 0)
            self.profile.addButton(r)
            nl.addWidget(r)
        cl.addWidget(self.new_box)
        lay.addWidget(c)

        row = QHBoxLayout()
        row.setSpacing(18)
        self.free_btn = ChoiceCard('Вільний політ', 'Без завдань і відволікань, щоб навчитися керувати. '
                                   'Можна літати скільки завгодно разів.', self._start_free)
        row.addWidget(self.free_btn, 1)
        self.start = ChoiceCard('Записана сесія', '', self._start_session, main=True)
        row.addWidget(self.start, 1)
        lay.addLayout(row)

        self.plan_title = label('ПЛАН ПОЛЬОТІВ', 'section')
        lay.addWidget(self.plan_title)
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(['Політ', 'Сесія', 'Етап', 'Траса', 'Рівень',
                                              'Ворота', 'Час, с', 'Стрес'])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)
        lay.addWidget(self.table, 1)
        self.no_plan = label('План польотів з’явиться тут після першого запуску записаної сесії: порядок польотів '
                             'розігрується один раз для кожного користувача.', 'dim', wrap=True)
        lay.addWidget(self.no_plan)
        self.home_gap = QWidget()
        lay.addWidget(self.home_gap, 1)
        row = QHBoxLayout()
        self.plan_info = label('', 'dim')
        row.addWidget(self.plan_info)
        row.addStretch(1)
        self.report_btn = button('Відкрити звіт про записи')
        self.report_btn.clicked.connect(lambda: self._process(extract=False))
        row.addWidget(self.report_btn)
        self.process_btn = button('Обробити записи і відкрити звіт')
        self.process_btn.clicked.connect(lambda: self._process(extract=True))
        row.addWidget(self.process_btn)
        lay.addLayout(row)
        self.post_status = label('', 'status', wrap=True)
        lay.addWidget(self.post_status)
        return w

    def _name(self):
        return protocol.clean_name(self.who.currentText())

    def _refresh_home(self):
        if not self._users_listed:                   # once: the known users, with an empty field
            self._users_listed = True
            self.who.blockSignals(True)
            self.who.addItems(protocol.participants(RECORDINGS))
            self.who.setCurrentIndex(-1)
            self.who.blockSignals(False)
        name = self._name()
        self.participant = protocol.Participant(RECORDINGS, name) if name else None
        p = self.participant
        has_plan = bool(p and p.plan)
        known = bool(p and p.consent)
        typed = self.who.currentText().strip()
        self.who_note.setText(f'Папка записів: {name}' if name and name != typed else
                              ('' if name else 'Введіть ім’я: воно стане назвою папки із записами.'))
        self.who_note.setVisible(bool(self.who_note.text()))
        self.consent.setVisible(bool(name) and not known)
        self.new_box.setVisible(bool(name) and not has_plan)
        self.table.setRowCount(0)
        self.plan_info.setText('')
        for widget, shown in ((self.table, has_plan), (self.plan_title, has_plan), (self.no_plan, not has_plan),
                              (self.home_gap, not has_plan)):
            widget.setVisible(shown)
        if has_plan:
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
                         protocol.LEVEL_NAMES[f.level] if folder or f.phase == 'drill' else '·',
                         f'{summary.get("gates_passed", "")}' if folder else '',
                         f'{summary["flight_time_s"]:.0f}' if summary.get('flight_time_s') else '',
                         str(ratings.get('stress', ''))]
                for c, text in enumerate(cells):
                    item = QTableWidgetItem(text)
                    item.setTextAlignment(Qt.AlignCenter)
                    if folder:
                        item.setForeground(QColor(FAINT))
                    self.table.setItem(r, c, item)
            done = sum(p.done(f.flight) for f in flights)
            self.plan_info.setText(f'Виконано {done} із {len(flights)} польотів · план від {p.plan["created"][:10]}. '
                                   'Рівень польоту видно лише після нього.')
        self._update_buttons()

    def _update_buttons(self):
        p = self.participant
        ready = bool(p) and bool(p.consent or self.consent.isChecked()) and self.post is None
        self.free_btn.setEnabled(ready)
        nxt = p.next_flight() if p and p.plan else None
        if p and p.plan and nxt is None:
            if p.can_add_session:           # one more session without training: short or long route
                self.start.set_text(f'Усі сесії плану виконано. Додати сесію {p.plan["sessions"] + 1}: '
                                    'коротка траса (2 трійки, 6 польотів) або одна з довгих трас: звичайна, з '
                                    'пагорбами, з тунелем, зі знаками (1 трійка, 3 польоти по 40 воріт).')
                self.start.setEnabled(ready)
            else:
                self.start.set_text('Усі сесії плану виконано.')
                self.start.setEnabled(False)
        else:
            which = (f'Сесія {nxt.session} із {p.plan["sessions"]}: продовжити з польоту {nxt.flight}.' if nxt
                     else 'Вправи, тренувальні й вимірювані польоти з оцінками та анкетою.')
            self.start.set_text(which)
            self.start.setEnabled(ready)
        has_video = bool(p) and p.dir.exists() and any(p.dir.glob('session_*.mkv'))
        self.report_btn.setEnabled(has_video and self.post is None)
        self.process_btn.setEnabled(has_video and self.post is None)

    def _ensure_user(self):
        """The folder and the consent of the user named on the home page; False if something is missing."""
        p = self.participant
        if p is None:
            return False
        if not p.consent:
            if not self.consent.isChecked():
                return False
            p.give_consent({'confirmed': True, 'time': time.strftime('%Y-%m-%dT%H:%M:%S')})
        if self.who.findText(p.id) < 0:
            self.who.addItem(p.id)
        return True

    # ------------------------------------------------------------ session flow
    def _start_session(self):
        if not self._ensure_user():
            return
        p = self.participant
        if not p.plan:
            p.create(self.profile.checkedButton().property('profile'), p.consent)
        added = None
        if p.next_flight() is None:         # the plan is flown: one more session on request
            if not p.can_add_session:
                return
            box = QMessageBox(self)
            box.setWindowTitle('Додаткова сесія')
            box.setText(f'Додати до плану сесію {p.plan["sessions"] + 1} і почати її? Навчання в ній немає.')
            box.setInformativeText(
                'Траса зі знаками: траса з тунелем і чотирма дорожніми знаками перед подвір’ям ферми, які треба '
                'оминати з указаного боку, 1 трійка, 3 вимірювані польоти по 40 воріт, з погодою.\n'
                'Траса з тунелем: траса з пагорбами і тунелем з двома поворотами довкола воріт 37, 1 трійка, '
                '3 вимірювані польоти по 40 воріт, з погодою.\n'
                'Траса з пагорбами: довга траса на місцевості з пагорбами, 1 трійка, 3 вимірювані польоти по '
                '40 воріт, з погодою.\n'
                f'Довга траса: 1 трійка, 3 вимірювані польоти по 40 воріт (5–7 хв кожен), '
                'з погодою: ясно, хмарно з вітром, дощ із сильним вітром.\n'
                f'Коротка траса: {protocol.EXTRA_TRIPLETS} трійки, {3 * protocol.EXTRA_TRIPLETS} вимірюваних '
                'польотів по 12 воріт, як у попередніх сесіях.')
            routes = {box.addButton(text, QMessageBox.AcceptRole): route for text, route in
                      (('Траса зі знаками', 'signs'), ('Траса з тунелем', 'tunnel'), ('Траса з пагорбами', 'hills'),
                       ('Довга траса', 'long'),
                       ('Коротка траса', 'short'))}
            box.addButton('Скасувати', QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() not in routes:
                return
            added = p.add_session(routes[box.clickedButton()])
        self.free = False
        self.session = p.next_session()
        p.log(self.session, 'session_start', participant=p.id, profile=p.plan['profile'])
        if added:
            p.log(self.session, 'session_added', flights=[f.flight for f in added],
                  triplets=sorted({f.triplet for f in added}), route=added[0].route)
        self.current = p.next_flight(self.session)
        self._start_sim(self.current)            # warms up during the camera check, KSS and rest
        self._show_camera()

    def _start_free(self):
        """A free flight: camera check, then the flight at once; no plan, no ratings."""
        if not self._ensure_user():
            return
        p = self.participant
        self.free = True
        self.session = 'free'
        self.current = p.free_flight()
        p.log(self.session, 'session_start', participant=p.id, profile='free')
        self._start_sim(self.current)
        self._show_camera()

    # ------------------------------------------------------------ camera check
    def _build_camera(self):
        w, lay = page()
        lay.addWidget(label('Перевірка камери', 'title'))
        lay.addWidget(label('Уся сесія записується на цей комп’ютер як відео без звуку і без втрат якості. '
                            'Сядьте так, як сидітимете під час польоту.', 'subtitle', wrap=True))
        row = QHBoxLayout()
        self.preview = QLabel()
        self.preview.setFixedSize(WIDTH, HEIGHT)
        self.preview.setStyleSheet('background: #0b0d10; border-radius: 10px;')
        self.preview.setAlignment(Qt.AlignCenter)
        row.addWidget(self.preview)
        side = QVBoxLayout()
        side.addWidget(label('Камера'))
        self.cam_pick = QComboBox()
        self.cam_pick.currentIndexChanged.connect(self._open_camera)
        side.addWidget(self.cam_pick)
        self.check_text = label('', wrap=True)
        self.check_text.setMinimumWidth(220)
        side.addWidget(self.check_text)
        side.addStretch(1)
        row.addLayout(side, 1)
        lay.addLayout(row)
        lay.addWidget(label('Добре: обличчя посередині, завширшки близько третини кадру, рівно освітлене спереду, '
                            'позаду немає вікна чи лампи. Не змінюйте освітлення до кінця сесії.', 'dim', wrap=True))
        lay.addStretch(1)
        buttons = QHBoxLayout()
        skip = button('Далі без відео')
        skip.clicked.connect(lambda: self._camera_done(False))
        buttons.addWidget(skip)
        buttons.addStretch(1)
        self.cam_next = button('Далі', primary=True)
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
            self.preview.setText('Немає зображення з цієї камери.\nДозвольте доступ до камери програмі, яка\n'
                                 'запустила це вікно (System Settings, Privacy & Security, Camera).')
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
        lines = [f'{self.cam.rate:.0f} кадрів/с']
        if c is None:
            lines.append('<span style="color:#c62828">Обличчя не знайдено</span>')
        else:
            size = 'добре' if 120 <= c['width'] <= 330 else ('замале, сядьте ближче' if c['width'] < 120
                                                              else 'завелике, відсуньтеся')
            light = 'добре' if 70 <= c['brightness'] <= 190 else ('затемно' if c['brightness'] < 70
                                                                  else 'занадто яскраво')
            lines += [f'Ширина обличчя {c["width"]} px: {size}',
                      f'Яскравість обличчя {c["brightness"]:.0f}: {light}']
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
        if self.free:                       # no sleepiness rating and no rest before a free flight
            self._show_flight()             # the video starts with the flight
            return
        self._ask_kss('start')

    def _ask_kss(self, when):
        self.kss_when = when
        self.kss_title.setText('Перед польотами' if when == 'start' else 'Після польотів')
        for b in self.kss_buttons.buttons():
            b.setChecked(False)
        self.kss_next.setEnabled(False)
        self.show_page('kss')

    def _build_kss(self):
        w, lay = page()
        self.kss_title = label('', 'title')
        lay.addWidget(self.kss_title)
        lay.addWidget(label(protocol.KSS_QUESTION, 'subtitle'))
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
        self.kss_next = button('Далі', primary=True)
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
            self._show_done()

    def _build_rest(self):
        self.rest_view = RestView()
        return self.rest_view

    def _start_rest(self):
        rest = self.participant.rest_s
        self.rest_end = time.time() + rest
        self.rest_view.remaining = rest
        self._record(True)
        self.participant.log(self.session, 'rest_start', duration_s=rest)
        self.show_page('rest')
        self.showFullScreen()

    def _start_video(self):
        if self.cam is None or self.cam.recording:
            return
        stamp = time.strftime('%Y%m%d-%H%M%S')
        base = self.participant.dir / f'session_{self.session}_{stamp}'
        self.cam.start_recording(base.with_suffix('.mkv'), base.parent / f'{base.name}_frames.csv')
        self.participant.log(self.session, 'video_start', file=base.name + '.mkv')

    def _record(self, on):
        """The camera writes frames during the rest and the flights only (16 Dec 2026). Between them
        the file stays open and paused, so waiting on a page adds nothing to the video."""
        cam = self.cam
        if cam is None:
            return
        if on and not cam.recording:
            self._start_video()
        elif on and cam.resume_recording():
            self.participant.log(self.session, 'video_resume')
        elif not on and cam.pause_recording():
            self.participant.log(self.session, 'video_pause')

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
        self._record(False)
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
        self.repeat_btn = button('Перезапустити симулятор')
        self.repeat_btn.clicked.connect(lambda: self._start_sim(self.current))
        row.addWidget(self.repeat_btn)
        row.addStretch(1)
        self.fly_btn = button('Почати політ', primary=True)
        self.fly_btn.clicked.connect(self._launch_flight)
        row.addWidget(self.fly_btn)
        lay.addLayout(row)
        return w

    def _show_flight(self):
        p, f = self.participant, self.current
        if self.free:
            self.flight_title.setText('Вільний політ')
            self.flight_sub.setText(f'Траса {f.course.upper()}, без вітру')
            self.task_text.setText(FREE_TASK + CONTROLS + RESTART_RULE[True])
        else:
            self.flight_title.setText(f'Політ {f.flight} із {len(p.flights)}')
            phase = {'drill': f'навчання · {f.title}', 'practice': f'навчання · {f.title} із 4',
                     'measured': f'вимірюваний політ · {f.title}'}[f.phase]
            self.flight_sub.setText(f'Сесія {f.session} · {phase} · траса {f.course.upper()}')
            task = (DRILL_TASKS[f.stage] if f.phase == 'drill'
                    else SIGNS_NOTE + TUNNEL_NOTE + HILLS_NOTE + LONG_TASK if f.route == 'signs'
                    else TUNNEL_NOTE + HILLS_NOTE + LONG_TASK if f.route == 'tunnel'
                    else HILLS_NOTE + LONG_TASK if f.route == 'hills' else LONG_TASK if f.route == 'long' else TASK)
            self.task_text.setText(task + CONTROLS + RESTART_RULE[f.phase != 'measured'])
        if self.sim_flight != f.flight:
            self._start_sim(f)
        self.show_page('flight')
        self._update_flight_status()

    def _start_sim(self, f):
        self.sim.log_path = self.participant.dir / 'logs' / f'sim_f{f.flight:02d}.log'
        self.sim.start(course.world_name(f.course, f.level))
        self.sim_flight = f.flight
        self.sim_stalls = 0

    def _update_flight_status(self):
        if self.fly is not None:
            self.flight_status.setText('Триває політ. Вікно пілота відкрите.'
                                       + ('   Камера записує.' if self.cam is not None and self.cam.writing else ''))
            self.fly_btn.setEnabled(False)
            self.repeat_btn.setEnabled(False)
            return
        status = self.sim.status()
        while self.sim_stalls < len(self.sim.stalls):       # a frozen start was made again
            self.participant.log(self.session, 'sim_restart', flight=self.sim_flight,
                                 attempt=self.sim_stalls + 2, **self.sim.stalls[self.sim_stalls])
            self.sim_stalls += 1
        again = f', спроба {self.sim.restarts + 1}' if self.sim.restarts else ''
        text = {
            'off': 'Симулятор вимкнено.',
            'starting': f'Запуск симулятора ({time.time() - (self.sim.started or time.time()):.0f} с{again}, '
                        'зазвичай близько 25 с; після зміни траси до 50 с) ...',
            'stuck': 'Симулятор тричі не запустився. Натисніть «Перезапустити симулятор».',
            'no_gcs': 'PX4 чекає на QGroundControl. Він відкриється сам.',
            'ready': 'Готово.' + (f'   Камера готова ({self.cam.rate:.0f} кадрів/с), запис іде лише під час польоту.'
                                  if self.cam is not None else ''),
            'failed': f'Симулятор зупинився. Див. {self.sim.log_path.name} і натисніть «Перезапустити симулятор».',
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
        self._record(True)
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
        self._record(False)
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
            QMessageBox.warning(self, 'Політ не записано',
                                'Вікно пілота закрилося без результату. Спробу позначено як недійсну; '
                                'симулятор запускається знову для того самого польоту.')
            self._show_flight()
            return
        if summary.get('ended_by') == 'restart' and self.free:
            # a free flight has no attempt that counts: the flight before the restart stays a flight
            (self.folder / 'done.json').write_text(json.dumps({'closed_at': time.time()}))
            p.log(self.session, 'flight_restart', flight=f.flight, crashed=summary.get('crashed'),
                  flight_time_s=summary.get('flight_time_s'), gates_passed=summary.get('gates_passed'))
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
            QMessageBox.information(self, 'Помилка симулятора',
                                    'Під час польоту зламалася фізика симулятора (зазвичай після швидкого удару '
                                    'об ворота). Спробу збережено як недійсну, політ починається знову.')
            self._show_flight()
            return
        if self.free:                   # a free flight ends here: no rating, the recording is closed
            (self.folder / 'done.json').write_text(json.dumps({'closed_at': time.time()}))
            self._stop_video()
            self.sim.stop()
            p.log(self.session, 'session_end')
            self._show_done()
            return
        # a measured flight that ended in a crash counts as flown: it is rated like any other
        if summary.get('ended_by') not in ('landed', 'crashed') or summary.get('flight_time_s') is None:
            box = QMessageBox(self)
            box.setWindowTitle('Політ завершився достроково')
            box.setText('Політ завершився до посадки.\n\nПовторіть його, якщо причина технічна '
                        '(симулятор, вікно, не та клавіша). Залиште, якщо він закінчився в польоті.')
            repeat = box.addButton('Повторити політ', QMessageBox.AcceptRole)
            box.addButton('Залишити як є', QMessageBox.RejectRole)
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
        lay.addWidget(label('Оцініть щойно виконаний політ', 'title'))
        lay.addWidget(label('Клацніть на кожній шкалі там, де вважаєте за потрібне. Шкала без повзунка ще не '
                            'заповнена.', 'subtitle', wrap=True))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        inner.setObjectName('page')
        il = QVBoxLayout(inner)
        il.setContentsMargins(0, 0, 12, 0)
        self.rows = [RatingRow(*protocol.STRESS), RatingRow(*protocol.VALENCE), RatingRow(*protocol.AROUSAL)]
        for r in self.rows:
            il.addWidget(r)
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f'color: {LINE};')
        il.addWidget(sep)
        il.addWidget(label('Індекс навантаження NASA-TLX', 'dim'))
        for item in protocol.TLX:
            self.rows.append(RatingRow(*item))
            il.addWidget(self.rows[-1])
        il.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        self.rate_btn = button('Зберегти оцінку', primary=True)
        self.rate_btn.clicked.connect(self._save_rating)
        for r in self.rows:
            r.slider.on_touch.append(self._rating_ready)
        lay.addWidget(self.rate_btn, alignment=Qt.AlignRight)
        return w

    def _show_rating(self, summary):
        self.summary = summary
        for r in self.rows:
            r.reset()
        self.rate_btn.setEnabled(False)
        self.rating_shown = time.time()
        self.show_page('rating')

    def _rating_ready(self):
        self.rate_btn.setEnabled(all(r.slider.touched for r in self.rows))

    def _save_rating(self):
        values = {r.key: r.get() for r in self.rows}
        tlx = {key: values[key] for key, *_ in protocol.TLX}
        ratings = {'stress': values['stress'], 'valence': values['valence'], 'arousal': values['arousal'],
                   'tlx': tlx, 'tlx_raw': protocol.tlx_raw(tlx),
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
        self.again_btn = button('Пролетіти цю вправу ще раз')
        self.again_btn.clicked.connect(self._repeat_drill)
        row.addWidget(self.again_btn)
        row.addStretch(1)
        self.next_btn = button('Наступний політ', primary=True)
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
        nxt = self.participant.next_flight(self.session)
        if f.phase == 'drill':
            self.result_title.setText(f'{f.title.capitalize()}: виконано')
            shown, right = s.get('distractions_presented', 0), s.get('distractions_success', 0)
            lines = [f'Пройдено воріт: {s["gates_passed"]}',
                     f'Час: {s["flight_time_s"]:.0f} с' if s.get('flight_time_s') else '',
                     f'Правильних відповідей: {right} із {shown}' if shown else '',
                     ('Пролетіть її ще раз, якщо відповіді ще не стали автоматичними; інакше йдіть далі.' if shown
                      else 'Пролетіть її ще раз, якщо керування ще незвичне; інакше йдіть далі.')]
            self.result_text.setText('<br>'.join(line for line in lines if line))
            self.next_btn.setText('Наступний політ')
            self.show_page('result')
            return
        self.result_title.setText(f'Політ {f.flight}: виконано')
        skipped = len(s.get('skipped_gates_instructed') or [])
        lines = [
            f'Пройдено воріт: {s["gates_passed"]} із {s["gates_total"]}'
            + (f' ({skipped} пропущено за вказівкою)' if skipped else ''),
            f'Час: {s["flight_time_s"]:.0f} с' if s.get('flight_time_s') else 'Час: -',
            (f'Середня відстань від маршруту: {comma(s["route_dev_mean_m"])} м'
             if s.get('route_dev_mean_m') else ''),
            f'Удари: {s["impacts"]} · втрати керування (з відновленням): {s.get("upsets", 0)}'
            + (' · політ закінчився з нахилом понад 45° (аварія)' if s.get('crashed') else ''),
            ('Доставка: виконано, ' + f'{comma(s["delivery_offset_m"])} м від центру майданчика'
             if s.get('delivered') else 'Доставка: не виконано'),
            f'Посадка на майданчик H: {"так" if s.get("landed_on_pad") else "ні"}',
            f'Відповіді на радіо і тривоги: {s.get("distractions_success", 0)} із {s.get("distractions_presented", 0)}',
        ]
        self.result_text.setText('<br>'.join(line for line in lines if line))
        self.next_btn.setText('Наступний політ' if nxt else 'До анкети після сесії')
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
            self._show_questions()

    # ------------------------------------------------------------ questionnaire after the session
    def _build_questions(self):
        w, lay = page()
        lay.addWidget(label('Після сесії', 'title'))
        lay.addWidget(label('Кілька запитань про сесію загалом.', 'subtitle'))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        inner.setObjectName('page')
        il = QVBoxLayout(inner)
        il.setContentsMargins(0, 0, 12, 0)
        self.q_rows = [RatingRow(*item) for item in protocol.SESSION_SCALES]
        for r in self.q_rows:
            r.slider.on_touch.append(self._questions_ready)
            il.addWidget(r)
        il.addWidget(label(f'<b>{protocol.HARDEST[1]}</b>'))
        self.q_hardest = QButtonGroup(self)
        grid = QGridLayout()
        for i, (key, text) in enumerate(protocol.HARDEST[2]):
            r = QRadioButton(text)
            r.setProperty('key', key)
            self.q_hardest.addButton(r)
            grid.addWidget(r, i // 2, i % 2)
        self.q_hardest.buttonClicked.connect(lambda _: self._questions_ready())
        il.addLayout(grid)
        il.addWidget(label(f'<b>{protocol.DISCOMFORT[1]}</b>'))
        self.q_discomfort = []
        grid = QGridLayout()
        for i, (key, text) in enumerate(protocol.DISCOMFORT[2]):
            c = QCheckBox(text)
            c.setProperty('key', key)
            c.stateChanged.connect(lambda _: self._questions_ready())
            self.q_discomfort.append(c)
            grid.addWidget(c, i // 2, i % 2)
        il.addLayout(grid)
        il.addWidget(label(f'<b>{protocol.COMMENT[1]}</b>'))
        self.q_comment = QPlainTextEdit()
        self.q_comment.setFixedHeight(90)
        il.addWidget(self.q_comment)
        il.addStretch(1)
        scroll.setWidget(inner)
        lay.addWidget(scroll, 1)
        self.q_btn = button('Зберегти відповіді', primary=True)
        self.q_btn.clicked.connect(self._save_questions)
        lay.addWidget(self.q_btn, alignment=Qt.AlignRight)
        return w

    def _show_questions(self):
        for r in self.q_rows:
            r.reset()
        self.q_hardest.setExclusive(False)
        for b in self.q_hardest.buttons():
            b.setChecked(False)
        self.q_hardest.setExclusive(True)
        for c in self.q_discomfort:
            c.setChecked(False)
        self.q_comment.setPlainText('')
        self.q_btn.setEnabled(False)
        self.show_page('questions')

    def _questions_ready(self):
        self.q_btn.setEnabled(all(r.slider.touched for r in self.q_rows)
                              and self.q_hardest.checkedButton() is not None
                              and any(c.isChecked() for c in self.q_discomfort))

    def _save_questions(self):
        answers = {r.key: r.get() for r in self.q_rows}
        answers[protocol.HARDEST[0]] = self.q_hardest.checkedButton().property('key')
        answers[protocol.DISCOMFORT[0]] = [c.property('key') for c in self.q_discomfort if c.isChecked()]
        answers[protocol.COMMENT[0]] = self.q_comment.toPlainText().strip()
        labels = {key: question for key, _, question, *_ in protocol.SESSION_SCALES}
        labels.update({protocol.HARDEST[0]: protocol.HARDEST[1], protocol.DISCOMFORT[0]: protocol.DISCOMFORT[1],
                       protocol.COMMENT[0]: protocol.COMMENT[1]})
        choices = {**dict(protocol.HARDEST[2]), **dict(protocol.DISCOMFORT[2])}
        path = self.participant.dir / f'session_{self.session}_questionnaire.json'
        path.write_text(json.dumps({**answers, 'labels': labels, 'choices': choices}, ensure_ascii=False, indent=2))
        self.participant.log(self.session, 'session_questionnaire', **answers)
        self._ask_kss('end')

    # ------------------------------------------------------------ done, processing and the report
    def _build_done(self):
        w, lay = page()
        self.done_title = label('', 'title')
        lay.addWidget(self.done_title)
        self.done_text = label('', 'subtitle', wrap=True)
        lay.addWidget(self.done_text)
        self.done_status = label('', 'status', wrap=True)
        lay.addWidget(self.done_status)
        lay.addStretch(1)
        row = QHBoxLayout()
        self.done_home = button('На початок')
        self.done_home.clicked.connect(lambda: (self._refresh_home(), self.show_page('home')))
        row.addWidget(self.done_home)
        row.addStretch(1)
        self.done_process = button('Обробити запис і відкрити звіт', primary=True)
        self.done_process.clicked.connect(lambda: self._process(extract=True))
        row.addWidget(self.done_process)
        lay.addLayout(row)
        return w

    def _show_done(self):
        self.done_title.setText('Вільний політ записано' if self.free else 'Сесію завершено')
        self.done_text.setText('Дякуємо. Запис збережено в папці користувача. Обробка відео (обличчя, пульс, погляд, '
                               'емоції) триває приблизно третину тривалості запису; після неї відкриється сторінка '
                               'звіту в браузері.')
        self.done_status.setText('')
        self.show_page('done')
        self.free = False
        self.session = None
        self._update_buttons()
        self.done_process.setEnabled(self.post is None)

    def _process(self, extract):
        """Signals from the videos of the user (only those not yet processed), then the report page."""
        p = self.participant
        if p is None or self.post is not None:
            return
        report = [str(RESEARCH_PYTHON), '-m', 'opstate.report', str(p.dir), '--open']
        steps = [('Формування звіту ...', report)]
        if extract:
            steps.insert(0, ('Обробка відео: обличчя, пульс, погляд, емоції ...',
                             [str(RESEARCH_PYTHON), '-m', 'opstate.extract.session', str(p.dir)]))
        self.post_steps = steps
        self.post_log = open(p.dir / 'process.log', 'w')
        self._next_step()

    def _next_step(self):
        if not self.post_steps:
            self.post = None
            self.post_log.close()
            self._post_text('Звіт відкрито в браузері.')
            self._update_buttons()
            self.done_process.setEnabled(True)
            return
        self.post_text, command = self.post_steps.pop(0)
        self.post_started = time.time()
        self.post = subprocess.Popen(command, stdout=self.post_log, stderr=subprocess.STDOUT,
                                     cwd=str(EXPERIMENT.parent / 'research'))
        self._update_buttons()
        self.done_process.setEnabled(False)

    def _post_text(self, text):
        self.post_status.setText(text)
        self.done_status.setText(text)

    def _poll_post(self):
        code = self.post.poll()
        if code is None:
            self._post_text(f'{self.post_text}  {time.time() - self.post_started:.0f} с')
        elif code == 0:
            self._next_step()
        else:
            self.post, self.post_steps = None, []
            self.post_log.close()
            self._post_text('Обробка зупинилася з помилкою. Див. process.log у папці користувача.')
            self._update_buttons()
            self.done_process.setEnabled(True)

    # ------------------------------------------------------------ timer
    def _tick(self):
        if self.post is not None:
            self._poll_post()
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
            if QMessageBox.question(self, 'Триває політ', 'Триває політ. Зупинити його і вийти?') \
                    != QMessageBox.Yes:
                event.ignore()
                return
            if self.fly is not None:            # the flight may have ended while the question was open
                self.fly.terminate()
        self.preview_timer.stop()
        if self.post is not None:
            self.post.terminate()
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
