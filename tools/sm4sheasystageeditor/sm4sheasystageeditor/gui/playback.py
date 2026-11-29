"""Playback: the bar under the viewport (play / pause, step, the frame slider, loop, speed) and the timeline (every
element that plays over time, its loop length, where its timing comes from, the current frame)."""
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLabel, QScrollArea, QSlider, QToolButton, QWidget

from . import icons as I

SPEEDS = (0.25, 0.5, 1.0, 1.5, 2.0)


class PlayBar(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.view = win.view
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 2, 6, 2)
        self.play = QToolButton()
        self.play.setDefaultAction(win.act_play)
        self.play.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        h.addWidget(self.play)
        for act in (win.act_step_back, win.act_step_fwd, win.act_rewind):
            b = QToolButton()
            b.setDefaultAction(act)
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            h.addWidget(b)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 60)
        self.slider.setToolTip('The frame shown (drag to scrub; Home: frame 0)')
        self.slider.setAccessibleName('Frame')
        self.slider.valueChanged.connect(self._slid)
        h.addWidget(self.slider, 1)
        self.label = QLabel()
        self.label.setMinimumWidth(170)
        self.label.setAccessibleName('Current frame')
        h.addWidget(self.label)
        self.loop = QCheckBox('Loop')
        self.loop.setChecked(True)
        self.loop.setToolTip('Each animation loops on its own length (off: it stops on its last frame)')
        self.loop.toggled.connect(self._loop)
        h.addWidget(self.loop)
        h.addWidget(QLabel('Speed'))
        self.speed = QComboBox()
        for s in SPEEDS:
            self.speed.addItem('%gx' % s, s)
        self.speed.setCurrentIndex(SPEEDS.index(1.0))
        self.speed.setToolTip('Playback speed (1x: the game\'s 60 frames a second)')
        self.speed.currentIndexChanged.connect(lambda _i: setattr(self.view, 'speed', self.speed.currentData()))
        h.addWidget(self.speed)
        self._busy = False
        self.view.frame_changed = self.show_frame

    def set_length(self, n):
        self.view.length = max(1, int(n))
        self.slider.setRange(0, self.view.length - 1)
        self.show_frame(self.view.frame)

    def show_frame(self, f):
        self._busy = True
        self.slider.setValue(int(f))
        self._busy = False
        self.label.setText('frame %d / %d  (%.2f s)' % (int(f), self.view.length, f / 60.0))
        self.win.act_play.setChecked(self.view.playing)
        self.win.act_play.setText('Pause' if self.view.playing else 'Play')
        self.win.act_play.setIconText('Pause' if self.view.playing else 'Play')
        want = 'pause' if self.view.playing else 'play'
        if self.win.act_play.data() != want:
            self.win.act_play.setData(want)
            self.win.act_play.setIcon(I.icon(want, self.win.theme.c['text']))
        if self.win.timeline is not None:
            self.win.timeline.update()

    def _slid(self, v):
        if not self._busy:
            self.view.seek(v)

    def _loop(self, on):
        self.view.loop = on
        self.view.update()


class Timeline(QWidget):
    """a row per element: its name, a bar over the timeline (its loops marked), its markers (texture swaps,
    visibility changes, sounds), the current frame; elements timed by the game's code shown as such"""
    LABEL = 330

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.els = []
        self.setMinimumHeight(60)
        self.setAccessibleName('Timeline')
        self.setToolTip('Click or drag on the bars to go to a frame')

    def set_elements(self, els):
        self.els = els
        self.setMinimumHeight(24 + 20 * max(1, len(els)))
        self.update()

    def _x(self, f):
        n = max(1, self.win.view.length)
        return self.LABEL + (self.width() - self.LABEL - 12) * f / n

    def paintEvent(self, _e):
        th = self.win.theme
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), th.color('base'))
        n = max(1, self.win.view.length)
        fm = p.fontMetrics()
        y = 4
        p.setPen(th.color('dim'))
        p.drawText(QRectF(6, y, self.LABEL - 10, 16), Qt.AlignLeft | Qt.AlignVCenter, 'Element (where its timing is)')
        step = 600 if n > 3000 else 60 if n > 300 else 10
        for f in range(0, n + 1, step):
            x = self._x(f)
            p.drawLine(int(x), y + 12, int(x), y + 16)
            if f % (step * (5 if n > 3000 else 2)) == 0:
                p.drawText(QRectF(x - 30, y, 60, 12), Qt.AlignCenter, '%d' % f)
        y += 20
        for e in self.els:
            p.setPen(th.color('text'))
            txt = '%s  [%s]' % (e.label, e.source)
            p.drawText(QRectF(6, y, self.LABEL - 10, 16), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(txt, Qt.ElideMiddle, self.LABEL - 12))
            x0, x1 = self._x(0), self._x(n)
            if e.kind == 'game':
                p.setPen(QPen(th.color('dim'), 1, Qt.DashLine))
                p.drawRect(QRectF(x0, y + 2, x1 - x0, 12))
                p.setPen(th.color('dim'))
                p.drawText(QRectF(x0 + 6, y, x1 - x0, 16), Qt.AlignLeft | Qt.AlignVCenter,
                           'timing set by the game: %s' % e.note)
            elif e.kind == 'static' or e.length <= 1:
                p.setPen(th.color('dim'))
                p.drawText(QRectF(x0 + 6, y, x1 - x0, 16), Qt.AlignLeft | Qt.AlignVCenter, e.note or 'fixed')
            else:
                L = e.length
                p.setPen(Qt.NoPen)
                p.setBrush(th.color('highlight'))
                p.drawRoundedRect(QRectF(x0, y + 3, self._x(min(L, n)) - x0, 10), 3, 3)
                p.setPen(QPen(th.color('text'), 1))
                k = L
                while k < n and L > 0:              # where it loops
                    x = self._x(k)
                    p.drawLine(int(x), y + 1, int(x), y + 15)
                    k += L
                p.setPen(QPen(th.color('select'), 1.5))
                for m in e.markers:
                    if 0 <= m <= n:
                        x = self._x(m)
                        p.drawLine(int(x), y + 3, int(x), y + 13)
                p.setPen(th.color('text'))
                p.drawText(QRectF(x1 - 160, y, 156, 16), Qt.AlignRight | Qt.AlignVCenter,
                           '%d frames%s' % (L, ', loops' if L < n else ''))
            y += 20
        x = self._x(self.win.view.frame)
        p.setPen(QPen(th.color('select'), 2))
        p.drawLine(int(x), 2, int(x), self.height())
        p.end()

    def _seek(self, e):
        x = e.position().x()
        if x >= self.LABEL:
            n = max(1, self.win.view.length)
            self.win.view.seek((x - self.LABEL) / max(1, self.width() - self.LABEL - 12) * n)

    def mousePressEvent(self, e):
        self._seek(e)

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            self._seek(e)


def timeline_scroll(tl):
    s = QScrollArea()
    s.setWidgetResizable(True)
    s.setWidget(tl)
    return s


__all__ = ['PlayBar', 'Timeline', 'timeline_scroll', 'I']
