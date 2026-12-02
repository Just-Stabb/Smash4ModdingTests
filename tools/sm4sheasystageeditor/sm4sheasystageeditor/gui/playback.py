"""Playback: the bar under the viewport (play / pause, step, the frame slider, loop, speed) and the timeline (every
element that plays over time, its loop length, where its timing comes from, the current frame)."""
from PySide6.QtCore import QEvent, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import (QCheckBox, QComboBox, QHBoxLayout, QLabel, QScrollArea, QSlider, QToolButton,
                               QVBoxLayout, QWidget)

from . import icons as I

SPEEDS = (0.25, 0.5, 1.0, 1.5, 2.0)


class PlayBar(QWidget):
    """one row; under the viewport of a narrow window (or with large text) the frame slider and the frame go on a
    second row, so every control keeps its words"""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.view = win.view
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 2, 6, 2)
        v.setSpacing(2)
        self.row1 = h = QHBoxLayout()
        self.row2 = QHBoxLayout()
        v.addLayout(self.row1)
        v.addLayout(self.row2)
        self.play = QToolButton()
        self.play.setDefaultAction(win.act_play)
        self.play.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        h.addWidget(self.play)
        self.buttons = [self.play]
        for act in (win.act_step_back, win.act_step_fwd, win.act_rewind):
            b = QToolButton()
            b.setDefaultAction(act)
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            h.addWidget(b)
            self.buttons.append(b)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 60)
        self.slider.setToolTip('The frame shown (drag to scrub; Home: frame 0)')
        self.slider.setAccessibleName('Frame')
        self.slider.setMinimumWidth(80)
        self.slider.valueChanged.connect(self._slid)
        self.label = QLabel()
        self.label.setAccessibleName('Current frame')
        self.loop = QCheckBox('Loop')
        self.loop.setChecked(True)
        self.loop.setToolTip('Each animation loops on its own length (off: it stops on its last frame)')
        self.loop.toggled.connect(self._loop)
        self.speed_label = QLabel('Speed')
        self.speed = QComboBox()
        for s in SPEEDS:
            self.speed.addItem('%gx' % s, s)
        self.speed.setCurrentIndex(SPEEDS.index(1.0))
        self.speed.setToolTip('Playback speed (1x: the game\'s 60 frames a second)')
        self.speed.setAccessibleName('Speed')
        self.speed_label.setBuddy(self.speed)
        self.speed.currentIndexChanged.connect(self._speed)
        self.tail = [self.loop, self.speed_label, self.speed]
        self.compact = None
        self._fit_label()
        self._arrange('wide')
        self._busy = False
        self.view.frame_changed = self.show_frame

    def first_focus(self):
        return self.play

    def _fit_label(self):
        """room for the frame text at the current text size, and the widths the bar needs in each of its forms"""
        self.label.setMinimumWidth(self.label.fontMetrics().horizontalAdvance('frame 0000 / 0000  (000.00 s)') + 8)
        old = [b.toolButtonStyle() for b in self.buttons]
        w = {}
        for style in (Qt.ToolButtonTextBesideIcon, Qt.ToolButtonIconOnly):
            for b in self.buttons[1:]:
                b.setToolButtonStyle(style)
            w[style] = sum(b.sizeHint().width() for b in self.buttons)
        for b, st in zip(self.buttons, old):
            b.setToolButtonStyle(st)
        m = self.layout().contentsMargins()
        sp = 6
        tail = sum(x.sizeHint().width() for x in self.tail) + sp * (len(self.tail) + len(self.buttons)) + m.left() \
            + m.right()
        self.need = {'wide': w[Qt.ToolButtonTextBesideIcon] + tail + self.label.minimumWidth() + 160,
                     'rows': w[Qt.ToolButtonTextBesideIcon] + tail + 20,
                     'icons': w[Qt.ToolButtonIconOnly] + tail + 20}

    def _form(self):
        w = self.width()
        return 'wide' if w >= self.need['wide'] else 'rows' if w >= self.need['rows'] else 'icons'

    def _arrange(self, form):
        """wide: one row; rows: the slider and the frame on a second row; icons: that, and the step buttons show
        their icons only (their names in their tooltips)"""
        if form == self.compact:
            return
        self.compact = form
        for row in (self.row1, self.row2):
            while row.count():
                row.takeAt(0)
        for b in self.buttons[1:]:
            b.setToolButtonStyle(Qt.ToolButtonIconOnly if form == 'icons' else Qt.ToolButtonTextBesideIcon)
            b.setAccessibleName(b.defaultAction().text())
        for b in self.buttons:
            self.row1.addWidget(b)
        if form != 'wide':
            self.row1.addStretch(1)
            for w in self.tail:
                self.row1.addWidget(w)
            self.row2.addWidget(self.slider, 1)
            self.row2.addWidget(self.label)
        else:
            self.row1.addWidget(self.slider, 1)
            self.row1.addWidget(self.label)
            for w in self.tail:
                self.row1.addWidget(w)
        order = self.buttons + (self.tail + [self.slider] if form != 'wide' else [self.slider] + self.tail)
        for a, b in zip(order, order[1:]):
            QWidget.setTabOrder(a, b)
        # the bar never asks for more room than its narrowest form needs
        self.setMinimumWidth(max(self.need['icons'], self.label.minimumWidth() + self.slider.minimumWidth() + 30))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._arrange(self._form())

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange and hasattr(self, 'need'):
            QTimer.singleShot(0, self._refit)          # once the buttons have the new font too

    def _refit(self):
        self._fit_label()
        self.compact = None
        self._arrange(self._form())

    def set_speed(self, sp, store=True):
        i = self.speed.findData(sp)
        if i < 0:
            i = SPEEDS.index(1.0)
        self._store_speed = store
        self.speed.setCurrentIndex(i)
        self._store_speed = True
        self.view.speed = self.speed.currentData()

    def _speed(self, _i):
        self.view.speed = self.speed.currentData()
        if getattr(self, '_store_speed', True) and self.win.settings.get('speed') != self.view.speed:
            self.win.set_setting('speed', self.view.speed)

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
        if getattr(self.win, 'keys', None) is not None:
            self.win.keys.update_frame()

    def _slid(self, v):
        if not self._busy:
            self.view.seek(v)

    def _loop(self, on):
        self.view.loop = on
        self.view.update()
        if self.win.settings.get('loop') != on:
            self.win.set_setting('loop', on)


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
            elif e.kind == 'spans':                 # (1.16) forms / events: labelled spans
                cols = ('highlight', 'spawn', 'respawn', 'gimmick', 'live', 'blast')
                titles = sorted({t for _a, _b, t in e.spans})
                for a, b, t in e.spans:
                    xa, xb = self._x(a), self._x(b)
                    p.setPen(Qt.NoPen)
                    c = th.color(cols[titles.index(t) % len(cols)])
                    c.setAlpha(150)
                    p.setBrush(c)
                    p.drawRoundedRect(QRectF(xa, y + 2, max(2.0, xb - xa), 12), 2, 2)
                    if xb - xa > 30:
                        p.setPen(th.color('text'))
                        p.drawText(QRectF(xa + 3, y, xb - xa - 4, 16), Qt.AlignLeft | Qt.AlignVCenter,
                                   fm.elidedText(t, Qt.ElideRight, int(xb - xa - 4)))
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
