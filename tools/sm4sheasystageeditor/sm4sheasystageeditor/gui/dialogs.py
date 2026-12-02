"""The editor's dialogs: project, stage picker, model import, parts from another stage, new stage clone, shortcuts."""
import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QDoubleSpinBox,
                               QFileDialog, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QRadioButton, QSpinBox, QSplitter, QTreeWidget,
                               QTreeWidgetItem,
                               QVBoxLayout, QWidget, QPlainTextEdit)

from .. import collision as C
from .. import meshio
from .. import modelbuild as MB
from .. import stage as ST
from .panels import spin


def _browse(parent, edit, title, folder=True, filt=''):
    def go():
        start = edit.text() or os.path.expanduser('~')
        if folder:
            p = QFileDialog.getExistingDirectory(parent, title, start)
        else:
            p, _ = QFileDialog.getOpenFileName(parent, title, start, filt)
        if p:
            edit.setText(p)
    return go


def fit_screen(dlg, room=None):
    """a dialog no bigger than the screen's free area, and on it (its buttons stay on screen on a small screen or with
    large text); room: (width, height) instead of the screen's"""
    scr = dlg.screen() or QApplication.primaryScreen()
    g = scr.availableGeometry() if scr is not None else None
    if room is None:
        if g is None:
            return
        room = (g.width() - 16, g.height() - 48)          # the window's frame and title bar
    mw, mh = dlg.minimumWidth(), dlg.minimumHeight()
    w = max(mw, min(dlg.width(), room[0]))
    h = max(mh, min(dlg.height(), room[1]))
    if (w, h) != (dlg.width(), dlg.height()):
        dlg.resize(w, h)
    if g is not None and dlg.isVisible():
        x = min(max(g.left() + 8, dlg.x()), g.right() - w - 8)
        y = min(max(g.top() + 32, dlg.y()), g.bottom() - h - 16)
        if (x, y) != (dlg.x(), dlg.y()):
            dlg.move(max(g.left(), x), max(g.top(), y))


class Dialog(QDialog):
    """the editor's dialogs: sized to fit the screen when they open"""

    def showEvent(self, e):
        super().showEvent(e)
        if not getattr(self, '_fitted', False):
            self._fitted = True
            fit_screen(self)


def _row(edit, button):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.addWidget(edit, 1)
    h.addWidget(button)
    return w


class ProjectDialog(Dialog):
    """open a Sm4shCloneTool project (its output folder), or start one: the game's data folder and executable"""

    def __init__(self, parent, recent=(), settings=None):
        super().__init__(parent)
        self.setWindowTitle('Open or start a project')
        self.setMinimumWidth(720)
        v = QVBoxLayout(self)
        t = QLabel('A project is a Sm4shCloneTool output folder: its stage clones are edited and built there. '
                   'Pick an existing one, or a new empty folder with your game\'s data folder to start one.')
        t.setWordWrap(True)
        v.addWidget(t)
        if recent:
            g = QGroupBox('Recent projects')
            gv = QVBoxLayout(g)
            self.recent = QListWidget()
            self.recent.setTextElideMode(Qt.ElideMiddle)
            self.recent.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.recent.setMaximumHeight(180)
            for r in recent:
                self.recent.addItem(r)
                self.recent.item(self.recent.count() - 1).setToolTip(r)
            self.recent.itemClicked.connect(lambda it: self.out.setText(it.text()))
            self.recent.itemDoubleClicked.connect(lambda it: (self.out.setText(it.text()), self.accept()))
            gv.addWidget(self.recent)
            v.addWidget(g)
        f = QFormLayout()
        s = settings or {}
        self.out = QLineEdit(s.get('out', ''))
        self.out.setToolTip('Sm4shCloneTool\'s output / project folder (sm4shclonetool_project.json, INSTALL_TO_data)')
        self.out.textChanged.connect(self._fill)
        b = QPushButton('Browse...')
        b.clicked.connect(_browse(self, self.out, 'Project folder'))
        f.addRow('Project folder', _row(self.out, b))
        self.data = QLineEdit(s.get('data', ''))
        self.data.setToolTip('Your game\'s data folder (param/, ui/, stage/, ...)')
        b = QPushButton('Browse...')
        b.clicked.connect(_browse(self, self.data, 'Game data folder'))
        f.addRow('Game data folder', _row(self.data, b))
        self.exe = QLineEdit(s.get('exe', '') or '')
        self.exe.setToolTip('cross_f.rpx (the game\'s v288, or one Sm4shCloneTool patched): needed to make new stage '
                            'clones load. Optional: without it only the data files are built')
        b = QPushButton('Browse...')
        b.clicked.connect(_browse(self, self.exe, 'cross_f.rpx', False, 'Executable (*.rpx);;All files (*)'))
        f.addRow('cross_f.rpx (optional)', _row(self.exe, b))
        v.addLayout(f)
        self.note = QLabel()
        self.note.setObjectName('hint')
        self.note.setWordWrap(True)
        v.addWidget(self.note)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Open project')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._fill()

    def _fill(self):
        import json
        p = os.path.join(self.out.text(), 'sm4shclonetool_project.json')
        if os.path.exists(p):
            try:
                st = json.load(open(p)).get('settings') or {}
                reg = json.load(open(p)).get('registry') or {}
            except ValueError:
                st, reg = {}, {}
            if st.get('data') and not self.data.text():
                self.data.setText(st['data'])
            if st.get('exe') and not self.exe.text():
                self.exe.setText(st['exe'])
            self.note.setText('A Sm4shCloneTool project: %d stage clone(s), %d fighter clone(s).'
                              % (len(reg.get('stages', [])), len(reg.get('fighters', []))))
        else:
            self.note.setText('No project in this folder yet: one is started there when you save your first stage '
                              'clone.')

    def values(self):
        return self.out.text().strip(), self.data.text().strip(), self.exe.text().strip() or None


class StagePicker(Dialog):
    """the stage to edit: one of the project's stage clones, a vanilla stage (as the base of a new clone), or (1.17) a
    template (a ready-made starting point: "Start from a template...", or the list's Templates rows)"""

    def __init__(self, parent, project):
        super().__init__(parent)
        self.setWindowTitle('Open a stage')
        self.setMinimumSize(520, 400)
        self.resize(680, 600)
        self.project = project
        self.template = None
        v = QVBoxLayout(self)
        intro = QLabel('<b>Where does your stage start?</b> Pick one of your stages to keep working on it, or a game '
                       'stage to start a new stage from a copy of it (the game\'s own files are never changed). New '
                       'to stage making? <b>Start from a template</b>: a plain, ready-to-play stage to build on.')
        intro.setWordWrap(True)
        v.addWidget(intro)
        trow = QHBoxLayout()
        self.template_btn = QPushButton('Start from a template...')
        self.template_btn.setToolTip('Ready-made starting points (Blank Stage A: a plain stage with ground, platforms, '
                                     'spawns and camera, no decoration; Miiverse with a rising platform): made from '
                                     'your own data folder, then saved as a new stage')
        self.template_btn.setAccessibleName('Start from a template')
        self.template_btn.clicked.connect(self.pick_template)
        trow.addWidget(self.template_btn)
        trow.addStretch(1)
        v.addLayout(trow)
        h = QHBoxLayout()
        self.melee = QRadioButton('Normal form (stage/melee)')
        self.end = QRadioButton('Omega form (stage/end)')
        self.melee.setChecked(True)
        self.melee.toggled.connect(self._fill)
        h.addWidget(self.melee)
        h.addWidget(self.end)
        v.addLayout(h)
        self.filter = QLineEdit()
        self.filter.setPlaceholderText('Filter by name')
        self.filter.textChanged.connect(self._fill)
        v.addWidget(self.filter)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(['Stage', 'What'])
        self.tree.setColumnWidth(0, 340)
        self.tree.itemDoubleClicked.connect(lambda *_a: self.accept())
        v.addWidget(self.tree, 1)
        hint = QLabel('A game stage opens as the start of a new stage: File > Save as new stage clone (Ctrl+Shift+S) '
                      'makes it a stage of its own with your changes (the game\'s files are never changed).')
        hint.setObjectName('hint')
        hint.setWordWrap(True)
        v.addWidget(hint)
        bb = QDialogButtonBox(QDialogButtonBox.Open | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._fill()

    def form(self):
        return 'melee' if self.melee.isChecked() else 'end'

    def pick_template(self):
        """(1.17) the templates' dialog; a choice opens it (the picker's choice: ('template', key))"""
        dlg = TemplateDialog(self, self.project)
        self.template_dialog = dlg
        if dlg.exec() != QDialog.Accepted or dlg.choice() is None:
            return
        self.template = dlg.choice()
        self.accept()

    def _fill(self):
        self.tree.clear()
        flt = self.filter.text().lower()
        from .. import templates as TP                       # (1.17) the templates first
        have = set(self.project.vanilla_stages('melee'))
        gt = QTreeWidgetItem(self.tree, ['Templates (ready-made starting points)', ''])
        gt.setFlags(Qt.ItemIsEnabled)
        for t in TP.TEMPLATES:
            if flt and flt not in t['title'].lower():
                continue
            ok = t['base'] in have
            it = QTreeWidgetItem(gt, [t['title'], t['description'].split(':')[0] if ok else
                                      'needs %s in your data folder' % t['base']])
            it.setToolTip(0, t['description'])
            it.setToolTip(1, t['description'])
            it.setData(0, Qt.UserRole, ('template', t['key']))
            if not ok:
                it.setFlags(it.flags() & ~Qt.ItemIsEnabled)
        gt.setExpanded(True)
        g = QTreeWidgetItem(self.tree, ['Your stages (this project\'s stage clones)', ''])
        g.setFlags(Qt.ItemIsEnabled)
        for s in self.project.clones():
            if flt and flt not in s['name'].lower():
                continue
            have = os.path.isdir(self.project.clone_folder(s['name'], self.form()))
            it = QTreeWidgetItem(g, [s['name'], 'clone of %s, "%s"%s' % (s['source'], s.get('title') or s['name'],
                                                                          '' if have else ' (no folder yet)')])
            it.setData(0, Qt.UserRole, ('clone', s['name']))
        if not g.childCount() and not flt:                   # (1.17) say so, rather than an empty group
            it = QTreeWidgetItem(g, ['(none yet)', 'a stage you save (File > Save as new stage clone) shows here'])
            it.setFlags(Qt.NoItemFlags)
        g.setExpanded(True)
        g2 = QTreeWidgetItem(self.tree, ['Game stages (start a new stage from a copy)', ''])
        g2.setFlags(Qt.ItemIsEnabled)
        for n in self.project.vanilla_stages(self.form()):
            if flt and flt not in n.lower():
                continue
            it = QTreeWidgetItem(g2, [n, 'data/stage/%s/%s' % (self.form(), n)])
            it.setData(0, Qt.UserRole, ('vanilla', n))
        g2.setExpanded(True)

    def choice(self):
        if self.template is not None:
            return ('template', self.template)
        it = self.tree.currentItem()
        return it.data(0, Qt.UserRole) if it else None


class ImportDialog(Dialog):
    """a 3D model as a new part: the file, where it goes (layer), its materials, its placement"""

    def __init__(self, parent, doc, path=None):
        super().__init__(parent)
        self.setWindowTitle('Import a model')
        self.setMinimumWidth(680)
        self.doc = doc
        self.scene = None
        v = QVBoxLayout(self)
        f = QFormLayout()
        self.path = QLineEdit(path or '')
        self.path.setToolTip('OBJ, FBX (binary / ASCII 7.x), COLLADA .dae or glTF .gltf / .glb')
        b = QPushButton('Browse...')
        b.clicked.connect(self._browse)
        f.addRow('Model file', _row(self.path, b))
        self.info = QLabel('Choose a file.')
        self.info.setWordWrap(True)
        f.addRow('', self.info)
        self.name = QLineEdit('my_model')
        self.name.setToolTip('The new folder is model/stc_<name>_set/')
        f.addRow('Name', self.name)
        self.layer = QComboBox()
        for k, (label, _ls, dr, _o) in enumerate(ST.LAYERS):
            self.layer.addItem('%s (draw range %d)' % (label, dr), k)
        self.layer.setToolTip('The stage layer (the fighters\' level), or a background layer drawn farther away')
        f.addRow('Layer', self.layer)
        self.preset = QComboBox()
        self.preset.addItem('Automatic (lit on the stage, unlit in the background; cut-out / see-through from the '
                            'textures\' alpha)', 'auto')
        for key, label, *_r in MB.PRESETS:
            self.preset.addItem(label, key)
        f.addRow('Materials', self.preset)
        self.scale = spin(0.0001, 100000, 4, 0.1, 'scale')
        self.scale.setValue(1.0)
        row = QHBoxLayout()
        row.addWidget(self.scale)
        self.fit = QPushButton('Fit to Battlefield size')
        self.fit.setToolTip('A scale that makes the model about 160 units wide (Battlefield\'s main platform)')
        self.fit.clicked.connect(self._fit)
        row.addWidget(self.fit)
        f.addRow('Scale', row)
        self.rx, self.ry, self.rz = (spin(-360, 360, 1, 15, 'rotate %s' % a) for a in 'xyz')
        row = QHBoxLayout()
        for s in (self.rx, self.ry, self.rz):
            row.addWidget(s)
        f.addRow('Rotate x, y, z (degrees)', row)
        self.tx, self.ty, self.tz = (spin(tip='move %s' % a) for a in 'xyz')
        row = QHBoxLayout()
        for s in (self.tx, self.ty, self.tz):
            row.addWidget(s)
        f.addRow('Move x, y, z', row)
        self.flip_v = QCheckBox('Flip texture V (most tools: on)')
        self.flip_v.setChecked(True)
        f.addRow('', self.flip_v)
        self.two = QCheckBox('Two-sided faces')
        f.addRow('', self.two)
        self.make_col = QCheckBox('Also make collision from it (its cut at z = 0, as a starting point)')
        f.addRow('', self.make_col)
        # (1.13) its skeleton and animation clips
        self.rig = None
        self.anim_box = QGroupBox('Animation (its skeleton and clips)')
        af = QFormLayout(self.anim_box)
        self.anim_info = QLabel('')
        self.anim_info.setWordWrap(True)
        af.addRow(self.anim_info)
        self.animate = QCheckBox('Keep its skeleton and animations (a dyr_ part; the clip plays in game as its .omo)')
        self.animate.setChecked(True)
        self.animate.setToolTip('Off: imported still, in its rest pose')
        af.addRow(self.animate)
        self.clip = QComboBox()
        self.clip.setToolTip('The clip the part plays (one .omo a part: the game\'s generic stage plays one; the '
                             'others are kept with the project, Properties > Animation clips switches)')
        self.clip.setAccessibleName('Clip')
        af.addRow('Clip that plays', self.clip)
        self.loop = QCheckBox('Loop (off: once, holding its last frame)')
        self.loop.setChecked(True)
        af.addRow('', self.loop)
        self.animate.toggled.connect(lambda on: (self.clip.setEnabled(on), self.loop.setEnabled(on)))
        self.anim_box.setVisible(False)
        f.addRow(self.anim_box)
        v.addLayout(f)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Import')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        if path:
            self._load()

    def _browse(self):
        filt = ';;'.join('%s (%s)' % t for t in meshio.MODEL_TYPES)
        p, _ = QFileDialog.getOpenFileName(self, 'Model file', self.path.text() or os.path.expanduser('~'), filt)
        if p:
            self.path.setText(p)
            self._load()

    def _load(self):
        try:
            self.scene = meshio.load(self.path.text())
        except Exception as e:      # noqa: BLE001
            self.scene = None
            self.info.setText('Can\'t read it: %s' % e)
            return
        sc = self.scene
        self._load_rig()
        self.name.setText(os.path.splitext(os.path.basename(self.path.text()))[0][:24])
        tex = sum(1 for m in sc.materials.values() if m.texture)
        missing = [m.name for m in sc.materials.values() if not m.texture]
        self.info.setText('%s\nTextures found: %d of %d material(s)%s.' % (
            sc.summary(), tex, len(sc.materials),
            ' (plain colours: %s)' % ', '.join(missing[:6]) if missing else ''))

    def _load_rig(self):
        """(1.13) the file's skeleton and clips (animimport.read), shown in the Animation box"""
        from .. import animimport as AN
        self.rig = None
        self.clip.clear()
        try:
            self.rig = AN.read(self.scene)
        except Exception as e:      # noqa: BLE001
            self.anim_info.setText('Its animation can\'t be read (%s): it is imported still.' % e)
            self.anim_box.setVisible(True)
            self.animate.setChecked(False)
            self.animate.setEnabled(False)
            return
        if self.rig is None:
            self.anim_box.setVisible(False)
            return
        r = self.rig
        self.animate.setEnabled(True)
        self.animate.setChecked(True)
        for c in r.clips:
            sc_ = r.scene(c)
            fr = int(round((sc_.span[1] - sc_.span[0]) * 60)) + 1
            self.clip.addItem('%s (%d frames)' % (c, fr), c)
        skinned = sum(1 for m in self.scene.meshes if m.skin is not None)
        self.anim_info.setText('%s: %d bone(s) move (%s%s), %d clip(s), %d skinned mesh(es). Bound collision made '
                               'from it follows its bones in game.' % (
                                   r.fmt, len(r.order), ', '.join(r.name(n) for n in r.order[:6]),
                                   ' ...' if len(r.order) > 6 else '', len(r.clips), skinned))
        self.anim_box.setVisible(True)

    def _fit(self):
        if self.scene is None:
            return
        lo, hi = self.scene.bounds()
        w = max(1e-6, float(max(hi[0] - lo[0], hi[2] - lo[2])))
        self.scale.setValue(160.0 / w)

    def options(self):
        return MB.ImportOptions(self.name.text().strip() or 'model', self.preset.currentData(),
                                self.layer.currentData(), self.scale.value(),
                                (self.rx.value(), self.ry.value(), self.rz.value()),
                                (self.tx.value(), self.ty.value(), self.tz.value()), self.flip_v.isChecked(),
                                self.two.isChecked(), animate=self.rig is not None and self.animate.isChecked(),
                                clip=self.clip.currentData(), loop=self.loop.isChecked())


class CopyPartsDialog(Dialog):
    """parts of another stage (and their collision) into this one; (1.10) a part's name clicked: its preview beside
    the lists (gui/preview.py)"""

    def __init__(self, parent, project, current):
        super().__init__(parent)
        self.setWindowTitle('More parts: take parts from another stage')
        self.setMinimumSize(600, 460)
        self.resize(980, 640)
        self.project = project
        self.current = current
        self.src = None
        outer = QVBoxLayout(self)
        self.split = QSplitter(Qt.Horizontal)
        self.split.setChildrenCollapsible(False)
        left = QWidget()
        v = QVBoxLayout(left)
        v.setContentsMargins(0, 0, 0, 0)
        h = QHBoxLayout()
        h.addWidget(QLabel('Stage'))
        self.stage = QComboBox()
        self.stage.setToolTip('A vanilla stage of your data folder or a clone of the project')
        for s in project.clones():
            self.stage.addItem('%s (clone)' % s['name'], ('clone', s['name']))
        for n in project.vanilla_stages('melee'):
            self.stage.addItem(n, ('vanilla', n))
        self.stage.currentIndexChanged.connect(self._load)
        h.addWidget(self.stage, 1)
        v.addLayout(h)
        g = QGroupBox('Model parts (their textures, skeleton and animation come with them)')
        gv = QVBoxLayout(g)
        self.parts = QListWidget()
        self.parts.setSelectionMode(QAbstractItemView.SingleSelection)
        self.parts.setToolTip('Tick the parts to copy; click a name to see it in the preview')
        self.parts.currentItemChanged.connect(self._preview)
        self.parts.currentItemChanged.connect(self._show_pair)
        gv.addWidget(self.parts)
        # (1.12) a part the stage's own code pairs with a gimmick: "Also add its gimmick" (pairs.py)
        self.pair_box = QCheckBox('Also add its gimmick')
        self.pair_box.setToolTip('The gimmick its stage pairs with this part (a ladder, a spring, water, a barrel '
                                 'cannon, the tornado, damage shapes, a conveyor), as Sm4shCloneTool makes it on a '
                                 'stage clone, placed with the part')
        self.pair_box.toggled.connect(self._pair_toggled)
        self.pair_info = QLabel('')
        self.pair_info.setObjectName('hint')
        self.pair_info.setWordWrap(True)
        gv.addWidget(self.pair_box)
        gv.addWidget(self.pair_info)
        self.pair_box.hide()
        self.pair_info.hide()
        self.pairs, self.pair_on = {}, {}
        v.addWidget(g, 2)
        self.with_cols = QCheckBox('Copy the collision that belongs to them (moving platforms rigged to a part)')
        self.with_cols.setChecked(True)
        v.addWidget(self.with_cols)
        self.keep = QCheckBox('Put them where they are on their stage (no placing with the mouse)')   # (1.11)
        self.keep.setToolTip('Off (the usual): after this window, the parts follow the mouse in the view until you '
                             'click where they go. On: copied at once where they are on their own stage. Parts whose '
                             'collision follows their animation (moving platforms) always keep their place: their '
                             'animation is it')
        self.keep.setChecked(False)
        v.addWidget(self.keep)
        g = QGroupBox('Other collisions of that stage')
        gv = QVBoxLayout(g)
        self.cols = QListWidget()
        gv.addWidget(self.cols)
        v.addWidget(g, 1)
        hint = QLabel('Tick the parts you want (click a name to see it), then "Pick them up": they follow the '
                      'mouse in the view until you click, and stay in the Parts palette for next time. Texture ids that '
                      'clash with this stage\'s are renumbered; names that clash get a number.')
        hint.setObjectName('hint')
        hint.setWordWrap(True)
        v.addWidget(hint)
        self.split.addWidget(left)
        from .preview import PartPreview                 # (1.10)
        view = getattr(parent, 'view', None)
        pg = QGroupBox('Preview')
        pv = QVBoxLayout(pg)
        self.preview = PartPreview(self, game_view=lambda: bool(getattr(view, 'game_view', False)))
        pv.addWidget(self.preview)
        self.split.addWidget(pg)
        self.split.setStretchFactor(0, 3)
        self.split.setStretchFactor(1, 2)
        outer.addWidget(self.split, 1)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Pick them up')
        bb.button(QDialogButtonBox.Ok).setToolTip('The ticked parts follow the mouse in the view: click to place them')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)
        if self.stage.count():
            self._load()

    def _preview(self, it, _prev=None):
        """(1.10) the clicked part drawn in the preview"""
        name = it.data(Qt.UserRole) if it is not None else None
        kind_name = self.stage.currentData()
        self.preview.show_part(self.src, kind_name, name if isinstance(name, str) else None)

    def _show_pair(self, it, _prev=None):
        """(1.12) the clicked part's paired gimmick: the check box and what comes with it, or nothing"""
        name = it.data(Qt.UserRole) if it is not None else None
        p = self.pairs.get(name) if isinstance(name, str) else None
        self.pair_box.blockSignals(True)
        self.pair_box.setChecked(bool(p) and self.pair_on.get(name, False))
        self.pair_box.blockSignals(False)
        self.pair_box.setVisible(p is not None)
        self.pair_info.setVisible(p is not None)
        if p is not None:
            from .. import pairs as PR
            self.pair_box.setText('Also add its gimmick: %s' % p.label)
            self.pair_info.setText(PR.describe(p))

    def _pair_toggled(self, on):
        it = self.parts.currentItem()
        name = it.data(Qt.UserRole) if it is not None else None
        if isinstance(name, str) and name in self.pairs:
            self.pair_on[name] = bool(on)
            if on and it.checkState() != Qt.Checked:
                it.setCheckState(Qt.Checked)             # its gimmick comes with the part

    def done(self, r):
        self.preview.close_worker()
        super().done(r)

    def _load(self):
        if self.stage.currentData() is None:
            return
        kind, name = self.stage.currentData()
        self.src_key = (kind, name)                      # (1.17) the stage the parts listed come from
        try:
            self.src = self.project.open_clone(name) if kind == 'clone' else self.project.open_vanilla(name)
        except Exception as e:      # noqa: BLE001
            self.src = None
            self.parts.clear()
            self.parts.addItem('Can\'t open it: %s' % e)
            self.preview.show_part(None, None, None)
            return
        self.parts.clear()
        self.preview.show_part(None, None, None)
        from .. import pairs as PR
        self.pairs, self.pair_on = {}, {}
        for n in self.src.parts:
            try:
                pr = PR.find(self.src, n)
            except Exception:       # noqa: BLE001
                pr = None
            if pr is not None:
                self.pairs[n] = pr
        for n, p in self.src.parts.items():
            cols = [c.name for c in self.src.part_collisions(p)]
            it = QListWidgetItem('%s   [%s%s%s%s]' % (n, p.layer, ', animated' if p.anims else '',
                                                      ', collision: ' + ', '.join(cols) if cols else '',
                                                      ', gimmick: ' + self.pairs[n].what if n in self.pairs else ''))
            it.setData(Qt.UserRole, n)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked)
            self.parts.addItem(it)
        self.cols.clear()
        for k, c in enumerate(self.src.lvd.collisions):
            it = QListWidgetItem('%s   [%s, %d line(s)]' % (c.name, 'drop-through' if C.drop_through(c) else 'solid',
                                                           C.line_count(c)))
            it.setData(Qt.UserRole, k)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked)
            self.cols.addItem(it)

    def picked(self):
        names = [self.parts.item(i).data(Qt.UserRole) for i in range(self.parts.count())
                 if self.parts.item(i).checkState() == Qt.Checked]
        cols = [self.cols.item(i).data(Qt.UserRole) for i in range(self.cols.count())
                if self.cols.item(i).checkState() == Qt.Checked]
        return self.src, names, self.with_cols.isChecked(), cols

    def gimmicks(self):
        """(1.12) the ticked parts whose gimmick comes with them"""
        names = [self.parts.item(i).data(Qt.UserRole) for i in range(self.parts.count())
                 if self.parts.item(i).checkState() == Qt.Checked]
        return [n for n in names if self.pair_on.get(n) and n in self.pairs]


class TemplateDialog(Dialog):
    """(1.12) File > New from template: the recipes (templates.TEMPLATES), each on a stage of the data folder"""

    def __init__(self, parent, project):
        super().__init__(parent)
        from .. import templates as TP
        self.setWindowTitle('New from template')
        self.setMinimumSize(520, 320)
        self.resize(640, 380)
        v = QVBoxLayout(self)
        lab = QLabel('A ready-made starting point, made from a stage of your own data folder. Change anything you '
                     'like, then save it as a new stage (File > Save as new stage clone).')
        lab.setWordWrap(True)
        v.addWidget(lab)
        self.list = QListWidget()
        have = set(project.vanilla_stages('melee')) if project is not None else set()
        for t in TP.TEMPLATES:
            it = QListWidgetItem('%s   [on %s%s]' % (t['title'], t['base'], '' if t['base'] in have else
                                                      ': not in your data folder'))
            it.setData(Qt.UserRole, t['key'])
            if t['base'] not in have:
                it.setFlags(it.flags() & ~Qt.ItemIsEnabled)
            self.list.addItem(it)
        self.list.currentItemChanged.connect(self._show)
        v.addWidget(self.list, 1)
        self.info = QLabel('')
        self.info.setObjectName('hint')
        self.info.setWordWrap(True)
        v.addWidget(self.info)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Start from it')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        if self.list.count():
            self.list.setCurrentRow(0)

    def _show(self, it, _prev=None):
        from .. import templates as TP
        key = it.data(Qt.UserRole) if it is not None else None
        t = next((x for x in TP.TEMPLATES if x['key'] == key), None)
        self.info.setText(t['description'] if t else '')

    def choice(self):
        it = self.list.currentItem()
        if it is None or not (it.flags() & Qt.ItemIsEnabled):
            return None
        return it.data(Qt.UserRole)


class NewCloneDialog(Dialog):
    def __init__(self, parent, base, has_exe):
        super().__init__(parent)
        self.setWindowTitle('Save as a new stage clone')
        self.setMinimumWidth(560)
        v = QVBoxLayout(self)
        t = QLabel('Sm4shCloneTool makes a new stage slot from %s (its stage-select entry, names and icons; the '
                   'executable\'s new stage kind) and the editor saves your stage as its folder, in one go: if '
                   'anything fails, the project is left as it was.' % base)
        t.setWordWrap(True)
        v.addWidget(t)
        f = QFormLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText('MyStage')
        self.name.setToolTip('The folder name (stage/melee/<Name>): a capital letter, then letters, digits or _')
        f.addRow('Folder name', self.name)
        self.title = QLineEdit()
        self.title.setToolTip('The name the stage select shows')
        f.addRow('Title', self.title)
        self.series = QLineEdit()
        self.series.setPlaceholderText('(the base\'s)')
        f.addRow('Series line', self.series)
        self.page = QComboBox()
        self.page.addItem('Page 2 (room for 40 clones)', 2)
        self.page.addItem('Page 1 (one free slot)', 1)
        f.addRow('Stage select page', self.page)
        self.exe = QCheckBox('Patch the executable too (cross_f.rpx / Aroma / Cemu outputs of the project)')
        self.exe.setChecked(has_exe)
        self.exe.setEnabled(has_exe)
        f.addRow('', self.exe)
        v.addLayout(f)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Make the clone')
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def values(self):
        return (self.name.text().strip(), self.title.text().strip() or self.name.text().strip(),
                self.page.currentData(), self.series.text().strip() or None, self.exe.isChecked())


SHORTCUTS = [
    ('Ctrl+O', 'Open a project'), ('Ctrl+Shift+O', 'Open a stage of the project'), ('Ctrl+S', 'Save'),
    ('Ctrl+Shift+S', 'Save as a new stage clone'), ('Ctrl+B', 'Build (save, then Sm4shCloneTool\'s build)'),
    ('Ctrl+Z / Ctrl+Y', 'Undo / redo (Ctrl+Shift+Z too)'), ('Del', 'Delete what is selected'),
    ('Esc', 'Select nothing / stop drawing'), ('1', 'Select mode'), ('2', 'Draw solid collision'),
    ('3', 'Draw a drop-through platform'),
    ('W / A / S / D', '(1.12) Move the selection up / left / down / right by the nudge distance (Shift 10 x, Alt '
     '0.1 x); nothing selected: move the camera'),
    ('Q / E', '(1.12) Turn the selection left / right by the rotate step (Shift: 90 degrees)'),
    ('M', 'Move mode: drag a part, or a collision by one of its lines (what is under it in the scene tree moves too)'),
    ('Enter', 'Finish the line being drawn'), ('C', 'Close the outline being drawn'),
    ('Backspace', 'Remove the last point drawn'), ('Insert', 'Split the selected line'),
    ('N', 'Flip the selected line\'s normal'), ('L / R', 'Ledge at the selected line\'s left / right end'),
    ('Ctrl+arrows', 'Nudge the selected point by one grid step'), ('Double-click a line', 'Add a point there'),
    ('Tab', '3D / side view'), ('F', 'Frame the stage'), ('G', 'Grid on / off'),
    ('Ctrl+Home', '(1.13) Reset the camera: the view the stage opened with (its angle, zoom and framing; side view: '
     'its pan and zoom); the selection is ignored (Home is the timeline\'s frame 0)'),
    ('Drag on empty space', '(1.13) Box selection: left to right, what is wholly inside; right to left, what it '
     'touches (Shift adds, Ctrl takes out); background layers, hidden and locked objects are never boxed'),
    ('Drag one of several selected', '(1.13) Move the whole selection (W / A / S / D and Q / E too: about its middle)'),
    ('Alt+click', '(1.13) The next model behind the one under the cursor (again: the one behind that)'),
    ('Right-click (no drag)', '(1.13) The view\'s menu: attach to a model, detach, select, frame, reset the camera'),
    ('T, then the sphere', '(1.13) Models mode: drag a ring to turn about X (red), Y (green) or Z (blue), the outer '
     'ring about the view axis, inside the sphere to turn freely; Shift: 15 degree steps'),
    ('V', '(1.7) Game view on / off (the stage as the game draws it, or the simple view)'),
    ('Ctrl+click', 'Select one more (or one less), in the viewport and the scene tree'),
    ('Scene tree: drag onto / between', 'Make a child of it / put it there (keeps its place)'),
    ('Scene tree: F2 / H / L', 'Rename / hide or show / lock or unlock'),
    ('Scene tree: Ctrl+G', 'Group the selected'),
    ('Scene tree: Ctrl+Right / Ctrl+Left', 'Child of the row above / out of its parent'),
    ('Scene tree: F / Del', 'Frame it in the viewport / delete'),
    ('Space', 'Play / pause animations'),
    ('K', '(1.5) Key the selected part\'s bone at the frame shown (position, rotation, scale)'),
    ('Alt+, / Alt+.', '(1.5) The selected part\'s previous / next key'),
    ('Key lanes: Del / Ctrl+C / Ctrl+V', '(1.5) Delete / copy the selected keys / paste them at the frame shown'),
    ('Key lanes: click / Ctrl+click / drag', '(1.5) Select a key / one more / move them (whole frames)'),
    ('Key lanes: double-click / Left / Right', '(1.5) Add a key there / the previous / next key'),
    ('Right-drag / arrows', 'Orbit (3D) or pan (side view)'), ('Middle-drag / Shift+arrows', 'Pan'),
    ('Wheel / + / -', 'Zoom'), ('Ctrl+I', 'Import a model (then it follows the mouse: click to place it)'),
    ('Ctrl+Shift+C', '(1.17) Take parts: the Parts palette (click a part, then click in the view to place it; More '
     'parts... for any stage\'s)'),
    ('While placing: left click / right click / Esc', '(1.17) Place one more / stop placing / stop placing'),
    ('[ / ]', '(1.17) Show only the previous / next layer of models (All layers comes round too)'),
    ('Ctrl+K', 'Collision from the selected model'), ('F7', 'Check the stage'), ('P / Shift+P', 'Add a spawn / respawn'),
    ('Ctrl+= / Ctrl+- / Ctrl+0', 'Text size bigger / smaller / normal'), ('Ctrl+L', 'Labels on / off'),
    ('Ctrl+H', 'High contrast on / off'),
    ('Ctrl+,', 'Settings (every setting the editor remembers, and resetting them)'), ('F1', 'This list'),
]


class ShortcutsDialog(Dialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle('Keyboard shortcuts')
        self.setMinimumSize(460, 380)
        self.resize(560, 600)
        v = QVBoxLayout(self)
        t = QTreeWidget()
        t.setHeaderLabels(['Keys', 'What'])
        t.setColumnWidth(0, 200)
        for k, w in SHORTCUTS:
            QTreeWidgetItem(t, [k, w])
        v.addWidget(t)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)


class LogDialog(Dialog):
    def __init__(self, parent, title, text):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(480, 320)
        self.resize(720, 480)
        v = QVBoxLayout(self)
        e = QPlainTextEdit(text)
        e.setReadOnly(True)
        v.addWidget(e)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)


class DamageFloorsDialog(Dialog):
    """(1.7) the attack of the stage's spikes / lava / frostbite lines on the stage clones (Sm4shCloneTool 2.6): a
    group per type, its check box on = the type hurts with these values (the stage file's `_tag_DMG000k` /
    `_tag_DMK000k` points); off = no attack (it doesn't hurt, as on any new stage slot)"""

    def __init__(self, parent, ed):
        from .. import gimmicks as GM
        super().__init__(parent)
        self.setWindowTitle('Damage floors')
        self.setMinimumSize(600, 300)
        v = QVBoxLayout(self)
        info = QLabel('Spikes, lava and frostbite lines hurt in a new stage slot only with an attack: give each type one '
                      'here (the stage clones, Sm4shCloneTool 2.6: the game\'s own floor attack with these values). The '
                      'Hurt surface always hurts (damage 25, angle 361).')
        info.setWordWrap(True)
        v.addWidget(info)
        self.boxes, self.widgets = {}, {}
        row = QHBoxLayout()                              # the three types side by side (a short screen fits them)
        v.addLayout(row)
        tips = {'damage': 'damage (%)', 'angle': 'launch angle (degrees; 361: the Sakurai angle)',
                'growth': 'knockback growth', 'base': 'base knockback', 'set': 'set knockback (0: none)',
                'effect': 'the hit\'s effect (the attack data\'s +0x43)'}
        for typ, name in sorted(GM.FLOOR_TYPES.items()):
            cur = ed.damage_floor(typ)
            vals = cur or GM.FLOOR_DEFAULTS[typ]
            g = QGroupBox('%s (surface 0x%X)' % (name.capitalize(), GM.FLOOR_KINDS[typ]))
            g.setCheckable(True)
            g.setChecked(cur is not None)
            g.setToolTip('On: %s lines hurt on the stage clones with this attack; off: they don\'t' % name)
            f = QFormLayout(g)
            w = {}
            for fld, _code, _i in GM.FLOOR_FIELDS:
                if fld == 'effect':
                    c = QComboBox()
                    for eid, en in GM.EFFECTS:
                        c.addItem('%s (%d)' % (en, eid), eid)
                    i = c.findData(int(vals[fld]))
                    if i < 0:
                        c.addItem('id %d' % int(vals[fld]), int(vals[fld]))
                        i = c.count() - 1
                    c.setCurrentIndex(i)
                elif fld == 'damage':
                    c = spin(0.0, 999.0, 1, 1.0, tips[fld])
                    c.setValue(float(vals[fld]))
                else:
                    c = spin_int(0, 999 if fld != 'angle' else 361, int(vals[fld]))
                c.setToolTip(tips[fld])
                c.setAccessibleName('%s %s' % (name, tips[fld]))
                f.addRow(fld.capitalize(), c)
                w[fld] = c
            row.addWidget(g)
            self.boxes[typ], self.widgets[typ] = g, w
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def values(self):
        """{type: {field: value} or None}"""
        out = {}
        for typ, g in self.boxes.items():
            if not g.isChecked():
                out[typ] = None
                continue
            w = self.widgets[typ]
            out[typ] = {f: (w[f].currentData() if f == 'effect' else
                            float(w[f].value()) if f == 'damage' else int(w[f].value())) for f in w}
        return out


def spin_int(lo, hi, v):
    s = QSpinBox()
    s.setRange(lo, hi)
    s.setValue(v)
    return s


__all__ = ['ProjectDialog', 'StagePicker', 'ImportDialog', 'CopyPartsDialog', 'NewCloneDialog', 'ShortcutsDialog',
           'LogDialog', 'DamageFloorsDialog', 'QDoubleSpinBox']


class GimmickPresetDialog(Dialog):
    """(1.14) Stage > Add gimmick > Ladder / Spring / Water / Conveyor: the look. "No model (gimmick only)" first and
    chosen; then the stages that have one (presets.py), each previewed fitted to the gimmick's rectangle (the box
    drawn over it), greyed when its stage isn't in the game data folder"""

    def __init__(self, parent, what, rect, data):
        super().__init__(parent)
        from .. import presets as PS
        from .preview import PartPreview
        self.setWindowTitle('Add a %s: its look' % what)
        self.what, self.rect, self.data = what, tuple(float(v) for v in rect), data
        self.srcs = {}
        outer = QVBoxLayout(self)
        hint = QLabel('The %s works the same with any look. A look copies that stage\'s model (its textures and '
                      'animation) from your game data folder, fits it to the %s and attaches the %s to it (moved, '
                      'turned and deleted with it).' % (what, what, what))
        hint.setWordWrap(True)
        hint.setObjectName('hint')
        outer.addWidget(hint)
        self.split = QSplitter(Qt.Horizontal)
        self.list = QListWidget()
        self.list.setAccessibleName('Looks')
        it = QListWidgetItem(PS.NONE_TITLE)
        it.setData(Qt.UserRole, PS.NONE)
        it.setToolTip('The %s alone, with no model: as Stage > Add gimmick made it before 1.14' % what)
        self.list.addItem(it)
        for p in PS.of(what):
            it = QListWidgetItem(p.title)
            it.setData(Qt.UserRole, p.key)
            ok = PS.available(data, p)
            it.setToolTip(PS.describe(p) if ok else 'needs stage/%s/%s/model/%s in the game data folder' % (
                p.form, p.stage, p.folder))
            if not ok:
                it.setFlags(it.flags() & ~Qt.ItemIsEnabled)
            self.list.addItem(it)
        self.list.setCurrentRow(0)
        self.split.addWidget(self.list)
        pg = QGroupBox('Preview (fitted to the %s: %.0f x %.0f)' % (what, self.rect[1] - self.rect[0],
                                                                   self.rect[3] - self.rect[2]))
        pv = QVBoxLayout(pg)
        view = getattr(parent, 'view', None)
        self.preview = PartPreview(self, game_view=lambda: bool(getattr(view, 'game_view', False)))
        self.preview.cols.setText('Box')
        self.preview.cols.setToolTip('Draw the %s\'s rectangle over the model' % what)
        self.preview._collision = self._box
        pv.addWidget(self.preview)
        self.split.addWidget(pg)
        self.split.setStretchFactor(0, 2)
        self.split.setStretchFactor(1, 3)
        outer.addWidget(self.split, 1)
        self.info = QLabel('')
        self.info.setWordWrap(True)
        self.info.setObjectName('hint')
        outer.addWidget(self.info)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText('Add the %s' % what)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)
        self.list.currentItemChanged.connect(self._show)
        self._show(self.list.currentItem())

    def choice(self):
        it = self.list.currentItem()
        return it.data(Qt.UserRole) if it is not None else None

    def _show(self, it, _prev=None):
        from .. import presets as PS
        from .. import stage as ST2
        key = it.data(Qt.UserRole) if it is not None else None
        p = PS.BY_KEY.get(key)
        if p is None:
            self.preview.show_part(None, None, None)
            self.preview.pic.setText('%s: the %s alone (drawn in the viewport as its rectangle)' % (PS.NONE_TITLE,
                                                                                                  self.what))
            self.info.setText('')
            return
        try:
            src = self.srcs.get(p.key)
            if src is None:
                full = PS.load_source(self.data, p)
                part, _m = PS.fitted_copy(full.parts[p.folder], self.rect, p.fit)
                src = ST2.StageDoc()
                src.folder, src.name, src.form, src.files, src.lvd = full.folder, full.name, full.form, \
                    full.files, full.lvd
                src.parts = {p.folder: part}
                from .preview import TEX_ONLY
                for n, q in full.parts.items():         # textures kept in another part's .nut (mini_doc's rule)
                    if n != p.folder and q.files.get('model.nut'):
                        src.parts[TEX_ONLY + n] = ST2.Part(TEX_ONLY + n, {'model.nut': q.files['model.nut']})
                self.srcs[p.key] = src
                self.info.setText(PS.describe(p, self.rect, full.parts[p.folder]))
            else:
                self.info.setText(PS.describe(p))
            self.preview.show_part(src, 'preset:' + p.key, p.folder)
        except Exception as e:      # noqa: BLE001
            self.info.setText('%s: %s' % (p.title, e))

    def _box(self, q, mvp, _frame):
        """the gimmick's rectangle over the picture"""
        import numpy as np
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QColor, QPainter, QPen
        l, r, b, t = self.rect
        p = QPainter(q)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(255, 143, 208), 2))
        w, h = q.width(), q.height()
        qs = []
        for x, y in ((l, b), (r, b), (r, t), (l, t), (l, b)):
            v = mvp @ np.array([x, y, 0.0, 1.0])
            if v[3] <= 0:
                p.end()
                return
            qs.append(QPointF((v[0] / v[3] + 1) * w / 2, (1 - v[1] / v[3]) * h / 2))
        for a, c in zip(qs, qs[1:]):
            p.drawLine(a, c)
        p.end()

    def done(self, r):
        self.preview.close_worker()
        super().done(r)
