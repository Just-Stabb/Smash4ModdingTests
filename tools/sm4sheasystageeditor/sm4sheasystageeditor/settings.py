"""The editor's settings: what the window remembers between runs (the last project's folders, the recent projects, the
look, the 3D view, the grid, snapping, playback, the window's size and panels), in one JSON file in your home folder:

  Windows   C:\\Users\\<you>\\.sm4sheasystageeditor.json
  Linux     /home/<you>/.sm4sheasystageeditor.json
  macOS     /Users/<you>/.sm4sheasystageeditor.json

(SM4SHEASYSTAGEEDITOR_SETTINGS, if set, names another file.) Deleting the file, with the editor closed, resets every
setting. Settings are only the editor's preferences: projects, stages and game files are never stored or changed here.

SPEC lists every setting (its key, group, label, default and a short explanation); load() fills in a default for
anything missing or not valid, so the rest of the editor can read every key."""
import copy
import json
import os

ENV = 'SM4SHEASYSTAGEEDITOR_SETTINGS'
FILE_NAME = '.sm4sheasystageeditor.json'

GROUPS = [
    ('paths', 'Folders and files'),
    ('look', 'Look'),
    ('view', '3D view'),
    ('grid', 'Grid'),
    ('editing', 'Editing'),
    ('playback', 'Playback and lighting'),
    ('recent', 'Recent projects'),
    ('window', 'Window'),
]

THEMES = ('dark', 'light')
SPEEDS = (0.25, 0.5, 1.0, 1.5, 2.0)
SNAPS = (0, 0.25, 0.5, 1, 2, 2.5, 5, 10)
SHOW = (('models', 'Models'), ('backgrounds', 'Background layers'), ('collision', 'Collision'),
        ('normals', 'Normals'), ('points', 'Spawns and respawns'), ('boxes', 'Camera and blast zone'),
        ('items', 'Item spawners'), ('gimmicks', 'Gimmicks'), ('labels', 'Labels'),
        # (1.10) labels by kind (with Labels on; the selected and the hovered object keep theirs)
        ('labels_boxes', 'Labels: camera and blast zone'), ('labels_items', 'Labels: item spawners'),
        ('labels_collision', 'Labels: collision and ledges'), ('labels_gimmicks', 'Labels: gimmicks and hazards'),
        # (1.13) the general shapes and points (a stage's own code's areas, paths and points) on their own
        ('labels_shapes', 'Labels: general shapes and points'))


class Setting:
    def __init__(self, key, group, label, default, kind, help, **kw):
        self.key, self.group, self.label, self.default, self.kind, self.help = key, group, label, default, kind, help
        self.lo, self.hi, self.choices = kw.get('lo'), kw.get('hi'), kw.get('choices')

    def valid(self, v):
        k = self.kind
        if k == 'bool':
            return isinstance(v, bool)
        if k in ('float', 'int'):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                return False
            if k == 'int' and v != int(v):
                return False
            return (self.lo is None or v >= self.lo) and (self.hi is None or v <= self.hi)
        if k == 'choice':
            return v in self.choices
        if k == 'path':
            return v is None or isinstance(v, str)
        if k == 'list':
            return isinstance(v, list) and all(isinstance(x, str) for x in v)
        if k == 'blob':
            return isinstance(v, str)
        if k == 'entries':                   # (1.17) a list of plain JSON objects
            return isinstance(v, list) and all(isinstance(x, dict) for x in v)
        if k == 'color':
            import re
            return isinstance(v, str) and bool(re.match(r'^#[0-9A-Fa-f]{6}$', v))
        return True


S = Setting
SPEC = [
    S('last.out', 'paths', 'Project folder', '', 'path',
      'The project (Sm4shCloneTool output folder) File > Open project starts on: the last one you opened. Saving and '
      'building write there (INSTALL_TO_data/ and the executable outputs).'),
    S('last.data', 'paths', 'Game data folder', '', 'path',
      'Your game\'s data folder (param/, ui/, stage/) a new project is started from: its vanilla stages are the bases '
      'of new clones. Only read, never changed.'),
    S('last.exe', 'paths', 'cross_f.rpx', None, 'path',
      'The game\'s executable a new project patches (optional: without it only the data files are built). Only read, '
      'never changed.'),
    S('base_theme', 'look', 'Theme', 'dark', 'choice', 'Dark or light window colours.', choices=THEMES),
    S('theme', 'look', 'High contrast', 'dark', 'choice',
      'Black and white with bright, thicker lines (Ctrl+H). Off: the theme above.', choices=THEMES + ('contrast',)),
    S('outline_color', 'look', 'Selection outline colour', '#7FD4FF', 'color',
      '(1.13) The colour of what is selected: a ring around a selected model\'s outline (with a dark rim, so it reads on '
      'light and dark pictures), selected collision lines drawn thicker, selected points, shapes and boxes; the box '
      'of a box selection. Light blue by default; high contrast draws it wider.'),
    S('scale', 'look', 'Text size', 1.0, 'float',
      'The size of all text, toolbar icons and the viewport\'s lines and labels (Ctrl+= / Ctrl+- / Ctrl+0).',
      lo=0.75, hi=2.5),
    S('fov', 'view', 'Field of view', 30.0, 'float',
      'How wide the 3D view\'s camera sees, in degrees (narrow: flatter, like a zoom lens; wide: more depth).',
      lo=15.0, hi=75.0),
    S('start_side', 'view', 'Open stages in the side view', False, 'bool',
      'A stage you open starts in the side view (the z = 0 plane the fighters play on) instead of 3D. Tab switches.'),
    S('hide_points', 'view', 'Hide spawns and points', True, 'bool',
      '(1.12) A stage opened without a saved view starts with spawns, respawns, item spawners and Final Smash points '
      'hidden (View > Hide by group; one selected in the scene tree still shows). Off: shown, as before 1.12.'),
    S('nudge', 'editing', 'Nudge distance', 0.0, 'float',
      '(1.12) How far W / A / S / D move the selection in the view (Shift: 10 x, Alt: 0.1 x); 0: the snapping grid\'s '
      'size (1 without snapping).', lo=0.0, hi=1000.0),
    S('camera_step', 'view', 'Camera step', 20.0, 'float',
      '(1.12) How far W / A / S / D move the camera when nothing is selected (Shift: 10 x, Alt: 0.1 x).',
      lo=0.1, hi=5000.0),
    S('rotate_step', 'editing', 'Rotate step', 15.0, 'float',
      '(1.12) The angle Q / E turn the selection by, in degrees (Shift: 90).', lo=0.1, hi=180.0),
] + [S('show.' + k, 'view', 'Show ' + t.lower(), True, 'bool',
       'View > Show > %s: drawn in the viewport (it is only hidden in the view, never removed from the stage).' % t)
     for k, t in SHOW] + [
    S('grid.show', 'grid', 'Show the grid', True, 'bool',
      'A grid drawn over the stage on the fighters\' plane (z = 0), in the 3D view and the side view, under the '
      'collision lines (View > Show > Grid, and the toolbar\'s Grid).'),
    S('grid.linked', 'grid', 'Same size as the snapping grid', True, 'bool',
      'The grid shows the snapping grid (Editing > Snap to grid; the toolbar\'s Snap). Off: the grid has a size of '
      'its own (below), and points still snap to the snapping grid.'),
    S('grid.size', 'grid', 'Grid size', 10.0, 'float',
      'The grid\'s cell, in the game\'s units (Battlefield\'s main platform is about 156 wide), when it is not the '
      'snapping grid\'s size (or when snapping is off). Also in the toolbar.', lo=0.05, hi=10000.0),
    S('grid.major', 'grid', 'A major line every', 10, 'int',
      'Every so many cells a line is drawn brighter (the major lines); the lines through x = 0 and y = 0 brighter '
      'still.', lo=2, hi=100),
    S('snap', 'editing', 'Snap to grid', 1, 'float',
      'Grid step points snap to when you draw or drag them, in the game\'s units (0: off). Also in the toolbar.',
      lo=0.0, hi=100.0),
    S('snap_vertices', 'editing', 'Snap to points nearby', True, 'bool',
      'A point you draw or drag joins another collision point within 1.5 grid steps.'),
    S('surface', 'editing', 'Surface of new lines', 0, 'int',
      'The surface (rock, grass, ice ...) new collision lines get. Also in the toolbar.', lo=0, hi=255),
    S('loop', 'playback', 'Loop', True, 'bool',
      'Each animation loops on its own length (off: it stops on its last frame).'),
    S('speed', 'playback', 'Speed', 1.0, 'choice', 'Playback speed (1x: the game\'s 60 frames a second).',
      choices=SPEEDS),
    S('stage_lighting', 'playback', 'Stage lighting', True, 'bool',
      'The models are lit by the stage\'s own lights and its day / night lighting (light.bin). Off: one plain light '
      'for everything, handy to see dark parts.'),
    S('game_view', 'playback', 'Game view', True, 'bool',
      '(1.7) The stage drawn as the game draws it: its shaders\' lighting and fog, the material layers and colour '
      'gains, the light sets\' fog colours over the day, the always-on effects, the glare (View > Game view, V). '
      'Off: the simple view.'),
    S('emulate', 'playback', 'Run the stages\' own code', True, 'bool',
      '(1.14) A game stage you open has the parts its own code moves (lifts, platforms, actors) previewed as the game '
      'moves them: its code (from the project\'s cross_f.rpx, or the one under Paths) is run in an emulator once, on '
      'your machine, and kept in a cache beside this settings file. Needs the unicorn module (setup.bat installs it). '
      'Off: those parts are hidden as in 1.13.'),
    S('recent', 'recent', 'Recent projects', [], 'list',
      'The last 10 projects you opened (File > Recent projects, and the Open project window). Clearing the list '
      'doesn\'t touch the projects.'),
    S('recent_parts', 'recent', 'Recent parts', [], 'entries',
      '(1.17) The parts you placed lately (the Parts palette: Stage > Take parts, Ctrl+Shift+C), most recent first, '
      'pinned ones on top: at most 24. Their pictures are kept in a folder beside this file. Clearing the list keeps '
      'the pinned ones and never changes a stage.'),
    S('geometry', 'window', 'Window size and place', '', 'blob',
      'Where the window was and how big, remembered when you quit.'),
    S('window_state', 'window', 'Panels', '', 'blob',
      'Where the Stage, Properties, Settings and Checks panels are and their sizes, remembered when you quit.'),
]
del S
BY_KEY = {s.key: s for s in SPEC}


def path():
    """the settings file"""
    return os.environ.get(ENV) or os.path.join(os.path.expanduser('~'), FILE_NAME)


def keys(group=None):
    return [s.key for s in SPEC if group is None or s.group == group]


def default(key):
    return copy.deepcopy(BY_KEY[key].default)


def get(s, key):
    """a setting's value (dotted keys: last.out, show.models)"""
    d = s
    for part in key.split('.'):
        if not isinstance(d, dict) or part not in d:
            return default(key)
        d = d[part]
    return d


def put(s, key, value):
    parts = key.split('.')
    d = s
    for part in parts[:-1]:
        if not isinstance(d.get(part), dict):
            d[part] = {}
        d = d[part]
    d[parts[-1]] = value


def flat(s, prefix=''):
    """every key stored in a settings dict, dotted"""
    out = {}
    for k, v in s.items():
        if isinstance(v, dict):
            out.update(flat(v, prefix + k + '.'))
        else:
            out[prefix + k] = v
    return out


def complete(raw):
    """a settings dict with every key: the stored value where it is valid, else the default (keys the editor doesn't
    know are kept as they are)"""
    s = copy.deepcopy(raw) if isinstance(raw, dict) else {}
    for st in SPEC:
        v = get(s, st.key)
        if not st.valid(v):
            v = default(st.key)
        put(s, st.key, v)
    if get(s, 'theme') != 'contrast' and get(s, 'theme') != get(s, 'base_theme'):
        put(s, 'base_theme', get(s, 'theme'))
    put(s, 'recent', get(s, 'recent')[:10])
    return s


def defaults():
    return complete({})


def load(p=None):
    """the settings file read (every key filled in); defaults when it isn't there or can't be read"""
    try:
        with open(p or path(), encoding='utf-8') as f:
            raw = json.load(f)
    except (OSError, ValueError):
        raw = {}
    return complete(raw)


def save(s, p=None):
    """written whole (to a temporary file first, then moved over the old one); False if it can't be written"""
    p = p or path()
    tmp = p + '.tmp'
    try:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(s, f, indent=1)
        os.replace(tmp, p)
        return True
    except OSError:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        return False


def reset(s, group=None):
    """the settings of a group (all of them when group is None) back to their defaults, in s; the keys changed"""
    changed = []
    for st in SPEC:
        if group is None or st.group == group:
            if get(s, st.key) != st.default:
                changed.append(st.key)
            put(s, st.key, default(st.key))
    return changed


def clear_recent(s):
    put(s, 'recent', [])


def group_name(group):
    """a group's title inside a sentence ("Reset look", "Reset 3D view")"""
    t = dict(GROUPS)[group]
    return t if t[:2] == '3D' else t[0].lower() + t[1:]


def describe_group(group):
    """what resetting a group loses, in words"""
    return {
        'paths': 'the project, data folder and cross_f.rpx the Open project window starts with',
        'look': 'the theme, high contrast and text size',
        'view': 'the 3D view\'s field of view, side view at start and the View > Show choices',
        'grid': 'the grid shown or not, its size, its link to the snapping grid and its major lines',
        'editing': 'the snapping grid, snapping to points and the surface of new lines',
        'playback': 'loop, speed and the stage lighting choice',
        'recent': 'the recent projects list and the Parts palette\'s recent parts (pinned too)',
        'window': 'the window\'s size and place and where its panels are',
    }[group]
