"""(1.17) Placing parts the way Super Mario Maker places its tiles: pick a part in the Parts palette (the parts used
lately, each with a picture) and it follows the mouse in the view as a see-through "ghost" (its real model, and its
collision if it has some), snapped as a move is; each left click places one, until Esc or a right click.

Three kinds of entry go through it, and into the recent list:

- 'parts': parts taken from another stage (Take parts' browser: "More parts..."): the stage (a vanilla stage of the
  data folder or a clone of the project), the parts, their collision, other collisions, their paired gimmicks. A click
  runs exactly what a click did in 1.11 - 1.16 (`Editor.copy_parts(src, names, with_cols, cols, at=, gimmicks=)`, so
  `copyparts.place_copied`, the 1.16 rigged-part move, pairs, gimmicks, bound collisions and the warnings are the
  same); the ghost is drawn where that puts them: the parts' middle (their drawn bounds at frame 0, after a paired
  part's move to its gimmick's place) on the spot, the parts whose collision follows their animation where they are;
- 'import': a model file and its import options (Stage > Import model): a click imports it with its middle on the spot
  (`Editor.import_model(at=)`), with its collision made from it when that was asked (one undo step);
- 'look': a ladder, spring or water with a stage's look (1.14's gimmick looks, or no model): a click adds it there
  (`Editor.add_gimmick_preset`).

The recent list is kept in the settings (`recent_parts`): at most RECENT_MAX entries, the most recent first, pinned ones
first of all and never pushed out. Each entry's picture is drawn once from its model and kept in a folder beside the
settings file (`thumbs.py`)."""
import copy
import json
import os

import numpy as np

RECENT_MAX = 24
KINDS = ('parts', 'import', 'look')


# ---------------------------------------------------------------- the recent list
def key(e):
    """what makes two entries the same (their names and options, not their pin or picture)"""
    k = e.get('kind')
    if k == 'parts':
        ident = [e.get('stage'), e.get('form', 'melee'), list(e.get('names', [])), bool(e.get('with_cols', True)),
                 list(e.get('cols', [])), sorted(e.get('gimmicks', [])), bool(e.get('keep', False))]
    elif k == 'import':
        ident = [os.path.normcase(os.path.abspath(e.get('path', ''))), e.get('options', {}), bool(e.get('collision'))]
    elif k == 'look':
        ident = [e.get('what'), e.get('preset')]
    else:
        ident = [e]
    return json.dumps([k] + ident, sort_keys=True)


def valid(e):
    return isinstance(e, dict) and e.get('kind') in KINDS


def ordered(lst):
    """pinned first, then the others, each as they are (most recent first)"""
    lst = [e for e in lst if valid(e)]
    return [e for e in lst if e.get('pinned')] + [e for e in lst if not e.get('pinned')]


def trim(lst, most=RECENT_MAX):
    lst = ordered(lst)
    pinned = [e for e in lst if e.get('pinned')]
    rest = [e for e in lst if not e.get('pinned')]
    return pinned + rest[:max(0, most - len(pinned))]


def add(lst, e, most=RECENT_MAX):
    """the list with e first (of the pinned if it is pinned, else of the others); an entry the same as e is replaced
    (it keeps its pin)"""
    e = copy.deepcopy(e)
    k = key(e)
    old = next((x for x in lst if key(x) == k), None)
    if old is not None and old.get('pinned'):
        e['pinned'] = True
    rest = [x for x in lst if key(x) != k]
    return trim([e] + rest, most)


def pin(lst, k, on=True):
    out = []
    for e in lst:
        e = dict(e)
        if key(e) == k:
            if on:
                e['pinned'] = True
            else:
                e.pop('pinned', None)
        out.append(e)
    if on:                                   # a newly pinned entry goes first of the pinned
        hit = [e for e in out if key(e) == k]
        out = hit + [e for e in out if key(e) != k]
    return trim(out)


def remove(lst, k):
    return [e for e in lst if key(e) != k]


def clear(lst, keep_pinned=True):
    return [e for e in lst if keep_pinned and e.get('pinned')]


def title(e):
    """a short name for the palette"""
    k = e.get('kind')
    if e.get('title'):
        return e['title']
    if k == 'parts':
        names = e.get('names') or []
        base = short_name(names[0]) if names else '%d collision(s)' % len(e.get('cols', []))
        return base + (' +%d' % (len(names) - 1) if len(names) > 1 else '')
    if k == 'import':
        return os.path.splitext(os.path.basename(e.get('path', '')))[0] or 'model'
    if k == 'look':
        return e.get('look_title') or e.get('what', 'gimmick').capitalize()
    return '?'


def short_name(folder):
    """stc_HASIGO_03_set -> HASIGO 03"""
    n = folder
    for p in ('stc_', 'dyr_', 'dys_'):
        if n.startswith(p):
            n = n[len(p):]
    if n.endswith('_set'):
        n = n[:-4]
    return n.replace('_', ' ').strip() or folder


def describe(e):
    """a longer line (the tooltip)"""
    k = e.get('kind')
    pin_ = ' Pinned.' if e.get('pinned') else ''
    if k == 'parts':
        st = e.get('stage') or ['?', '?']
        parts = ', '.join(e.get('names', [])) or 'no model'
        extra = []
        if e.get('with_cols', True):
            extra.append('their collision')
        if e.get('cols'):
            extra.append('%d other collision(s)' % len(e['cols']))
        if e.get('gimmicks'):
            extra.append('the gimmick paired with %s' % ', '.join(e['gimmicks']))
        return 'From %s%s: %s%s.%s%s' % (st[1], ' (a clone of this project)' if st[0] == 'clone' else '', parts,
                                         ', with ' + ', '.join(extra) if extra else '',
                                         ' Placed where it is on its stage (no click needed).' if e.get('keep') else '',
                                         pin_)
    if k == 'import':
        o = e.get('options', {})
        return 'Your model %s (scale %g, %s)%s.%s' % (e.get('path', ''), o.get('scale', 1.0),
                                                      'its collision made from it' if e.get('collision') else
                                                      'no collision', '', pin_)
    if k == 'look':
        return 'A %s%s.%s' % (e.get('what', ''), ' with %s\'s look' % e['look_title'] if e.get('look_title') and
                              e.get('preset') not in (None, 'none') else ' (the gimmick only, no model)', pin_)
    return ''


# ---------------------------------------------------------------- import options <-> plain JSON
def options_json(opts, collision=False):
    return {'name': opts.name, 'preset': opts.preset, 'layer': int(opts.layer), 'scale': float(opts.scale),
            'rotate': [float(v) for v in opts.rotate], 'translate': [float(v) for v in opts.translate],
            'flip_v': bool(opts.flip_v), 'two_sided': bool(opts.two_sided), 'animate': bool(opts.animate),
            'clip': opts.clip, 'loop': bool(opts.loop)}


def options_of(d):
    from . import modelbuild as MB
    return MB.ImportOptions(d.get('name', 'model'), d.get('preset', 'auto'), int(d.get('layer', 0)),
                            float(d.get('scale', 1.0)), tuple(d.get('rotate', (0, 0, 0))),
                            tuple(d.get('translate', (0, 0, 0))), bool(d.get('flip_v', True)),
                            bool(d.get('two_sided', False)), animate=bool(d.get('animate', True)), clip=d.get('clip'),
                            loop=bool(d.get('loop', True)))


# ---------------------------------------------------------------- the ghost
def _tr(dx, dy, dz=0.0):
    m = np.eye(4)
    m[0, 3], m[1, 3], m[2, 3] = float(dx), float(dy), float(dz)
    return m


def plain_part(part, name=None):
    """a copy of a part as a click would make it (its files; not where its own stage's code puts it)"""
    from . import stage as ST
    return ST.Part(name or part.name, dict(part.files), dict(part.anims), origin='ghost')


def part_bounds(part):
    from . import render as RD
    lo, hi = RD.PartModel(part).bounds(0)
    return np.asarray(lo, np.float64), np.asarray(hi, np.float64)


class Ghost:
    """what follows the mouse: parts [(key, Part, its matrix before the move)], the ones that keep their place,
    collisions [(points, drop-through, moves)], gimmick rectangles [(left, right, bottom, top)] (at the spot (0, 0)
    when relative) and the middle that goes on the spot"""

    def __init__(self, entry, label):
        self.entry = entry
        self.label = label
        self.parts = []          # (key, Part, pre 4x4, moves)
        self.cols = []           # (points [(x, y)], drop, moves)
        self.rects = []          # (left, right, bottom, top): relative to the spot
        self.centre = (0.0, 0.0)
        self.kept = []           # part names that keep their place (their collision follows their animation)
        self.note = ''

    def offset(self, at):
        return float(at[0]) - self.centre[0], float(at[1]) - self.centre[1]

    def matrices(self, at):
        """[(key, Part, world 4x4)] where a click at `at` puts them"""
        dx, dy = self.offset(at)
        out = []
        for k, p, pre, moves in self.parts:
            out.append((k, p, (_tr(dx, dy) @ pre) if moves else pre))
        return out

    def collisions(self, at):
        """[(points, drop-through)] where a click at `at` puts them"""
        dx, dy = self.offset(at)
        return [([(x + dx, y + dy) for x, y in pts] if moves else list(pts), drop) for pts, drop, moves in self.cols]

    def rectangles(self, at):
        x, y = float(at[0]), float(at[1])
        return [(a + x, b + x, c + y, d + y) for a, b, c, d in self.rects]

    def bounds_at(self, at):
        """the drawn bounds (lo, hi) of the parts that move, where a click at `at` puts them"""
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        for (_k, p, m), (_k2, _p2, _pre, moves) in zip(self.matrices(at), self.parts):
            if not moves or not p.files.get('model.nud'):
                continue
            a, b = part_bounds(p)
            if not np.isfinite(a).all():
                continue
            c = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
            q = c @ m[:3, :3].T + m[:3, 3]
            lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
        return lo, hi


TEX_ONLY = '__textures_of__'        # (as gui/preview.py's mini_doc) a part lending its textures only


def lenders(src, name):
    """{name: texture-only Part}: the parts of src whose model.nut has textures the part `name`'s model names and its
    own .nut hasn't (a stage can keep its textures in one part's .nut)"""
    from . import formats as FM
    from . import stage as ST
    part = src.parts[name]
    out = {}
    try:
        want = set(FM.nud_texture_ids(part.files['model.nud'])) if part.files.get('model.nud') else set()
        have = set(part.texture_ids())
    except Exception:               # noqa: BLE001
        return out
    need = want - have
    for n, p in src.parts.items():
        if not need or n == name or not p.files.get('model.nut'):
            continue
        try:
            ids = set(p.texture_ids())
        except Exception:           # noqa: BLE001
            continue
        if ids & need:
            out[TEX_ONLY + n] = ST.Part(TEX_ONLY + n, {'model.nut': p.files['model.nut']})
            need -= ids
    return out


def parts_ghost(entry, src):
    """the ghost of Take parts' choice (entry: kind 'parts') from the StageDoc src: as Editor.copy_parts(at=) puts
    them (copyparts.place_copied's middle, after pairs' code_place moves)"""
    from . import copyparts as CP
    from . import gimmicks as GM
    from . import pairs as PR
    from . import scene as SC
    from . import stage as ST
    L = CP.L
    names = [n for n in entry.get('names', []) if n in src.parts]
    gim = [n for n in entry.get('gimmicks', []) if n in names]
    want = {}
    for n in gim:
        try:
            want[n] = PR.find(src, n)
        except Exception:           # noqa: BLE001
            want[n] = None
    special = {p.special for p in want.values() if p is not None and p.special}
    plain = [n for n in names if not (want.get(n) and want[n].special) and
             not ('barrel' in special and PR.row(src.name, n) and PR.row(src.name, n)[2] == 'barrel cannon') and
             not ('tornado' in special and n in GM.TORNADO_PARTS)]
    g = Ghost(entry, title(entry))
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    kept_cols = set()
    for n in names:
        sp = src.parts[n]
        q = plain_part(sp)
        pre = np.eye(4)
        p = want.get(n)
        if p is not None and p.code_place:
            pre = _tr(*p.code_place)
        rig = [c for c in ST.collisions_of(src.lvd, sp) if c.flags[L.FLAG_RIG]]
        keep = bool(rig) and sp.animation() is not None
        moves = not keep and not entry.get('keep')
        if keep:
            g.kept.append(n)
            kept_cols |= {c.name for c in ST.collisions_of(src.lvd, sp)}
        g.parts.append((src.name + '/' + n, q, pre, moves))
        if n in plain and not keep:
            try:
                a, b = part_bounds(q)
            except Exception:       # noqa: BLE001
                continue
            if np.isfinite(a).all():
                a, b = a + pre[:3, 3], b + pre[:3, 3]
                lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    # the textures its models name that live in other parts of its stage (as the Take parts preview finds them)
    seen = set()
    for n in names:
        for tn, tp in lenders(src, n).items():
            if tn not in seen:
                seen.add(tn)
                g.parts.append((src.name + '/' + tn, tp, np.eye(4), False))
    cols = []
    taken = set()
    if entry.get('with_cols', True):
        for n in names:
            for c in ST.collisions_of(src.lvd, src.parts[n]):
                k = src.lvd.collisions.index(c)
                if k not in taken:
                    taken.add(k)
                    cols.append(c)
    for k in entry.get('cols', []):
        if 0 <= k < len(src.lvd.collisions) and k not in taken:
            taken.add(k)
            cols.append(src.lvd.collisions[k])
    from . import collision as C
    for c in cols:
        moves = c.name not in kept_cols and not entry.get('keep')
        g.cols.append(([tuple(map(float, p)) for p in SC.col_world(c)], bool(C.drop_through(c)), moves))
    if not np.isfinite(lo).all():
        pts = [p for pts, _d, mv in g.cols if mv for p in pts]
        if pts:
            a = np.array(pts, np.float64)
            lo, hi = np.r_[a.min(0), 0.0], np.r_[a.max(0), 0.0]
    if np.isfinite(lo).all():
        g.centre = (float((lo[0] + hi[0]) / 2.0), float((lo[1] + hi[1]) / 2.0))
    if g.kept:
        g.note = 'stay where they are on their stage (their collision follows their animation): %s' % ', '.join(g.kept)
    return g


def import_ghost(entry, doc, scene, opts, rig=None, log=None):
    """the ghost of an imported model: the part its import makes (modelbuild.build_part, not added), its middle on
    the spot (Editor.import_model(at=))"""
    from . import modelbuild as MB
    part = MB.build_part(doc, scene, opts, log or (lambda *_a: None), rig=rig)
    g = Ghost(entry, title(entry))
    g.parts.append(('import/' + part.name, part, np.eye(4), True))
    lo, hi = part_bounds(part)
    if np.isfinite(lo).all() and np.isfinite(hi).all():
        g.centre = (float((lo[0] + hi[0]) / 2.0), float((lo[1] + hi[1]) / 2.0))
    g.built = part
    return g


def look_rect(what):
    """the gimmick's rectangle (left, right, bottom, top) when added at (0, 0) (Editor.add_gimmick)"""
    from . import gimmicks as GM
    e = GM.new_hazard(what, 0.0, 0.0, 1)
    return tuple(float(v) for v in e.shape.v[:4])


def look_ghost(entry, data):
    """the ghost of a ladder / spring / water with its look (presets.py; 'none': the gimmick alone): the look's model
    fitted to the gimmick's rectangle at (0, 0), moved with the spot (the fit follows the rectangle)"""
    from . import presets as PS
    what = entry['what']
    rect = look_rect(what)
    g = Ghost(entry, title(entry))
    g.rects.append(rect)
    p = PS.BY_KEY.get(entry.get('preset')) if entry.get('preset') not in (None, PS.NONE) else None
    if p is not None and PS.available(data, p):
        src = PS.load_source(data, p)
        q, _m = PS.fitted_copy(src.parts[p.folder], rect, p.fit)
        g.parts.append(('look/' + p.key, plain_part(q), np.eye(4), True))
        for tn, tp in lenders(src, p.folder).items():
            g.parts.append(('look/' + tn, tp, np.eye(4), False))
    g.centre = (0.0, 0.0)
    return g


# ---------------------------------------------------------------- a click
def place(ed, entry, at, src=None, data=None, scene=None, opts=None, rig=None):
    """one placement at `at` (already snapped): one undo step. Returns what the edit returned"""
    k = entry['kind']
    if k == 'parts':
        spot = None if entry.get('keep') else (float(at[0]), float(at[1]))
        return ed.copy_parts(src, list(entry.get('names', [])), bool(entry.get('with_cols', True)),
                             list(entry.get('cols', [])), at=spot, gimmicks=list(entry.get('gimmicks', [])))
    if k == 'import':
        def go():
            name = ed.import_model(scene, opts, at=(float(at[0]), float(at[1])), rig=rig)
            if entry.get('collision'):
                ed.collision_from_part(name)
            return name
        return ed.compound('place %s' % title(entry), go)
    if k == 'look':
        return ed.add_gimmick_preset(entry['what'], float(at[0]), float(at[1]), entry.get('preset') or 'none', data)
    raise ValueError('unknown kind %r' % k)
