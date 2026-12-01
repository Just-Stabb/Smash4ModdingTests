"""(1.5) The keys of a part in the Timeline tab: its animation's length and play mode, a lane per channel (position,
rotation, scale) of the bone picked, the keys on them (add, select, drag, delete, copy / paste, easing, values), the
frame shown. Every change is one undo step (Editor.add_key / move_keys / ...); the viewport plays the .omo the keys
make (what the game plays), so a change shows at once.

Keys are drawn by their easing's shape, not by colour only: linear a diamond, ease in / out / in-out a circle with a
mark on the eased side, step a square; selected keys are filled and outlined thicker. Mouse: click a key to select it
(Ctrl: one more), drag to move (whole frames, the snap's step), click elsewhere to go to that frame, double-click a
lane to key that channel there; right-click for the menu. Keys (on the lanes): Del deletes, Ctrl+C / Ctrl+V copy and
paste at the frame shown, K keys the bone here, Left / Right go to the previous / next key.

(1.9) "Keys of" picks a bone, a material (its colour gain and effect gain: r, g, b, a) or the meshes' visibility (a
lane per mesh, 1 shown / 0 hidden); Plays has Once (held at its last frame); Starts sets when it starts in game (the
match's start, after a time, a fighter touching an area / landing on a platform, a 1.8 hazard set off, another
animation's end) and the frame the preview starts it on for an event the editor can't see."""
from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QHBoxLayout, QLabel, QMenu, QPushButton, QSpinBox,
                               QToolTip, QVBoxLayout, QWidget)

from .. import keyframes as KF
from .panels import Flow, Spins, Wrap, spin

SNAPS = (1, 2, 5, 10, 15, 30, 60)


def key_frame_at(anim, frames, view_frame, loop=True):
    """the key frame (0 .. length) the viewport shows at its frame (the game's loop of the written .omo)"""
    if anim is None:
        return 0
    from ..render import motion_frame
    k = motion_frame(view_frame, frames, loop)
    if not loop and k >= frames - 1 and anim.get('mode', 'loop') == 'loop':
        return anim['length']                    # held on the last frame (Loop off)
    return KF.key_frame(anim, k)


class KeyLanes(QWidget):
    """the lanes: a ruler, then position / rotation / scale of the bone picked"""
    seek = Signal(int)

    def __init__(self, ed_box):
        super().__init__()
        self.box = ed_box
        self.sel = set()                 # {(bone, channel, frame)}
        self.drag = None                 # (start x, [refs], frame offset so far)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAccessibleName('Key lanes')
        self.setToolTip('')
        self.setMouseTracking(True)
        self._fit()

    def _fit(self):
        fm = self.fontMetrics()
        self.row = max(22, fm.height() + 10)
        self.label = fm.horizontalAdvance('Position  ') + 24
        self.setMinimumHeight(self.row * 4 + 8)

    def channels(self):
        return self.box.channels()
        self.setMinimumWidth(self.label + 160)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._fit()

    @property
    def anim(self):
        return self.box.anim()

    def _x(self, f):
        a = self.anim
        n = max(1, a['length'] if a else 1)
        return self.label + (self.width() - self.label - 14) * f / n

    def _f(self, x):
        a = self.anim
        n = max(1, a['length'] if a else 1)
        return (x - self.label) / max(1, self.width() - self.label - 14) * n

    def _lane(self, y):
        k = int((y - self.row) // self.row)
        chans = self.channels()
        return chans[k] if 0 <= k < len(chans) else None

    def _key_at(self, pos):
        a = self.anim
        if a is None:
            return None
        ch = self._lane(pos.y())
        if ch is None:
            return None
        best, bd = None, 9.0 + self.row * 0.15
        for k in KF.keys(a, self.box.bone, ch):
            d = abs(self._x(k[0] + self._drag_off(self.box.bone, ch, k[0])) - pos.x())
            if d <= bd:
                best, bd = (self.box.bone, ch, k[0]), d
        return best

    def _drag_off(self, b, ch, f):
        if self.drag and (b, ch, f) in self.drag[1]:
            return self.drag[2]
        return 0

    # ---- drawing
    def paintEvent(self, _e):
        th = self.box.win.theme
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), th.color('base'))
        a = self.anim
        fm = p.fontMetrics()
        r = self.row
        if a is None:
            p.end()
            return
        L = a['length']
        # the ruler
        p.setPen(th.color('dim'))
        step = next(s for s in (1, 2, 5, 10, 20, 30, 60, 120, 300, 600, 1200, 3000, 6000, 12000, 30000, 60000)
                    if (self.width() - self.label) * s / max(1, L) >= fm.horizontalAdvance('00000') + 6)
        p.drawText(QRectF(6, 0, self.label - 10, r), Qt.AlignLeft | Qt.AlignVCenter, 'frame')
        f = 0
        while f <= L:
            x = self._x(f)
            p.drawLine(int(x), r - 5, int(x), r - 1)
            p.drawText(QRectF(x - 40, 0, 80, r - 5), Qt.AlignCenter, '%d' % f)
            f += step
        # the lanes
        chans = self.channels()
        self.setMinimumHeight(self.row * (max(3, len(chans)) + 1) + 8)
        for i, ch in enumerate(chans):
            y = r * (i + 1)
            p.setPen(Qt.NoPen)
            p.setBrush(th.color('alt') if i % 2 == 0 else th.color('base'))
            p.drawRect(QRectF(0, y, self.width(), r))
            p.setPen(th.color('text'))
            p.drawText(QRectF(6, y, self.label - 10, r), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(KF.CHANNEL_TITLES.get(ch, ch), Qt.ElideRight, int(self.label - 10)))
            ks = KF.keys(a, self.box.bone, ch)
            pts = [(self._x(k[0] + self._drag_off(self.box.bone, ch, k[0])), k) for k in ks]
            p.setPen(QPen(th.color('dim'), 1))
            for (x0, k0), (x1, _k1) in zip(pts, pts[1:]):       # segments: dashed when the value holds (step)
                p.setPen(QPen(th.color('dim'), 1, Qt.DashLine if k0[2] == 'step' else Qt.SolidLine))
                p.drawLine(QPointF(x0, y + r / 2), QPointF(x1, y + r / 2))
            if a['mode'] == 'loop' and len(pts) > 1:              # the loop's join back to the first key
                p.setPen(QPen(th.color('dim'), 1, Qt.DotLine))
                p.drawLine(QPointF(pts[-1][0], y + r / 2), QPointF(self._x(L), y + r / 2))
            for x, k in pts:
                self._draw_key(p, th, x, y + r / 2, k[2], (self.box.bone, ch, k[0]) in self.sel)
        # the end of the animation, the frame shown
        bottom = r * (len(chans) + 1)
        p.setPen(QPen(th.color('text'), 1, Qt.DashLine))
        p.drawLine(int(self._x(L)), r, int(self._x(L)), bottom)
        x = self._x(self.box.cursor())
        p.setPen(QPen(th.color('select'), 2))
        p.drawLine(int(x), 0, int(x), bottom)
        p.end()

    def _draw_key(self, p, th, x, y, ease, on):
        s = max(5.0, self.row * 0.3)
        p.setPen(QPen(th.color('select') if on else th.color('text'), 3 if on else 1.4))
        p.setBrush(th.color('select') if on else th.color('base'))
        if ease == 'step':
            p.drawRect(QRectF(x - s * 0.8, y - s * 0.8, s * 1.6, s * 1.6))
        elif ease == 'linear':
            path = QPainterPath()
            path.moveTo(x, y - s)
            path.lineTo(x + s, y)
            path.lineTo(x, y + s)
            path.lineTo(x - s, y)
            path.closeSubpath()
            p.drawPath(path)
        else:
            p.drawEllipse(QPointF(x, y), s * 0.9, s * 0.9)
            p.setPen(QPen(th.color('text'), 1.4))           # the eased side(s): a tick
            if ease in ('in', 'inout'):
                p.drawLine(QPointF(x - s * 1.5, y - s * 0.6), QPointF(x - s * 1.5, y + s * 0.6))
            if ease in ('out', 'inout'):
                p.drawLine(QPointF(x + s * 1.5, y - s * 0.6), QPointF(x + s * 1.5, y + s * 0.6))

    # ---- mouse and keys
    def mousePressEvent(self, e):
        self.setFocus()
        pos = e.position()
        hit = self._key_at(pos)
        if e.button() == Qt.RightButton:
            if hit and hit not in self.sel:
                self.sel = {hit}
                self.box.selection_changed()
            self._menu(e.globalPosition().toPoint(), pos)
            return
        if e.button() != Qt.LeftButton:
            return
        ctrl = bool(e.modifiers() & (Qt.ControlModifier | Qt.ShiftModifier))
        if hit:
            if ctrl:
                self.sel ^= {hit}
            elif hit not in self.sel:
                self.sel = {hit}
            self.drag = (pos.x(), sorted(self.sel), 0)
        else:
            if not ctrl:
                self.sel = set()
            if pos.x() >= self.label - 4:
                self.seek.emit(int(round(max(0, self._f(pos.x())))))
        self.box.selection_changed()
        self.update()

    def mouseMoveEvent(self, e):
        if self.drag and e.buttons() & Qt.LeftButton:
            x0, refs, _ = self.drag
            snap = self.box.snap()
            df = int(round((self._f(e.position().x()) - self._f(x0)) / snap)) * snap
            L = self.anim['length']
            lo = min(f for _b, _c, f in refs)
            hi = max(f for _b, _c, f in refs)
            df = max(-lo, min(L - hi, df))
            self.drag = (x0, refs, df)
            self.update()
        elif not self.drag and e.buttons() & Qt.LeftButton and e.position().x() >= self.label - 4:
            self.seek.emit(int(round(max(0, self._f(e.position().x())))))

    def mouseReleaseEvent(self, e):
        if self.drag:
            _x0, refs, df = self.drag
            self.drag = None
            if df:
                self.box.move_keys(refs, df)
            self.update()

    def mouseDoubleClickEvent(self, e):
        ch = self._lane(e.position().y())
        if ch is None or self._key_at(e.position()) or e.position().x() < self.label - 4:
            return
        self.box.add_key(ch, int(round(max(0, self._f(e.position().x())) / self.box.snap())) * self.box.snap())

    def keyPressEvent(self, e):
        k, m = e.key(), e.modifiers()
        if k in (Qt.Key_Delete, Qt.Key_Backspace):
            self.box.delete_keys()
        elif k == Qt.Key_C and m & Qt.ControlModifier:
            self.box.copy_keys()
        elif k == Qt.Key_V and m & Qt.ControlModifier:
            self.box.paste_keys()
        elif k == Qt.Key_K:
            self.box.add_key('all')
        elif k == Qt.Key_Left:
            self.box.jump(-1)
        elif k == Qt.Key_Right:
            self.box.jump(1)
        elif k == Qt.Key_A and m & Qt.ControlModifier:
            a = self.anim
            self.sel = {(self.box.bone, ch, kk[0]) for ch in self.channels() for kk in KF.keys(a, self.box.bone, ch)} \
                if a else set()
            self.box.selection_changed()
            self.update()
        else:
            super().keyPressEvent(e)

    def event(self, e):
        if e.type() == QEvent.ToolTip:
            hit = self._key_at(QPointF(e.pos()))
            a = self.anim
            if hit and a:
                b, ch, f = hit
                k = next(kk for kk in KF.keys(a, b, ch) if kk[0] == f)
                QToolTip.showText(e.globalPos(), '%s key of %s at frame %d: %s (%s); %s to the next key' % (
                    KF.CHANNEL_TITLES.get(ch, ch), b, f, ', '.join('%.3g' % v for v in k[1]),
                    KF.UNITS.get(ch, KF.UNITS['vis']), KF.EASE_TITLES[k[2]]), self)
            else:
                ch = self._lane(e.pos().y())
                QToolTip.showText(e.globalPos(), ('%s keys: click a key to select it (Ctrl: several), drag to move '
                                                  'it, double-click to add one; Del, Ctrl+C / Ctrl+V' %
                                                  KF.CHANNEL_TITLES.get(ch, ch)) if ch else
                                  'Click or drag to go to a frame', self)
            return True
        return super().event(e)

    def _menu(self, gpos, pos):
        m = QMenu(self)
        ch = self._lane(pos.y())
        f = int(round(max(0, self._f(pos.x())) / self.box.snap())) * self.box.snap()
        if ch:
            m.addAction('Add a %s key at frame %d' % (KF.CHANNEL_TITLES.get(ch, ch).lower(), f),
                        lambda: self.box.add_key(ch, f))
        if self.box.bone != KF.VIS:
            m.addAction('Key %s here (K)' % ', '.join(KF.CHANNEL_TITLES[c].lower() for c in self.channels()),
                        lambda: self.box.add_key('all'))
        m.addSeparator()
        on = bool(self.sel)
        a = m.addAction('Delete the selected keys (Del)', self.box.delete_keys)
        a.setEnabled(on)
        a = m.addAction('Copy the selected keys (Ctrl+C)', self.box.copy_keys)
        a.setEnabled(on)
        a = m.addAction('Paste at the frame shown (Ctrl+V)', self.box.paste_keys)
        a.setEnabled(bool(self.box.win.ed and self.box.win.ed.key_clip))
        em = m.addMenu('Easing to the next key')
        em.setEnabled(on)
        for e_ in KF.EASES:
            em.addAction(KF.EASE_TITLES[e_], lambda e_=e_: self.box.set_ease(e_))
        m.exec(gpos)


class KeyEditor(QWidget):
    """the keys of the selected part (the Timeline tab's upper half)"""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.part = None
        self.bone = None
        self._busy = False
        v = QVBoxLayout(self)
        v.setContentsMargins(6, 4, 6, 4)
        v.setSpacing(4)
        self.title = Wrap('')
        self.title.setObjectName('title')
        self.title.setAccessibleName('Keys of')
        v.addWidget(self.title)
        self.hint = Wrap('')
        self.hint.setObjectName('hint')
        v.addWidget(self.hint)
        # what is animated, how long, how
        self.head = QWidget()
        f = Flow(self.head)
        self.bone_box = QComboBox()
        self.bone_box.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self.bone_box.setToolTip('What the lanes key: a bone (position, rotation, scale; an imported model has one), '
                                 'a material (its colour gain and effect gain: red, green, blue, alpha) or the meshes\' '
                                 'visibility (a lane per mesh)')
        self.bone_box.setAccessibleName('Keys of')
        self.bone_box.currentIndexChanged.connect(self._bone)
        f.addWidget(self._labelled('Keys of', self.bone_box))
        self.length = QSpinBox()
        self.length.setRange(1, KF.MAX_FRAMES - 1)
        self.length.setKeyboardTracking(False)
        self.length.setToolTip('The animation\'s length in frames (60 a second): it plays from frame 0 to here, then '
                               'again (keys past a shorter length are dropped)')
        self.length.setAccessibleName('Length in frames')
        self.length.valueChanged.connect(self._length)
        f.addWidget(self._labelled('Length', self.length))
        self.mode = QComboBox()
        self.mode.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        for m in KF.MODES:
            self.mode.addItem(KF.MODE_TITLES[m], m)
        self.mode.setToolTip('Loop: from frame 0 to the length, again and again. Ping-pong: there and back (written '
                             'into the frames). Once: to the length, then it holds its last frame (in game: '
                             'Sm4shCloneTool 2.8 turns the part\'s loop off, the game\'s own one-shot calls)')
        self.mode.setAccessibleName('Play mode')
        self.mode.activated.connect(self._mode)
        f.addWidget(self._labelled('Plays', self.mode))
        self.snap_box = QComboBox()
        for s in SNAPS:
            self.snap_box.addItem('%d frame%s' % (s, '' if s == 1 else 's'), s)
        self.snap_box.setToolTip('Dragged and added keys land on multiples of this many frames (keys are always on '
                                 'whole frames)')
        self.snap_box.setAccessibleName('Snap keys to')
        f.addWidget(self._labelled('Snap', self.snap_box))
        v.addWidget(self.head)
        # (1.9) when it starts
        self.start_row = QWidget()
        f = Flow(self.start_row)
        self.event = QComboBox()
        self.event.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        for ev in KF.EVENTS:
            self.event.addItem(KF.EVENT_TITLES[ev], ev)
        self.event.setToolTip('When the animation starts in game (Sm4shCloneTool 2.8 on the stage clones): until then '
                              'the part holds its first frame')
        self.event.setAccessibleName('Starts')
        self.event.activated.connect(self._event)
        f.addWidget(self._labelled('Starts', self.event))
        self.event_value = QDoubleSpinBox()
        self.event_value.setDecimals(2)
        self.event_value.setRange(0, 999999)
        self.event_value.setKeyboardTracking(False)
        self.event_value.setAccessibleName('Event value')
        self.event_value.valueChanged.connect(self._event_value)
        self.event_value_box = self._labelled('n', self.event_value)
        f.addWidget(self.event_value_box)
        self.preview = QSpinBox()
        self.preview.setRange(0, KF.MAX_FRAMES)
        self.preview.setKeyboardTracking(False)
        self.preview.setToolTip('The frame the editor\'s playback starts it on (a fighter or a hazard the editor can\'t '
                                'see); the game starts it when the event comes')
        self.preview.setAccessibleName('Preview at frame')
        self.preview.valueChanged.connect(self._preview)
        self.preview_box = self._labelled('Preview at frame', self.preview)
        f.addWidget(self.preview_box)
        self.restart = QCheckBox('Restarts')                 # (1.10) Sm4shCloneTool 2.9: z bit 1
        self.restart.setToolTip('(1.10) It starts again from frame 0 each time its event comes again (a fighter touches '
                                'the area again, lands again, the hazard goes off again, the other animation ends '
                                'again; a time: every that many seconds). Off: it starts once a match')
        self.restart.setAccessibleName('Restarts each time its event comes again')
        self.restart.toggled.connect(self._restart)
        f.addWidget(self.restart)
        self.when = Wrap('')
        self.when.setObjectName('hint')
        f.addWidget(self.when)
        v.addWidget(self.start_row)
        # the key buttons
        self.tools = QWidget()
        f = Flow(self.tools)
        self.buttons = {}
        for key, text, tip, fn in (
                ('add', 'Add key (K)', 'Key position, rotation and scale of the bone at the frame shown (each at its '
                                       'value there now)', lambda: self.add_key('all')),
                ('delete', 'Delete keys', 'Delete the selected keys (Del on the lanes)', self.delete_keys),
                ('copy', 'Copy', 'Copy the selected keys (Ctrl+C on the lanes)', self.copy_keys),
                ('paste', 'Paste', 'Paste the copied keys at the frame shown (Ctrl+V on the lanes)', self.paste_keys),
                ('prev', 'Previous key', 'Go to the previous key (Left on the lanes)', lambda: self.jump(-1)),
                ('next', 'Next key', 'Go to the next key (Right on the lanes)', lambda: self.jump(1))):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            f.addWidget(b)
            self.buttons[key] = b
        self.ease = QComboBox()
        self.ease.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        for e in KF.EASES:
            self.ease.addItem(KF.EASE_TITLES[e], e)
        self.ease.setToolTip('How the selected keys ease to the next key: linear, ease in (slow start), ease out (slow '
                             'end), ease in-out, step (hold the value, then jump)')
        self.ease.setAccessibleName('Easing')
        self.ease.activated.connect(lambda _i: self.set_ease(self.ease.currentData()))
        f.addWidget(self._labelled('Easing', self.ease))
        v.addWidget(self.tools)
        # the selected keys' value
        self.values = QWidget()
        h = QHBoxLayout(self.values)
        h.setContentsMargins(0, 0, 0, 0)
        self.value_label = QLabel('Value')
        h.addWidget(self.value_label)
        self.vx, self.vy, self.vz, self.vw = (spin(-100000, 100000, 3, 1.0, 'the selected keys\' value, %s' % a)
                                              for a in 'xyzw')
        for k, s in enumerate((self.vx, self.vy, self.vz, self.vw)):
            s.valueChanged.connect(lambda val, k=k: self._value(k, val))
        self.spins = Spins(self.vx, self.vy, self.vz, self.vw)
        h.addWidget(self.spins, 1)
        v.addWidget(self.values)
        self.lanes = KeyLanes(self)
        self.lanes.seek.connect(lambda f: self.win.view.seek(f))
        v.addWidget(self.lanes)
        self.animate = QPushButton('Animate with keys')
        self.animate.setToolTip('Make the selected part ready for keys: a dyr_ folder with a skeleton (an imported '
                                'model gets one bone at its middle), the collision under it bound to it')
        self.animate.clicked.connect(self._animate)
        self.animate_row = QWidget()
        f = Flow(self.animate_row)
        f.addWidget(self.animate)
        v.addWidget(self.animate_row)
        self.setAccessibleName('Keys')
        self.refresh()

    def _labelled(self, text, w):
        box = QWidget()
        h = QHBoxLayout(box)
        h.setContentsMargins(0, 0, 0, 0)
        lab = QLabel(text)
        lab.setBuddy(w)
        h.addWidget(lab)
        h.addWidget(w)
        return box

    # ---- state
    def p(self):
        ed = self.win.ed
        if ed is None or ed.doc is None or self.part not in ed.doc.parts:
            return None
        return ed.doc.parts[self.part]

    def anim(self):
        p = self.p()
        return p.keys if p is not None and p.keyed else None

    def snap(self):
        return self.snap_box.currentData() or 1

    def frames(self):
        p = self.p()
        an = p.animation() if p is not None else None
        return an.frames if an is not None else (KF.written_frames(self.anim()) if self.anim() else 1)

    def cursor(self):
        """the key frame the viewport shows (the part's own clock: (1.9) its start, once)"""
        a = self.anim()
        if a is None:
            return 0
        from .. import events as EV
        f, loop = EV.part_frame(self.win.ed.doc, self.part, self.win.view.frame, self.win.view.loop)
        return key_frame_at(a, KF.written_frames(a), f, loop)

    def channels(self):
        """(1.9) the lanes of what is keyed: a bone's position / rotation / scale, a material's gains, the meshes"""
        p = self.p()
        if p is None or self.bone is None:
            return list(KF.CHANNELS)
        if self.bone == KF.VIS:
            return KF.mesh_names(p)
        if str(self.bone).startswith('mat:'):
            return list(KF.MAT_CHANNELS)
        return list(KF.CHANNELS)

    def targets(self, p):
        """[(target, title)]: the bones, the materials, the visibility"""
        out = [(b.name, b.name) for b in p.bones()]
        out += [(t, 'Material: %s' % lab) for t, lab, _sh in KF.material_targets(p)]
        if KF.mesh_names(p):
            out.append((KF.VIS, 'Visibility (meshes)'))
        return out

    def refs(self):
        a = self.anim()
        if a is None:
            return []
        out = []
        for b, ch, f in sorted(self.lanes.sel):
            if any(k[0] == f for k in KF.keys(a, b, ch)):
                out.append((b, ch, f))
        return out

    def refresh(self):
        """follows the editor's selection and the part's keys"""
        ed = self.win.ed
        sel = ed.sel if ed is not None else None
        name = sel[1] if sel and sel[0] == 'part' else None
        if name != self.part:
            self.lanes.sel = set()
        self.part = name
        p = self.p()
        a = self.anim()
        self._busy = True
        try:
            if p is None:
                self.title.setText('Keys')
                self.hint.setText('Select a model part (in the Scene tree or the viewport) to animate it with keys: '
                                  'position, rotation and scale over time, written as the part\'s animation the game '
                                  'plays (1.5).')
            elif a is None:
                self.title.setText('Keys: %s' % p.name)
                self.hint.setText('%s isn\'t animated with keys. Animate with keys makes it ready: %s; then add keys '
                                  '(K) at frames and give them values.' % (p.name, self._what_animate(p)))
            else:
                self.title.setText('Keys: %s' % p.name)
                self.hint.setText('%d key(s), %d frames (%.2f s), %s. Plays in game as the part\'s animation '
                                  '(animation/%s/%s, %d frames written%s). The collision under it moves with it.' % (
                                      KF.count(a), a['length'], a['length'] / 60.0, KF.MODE_TITLES[a['mode']].lower(),
                                      p.name, KF.omo_name(p), KF.written_frames(a),
                                      '; material keys: its model.mta' if KF.mat_keyed(a) else ''))
                tg = self.targets(p)
                names = [t for t, _ in tg]
                if self.bone_box.count() != len(tg) or [self.bone_box.itemData(i) for i in
                                                        range(self.bone_box.count())] != names:
                    self.bone_box.clear()
                    for t, title in tg:
                        self.bone_box.addItem(title, t)
                if self.bone not in names:
                    keyed = KF.keyed_bones(a)
                    self.bone = next((n for n in names if n in keyed), names[0] if names else None)
                self.bone_box.setCurrentIndex(max(0, names.index(self.bone)) if self.bone in names else 0)
                self.length.setValue(a['length'])
                self.mode.setCurrentIndex(KF.MODES.index(a['mode']))
                st = KF.start(a)
                self.event.setCurrentIndex(KF.EVENTS.index(st['event']))
                self.event_value.setValue(st['value'])
                ev = st['event']
                self.event_value_box.setVisible(ev != 'start')
                lab = self.event_value_box.findChild(QLabel)
                if lab is not None:
                    lab.setText({'time': 'Seconds', 'area': 'Area', 'platform': 'Platform', 'hazard': 'Code',
                                 'anim': 'Animation', 'item': 'Area'}.get(ev, 'Value'))
                self.event_value.setDecimals(2 if ev == 'time' else 0)
                self.event_value.setToolTip({
                    'time': 'Seconds after the match\'s start (60 frames a second)',
                    'area': 'The trigger area\'s number (Stage > Add gimmick > Trigger area: _tag_AREnnnn)',
                    'platform': 'The trigger platform\'s number (a collision made a trigger platform: _tag_STPnnnn)',
                    'hazard': 'The 1.8 hazard\'s code: kind x 10000 + number (1 falling platform landed on, 2 breaking '
                              'platform broken, 3 damage shapes broken; a damage shape\'s trigger 4 x 10000 + n starts '
                              'animation n)',
                    'anim': 'The number of the animation whose end starts this one (it must play once)',
                    'item': '(1.10) The trigger area\'s number: an item touching it starts this one'}.get(ev, ''))
                self.preview.setValue(st['preview'])
                self.preview_box.setVisible(ev in ('area', 'platform', 'hazard', 'item'))
                self.restart.setChecked(st['restart'])
                self.restart.setVisible(ev != 'start')
                from .. import events as EV
                self.when.setText('Animation %d. %s' % (a.get('number') or 0, EV.describe(self.win.ed.doc, p.name)))
            for w in (self.head, self.tools, self.values, self.lanes, self.start_row):
                w.setVisible(a is not None)
            self.animate_row.setVisible(p is not None and a is None)
            self.animate.setEnabled(p is not None and bool(p.files.get('model.nud')))
            self._show_values()
        finally:
            self._busy = False
        self.lanes.update()

    def _what_animate(self, p):
        new = KF.dyr_name(p.name)
        sk, loose = KF.needs_skeleton(p) if p.files.get('model.nud') else (False, [])
        bits = []
        if new != p.name:
            bits.append('its folder becomes %s' % new)
        if sk:
            bits.append('it gets a one-bone skeleton at its middle')
        elif loose:
            bits.append('its model is put on its first bone')
        bits.append('collision under it is bound to it')
        if p.animation() is not None:
            bits.append('its own animation is replaced by your keys from the first key')
        return ', '.join(bits)

    def selection_changed(self):
        self._show_values()

    def _show_values(self):
        refs = self.refs()
        a = self.anim()
        chans = {c for _b, c, _f in refs}
        self._busy = True
        try:
            on = bool(refs)
            for b in ('delete', 'copy'):
                self.buttons[b].setEnabled(on)
            self.buttons['paste'].setEnabled(bool(self.win.ed and self.win.ed.key_clip))
            self.ease.setEnabled(on)
            one = len(chans) == 1 and a is not None
            n = 3
            if one:
                ch0 = next(iter(chans))
                n = 1 if self.bone == KF.VIS else KF.width(ch0)
            elif str(self.bone).startswith('mat:'):
                n = 4
            elif self.bone == KF.VIS:
                n = 1
            for i, s in enumerate((self.vx, self.vy, self.vz, self.vw)):
                s.setEnabled(one and i < n)
                s.setVisible(i < n)
            if one:
                ch = chans.pop()
                b, _c, f = next(r for r in refs if r[1] == ch)
                k = next(kk for kk in KF.keys(a, b, ch) if kk[0] == f)
                self.value_label.setText('%s (%s)' % (KF.CHANNEL_TITLES.get(ch, ch), KF.UNITS.get(
                    ch if b != KF.VIS else 'vis')))
                for s, val in zip((self.vx, self.vy, self.vz, self.vw), k[1]):
                    s.setValue(val)
                self.ease.setCurrentIndex(KF.EASES.index(k[2]))
            else:
                self.value_label.setText('Value' if not refs else 'Value (keys of one channel)')
                for s in (self.vx, self.vy, self.vz, self.vw):
                    s.setValue(0)
            self.values.setToolTip('Select keys of one channel (position, rotation or scale) to type their value'
                                   if not one else 'The selected keys\' value (each field changes that axis of every '
                                                   'selected key)')
        finally:
            self._busy = False

    # ---- edits (each one undo step)
    def _run(self, fn):
        if self._busy:
            return None
        return self.win.run(fn)

    def _animate(self):
        p = self.p()
        if p is None:
            return
        piv = None
        props = getattr(self.win, 'props', None)
        if props is not None and hasattr(props, 'pivot'):
            piv = props.pivot()
        new = self._run(lambda: self.win.ed.animate_part(p.name, piv))
        if new:
            self.part = new
            self.refresh()

    def add_key(self, ch, frame=None):
        p, a = self.p(), self.anim()
        if p is None:
            return
        if a is None:
            self.win.log('animate %s with keys first (the Animate with keys button)' % p.name)
            return
        f = self.cursor() if frame is None else frame
        if ch == 'all' and self.bone == KF.VIS:
            self.win.log('a visibility key is of one mesh: double-click its lane')
            return
        f = int(round(f))
        if self.bone == KF.VIS:                          # a mesh's key: the other state than it has there
            cur = KF.value(a, KF.VIS, ch, f)[0]
            self._run(lambda: self.win.ed.add_key(p.name, self.bone, ch, f, 0.0 if cur >= 0.5 else 1.0))
        else:
            self._run(lambda: self.win.ed.add_key(p.name, self.bone, ch, f))
        chans = self.channels() if ch == 'all' else (ch,)
        self.lanes.sel = {(self.bone, c, f) for c in chans}
        self.refresh()

    def delete_keys(self):
        refs = self.refs()
        if refs:
            self._run(lambda: self.win.ed.delete_keys(self.part, refs))
            self.lanes.sel = set()
            self.refresh()

    def move_keys(self, refs, df):
        moved = self._run(lambda: self.win.ed.move_keys(self.part, refs, df))
        if moved:
            self.lanes.sel = set(moved)
        self.refresh()

    def copy_keys(self):
        refs = self.refs()
        if refs:
            n = self._run(lambda: self.win.ed.copy_keys(self.part, refs))
            self.win.log('copied %s key(s)' % n)
            self._show_values()

    def paste_keys(self):
        if self.anim() is None:
            return
        f = self.cursor()
        self._run(lambda: self.win.ed.paste_keys(self.part, f))
        self.refresh()

    def set_ease(self, e):
        refs = self.refs()
        if refs and e:
            self._run(lambda: self.win.ed.set_keys(self.part, refs, ease=e))
            self.refresh()

    def _value(self, axis, val):
        refs = self.refs()
        if self._busy or not refs or len({c for _b, c, _f in refs}) != 1:
            return
        self._run(lambda: self.win.ed.set_keys(self.part, refs, value=val, axis=axis))
        self.lanes.update()

    def _length(self, n):
        if self._busy or self.anim() is None or n == self.anim()['length']:
            return
        self._run(lambda: self.win.ed.set_animation(self.part, length=n))
        self.refresh()

    def _mode(self, _i):
        m = self.mode.currentData()
        a = self.anim()
        if self._busy or a is None:
            return
        if m != a['mode']:
            self._run(lambda: self.win.ed.set_animation(self.part, mode=m))
        self.refresh()

    def _event(self, _i):
        ev = self.event.currentData()
        a = self.anim()
        if self._busy or a is None or ev == KF.start(a)['event']:
            return
        self._run(lambda: self.win.ed.set_start(self.part, event=ev))
        self.refresh()

    def _event_value(self, val):
        a = self.anim()
        if self._busy or a is None or val == KF.start(a)['value']:
            return
        self._run(lambda: self.win.ed.set_start(self.part, value=val))
        self.refresh()

    def _restart(self, on):
        a = self.anim()
        if self._busy or a is None or bool(on) == KF.start(a)['restart']:
            return
        self._run(lambda: self.win.ed.set_start(self.part, restart=bool(on)))
        self.refresh()

    def _preview(self, val):
        a = self.anim()
        if self._busy or a is None or val == KF.start(a)['preview']:
            return
        self._run(lambda: self.win.ed.set_start(self.part, preview=val))
        self.refresh()

    def _bone(self, _i):
        if self._busy:
            return
        self.bone = self.bone_box.currentData() or None
        self.lanes.sel = set()
        self.refresh()

    def jump(self, d):
        a = self.anim()
        if a is None:
            return
        fs = KF.all_frames(a, self.bone) or [0]
        cur = self.cursor()
        nxt = [f for f in fs if f > cur] if d > 0 else [f for f in fs if f < cur]
        if nxt:
            self.win.view.seek(nxt[0] if d > 0 else nxt[-1])
        elif fs:
            self.win.view.seek(fs[0] if d > 0 else fs[-1])

    def update_frame(self):
        self.lanes.update()


class TimelineTab(QWidget):
    """the Timeline tab: the keys of the selected part (1.5) over the timeline of everything that plays"""

    def __init__(self, win, timeline):
        super().__init__()
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.keys = KeyEditor(win)
        v.addWidget(self.keys)
        v.addWidget(timeline, 1)


__all__ = ['KeyEditor', 'KeyLanes', 'TimelineTab', 'QTimer']
