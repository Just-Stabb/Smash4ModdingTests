"""(1.15) The Stage Builder palette (a panel, View > Panels > Stage Builder): the game's Stage Builder's parts placed and
drawn the way its builder does (builder.py, buildmake.py): the set and the size, a pen (its look and its width) to draw
ground or lava with, the eraser, moving floors (dragged from start to end), springs and cannons; the grid snap; the
list of the items. The viewport's side (drawing, placing, dragging an item or a moving floor's end, the overlay) and
the Properties form are here too.
"""
import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QImage, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout, QGridLayout,
                               QGroupBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QToolButton,
                               QVBoxLayout, QWidget)

from .. import builder as B

TOOLS = [('select', 'Select', 'Click a Stage Builder item to select it, drag it to move it (a moving floor\'s end square: '
                              'its end alone)'),
         ('ground', 'Ground', 'Draw ground with the pen: press and drag (it joins the ground of its look it touches)'),
         ('lava', 'Lava', 'Paint lava: the ground lines it covers hurt (the lava attack, damage 10)'),
         ('erase', 'Erase', 'Erase ground and lava with the pen'),
         ('floor0', 'Floor', 'A small moving floor (30 wide, 0.2 a frame): press at its start, drag to its end'),
         ('floor1', 'Big floor', 'A big moving floor (100 wide, 0.15 a frame): press at its start, drag to its end'),
         ('spring0', 'Spring', 'A small spring (power 5.0): click where it stands'),
         ('spring1', 'Big spring', 'A big spring (power 6.5): click where it stands'),
         ('cannon0', 'Cannon', 'A small cannon (damage 4): press where it is, drag the way it shoots'),
         ('cannon1', 'Big cannon', 'A big cannon (damage 8): press where it is, drag the way it shoots')]
LAVA = QColor(255, 96, 24)
_SWATCH = {}


def swatch(data, look, sset):
    key = (data, look, sset)
    if key not in _SWATCH:
        from .. import buildmake as BM
        img = None
        try:
            if BM.have_stageedit(data):
                t = B.textures_of(look, sset, BM.stageedit_folder(data))
                img = t.get('top')
                side = t.get('side')
                if img is not None and side is not None:
                    import numpy as np
                    img = np.vstack([img[:img.shape[0] // 3], side[:img.shape[0] * 2 // 3]])
        except Exception:               # noqa: BLE001
            img = None
        if img is None:
            pm = QPixmap(32, 32)
            pm.fill(QColor(*[(90, 80, 70), (70, 70, 80), (110, 110, 110), (120, 100, 80), (60, 90, 60)][look]))
        else:
            import numpy as np
            a = np.ascontiguousarray(img[:, :, :4])
            q = QImage(a.data, a.shape[1], a.shape[0], 4 * a.shape[1], QImage.Format_RGBA8888).copy()
            pm = QPixmap.fromImage(q).scaled(32, 32)
        _SWATCH[key] = QIcon(pm)
    return _SWATCH[key]


class BuilderPanel(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.tool = 'select'
        self.look = 0
        self.pen = 1
        v = QVBoxLayout(self)
        g = QGroupBox('The stage')
        f = QFormLayout(g)
        self.set_box = QComboBox()
        for k, (s, t) in enumerate(B.SETS):
            self.set_box.addItem('%d: %s' % (k + 1, t), k)
        self.set_box.setToolTip('The builder\'s background set: the looks\' textures come from its folder '
                                '(stage/other/StageEdit/sNN/textures)')
        self.set_box.activated.connect(lambda _i: self._setting(set=self.set_box.currentData()))
        f.addRow('Set', self.set_box)
        self.size_box = QComboBox()
        for k, (t, lvd) in enumerate(B.SIZES):
            self.size_box.addItem(t, k)
        self.size_box.setToolTip('The builder\'s stage size: its canvas, camera box, blast zone and respawns')
        self.size_box.activated.connect(lambda _i: self._setting(size=self.size_box.currentData()))
        f.addRow('Size', self.size_box)
        self.apply_size = QPushButton('Use its boxes')
        self.apply_size.setToolTip('The size\'s camera box, blast zone and respawns (its StageEdit0N.lvd) put on the stage')
        self.apply_size.clicked.connect(lambda: self.win.run(lambda: self.win.ed.builder_apply_size()))
        f.addRow(self.apply_size)
        v.addWidget(g)
        g = QGroupBox('Tools')
        grid = QGridLayout(g)
        self.tool_group = QButtonGroup(self)
        self.tool_btn = {}
        for k, (key, text, tip) in enumerate(TOOLS):
            b = QToolButton()
            b.setText(text)
            b.setToolTip(tip)
            b.setCheckable(True)
            b.setAccessibleName('Stage Builder tool: ' + text)
            b.setToolButtonStyle(Qt.ToolButtonTextOnly)
            b.setSizePolicy(b.sizePolicy().horizontalPolicy(), b.sizePolicy().verticalPolicy())
            b.clicked.connect(lambda _c=False, t=key: self.set_tool(t))
            self.tool_group.addButton(b)
            self.tool_btn[key] = b
            grid.addWidget(b, k // 2, k % 2)
        self.tool_btn['select'].setChecked(True)
        v.addWidget(g)
        g = QGroupBox('Pen')
        pv = QVBoxLayout(g)
        row = QHBoxLayout()
        self.look_group = QButtonGroup(self)
        self.look_btn = []
        for k, (t, what) in enumerate(B.LOOKS):
            b = QToolButton()
            b.setCheckable(True)
            b.setToolTip('%s: %s (its top, front and side textures from the set\'s folder)' % (t, what))
            b.setAccessibleName('Look: %s' % t)
            b.setText(str(k + 1))
            b.setIconSize(QSize(22, 22))
            b.setToolButtonStyle(Qt.ToolButtonIconOnly)
            b.clicked.connect(lambda _c=False, n=k: self.set_look(n))
            self.look_group.addButton(b)
            self.look_btn.append(b)
            row.addWidget(b)
        self.look_btn[0].setChecked(True)
        pv.addLayout(row)
        row = QHBoxLayout()
        self.pen_box = QComboBox()
        for k, (t, r) in enumerate(B.PENS):
            self.pen_box.addItem('%s (%g)' % (t, 2 * r), k)
        self.pen_box.setCurrentIndex(self.pen)
        self.pen_box.setToolTip('The pen\'s width (the game\'s own pens weren\'t found in its code: these are the '
                                'editor\'s)')
        self.pen_box.activated.connect(lambda _i: setattr(self, 'pen', self.pen_box.currentData()))
        row.addWidget(QLabel('Width'))
        row.addWidget(self.pen_box, 1)
        pv.addLayout(row)
        row = QHBoxLayout()
        self.cap_box = QComboBox()
        for key, t in B.CAPS:
            self.cap_box.addItem(t.split(' (')[0], key)
        self.cap_box.setToolTip('The pen\'s ends: round, or square (a stroke\'s ends are then corners: the game lists ledges '
                                'there)')
        row.addWidget(QLabel('Ends'))
        row.addWidget(self.cap_box, 1)
        pv.addLayout(row)
        self.snap = QCheckBox('Snap to the grid (%g)' % B.GRID)
        self.snap.setChecked(True)
        self.snap.setToolTip('Points and places snap to a %g-unit grid' % B.GRID)
        pv.addWidget(self.snap)
        v.addWidget(g)
        g = QGroupBox('Items')
        iv = QVBoxLayout(g)
        self.list = QListWidget()
        self.list.setAccessibleName('Stage Builder items')
        self.list.currentItemChanged.connect(self._picked)
        iv.addWidget(self.list, 1)
        row = QGridLayout()
        for k, (text, fn, tip) in enumerate((('Delete', self.delete, 'The selected item (and what it made)'),
                              ('Make again', lambda: self.win.run(lambda: self.win.ed.builder_remake()),
                               'Everything the builder made, made again from its items (after the data folder changed)'),
                              ('Open block...', self.open_block, 'A Stage Builder block (the game\'s format) read in'),
                              ('Save block...', self.save_block, 'The items as the game\'s Stage Builder block'))):
            b = QPushButton(text)
            b.setToolTip(tip)
            b.clicked.connect(lambda _c=False, f=fn: f())
            row.addWidget(b, k, 0)
        iv.addLayout(row)
        self.stats = QLabel('')
        self.stats.setObjectName('hint')
        self.stats.setWordWrap(True)
        iv.addWidget(self.stats)
        v.addWidget(g, 1)

        from PySide6.QtWidgets import QComboBox as _CB
        for cb in self.findChildren(_CB):
            cb.setSizeAdjustPolicy(_CB.AdjustToMinimumContentsLengthWithIcon)
            cb.setMinimumContentsLength(5)

    @property
    def ed(self):
        return self.win.ed

    def radius(self):
        return B.PENS[self.pen][1]

    def set_tool(self, t):
        self.tool = t
        self.tool_btn[t].setChecked(True)
        self.win.set_mode('select' if t == 'select' else 'builder')
        self.win.view.update()

    def set_look(self, k):
        self.look = k
        self.look_btn[k].setChecked(True)

    def _setting(self, **kw):
        if self.ed is None or self.ed.doc is None:
            return
        self.win.run(lambda: self.ed.builder_settings(**kw))

    def refresh(self):
        ed = self.ed
        self.list.blockSignals(True)
        self.list.clear()
        if ed is None or ed.doc is None:
            self.list.blockSignals(False)
            self.stats.setText('Open a stage to build on it.')
            return
        d = B.data(ed.doc) or B.empty()
        self.set_box.setCurrentIndex(int(d.get('set', 0)))
        self.size_box.setCurrentIndex(int(d.get('size', 1)))
        data = getattr(ed, 'builder_data', '')
        for k, b in enumerate(self.look_btn):
            b.setIcon(swatch(data, k, int(d.get('set', 0))))
        cur = None
        for it in d['items']:
            li = QListWidgetItem(B.title(it))
            li.setData(Qt.UserRole, it['id'])
            self.list.addItem(li)
            if ed.sel == ('builder', it['id']):
                cur = li
        if cur is not None:
            self.list.setCurrentItem(cur)
        self.list.blockSignals(False)
        st = B.stats(ed.doc)
        self.stats.setText('%d item(s): %d object(s) of the game\'s %d; %d ground(s) / %d, %d line(s) / %d, %d '
                           'ledge(s) / %d (its StageEdit stage\'s room)' % (
                               len(d['items']), st['objects'], B.MAX_OBJECTS, st['grounds'], B.POOLS['grounds'],
                               st['lines'], B.POOLS['lines'], st['ledges'], B.POOLS['ledges']))

    def _picked(self, cur, _prev):
        if cur is None or self.ed is None:
            return
        self.ed.select(('builder', cur.data(Qt.UserRole)))
        self.win.refresh_selection()

    def delete(self):
        sel = self.ed.sel if self.ed else None
        if sel and sel[0] == 'builder':
            self.win.run(lambda: self.ed.builder_delete(sel[1]))

    def open_block(self, path=None):
        if self.ed is None or self.ed.doc is None:
            return
        if path is None:
            path, _f = QFileDialog.getOpenFileName(self, 'Open a Stage Builder block', '', 'Any file (*)')
        if path:
            raw = open(path, 'rb').read()
            n = self.win.run(lambda: self.ed.builder_import(raw))
            if n is not None:
                self.win.log('read %d Stage Builder object(s) from %s' % (n, path))

    def save_block(self, path=None):
        if self.ed is None or self.ed.doc is None:
            return
        if path is None:
            path, _f = QFileDialog.getSaveFileName(self, 'Save the Stage Builder block', 'stage_builder.bin',
                                                   'Stage Builder block (*.bin)')
        if path:
            raw = self.win.run(lambda: self.ed.builder_export())
            if raw is not None:
                open(path, 'wb').write(raw)
                self.win.log('wrote the Stage Builder block (%d bytes, the game\'s format) to %s' % (len(raw), path))


# ---------------------------------------------------------------- the viewport's side
def _panel(view):
    return getattr(view.win, 'builder_panel', None)


def snap(view, wp):
    bp = _panel(view)
    if wp is None:
        return None
    if bp is not None and bp.snap.isChecked():
        return (round(wp[0] / B.GRID) * B.GRID, round(wp[1] / B.GRID) * B.GRID)
    return (float(wp[0]), float(wp[1]))


def press(view, wp):
    """a press in the builder's mode: a stroke starts, or a part's place"""
    bp = _panel(view)
    if bp is None or wp is None:
        return
    t = bp.tool
    if t in ('ground', 'lava', 'erase'):
        view.drag = ('builder_stroke', [snap(view, wp) if bp.snap.isChecked() else (float(wp[0]), float(wp[1]))])
    elif t[:-1] in ('floor', 'cannon', 'spring'):
        p = snap(view, wp)
        view.drag = ('builder_place', t, p, p)
    view.update()


def move(view, wp):
    d = view.drag
    if d is None or wp is None:
        return False
    if d[0] == 'builder_stroke':
        last = d[1][-1]
        q = (float(wp[0]), float(wp[1]))
        if math.dist(last, q) >= max(0.5, _panel(view).radius() * 0.3):
            d[1].append(q)
        view.update()
        return True
    if d[0] == 'builder_place':
        view.drag = (d[0], d[1], d[2], snap(view, wp))
        view.update()
        return True
    if d[0] == 'builder_drag':
        view.drag = d[:4] + (snap(view, wp),)
        view.update()
        return True
    return False


def release(view, d):
    """the stroke / the place / the drag done: the edit"""
    bp = _panel(view)
    win = view.win
    ed = view.ed
    if d[0] == 'builder_stroke':
        pts = d[1]
        t = bp.tool
        win.run(lambda: ed.builder_stroke('lava' if t == 'lava' else 'ground', pts, bp.radius(), bp.look,
                                          erase=t == 'erase', cap=bp.cap_box.currentData()))
    elif d[0] == 'builder_place':
        t, p0, p1 = d[1], d[2], d[3]
        kind, size = t[:-1], int(t[-1])
        kw = {}
        if kind == 'floor':
            kw = {'x2': p1[0], 'y2': p1[1]} if math.dist(p0, p1) > 1.0 else {}
        if kind == 'cannon' and math.dist(p0, p1) > 1.0:
            kw = {'angle': round(math.degrees(math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1])), 1)}
        win.run(lambda: ed.builder_add(kind, p0[0], p0[1], size, **kw))
    elif d[0] == 'builder_drag':
        _k, iid, handle, start, now = d
        if now is not None and math.dist(start, now) > 1e-6:
            win.run(lambda: ed.builder_move(iid, now[0] - start[0], now[1] - start[1], handle))
    win.refresh_selection()
    view.update()


def hit(view, x, y):
    """('builder', id, 'end' | 'body') under the pixel, or None"""
    ed = view.ed
    if ed is None or ed.doc is None:
        return None
    best, bd = None, 10.0 * view.theme.scale
    for it in B.items(ed.doc):
        if it['kind'] in ('ground', 'lava'):
            continue
        pts = [(it['x'], it['y'])] + ([(it['x2'], it['y2'])] if it['kind'] == 'floor' else [])
        qs, fr = view.P(pts)
        for k, (q, f) in enumerate(zip(qs, fr)):
            if f and math.dist((q.x(), q.y()), (x, y)) < bd:
                best, bd = ('builder', it['id'], 'end' if k else 'body'), math.dist((q.x(), q.y()), (x, y))
    if best is None:
        wp = view.plane(x, y)
        if wp is not None:
            for it in reversed(B.items(ed.doc)):
                if it['kind'] in ('ground', 'lava') and any(B.point_in(poly, wp[0], wp[1]) for poly in
                                                            _outlines(view, it)):
                    return ('builder', it['id'], 'body')
    return best


def _outlines(view, it):
    cache = view.__dict__.setdefault('_builder_outlines', {})
    key = (it['id'], repr(it.get('strokes')), repr(it.get('poly')))
    if key not in cache:
        if len(cache) > 400:
            cache.clear()
        cache[key] = B.outlines(it)
    return cache[key]


def paint(view, p):
    """the builder's overlay: each item's outline / place, a moving floor's path, a spring's area, a cannon's way, the
    stroke being drawn and the pen"""
    ed = view.ed
    d = B.data(ed.doc)
    th = view.theme
    sel = ed.sel
    drag = view.drag
    off = (0.0, 0.0)
    moving = None
    if drag is not None and drag[0] == 'builder_drag' and drag[4] is not None:
        moving = drag[1], drag[2]
        off = (drag[4][0] - drag[3][0], drag[4][1] - drag[3][1])
    for it in (d or {}).get('items', []):
        on = sel is not None and sel[0] == 'builder' and sel[1] == it['id']
        dx, dy = off if moving and moving[0] == it['id'] else (0.0, 0.0)
        col = LAVA if it['kind'] == 'lava' else QColor(th.color('select' if on else 'draw'))
        if it['kind'] in ('ground', 'lava'):
            for poly in _outlines(view, it):
                qs, fr = view.P([(x + dx, y + dy) for x, y in poly])
                if not fr.all():
                    continue
                pen = QPen(col, th.line_width(2.5 if on else 1.2), Qt.DashLine)
                p.setPen(pen)
                c2 = QColor(col)
                c2.setAlpha(50 if on else 22)
                p.setBrush(c2)
                p.drawPolygon(QPolygonF(qs))
            if on or view.mode == 'builder':
                b = B.bounds(it)
                if b is not None:
                    (q,), f = view.P([(b[0] + dx, b[3] + dy)])
                    if f.all():
                        view._label(p, q, B.title(it), 'draw', 'builder', on)
            continue
        if moving and moving[0] == it['id'] and moving[1] == 'end':
            x, y, x2, y2 = it['x'], it['y'], it.get('x2', 0) + dx, it.get('y2', 0) + dy
        else:
            x, y = it['x'] + dx, it['y'] + dy
            x2, y2 = it.get('x2', 0.0) + dx, it.get('y2', 0.0) + dy
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(col, th.line_width(2.5 if on else 1.5)))
        if it['kind'] == 'floor':
            h = B.FLOOR_HALF[it.get('size', 0)]
            qs, fr = view.P([(x - h, y), (x + h, y), (x2 - h, y2), (x2 + h, y2), (x, y), (x2, y2)])
            if fr.all():
                p.drawLine(qs[0], qs[1])
                p.setPen(QPen(col, th.line_width(1.0), Qt.DotLine))
                p.drawLine(qs[2], qs[3])
                p.drawLine(qs[4], qs[5])
                r = 5 * th.scale
                p.setBrush(col)
                p.drawRect(QRectF(qs[5].x() - r, qs[5].y() - r, 2 * r, 2 * r))
                p.drawEllipse(qs[4], r, r)
                view._label(p, qs[4], '%s: %.0f frames there and back' % (B.title(it), B.floor_period(it)), 'draw',
                            'builder', on)
        elif it['kind'] == 'spring':
            w, hh = B.SPRING_AREA
            qs, fr = view.P([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + hh), (x - w / 2, y + hh), (x, y)])
            if fr.all():
                p.drawPolygon(QPolygonF(qs[:4]))
                p.setBrush(col)
                p.drawEllipse(qs[4], 5 * th.scale, 5 * th.scale)
                view._label(p, qs[3], '%s: power %g' % (B.title(it), B.SPRING_POWER[it.get('size', 0)]), 'draw',
                            'builder', on)
        else:
            a = math.radians(float(it.get('angle', 0.0)))
            tip = (x - 20 * math.sin(a), y + 20 * math.cos(a))
            qs, fr = view.P([(x, y), tip])
            if fr.all():
                p.drawLine(qs[0], qs[1])
                p.setBrush(col)
                p.drawEllipse(qs[0], 6 * th.scale, 6 * th.scale)
                p.drawEllipse(qs[1], 3 * th.scale, 3 * th.scale)
                view._label(p, qs[0], '%s: %g degrees' % (B.title(it), float(it.get('angle', 0.0))), 'draw',
                            'builder', on)
    bp = _panel(view)
    if bp is None or view.mode != 'builder':
        return
    r_world = bp.radius()
    if drag is not None and drag[0] == 'builder_stroke' and drag[1]:
        qs, fr = view.P(drag[1])
        (a, b), _f = view.P([(0.0, 0.0), (r_world, 0.0)])
        rp = max(1.0, abs(b.x() - a.x()))
        c = LAVA if bp.tool == 'lava' else QColor(th.color('select' if bp.tool == 'erase' else 'draw'))
        pen = QPen(c, 2 * rp)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        c.setAlpha(110)
        pen.setColor(c)
        p.setPen(pen)
        if len(qs) > 1:
            p.drawPolyline(QPolygonF(qs))
        else:
            p.drawPoint(qs[0])
    if drag is not None and drag[0] == 'builder_place':
        qs, fr = view.P([drag[2], drag[3]])
        if fr.all():
            p.setPen(QPen(QColor(th.color('draw')), th.line_width(2), Qt.DashLine))
            p.drawLine(qs[0], qs[1])
    cur = getattr(view, 'cursor_world', None)
    if cur is not None and bp.tool in ('ground', 'lava', 'erase'):
        (q, q2), fr = view.P([cur, (cur[0] + r_world, cur[1])])
        if fr.all():
            p.setPen(QPen(QColor(th.color('text')), th.line_width(1.0)))
            p.setBrush(Qt.NoBrush)
            rr = abs(q2.x() - q.x())
            p.drawEllipse(QPointF(q.x(), q.y()), rr, rr)


# ---------------------------------------------------------------- Properties
FIELDS = [('x', 'X'), ('y', 'Y'), ('x2', 'End x'), ('y2', 'End y'), ('angle', 'Angle (degrees)')]


def make_props(props):
    v = props._page('builder', 'Stage Builder item')
    props.b_info = QLabel('')
    props.b_info.setWordWrap(True)
    v.addWidget(props.b_info)
    f = QFormLayout()
    props.b_size = QComboBox()
    props.b_size.addItem('Small', 0)
    props.b_size.addItem('Big', 1)
    props.b_size.activated.connect(lambda _i: _set(props, size=props.b_size.currentData()))
    f.addRow('Size', props.b_size)
    props.b_look = QComboBox()
    for k, (t, what) in enumerate(B.LOOKS):
        props.b_look.addItem('%s (%s)' % (t, what), k)
    props.b_look.activated.connect(lambda _i: _set(props, look=props.b_look.currentData()))
    f.addRow('Look', props.b_look)
    props.b_ledges = QCheckBox('Ledges at its corners')
    props.b_ledges.setToolTip('The game lists a ledge at each floor end over a wall going down; whether it makes them '
                              'in a match is unconfirmed (on a stage clone they are written)')
    props.b_ledges.toggled.connect(lambda on: _set(props, ledges=on))
    f.addRow(props.b_ledges)
    props.b_spin = {}
    for key, label in FIELDS:
        s = QDoubleSpinBox()
        s.setRange(-2000.0, 2000.0) if key != 'angle' else s.setRange(-360.0, 360.0)
        s.setDecimals(1)
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val, k=key: _set(props, **{k: val}))
        props.b_spin[key] = s
        f.addRow(label, s)
    for cb in (props.b_size, props.b_look):
        cb.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        cb.setMinimumContentsLength(8)
    v.addLayout(f)
    props.b_form = f
    row = QHBoxLayout()
    b = QPushButton('Delete')
    b.clicked.connect(lambda: props.win.builder_panel.delete())
    row.addWidget(b)
    v.addLayout(row)
    v.addStretch(1)


def _set(props, **kw):
    if props._updating or props.ed is None or not props.ed.sel or props.ed.sel[0] != 'builder':
        return
    iid = props.ed.sel[1]
    props.win.run(lambda: props.ed.builder_set(iid, **kw))


def show_props(props, sel):
    it = B.item(props.ed.doc, sel[1])
    w, v, t = props.forms['builder']
    if it is None:
        props.stack.setCurrentWidget(props.forms['none'][0])
        return
    t.setText(B.title(it))
    k = it['kind']
    info = {'ground': 'Drawn ground: its collision as the game\'s builder makes it, a model of its look. %d stroke(s).',
            'lava': 'Lava: the ground lines it covers become lava floors with the builder\'s attack (damage 10, angle '
                    '361). %d stroke(s).',
            'floor': 'A moving floor: back and forth from its start to its end at %g a frame (%.0f frames there and '
                     'back), a drop-through floor %g wide.',
            'spring': 'A spring: power %g (the game\'s builder), its area 12 x 12 over its place.',
            'cannon': 'A cannon: Kongo Jungle 64\'s barrel cannon on a stage clone, shooting the way it points '
                      '(the builder\'s damage %g).'}[k]
    if k in ('ground', 'lava'):
        props.b_info.setText(info % len(it.get('strokes', ())))
    elif k == 'floor':
        props.b_info.setText(info % (B.FLOOR_SPEED[it['size']], B.floor_period(it), 2 * B.FLOOR_HALF[it['size']]))
    elif k == 'spring':
        props.b_info.setText(info % B.SPRING_POWER[it['size']])
    else:
        props.b_info.setText(info % B.CANNON_ATTACK[it['size']]['damage'])
    props.b_size.setVisible(k in ('floor', 'spring', 'cannon'))
    props.b_size.setCurrentIndex(int(it.get('size', 0)))
    props.b_look.setVisible(k == 'ground')
    props.b_look.setCurrentIndex(int(it.get('look', 0)))
    props.b_ledges.setVisible(k == 'ground')
    props.b_ledges.setChecked(bool(it.get('ledges', True)))
    for key, s in props.b_spin.items():
        on = key in it and not (key in ('x', 'y') and k in ('ground', 'lava'))
        s.setVisible(on)
        lab = props.b_form.labelForField(s)
        if lab is not None:
            lab.setVisible(on)
        if on:
            s.setValue(float(it[key]))
    for wdg in (props.b_size, props.b_look):
        lab = props.b_form.labelForField(wdg)
        if lab is not None:
            lab.setVisible(not wdg.isHidden())
    props.stack.setCurrentWidget(w)
