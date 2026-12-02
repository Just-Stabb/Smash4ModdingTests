"""The Settings tab (beside Properties; Edit > Settings, Ctrl+,): every setting the editor remembers, grouped, each with
its control and a short explanation. A change takes effect at once and is saved at once, like the toolbar's and the
View menu's own. Reset a group or everything to the defaults (projects and game files are never touched), clear the
recent projects, and where the settings file is (deleting it, with the editor closed, resets everything too)."""
import os

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout,
                               QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMessageBox,
                               QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget)

from .. import collision as C
from .. import settings as SET
from . import gameview as GV
from .panels import Flow, keep_words, narrow


def _hint(text):
    h = QLabel(text)
    h.setObjectName('hint')
    h.setWordWrap(True)
    return h


def wrap_path(p):
    """a path that can wrap at its separators in a word-wrapped label"""
    return (p or '').replace('/', '/\u200b').replace('\\', '\\\u200b')


class SettingsPage(QScrollArea):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setAccessibleName('Settings')
        body = QWidget()
        self.setWidget(body)
        v = QVBoxLayout(body)
        t = QLabel('Settings')
        t.setObjectName('title')
        v.addWidget(t)
        v.addWidget(_hint('What the editor remembers between runs. Changes take effect at once and are saved at once. '
                          'Resetting never touches your projects, stages or game files.'))
        self.controls = {}          # setting key -> its control
        self.group_boxes = {}
        self.reset_buttons = {}
        self._busy = False
        for g, title in SET.GROUPS:
            box = QGroupBox(title)
            box.setObjectName('settings_' + g)
            f = QFormLayout(box)
            f.setRowWrapPolicy(QFormLayout.WrapLongRows)
            f.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
            getattr(self, '_group_' + g)(f)
            b = QPushButton('Reset %s' % SET.group_name(g))
            b.setToolTip('Back to the defaults: %s. Nothing else changes.' % SET.describe_group(g))
            b.clicked.connect(lambda _c=False, g=g: self.reset_group(g))
            row = QHBoxLayout()
            row.addStretch(1)
            row.addWidget(b)
            f.addRow(row)
            self.reset_buttons[g] = b
            self.group_boxes[g] = box
            v.addWidget(box)
        # the file, and resetting everything
        box = QGroupBox('Settings file')
        bv = QVBoxLayout(box)
        self.file_label = QLabel()
        self.file_label.setWordWrap(True)
        self.file_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.file_label.setAccessibleName('Settings file')
        bv.addWidget(self.file_label)
        bv.addWidget(_hint(wrap_path(
            'Every setting above is in this one file. To reset them by hand: quit the editor, delete the file and '
            'start the editor again (it starts with the defaults). On Windows it is '
            'C:\\Users\\<you>\\.sm4sheasystageeditor.json, on Linux ~/.sm4sheasystageeditor.json, on macOS '
            '/Users/<you>/.sm4sheasystageeditor.json.')))
        roww = QWidget()
        row = Flow(roww)
        b = QPushButton('Open folder')
        b.setToolTip('Show the folder the settings file is in')
        b.clicked.connect(self.open_folder)
        self.open_folder_button = b
        row.addWidget(b)
        b = QPushButton('Reset all settings to defaults...')
        b.setToolTip('Every setting above back to its default (asks first). Projects and game files are not touched')
        b.clicked.connect(self.reset_all)
        self.reset_all_button = b
        row.addWidget(b)
        bv.addWidget(roww)
        v.addWidget(box)
        v.addStretch(1)
        keep_words(self)
        self.refresh()

    # ------------------------------------------------------------ the groups
    def _add(self, f, key, w, label=None):
        st = SET.BY_KEY[key]
        w.setToolTip(st.help)
        w.setAccessibleName(st.label)
        w.setAccessibleDescription(st.help)
        self.controls[key] = w
        if isinstance(w, QCheckBox):
            f.addRow(w)
        else:
            f.addRow(label or st.label, w)
        f.addRow(_hint(st.help))
        return w

    def _group_paths(self, f):
        for key, folder, filt in (('last.out', True, ''), ('last.data', True, ''),
                                  ('last.exe', False, 'Executable (*.rpx);;All files (*)')):
            e = QLineEdit()
            e.setPlaceholderText('(none)')
            e.editingFinished.connect(lambda key=key, e=e: self._set_path(key, e.text()))
            b = QPushButton('Browse...')
            b.setToolTip('Choose the %s' % SET.BY_KEY[key].label)
            b.clicked.connect(lambda _c=False, key=key, e=e, folder=folder, filt=filt: self._browse(key, e, folder,
                                                                                                    filt))
            st = SET.BY_KEY[key]
            e.setToolTip(st.help)
            e.setAccessibleName(st.label)
            self.controls[key] = e
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(0, 0, 0, 0)
            h.addWidget(e, 1)
            h.addWidget(b)
            f.addRow(st.label, w)
            f.addRow(_hint(st.help))
        f.addRow(_hint('Builds go into the project folder (INSTALL_TO_data/ for your SD card or data folder, and the '
                       'executable outputs: patched cross_f.rpx, Aroma, Cemu graphic pack); the editor keeps no other '
                       'output, Cemu or SD card folder. Each project also keeps its own data folder and cross_f.rpx in '
                       'its sm4shclonetool_project.json.'))

    def _browse(self, key, e, folder, filt):
        start = e.text() or os.path.expanduser('~')
        if folder:
            p = QFileDialog.getExistingDirectory(self, SET.BY_KEY[key].label, start)
        else:
            p, _ = QFileDialog.getOpenFileName(self, SET.BY_KEY[key].label, start, filt)
        if p:
            e.setText(p)
            self._set_path(key, p)

    def _group_look(self, f):
        c = QComboBox()
        c.addItem('Dark', 'dark')
        c.addItem('Light', 'light')
        c.currentIndexChanged.connect(lambda _i: self._busy or self.win.set_base_theme(c.currentData()))
        self._add(f, 'base_theme', c)
        b = QCheckBox('High contrast')
        b.toggled.connect(lambda on: self._busy or self.win.set_theme(
            'contrast' if on else SET.get(self.win.settings, 'base_theme')))
        self._add(f, 'theme', b)
        s = QSpinBox()
        s.setRange(75, 250)
        s.setSingleStep(15)
        s.setSuffix(' %')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_scale(val / 100.0))
        self._add(f, 'scale', s)
        w = QWidget()                                                         # (1.13) the selection's colour
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        e = QLineEdit()
        e.setMaxLength(7)
        e.setPlaceholderText('#7FD4FF')
        e.editingFinished.connect(lambda: self._busy or self._set_color(e.text()))
        b = QPushButton('Choose...')
        b.setToolTip('Pick the selection outline colour')
        b.clicked.connect(self._pick_color)
        h.addWidget(e, 1)
        h.addWidget(b)
        self.outline_edit = e
        st = SET.BY_KEY['outline_color']
        e.setToolTip(st.help)
        e.setAccessibleName(st.label)
        self.controls['outline_color'] = e
        f.addRow(st.label, w)
        f.addRow(_hint(st.help))

    def _set_color(self, text):
        import re
        t = text.strip()
        if not t.startswith('#'):
            t = '#' + t
        if re.match(r'^#[0-9A-Fa-f]{6}$', t):
            self.win.set_outline_color(t.upper())
        self.refresh()

    def _pick_color(self):
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        c = QColorDialog.getColor(QColor(SET.get(self.win.settings, 'outline_color')), self, 'Selection outline colour')
        if c.isValid():
            self.win.set_outline_color(c.name().upper())
            self.refresh()

    def _group_view(self, f):
        s = QDoubleSpinBox()
        s.setRange(15, 75)
        s.setDecimals(0)
        s.setSingleStep(5)
        s.setSuffix(' degrees')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_fov(val))
        self._add(f, 'fov', s)
        b = QCheckBox(SET.BY_KEY['start_side'].label)
        b.toggled.connect(lambda on: self._busy or self.win.set_setting('start_side', on))
        self._add(f, 'start_side', b)
        b = QCheckBox(SET.BY_KEY['hide_points'].label)                     # (1.12)
        b.toggled.connect(lambda on: self._busy or self.win.set_setting('hide_points', on))
        self._add(f, 'hide_points', b)
        s = QDoubleSpinBox()
        s.setRange(0.1, 5000)
        s.setDecimals(1)
        s.setSingleStep(5.0)
        s.setSuffix(' units')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_setting('camera_step', float(val)))
        self._add(f, 'camera_step', s)
        lab = QLabel('Show in the viewport (View > Show)')
        lab.setWordWrap(True)
        f.addRow(lab)
        grid = QGridLayout()
        grid.setContentsMargins(12, 0, 0, 0)
        for k, (key, text) in enumerate(SET.SHOW):
            cb = QCheckBox(text)
            st = SET.BY_KEY['show.' + key]
            cb.setToolTip(st.help)
            cb.setAccessibleName(st.label)
            cb.toggled.connect(lambda on, key=key: self._busy or self.win.show_acts[key].setChecked(on))
            self.controls['show.' + key] = cb
            grid.addWidget(cb, k, 0)
        f.addRow(grid)
        f.addRow(_hint('Hiding a kind only hides it in the view: it stays in the stage and is saved.'))

    def _group_grid(self, f):
        b = QCheckBox(SET.BY_KEY['grid.show'].label)
        b.toggled.connect(lambda on: self._busy or self.win.set_grid(show=on))
        self._add(f, 'grid.show', b)
        b = QCheckBox(SET.BY_KEY['grid.linked'].label)
        b.toggled.connect(lambda on: self._busy or self.win.set_grid(linked=on))
        self._add(f, 'grid.linked', b)
        s = QDoubleSpinBox()
        s.setRange(0.05, 10000)
        s.setDecimals(2)
        s.setSingleStep(1.0)
        s.setSuffix(' units')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_grid(size=float(val)))
        self._add(f, 'grid.size', s)
        s = QSpinBox()
        s.setRange(2, 100)
        s.setSuffix(' cells')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_grid(major=int(val)))
        self._add(f, 'grid.major', s)
        self.grid_now = QLabel()
        self.grid_now.setWordWrap(True)
        self.grid_now.setAccessibleName('The grid now')
        f.addRow(self.grid_now)

    def _group_editing(self, f):
        s = QDoubleSpinBox()
        s.setRange(0, 100)
        s.setDecimals(2)
        s.setSingleStep(0.5)
        s.setSpecialValueText('off')
        s.setSuffix(' units')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_snap(val))
        self._add(f, 'snap', s)
        b = QCheckBox(SET.BY_KEY['snap_vertices'].label)
        b.toggled.connect(lambda on: self._busy or self.win.set_snap_vertices(on))
        self._add(f, 'snap_vertices', b)
        c = narrow(QComboBox())
        for k, n, _t in C.KINDS[:0x1D]:
            c.addItem(n, k)
        c.currentIndexChanged.connect(lambda _i: self._busy or self.win.set_surface(c.currentData()))
        self._add(f, 'surface', c)
        s = QDoubleSpinBox()
        s.setRange(0, 1000)
        s.setDecimals(2)
        s.setSingleStep(0.5)
        s.setSuffix(' units')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_setting('nudge', float(val)))
        self._add(f, 'nudge', s)
        s = QDoubleSpinBox()
        s.setRange(0.1, 180)
        s.setDecimals(1)
        s.setSingleStep(5.0)
        s.setSuffix(' degrees')
        s.setKeyboardTracking(False)
        s.valueChanged.connect(lambda val: self._busy or self.win.set_setting('rotate_step', float(val)))
        self._add(f, 'rotate_step', s)

    def _group_playback(self, f):
        b = QCheckBox('Loop')
        b.toggled.connect(lambda on: self._busy or self.win.playbar.loop.setChecked(on))
        self._add(f, 'loop', b)
        c = QComboBox()
        for sp in SET.SPEEDS:
            c.addItem('%gx' % sp, sp)
        c.currentIndexChanged.connect(lambda _i: self._busy or self.win.playbar.set_speed(c.currentData()))
        self._add(f, 'speed', c)
        b = QCheckBox(SET.BY_KEY['stage_lighting'].label)
        b.toggled.connect(lambda on: self._busy or self.win.set_stage_lighting(on))
        self._add(f, 'stage_lighting', b)
        b = QCheckBox(SET.BY_KEY['game_view'].label)              # (1.7)
        b.toggled.connect(lambda on: self._busy or GV.set_game_view(self.win, on))
        self._add(f, 'game_view', b)
        b = QCheckBox(SET.BY_KEY['emulate'].label)                # (1.14)
        b.toggled.connect(lambda on: self._busy or self.win.set_emulate(on))
        self._add(f, 'emulate', b)

    def _group_recent(self, f):
        lst = QListWidget()
        lst.setSelectionMode(QAbstractItemView.ExtendedSelection)
        lst.setTextElideMode(Qt.ElideMiddle)
        lst.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        lst.setMinimumHeight(70)
        lst.setMaximumHeight(160)
        lst.itemDoubleClicked.connect(lambda it: self.win.open_project_path(it.data(Qt.UserRole)))
        st = SET.BY_KEY['recent']
        lst.setToolTip(st.help + ' Double-click one to open it.')
        lst.setAccessibleName(st.label)
        self.controls['recent'] = lst
        f.addRow(lst)
        f.addRow(_hint(st.help))
        roww = QWidget()
        row = Flow(roww)
        b = QPushButton('Remove selected')
        b.setToolTip('Take the selected projects off the list (the projects stay where they are)')
        b.clicked.connect(self.remove_recent)
        self.remove_recent_button = b
        row.addWidget(b)
        b = QPushButton('Clear recent list')
        b.setToolTip('Empty the list (the projects stay where they are)')
        b.clicked.connect(self.win.clear_recent)
        self.clear_recent_button = b
        row.addWidget(b)
        f.addRow(roww)
        st = SET.BY_KEY['recent_parts']                      # (1.17) the Parts palette's list
        lab = QLabel()
        lab.setWordWrap(True)
        lab.setAccessibleName(st.label)
        lab.setToolTip(st.help)
        self.controls['recent_parts'] = lab
        f.addRow(st.label, lab)
        f.addRow(_hint(st.help))
        roww = QWidget()
        row = Flow(roww)
        b = QPushButton('Clear recent parts')
        b.setToolTip('Empty the Parts palette\'s list (pinned parts kept; your stages don\'t change)')
        b.clicked.connect(self.win.clear_recent_parts)
        self.clear_parts_button = b
        row.addWidget(b)
        f.addRow(roww)

    def _group_window(self, f):
        lab = QLabel()
        lab.setWordWrap(True)
        self.window_label = lab
        for key in ('geometry', 'window_state'):
            self.controls[key] = lab
        lab.setAccessibleName('Window size and panels')
        f.addRow(lab)
        f.addRow(_hint('The window\'s size and place and where its panels are (Stage, Properties, Settings, Checks '
                       'and log) are remembered when you quit. View > Panels shows a panel you closed.'))
        b = QPushButton('Put the panels back now')
        b.setToolTip('The default size and panel layout (View > Panels > Reset the panels)')
        b.clicked.connect(self.win.reset_layout)
        self.layout_button = b
        row = QHBoxLayout()
        row.addWidget(b)
        row.addStretch(1)
        f.addRow(row)

    # ------------------------------------------------------------ values
    def refresh(self):
        """the controls show the window's settings (after a change made anywhere)"""
        s = self.win.settings
        self._busy = True
        try:
            for key in ('last.out', 'last.data', 'last.exe'):
                e = self.controls[key]
                if not e.hasFocus():
                    e.setText(SET.get(s, key) or '')
            c = self.controls['base_theme']
            c.setCurrentIndex(max(0, c.findData(SET.get(s, 'base_theme'))))
            self.controls['theme'].setChecked(SET.get(s, 'theme') == 'contrast')
            self.controls['scale'].setValue(int(round(SET.get(s, 'scale') * 100)))
            if not self.controls['outline_color'].hasFocus():
                self.controls['outline_color'].setText(SET.get(s, 'outline_color'))
            self.controls['fov'].setValue(SET.get(s, 'fov'))
            self.controls['start_side'].setChecked(SET.get(s, 'start_side'))
            for key, _t in SET.SHOW:
                self.controls['show.' + key].setChecked(SET.get(s, 'show.' + key))
            for key in ('grid.show', 'grid.linked'):
                self.controls[key].setChecked(SET.get(s, key))
            self.controls['grid.size'].setValue(SET.get(s, 'grid.size'))
            self.controls['grid.major'].setValue(SET.get(s, 'grid.major'))
            self.controls['grid.size'].setEnabled(not SET.get(s, 'grid.linked') or not SET.get(s, 'snap'))
            self.grid_now.setText('Now: a cell of %g units%s, a major line every %g units.' % (
                self.win.grid_step(), ' (the snapping grid\'s)' if SET.get(s, 'grid.linked') and SET.get(s, 'snap')
                else '', self.win.grid_step() * SET.get(s, 'grid.major')))
            self.controls['snap'].setValue(SET.get(s, 'snap'))
            self.controls['snap_vertices'].setChecked(SET.get(s, 'snap_vertices'))
            c = self.controls['surface']
            c.setCurrentIndex(max(0, c.findData(SET.get(s, 'surface'))))
            self.controls['loop'].setChecked(SET.get(s, 'loop'))
            c = self.controls['speed']
            c.setCurrentIndex(max(0, c.findData(SET.get(s, 'speed'))))
            self.controls['stage_lighting'].setChecked(SET.get(s, 'stage_lighting'))
            self.controls['game_view'].setChecked(SET.get(s, 'game_view'))
            lst = self.controls['recent']
            lst.clear()
            for r in SET.get(s, 'recent'):
                lst.addItem(r)
                it = lst.item(lst.count() - 1)
                it.setData(Qt.UserRole, r)
                it.setToolTip(r)
            if not SET.get(s, 'recent'):
                lst.addItem('(none yet)')
                lst.item(0).setFlags(Qt.NoItemFlags)
            self.remove_recent_button.setEnabled(bool(SET.get(s, 'recent')))
            self.clear_recent_button.setEnabled(bool(SET.get(s, 'recent')))
            rp = SET.get(s, 'recent_parts')
            pinned = sum(1 for e in rp if isinstance(e, dict) and e.get('pinned'))
            self.controls['recent_parts'].setText('%d part(s) in the Parts palette%s' % (
                len(rp), ' (%d pinned)' % pinned if pinned else ''))
            self.clear_parts_button.setEnabled(any(not e.get('pinned') for e in rp if isinstance(e, dict)))
            self.refresh_window()
            self.file_label.setText('Settings file: %s%s' % (wrap_path(SET.path()), '' if os.path.exists(SET.path())
                                                             else ' (not written yet)'))
        finally:
            self._busy = False

    def refresh_window(self):
        saved = bool(SET.get(self.win.settings, 'geometry'))
        g = self.win.geometry()
        self.window_label.setText('Now %d x %d. %s' % (
            g.width(), g.height(), 'The size, place and panels of when you last quit are saved.' if saved else
            'Not saved yet: they are saved when you quit.'))

    def _set_path(self, key, text):
        if self._busy:
            return
        v = text.strip() or (None if key == 'last.exe' else '')
        if SET.get(self.win.settings, key) != v:
            self.win.set_setting(key, v)

    def remove_recent(self):
        lst = self.controls['recent']
        gone = {it.data(Qt.UserRole) for it in lst.selectedItems()}
        if gone:
            self.win.set_setting('recent', [r for r in SET.get(self.win.settings, 'recent') if r not in gone])
            self.win._fill_recent()

    def reset_group(self, g):
        self.win.reset_settings(g)

    def confirm_box(self):
        """the question Reset all asks (a box of its own, so the screenshots can show it)"""
        box = QMessageBox(QMessageBox.Warning, 'Reset all settings',
                          'Reset every setting of the editor to its default?', QMessageBox.Reset | QMessageBox.Cancel,
                          self.win)
        box.setInformativeText(
            'You lose:\n'
            '- the project, game data folder and cross_f.rpx the Open project window remembers,\n'
            '- the recent projects list and the Parts palette\'s recent parts,\n'
            '- the look (theme, high contrast, text size),\n'
            '- the 3D view, snapping and playback choices,\n'
            '- the window\'s size and where its panels are.\n\n'
            'Your projects, stages and game files are not touched: open a project again with File > Open '
            'project.')
        box.setDefaultButton(QMessageBox.Cancel)
        return box

    def reset_all(self):
        if self.confirm_box().exec() == QMessageBox.Reset:
            self.win.reset_settings(None)

    def open_folder(self):
        d = os.path.dirname(os.path.abspath(SET.path()))
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))
