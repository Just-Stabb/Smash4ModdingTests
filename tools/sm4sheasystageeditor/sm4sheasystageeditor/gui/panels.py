"""The side panels: the stage tree (left), the properties of what is selected (right), the checks and the log
(bottom)."""
import re

import numpy as np
from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
                               QLayout, QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton,
                               QScrollArea, QSizePolicy, QSpinBox, QStackedWidget, QTabWidget, QTreeWidget,
                               QTreeWidgetItem, QVBoxLayout, QWidget)

from .. import collision as C
from .. import gimmicks as GM
from .. import scene as SC
from .. import stage as ST
import lvd as L  # noqa: E402

ROLE = Qt.UserRole


def spin(lo=-100000.0, hi=100000.0, dec=2, step=1.0, tip=''):
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(dec)
    s.setSingleStep(step)
    s.setKeyboardTracking(False)
    s.setToolTip(tip)
    s.setAccessibleName(tip)
    return s


def soft(text):
    """text a word-wrapped label can break inside long names (after _ and every 16 characters of a long word)"""
    text = re.sub(r'(\S{16})(?=\S)', '\\1\u200b', text)
    return text.replace('_', '_\u200b')


def narrow(combo, chars=12):
    """a combo box that can be narrower than its longest item (the list still shows them whole)"""
    combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(chars)
    return combo


class _Indented(QWidget):
    """a form row with no label of its own: under the fields when there is room beside the labels, else from the
    left side (a field squeezed beside the labels would be cut off)"""

    def __init__(self, form, w):
        super().__init__()
        self.form = form
        self.w = w
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(w, 1)

    def _indent(self):
        f = self.form
        lw = 0
        for i in range(f.rowCount()):
            it = f.itemAt(i, QFormLayout.LabelRole)
            if it is not None and isinstance(it.widget(), QLabel):
                lw = max(lw, it.widget().sizeHint().width())
        return lw + max(0, f.horizontalSpacing()) if lw else 0

    def _place(self):
        ind = self._indent()
        m = ind if self.width() - ind >= self.w.sizeHint().width() else 0
        if self.layout().contentsMargins().left() != m:
            self.layout().setContentsMargins(m, 0, 0, 0)

    def resizeEvent(self, e):
        self._place()
        super().resizeEvent(e)

    def minimumSizeHint(self):
        return QSize(self.w.sizeHint().width(), self.w.minimumSizeHint().height())


class Form(QFormLayout):
    """a form whose fields go under their labels when the panel is too narrow for both on one row"""

    def __init__(self, parent=None):
        super().__init__(parent) if parent is not None else super().__init__()
        self.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

    def addRow(self, *a):
        if len(a) == 2 and a[0] == '' and isinstance(a[1], QWidget):
            return super().addRow(_Indented(self, a[1]))
        return super().addRow(*a)


def form(parent=None):
    return Form(parent)


def keep_words(w):
    """check boxes and buttons below w are never squeezed narrower than their words"""
    for b in w.findChildren(QCheckBox) + w.findChildren(QPushButton):
        b.setSizePolicy(QSizePolicy.Minimum, b.sizePolicy().verticalPolicy())


class Flow(QLayout):
    """widgets in a row, going on to the next row when the row is full (buttons keep their words in a narrow
    panel)"""

    def __init__(self, parent=None, spacing=6):
        super().__init__(parent)
        self.items = []
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(spacing)

    def addItem(self, item):
        self.items.append(item)

    def count(self):
        return len(self.items)

    def itemAt(self, i):
        return self.items[i] if 0 <= i < len(self.items) else None

    def takeAt(self, i):
        return self.items.pop(i) if 0 <= i < len(self.items) else None

    def expandingDirections(self):
        return Qt.Orientations(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._place(QRect(0, 0, w, 0), False)

    def setGeometry(self, r):
        super().setGeometry(r)
        self._place(r, True)

    def sizeHint(self):
        w = sum(i.sizeHint().width() for i in self.items) + self.spacing() * max(0, len(self.items) - 1)
        h = max([i.sizeHint().height() for i in self.items] or [0])
        m = self.contentsMargins()
        return QSize(w + m.left() + m.right(), h + m.top() + m.bottom())

    def minimumSize(self):
        s = QSize()
        for i in self.items:
            s = s.expandedTo(i.minimumSize()).expandedTo(QSize(i.sizeHint().width(), 0))
        m = self.contentsMargins()
        return s + QSize(m.left() + m.right(), m.top() + m.bottom())

    def _place(self, r, move):
        m = self.contentsMargins()
        r = r.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y, line = r.x(), r.y(), 0
        sp = self.spacing()
        for i in self.items:
            hint = i.sizeHint()
            if x + hint.width() > r.right() + 1 and line > 0:
                x, y, line = r.x(), y + line + sp, 0
            if move:
                i.setGeometry(QRect(QPoint(x, y), hint))
            x += hint.width() + sp
            line = max(line, hint.height())
        return y + line - r.y() + m.top() + m.bottom()


def buttons(items):
    """push buttons in a row that wraps in a narrow panel"""
    w = QWidget()
    f = Flow(w)
    out = []
    for text, fn, tip in items:
        b = QPushButton(text)
        if tip:
            b.setToolTip(tip)
        b.clicked.connect(fn)
        f.addWidget(b)
        out.append(b)
    return w, out


class Wrap(QLabel):
    """a word-wrapped label that can break long names"""

    def __init__(self, text=''):
        super().__init__()
        self.setWordWrap(True)
        self.setText(text)

    def setText(self, text):
        super().setText(soft(text))


class Spins(QWidget):
    """a row of number fields that fits a narrow panel: each field as wide as a stage's numbers need"""

    def __init__(self, *spins):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        self.spins = spins
        for s in spins:
            h.addWidget(s, 1)
        self._fit()

    def _fit(self):
        # this row's own font: on a text size change it is the new one before its fields get theirs
        w = self.fontMetrics().horizontalAdvance('-000.00') + 30
        for s in self.spins:
            s.setMinimumWidth(w)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._fit()
            QTimer.singleShot(0, self._fit)


class StageTree(QTreeWidget):
    """Models (with a visibility box each), Collision, Spawns, Respawns, Camera box, Blast zone, Item spawners"""
    selected = Signal(object)
    visibility = Signal(str, bool)

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setHeaderLabels(['Stage', 'Info'])
        self.setColumnWidth(0, 250)
        self.setAccessibleName('Stage contents')
        self.setUniformRowHeights(True)
        self.itemClicked.connect(self._clicked)
        self.itemChanged.connect(self._changed)
        self.currentItemChanged.connect(lambda cur, _prev: self._clicked(cur, 0) if cur else None)
        self._filling = False

    def fill(self, ed, hidden):
        self._filling = True
        open_ = {self.topLevelItem(i).text(0): self.topLevelItem(i).isExpanded() for i in range(self.topLevelItemCount())}
        self.clear()
        if ed is None or ed.doc is None:
            self._filling = False
            return
        doc = ed.doc
        lv = doc.lvd
        groups = {}

        def group(title, n):
            it = QTreeWidgetItem(self, ['%s' % title, '%d' % n])
            it.setFlags(it.flags() & ~Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            f = it.font(0)
            f.setBold(True)
            it.setFont(0, f)
            it.setExpanded(open_.get(it.text(0), title in ('Models', 'Collision')))
            groups[title] = it
            return it
        g = group('Models', len(doc.parts))
        for name, p in doc.parts.items():
            it = QTreeWidgetItem(g, [name, '%s%s' % (p.layer, '' if p.origin == 'stage' else ' · ' + p.origin)])
            it.setData(0, ROLE, ('part', name))
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Unchecked if name in hidden else Qt.Checked)
            it.setToolTip(0, '%s: tick to show it in the viewport (not saved: every part is in the stage)' % name)
        g = group('Collision', len(lv.collisions))
        for ci, c in enumerate(lv.collisions):
            kind = 'drop-through' if C.drop_through(c) else 'solid'
            extra = []
            if C.rigged(c):
                extra.append('follows %s' % ST.link_name(c.subname))
            if c.cliffs:
                extra.append('%d ledge(s)' % len(c.cliffs))
            it = QTreeWidgetItem(g, [c.name, '%s, %d line(s)%s' % (kind, C.line_count(c),
                                                                    ', ' + ', '.join(extra) if extra else '')])
            it.setData(0, ROLE, ('collision', ci))
        for title, kind, items in (('Spawns', 'spawn', lv.spawns), ('Respawns', 'respawn', lv.respawns)):
            g = group(title, len(items))
            for k, pt in enumerate(items):
                it = QTreeWidgetItem(g, ['%s %d' % (kind.capitalize(), k + 1), '(%.1f, %.1f)' % (pt.x, pt.y)])
                it.setData(0, ROLE, (kind, k))
        for title, kind, items in (('Camera box', 'camera', lv.camera), ('Blast zone', 'blast', lv.blast)):
            g = group(title, len(items))
            for k, b in enumerate(items):
                it = QTreeWidgetItem(g, [b.name, 'x %.0f..%.0f, y %.0f..%.0f' % (b.left, b.right, b.bottom, b.top)])
                it.setData(0, ROLE, (kind, k))
        g = group('Item spawners', len(lv.items))
        for k, itm in enumerate(lv.items):
            it = QTreeWidgetItem(g, [itm.name[:32], '%d line(s)' % len(itm.sections)])
            it.setData(0, ROLE, ('item', k))
        self._filling = False
        self.show_selection(ed.sel)

    def show_selection(self, sel):
        if sel is None:
            self.clearSelection()
            return
        want = sel[:2] if sel[0] in ('line', 'vertex') else sel[:2]
        if sel[0] in ('line', 'vertex'):
            want = ('collision', sel[1])
        it = self._find(want)
        if it is not None:
            self.blockSignals(True)
            self.setCurrentItem(it)
            self.scrollToItem(it)
            self.blockSignals(False)

    def _find(self, data):
        for i in range(self.topLevelItemCount()):
            g = self.topLevelItem(i)
            for k in range(g.childCount()):
                if g.child(k).data(0, ROLE) == data:
                    return g.child(k)
        return None

    def _clicked(self, it, _col):
        d = it.data(0, ROLE) if it else None
        if d is not None and not self._filling:
            self.selected.emit(d)

    def _changed(self, it, col):
        if self._filling or col != 0:
            return
        d = it.data(0, ROLE)
        if d and d[0] == 'part':
            self.visibility.emit(d[1], it.checkState(0) == Qt.Checked)


class Props(QScrollArea):
    """the selection's properties (forms by kind); every change is an undoable edit"""

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(0, 0, 0, 0)
        bv.setSpacing(0)
        self.scene_info = Wrap()            # (1.3) where it is in the scene tree and what that means in game
        self.scene_info.setObjectName('hint')
        self.scene_info.setContentsMargins(9, 6, 9, 0)
        self.scene_info.setAccessibleName('Scene tree link')
        bv.addWidget(self.scene_info)
        self.attach_row, (self.attach_btn, self.detach_btn) = buttons((        # (1.13) the magnet
            ('Attach to model...', lambda: self.win.attach_selection(),
             'Attach it to a model: moving, nudging or turning the model moves it too (an animated part with a '
             'skeleton: a collision follows its bone in game)'),
            ('Detach', lambda: self.win.detach_selection(), 'It no longer moves with the model (stays where it is)')))
        self.attach_row.setContentsMargins(9, 0, 9, 0)
        bv.addWidget(self.attach_row)
        self.stack = QStackedWidget()
        bv.addWidget(self.stack, 1)
        self.setWidget(body)
        self.forms = {}
        self._updating = False
        self._make()
        from .builderpanel import make_props                   # (1.15) a Stage Builder item's form
        make_props(self)
        keep_words(self)

    @property
    def ed(self):
        return self.win.ed

    def _page(self, key, title, hint=''):
        w = QWidget()
        v = QVBoxLayout(w)
        t = Wrap(title)
        t.setObjectName('title')
        v.addWidget(t)
        if hint:
            h = QLabel(hint)
            h.setObjectName('hint')
            h.setWordWrap(True)
            v.addWidget(h)
        self.stack.addWidget(w)
        self.forms[key] = (w, v, t)
        return v

    def _make(self):
        v = self._page('none', 'Nothing selected',
                       'Click a model, a collision line, a point or a box in the viewport (or in the Scene tree, left).\n\n'
                       'Draw collision: D, then click points; Enter finishes, C closes an outline.\n'
                       'Side view: Tab. Frame the stage: F. Undo: Ctrl+Z.')
        v.addStretch(1)
        # ---- part
        v = self._page('part', 'Model part')
        self.part_info = Wrap()
        self.part_info.setTextInteractionFlags(Qt.TextSelectableByMouse)
        v.addWidget(self.part_info)
        g = QGroupBox('Drawing (model.xmb)')
        f = form(g)
        # (1.13) each field applies at once (one undo step each); the Layer shows the part's own (1.12 showed "(keep
        # its own)" whatever it was, and the fields below waited for a button)
        # (1.17) the layers by their plain names (layerview.py), the draw range as the detail; a change is the Scene
        # tree's Move to layer (the layer's light set and drawing order, what it does in game said)
        from .. import layerview as LYV
        self.layer = narrow(QComboBox())
        for dr in LYV.MOVABLE:
            self.layer.addItem('%s (%d)' % (LYV.name(dr), dr), dr)
            self.layer.setItemData(self.layer.count() - 1, '%s: %s' % (LYV.title(dr), LYV.WHAT[dr]), Qt.ToolTipRole)
        self.layer.addItem('Its own', None)
        self.layer.setItemData(self.layer.count() - 1, 'Its own draw range (below)', Qt.ToolTipRole)
        self.layer.setToolTip(LYV.EXPLAIN + ' Applied at once; the layer\'s light set and drawing order come with '
                              'it.')
        self.layer.activated.connect(self._layer)
        f.addRow('Layer', self.layer)
        self.layer_hint = Wrap(LYV.EXPLAIN)
        self.layer_hint.setObjectName('hint')
        f.addRow(self.layer_hint)
        self.lightset = QSpinBox()
        self.lightset.setRange(0, 63)
        self.lightset.setToolTip('The light set (a set of the stage\'s lights, in its light file) the part is lit by')
        f.addRow('Light set', self.lightset)
        self.drange = QSpinBox()
        self.drange.setRange(0, 15)
        self.drange.setToolTip('Draw range: 0 the stage, 1 near, 2 far backgrounds (to ~85000 units), '
                               '4 within ~27000 units')
        f.addRow('Draw range', self.drange)
        self.order = QSpinBox()
        self.order.setRange(0, 99)
        self.order.setToolTip('Drawing order: far to near (sky 0, backgrounds 2-9, near objects 12-18)')
        f.addRow('Drawing order', self.order)
        for s_, key in ((self.lightset, 'lightset'), (self.drange, 'draw_range'), (self.order, 'order')):
            s_.setKeyboardTracking(False)
            s_.valueChanged.connect(lambda val, key=key: self._xmb_field(key, val))
        self.caster = QCheckBox('Casts shadows')
        self.caster.clicked.connect(lambda on: self._xmb_field('shadow', bool(on)))
        f.addRow('', self.caster)
        self.xmb_note = Wrap()
        self.xmb_note.setObjectName('hint')
        f.addRow(self.xmb_note)
        v.addWidget(g)
        g = QGroupBox('Move / rotate / scale the model')
        f = form(g)
        self.tx, self.ty, self.tz = spin(tip='move x'), spin(tip='move y'), spin(tip='move z (depth)')
        f.addRow('Move x, y, z', Spins(self.tx, self.ty, self.tz))
        self.rx, self.ry, self.rz = (spin(-360, 360, 1, 5, 'rotate about %s (degrees)' % a) for a in 'xyz')
        f.addRow('Rotate x, y, z', Spins(self.rx, self.ry, self.rz))
        self.sc = spin(0.001, 1000, 3, 0.1, 'scale')
        self.sc.setValue(1.0)
        f.addRow('Scale', self.sc)
        self.with_col = QCheckBox('What is under it moves too')
        self.with_col.setChecked(True)
        self.with_col.setToolTip('Everything under it in the Scene tree (its collision, models, spawns ...) moves '
                                 'with it')
        f.addRow('', self.with_col)
        b = QPushButton('Apply transform')
        b.setToolTip('Moves the model\'s vertices (one undo step). Drag in Move mode (M) to move it by hand')
        b.clicked.connect(self._transform)
        f.addRow('', b)
        v.addWidget(g)
        # (1.5) keys
        g = QGroupBox('Animation with keys')
        gv = QVBoxLayout(g)
        self.anim_info = Wrap()
        self.anim_info.setAccessibleName('Animation with keys')
        gv.addWidget(self.anim_info)
        self.pivot_row = QWidget()
        f = form(self.pivot_row)
        f.setContentsMargins(0, 0, 0, 0)
        self.pvx, self.pvy, self.pvz = (spin(tip='pivot %s: the bone the keys turn and scale it about' % a)
                                        for a in 'xyz')
        f.addRow('Pivot x, y, z', Spins(self.pvx, self.pvy, self.pvz))
        gv.addWidget(self.pivot_row)
        row, (self.anim_btn, self.keys_btn, self.stop_btn) = buttons((
            ('Animate with keys', lambda: self.win.animate_part(),
             'Make it ready for keys: a dyr_ folder with a skeleton (a still model gets one bone at the pivot), the '
             'collision under it bound to it; then its keys in the Timeline tab'),
            ('Edit keys', lambda: self.win.show_keys(), 'Its keys in the Timeline tab (K adds one)'),
            ('Stop animating', lambda: self._run(lambda: self.ed.stop_animating(self.ed.sel[1])),
             'Remove its keys and its animation (it stays a dyr_ part with its skeleton, at rest)')))
        gv.addWidget(row)
        v.addWidget(g)
        # (1.13) its clips: an animated import's, or the several .omo of its folder
        g = QGroupBox('Animation clips')
        self.clip_box = g
        f = form(g)
        self.clip_info = Wrap()
        self.clip_info.setAccessibleName('Animation clips')
        f.addRow(self.clip_info)
        self.clip_pick = narrow(QComboBox(), 18)
        self.clip_pick.setAccessibleName('Clip that plays')
        self.clip_pick.setToolTip('The clip it plays (written as its one .omo, <folder>.omo: the game\'s generic stage '
                                  'plays one; the others are kept with the project)')
        self.clip_pick.activated.connect(lambda _i: self._run(lambda: self.ed.set_clip(
            self.ed.sel[1], self.clip_pick.currentData())))
        f.addRow('Clip', self.clip_pick)
        self.clip_loop = QCheckBox('Loop (off: once, holding its last frame)')
        self.clip_loop.setToolTip('Once: Sm4shCloneTool 2.8 stops it at its end in game (rebuild with it)')
        self.clip_loop.clicked.connect(lambda on: self._run(lambda: self.ed.set_clip(self.ed.sel[1], None, on)))
        f.addRow('', self.clip_loop)
        v.addWidget(g)
        row, _b = buttons((('Collision from it', lambda: self.win.act_slice.trigger(),
                            'Cut the model at z = 0 into collision lines'),
                           ('Copy as background', lambda: self.win.background_copy(),
                            'A copy of this part on a background layer'),
                           ('Rename...', lambda: self.win.rename_part(), 'Rename the folder'),
                           ('Delete', lambda: self.win.delete_selection(), 'Delete the part (Del)')))
        v.addWidget(row)
        v.addStretch(1)
        # ---- collision (whole)
        v = self._page('collision', 'Collision')
        self.col_info = Wrap()
        v.addWidget(self.col_info)
        f = form()
        self.col_name = QLineEdit()
        self.col_name.setToolTip('Its name (COL_00_...); the subname follows')
        self.col_name.editingFinished.connect(self._rename_col)
        f.addRow('Name', self.col_name)
        self.col_drop = QCheckBox('Drop-through (soft) platform')
        self.col_drop.setToolTip('Fighters can stand on it and drop through it (press down)')
        self.col_drop.clicked.connect(lambda on: self._run(lambda: self.ed.set_drop_through(self._ci(), on)))
        f.addRow('', self.col_drop)
        self.col_kind = narrow(QComboBox())
        for k, n, t in C.KINDS:
            self.col_kind.addItem('%s (0x%02X)%s' % (n, k, '' if t == 1.0 else ', traction %.1f' % t), k)
        self.col_kind.setToolTip('The surface of every line of it (footstep sounds, effects, ice, damage)')
        self.col_kind.activated.connect(lambda _i: self._run(lambda: self.ed.set_kind(
            self._ci(), range(C.line_count(self.ed.col(self._ci()))), self.col_kind.currentData())))
        f.addRow('Surface (all lines)', self.col_kind)
        self.mdx, self.mdy = spin(tip='move x by'), spin(tip='move y by')
        mrow = Spins(self.mdx, self.mdy)
        b = QPushButton('Move')
        b.setToolTip('Move the whole collision by x, y (what is under it in the Scene tree too; Move mode, M: drag '
                     'it by a line)')
        b.clicked.connect(lambda: self._run(lambda: self.ed.move_collision(self._ci(), self.mdx.value(),
                                                                           self.mdy.value())))
        mrow.layout().addWidget(b)
        f.addRow('Move by x, y', mrow)
        self.col_turn = spin(-360, 360, 1, 15, 'turn about its middle by (degrees; counter-clockwise)')
        trow = Spins(self.col_turn)
        b = QPushButton('Turn')
        b.setToolTip('(1.13) Turn the whole collision about its middle (what is under it in the Scene tree too; Q / E '
                     'in the view turn by the rotate step)')
        b.clicked.connect(lambda: self._run(lambda: self.ed.rotate_selection(self.col_turn.value())))
        trow.layout().addWidget(b)
        f.addRow('Turn by (degrees)', trow)
        v.addLayout(f)
        row, _b = buttons([(text, lambda _c=False, fn=fn: self._run(fn), tip) for text, fn, tip in (
            ('Auto normals', lambda: self.ed.auto_normals(self._ci()),
             'Normals worked out from the points (out of a closed outline, up for a platform)'),
            ('Flip all', lambda: self.ed.flip_all(self._ci()), 'Flip every line\'s normal'),
            ('Close outline', lambda: self.ed.close_collision(self._ci()), 'Join the last point to the first'),
            ('Delete collision', lambda: self.ed.delete_collision(self._ci()), 'Delete the whole collision'))])
        v.addWidget(row)
        v.addStretch(1)
        # ---- line
        v = self._page('line', 'Collision line')
        self.line_info = Wrap()
        v.addWidget(self.line_info)
        f = form()
        self.kind = narrow(QComboBox())
        for k, n, t in C.KINDS:
            self.kind.addItem('%s (0x%02X)%s' % (n, k, '' if t == 1.0 else ', traction %.1f' % t), k)
        self.kind.setToolTip('The line\'s surface (material byte 3)')
        self.kind.activated.connect(lambda _i: self._run(lambda: self.ed.set_kind(self._ci(), [self._li()],
                                                                                  self.kind.currentData())))
        f.addRow('Surface', self.kind)
        self.ledge_l = QCheckBox('Ledge at the left end')
        self.ledge_r = QCheckBox('Ledge at the right end')
        self.ledge_l.clicked.connect(lambda on: self._run(lambda: self.ed.set_ledge(self._ci(), self._li(), 'L', on)))
        self.ledge_r.clicked.connect(lambda on: self._run(lambda: self.ed.set_ledge(self._ci(), self._li(), 'R', on)))
        f.addRow('Ledges', self.ledge_l)
        f.addRow('', self.ledge_r)
        self.nowall = QCheckBox('No wall jump (flag 0x10)')
        self.nowall.clicked.connect(lambda on: self._run(lambda: self.ed.set_line_flag(self._ci(), self._li(),
                                                                                       L.NO_WALL_JUMP, on)))
        f.addRow('', self.nowall)
        self.nx, self.ny = spin(-1, 1, 4, 0.05, 'normal x'), spin(-1, 1, 4, 0.05, 'normal y')
        nrow = Spins(self.nx, self.ny)
        b = QPushButton('Set')
        b.setToolTip('Set the normal to these x, y')
        b.clicked.connect(lambda: self._run(lambda: self.ed.set_normal(self._ci(), self._li(), self.nx.value(),
                                                                       self.ny.value())))
        nrow.layout().addWidget(b)
        f.addRow('Normal x, y', nrow)
        row, _b = buttons((
            ('Flip normal', lambda: self._run(lambda: self.ed.flip_normal(self._ci(), self._li())),
             'Point the normal the other way (N)'),
            ('Split line', lambda: self._run(lambda: self.ed.insert_vertex(self._ci(), self._li())),
             'Add a point in its middle (Insert)'),
            ('Delete line', lambda: self._run(lambda: self.ed.delete_line(self._ci(), self._li())),
             'Delete the line (Del)')))
        f.addRow(row)
        self.p0x, self.p0y, self.p1x, self.p1y = (spin(tip=t) for t in ('start x', 'start y', 'end x', 'end y'))
        for a, b2, k in ((self.p0x, self.p0y, 0), (self.p1x, self.p1y, 1)):
            a.valueChanged.connect(lambda _v, k=k: self._line_point(k))
            b2.valueChanged.connect(lambda _v, k=k: self._line_point(k))
            f.addRow('Start x, y' if k == 0 else 'End x, y', Spins(a, b2))
        v.addLayout(f)
        v.addStretch(1)
        # ---- vertex
        v = self._page('vertex', 'Collision point')
        self.v_info = Wrap()
        v.addWidget(self.v_info)
        f = form()
        self.vx, self.vy = spin(tip='point x'), spin(tip='point y')
        self.vx.valueChanged.connect(self._vertex)
        self.vy.valueChanged.connect(self._vertex)
        f.addRow('x', self.vx)
        f.addRow('y', self.vy)
        v.addLayout(f)
        b = QPushButton('Delete point')
        b.clicked.connect(lambda: self._run(lambda: self.ed.delete_vertex(self.ed.sel[1], self.ed.sel[2])))
        v.addWidget(b)
        v.addStretch(1)
        # ---- spawn / respawn
        v = self._page('point', 'Spawn point')
        f = form()
        self.px, self.py = spin(tip='x'), spin(tip='y')
        self.px.valueChanged.connect(self._point)
        self.py.valueChanged.connect(self._point)
        f.addRow('x', self.px)
        f.addRow('y', self.py)
        v.addLayout(f)
        b = QPushButton('Delete')
        b.clicked.connect(lambda: self._run(lambda: self.ed.delete_point(self.ed.sel[0], self.ed.sel[1])))
        v.addWidget(b)
        v.addStretch(1)
        # ---- box
        v = self._page('box', 'Box')
        f = form()
        self.bl, self.br, self.bt, self.bb = (spin(tip=t) for t in ('left', 'right', 'top', 'bottom'))
        for s, t in ((self.bl, 'Left'), (self.br, 'Right'), (self.bt, 'Top'), (self.bb, 'Bottom')):
            s.valueChanged.connect(self._box)
            f.addRow(t, s)
        v.addLayout(f)
        v.addStretch(1)
        # ---- (1.13) several selected
        v = self._page('multi', 'Several selected', 'The box selection or Ctrl / Shift + clicks: they move, turn and are '
                                                    'deleted together (one undo step each)')
        self.multi_info = Wrap()
        self.multi_info.setAccessibleName('The selection')
        v.addWidget(self.multi_info)
        f = form()
        self.mmx, self.mmy = spin(tip='move x by'), spin(tip='move y by')
        mrow = Spins(self.mmx, self.mmy)
        b = QPushButton('Move')
        b.setToolTip('Move them all by x, y (what is under each in the Scene tree too)')
        b.clicked.connect(lambda: self._run(lambda: self.ed.nudge_selection(self.mmx.value(), self.mmy.value())))
        mrow.layout().addWidget(b)
        f.addRow('Move by x, y', mrow)
        self.mturn = spin(-360, 360, 1, 15, 'turn about their shared middle (degrees)')
        trow = Spins(self.mturn)
        b = QPushButton('Turn')
        b.clicked.connect(lambda: self._run(lambda: self.ed.rotate_selection(self.mturn.value())))
        trow.layout().addWidget(b)
        f.addRow('Turn by (degrees)', trow)
        v.addLayout(f)
        row, _b = buttons((('Delete them', lambda: self.win.delete_selection(), 'Delete every selected object (Del)'),))
        v.addWidget(row)
        v.addStretch(1)
        # ---- (1.3) group
        v = self._page('group', 'Group', 'A group of the Scene tree: the editor\'s own (the game has none). Drag '
                                         'objects into it; hide or lock them together. Its objects are written where '
                                         'they are.')
        self.group_name = QLineEdit()
        self.group_name.setToolTip('The group\'s name (the editor\'s only)')
        self.group_name.setAccessibleName('Group name')
        self.group_name.editingFinished.connect(self._rename_group)
        f = form()
        f.addRow('Name', self.group_name)
        v.addLayout(f)
        row, _b = buttons((('Delete the group', lambda: self.win.delete_selection(),
                            'Its objects go to its parent (Del)'),))
        v.addWidget(row)
        v.addStretch(1)
        # ---- item spawner
        v = self._page('item', 'Item spawner')
        self.item_info = Wrap()
        v.addWidget(self.item_info)
        v.addStretch(1)
        # ---- (1.6) a gimmick: damage shape, general shape, general point
        v = self._page('gimmick', 'Gimmick')
        self.gim_info = Wrap()
        self.gim_info.setAccessibleName('What the game does with it')
        v.addWidget(self.gim_info)
        f = form()
        self.gim_name = QLineEdit()
        self.gim_name.setToolTip('Its name in the collision file (its tag: a stage\'s own code finds it by it)')
        self.gim_name.setAccessibleName('Gimmick name')
        self.gim_name.editingFinished.connect(self._gim_name)
        f.addRow('Name', self.gim_name)
        self.gim_spins = {}
        for fld, tip in (('x', 'its middle, x'), ('y', 'its middle, y'), ('z', 'depth (z)'),
                         ('width', 'the rectangle\'s width'), ('height', 'the rectangle\'s height'),
                         ('radius', 'radius'), ('dx', 'the capsule\'s length along x'),
                         ('dy', 'the capsule\'s length along y'),
                         ('power', '(1.7) the spring\'s power: how high it throws (the game\'s own 2.0; Flat Zone X\'s '
                                   '3.5); (1.8) a barrel cannon\'s: the launch\'s base knockback'),
                         ('speed', '(1.8) a conveyor\'s speed, a frame (negative: to the left)'),
                         ('strength', '(1.8) the wind\'s strength, a frame'),
                         ('angle', '(1.8) the wind\'s / launch\'s / attack\'s angle, degrees'),
                         ('auto', '(1.8) frames until the barrel fires by itself (0: only the player fires it)'),
                         ('life', '(1.8) damage it takes before it breaks (0: count hits)'),
                         ('hits', '(1.8) hits it takes before it breaks (when life is 0)'),
                         ('delay', '(1.8) frames a falling platform must be stood on before it falls ((1.9) Mario '
                                   'Maker\'s donut block: 60)'),
                         ('return', '(1.8) frames until it comes back (0: never)'),
                         ('topspeed', '(1.8) a falling platform\'s top falling speed, a frame ((1.9) the donut\'s 1.0; it '
                                      'speeds up 0.05 a frame to it)'),
                         ('damage', '(1.8) the attack\'s damage'), ('growth', '(1.8) the attack\'s knockback growth'),
                         ('base', '(1.8) the attack\'s base knockback'), ('set', '(1.8) the attack\'s set knockback'),
                         ('effect', '(1.8) the attack\'s effect (0 normal, 5 flame ...)'),
                         ('trigger', '(1.8) at 0, the hazard it sets off: kind x 10000 + number (1 falling platform, 2 '
                                     'breaking platform, 3 damage shapes taking hits); 0: it breaks'),
                         ('value', '(1.10) the tornado path segment\'s own value (Hyrule Castle 64\'s segments: the '
                                   'start\'s an angle, the end\'s a value)')) + tuple(
                             (f, '(1.14) the enemy spawn: ' + t) for f, t in GM.ENEMY_FIELDS) + tuple(
                             (f, '(1.10) the tornado (Hyrule Castle 64\'s, its stdat\'s value): ' + t)
                             for f, t in GM.TORNADO_FIELDS + GM.TORNADO_AREA):
            if fld in self.gim_spins:                    # (1.10) a name the tornado shares (height, radius, speed):
                s = self.gim_spins[fld]                      # one field, its tip both
                s.setDecimals(4)
                s.setToolTip(s.toolTip() + '; ' + tip)
                continue
            s = spin(tip=tip, dec=4 if fld in dict(GM.TORNADO_FIELDS) else 2)
            s.valueChanged.connect(lambda _v, fl=fld: self._gim_field(fl))
            f.addRow({'topspeed': 'Top speed', 'most': 'At most', 'first': 'First after'}.get(
                fld, fld if len(fld) < 3 else fld.capitalize().replace('_', ' ')), s)
            self.gim_spins[fld] = s
        self.gim_form = f
        self.gim_turn = spin(-360, 360, 1, 15, 'turn about its middle by (degrees; counter-clockwise)')
        trow = Spins(self.gim_turn)
        b = QPushButton('Turn')
        b.setToolTip('(1.13) Turn the shape about its middle: a path\'s or a capsule\'s points turn; a rectangle stays '
                     'upright (the collision file holds no angle for it) and turns about the middle of the selection')
        b.clicked.connect(lambda: self._run(lambda: self.ed.rotate_selection(self.gim_turn.value())))
        trow.layout().addWidget(b)
        self.gim_turn_row = trow
        v.addLayout(f)
        f2 = form()                                          # (1.13) its own form (one row a field above)
        f2.addRow('Turn by (degrees)', trow)
        v.addLayout(f2)
        b = QPushButton('Delete')
        b.setToolTip('Delete it from the collision file (Del)')
        b.clicked.connect(lambda: self._run(lambda: self.ed.delete_gimmick(self.ed.sel[0], self.ed.sel[1])))
        v.addWidget(b)
        v.addStretch(1)

    # ---- helpers
    def _ci(self):
        return self.ed.sel[1]

    def _li(self):
        return self.ed.sel[2]

    def _run(self, fn):
        if self._updating:
            return
        self.win.run(fn)

    def show_sel(self):
        ed = self.ed
        sel = ed.sel if ed else None
        self._updating = True
        try:
            self._show(sel)
        finally:
            self._updating = False

    def _show(self, sel):
        ed = self.ed
        self._scene_line(sel)
        self._attach_line(sel)
        if sel is None or ed is None or ed.doc is None:
            self.stack.setCurrentWidget(self.forms['none'][0])
            return
        k = sel[0]
        if k == 'builder':                                   # (1.15) a Stage Builder item
            from .builderpanel import show_props
            show_props(self, sel)
            return
        nodes = ed.selected_nodes()
        if len(nodes) > 1:                                   # (1.13) a summary of the selection
            from collections import Counter
            kinds = Counter(SC.KIND_TITLES.get(SC.kind(n), SC.kind(n)) for n in nodes)
            c = ed.selection_centre(nodes)
            self.forms['multi'][2].setText('%d objects selected' % len(nodes))
            self.multi_info.setText('%s. Their middle: (%.1f, %.1f). %s' % (
                ', '.join('%d %s%s' % (n, t, 's' if n > 1 else '') for t, n in sorted(kinds.items())), c[0], c[1],
                'Drag one of them, or W / A / S / D, Q / E, to move / turn them all.'))
            for s_ in (self.mmx, self.mmy):
                s_.setValue(0)
            self.stack.setCurrentWidget(self.forms['multi'][0])
            return
        if k == 'group':
            w, v, t = self.forms['group']
            name = ed.doc.scene.data['groups'].get(sel[1], sel[1])
            t.setText('Group: %s' % name)
            self.group_name.setText(name)
            self.stack.setCurrentWidget(w)
            return
        lv = ed.doc.lvd
        if k == 'part':
            p = ed.doc.parts[sel[1]]
            w, v, t = self.forms['part']
            t.setText('Model part: %s' % p.name)
            nb = len(p.bones())
            files = ', '.join('%s %d KB' % (f, (len(b) + 1023) // 1024) for f, b in sorted(p.files.items()))
            cols = [c.name for c in ed.doc.part_collisions(p)]
            self.part_info.setText('%s; %s%s\nFiles: %s%s\nTextures: %d. Bones: %d.%s%s' % (
                p.layer, 'animated (dyr_)' if p.dynamic else 'static (stc_)',
                ', origin: %s' % p.origin if p.origin != 'stage' else '', files,
                '; animation: ' + ', '.join(p.anims) if p.anims else '', len(p.texture_ids()), nb,
                '\nIts collision: ' + ', '.join(cols) if cols else '', '\nNote: ' + p.note if p.note else ''))
            k_ = self.layer.findData(p.draw_range)
            self.layer.setCurrentIndex(k_ if k_ >= 0 else self.layer.count() - 1)
            self.xmb_note.setText('Applied at once (undo: Ctrl+Z); written into its model.xmb when the stage is '
                                  'saved.%s' % (' Drawn on the layer set (draw range %d).' % p.draw_range
                                                if p.layer_set else ''))
            self.lightset.setValue(p.lightset or 0)
            self.drange.setValue(p.draw_range or 0)
            self.order.setValue(p.drawing_order or 0)
            self.caster.setChecked(bool(p.shadow_caster))
            for s in (self.tx, self.ty, self.tz, self.rx, self.ry, self.rz):
                s.setValue(0)
            self.sc.setValue(1.0)
            self._show_anim(p)
            self._show_clips(p)
            self.stack.setCurrentWidget(w)
        elif k == 'collision':
            c = lv.collisions[sel[1]]
            self.col_info.setText('%d points, %d lines, %s%s%s. Lines: %s' % (
                len(c.verts), C.line_count(c), 'closed outline' if C.is_closed(c) else 'open chain',
                ', rigged to the link %s (it moves with that model)' % ST.link_name(c.subname) if C.rigged(c) else '',
                ', %d ledge(s)' % len(c.cliffs) if c.cliffs else '',
                ', '.join('%d %s' % (sum(1 for n in c.normals if C.line_type(n) == t), t)
                          for t in ('floor', 'wall', 'ceiling') if any(C.line_type(n) == t for n in c.normals))))
            self.col_name.setText(c.name)
            self.col_drop.setChecked(C.drop_through(c))
            kinds = {m[L.MAT_KIND] for m in c.mats}
            if len(kinds) == 1:
                i = self.col_kind.findData(kinds.pop())
                self.col_kind.setCurrentIndex(max(0, i))
            self.stack.setCurrentWidget(self.forms['collision'][0])
        elif k == 'line':
            c = lv.collisions[sel[1]]
            i = sel[2]
            n = c.normals[i]
            m = c.mats[i]
            a, b = c.verts[i], c.verts[i + 1]
            self.forms['line'][2].setText('Line %d of %s' % (i, c.name))
            flags = m[L.MAT_FLAGS]
            other = flags & ~(L.LEDGE_LEFT | L.LEDGE_RIGHT | L.NO_WALL_JUMP) & 0xFF
            self.line_info.setText('A %s%s, slope %.1f degrees, length %.2f. Material bytes %s%s' % (
                'drop-through ' if C.drop_through(c) else '', C.line_type(n), C.slope(c, i),
                ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5, bytes(m).hex(),
                ' (other flag bits 0x%02X kept)' % other if other else ''))
            idx = self.kind.findData(m[L.MAT_KIND])
            self.kind.setCurrentIndex(max(0, idx))
            self.ledge_l.setChecked(C.has_ledge(c, i, 'L'))
            self.ledge_r.setChecked(C.has_ledge(c, i, 'R'))
            self.nowall.setChecked(bool(flags & L.NO_WALL_JUMP))
            self.nx.setValue(n[0])
            self.ny.setValue(n[1])
            self.p0x.setValue(a[0])
            self.p0y.setValue(a[1])
            self.p1x.setValue(b[0])
            self.p1y.setValue(b[1])
            self.stack.setCurrentWidget(self.forms['line'][0])
        elif k == 'vertex':
            c = lv.collisions[sel[1]]
            v = c.verts[sel[2]]
            self.forms['vertex'][2].setText('Point %d of %s' % (sel[2], c.name))
            self.v_info.setText('Drag it in the viewport (snapping: Edit > Snap), or type its position.')
            self.vx.setValue(v[0])
            self.vy.setValue(v[1])
            self.stack.setCurrentWidget(self.forms['vertex'][0])
        elif k in ('spawn', 'respawn'):
            pt = ed.items(k)[sel[1]]
            self.forms['point'][2].setText('%s %d (%s)' % (k.capitalize(), sel[1] + 1, pt.name))
            self.px.setValue(pt.x)
            self.py.setValue(pt.y)
            self.stack.setCurrentWidget(self.forms['point'][0])
        elif k in ('camera', 'blast'):
            b = ed.items(k)[sel[1]]
            self.forms['box'][2].setText('Camera box' if k == 'camera' else 'Blast zone')
            for s, v in ((self.bl, b.left), (self.br, b.right), (self.bt, b.top), (self.bb, b.bottom)):
                s.setValue(v)
            self.stack.setCurrentWidget(self.forms['box'][0])
        elif k == 'item':
            it = lv.items[sel[1]]
            self.item_info.setText('%s (id 0x%X): items appear along %d line(s): %s\nDrag its points in the '
                                   'viewport; Stage > Add item spawner line adds one.' % (
                                       it.name, it.id, len(it.sections),
                                       '; '.join(' - '.join('(%.0f, %.0f)' % tuple(p) for p in s.points)
                                                 for s in it.sections)))
            self.stack.setCurrentWidget(self.forms['item'][0])
        elif k in SC.GIMMICK_KINDS:
            e = ed.items(k)[sel[1]]
            code, why = GM.status(k, e)
            self.forms['gimmick'][2].setText('%s (%s, %s)' % (GM.label(k, e), GM.TITLES[k], GM.shape_kind(k, e)))
            self.gim_info.setText('%s: %s\nDrag it (or its corners / ends / radius handles) in the viewport, or type '
                                  'its values.' % (SC.STATUS_TEXT[code].capitalize(), why))
            self.gim_name.setText(e.subname)
            vals = dict(GM.fields(k, e, ed.doc.lvd))
            for fld, s in self.gim_spins.items():
                on = fld in vals
                s.setVisible(on)
                lab = self.gim_form.labelForField(s)
                if lab is not None:
                    lab.setVisible(on)
                if on:
                    s.setValue(vals[fld])
            self.stack.setCurrentWidget(self.forms['gimmick'][0])

    def _gim_field(self, fld):
        if self._updating or not (self.ed.sel and self.ed.sel[0] in SC.GIMMICK_KINDS):
            return
        sel = self.ed.sel
        self._run(lambda: self.ed.set_gimmick(sel[0], sel[1], **{fld: self.gim_spins[fld].value()}))

    def _gim_name(self):
        if self._updating or not (self.ed.sel and self.ed.sel[0] in SC.GIMMICK_KINDS):
            return
        sel = self.ed.sel
        e = self.ed.items(sel[0])[sel[1]]
        if self.gim_name.text().strip() and self.gim_name.text().strip() != e.subname:
            self._run(lambda: self.ed.set_gimmick(sel[0], sel[1], name=self.gim_name.text()))

    def _show_anim(self, p):
        """(1.5) the part's keys, or what Animate with keys would do"""
        from .. import keyframes as KF
        if p.keyed:
            a = p.keys
            self.anim_info.setText('Animated with %d key(s): %d frames (%.2f s), %s; the pivot (its bone) at %s. In '
                                   'game it plays as the part\'s animation (%s); the collision under it moves with it.'
                                   % (KF.count(a), a['length'], a['length'] / 60.0, KF.MODE_TITLES[a['mode']].lower(),
                                      ', '.join('%.1f' % v for v in a.get('pivot', (0, 0, 0))), KF.omo_name(p)))
        else:
            sk, loose = KF.needs_skeleton(p) if p.files.get('model.nud') else (False, [])
            what = []
            if KF.dyr_name(p.name) != p.name:
                what.append('its folder becomes %s' % KF.dyr_name(p.name))
            if sk or loose:
                what.append('a bone at the pivot below (the model doesn\'t move)' if sk else
                            'its model is put on its first bone, moved to the pivot')
            if p.animation() is not None:
                what.append('its own animation is replaced from the first key')
            self.anim_info.setText('Not animated with keys. Animate with keys: %s; the collision under it is bound to '
                                   'it (moves in game).' % ', '.join(what or ['its keys start empty']))
            if sk or loose:
                try:
                    r = self.win.view.renderer
                    c = KF.centre(p, r.model(p.name) if r is not None else None)
                except Exception:      # noqa: BLE001
                    c = [0.0, 0.0, 0.0]
                for s_, val in zip((self.pvx, self.pvy, self.pvz), c):
                    s_.setValue(val)
        self.pivot_row.setVisible(not p.keyed and any(KF.needs_skeleton(p)) if p.files.get('model.nud') else False)
        self.anim_btn.setVisible(not p.keyed)
        self.anim_btn.setEnabled(bool(p.files.get('model.nud')))
        self.keys_btn.setVisible(p.keyed)
        self.stop_btn.setVisible(p.keyed)

    def _show_clips(self, p):
        """(1.13) its clips and which plays"""
        clips, cur, loop = self.ed.clips(p.name)
        self.clip_box.setVisible(bool(clips))
        if not clips:
            return
        self.clip_pick.clear()
        for n, fr, closed in clips:
            self.clip_pick.addItem('%s (%d frames%s)' % (n, fr, '' if closed else ', not closed'), n)
        self.clip_pick.setCurrentIndex(max(0, self.clip_pick.findData(cur)))
        self.clip_loop.setChecked(bool(loop))
        cs = p.clipset
        src = cs.get('source', '') if cs else 'its animation folder'
        self.clip_info.setText('%d clip(s) from %s; %s plays (as %s%s)%s %s' % (
            len(clips), src, cur, '%s.omo' % p.name, ', looping' if loop else ', once',
            ' Its keys play instead while it has them.' if p.keyed else '',
            'A clip whose last frame isn\'t its first gets its first frame again at its end to loop.' if
            cs and cs.get('kind') == 'import' else 'In game the generic stage plays one .omo of a folder: picking a '
            'clip keeps that one (the others stay with the project).'))

    def _attach_line(self, sel):
        """(1.13) Attach / Detach shown for what can be attached to a model"""
        ed = self.ed
        nodes = ed.selected_nodes() if ed is not None and ed.doc is not None and sel else []
        flat = [n for n in nodes if SC.kind(n) not in ('part', 'group') and SC.kind(n) in SC.CHILDREN]
        self.attach_row.setVisible(bool(flat))
        self.detach_btn.setEnabled(any(ed.doc.scene.parent(n) is not None for n in flat) if flat else False)

    def live_rotation(self, m):
        """(1.13) the part page's Rotate x, y, z show a gizmo turn while it is dragged (degrees, X then Y then Z)"""
        from .. import animimport as AN
        import math
        lin = np.asarray(m, dtype=np.float64)[:3, :3]
        sc_ = abs(np.linalg.det(lin)) ** (1.0 / 3.0) or 1.0
        e = [math.degrees(v) for v in AN.euler_of(lin / sc_)]
        self._updating = True
        try:
            for s_, val in zip((self.rx, self.ry, self.rz), e):
                s_.setValue(round(val, 1))
        finally:
            self._updating = False

    def pivot(self):
        """(1.5) the pivot typed for Animate with keys (None: the part has a skeleton already)"""
        if not self.pivot_row.isVisibleTo(self):
            return None
        return [self.pvx.value(), self.pvy.value(), self.pvz.value()]

    def _scene_line(self, sel):
        from .. import scene as SC
        ed = self.ed
        nid = SC.node_of(ed.doc, sel) if ed is not None and ed.doc is not None and sel else None
        extra = len(ed.multi) if ed is not None and ed.doc is not None else 0
        text = ''
        if nid:
            sc = ed.doc.scene
            p = sc.parent(nid)
            code, why = sc.status(ed.doc, nid)
            if p is not None:
                rel = SC.relative(ed.doc, nid)
                text = 'Scene: under %s%s. In game: %s. %s' % (
                    sc.label(ed.doc, p), ' (%+.1f, %+.1f from it)' % rel if rel else '', SC.STATUS_TEXT[code], why)
            elif SC.kind(nid) != 'group':
                kids = sc.children(ed.doc, nid)
                if kids:
                    text = 'Scene: %d object(s) under it move with it.' % len(kids)
        if extra:
            text = ('%d more selected (Scene tree / Ctrl+click). ' % extra) + text
        self.scene_info.setText(text)
        self.scene_info.setVisible(bool(text))

    def _rename_group(self):
        if self.ed and self.ed.sel and self.ed.sel[0] == 'group':
            name = self.group_name.text().strip()
            gid = self.ed.sel[1]
            if name and name != self.ed.doc.scene.data['groups'].get(gid):
                self._run(lambda: self.ed.rename_node('group:' + gid, name))

    # ---- edits from the forms
    def _layer(self, _i):
        dr = self.layer.currentData()
        if dr is not None and self.ed.sel and self.ed.sel[0] == 'part' and \
                self.ed.doc.parts[self.ed.sel[1]].draw_range != dr:
            self.win.move_parts_to_layer([self.ed.sel[1]], dr)          # (1.17) as the Scene tree's Layers rows

    def _xmb(self):
        if self.ed.sel and self.ed.sel[0] == 'part':
            self._run(lambda: self.ed.set_layer(self.ed.sel[1], lightset=self.lightset.value(),
                                                draw_range=self.drange.value(), order=self.order.value(),
                                                shadow=self.caster.isChecked()))

    def _xmb_field(self, key, val):
        """(1.13) one drawing field applied as it changes (one undo step)"""
        if self._updating or not (self.ed and self.ed.sel and self.ed.sel[0] == 'part'):
            return
        p = self.ed.doc.parts.get(self.ed.sel[1])
        if p is None:
            return
        now = {'lightset': p.lightset, 'draw_range': p.draw_range, 'order': p.drawing_order,
               'shadow': bool(p.shadow_caster)}[key]
        if now == val:
            return
        name = self.ed.sel[1]
        self._run(lambda: self.ed.set_layer(name, **{key: val}))

    def _transform(self):
        from .. import formats as FM
        if not (self.ed.sel and self.ed.sel[0] == 'part'):
            return
        m = FM.compose((self.tx.value(), self.ty.value(), self.tz.value()),
                       (self.rx.value(), self.ry.value(), self.rz.value()), self.sc.value())
        name = self.ed.sel[1]
        self._run(lambda: self.ed.transform_part(name, m, self.with_col.isChecked()))

    def _rename_col(self):
        if self.ed.sel and self.ed.sel[0] == 'collision':
            name = self.col_name.text().strip()
            if name and name != self.ed.col(self._ci()).name:
                self._run(lambda: self.ed.rename_collision(self._ci(), name))

    def _line_point(self, k):
        if self._updating or not (self.ed.sel and self.ed.sel[0] == 'line'):
            return
        ci, li = self._ci(), self._li()
        x, y = (self.p0x.value(), self.p0y.value()) if k == 0 else (self.p1x.value(), self.p1y.value())
        self._run(lambda: self.ed.move_vertex(ci, li + k, x, y))

    def _vertex(self, _v):
        if self._updating or not (self.ed.sel and self.ed.sel[0] == 'vertex'):
            return
        sel = self.ed.sel
        self._run(lambda: self.ed.move_vertex(sel[1], sel[2], self.vx.value(), self.vy.value()))

    def _point(self, _v):
        if self._updating or not (self.ed.sel and self.ed.sel[0] in ('spawn', 'respawn')):
            return
        sel = self.ed.sel
        self._run(lambda: self.ed.move_point(sel[0], sel[1], self.px.value(), self.py.value()))

    def _box(self, _v):
        if self._updating or not (self.ed.sel and self.ed.sel[0] in ('camera', 'blast')):
            return
        sel = self.ed.sel
        self._run(lambda: self.ed.set_box(sel[0], sel[1], self.bl.value(), self.br.value(), self.bt.value(),
                                          self.bb.value()))


class Bottom(QTabWidget):
    """the checks (each with its severity in words and a symbol, double-click to select it) and the log"""
    goto = Signal(object)

    def __init__(self):
        super().__init__()
        self.checks = QListWidget()
        self.checks.setAccessibleName('Checks')
        self.checks.itemActivated.connect(lambda it: self.goto.emit(it.data(ROLE)))
        self.checks.itemDoubleClicked.connect(lambda it: self.goto.emit(it.data(ROLE)))
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setAccessibleName('Log')
        self.addTab(self.checks, 'Checks')
        self.addTab(self.log, 'Log')

    def set_checks(self, issues):
        self.checks.clear()
        errs = sum(1 for i in issues if i.severity == 'error')
        warns = sum(1 for i in issues if i.severity == 'warning')
        if not issues:
            it = QListWidgetItem('✔  OK: no problems found')
            self.checks.addItem(it)
        for i in issues:
            sym = {'error': '✖  ERROR: ', 'warning': '⚠  Warning: '}.get(i.severity, 'ℹ  ')
            it = QListWidgetItem(sym + i.text)
            it.setData(ROLE, i.ref)
            it.setToolTip('Double-click (or Enter) to select it')
            self.checks.addItem(it)
        self.setTabText(0, 'Checks (%d error%s, %d warning%s)' % (errs, '' if errs == 1 else 's', warns,
                                                                  '' if warns == 1 else 's'))

    def add_log(self, text):
        self.log.appendPlainText(text)
