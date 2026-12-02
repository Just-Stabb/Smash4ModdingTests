"""The main window: the viewport in the middle, the stage's contents on the left, the properties on the right, the
checks and the log below, a toolbar with icons and words, every action in a menu with its shortcut."""
import os
import traceback

import numpy as np

from PySide6.QtCore import QByteArray, QObject, QThread, Qt, QTimer, Signal
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import (QApplication, QComboBox, QDockWidget, QFileDialog, QInputDialog, QLabel, QMainWindow,
                               QMessageBox, QProgressDialog, QToolBar, QToolButton, QWidget, QDialog)

from .. import VERSION
from .. import collision as C
from .. import editor as E
from .. import gimmicks as GM
from .. import project as PJ
from .. import scene as SC
from .. import settings as SET
from .. import stage as ST
from . import dialogs as D
from . import icons as I
from .panels import Bottom, Props
from .scenetree import SceneTree
from .settingspage import SettingsPage
from .theme import Theme
from .viewport import Viewport

APP = 'Sm4shEasyStageEditor'


def load_settings():
    """the settings file (sm4sheasystageeditor/settings.py: every key filled in)"""
    return SET.load()


def save_settings(s):
    SET.save(s)


class Worker(QObject):
    done = Signal(object, object)
    line = Signal(str)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def go(self):
        try:
            r = self.fn(lambda s: self.line.emit(str(s)))
            self.done.emit(r, None)
        except Exception as e:      # noqa: BLE001
            self.done.emit(None, '%s\n\n%s' % (e, traceback.format_exc()))


class TrackWorker(QObject):
    """(1.14) a stage's preview track made on a worker thread (stagesim.make): progress and the result by signals"""
    progress = Signal(int, int)
    done = Signal(object, object)

    def __init__(self, doc, exe, **kw):
        super().__init__()
        self.doc, self.exe, self.stop = doc, exe, False
        self.kw = kw                     # (1.16) frames, pokes (a state forced)

    def go(self):
        from .. import stagesim as SS
        try:
            tr = SS.make(self.doc, self.exe, progress=lambda d, n: (self.progress.emit(d, n), not self.stop)[1],
                         **self.kw)
            self.done.emit(tr, None)
        except Exception as e:      # noqa: BLE001
            self.done.emit(None, '%s\n\n%s' % (e, traceback.format_exc()))


class MainWindow(QMainWindow):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = SET.complete(settings) if settings is not None else SET.load()
        self.theme = Theme(self.settings['theme'], self.settings['scale'])
        self.theme.outline = self.settings['outline_color']
        self.theme.apply()
        self.project = None
        self.ed = None
        self.settings_page = None
        self.setWindowTitle(APP)
        self.resize(*self.default_size())
        self.view = Viewport(self)
        self.view.cam.fov = float(self.settings['fov'])
        self.view.stage_lighting = self.settings['stage_lighting']
        self.timeline = None
        self.view.status.connect(lambda s: self.coords.setText(s))
        self.view.picked.connect(self.refresh_selection)
        self.tree = SceneTree(self)
        self.tree.selected.connect(self._tree_select)
        self.tree.visibility.connect(self._visibility)
        self.props = Props(self)
        self.bottom = Bottom()
        self.bottom.goto.connect(self._goto)
        self.stage_dock = self._dock(self.tree, 'Scene', Qt.LeftDockWidgetArea, 'stage_dock')
        self.props_dock = self._dock(self.props, 'Properties', Qt.RightDockWidgetArea, 'props_dock')
        self.bottom_dock = self._dock(self.bottom, 'Checks and log', Qt.BottomDockWidgetArea, 'bottom_dock')
        self.coords = QLabel('')
        self.coords.setMinimumWidth(180)
        self.statusBar().addPermanentWidget(self.coords)
        self._actions()
        from PySide6.QtWidgets import QVBoxLayout
        from .playback import PlayBar, Timeline, timeline_scroll
        central = QWidget()
        cv = QVBoxLayout(central)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)
        cv.addWidget(self.view, 1)
        self.playbar = PlayBar(self)
        cv.addWidget(self.playbar)
        self.setCentralWidget(central)
        self.timeline = Timeline(self)
        from .keys import TimelineTab
        self.timeline_tab = TimelineTab(self, self.timeline)      # (1.5) the keys of the selected part on top
        self.keys = self.timeline_tab.keys
        self.bottom.addTab(timeline_scroll(self.timeline_tab), 'Timeline')
        self.playbar.loop.setChecked(self.settings['loop'])
        self.playbar.set_speed(self.settings['speed'], store=False)
        self.settings_page = SettingsPage(self)
        self.settings_dock = self._dock(self.settings_page, 'Settings', Qt.RightDockWidgetArea, 'settings_dock')
        self.tabifyDockWidget(self.props_dock, self.settings_dock)
        from .masterpacks import MasterPacks                # (1.9) Sm4shCloneTool 2.2's master scan, packs, merge:
        self.master_page = MasterPacks(self)                 # a tab of the bottom panel, beside the Timeline
        self.bottom.addTab(self.master_page, 'Master && packs')
        from .logictab import LogicTab                     # (1.11) the stage's own rules (logic.py)
        self.logic_tab = LogicTab(self)
        from PySide6.QtWidgets import QScrollArea
        self.logic_scroll = QScrollArea()                   # (its minimum height doesn't hold the window's up)
        self.logic_scroll.setWidgetResizable(True)
        self.logic_scroll.setWidget(self.logic_tab)
        self.bottom.addTab(self.logic_scroll, 'Logic')
        from .builderpanel import BuilderPanel             # (1.15) the Stage Builder's palette
        self.builder_panel = BuilderPanel(self)
        from PySide6.QtWidgets import QScrollArea as _SA
        self.builder_scroll = _SA()
        self.builder_scroll.setWidgetResizable(True)
        self.builder_scroll.setWidget(self.builder_panel)
        self.builder_scroll.setMinimumHeight(30)
        self.builder_dock = self._dock(self.builder_scroll, 'Stage Builder', Qt.RightDockWidgetArea, 'builder_dock')
        self.builder_dock.hide()                 # (its own panel, right under Properties: Stage > Stage Builder parts, B)
        from .formspanel import FormsPanel                 # (1.16) forms, areas, rooms and events
        self.forms_panel = FormsPanel(self)
        self.forms_dock = self._dock(self.forms_panel, 'Forms', Qt.RightDockWidgetArea, 'forms_dock')
        self.tabifyDockWidget(self.props_dock, self.forms_dock)
        self.forms_dock.hide()                   # (shown with a stage that has forms, or Stage > Forms and events)
        from .partspalette import PartsPalette             # (1.17) the parts used lately, placed with the mouse
        self.parts_palette = PartsPalette(self)
        self.parts_scroll = _SA()                # (in a scroll area: it never holds the window's height up)
        self.parts_scroll.setWidgetResizable(True)
        self.parts_scroll.setWidget(self.parts_palette)
        self.parts_scroll.setMinimumHeight(30)
        self.parts_dock = self._dock(self.parts_scroll, 'Parts', Qt.RightDockWidgetArea, 'parts_dock')
        self.tabifyDockWidget(self.props_dock, self.parts_dock)
        self.placing_entry, self.placing_ctx, self.placed_count = None, {}, 0
        self._sources = {}                       # (1.17) stages parts are taken from (the last few, opened once)
        self._scenes = {}                        # (1.17) model files read for placing
        self.props_dock.raise_()
        self._menus()
        from . import gameview                  # (1.7) View > Game view
        gameview.install(self)
        self._toolbar()
        self.default_docks()
        self._default_state = self.saveState()
        self._layout_restored = self.restore_layout()
        self._shown_once = False
        self.update_title()
        self.check_timer = QTimer(self)
        self.check_timer.setSingleShot(True)
        self.check_timer.timeout.connect(self.run_checks)
        self.apply_grid()
        self.settings_page.refresh()
        self.log('%s %s. Open a project (Ctrl+O) to start.' % (APP, VERSION))

    # ------------------------------------------------------------ building the window
    def _dock(self, w, title, area, name):
        d = QDockWidget(title, self)
        d.setObjectName(name)
        d.setWidget(w)
        d.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
        self.addDockWidget(area, d)
        return d

    def _act(self, name, text, fn, key=None, icon=None, tip=None, checkable=False):
        a = QAction(text, self)
        if key:
            a.setShortcuts([QKeySequence(k) for k in (key if isinstance(key, (list, tuple)) else [key])])
        if icon:
            a.setIcon(I.icon(icon, self.theme.c['text']))
            a.setData(icon)
        t = tip or text.replace('&', '').replace('...', '')
        if key:
            t += '  (%s)' % (key if isinstance(key, str) else ' / '.join(key))
        a.setToolTip(t)
        a.setStatusTip(t)
        a.setCheckable(checkable)
        a.triggered.connect(fn)
        setattr(self, 'act_' + name, a)
        keys = key if isinstance(key, (list, tuple)) else [key] if key else []
        if keys and all('Ctrl' not in k and 'Alt' not in k and not k.startswith('F') or k in ('F',) for k in keys):
            # a plain key (S, D, Tab, Del, ...): the viewport's own, so typing in a field and moving the focus with
            # Tab work as usual
            a.setShortcutContext(Qt.WidgetShortcut)
            self.view.addAction(a)
        else:
            self.addAction(a)
        return a

    def _actions(self):
        A = self._act
        A('project', '&Open project...', self.open_project, 'Ctrl+O', 'open', 'Open (or start) a Sm4shCloneTool project')
        A('stage', 'Open &stage...', self.open_stage, 'Ctrl+Shift+O', 'open',
          'Open one of the project\'s stage clones, or a vanilla stage as the base of a new clone')
        A('template', 'New from &template...', self.new_from_template, 'Ctrl+Alt+N', 'open',   # (1.12) templates.py
          'A new stage from a ready-made recipe applied to a stage of your data folder (then save it as a clone)')
        A('save', '&Save', self.save, 'Ctrl+S', 'save', 'Save the stage into the project (all or nothing)')
        A('save_clone', 'Save as new stage &clone...', self.save_as_clone, 'Ctrl+Shift+S', 'save',
          'Make a new stage clone with this stage as its folder')
        A('build', '&Build', self.build, 'Ctrl+B', 'build',
          'Save, then Sm4shCloneTool\'s build of the project (the patched executable / Aroma / Cemu outputs)')
        A('quit', '&Quit', self.close, 'Ctrl+Q')
        A('undo', '&Undo', self.undo, ['Ctrl+Z'], 'undo')
        A('redo', '&Redo', self.redo, ['Ctrl+Y', 'Ctrl+Shift+Z'], 'redo')
        A('delete', '&Delete', self.delete_selection, 'Del', 'delete', 'Delete what is selected')
        A('deselect', 'Select &nothing', self.deselect, 'Esc')
        A('snap', 'Snapping...', self.snap_settings, None, None, 'Grid size and snapping to points')
        A('settings', 'Se&ttings...', self.show_settings, 'Ctrl+,', None,
          'Every setting the editor remembers (paths, look, view, snapping, playback, recent projects, window), and '
          'resetting them')
        A('master', '&Master && packs...', self.show_master, None, None,
          'Sm4shCloneTool\'s master executable scan, patch pack export and merge, on the open project')
        A('reset_layout', 'Reset the panels', self.reset_layout, None, None,
          'The window\'s default size and panel layout')
        A('clear_recent', 'Clear recent list', self.clear_recent, None, None,
          'Empty the recent projects list (the projects stay where they are)')
        A('view3d', '&3D / side view', self.toggle_view, 'Tab', 'side', 'Switch between the 3D view and the side view '
                                                                      '(the z = 0 plane the fighters play on)',
          checkable=True)
        A('frame', '&Frame the stage', self.view.frame_all, 'F', 'frame')
        A('code_parts', 'Show code-placed parts at their origin', lambda on: self.show_code_parts(on), None, None,
          '(1.13) The parts the stage\'s own code places or moves that the editor hasn\'t traced, drawn where their '
          'files put them (mostly the stage\'s origin, stacked). Off (default): hidden, with a note in the scene tree',
          checkable=True)
        A('reset_camera', 'Reset the &camera', self.view.reset_camera, 'Ctrl+Home', 'frame',      # (1.13)
          'The camera as the stage opened: its default angle and zoom, framed on the play area (the side view: its '
          'pan and zoom); the selection is ignored')
        A('attach', '&Attach to model...', lambda: self.attach_selection(), None, None,              # (1.13)
          'Attach the selected collisions, points and shapes to a model: moving, nudging or turning the model moves '
          'them with it (an animated part with a skeleton: a collision follows its bone in game)')
        A('detach', 'D&etach from model', lambda: self.detach_selection(), None, None,
          'The selected objects no longer move with the model they are attached to (they stay where they are)')
        A('grid', 'Show the &grid', lambda on: self.set_setting_and_grid('grid.show', bool(on)), 'G', 'grid',
          'The grid over the stage on the fighters\' plane (z = 0): its size is the toolbar\'s Grid (the Settings '
          'tab\'s Grid group)', checkable=True)
        self.act_grid.setChecked(SET.get(self.settings, 'grid.show'))
        A('play', '&Play', lambda on: self.view.set_playing(on), 'Space', 'play',
          'Play / pause every animation of the stage together at 60 frames a second: the parts\' bone and material '
          'animations, visibility, texture swaps, the lighting', checkable=True)
        self.act_play.setShortcutContext(Qt.WindowShortcut)      # Space plays wherever the focus is (fields keep it)
        self.view.removeAction(self.act_play)
        self.addAction(self.act_play)
        A('step_back', 'Step back', lambda: self.view.step(-1), ',', 'step_back', 'One frame back')
        A('step_fwd', 'Step forward', lambda: self.view.step(1), '.', 'step_fwd', 'One frame forward')
        A('rewind', 'Frame 0', lambda: self.view.seek(0), 'Home', 'rewind', 'Back to frame 0')
        A('text_up', 'Bigger text', lambda: self.set_scale(self.theme.scale + 0.15), ['Ctrl+=', 'Ctrl++'])
        A('text_down', 'Smaller text', lambda: self.set_scale(self.theme.scale - 0.15), 'Ctrl+-')
        A('text_reset', 'Normal text size', lambda: self.set_scale(1.0), 'Ctrl+0')
        A('contrast', '&High contrast', lambda on: self.set_theme('contrast' if on else
                                                                  self.settings['base_theme']),
          'Ctrl+H', None, 'Black and white with bright, thick lines', checkable=True)
        A('light', '&Light theme', lambda on: self.set_theme('light' if on else 'dark'), None, None, checkable=True)
        A('mode_select', '&Select', lambda: self.set_mode('select'), '1', 'select', 'Select and drag (1.12: key 1; S is WASD\'s)')
        A('mode_draw', '&Draw collision', lambda: self.set_mode('draw', 'solid'), '2', 'draw',
          'Draw solid collision: click points, Enter finishes, C closes the outline')
        A('mode_drop', 'Draw &platform', lambda: self.set_mode('draw', 'drop'), '3', 'platform',
          'Draw a drop-through (soft) platform')
        A('rotate', '&Rotate the selection', lambda: self.rotate_selection(1), None, 'move',     # (1.12) Q / E
          'Turn the selected model, collision or gimmick shape about its middle by the rotate step (Settings; Q / E '
          'in the view, Shift: 90 degrees); what is under it in the scene tree turns with it')
        A('mode_move', '&Move part', lambda: self.set_mode('move'), 'M', 'move',
          'Drag the selected model part (Shift: in depth)')
        A('mode_models', 'Select and move m&odels', lambda: self.set_mode('models'), 'T', 'move',
          '(1.11) Click a model to select it, then drag its gizmo: the X / Y / Z arrows, the XY square, (1.13) the '
          'rotation sphere (a ring turns about X red, Y green or Z blue; the outer ring about the view axis; inside it '
          'turns freely; Shift: 15 degree steps), the corner box (scale); its bound collision follows')
        g = QActionGroup(self)
        for a in (self.act_mode_select, self.act_mode_draw, self.act_mode_drop, self.act_mode_move,
                  self.act_mode_models):
            a.setCheckable(True)
            g.addAction(a)
        self.act_mode_select.setChecked(True)
        self.act_contrast.setChecked(self.theme.name == 'contrast')
        self.act_light.setChecked(self.settings['base_theme'] == 'light')
        A('import', '&Import model...', self.import_model, 'Ctrl+I', 'import',
          'A 3D model (OBJ, FBX, COLLADA, glTF) with its textures as a new part')
        A('copy', '&Take parts...', self.show_parts_palette, 'Ctrl+Shift+C', 'copy',      # (1.17) the palette
          'The Parts palette: the parts you used lately, with their pictures. Click one, then click in the view to '
          'put it there (as many as you like; right click or Esc stops). "More parts..." picks new ones from any stage')
        A('more_parts', '&More parts from another stage...', lambda: self.copy_parts(), None, None,
          'Browse every stage\'s parts (the game\'s and your clones) and pick some: they follow the mouse until you '
          'click (and go into the Parts palette)')
        A('stop_placing', 'Stop placing', lambda: self.end_placement(), None, None,
          'Stop placing the part that follows the mouse (Esc or a right click in the view do the same)')
        A('layer_prev', 'Previous layer', lambda: self.step_layer(-1), '[', 'layer_prev',      # (1.17) layers shown
          'Show only the previous layer of the stage\'s models (All layers comes round too)')
        A('layer_next', 'Next layer', lambda: self.step_layer(1), ']', 'layer_next',
          'Show only the next layer of the stage\'s models (All layers comes round too)')
        A('layer_all', 'All layers', lambda: self.set_layer_filter(None), None, None,
          'Show the models of every layer (the default)')
        A('background', 'Copy part as &background...', self.background_copy, None, 'background',
          'A copy of the selected part on a background layer')
        A('slice', 'Collision from &model', self.collision_from_part, 'Ctrl+K', 'slice',
          'Cut the selected model at z = 0 into collision lines (a starting point)')
        A('spawn', 'Add &spawn', lambda: self.add_point('spawn'), 'P', 'spawn')
        A('respawn', 'Add &respawn', lambda: self.add_point('respawn'), 'Shift+P', 'spawn')
        A('itemline', 'Add &item spawner line', self.add_item_line, None, None,
          'A line along which items appear, across the view\'s middle')
        A('damage_floors', '&Damage floors...', self.damage_floors, None, None,
          '(1.7) The attack of the stage\'s spikes, lava and frostbite lines on the stage clones (Sm4shCloneTool 2.6)')
        A('forms', 'Forms and events...', self.show_forms, None, None,
          '(1.16) A transforming / travelling stage\'s forms, areas, rooms and events: go to, preview alone, show / '
          'hide, what each does in game')
        A('bake_forms', 'Bake the stage\'s code into the clone...', lambda: self.bake_forms(), None, None,
          '(1.16) The parts the stage\'s code moves or shows become keys and visibility keys (and Sm4shCloneTool '
          '2.12\'s lvd record schedule), for a stage clone')
        A('builder', 'Stage &Builder parts...', self.show_builder, 'B', None,
          '(1.15) The game\'s Stage Builder\'s parts: draw ground and lava with its pens, place moving floors, springs '
          'and cannons (its looks from stage/other/StageEdit)')
        A('final_points', 'Add &Final Smash points', self.add_final_smash_points, None, None,
          'The Final Smash points every stage reads (Olimar\'s, Ike\'s, Ness\'s) that the stage hasn\'t got, at its '
          'middle: they work in a new stage slot')
        self.gimmick_acts = []
        for what, text, tip in (
                ('damager-sphere', 'Damage shape: hurts (sphere)', 'A damager sphere (as the Great Cave Offensive\'s '
                                                                    'trucks): read only by a stage\'s own code'),
                ('damagee-capsule', 'Damage shape: takes hits (capsule)', 'A damagee capsule (as Luigi\'s Mansion\'s '
                                                                          'pillars): read only by a stage\'s own code'),
                ('rect', 'Area (rectangle)', 'A general rectangle (as the Great Cave Offensive\'s wind areas): read '
                                             'only by a stage\'s own code'),
                ('circle', 'Area (circle)', 'A general circle: read only by a stage\'s own code'),
                ('path', 'Path', 'A general path (as Wrecking Crew\'s floors): read only by a stage\'s own code'),
                ('point', 'Point', 'A general point (as the barrel cannons\' places): read only by a stage\'s own '
                                   'code'),
                ('ladder', 'Ladder (stage clones)', '(1.7) A ladder fighters climb, from the rectangle\'s bottom to its '
                                                    'top: the game\'s own, made on the stage clones by '
                                                    'Sm4shCloneTool 2.6'),
                ('spring', 'Spring (stage clones)', '(1.7) A spring fighters bounce off (its power in Properties): the '
                                                    'game\'s own, made on the stage clones by Sm4shCloneTool 2.6'),
                ('water', 'Water (stage clones)', '(1.7) Water fighters swim in (the rectangle): the game\'s own water '
                                                  'area, made on the stage clones by Sm4shCloneTool 2.6')):
            a = QAction(text, self)
            a.setToolTip(tip)
            a.setStatusTip(tip)
            a.triggered.connect(lambda _c=False, w=what: self.add_gimmick(w))
            self.gimmick_acts.append(a)
        self.hazard_acts = []                                # (1.8) Sm4shCloneTool 2.7's hazards
        for what, text, tip in (
                ('wind', 'Wind', 'A wind rectangle: fighters in it are pushed its way (strength, angle in '
                                 'Properties): the game\'s own area push, made on the stage clones by Sm4shCloneTool 2.7'),
                ('conveyor', 'Conveyor on the selected line', 'The selected floor line made a conveyor (speed in '
                                                              'Properties; negative: to the left), as Mario Maker\'s '
                                                              'treadmills'),
                ('breaking', 'Breaking platform (selected collision or part)',
                 'The selected collision (or model part with its bound collision) breaks after its hits or damage, '
                 'and comes back after its frames'),
                ('falling', 'Falling platform (selected collision or part)',
                 'The selected collision (or model part with its bound collision) falls a while after a fighter lands '
                 'on it, as Mario Maker\'s donut blocks, and comes back'),
                ('barrel', 'Barrel cannon (from Kongo Jungle 64)', 'Kongo Jungle 64\'s barrel cannon: its three parts '
                                                                    'copied and its capture rectangle (launch angle, '
                                                                    'power, auto-fire in Properties)'),
                ('damage', 'Selected damage shape works in game', 'A Damager hurts with an attack, a Damagee takes '
                                                                  'hits (its values in Properties)'),
                ('tornado', 'Tornado (from Hyrule Castle 64)', '(1.10) Hyrule Castle 64\'s tornado: its three parts '
                                                               'copied, its values from its stage, a path across the '
                                                               'view\'s middle (Sm4shCloneTool 2.9)'),
                ('tornado_path', 'Tornado path segment', '(1.10) Another segment of the tornado\'s path across the '
                                                         'view\'s middle (up to 4: it picks one each time it comes)')):
            a = QAction(text, self)
            a.setToolTip(tip)
            a.setStatusTip(tip)
            a.triggered.connect(lambda _c=False, w=what: self.add_hazard(w))
            self.hazard_acts.append(a)
        self.enemy_acts = []                                 # (1.14) Sm4shCloneTool 2.11's enemies
        from sm4shclonetool import stage_enemies as SEN
        for name, (_k, cat, place, title) in SEN.ENEMIES.items():
            a = QAction(title, self)
            tip = ('An enemy spawn at the view\'s middle: the game\'s own %s, made by its enemy manager on the stage '
                   'clone (%s; every interval while fewer than "at most" live; Properties sets them). %s' % (
                       title, 'the Master Fortress minions: category sm' if cat == 2 else 'a stage boss: category ml',
                       'It drops to the ground below.' if place == 1 else 'It appears where it is placed.'))
            a.setToolTip(tip)
            a.setStatusTip(tip)
            a.triggered.connect(lambda _c=False, n=name: self.add_enemy(n))
            self.enemy_acts.append(a)
        self.trigger_acts = []                               # (1.9) Sm4shCloneTool 2.8's animation events
        for what, text, tip in (
                ('area', 'Trigger area', 'An area (at the view\'s middle): an animation set to start when a fighter '
                                         'touches area n (the Timeline tab\'s Starts) starts when one does'),
                ('platform', 'Trigger platform (selected collision or part)',
                 'The selected collision (or a model part with its bound collision): an animation set to start when a '
                 'fighter lands on platform n starts when one does')):
            a = QAction(text, self)
            a.setToolTip(tip)
            a.setStatusTip(tip)
            a.triggered.connect(lambda _c=False, w=what: self.add_trigger(w))
            self.trigger_acts.append(a)
        A('animate', 'Animate part with &keys', self.animate_part, None, 'key',
          'Make the selected part ready for keys (a dyr_ folder with a skeleton; the collision under it bound to it), '
          'then show its keys in the Timeline tab')
        A('key', 'Add &key', lambda: self.keys.add_key('all'), 'K', 'key',
          'Key position, rotation and scale of the selected part\'s bone at the frame shown')
        A('key_prev', 'Previous key', lambda: self.keys.jump(-1), 'Alt+,', None, 'The selected part\'s previous key')
        A('key_next', 'Next key', lambda: self.keys.jump(1), 'Alt+.', None, 'The selected part\'s next key')
        A('edit_keys', 'Edit keys in the &Timeline', self.show_keys, None, None,
          'The Timeline tab with the selected part\'s keys (taller)')
        A('check', '&Check the stage', self.run_checks, 'F7', 'check',
          'Collision, ledges, normals, spawns, boxes, texture ids')
        A('logic', '&Logic (the stage\'s own rules)...', self.show_logic, 'Ctrl+Shift+L', None,
          '(1.11) Rules: when something happens on the stage, do something (stage clones: Sm4shCloneTool 2.10)')
        A('split', 'Split line', lambda: self._sel_line(lambda ci, li: self.ed.insert_vertex(ci, li)), 'Insert')
        A('flip', 'Flip normal', lambda: self._sel_line(lambda ci, li: self.ed.flip_normal(ci, li)), 'N')
        A('ledge_l', 'Left ledge on / off', lambda: self._sel_line(
            lambda ci, li: self.ed.set_ledge(ci, li, 'L', not C.has_ledge(self.ed.col(ci), li, 'L'))), 'L')
        A('ledge_r', 'Right ledge on / off', lambda: self._sel_line(
            lambda ci, li: self.ed.set_ledge(ci, li, 'R', not C.has_ledge(self.ed.col(ci), li, 'R'))), 'R')
        A('shortcuts', '&Keyboard shortcuts', lambda: D.ShortcutsDialog(self).exec(), 'F1')
        A('about', '&About', self.about)
        self.show_acts = {}
        for key, text in SET.SHOW:
            a = QAction(text, self)
            a.setCheckable(True)
            on = SET.get(self.settings, 'show.' + key)
            a.setChecked(on)
            self.view.show[key] = on
            a.toggled.connect(lambda on, k=key: self._show(k, on))
            self.show_acts[key] = a
        self.show_acts['labels'].setShortcut('Ctrl+L')         # (1.10) labels on / off
        self.show_acts['labels'].setToolTip('The names drawn in the viewport (Ctrl+L); the selected and the hovered '
                                            'object keep theirs')

    def _menus(self):
        mb = self.menuBar()
        m = mb.addMenu('&File')
        for a in (self.act_project, self.act_stage, self.act_template):
            m.addAction(a)
        self.recent_menu = m.addMenu('Recent projects')
        self._fill_recent()
        m.addAction(self.act_settings)
        m.addSeparator()
        for a in (self.act_save, self.act_save_clone, self.act_build, self.act_master):
            m.addAction(a)
        m.addSeparator()
        m.addAction(self.act_quit)
        m = mb.addMenu('&Edit')
        for a in (self.act_undo, self.act_redo, None, self.act_delete, self.act_deselect, None, self.act_split,
                  self.act_flip, self.act_ledge_l, self.act_ledge_r, None, self.act_snap, self.act_settings):
            m.addAction(a) if a else m.addSeparator()
        m = mb.addMenu('&View')
        for a in (self.act_view3d, self.act_frame, self.act_reset_camera, None, self.act_play, self.act_step_back,
                  self.act_step_fwd, self.act_rewind, None):
            m.addAction(a) if a else m.addSeparator()
        sm = m.addMenu('Show')
        sm.addAction(self.act_grid)
        sm.addAction(self.act_code_parts)
        sm.addSeparator()
        for a in self.show_acts.values():
            sm.addAction(a)
        self.groups_menu = m.addMenu('Hide by group')            # (1.10) groups.py
        self.groups_menu.setToolTip('Whole groups of objects off in the viewport (not drawn, not picked); the stage\'s '
                                    'files never change. Kept with the project')
        self.groups_menu.aboutToShow.connect(self.fill_groups)
        self.layout_menu = m.addMenu('Layout')                    # (1.11) layouts.py, Smashville's guest set
        self.layout_menu.setToolTip('Which collision file, course or guest set of the stage is shown (the editor\'s '
                                    'view: kept with the project, never written to the stage)')
        self.layout_menu.aboutToShow.connect(self.fill_layouts)
        lm = m.addMenu('Layer shown')                             # (1.17)
        for a in (self.act_layer_all, self.act_layer_prev, self.act_layer_next):
            lm.addAction(a)
        pm = m.addMenu('Panels')
        for d in (self.stage_dock, self.props_dock, self.settings_dock, self.bottom_dock, self.builder_dock,
                  self.forms_dock, self.parts_dock):
            pm.addAction(d.toggleViewAction())
        pm.addSeparator()
        pm.addAction(self.act_reset_layout)
        m.addSeparator()
        for a in (self.act_text_up, self.act_text_down, self.act_text_reset, self.act_contrast, self.act_light):
            m.addAction(a)
        m = mb.addMenu('&Stage')
        for a in (self.act_mode_select, self.act_mode_draw, self.act_mode_drop, self.act_mode_move,
                  self.act_mode_models, self.act_rotate, self.act_attach, self.act_detach, None,
                  self.act_import, self.act_copy, self.act_more_parts, self.act_stop_placing, self.act_background,
                  self.act_slice, None, self.act_spawn,
                  self.act_respawn, self.act_itemline, None, self.act_animate, self.act_key, self.act_key_prev,
                  self.act_key_next, self.act_edit_keys, None, self.act_logic, self.act_check):
            m.addAction(a) if a else m.addSeparator()
            if a is self.act_itemline:                       # (1.6) the gimmicks
                gm = m.addMenu('Add &gimmick')
                gm.addAction(self.act_final_points)
                gm.addSeparator()
                for g in self.gimmick_acts:
                    gm.addAction(g)
                hm = gm.addMenu('Hazards (stage clones, 1.8)')
                for g in self.hazard_acts:
                    hm.addAction(g)
                tm = gm.addMenu('Animation triggers (stage clones, 1.9)')
                for g in self.trigger_acts:
                    tm.addAction(g)
                em = gm.addMenu('Enemies (stage clones, 1.14)')
                for g in self.enemy_acts:
                    em.addAction(g)
                m.addAction(self.act_damage_floors)
                m.addAction(self.act_builder)                # (1.15)
                m.addAction(self.act_forms)                  # (1.16)
                m.addAction(self.act_bake_forms)
        m = mb.addMenu('&Help')
        m.addAction(self.act_shortcuts)
        m.addAction(self.act_about)

    def _toolbar(self):
        """three toolbars in a row (file and view, the stage's tools, the drawing settings); a narrow window puts the
        next one on a row of its own instead of hiding its buttons in an overflow menu"""
        self.toolbars = []
        for name, title, acts in (
                ('tools', 'File and view', (self.act_project, self.act_save, self.act_build, None, self.act_undo,
                                            self.act_redo, None, self.act_view3d, self.act_frame, self.act_grid)),
                ('layers', 'Layers', ()),             # (1.17) the layer shown: beside the view's tools
                ('stage_tools', 'Stage tools', (self.act_mode_select, self.act_mode_draw, self.act_mode_drop,
                                                self.act_mode_move, self.act_mode_models, None, self.act_import, self.act_copy,
                                                self.act_slice, self.act_spawn, None, self.act_check)),
                ('drawing', 'Drawing', ())):
            tb = QToolBar(title)
            tb.setObjectName(name)
            tb.setToolButtonStyle(Qt.ToolButtonIconOnly if name == 'layers' else Qt.ToolButtonTextUnderIcon)
            tb.setMovable(False)
            self.addToolBar(Qt.TopToolBarArea, tb)
            self.toolbars.append(tb)
            for a in acts:
                if a is None:
                    tb.addSeparator()
                else:
                    tb.addAction(a)
        self.toolbar = self.toolbars[0]
        self._tb_size()
        tb = self.toolbars[3]
        self.draw_box = QWidget()
        self.draw_labels = (QLabel(' Snap '), QLabel(' Surface '), QLabel(' Grid '))
        lab = self.draw_labels[0]
        self.snap_box = QComboBox()
        for v in SET.SNAPS:
            self.snap_box.addItem('off' if v == 0 else '%g' % v, v)
        self.snap_box.setToolTip('Grid snapping for points (units). Points also snap to other points nearby')
        self.snap_box.setAccessibleName('Snap to grid')
        lab.setBuddy(self.snap_box)
        self._snap_index(self.settings['snap'])
        self.snap_box.currentIndexChanged.connect(self._snap_changed)
        lab = self.draw_labels[1]
        self.kind_box = QComboBox()
        for k, n, _t in C.KINDS[:0x1D]:
            self.kind_box.addItem(n, k)
        self.kind_box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.kind_box.setMinimumContentsLength(14)
        self.kind_box.setToolTip('The surface new collision lines get')
        self.kind_box.setAccessibleName('Surface of new lines')
        lab.setBuddy(self.kind_box)
        self.kind_box.setCurrentIndex(max(0, self.kind_box.findData(self.settings['surface'])))
        lab = self.draw_labels[2]
        self.grid_box = QComboBox()
        self.grid_box.setToolTip('The grid\'s size (units): "as Snap" follows the snapping grid; another size gives '
                                 'the grid its own (points still snap to Snap). G shows / hides it')
        self.grid_box.setAccessibleName('Grid size')
        lab.setBuddy(self.grid_box)
        self._fill_grid_box()
        self.grid_box.activated.connect(self._grid_box_changed)
        self.kind_box.currentIndexChanged.connect(lambda _i: self.set_setting('surface', self.kind_box.currentData()))
        from PySide6.QtWidgets import QGridLayout
        g = QGridLayout(self.draw_box)
        g.setContentsMargins(2, 0, 2, 0)
        g.setVerticalSpacing(2)
        self.draw_stacked = None
        self._stack_drawing(False)
        tb.addWidget(self.draw_box)
        tb = self.toolbars[1]                                    # (1.17) the layer shown: after the view's tools
        self.layer_label = QLabel(' Layer ')
        tb.addWidget(self.layer_label)
        tb.addAction(self.act_layer_prev)
        self.layer_box = QComboBox()
        self.layer_box.setToolTip('Show only one layer of the stage\'s models: the stage itself, the near or the far '
                                  'background ...; All layers (the default) shows them all. [ and ] step through '
                                  'them. Hidden models are only hidden in the view, never deleted')
        self.layer_box.setAccessibleName('Layer shown')
        self.layer_box.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.layer_box.setMinimumContentsLength(18)
        self.layer_box.setMaximumWidth(int(250 * max(1.0, self.theme.scale)))
        self.layer_label.setBuddy(self.layer_box)
        self.layer_box.addItem('All layers', None)
        self.layer_box.activated.connect(lambda _i: self.set_layer_filter(self.layer_box.currentData()))
        tb.addWidget(self.layer_box)
        tb.addAction(self.act_layer_next)
        # Tab: the toolbar's fields, then the viewport and the play bar (reading order)
        QWidget.setTabOrder(self.layer_box, self.snap_box)            # (1.17) the layer shown (first row) first
        QWidget.setTabOrder(self.snap_box, self.grid_box)
        QWidget.setTabOrder(self.grid_box, self.kind_box)
        QWidget.setTabOrder(self.kind_box, self.view)
        QWidget.setTabOrder(self.view, self.playbar.first_focus())
        short = {'project': 'Project', 'save': 'Save', 'build': 'Build', 'undo': 'Undo', 'redo': 'Redo',
                 'view3d': 'Side view', 'frame': 'Frame', 'mode_select': 'Select', 'mode_draw': 'Draw',
                 'mode_drop': 'Platform', 'mode_move': 'Move', 'mode_models': 'Models', 'import': 'Import', 'copy': 'Take parts',
                 'slice': 'Cut model', 'spawn': 'Spawn', 'check': 'Check', 'grid': 'Grid', 'layer_prev': 'Previous',
                 'layer_next': 'Next'}
        for k, t in short.items():
            getattr(self, 'act_' + k).setIconText(t)

    def _tb_size(self):
        from PySide6.QtCore import QSize
        s = int(26 * self.theme.scale)
        for tb in self.toolbars:
            tb.setIconSize(QSize(s, s))
        self.wrap_toolbars()

    def _stack_drawing(self, stacked):
        """the drawing settings side by side (Snap, Surface) or one above the other (narrow windows: beside the
        stage tools instead of on a row of their own)"""
        if stacked == self.draw_stacked:
            return
        self.draw_stacked = stacked
        g = self.draw_box.layout()
        ws = (self.draw_labels[0], self.snap_box, self.draw_labels[2], self.grid_box, self.draw_labels[1],
              self.kind_box)
        for w in ws:
            g.removeWidget(w)
        for k, w in enumerate(ws):
            if stacked:                       # Snap and Grid on the first row, Surface under them
                r, c = (0, k) if k < 4 else (1, k - 4)
                g.addWidget(w, r, c, 1, 1 if k < 4 else (1 if k == 4 else 3))
            else:
                g.addWidget(w, 0, k)
        g.invalidate()
        self.draw_box.adjustSize()

    def _rows(self, widths, room):
        """the toolbars' rows: where each starts a new one"""
        x, out = 0, []
        for need in widths:
            brk = x > 0 and x + need > room
            out.append(brk)
            x = need if brk else x + need
        return out

    def wrap_toolbars(self):
        """a toolbar that doesn't fit on the row any more starts a new row (the drawing settings stacked when that
        saves a row)"""
        tbs = getattr(self, 'toolbars', None)
        if not tbs or getattr(self, 'draw_stacked', None) is None:
            return
        room = self.width()
        layouts = []
        for stacked in (False, True):
            self._stack_drawing(stacked)
            layouts.append(self._rows([tb.sizeHint().width() for tb in tbs], room))
        stacked = sum(layouts[1]) < sum(layouts[0])
        self._stack_drawing(stacked)
        for tb, brk in zip(tbs, layouts[stacked]):
            if brk != self.toolBarBreak(tb):
                if brk:
                    self.insertToolBarBreak(tb)
                else:
                    self.removeToolBarBreak(tb)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.wrap_toolbars()
        if self.settings_page is not None:
            self.settings_page.refresh_window()

    def showEvent(self, e):
        super().showEvent(e)
        if not self._shown_once:
            self._shown_once = True
            if not self._layout_restored:
                QTimer.singleShot(0, self.default_docks)

    def default_size(self):
        """1500 x 920, or less on a smaller screen"""
        scr = QApplication.primaryScreen()
        if scr is None:
            return 1500, 920
        g = scr.availableGeometry()
        return min(1500, int(g.width() * 0.96)), min(920, int(g.height() * 0.92))

    def default_docks(self):
        """the panels' default sizes, for the window's size: the Stage list, Properties / Settings, the checks"""
        w, h = self.width(), self.height()
        big = max(1.0, self.theme.scale) ** 0.5          # large text: wider panels
        left = min(340, max(200, int(w * 0.2)))
        right = min(int(400 * big), max(280, int(w * 0.27 * big)))
        self.resizeDocks([self.stage_dock, self.props_dock], [left, right], Qt.Horizontal)
        self.resizeDocks([self.bottom_dock], [min(170, max(110, int(h * 0.2)))], Qt.Vertical)

    def restore_layout(self):
        """the window's size, place and panels as they were when the editor was last closed"""
        geo, st = self.settings['geometry'], self.settings['window_state']
        ok = False
        try:
            if geo:
                self.restoreGeometry(QByteArray.fromHex(geo.encode('ascii')))
            if st:
                ok = self.restoreState(QByteArray.fromHex(st.encode('ascii')))
        except (UnicodeError, ValueError):
            ok = False
        self.wrap_toolbars()
        return ok

    def save_layout(self):
        self.settings['geometry'] = bytes(self.saveGeometry().toHex()).decode('ascii')
        self.settings['window_state'] = bytes(self.saveState().toHex()).decode('ascii')
        self.store()

    def reset_layout(self, _checked=False, store=True):
        """the default size and panels (now; saved again when you quit)"""
        self.restoreState(self._default_state)
        for d in (self.stage_dock, self.props_dock, self.settings_dock, self.bottom_dock):
            d.setFloating(False)
            d.show()
        self.props_dock.raise_()
        if not self.isMaximized() and not self.isFullScreen():
            self.resize(*self.default_size())
        self.default_docks()
        self.wrap_toolbars()
        self.settings['geometry'] = ''
        self.settings['window_state'] = ''
        if store:
            self.store()

    def show_master(self):
        """(1.9) the Master & packs tab (the bottom panel's)"""
        self.bottom_dock.show()
        self.bottom_dock.raise_()
        self.bottom.setCurrentWidget(self.master_page)
        self.master_page.setFocus()

    def show_settings(self):
        self.settings_dock.show()
        self.settings_dock.raise_()
        self.settings_page.setFocus()

    def _fill_recent(self):
        self.recent_menu.clear()
        for r in self.settings['recent'][:10]:
            a = self.recent_menu.addAction(r)
            a.triggered.connect(lambda _c=False, r=r: self.open_project_path(r))
        if not self.settings['recent']:
            self.recent_menu.addAction('(none yet)').setEnabled(False)
        self.recent_menu.addSeparator()
        self.recent_menu.addAction(self.act_clear_recent)
        self.act_clear_recent.setEnabled(bool(self.settings['recent']))

    # ------------------------------------------------------------ settings
    def store(self):
        """the settings saved (at once, like every change), and the Settings tab shows them"""
        SET.save(self.settings)
        if self.settings_page is not None:
            self.settings_page.refresh()

    def set_setting(self, key, value):
        SET.put(self.settings, key, value)
        self.store()

    def set_base_theme(self, name):
        """dark or light (under high contrast: the theme it goes back to)"""
        if self.settings['theme'] == 'contrast':
            self.set_setting('base_theme', name)
        else:
            self.set_theme(name)

    def set_outline_color(self, col):
        """(1.13) the selection's colour (Settings > Look)"""
        self.set_setting('outline_color', col)
        self.theme.outline = self.settings['outline_color']
        self.view.update()

    def set_fov(self, deg):
        self.view.cam.fov = float(deg)
        self.set_setting('fov', float(deg))
        self.view.update()

    def _snap_index(self, v):
        for i in range(self.snap_box.count()):
            if abs(float(self.snap_box.itemData(i)) - float(v)) < 1e-9:
                self.snap_box.setCurrentIndex(i)
                return
        self.snap_box.addItem('%g' % v, v)
        self.snap_box.setCurrentIndex(self.snap_box.count() - 1)

    def set_snap(self, v):
        self._snap_index(v)

    # ------------------------------------------------------------ (1.3) the grid
    GRID_SIZES = (0.25, 0.5, 1, 2, 2.5, 5, 10, 16, 20, 25, 50, 100)

    def grid_step(self):
        from .. import grid as GR
        s = self.settings
        return GR.effective_step(SET.get(s, 'snap'), SET.get(s, 'grid.size'), SET.get(s, 'grid.linked'))

    def apply_grid(self):
        """the viewport's grid, the toolbar's field and the action follow the settings"""
        s = self.settings
        self.view.grid = {'show': SET.get(s, 'grid.show'), 'step': self.grid_step(), 'major': SET.get(s, 'grid.major')}
        self.act_grid.blockSignals(True)
        self.act_grid.setChecked(SET.get(s, 'grid.show'))
        self.act_grid.blockSignals(False)
        if hasattr(self, 'grid_box'):
            self._fill_grid_box()
        self.view.update()

    def _fill_grid_box(self):
        s = self.settings
        b = self.grid_box
        b.blockSignals(True)
        b.clear()
        b.addItem('as Snap', 'linked')
        sizes = list(self.GRID_SIZES)
        own = float(SET.get(s, 'grid.size'))
        if not any(abs(own - v) < 1e-9 for v in sizes):
            sizes.append(own)
        for v in sorted(sizes):
            b.addItem('%g' % v, float(v))
        if SET.get(s, 'grid.linked'):
            b.setCurrentIndex(0)
        else:
            b.setCurrentIndex(max(0, b.findData(own)))
        b.blockSignals(False)

    def _grid_box_changed(self, _i):
        v = self.grid_box.currentData()
        if v == 'linked':
            self.set_grid(linked=True)
        else:
            self.set_grid(linked=False, size=float(v))

    def set_grid(self, show=None, size=None, linked=None, major=None):
        for k, v in (('grid.show', show), ('grid.size', size), ('grid.linked', linked), ('grid.major', major)):
            if v is not None:
                SET.put(self.settings, k, v)
        self.store()
        self.apply_grid()

    def set_setting_and_grid(self, key, value):
        self.set_setting(key, value)
        self.apply_grid()

    def frame_node(self, nid):
        """(1.3) the viewport framed on a node of the scene tree (and it selected)"""
        from .. import scene as SC
        import numpy as np
        doc = self.ed.doc
        pts = []
        for n in [nid] + doc.scene.descendants(doc, nid):
            k = SC.kind(n)
            if k == 'part' and self.view.renderer is not None:
                pm = self.view.renderer.model(SC.key(n))
                if pm is not None:
                    lo, hi = pm.bounds(int(self.view.frame))
                    if np.isfinite(lo).all():
                        pts += [lo[:2], hi[:2]]
            elif k == 'col':
                pts += [np.array(v) for v in SC.col_world(doc.lvd.collisions[SC.col_index(doc, SC.key(n))])]
            else:
                q = SC.world_point(doc, n)
                if q is not None:
                    pts.append(np.array(q))
        if not pts:
            q = SC.world_point(doc, nid)
            if q is None:
                return
            pts = [np.array(q)]
        a = np.array(pts, dtype=np.float64)
        lo, hi = a.min(0), a.max(0)
        pad = max(10.0, 0.2 * float((hi - lo).max()))
        self.view.cam.frame(np.r_[lo - pad, -20.0], np.r_[hi + pad, 20.0])
        sel = SC.sel_of(doc, nid)
        if sel is not None:
            self.ed.select(sel)
        self.view.update()

    def set_snap_vertices(self, on):
        if self.ed:
            self.ed.snap_vertices = on
        self.set_setting('snap_vertices', bool(on))

    def set_surface(self, k):
        self.kind_box.setCurrentIndex(max(0, self.kind_box.findData(k)))

    # ------------------------------------------------------------ (1.14) the stages' own code, emulated (stagesim.py)
    def track_exe(self):
        """the executable the preview tracks run: the project's cross_f.rpx, else the one under Settings > Paths"""
        p = getattr(self.project, 'exe', None) if getattr(self, 'project', None) is not None else None
        for e in (p, self.settings.get('last.exe')):
            if e and os.path.isfile(e):
                return e
        return None

    def set_emulate(self, on):
        self.set_setting('emulate', bool(on))
        if self.ed is None:
            return
        if on:
            self.start_track()
        else:
            self.ed.attach_track(None)
            self._timing_key = None
            self.refresh_timing()
            self.view.update()

    def start_track(self):
        """the open game stage's preview track: from the cache at once, or made on a worker thread with its progress
        shown (cancel keeps the parts hidden); nothing for a stage clone (the game runs its generic stage)"""
        from .. import stagesim as SS
        if self.ed is None or getattr(self.ed.doc, 'clone', None) or not self.settings.get('emulate', True):
            return
        doc = self.ed.doc
        if not doc.parts:
            return
        if not SS.available():
            self.log('the stage\'s own code isn\'t previewed: the unicorn module is missing (setup.bat installs it)')
            return
        exe = self.track_exe()
        if exe is None:
            self.log('the stage\'s own code isn\'t previewed: no cross_f.rpx (the project\'s, or Settings > Paths)')
            return
        tr = SS.cached(doc, exe)
        if tr is not None:
            self._apply_track(tr)
            return
        if os.environ.get('SM4SHEASYSTAGEEDITOR_SYNC') == '1':      # (the tests: only when asked, on their thread)
            if os.environ.get('SM4SHEASYSTAGEEDITOR_EMULATE') == '1':
                self._apply_track(SS.make(doc, exe, frames=int(os.environ.get('SM4SHEASYSTAGEEDITOR_FRAMES',
                                                                               SS.frames_for(doc)))))
            return
        self.cancel_track()
        dlg = QProgressDialog('Running %s\'s own code for its preview (once: kept in a cache)...' % doc.name, 'Cancel',
                              0, SS.frames_for(doc), self)
        dlg.setWindowTitle(APP)
        dlg.setWindowModality(Qt.NonModal)
        dlg.setMinimumDuration(0)
        dlg.setAutoClose(False)
        dlg.setAutoReset(False)
        th = QThread(self)
        wk = TrackWorker(doc, exe)
        wk.moveToThread(th)
        th.started.connect(wk.go)
        wk.progress.connect(lambda d, n: dlg.setValue(d))
        dlg.canceled.connect(lambda: setattr(wk, 'stop', True))

        def done(tr, err):
            th.quit()
            th.wait()
            dlg.close()
            self._track_task = None
            if err:
                self.log('the stage\'s code couldn\'t be previewed: %s' % err.split('\n\n')[0])
                return
            if self.ed is None or self.ed.doc is not doc:
                return
            self._apply_track(tr)
        wk.done.connect(done)
        self._track_task = (th, wk, dlg)
        th.start()

    # ------------------------------------------------------------ (1.16) the Forms panel
    def show_forms(self):
        if self.forms_dock.isFloating() is False and not self.forms_dock.isVisible():
            self.tabifyDockWidget(self.props_dock, self.forms_dock)
        self.forms_dock.show()
        self.forms_dock.raise_()
        self.forms_panel.refresh()

    def after_forms(self):
        """a form switched on / off: the playback's length, the timeline, the parts"""
        self._timing_key = None
        self.refresh_timing()
        self.forms_panel.refresh()
        self.tree.fill(self.ed, self.view.hidden_parts)
        self.view.update()

    def preview_form(self, key):
        """(1.16) key's state forced (a short run of the stage's code with its words written: stagesim pokes), shown
        from where it comes; None: back to the full cycle"""
        from .. import stagesim as SS
        if self.ed is None:
            return
        doc = self.ed.doc
        full = getattr(self, '_full_track', None)
        if key is None:
            if full is not None and full[0] is doc:
                self._apply_track(full[1])
            return
        e = next((x for x in self.ed.forms() if x.key == key), None)
        if e is None or e.force is None:
            self.log('%s can\'t be forced (no state of it is known)' % key)
            return
        tr0 = getattr(doc, 'preview_track', None)
        if tr0 is not None and not tr0.pokes:
            self._full_track = (doc, tr0)
        exe = self.track_exe()
        if exe is None or not SS.available():
            self.log('the stage\'s own code can\'t run here (no cross_f.rpx or no unicorn)')
            return
        pokes = [tuple(p) for p in e.force]
        frames = max([p[0] for p in pokes] + [0]) + 2400

        def show(tr):
            self._apply_track(tr)
            f = self.ed.form_frame(key)
            if f is not None:
                self.view.set_playing(False)
                self.view.seek(f)
            self.forms_panel.select(key)
            self.log('%s forced: %s (%d frames of its code, %d word(s) written)' % (
                key, 'from frame %d' % f if f is not None else 'it didn\'t come', tr.frames, len(pokes)))
        tr = SS.cached(doc, exe, frames=frames, pokes=pokes)
        if tr is not None or os.environ.get('SM4SHEASYSTAGEEDITOR_SYNC') == '1':
            show(tr if tr is not None else SS.make(doc, exe, frames=frames, pokes=pokes))
            return
        self._run_track_task(doc, exe, 'Forcing %s on %s (its own code, a short run)...' % (e.title, doc.name),
                             frames, show, frames=frames, pokes=pokes)

    def _run_track_task(self, doc, exe, text, total, then, **kw):
        self.cancel_track()
        dlg = QProgressDialog(text, 'Cancel', 0, total, self)
        dlg.setWindowTitle(APP)
        dlg.setWindowModality(Qt.NonModal)
        dlg.setMinimumDuration(0)
        dlg.setAutoClose(False)
        dlg.setAutoReset(False)
        th = QThread(self)
        wk = TrackWorker(doc, exe, **kw)
        wk.moveToThread(th)
        th.started.connect(wk.go)
        wk.progress.connect(lambda d, n: dlg.setValue(d))
        dlg.canceled.connect(lambda: setattr(wk, 'stop', True))

        def done(tr, err):
            th.quit()
            th.wait()
            dlg.close()
            self._track_task = None
            if err:
                self.log('the stage\'s code couldn\'t be previewed: %s' % err.split('\n\n')[0])
                return
            if self.ed is None or self.ed.doc is not doc:
                return
            then(tr)
        wk.done.connect(done)
        self._track_task = (th, wk, dlg)
        th.start()

    def bake_forms(self, ask=True):
        """(1.16) Stage > Bake the stage's code into the clone (bake.py)"""
        from .. import bake as BK
        if self.ed is None:
            return None
        doc = self.ed.doc
        if getattr(doc, 'preview_track', None) is None:
            QMessageBox.information(self, APP, 'The stage\'s own code hasn\'t run for %s (a stage clone has none: '
                                    'bake on the vanilla stage, then save it as a new stage clone).' % doc.name)
            return None
        if ask and QMessageBox.question(
                self, APP, 'Bake what %s\'s code does into its parts (keys and visibility keys, the lvd record '
                'schedule), with the forms switched off left out? One undo step; then save it as a new stage clone.'
                % doc.name) != QMessageBox.Yes:
            return None
        rep = self.run(lambda: BK.bake(self.ed))
        if rep is not None:
            self.log(BK.describe(rep))
            self.ed.attach_track(None)        # the parts now play what was baked, as the clone will
            self.log('the view now plays the baked parts as a stage clone will (the stage\'s code preview is off; '
                     'undo the bake and open the stage again to see it)')
            self.after_forms()
        return rep

    def cancel_track(self):
        t = getattr(self, '_track_task', None)
        if t:
            t[1].stop = True

    def _apply_track(self, tr):
        if tr is not None and not tr.pokes:
            self._full_track = (self.ed.doc, tr)
        freed = self.ed.attach_track(tr)
        moved = sum(1 for p in self.ed.doc.parts.values() if (getattr(p, 'stage_pose', None) or {}).get('track'))
        self.log('the stage\'s own code (emulated, %d frames%s): %d part(s) moved, hidden or copied by it, %d made '
                 'collision(s)%s' % (tr.frames, '' if tr.status == 'ok' else '; ' + tr.status, moved,
                                     len(tr.grounds), '; shown again: ' + ', '.join(freed) if freed else ''))
        self._timing_key = None
        self.refresh_timing()
        self.tree.fill(self.ed, self.view.hidden_parts)
        self.forms_panel.refresh()                           # (1.16)
        if self.ed.forms() and not self.forms_dock.isVisible():
            self.show_forms()                                # a stage with forms: its panel
            self.log('%s has %d form(s) / event(s): the Forms panel lists them (Stage > Forms and events)' % (
                self.ed.doc.name, len(self.ed.forms())))
        self.view.update()

    def set_stage_lighting(self, on):
        self.view.stage_lighting = bool(on)
        self.set_setting('stage_lighting', bool(on))
        self.view.update()

    def clear_recent(self):
        SET.clear_recent(self.settings)
        self.store()
        self._fill_recent()
        self.log('the recent projects list is cleared (the projects are where they were)')

    def apply_settings(self):
        """the window follows self.settings (after a reset)"""
        s = self.settings
        if self.theme.name != s['theme']:
            self.set_theme(s['theme'])
        self.theme.outline = s['outline_color']
        if abs(self.theme.scale - s['scale']) > 1e-9:
            self.set_scale(s['scale'])
        self.view.cam.fov = float(s['fov'])
        self.view.stage_lighting = s['stage_lighting']
        if hasattr(self, 'act_game_view'):
            from . import gameview
            gameview.set_game_view(self, s['game_view'])
        for key, a in self.show_acts.items():
            a.setChecked(SET.get(s, 'show.' + key))
        self._snap_index(s['snap'])
        self.set_surface(s['surface'])
        if self.ed:
            self.ed.snap_vertices = s['snap_vertices']
        self.playbar.loop.setChecked(s['loop'])
        self.playbar.set_speed(s['speed'], store=False)
        self._fill_recent()
        if getattr(self, 'parts_palette', None) is not None:     # (1.17)
            self.parts_palette.refresh()
        self.apply_grid()
        self.view.update()

    def reset_settings(self, group=None):
        """a group's settings (all of them when group is None) back to the defaults; projects and game files are
        not touched"""
        changed = SET.reset(self.settings, group)
        self.apply_settings()
        if group in (None, 'window'):
            self.reset_layout(store=False)
        self.store()
        what = 'every setting' if group is None else 'the %s settings' % SET.group_name(group)
        self.log('%s back to the defaults (%d changed); projects and game files are not touched' % (what,
                                                                                                   len(changed)))
        return changed

    # ------------------------------------------------------------ helpers
    def log(self, text):
        for line in str(text).splitlines() or ['']:
            self.bottom.add_log(line)
        self.statusBar().showMessage(str(text).splitlines()[-1] if str(text).strip() else '', 8000)

    def run(self, fn):
        """an edit from the window: errors are shown, not raised"""
        if self.ed is None:
            return None
        try:
            return fn()
        except Exception as e:      # noqa: BLE001
            self.log('error: %s' % e)
            QMessageBox.warning(self, APP, str(e))
            return None

    def _changed(self, what):
        if what == 'drag':
            self.view.update()
            return
        if what != 'selection':
            self.tree.fill(self.ed, self.view.hidden_parts)
            self.refresh_timing()
            if getattr(self, 'builder_panel', None) is not None:  # (1.15)
                self.builder_panel.refresh()
            if getattr(self, 'forms_panel', None) is not None:    # (1.16) after the signal that changed it
                QTimer.singleShot(0, self.forms_panel.refresh)
            if getattr(self, 'logic_tab', None) is not None:     # (1.11)
                self.logic_tab.refresh()
            self.check_timer.start(400)
            self.update_title()
        self.refresh_selection()

    def refresh_timing(self):
        """the timeline's elements (again when the parts changed: (1.5) their keys too)"""
        import zlib
        from .. import timing
        doc = self.ed.doc
        key = tuple((n, len(p.files.get('model.mta', b'')), tuple(sorted((k, len(v), zlib.crc32(v))
                                                                         for k, v in p.anims.items())), p.keyed)
                    for n, p in doc.parts.items())
        tr = getattr(doc, 'preview_track', None)          # (1.16) the track and the forms switched off
        key += ((id(tr), tr.length if tr is not None else 0, tuple(tr.skip) if tr is not None else ()),)
        if key == getattr(self, '_timing_key', None):
            return
        self._timing_key = key
        els = timing.elements(doc, self.view.lights)
        self.timeline.set_elements(els)
        self.playbar.set_length(timing.length(els))

    def refresh_selection(self):
        if self.ed is None:
            return
        self.tree.show_selection(self.ed.sel)
        self.props.show_sel()
        self.act_undo.setText('&Undo %s' % (self.ed.undo_label() or ''))
        self.act_redo.setText('&Redo %s' % (self.ed.redo_label() or ''))
        self.act_undo.setIconText('Undo')
        self.act_redo.setIconText('Redo')
        self.act_undo.setToolTip('Undo %s  (Ctrl+Z)' % (self.ed.undo_label() or ''))
        self.act_redo.setToolTip('Redo %s  (Ctrl+Y)' % (self.ed.redo_label() or ''))
        self.act_undo.setEnabled(bool(self.ed.undo_stack))
        self.act_redo.setEnabled(bool(self.ed.redo_stack))
        self.keys.refresh()
        self.view.update()

    def update_title(self):
        if self.ed is None or self.ed.doc is None:
            self.setWindowTitle(APP)
            return
        d = self.ed.doc
        what = 'clone %s' % d.clone if getattr(d, 'clone', None) else 'vanilla %s (base of a new clone)' % d.name
        self.setWindowTitle('%s%s - %s (%s) - %s' % ('* ' if self.ed.dirty else '', what, d.form,
                                                     os.path.basename(self.project.out) if self.project else '', APP))

    def default_kind(self):
        return self.kind_box.currentData() or 0

    def move_collision_too(self):
        return self.props.with_col.isChecked()

    def _snap_changed(self, _i):
        v = self.snap_box.currentData()
        if self.ed:
            self.ed.snap = v
        self.set_setting('snap', v)
        if hasattr(self, 'act_grid'):
            self.apply_grid()

    def snap_settings(self):
        v, ok = QInputDialog.getDouble(self, 'Snapping', 'Grid size (0 = off):', self.ed.snap if self.ed else 1.0, 0,
                                       100, 3)
        if ok:
            i = self.snap_box.findData(v)
            if i < 0:
                self.snap_box.addItem('%g' % v, v)
                i = self.snap_box.count() - 1
            self.snap_box.setCurrentIndex(i)
        if ok:
            r = QMessageBox.question(self, 'Snapping', 'Snap points to other points nearby?')
            self.set_snap_vertices(r == QMessageBox.Yes)

    def _show(self, key, on):
        self.view.show[key] = on
        self.view.update()
        if SET.get(self.settings, 'show.' + key) != on:
            self.set_setting('show.' + key, on)

    def fill_groups(self):
        """(1.10) View > Hide by group: Show all, then a check per group the stage has (ticked: hidden)"""
        from .. import groups as GRP
        m = self.groups_menu
        m.clear()
        a = m.addAction('Show all')
        a.setToolTip('Every group shown again')
        a.triggered.connect(lambda: self.hide_group(None, False))
        m.addSeparator()
        if self.ed is None or self.ed.doc is None:
            a.setEnabled(False)
            return
        h = GRP.hidden(self.ed.doc)
        for key, title in GRP.present(self.ed.doc):
            b = m.addAction(title)
            b.setCheckable(True)
            b.setChecked(key in h)
            b.setData(key)
            b.toggled.connect(lambda on, k=key: self.hide_group(k, on))

    def fill_layouts(self):
        """(1.11) View > Layout: the stage's collision files, its courses (course pieces), Smashville's guest sets"""
        from .. import layouts as LY
        from .. import placement as PL
        m = self.layout_menu
        m.clear()
        if self.ed is None:
            m.addAction('(no stage open)').setEnabled(False)
            return
        doc = self.ed.doc
        files = LY.lvd_files(doc)
        sec = m.addSection('Collision file') if len(files) > 1 else None
        if len(files) > 1:
            for rel in files:
                a = m.addAction(rel.split('/')[-1])
                a.setCheckable(True)
                a.setChecked(rel == doc.lvd_rel)
                a.triggered.connect(lambda _c=False, r=rel: self.run(lambda: self.ed.set_layout_file(r)))
        if getattr(doc, 'sets', None):                       # (1.13) a stage made of sets (other/StageEdit)
            m.addSection('Set (its models; common is shared)')
            for st in doc.sets:
                a = m.addAction(st)
                a.setCheckable(True)
                a.setChecked(st == getattr(doc, 'set_shown', None))
                a.triggered.connect(lambda _c=False, st=st: (self.run(lambda: self.ed.set_stage_set(st)),
                                                              self.tree.fill(self.ed), self.view.update()))
        cs = LY.courses(doc)
        if cs:
            m.addSection('Course (its pieces; the game picks one a match)')
            cur = LY.course(doc)
            for c in cs:
                a = m.addAction(c)
                a.setCheckable(True)
                a.setChecked(c == cur)
                a.triggered.connect(lambda _c=False, c=c: self.run(lambda: self.ed.set_course(c)))
        v = PL.village(doc)
        if v is not None:
            sm = m.addMenu('Smashville\'s guests: set %d of %d' % (PL.village_set(doc) + 1, len(v['sets'])))
            for k, guests in enumerate(v['sets']):
                names = [v['guests'][g][1].replace('dys_GUEST_', '').replace('_set', '') for g in guests
                         if 0 <= g < len(v['guests'])]
                a = sm.addAction('Set %d: %s' % (k + 1, ', '.join(names[:4]) + (' ...' if len(names) > 4 else '')))
                a.setCheckable(True)
                a.setChecked(k == PL.village_set(doc))
                a.triggered.connect(lambda _c=False, k=k: self.run(lambda: self.ed.set_village_set(k)))
        from .. import variants as VR                         # (1.12) states / variants: one of each shown
        try:
            skip = set(VR.helpers(doc)) | set(VR.overlays(doc)) | set(VR.at_origin(doc))
            gs = VR.groups(doc, skip)
        except Exception:           # noqa: BLE001
            gs = []
        if gs:
            sm = m.addMenu('States (%d groups: one of each shown)' % len(gs))
            ch = VR.chosen(doc)
            for title, g in gs:
                gm = sm.addMenu(title[:60])
                cur = ch.get(title, g[0]) if ch.get(title) in g else g[0]
                for n in g:
                    a = gm.addAction(n)
                    a.setCheckable(True)
                    a.setChecked(n == cur)
                    a.triggered.connect(lambda _c=False, t=title, n=n: self.run(lambda: self.ed.set_state(t, n)))
        if sec is None and not cs and v is None and not gs:
            m.addAction('(one layout: %s)' % (doc.lvd_rel or '').split('/')[-1]).setEnabled(False)

    def hide_group(self, key, on):
        """(1.10) a group hidden / shown (None: Show all); kept with the stage's scene tree (saved with the project)"""
        from .. import groups as GRP
        if self.ed is None or self.ed.doc is None:
            return
        if key is None:
            GRP.show_all(self.ed.doc)
        else:
            GRP.set_hidden(self.ed.doc, key, on)
        self.ed.dirty = True
        self.view.hover = None
        self.view.update()

    def _visibility(self, name, on):
        if on:
            self.view.hidden_parts.discard(name)
        else:
            self.view.hidden_parts.add(name)
        self.view.update()

    def _tree_select(self, sel):
        if self.ed:
            self.ed.select(sel)

    def _goto(self, ref):
        if ref and self.ed:
            if ref[0] in ('vertex', 'line', 'collision', 'part', 'spawn', 'respawn', 'camera', 'blast'):
                self.ed.select(tuple(ref))
            elif ref[0] == 'logic':                      # (1.11) a rule: the Logic tab, the rule selected
                self.show_logic()
                self.logic_tab.rules.setCurrentRow(int(ref[1]))

    def show_logic(self):
        """(1.11) the Logic tab"""
        self.bottom_dock.show()
        self.bottom_dock.raise_()
        self.bottom.setCurrentWidget(self.logic_scroll)
        self.logic_tab.refresh()

    def _sel_line(self, fn):
        if self.ed and self.ed.sel and self.ed.sel[0] == 'line':
            ci, li = self.ed.sel[1], self.ed.sel[2]
            self.run(lambda: fn(ci, li))

    def set_mode(self, mode, kind=None):
        if mode != 'place' and self.view.ghost is not None:         # (1.17) placing stops
            self._drop_ghost()
        self.view.mode = mode
        if kind:
            self.view.draw_kind = kind
        self.view.draw_pts = []
        if mode != 'builder' and getattr(self, 'builder_panel', None) is not None and \
                self.builder_panel.tool != 'select':                # (1.15) another mode: the builder's tool down
            self.builder_panel.tool = 'select'
            self.builder_panel.tool_btn['select'].setChecked(True)
        if mode == 'builder':
            for a in (self.act_mode_select, self.act_mode_draw, self.act_mode_drop, self.act_mode_move,
                      self.act_mode_models):
                a.setChecked(False)
        else:
            {'select': self.act_mode_select, 'move': self.act_mode_move, 'models': self.act_mode_models,
             'place': self.act_mode_select}.get(
                mode, self.act_mode_drop if kind == 'drop' else self.act_mode_draw).setChecked(True)
        self.view.setFocus()
        self.view.update()

    def toggle_view(self):
        self.view.cam.side = not self.view.cam.side
        self.act_view3d.setChecked(self.view.cam.side)
        self.view.frame_all()

    def set_scale(self, s):
        s = round(max(0.75, min(2.5, s)), 4)
        self.theme.scale = s
        self.settings['scale'] = s
        self.theme.apply()
        self._tb_size()
        self.view.update()
        self.store()

    def set_theme(self, name):
        self.theme = Theme(name, self.theme.scale)
        self.theme.outline = self.settings['outline_color']
        self.theme.apply()
        if name != 'contrast':
            self.settings['base_theme'] = name
        self.settings['theme'] = name
        self.act_contrast.setChecked(name == 'contrast')
        self.act_light.setChecked(self.settings['base_theme'] == 'light')
        for a in self.findChildren(QAction):
            if a.data():
                a.setIcon(I.icon(a.data(), self.theme.c['text']))
        self.view.update()
        self.store()

    # ------------------------------------------------------------ project and stage
    def remember(self, out):
        r = [out] + [x for x in self.settings['recent'] if x != out]
        self.settings['recent'] = r[:10]
        self.store()
        self._fill_recent()

    def open_project(self):
        dlg = D.ProjectDialog(self, self.settings['recent'], self.settings['last'])
        if dlg.exec() != QDialog.Accepted:
            return
        out, data, exe = dlg.values()
        self.open_project_path(out, data, exe, pick=True)

    def open_project_path(self, out, data=None, exe=None, pick=True):
        if not out:
            return
        try:
            if not os.path.exists(os.path.join(out, 'sm4shclonetool_project.json')):
                if not data:
                    raise PJ.ProjectError('a new project needs the game\'s data folder')
                p = PJ.new_project(out, data, exe)
            else:
                p = PJ.Project(out, data, exe, log=self.log)
                if data or exe:
                    p.data, p.exe = data or p.data, exe or p.exe
            if not p.data or not os.path.isdir(p.data):
                raise PJ.ProjectError('the project\'s data folder %s is not there' % p.data)
        except Exception as e:      # noqa: BLE001
            QMessageBox.warning(self, APP, str(e))
            return
        p.log = self.log
        self.project = p
        self.settings['last'] = {'out': p.out, 'data': p.data, 'exe': p.exe}
        self.remember(p.out)
        self.log('project %s: %d stage clone(s); data %s; executable %s' % (p.out, len(p.clones()), p.data,
                                                                         p.exe or '(none: data files only)'))
        self.update_title()
        if pick:
            self.open_stage()

    def open_stage(self):
        if self.project is None:
            self.open_project()
            return
        if not self.confirm_discard():
            return
        dlg = D.StagePicker(self, self.project)
        self.last_picker = dlg
        if dlg.exec() != QDialog.Accepted or not dlg.choice():
            return
        kind, name = dlg.choice()
        if kind == 'template':                              # (1.17) the picker's "Start from a template"
            self.new_from_template(name, confirm=False)
            return
        self.load_stage(kind, name, dlg.form())

    def new_from_template(self, key=None, confirm=True):
        """(1.12) File > New from template: a recipe (templates.TEMPLATES) applied to its base stage, opened from the
        project's data folder (the user's own files); then Save as new stage clone"""
        from .. import templates as TP
        if self.project is None:
            self.open_project()
            return
        if confirm and not self.confirm_discard():
            return
        if not isinstance(key, str):
            dlg = D.TemplateDialog(self, self.project)
            if dlg.exec() != QDialog.Accepted or dlg.choice() is None:
                return
            key = dlg.choice()
        t = next(x for x in TP.TEMPLATES if x['key'] == key)
        try:
            doc = self.project.open_vanilla(t['base'], t['form'])
        except Exception as e:      # noqa: BLE001
            QMessageBox.warning(self, APP, 'The template is built on %s, which isn\'t in the project\'s data folder: %s'
                                % (t['base'], e))
            return
        kalos = None
        if self.project.data:
            kp = os.path.join(self.project.data, 'stage', 'melee', 'Kalos', 'param', 'Kalos_stdat.bin')
            if os.path.exists(kp):
                kalos = open(kp, 'rb').read()
        self.set_doc(doc)
        self.run(lambda: TP.apply(self.ed, key, kalos, self.log))
        self.tree.fill(self.ed, self.view.hidden_parts)
        from .. import lighting
        self.view.lights = lighting.Lights(self.ed.doc.files)
        self.refresh_timing()
        self.run_checks()
        self.logic_tab.refresh()
        self.update_title()
        self.log('the template %s is applied to %s: save it as a new stage clone (Ctrl+Shift+S)' % (t['title'], t['base']))

    def load_stage(self, kind, name, form='melee'):
        try:
            doc = self.project.open_clone(name, form) if kind == 'clone' else self.project.open_vanilla(name, form)
        except Exception as e:      # noqa: BLE001
            QMessageBox.warning(self, APP, str(e))
            return
        self.set_doc(doc)
        if not doc.parts:                                   # (1.12) a folder with no models (param only, or empty)
            self.log('%s holds no models%s: the game reads its stage from elsewhere (an unused or a parameters-only '
                     'folder)' % (name, ' (only %s)' % ', '.join(sorted({r.split('/')[0] for r in doc.files}))
                                  if doc.files else ''))
        self.log('opened %s %s (%s): %d parts, %d collisions%s' % (
            'clone' if kind == 'clone' else 'vanilla stage', name, form, len(doc.parts), len(doc.lvd.collisions),
            '' if kind == 'clone' else ' (save it as a new stage clone: Ctrl+Shift+S)'))

    def set_doc(self, doc):
        from .. import groups as GRP
        GRP.DEFAULTS_ON = bool(self.settings['hide_points'])      # (1.12) spawns and points hidden on a new stage
        self.ed = E.Editor(doc, log=self.log)
        self.ed.builder_data = self.project.data if getattr(self, 'project', None) is not None else ''   # (1.15)
        self.ed.snap = self.snap_box.currentData() or 0
        self.ed.snap_vertices = self.settings['snap_vertices']
        if self.settings['start_side']:
            self.view.cam.side = True
            self.act_view3d.setChecked(True)
        self.ed.listeners.append(self._changed)
        if self.view.ghost is not None:                     # (1.17) placing stops; every layer shown again
            self._drop_ghost()
            self.view.mode = 'select'
        self.view.layer_filter = None
        self.view.hidden_parts = set()
        self.view.frame = 0
        if self.view.renderer:
            self.view.makeCurrent()
            self.view.renderer.release()
            self.view.doneCurrent()
        self.tree.fill(self.ed, self.view.hidden_parts)
        if getattr(self, 'builder_panel', None) is not None:      # (1.15)
            self.builder_panel.refresh()
        from .. import lighting
        self.view.lights = lighting.Lights(doc.files)
        self.view.frame = 0.0
        self._timing_key = None
        self.refresh_timing()
        self.log('lighting: %s' % self.view.lights.describe())
        from . import gameview
        self.log(gameview.effects_line(doc))
        self.view.frame_all()
        self.fill_layer_box()
        self.refresh_selection()
        self.run_checks()
        self.logic_tab.refresh()
        self.update_title()
        self.start_track()                                  # (1.14) the stage's own code, emulated

    def confirm_discard(self):
        if self.ed is None or not self.ed.dirty:
            return True
        r = QMessageBox.question(self, APP, 'The stage has unsaved changes. Discard them?',
                                 QMessageBox.Discard | QMessageBox.Cancel)
        return r == QMessageBox.Discard

    def closeEvent(self, e):
        if self.confirm_discard():
            self.save_layout()
            e.accept()
        else:
            e.ignore()

    def _blocking_errors(self):
        errs = [i for i in self.ed.checks() if i.severity == 'error']
        if not errs:
            return True
        r = QMessageBox.question(self, APP, 'The checks found %d error(s), e.g.:\n\n%s\n\nSave anyway?' % (
            len(errs), '\n'.join('- ' + i.text for i in errs[:5])), QMessageBox.Save | QMessageBox.Cancel)
        return r == QMessageBox.Save

    def save(self):
        if self.ed is None or self.project is None:
            return
        if not getattr(self.ed.doc, 'clone', None):
            self.save_as_clone()
            return
        if not self._blocking_errors():
            return
        try:
            self.project.save(self.ed.doc)
        except Exception as e:      # noqa: BLE001
            self.log('save failed: %s (the project folder is as it was)' % e)
            QMessageBox.warning(self, APP, 'Not saved: %s\n\nThe project folder is as it was.' % e)
            return
        self.ed.dirty = False
        self.update_title()
        self.tree.fill(self.ed, self.view.hidden_parts)

    def save_as_clone(self):
        if self.ed is None or self.project is None:
            return
        if not self._blocking_errors():
            return
        base = getattr(self.ed.doc, 'clone', None) or self.ed.doc.name
        dlg = D.NewCloneDialog(self, base, bool(self.project.exe))
        if dlg.exec() != QDialog.Accepted:
            return
        name, title, page, series, exe = dlg.values()
        doc = self.ed.doc

        def work(log):
            self.project.log = log
            return self.project.save_as_clone(doc, name, title, page, series, exe)
        self.background_task('Making stage clone %s' % name, work, lambda r: self._saved_clone(name))

    def _saved_clone(self, name):
        self.ed.dirty = False
        self.update_title()
        self.log('the stage is now the clone %s: Save (Ctrl+S) keeps saving into it' % name)

    def build(self):
        if self.ed is None or self.project is None:
            return
        doc = self.ed.doc
        if not getattr(doc, 'clone', None):
            QMessageBox.information(self, APP, 'This is a vanilla stage: save it as a new stage clone first '
                                               '(Ctrl+Shift+S); that builds it too.')
            return
        if not self._blocking_errors():
            return

        def work(log):
            self.project.log = log
            return self.project.build(doc)
        self.background_task('Building the project', work, lambda r: self._built(r))

    def _built(self, summary):
        self.ed.dirty = False
        self.update_title()
        checks = (summary or {}).get('checks', [])
        self.log('build done%s' % (': ' + '; '.join(checks[:3]) if checks else ''))
        QMessageBox.information(self, APP, 'Built. The package is in %s\n(INSTALL_TO_data and the executable '
                                           'outputs: see its README.txt)' % self.project.out)

    def background_task(self, title, work, then, sync=None):
        """runs work(log) in a thread with a progress window; then(result) after"""
        if sync is None:
            sync = os.environ.get('SM4SHEASYSTAGEEDITOR_SYNC') == '1'
        self.log('--- %s' % title)
        if sync:
            try:
                r = work(self.log)
            except Exception as e:      # noqa: BLE001
                self.log('failed: %s' % e)
                QMessageBox.warning(self, APP, '%s failed: %s\n\nThe project folder is as it was.' % (title, e))
                return
            then(r)
            return
        dlg = QProgressDialog(title + '...', None, 0, 0, self)
        dlg.setWindowTitle(APP)
        dlg.setWindowModality(Qt.WindowModal)
        dlg.setMinimumDuration(0)
        dlg.show()
        th = QThread(self)
        wk = Worker(work)
        wk.moveToThread(th)
        th.started.connect(wk.go)
        wk.line.connect(self.log)

        def done(r, err):
            th.quit()
            th.wait()
            dlg.close()
            self._task = None
            if err:
                self.log('failed: %s' % err)
                QMessageBox.warning(self, APP, '%s failed: %s\n\nThe project folder is as it was.'
                                    % (title, err.split('\n\n')[0]))
                return
            then(r)
        wk.done.connect(done)
        self._task = (th, wk, dlg)
        th.start()

    # ------------------------------------------------------------ edits
    def undo(self):
        if self.ed:
            self.ed.undo()

    def redo(self):
        if self.ed:
            self.ed.redo()

    def deselect(self):
        if self.view.mode == 'draw' and self.view.draw_pts:
            self.view.cancel_draw()
            return
        if self.ed:
            self.ed.select(None)

    def delete_selection(self):
        if self.ed is None or self.ed.sel is None:
            return
        s = self.ed.sel
        k = s[0]
        if k == 'builder':                                   # (1.15) a Stage Builder item and what it made
            self.run(lambda: self.ed.builder_delete(s[1]))
            return
        if k == 'part':
            if QMessageBox.question(self, APP, 'Delete the part %s?' % s[1]) != QMessageBox.Yes:
                return
            att = self.ed.attached_nodes(s[1])                  # (1.13) what is attached to it: asked
            both = bool(att) and QMessageBox.question(
                self, APP, '%d object(s) are attached to %s (%s). Delete them too? (No: they stay where they are)' % (
                    len(att), s[1], ', '.join(self.ed.doc.scene.label(self.ed.doc, n) for n in att[:4]) +
                    (' ...' if len(att) > 4 else ''))) == QMessageBox.Yes
            self.run(lambda: self.ed.delete_part(s[1], with_attached=both))
        elif k == 'vertex':
            self.run(lambda: self.ed.delete_vertex(s[1], s[2]))
        elif k == 'line':
            self.run(lambda: self.ed.delete_line(s[1], s[2]))
        elif k == 'collision':
            self.run(lambda: self.ed.delete_collision(s[1]))
        elif k in ('spawn', 'respawn'):
            self.run(lambda: self.ed.delete_point(k, s[1]))
        elif k in SC.GIMMICK_KINDS:                          # (1.6)
            self.run(lambda: self.ed.delete_gimmick(k, s[1]))
        elif k == 'group':
            self.run(lambda: self.ed.delete_group('group:' + s[1]))

    def add_point(self, kind):
        if self.ed is None:
            return
        t = self.view.cam.target
        self.run(lambda: self.ed.add_point(kind, round(float(t[0])), round(float(t[1]))))

    def add_item_line(self):
        if self.ed is None:
            return
        t = self.view.cam.target
        self.run(lambda: self.ed.add_item_line([(float(t[0]) - 40, float(t[1]) + 40), (float(t[0]) + 40,
                                                                                         float(t[1]) + 40)]))

    def add_gimmick(self, what):
        """(1.6) a gimmick element at the view's middle. (1.14) a ladder, spring or water: its look first (presets.py:
        "No model (gimmick only)" or a stage's model fitted to it); (1.17) then it follows the mouse until a click
        places it (and goes into the Parts palette)"""
        if self.ed is None:
            return
        t = self.view.cam.target
        x, y = round(float(t[0])), round(float(t[1]))
        if what in ('ladder', 'spring', 'water'):
            w, h = GM.HAZARD_SIZES[what]
            b = y if what == 'ladder' else y - h / 2.0
            key = self.choose_look(what, (x - w / 2.0, x + w / 2.0, b, b + h))
            if key is None:
                return
            from .. import presets as PS                   # (1.17) then it follows the mouse until a click
            data = getattr(self.project, 'data', None)
            if not any(PS.available(data, q) for q in PS.of(what)):     # no look to choose (no data folder):
                self.run(lambda: self.ed.add_gimmick_preset(what, x, y, key, data))   # at the view's middle, as before
                return None
            p = PS.BY_KEY.get(key)
            return self.start_placement({'kind': 'look', 'what': what, 'preset': key,
                                         'look_title': p.title if p is not None else PS.NONE_TITLE})
        self.run(lambda: self.ed.add_gimmick(what, x, y))

    def add_enemy(self, name):
        """(1.14) Stage > Add gimmick > Enemies: a spawn at the view's middle"""
        if self.ed is None:
            return
        t = self.view.cam.target
        self.run(lambda: self.ed.add_enemy(name, round(float(t[0])), round(float(t[1]))))

    def choose_look(self, what, rect):
        """(1.14) the gimmick's look (GimmickPresetDialog): a preset key, 'none', or None (cancelled)"""
        from .. import presets as PS
        data = getattr(self.project, 'data', None)
        if not any(PS.available(data, p) for p in PS.of(what)):
            return PS.NONE
        dlg = D.GimmickPresetDialog(self, what, rect, data)
        self._look_dialog = dlg
        if os.environ.get('SM4SHEASYSTAGEEDITOR_LOOK'):          # (the GUI test) its choice, the dialog left open
            want = os.environ['SM4SHEASYSTAGEEDITOR_LOOK']
            for i in range(dlg.list.count()):
                if dlg.list.item(i).data(Qt.UserRole) == want:
                    dlg.list.setCurrentRow(i)
            dlg.show()
            QApplication.processEvents()
            return dlg.choice()
        if dlg.exec() != QDialog.Accepted:
            return None
        return dlg.choice()

    def add_hazard(self, what):
        """(1.8) Stage > Add gimmick > Hazards: on the selection (a line, a collision, a part, a damage shape) or at the
        view's middle"""
        if self.ed is None:
            return
        sel = self.ed.sel
        t = self.view.cam.target
        x, y = round(float(t[0])), round(float(t[1]))
        if what == 'wind':
            self.run(lambda: self.ed.add_wind(x, y))
        elif what == 'conveyor':
            if not (sel and sel[0] == 'line'):
                QMessageBox.information(self, APP, 'Select a floor line first.')
                return
            pts = SC.col_world(self.ed.col(sel[1]))                 # (1.14) its look first
            a, b = pts[sel[2]], pts[(sel[2] + 1) % len(pts)]
            key = self.choose_look('conveyor', (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]) - 2.0,
                                                max(a[1], b[1]) + 12.0))
            if key is None:
                return
            data = getattr(self.project, 'data', None)
            self.run(lambda: self.ed.add_gimmick_preset('conveyor', preset=key, data=data, line=(sel[1], sel[2])))
        elif what in ('breaking', 'falling'):
            if sel and sel[0] in ('line', 'collision', 'vertex'):
                target = ('col', sel[1])
            elif sel and sel[0] == 'part':
                target = ('part', sel[1])
            else:
                QMessageBox.information(self, APP, 'Select a collision (or one of its lines) or a model part with its '
                                                   'bound collision first.')
                return
            self.run(lambda: self.ed.make_platform(what, target))
        elif what == 'barrel':
            if self.project is None:
                return
            try:
                src = self.project.open_vanilla('64Jungle')
            except Exception as e:
                QMessageBox.warning(self, APP, 'Kongo Jungle 64 (64Jungle) is not in the project\'s data: %s' % e)
                return
            self.run(lambda: self.ed.add_barrel(src, x, y))
        elif what == 'tornado':                                  # (1.10)
            if self.project is None:
                return
            try:
                src = self.project.open_vanilla(GM.TORNADO_STAGE)
            except Exception as e:
                QMessageBox.warning(self, APP, 'Hyrule Castle 64 (%s) is not in the project\'s data: %s'
                                    % (GM.TORNADO_STAGE, e))
                return
            self.run(lambda: self.ed.add_tornado(src, x, y))
        elif what == 'tornado_path':
            self.run(lambda: self.ed.add_tornado_segment(x, y))
        elif what == 'damage':
            if not (sel and sel[0] == 'dmg'):
                QMessageBox.information(self, APP, 'Select a damage shape first.')
                return
            self.run(lambda: self.ed.make_damage_hazard(sel[1]))

    def add_trigger(self, what):
        """(1.9) Stage > Add gimmick > Animation triggers: an area at the view's middle, or the selection a platform"""
        if self.ed is None:
            return
        sel = self.ed.sel
        t = self.view.cam.target
        if what == 'area':
            self.run(lambda: self.ed.add_trigger_area(round(float(t[0])), round(float(t[1]))))
            return
        if sel and sel[0] in ('line', 'collision', 'vertex'):
            target = ('col', sel[1])
        elif sel and sel[0] == 'part':
            target = ('part', sel[1])
        else:
            QMessageBox.information(self, APP, 'Select a collision (or one of its lines) or a model part with its bound '
                                               'collision first.')
            return
        self.run(lambda: self.ed.make_platform('trigger', target))

    def show_builder(self):
        """(1.15) the Stage Builder palette"""
        self.builder_dock.show()
        self.builder_dock.raise_()
        self.builder_panel.refresh()
        need = self.builder_panel.minimumSizeHint().width() + self.builder_scroll.verticalScrollBar().sizeHint().width() + 8
        if self.builder_dock.width() < need:                 # the palette's room (Properties above it gets it too)
            self.resizeDocks([self.builder_dock], [need], Qt.Horizontal)
        self.resizeDocks([self.builder_dock], [int(self.height() * 0.5)], Qt.Vertical)

    def damage_floors(self):
        """(1.7) Stage > Damage floors: each type's attack (one undo step a type changed)"""
        if self.ed is None:
            return
        dlg = D.DamageFloorsDialog(self, self.ed)
        self.last_dialog = dlg
        if dlg.exec() != QDialog.Accepted:
            return
        for typ, vals in sorted(dlg.values().items()):
            if vals != self.ed.damage_floor(typ):
                self.run(lambda t=typ, v=vals: self.ed.set_damage_floor(t, v))

    def add_final_smash_points(self):
        if self.ed is None:
            return
        self.run(lambda: self.ed.add_final_smash_points())

    def place_first(self, what, then):
        """(1.11) a click in the view picks where the next thing goes (snapped to the grid when snapping is on), then
        then((x, y)) opens its picker"""
        if self.ed is None:
            return
        self.set_mode('place')
        self.view.place_what = what
        self.view.place_then = then
        self.log('click in the view where %s go (Esc: cancel)' % what)
        self.view.update()

    def import_model(self, path=None, at=None):
        """(1.17) the import dialog, then the model follows the mouse until a click places it (again for more; it
        goes into the Parts palette). at (x, y) given (scripts, 1.11 - 1.16's way): imported there at once"""
        if self.ed is None:
            return
        if at is None or isinstance(at, bool):
            return self.import_to_place(path if isinstance(path, str) else None)
        dlg = D.ImportDialog(self, self.ed.doc, path if isinstance(path, str) else None)
        if at is not None:
            dlg.tx.setValue(0.0)                # (1.12) the model's middle goes to the spot (import_model's at)
            dlg.ty.setValue(0.0)
        if dlg.exec() != QDialog.Accepted or dlg.scene is None:
            return
        opts = dlg.options()
        spot = (at[0] + opts.translate[0], at[1] + opts.translate[1]) if at is not None else None
        if spot is not None:
            opts.translate = (0.0, 0.0, opts.translate[2])
        name = self.run(lambda: self.ed.import_model(dlg.scene, opts, at=spot, rig=dlg.rig if opts.animate else None))
        if name and dlg.make_col.isChecked():
            self.run(lambda: self.ed.collision_from_part(name))
        if name:
            self.after_import(name)

    def import_to_place(self, path=None):
        """(1.17) Import model: its file and options, then placing it with the mouse"""
        from .. import placing as PL
        dlg = D.ImportDialog(self, self.ed.doc, path)
        dlg.tx.setValue(0.0)                    # the model's middle goes where you click
        dlg.ty.setValue(0.0)
        self.last_import_dialog = dlg
        if dlg.exec() != QDialog.Accepted or dlg.scene is None:
            return None
        opts = dlg.options()
        opts.translate = (0.0, 0.0, opts.translate[2])
        rig = dlg.rig if opts.animate else None
        entry = {'kind': 'import', 'path': os.path.abspath(dlg.path.text()), 'options': PL.options_json(opts),
                 'collision': bool(dlg.make_col.isChecked())}
        self._scenes[entry['path']] = dlg.scene
        try:
            g = PL.import_ghost(entry, self.ed.doc, dlg.scene, opts, rig, self.log)
        except Exception as e:      # noqa: BLE001
            QMessageBox.warning(self, APP, 'Can\'t import it: %s' % e)
            return None
        r = self._ghost_ratio(g)                # (1.12) a model far from the stage's size: fit it first?
        self.last_size_ratio = r
        if r is not None and not 0.05 <= r <= 20.0:
            msg = ('%s is %s the stage (%.3g x its size): its units may be another scale (centimetres, inches). Fit '
                   'it to the stage (80 %% of its width)?' % (PL.title(entry), 'much smaller than' if r < 1 else
                                                             'much larger than', r))
            self.log(msg)
            if QMessageBox.question(self, APP, msg, QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes) == \
                    QMessageBox.Yes:
                opts.scale = float(opts.scale) * 0.8 / r
                entry['options'] = PL.options_json(opts)
                g = PL.import_ghost(entry, self.ed.doc, dlg.scene, opts, rig, self.log)
        return self.start_placement(entry, {'scene': dlg.scene, 'opts': opts, 'rig': rig, 'ghost': g})

    def _ghost_ratio(self, g):
        import numpy as np
        lo, hi = g.bounds_at(g.centre)
        if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
            return None
        w = float(max(hi[0] - lo[0], hi[1] - lo[1]))
        sw = max(self.ed.stage_size()) or 1.0
        return w / sw if w > 0 else None

    def after_import(self, name, ask=True):
        """(1.12) the new part framed (it is always seen, whatever its size), and a warning with "Fit to stage" when
        its size is far from the stage's (a model in centimetres, or scaled 100 x)"""
        self.frame_part(name)
        r = self.ed.size_ratio(name)
        self.last_size_ratio = r
        if r is None or 0.05 <= r <= 20.0:
            return
        msg = ('%s is %s the stage (%.3g x its size): its units may be another scale (centimetres, inches). Fit it to '
               'the stage (80 %% of its width)?' % (name, 'much smaller than' if r < 1 else 'much larger than', r))
        self.log(msg)
        if not ask:
            return
        b = QMessageBox.question(self, APP, msg, QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
        if b == QMessageBox.Yes:
            self.run(lambda: self.ed.fit_to_stage(name))
            self.frame_part(name)

    # ------------------------------------------------------------ (1.13) attach to a model, the view's menu
    def attach_selection(self, part=None):
        """the selected collisions / points / shapes attached to a model (a picker when part is None)"""
        if self.ed is None or self.ed.doc is None:
            return
        nodes = [n for n in self.ed.selected_nodes() if SC.kind(n) not in ('part', 'group')]
        if not nodes:
            self.log('select a collision, a point or a shape, then Attach to model')
            return
        doc = self.ed.doc
        if part is None:
            from PySide6.QtWidgets import QInputDialog
            names = [n for n in doc.parts if not doc.scene.hidden('part:' + n)]
            sel_parts = [SC.key(n) for n in self.ed.selected_nodes() if SC.kind(n) == 'part']
            cur = names.index(sel_parts[0]) if sel_parts and sel_parts[0] in names else 0
            part, ok = QInputDialog.getItem(self, 'Attach to model', 'The model %d object(s) move with:'
                                            % len(nodes), names, cur, False)
            if not ok or not part:
                return
        got = self.run(lambda: self.ed.attach(nodes, part))
        if got is None:
            return
        self.log('attached %d object(s) to %s: %s' % (
            len(nodes), part, 'bound to its bone (a collision follows it in game: Sm4shCloneTool 2.5\'s stage motion)'
            if got else 'they move with it in the editor and are written where they are (an editor-time link; '
            'animate the model with keys to make a collision follow it in game)'))

    def detach_selection(self):
        if self.ed is None or self.ed.doc is None:
            return
        nodes = [n for n in self.ed.selected_nodes() if self.ed.doc.scene.parent(n) is not None]
        if not nodes:
            self.log('nothing selected is attached to a model')
            return
        self.run(lambda: self.ed.detach(nodes))

    def show_code_parts(self, on):
        if self.ed is None or self.ed.doc is None:
            return
        ids = self.run(lambda: self.ed.show_code_placed(bool(on)))
        if ids is not None:
            self.log('%s %d part(s) the stage\'s code places: %s' % ('shown' if on else 'hidden', len(ids),
                                                                     ', '.join(i[5:] for i in ids[:8]) or 'none'))
        self.view.update()

    def view_menu(self, x, y):
        """(1.13) the viewport's right-click menu"""
        from PySide6.QtWidgets import QMenu
        if self.ed is None or self.ed.doc is None:
            return
        h = self.view.hit(x, y)
        if h is not None and not self.ed.selected_nodes():
            sel = h if h[0] not in ('camera', 'blast', 'item') and h[0] not in SC.GIMMICK_KINDS else h[:2]
            self.ed.select(sel)
            self.refresh_selection()
        m = QMenu(self)
        bh = __import__('sm4sheasystageeditor.gui.builderpanel', fromlist=['hit']).hit(self.view, x, y)
        if bh is not None or (self.ed.sel and self.ed.sel[0] == 'builder'):      # (1.15) a Stage Builder item
            from .. import builder as BU
            iid = bh[1] if bh is not None else self.ed.sel[1]
            self.ed.select(('builder', iid))
            self.refresh_selection()
            bi = BU.item(self.ed.doc, iid)
            a = m.addAction('Delete %s (and what it made)' % (BU.title(bi) if bi else 'it'))
            a.triggered.connect(lambda: self.run(lambda: self.ed.builder_delete(iid)))
            a = m.addAction('Make the Stage Builder\'s parts again')
            a.triggered.connect(lambda: self.run(lambda: self.ed.builder_remake()))
            a = m.addAction('Stage Builder palette...')
            a.triggered.connect(self.show_builder)
            m.addSeparator()
        nodes = self.ed.selected_nodes()
        flat = [n for n in nodes if SC.kind(n) not in ('part', 'group')]
        name = self.view.pick_part(x, y)
        if flat and name:
            a = m.addAction('Attach to %s' % name)
            a.triggered.connect(lambda: self.attach_selection(name))
        m.addAction(self.act_attach)
        self.act_attach.setEnabled(bool(flat))
        m.addAction(self.act_detach)
        self.act_detach.setEnabled(any(self.ed.doc.scene.parent(n) is not None for n in nodes))
        parts = [SC.key(n) for n in self.ed.selected_nodes() if SC.kind(n) == 'part']
        if parts:                                            # (1.17) Move to layer
            from .. import layerview as LYV
            lm = m.addMenu('Move to layer')
            lm.setToolTip(LYV.EXPLAIN)
            cur = {self.ed.doc.parts[n].draw_range for n in parts}
            for dr in LYV.MOVABLE:
                a = lm.addAction(LYV.title(dr))
                a.setToolTip(LYV.WHAT[dr])
                a.setEnabled(cur != {dr})
                a.triggered.connect(lambda _c=False, dr=dr: self.move_parts_to_layer(parts, dr))
        m.addSeparator()
        m.addAction(self.act_rotate)
        m.addAction(self.act_delete)
        m.addSeparator()
        m.addAction(self.act_frame)
        m.addAction(self.act_reset_camera)
        self.view_menu_shown = m
        from PySide6.QtCore import QPoint
        m.popup(self.view.mapToGlobal(QPoint(int(x), int(y))))

    def rotate_selection(self, sign=1, big=False):
        """(1.12) the selection turned about z through its middle by the rotate step (90 with big)"""
        if self.ed is None or not self.ed.sel:
            self.log('select a model, a collision or a gimmick shape to rotate it')
            return
        deg = (90.0 if big else float(self.settings['rotate_step'])) * sign
        self.run(lambda: self.ed.rotate_selection(deg))

    def nudge_selection(self, dx, dy, mult=1.0):
        """(1.12) W / A / S / D: the selection moved in the view's plane (x, y), or the camera with nothing selected"""
        if self.ed is None:
            return
        if not self.ed.sel:
            step = float(self.settings['camera_step']) * mult
            self.view.cam.target = self.view.cam.target + np.array([dx * step, dy * step, 0.0])
            self.view.update()
            return
        step = (float(self.settings['nudge']) or (self.ed.snap or 1.0)) * mult
        self.run(lambda: self.ed.nudge_selection(dx * step, dy * step))

    def frame_part(self, name):
        """(1.12) the camera on a part (its drawn bounds), selected"""
        from .. import render as RD
        import numpy as np
        try:
            lo, hi = RD.PartModel(self.ed.part(name)).bounds(0)
        except Exception:           # noqa: BLE001
            return
        if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
            return
        pad = 0.15 * float(max(hi - lo)) + 1.0
        self.view.cam.frame(lo - pad, hi + pad)
        self.ed.select(('part', name))
        self.view.update()

    def copy_parts(self, at=None):
        """(1.17) More parts: the Take parts browser, then the parts follow the mouse until a click places them (again
        for more; they go into the Parts palette). at (x, y) given (scripts, 1.11 - 1.16's way): placed there at once"""
        if self.ed is None or self.project is None:
            return
        if at is None or isinstance(at, bool):
            return self.take_to_place()
        dlg = D.CopyPartsDialog(self, self.project, self.ed.doc)
        if dlg.exec() != QDialog.Accepted:
            return
        src, names, with_cols, cols = dlg.picked()
        if src is None or not (names or cols):
            return
        spot = None if dlg.keep.isChecked() else at
        gim = dlg.gimmicks()                                     # (1.12) paired gimmicks
        self.run(lambda: self.ed.copy_parts(src, names, with_cols, cols, at=spot, gimmicks=gim))

    def take_to_place(self):
        """(1.17) the Take parts browser's choice as a palette entry, then placing it"""
        dlg = D.CopyPartsDialog(self, self.project, self.ed.doc)
        self.last_copy_dialog = dlg
        if dlg.exec() != QDialog.Accepted:
            return None
        src, names, with_cols, cols = dlg.picked()
        if src is None or not (names or cols):
            return None
        kind_name = getattr(dlg, 'src_key', None) or dlg.stage.currentData()
        entry = {'kind': 'parts', 'stage': list(kind_name), 'form': getattr(src, 'form', 'melee') or 'melee',
                 'names': list(names), 'with_cols': bool(with_cols), 'cols': list(cols),
                 'gimmicks': list(dlg.gimmicks()), 'keep': bool(dlg.keep.isChecked())}
        self._sources[self._src_key(entry)] = src
        return self.start_placement(entry, {'src': src})

    # ------------------------------------------------------------ (1.17) placing with the mouse, the Parts palette
    def show_parts_palette(self):
        """Take parts: the Parts palette (the parts used lately); with none yet, the browser at once"""
        self.parts_dock.show()
        self.parts_dock.raise_()
        self.parts_palette.refresh()
        if self.ed is not None and self.project is not None and not self.settings.get('recent_parts') and \
                not os.environ.get('SM4SHEASYSTAGEEDITOR_NO_BROWSE'):
            self.copy_parts()

    @staticmethod
    def _src_key(e):
        st = e.get('stage') or ['vanilla', '']
        return (st[0], st[1], e.get('form', 'melee'))

    def load_source(self, e):
        """the stage a 'parts' entry takes from (the last few kept open)"""
        k = self._src_key(e)
        if k not in self._sources:
            kind, name, form = k
            self._sources[k] = (self.project.open_clone(name, form) if kind == 'clone' else
                                self.project.open_vanilla(name, form))
            while len(self._sources) > 4:
                self._sources.pop(next(iter(self._sources)))
        return self._sources[k]

    def entry_available(self, e):
        """(ok, why not) for a palette entry in this project"""
        from .. import presets as PS
        k = e.get('kind')
        if k == 'parts':
            if self.project is None:
                return False, 'open a project first'
            kind, name, form = self._src_key(e)
            if kind == 'clone':
                ok = os.path.isdir(self.project.clone_folder(name, form))
                return ok, '' if ok else 'this project has no clone %s' % name
            ok = bool(self.project.data) and os.path.isdir(os.path.join(self.project.data, 'stage', form, name))
            return ok, '' if ok else 'stage/%s/%s isn\'t in the game data folder' % (form, name)
        if k == 'import':
            ok = os.path.exists(e.get('path', ''))
            return ok, '' if ok else 'the file %s isn\'t there any more' % e.get('path', '')
        if k == 'look':
            p = PS.BY_KEY.get(e.get('preset'))
            if p is None:
                return True, ''
            ok = PS.available(getattr(self.project, 'data', None), p)
            return ok, '' if ok else 'stage/%s/%s isn\'t in the game data folder' % (p.form, p.stage)
        return False, 'unknown'

    def _ghost_of(self, e, ctx):
        from .. import placing as PL
        if ctx.get('ghost') is not None:
            return ctx['ghost']
        k = e['kind']
        if k == 'parts':
            ctx.setdefault('src', self.load_source(e))
            return PL.parts_ghost(e, ctx['src'])
        if k == 'import':
            from .. import meshio
            path = e['path']
            sc = self._scenes.get(path) or meshio.load(path)
            self._scenes[path] = sc
            opts = PL.options_of(e.get('options', {}))
            rig = None
            if opts.animate:
                from .. import animimport as AN
                try:
                    rig = AN.read(sc)
                except Exception:   # noqa: BLE001
                    rig = None
            ctx.update(scene=sc, opts=opts, rig=rig)
            return PL.import_ghost(e, self.ed.doc, sc, opts, rig, self.log)
        if k == 'look':
            return PL.look_ghost(e, getattr(self.project, 'data', None))
        raise ValueError('unknown entry %r' % k)

    def start_placement(self, entry, ctx=None):
        """the entry follows the mouse in the view until a click places it (it goes first in the recent list)"""
        from PySide6.QtGui import QCursor
        from .. import placing as PL
        if self.ed is None or self.ed.doc is None:
            return None
        ctx = dict(ctx or {})
        ok, why = self.entry_available(entry)
        if not ok:
            QMessageBox.information(self, APP, 'Can\'t place %s: %s.' % (PL.title(entry), why))
            return None
        try:
            g = self._ghost_of(entry, ctx)
        except Exception as e:      # noqa: BLE001
            self.log('error: %s' % e)
            QMessageBox.warning(self, APP, 'Can\'t place %s: %s' % (PL.title(entry), e))
            return None
        entry = self.add_recent_part(entry, g)
        if entry.get('kind') == 'parts' and entry.get('keep'):     # where they are on their stage: no click needed
            self.run(lambda: PL.place(self.ed, entry, (0.0, 0.0), src=ctx.get('src')))
            self.log('%s copied where it is on its stage' % PL.title(entry))
            return None
        if self.view.ghost is not None:
            self._drop_ghost()
        self.set_mode('place')
        self.placing_entry, self.placing_ctx, self.placed_count = entry, ctx, 0
        self.view.ghost = g
        self.parts_dock.show()                   # the palette says what is being placed (its Stop placing button)
        self.parts_dock.raise_()
        pos = self.view.mapFromGlobal(QCursor.pos())
        wp = self.view.plane(pos.x(), pos.y()) if self.view.rect().contains(pos) else None
        if wp is None:
            t = self.view.cam.target
            wp = (float(t[0]), float(t[1]))
        self.view.ghost_move(wp)
        self.parts_palette.placing(g.label)
        self.log('placing %s: left click in the view places it (again for another); right click or Esc stops%s'
                 % (g.label, ('; some ' + g.note) if g.note else ''))
        self.view.setFocus()
        self.view.update()
        return g

    def place_ghost(self, at):
        """a left click while placing: one placement at `at` (one undo step); placing goes on"""
        from .. import placing as PL
        e, ctx = self.placing_entry, self.placing_ctx
        if e is None or self.ed is None:
            return None
        if e['kind'] == 'parts':
            ctx.setdefault('src', self.load_source(e))
        out = self.run(lambda: PL.place(self.ed, e, at, src=ctx.get('src'), data=getattr(self.project, 'data', None),
                                        scene=ctx.get('scene'), opts=ctx.get('opts'), rig=ctx.get('rig')))
        if out is not None:
            self.placed_count += 1
            self.log('placed %s at (%.1f, %.1f) (%d so far; Ctrl+Z takes it back)' % (
                PL.title(e), at[0], at[1], self.placed_count))
            self.tree.fill(self.ed, self.view.hidden_parts)
        self.view.update()
        return out

    def _drop_ghost(self):
        self.view.ghost, self.view.ghost_at = None, None
        r = self.view.renderer
        if r is not None:
            self.view.makeCurrent()
            try:
                r.release_ghost()
            finally:
                self.view.doneCurrent()
        self.parts_palette.placing(None)

    def end_placement(self):
        """Esc, a right click or Stop placing: the part no longer follows the mouse"""
        if self.view.ghost is None and self.view.mode != 'place':
            return
        n = self.placed_count
        label = self.view.ghost.label if self.view.ghost is not None else 'it'
        self.placing_entry, self.placing_ctx = None, {}
        self.set_mode('select')
        self.log('stopped placing %s (%d placed)' % (label, n))

    def add_recent_part(self, entry, ghost=None):
        """the entry first in the recent list (its picture drawn now when it has none), kept in the settings"""
        from .. import placing as PL
        from .. import thumbs as TH
        entry = dict(entry)
        old = next((x for x in self.settings.get('recent_parts') or [] if PL.key(x) == PL.key(entry)), None)
        if old is not None and old.get('thumb') and not entry.get('thumb'):
            entry['thumb'] = old['thumb']
        if ghost is not None and not (entry.get('thumb') and os.path.exists(entry['thumb'])):
            try:
                entry['thumb'] = TH.thumbnail(entry, ghost.matrices(ghost.centre), ghost.rects)
            except Exception as e:  # noqa: BLE001
                self.log('(no picture for %s: %s)' % (PL.title(entry), e))
            if self.view.isVisible():
                self.view.update()
        self.set_setting('recent_parts', PL.add(self.settings.get('recent_parts') or [], entry))
        self._parts_changed()
        return next((x for x in self.settings['recent_parts'] if PL.key(x) == PL.key(entry)), entry)

    def pin_recent_part(self, key, on=True):
        from .. import placing as PL
        self.set_setting('recent_parts', PL.pin(self.settings.get('recent_parts') or [], key, on))
        self._parts_changed()

    def remove_recent_part(self, key):
        from .. import placing as PL
        self.set_setting('recent_parts', PL.remove(self.settings.get('recent_parts') or [], key))
        self._parts_changed()

    def clear_recent_parts(self):
        from .. import placing as PL
        self.set_setting('recent_parts', PL.clear(self.settings.get('recent_parts') or []))
        self._parts_changed()

    def _parts_changed(self):
        self.parts_palette.refresh()
        if self.settings_page is not None:
            self.settings_page.refresh()

    # ------------------------------------------------------------ (1.17) the layer shown, moving models between layers
    def fill_layer_box(self):
        from .. import layerview as LYV
        b = self.layer_box
        b.blockSignals(True)
        b.clear()
        doc = self.ed.doc if self.ed is not None else None
        ch = LYV.filter_choices(doc) if doc is not None else [(None, 'All layers')]
        for dr, t in ch:
            n = len(LYV.on_layer(doc, dr)) if doc is not None and dr is not None else None
            b.addItem(t if n is None else '%s: %d' % (t, n), dr)
            if dr is not None:
                b.setItemData(b.count() - 1, '%s: %s' % (LYV.title(dr), LYV.WHAT.get(dr, '')), Qt.ToolTipRole)
        b.setCurrentIndex(max(0, b.findData(self.view.layer_filter)))
        b.blockSignals(False)

    def set_layer_filter(self, dr):
        """only the models of draw range dr drawn and picked (None: all layers)"""
        from .. import layerview as LYV
        self.view.layer_filter = dr
        if dr is not None and self.ed is not None and self.ed.sel and self.ed.sel[0] == 'part' and \
                self.ed.sel[1] not in LYV.on_layer(self.ed.doc, dr):
            self.ed.select(None)                           # what can't be seen isn't selected
            self.refresh_selection()
        self.fill_layer_box()
        self.log('showing %s' % ('all layers' if dr is None else LYV.title(dr) + ' only (the others are hidden in '
                                                                                  'the view, not deleted)'))
        self.view.update()

    def step_layer(self, d):
        from .. import layerview as LYV
        if self.ed is None or self.ed.doc is None:
            return
        self.set_layer_filter(LYV.step(self.ed.doc, self.view.layer_filter, d))

    def move_parts_to_layer(self, names, dr):
        """the models moved to draw range dr (one undo step); what it does in game said in the log and the status
        bar"""
        from .. import layerview as LYV
        names = [n for n in names if self.ed is not None and n in self.ed.doc.parts]
        if not names:
            self.log('only models have layers: select a model (collisions and points are on the fighters\' plane)')
            return None
        notes = self.run(lambda: self.ed.move_to_layer(names, dr))
        if notes is None:
            return None
        lines = [t for v in notes.values() for t in v]
        msg = 'Moved %s to the %s.' % (names[0] if len(names) == 1 else '%d models' % len(names), LYV.title(dr))
        if self.view.layer_filter is not None and self.view.layer_filter != dr:
            msg += ' It is not shown now (the view shows %s only).' % LYV.name(self.view.layer_filter)
        if lines:
            msg += ' In game: ' + '; '.join(lines) + '.'
        self.statusBar().showMessage(msg, 15000)
        self.last_layer_note = msg
        self.log(msg)
        self.fill_layer_box()
        self.tree.fill(self.ed, self.view.hidden_parts)
        self.refresh_selection()
        self.view.update()
        return notes

    def background_copy(self):
        if not (self.ed and self.ed.sel and self.ed.sel[0] == 'part'):
            QMessageBox.information(self, APP, 'Select a model part first.')
            return
        items = [l for l, *_r in ST.LAYERS]
        lab, ok = QInputDialog.getItem(self, 'Copy as background', 'Layer of the copy:', items, 2, False)
        if ok:
            self.run(lambda: self.ed.background_copy(self.ed.sel[1], items.index(lab)))

    def collision_from_part(self):
        if not (self.ed and self.ed.sel and self.ed.sel[0] == 'part'):
            QMessageBox.information(self, APP, 'Select a model part first (its cut at z = 0 becomes collision).')
            return
        name = self.ed.sel[1]
        self.run(lambda: self.ed.collision_from_part(name, frame=int(self.view.frame)))

    def rename_part(self):
        if not (self.ed and self.ed.sel and self.ed.sel[0] == 'part'):
            return
        old = self.ed.sel[1]
        new, ok = QInputDialog.getText(self, 'Rename part', 'New folder name:', text=old)
        if ok and new and new != old:
            self.run(lambda: self.ed.rename_part(old, new.strip()))

    def animate_part(self):
        """(1.5) the selected part made ready for keys, then its keys shown"""
        sel = self.ed.sel if self.ed else None
        if not sel or sel[0] != 'part':
            self.log('select a model part to animate it with keys')
            return
        piv = self.props.pivot() if hasattr(self.props, 'pivot') else None
        new = self.run(lambda: self.ed.animate_part(sel[1], piv))
        if new:
            self.show_keys()

    def show_keys(self):
        """(1.5) the Timeline tab with the keys, the bottom panel made taller for them"""
        self.bottom_dock.show()
        self.bottom_dock.raise_()
        self.bottom.setCurrentIndex(2)
        want = self.keys.sizeHint().height() + 120
        if self.bottom_dock.height() < want:
            self.resizeDocks([self.bottom_dock], [min(want, int(self.height() * 0.55))], Qt.Vertical)
        self.keys.refresh()

    def run_checks(self):
        if self.ed is None:
            return
        issues = self.ed.checks()
        self.bottom.set_checks(issues)

    def about(self):
        QMessageBox.about(self, APP, '%s %s\n\nA stage editor for Super Smash Bros. for Wii U (v288), on '
                                     'Sm4shCloneTool projects.\nFormats as Smash Forge (MIT) reads them; FBX / COLLADA '
                                     'through Sm4shCloneTool\'s readers.' % (APP, VERSION))
