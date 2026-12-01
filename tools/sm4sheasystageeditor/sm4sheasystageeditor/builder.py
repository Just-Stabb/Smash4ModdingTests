"""(1.15) Stage Builder parts: the parts of the game's own Stage Builder (Smash 4 Wii U's StageEdit stage) to draw and
place on any stage, as the builder makes them.

What the game does (v288 cross_f.rpx, read in its code and run in the emulator: stagesim.builder_run):

- **The stage** (kind 0x64, class ctor 0x0264A8BC): its set-up (0x0264ACA4) reads
  `stage/other/StageEdit/common/param/StageEdit_stdat.bin` (0x0264A438), makes the builder object at stage +0x1140
  (0x0260C75C(0, stdat, stage): the 26 shader models the stdat names, the set's textures
  `s%02d/textures/s%02d_top%02d_type%d%d.nut`, `..._side..`, `..._sideBar..`, `damageFloor.nut`, the part models of
  `common/model/`) and the size's collision file `common/param/StageEdit0N.lvd` (camera, blast zone, respawns).
- **The built stage** is a block of at most 0x2800 bytes (0x0264FA78 copies it, after a 0x240-byte header whose +0x1F0
  is its size, into the holder at [0x102F7A74]: +0x40 'SEDB', +0x26A the size, +0x26B the set, +0x26C the music
  (0x5D1 without one), +0x440 the block, +0x2C40 loaded). After the stage's set-up the stage manager (0x03164908)
  hands it to the builder: 0x0260F20C -> 0x026386E8 reads it (BLOCK below), then 0x0260EB78(b, 1) builds the grounds'
  and the lava's collision (0x026378E0); at the match's start 0x0264AF60 -> 0x0260EB78(b, 2) makes the gimmicks
  (0x026379C0: moving floors, cannons, springs) and 0x0260EE38 the ledges (0x02637CAC).
- **The block**: u32 version (0: a ground has no last word), u32 n and n (u32 id, f32 x, f32 y) (a list kept at the
  document's +0x51C; what reads it was not found), u32 m and m u32 offsets (from the block's start) to the objects;
  each object a 12-byte head (u32 category, u32 id, u32 type) and its own words (the classes' readers / writers,
  vtable +0x2C / +0x24): TYPES. At most 300 objects (the document's slots, 0x12C), 500 points a shape (0x1F4).
- **Grounds** (types 0 - 4, class 0x02616D14, vtable 0x100835CC): one outline each (u32 count, the points), the
  attachment list (u32 count; each: u32 the lava's id, u32 k, k six-word items) and, version 1, one more word. The 5
  types are the 5 looks: the same collision (run in the emulator for every type), their own textures. The outline
  is made into collision by the game's code (0x02619C48): the outline closed, each floor run's 5 units at both ends
  split off, the wall under a floor run's end split 4 units below it, a floor run meeting a ceiling given a 1-unit
  wall there; line attributes 0x800 floor, 0x400 ceiling, 0x100 / 0x200 right / left wall, +0x1000 on those end
  pieces (game_outline reproduces it; v115_checks compares it with the game's code on several shapes). Ledge places:
  a floor run's end over a wall going down (the document's +0x510: ground, place, side, line); 0x02637CAC makes a
  ledge for an entry whose +0x14 is 1, which nothing set in the emulated build (so, unconfirmed: the editor writes
  them, a ground's "Ledges").
- **Moving floors** (types 5 small / 6 big, class 0x0263D4B8, vtable 0x10083C8C): u32 its size (0 / 1), its start
  (x, y), its end (x, y). Its set-up 0x0263DEB4 makes a 2-point floor line from a table filled at start-up
  (0x104FABD0, static constructor 0x0263EFCC): -15 .. +15 (size 0, 30 wide) or -50 .. +50 (size 1, 100 wide), line
  attribute 0x2000, normal up; 0x0263E0C8 makes it a ground (0x02D49F2C) and the floor's mover (0x025F9CB8, f1 its
  speed from the builder's table +0x158: 0.2 / 0.15 units a frame, the stdat's list): back and forth along start ->
  end for ever, the model (stc_MovingFloorSmall_set / Big, copies made by 0x03142B48) with it.
- **Lava** (types 7 / 8, class 0x02632C98, vtable 0x1008397C): one outline (closed); a ground carries the lava that
  covers it in its attachment list. The stdat's lava attack: damage 10, angle 361, growth 70, set 0, base 70 (where
  the game applies it was not traced); its texture `damageFloor.nut`. Type 8 is the same class and record: what
  differs was not found (the editor offers type 7).
- **Cannons** (types 9 small / 10 big, class 0x02611AF0, vtable 0x1008309C): (x, y, its angle in radians: the model
  turned about z, run in the emulator). The stdat's cannon attacks: damage 4 / 8, angle 363, growth 80, set 0, base
  70; the runtime 0x025F8ED0 .. sends the fighter gimmick events 5 / 0xD.
- **Springs** (types 11 small / 12 big, class 0x0263F494, vtable 0x10083E5C): (x, y). 0x0263FCF0 makes its runtime
  (0x025FA254: an area 12 x 12, its middle 6 above the point) and on contact 0x025FA474 sends event 0x1B (the
  spring's, as GconEventSpring's) with the power +0xC of its block: 5.0 small, 6.5 big.
- **Sets** s01 - s05 (the backgrounds: their models, light and the looks' textures), **sizes** small / medium / large
  (StageEdit00 / 01 / 02.lvd), the **music** (+0x26C). The collision pools: 60 grounds, 510 lines, 570 vertices, 120
  ledges (0x0264B228).

What the editor makes of them (on a stage clone: Sm4shCloneTool's own gimmicks, the "b" route; the builder's own
classes need the StageEdit stage itself and its holder): a ground -> a closed collision as game_outline makes it,
ledges, a model of its look (its textures from the user's StageEdit folder: front, top band, rim strip); lava -> the
ground lines it covers made lava floors (kind 0x13) with the lava attack (the 1.7 damage floors) and its own model;
a moving floor -> its model copied from StageEdit, its 30 / 100 floor line bound to it, keys back and forth at its
speed (1.5 keyframes, the clone tool's stage motion); a spring -> GconEventSpring (1.7) of 12 x 12 with the power 5.0
/ 6.5 and its model; a cannon -> the barrel cannon (1.8, Kongo Jungle 64's class) with its attack, the launch angle
from its turn, the builder's cannon model. Everything made is named SB_* / *_sb_* and made again from the builder's
items (the strokes are kept: the scene's data, the project).

(1.16) Each look's textures come from `textures_of(look, set)`; the builder's data keeps a `textures` map (empty now)
for the textures a later version lets the user give each look.
"""
import math
import struct

import numpy as np

VERSION = 1
RES = 0.5                        # the raster the strokes are joined on (units)
SIMPLIFY = 0.25                  # the outline's tolerance (units), raised until it has at most MAX_POINTS points
MAX_POINTS = 500                 # the game's limit a shape (0x1F4: the readers 0x02617648 / 0x02633000)
MAX_OBJECTS = 300                # the document's slots (0x12C)
MAX_BLOCK = 0x2800               # the block's size (0x0264FAC4)
POOLS = {'grounds': 60, 'lines': 510, 'vertices': 570, 'ledges': 120}     # 0x0264B228
FLOOR_COS = math.cos(math.radians(49.99))    # a floor: less than 50 degrees from up (the game's: 48.4 a floor, 50 a wall)
CEIL_COS = math.cos(math.radians(20.0))      # a ceiling: within 20 degrees of down (the game's: 16.6 a ceiling, 22.2 a wall)
SHARP = 40.0                     # a floor run's end with a turn of at least this many degrees is a corner (26 isn't, 45 is)
LEDGE_RUN, LEDGE_WALL, CEIL_DROP = 5.0, 4.0, 1.0       # the game's outline (0x02619C48, emulated)
SHORT = 1.0                      # a line shorter than this goes (its end point dropped: 0.71 goes, 1.13 stays)
A_FLOOR, A_CEIL, A_RIGHT, A_LEFT, A_END, A_PLATFORM = 0x800, 0x400, 0x100, 0x200, 0x1000, 0x2000
DEPTH = 30.0                     # the model's depth (approximated: the game draws its own mesh)
TILE = 40.0                      # units a texture repeat (approximated)
BAND = 4.0                       # the rim strip's height under a floor (approximated)

# type -> (name, category the factory gives (0x02638360), record words after the head)
TYPES = {0: ('ground 1', 1, 'outline'), 1: ('ground 2', 1, 'outline'), 2: ('ground 3', 1, 'outline'),
         3: ('ground 4', 1, 'outline'), 4: ('ground 5', 1, 'outline'),
         5: ('moving floor (small)', 3, 'floor'), 6: ('moving floor (big)', 4, 'floor'),
         7: ('lava', 5, 'shape'), 8: ('lava (type 8)', 5, 'shape'),
         9: ('cannon (small)', 6, 'cannon'), 10: ('cannon (big)', 7, 'cannon'),
         11: ('spring (small)', 8, 'spring'), 12: ('spring (big)', 9, 'spring')}
KINDS = ('ground', 'lava', 'floor', 'spring', 'cannon')
KIND_TITLES = {'ground': 'Ground', 'lava': 'Lava', 'floor': 'Moving floor', 'spring': 'Spring', 'cannon': 'Cannon'}
LOOKS = [('Ground 1', 'rock'), ('Ground 2', 'dark bricks'), ('Ground 3', 'stone'), ('Ground 4', 'carved bricks'),
         ('Ground 5', 'moss')]                     # the textures' pictures (their names are only numbers)
SETS = [('s01', 'Sky islands'), ('s02', 'Mountains'), ('s03', 'Sky and city'), ('s04', 'Space'), ('s05', 'Walls')]
SIZES = [('Small', 'StageEdit00.lvd'), ('Medium', 'StageEdit01.lvd'), ('Large', 'StageEdit02.lvd')]
# the canvas a size draws on (the stdat's values 71 - 83: x, x, y, y), its camera and blast zone are in its .lvd
AREAS = [(-230.0, 230.0, -130.0, 80.0), (-260.0, 260.0, -150.0, 110.0), (-310.0, 310.0, -180.0, 160.0)]
PENS = [('Thin', 2.0), ('Medium', 5.0), ('Thick', 10.0)]     # radii (the game's own pens were not found)
CAPS = [('round', 'Round ends'), ('square', 'Square ends (corners: ledges)')]
GRID = 5.0                                                  # the builder palette's snap (units)
MUSIC_DEFAULT = 0x5D1
# parts (size 0 / 1)
FLOOR_HALF = (15.0, 50.0)        # 0x104FABD0 (0x0263EFCC)
FLOOR_SPEED = (0.2, 0.15)        # units a frame (the builder's +0x158: the stdat's list)
FLOOR_MODELS = ('stc_MovingFloorSmall_set', 'stc_MovingFloorBig_set')
SPRING_POWER = (5.0, 6.5)        # its block +0xC (event 0x1B, 0x025FA5B4)
SPRING_AREA = (12.0, 12.0)       # width, height; its middle half the height above the point (0x0263FCF0)
SPRING_MODELS = ('dys_SpringSmall_set', 'dys_SpringBig_set')
CANNON_ATTACK = ({'damage': 4.0, 'angle': 363, 'growth': 80, 'set': 0, 'base': 70},
                 {'damage': 8.0, 'angle': 363, 'growth': 80, 'set': 0, 'base': 70})
CANNON_MODELS = ('dyr_Cannon_s_set', 'dyr_Cannon_set')
LAVA_ATTACK = {'damage': 10.0, 'angle': 361, 'growth': 70, 'set': 0, 'base': 70}
LAVA_KIND = 0x13
TYPE_OF = {('floor', 0): 5, ('floor', 1): 6, ('lava', 0): 7, ('cannon', 0): 9, ('cannon', 1): 10,
           ('spring', 0): 11, ('spring', 1): 12}


class BuilderError(Exception):
    pass


# ---------------------------------------------------------------- the data (the scene's data: undo, the project)
def empty():
    return {'version': VERSION, 'set': 0, 'size': 1, 'music': MUSIC_DEFAULT, 'items': [], 'next': 1, 'made': {},
            'textures': {}}           # (1.16) a look's own textures: {look: {'top'|'side'|'bar': path}}


def data(doc, create=False):
    d = doc.scene.data.get('builder')
    if not isinstance(d, dict) or not d:
        if not create:
            return None
        d = doc.scene.data['builder'] = empty()
    for k, v in empty().items():
        d.setdefault(k, v)
    return d


def items(doc, kind=None):
    d = data(doc)
    if d is None:
        return []
    return [it for it in d['items'] if kind is None or it['kind'] == kind]


def item(doc, iid):
    return next((it for it in items(doc) if it['id'] == iid), None)


def new_item(d, kind, **kw):
    it = {'id': d['next'], 'kind': kind}
    d['next'] += 1
    if kind in ('ground', 'lava'):
        it.update({'strokes': [], 'poly': []})
        if kind == 'ground':
            it.update({'look': 0, 'ledges': True})
    else:
        it.update({'size': 0, 'x': 0.0, 'y': 0.0})
        if kind == 'floor':
            it.update({'x2': 0.0, 'y2': 0.0})
        if kind == 'cannon':
            it['angle'] = 0.0
    it.update(kw)
    d['items'].append(it)
    return it


def title(it):
    if it['kind'] == 'ground':
        return 'Ground %d (%s)' % (it['id'], LOOKS[it.get('look', 0)][0])
    if it['kind'] == 'lava':
        return 'Lava %d' % it['id']
    return '%s %d (%s)' % (KIND_TITLES[it['kind']], it['id'], ('small', 'big')[it.get('size', 0)])


# ---------------------------------------------------------------- strokes -> outlines
def _field(strokes, x0, y0, w, h, res):
    """the signed distance (negative inside) of the drawn minus the erased strokes, on a w x h grid"""
    xs = x0 + np.arange(w) * res
    ys = y0 + np.arange(h) * res
    X, Y = np.meshgrid(xs, ys)
    draw = np.full((h, w), np.inf)
    erase = np.full((h, w), np.inf)
    for s in strokes:
        pts = np.asarray(s['pts'], np.float64).reshape(-1, 2)
        if not len(pts):
            continue
        r = float(s.get('r', PENS[1][1]))
        d = np.full((h, w), np.inf)
        square = s.get('cap') == 'square'           # flat ends a pen width out (corners: ledges)
        if len(pts) == 1:
            pts = np.vstack([pts - [r if square else 0.0, 0.0], pts + [r if square else 0.0, 0.0]])
        elif square:
            pts = pts.copy()
            for i0, i1 in ((0, 1), (-1, -2)):
                u = pts[i0] - pts[i1]
                n_ = math.hypot(*u)
                if n_ > 1e-9:
                    pts[i0] = pts[i0] + u / n_ * r
        last = len(pts) - 2
        for j, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            ab = b - a
            ll = float(ab @ ab)
            if ll < 1e-12:
                dd = np.hypot(X - a[0], Y - a[1])
            else:
                t0 = ((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / ll
                t = np.clip(t0, 0.0, 1.0)
                dd = np.hypot(X - a[0] - t * ab[0], Y - a[1] - t * ab[1])
                if square and j == 0:
                    dd = np.where(t0 < 0.0, np.inf, dd)
                if square and j == last:
                    dd = np.where(t0 > 1.0, np.inf, dd)
            np.minimum(d, dd, out=d)
        d -= r
        if s.get('erase'):
            np.minimum(erase, d, out=erase)
        else:
            np.minimum(draw, d, out=draw)
    return np.maximum(draw, -erase)


def _poly_field(poly, X, Y):
    """signed distance-like field of a polygon (negative inside; the distance to its sides)"""
    p = np.asarray(poly, np.float64)
    inside = np.zeros(X.shape, bool)
    d = np.full(X.shape, np.inf)
    for a, b in zip(p, np.roll(p, -1, axis=0)):
        ab = b - a
        ll = float(ab @ ab) or 1e-12
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / ll, 0.0, 1.0)
        np.minimum(d, np.hypot(X - a[0] - t * ab[0], Y - a[1] - t * ab[1]), out=d)
        cond = (a[1] > Y) != (b[1] > Y)
        xin = a[0] + (Y - a[1]) * (b[0] - a[0]) / np.where(np.abs(b[1] - a[1]) < 1e-12, 1e-12, b[1] - a[1])
        inside ^= cond & (X < xin)
    return np.where(inside, -d, d)


def bounds(it):
    pts = [p for s in it.get('strokes', ()) for p in s['pts']]
    rr = max([s.get('r', 0.0) * (1.5 if s.get('cap') == 'square' else 1.0) for s in it.get('strokes', ())] + [0.0])
    pts += [p for poly in it.get('poly', ()) for p in poly]
    if not pts:
        return None
    a = np.asarray(pts, np.float64)
    return a[:, 0].min() - rr, a[:, 1].min() - rr, a[:, 0].max() + rr, a[:, 1].max() + rr


def field_of(it, res=RES):
    b = bounds(it)
    if b is None:
        return None
    x0, y0 = b[0] - 2 * res, b[1] - 2 * res
    w = int(math.ceil((b[2] - x0) / res)) + 3
    h = int(math.ceil((b[3] - y0) / res)) + 3
    f = np.full((h, w), np.inf)
    xs = x0 + np.arange(w) * res
    ys = y0 + np.arange(h) * res
    X, Y = np.meshgrid(xs, ys)
    for poly in it.get('poly', ()):                 # an outline read from a block, joined with the strokes
        if len(poly) >= 3:
            np.minimum(f, _poly_field(poly, X, Y), out=f)
    for st in it.get('strokes', ()):             # in order: a stroke drawn after an erase draws again
        d = _field([dict(st, erase=False)], x0, y0, w, h, res)
        if st.get('erase'):
            np.maximum(f, -d, out=f)
        else:
            np.minimum(f, d, out=f)
    return f, x0, y0, res


def contours(f, x0, y0, res):
    """marching squares on f (inside < 0): closed loops [(x, y)] (each its points once), outer loops counter-clockwise"""
    h, w = f.shape
    f = np.where(np.isfinite(f), f, 1e6)
    f = np.where(f == 0.0, 1e-9, f)
    ins = f < 0
    a, b, c, d = ins[:-1, :-1], ins[:-1, 1:], ins[1:, 1:], ins[1:, :-1]      # (row i = y, col j = x)
    case = a * 1 + b * 2 + c * 4 + d * 8
    segs = {}

    def P(i, j, e):
        """the point on side e of cell (i, j): 0 bottom (y_i), 1 right (x_j+1), 2 top (y_i+1), 3 left (x_j)"""
        if e == 0:
            v0, v1 = f[i, j], f[i, j + 1]
            t = v0 / (v0 - v1)
            return (x0 + (j + t) * res, y0 + i * res)
        if e == 1:
            v0, v1 = f[i, j + 1], f[i + 1, j + 1]
            t = v0 / (v0 - v1)
            return (x0 + (j + 1) * res, y0 + (i + t) * res)
        if e == 2:
            v0, v1 = f[i + 1, j], f[i + 1, j + 1]
            t = v0 / (v0 - v1)
            return (x0 + (j + t) * res, y0 + (i + 1) * res)
        v0, v1 = f[i, j], f[i + 1, j]
        t = v0 / (v0 - v1)
        return (x0 + j * res, y0 + (i + t) * res)

    def key(i, j, e):                 # an side shared by two cells has one key
        if e == 0:
            return ('h', i, j)
        if e == 2:
            return ('h', i + 1, j)
        if e == 3:
            return ('v', i, j)
        return ('v', i, j + 1)
    # segments go with the inside on their left (counter-clockwise around the inside)
    table = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)],
             9: [(2, 0)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    for i, j in zip(*np.nonzero((case > 0) & (case < 15))):
        cs = int(case[i, j])
        if cs in (5, 10):
            mid = (f[i, j] + f[i, j + 1] + f[i + 1, j + 1] + f[i + 1, j]) / 4.0 < 0
            if cs == 5:
                pairs = [(3, 2), (1, 0)] if mid else [(3, 0), (1, 2)]
            else:
                pairs = [(0, 3), (2, 1)] if mid else [(0, 1), (2, 3)]
        else:
            pairs = table[cs]
        for e0, e1 in pairs:
            segs[key(i, j, e0)] = (key(i, j, e1), P(i, j, e1))
    loops = []
    while segs:
        k0, (k, p) = segs.popitem()
        loop = [p]
        guard = 0
        while k != k0 and k in segs and guard < 10 ** 6:
            k, p = segs.pop(k)
            loop.append(p)
            guard += 1
        if len(loop) >= 3:
            loops.append(loop[::-1])          # counter-clockwise around the inside
    return loops


def area(pts):
    p = np.asarray(pts, np.float64)
    if len(p) < 3:
        return 0.0
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def _dp(pts, tol):
    """Douglas-Peucker on an open chain"""
    pts = np.asarray(pts, np.float64)
    if len(pts) < 3:
        return pts
    keep = np.zeros(len(pts), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = pts[i], pts[j]
        ab = b - a
        ll = math.hypot(*ab)
        seg = pts[i + 1:j]
        if ll < 1e-12:
            d = np.hypot(*(seg - a).T)
        else:
            d = np.abs(ab[0] * (seg[:, 1] - a[1]) - ab[1] * (seg[:, 0] - a[0])) / ll
        k = int(np.argmax(d))
        if d[k] > tol:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return pts[keep]


def simplify(loop, tol=SIMPLIFY, most=MAX_POINTS):
    """a closed loop simplified (its points once), at most `most` points"""
    p = np.asarray(loop, np.float64)
    if len(p) <= 3:
        return [tuple(map(float, q)) for q in p]
    while True:
        far = int(np.argmax(np.hypot(*(p - p[0]).T)))
        a = _dp(p[:far + 1], tol)
        b = _dp(np.vstack([p[far:], p[:1]]), tol)
        out = np.vstack([a, b[1:-1]])
        if len(out) <= most:
            return [(round(float(x), 3), round(float(y), 3)) for x, y in out]
        tol *= 1.5


_MEMO = {}


def _memo(kind, it, res, fn):
    key = (kind, res, repr(it.get('strokes')), repr(it.get('poly')))
    if key not in _MEMO:
        if len(_MEMO) > 512:
            _MEMO.clear()
        _MEMO[key] = fn()
    v = _MEMO[key]
    return [list(p) for p in v] if isinstance(v, list) else v


def outlines(it, res=RES):
    """the item's outlines (memoised on its strokes)"""
    return _memo('outlines', it, res, lambda: _outlines(it, res))


def _outlines(it, res=RES):
    """the item's outlines (counter-clockwise, points once): its joined strokes' outer loops (holes are filled: the
    game's shapes have one outline each)"""
    if not it.get('strokes') and it.get('poly'):     # an outline alone (read from a block): as it is
        return [[(float(x), float(y)) for x, y in _ccw(poly)] for poly in it['poly'] if len(poly) >= 3]
    got = field_of(it, res)
    if got is None:
        return []
    loops = contours(*got)
    outer = [lp for lp in loops if area(lp) > 1.0]
    outer.sort(key=lambda lp: -area(lp))
    return [simplify(lp) for lp in outer]


def holes(it, res=RES):
    """how many holes the strokes leave (filled in the game's shapes)"""
    return _memo('holes', it, res, lambda: _holes(it, res))


def _holes(it, res=RES):
    got = field_of(it, res)
    if got is None:
        return 0
    return sum(1 for lp in contours(*got) if area(lp) < -1.0)


def point_in(poly, x, y):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


# ---------------------------------------------------------------- the game's collision of an outline
def _ccw(poly):
    return list(poly) if area(poly) >= 0 else list(reversed(poly))


def line_kind(a, b):
    """'floor' / 'ceiling' / 'right' / 'left' of an side of a counter-clockwise outline (its outward normal)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = math.hypot(dx, dy) or 1e-12
    nx, ny = dy / ll, -dx / ll
    if ny >= FLOOR_COS:
        return 'floor'
    if ny <= -CEIL_COS:
        return 'ceiling'
    return 'right' if nx > 0 else 'left'


ATTR = {'floor': A_FLOOR, 'ceiling': A_CEIL, 'right': A_RIGHT, 'left': A_LEFT}


def _along(a, b, dist):
    ll = math.dist(a, b) or 1e-12
    t = dist / ll
    return (round(a[0] + (b[0] - a[0]) * t, 3), round(a[1] + (b[1] - a[1]) * t, 3))


def _turn(a, b, c):
    """degrees the outline turns at b (a -> b -> c)"""
    u = (b[0] - a[0], b[1] - a[1])
    v = (c[0] - b[0], c[1] - b[1])
    lu, lv = math.hypot(*u) or 1e-12, math.hypot(*v) or 1e-12
    return math.degrees(math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (lu * lv)))))


def game_outline(poly):
    """the outline as the game's code makes its collision (0x02619C48, emulated; v115_checks compares it with the game's
    code): ([points] closed (the first repeated), [attribute a line], [(x, y, side -1 left / 1 right, line)] the ledge
    places). A floor run's end where the outline turns by SHARP or more is a corner: its 5 units of floor and the 4
    units of the wall under it marked (A_END), a ceiling there given a 1-unit wall; then lines shorter than SHORT go
    (the game walks clockwise and drops a short line's end: here, counter-clockwise, its start)"""
    p = [tuple(map(float, q)) for q in block_order(_ccw(poly))[:-1]]      # from where the block's list starts
    n = len(p)
    if n < 3:
        return [], [], []
    kinds = [line_kind(p[i], p[(i + 1) % n]) for i in range(n)]
    # corners: a vertex between a floor line and another, turning sharply
    corner = [kinds[i] != kinds[i - 1] and 'floor' in (kinds[i], kinds[i - 1]) and
              _turn(p[i - 1], p[i], p[(i + 1) % n]) >= SHARP for i in range(n)]
    pts, attrs = [], []

    def put(q, at):
        if pts and math.dist(pts[-1], q) < 1e-6:
            attrs[-1] = at
            return
        pts.append((round(q[0], 3), round(q[1], 3)))
        attrs.append(at)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        k = kinds[i]
        c0, c1 = corner[i], corner[(i + 1) % n]          # a corner at the line's start / end
        ll = math.dist(a, b)
        base = ATTR[k]
        if k == 'floor':
            put(a, base | (A_END if c0 and (ll <= LEDGE_RUN or not c1 or ll > LEDGE_RUN) else 0))
            if c0 and ll > LEDGE_RUN:
                put(_along(a, b, LEDGE_RUN), base | (A_END if c1 and ll <= 2 * LEDGE_RUN else 0))
            if c1 and ll > LEDGE_RUN * (2 if c0 else 1):
                put(_along(a, b, ll - LEDGE_RUN), base | A_END)
            elif c1 and not c0:
                attrs[-1] = base | A_END
        elif k in ('right', 'left'):
            put(a, base | (A_END if c0 or (c1 and ll <= LEDGE_WALL) else 0))
            if c0 and ll > LEDGE_WALL:
                put(_along(a, b, LEDGE_WALL), base | (A_END if c1 and ll <= 2 * LEDGE_WALL else 0))
            if c1 and ll > LEDGE_WALL * (2 if c0 else 1):
                put(_along(a, b, ll - LEDGE_WALL), base | A_END)
        else:
            if c0:
                put(a, (A_LEFT if b[0] > a[0] else A_RIGHT) | A_END)
                put((a[0], a[1] - CEIL_DROP), base)
            else:
                put(a, base)
            if c1:
                put((b[0], b[1] - CEIL_DROP), (A_RIGHT if b[0] > a[0] else A_LEFT) | A_END)
    # lines too short go: the game walks its list clockwise from its start and drops a short line's end (its start
    # when the end is the list's start); here, counter-clockwise from the same start, from the last line back
    i = len(pts) - 1
    while i >= 0 and len(pts) > 3:
        j = (i + 1) % len(pts)
        if math.dist(pts[i], pts[j]) < SHORT:
            if i == 0:
                pts.pop(1)
                attrs.pop(0)
            else:
                pts.pop(i)
                attrs.pop(i)
            i = min(i, len(pts) - 1)
            continue
        i -= 1
    closed = pts + [pts[0]]
    ledges = []
    for i in range(n):                         # a corner over a wall going down to something not a floor
        if kinds[i] != 'floor':
            continue
        a, b = p[i], p[(i + 1) % n]
        j = (i + 1) % n
        if corner[j] and kinds[j] in ('right', 'left') and kinds[(i + 2) % n] != 'floor' and p[(i + 2) % n][1] < b[1] - 1:
            ledges.append((b[0], b[1], -1 if b[0] < a[0] else 1, i))
        if corner[i] and kinds[i - 1] in ('right', 'left') and kinds[i - 2] != 'floor' and p[i - 1][1] < a[1] - 1:
            ledges.append((a[0], a[1], 1 if a[0] > b[0] else -1, i))
    return closed, attrs, ledges


def same_outline(a, b, tol=0.02):
    """two closed outlines the same up to where they start and which way round they go"""
    a = [tuple(q) for q in (a[:-1] if len(a) > 1 and math.dist(a[0], a[-1]) < 1e-6 else a)]
    b = [tuple(q) for q in (b[:-1] if len(b) > 1 and math.dist(b[0], b[-1]) < 1e-6 else b)]
    if len(a) != len(b):
        return False
    for seq in (b, b[::-1]):
        for s in range(len(seq)):
            if all(math.dist(a[k], seq[(s + k) % len(seq)]) <= tol for k in range(len(a))):
                return True
    return False


# ---------------------------------------------------------------- moving floors
def floor_steps(it):
    """frames from start to end: the floor steps its speed a frame and turns back on the first step at or past the
    end (it goes up to a step past it: the game's code, emulated)"""
    d = math.dist((it['x'], it['y']), (it['x2'], it['y2']))
    v = FLOOR_SPEED[it.get('size', 0)]
    k = int(math.ceil(d / v - 1e-6))
    return max(1, k)


def floor_period(it):
    """frames for a moving floor's whole trip there and back"""
    return 2 * floor_steps(it)


def floor_at(it, frame):
    """(x, y) of a moving floor at a frame: back and forth along start -> end at its speed (0x025F9CB8, emulated): its
    distance from the start k x speed, up to its turn K = floor_steps (a step past the end at most), then back"""
    d = math.dist((it['x'], it['y']), (it['x2'], it['y2']))
    if d < 1e-9:
        return it['x'], it['y']
    v = FLOOR_SPEED[it.get('size', 0)]
    k = floor_steps(it)
    m = int(frame) % (2 * k)
    s = (m if m <= k else 2 * k - m) * v
    t = s / d
    return it['x'] + (it['x2'] - it['x']) * t, it['y'] + (it['y2'] - it['y']) * t


def floor_turn(it):
    """(dx, dy) from its start to where it turns back (floor_steps x speed along the way)"""
    d = math.dist((it['x'], it['y']), (it['x2'], it['y2']))
    if d < 1e-9:
        return 0.0, 0.0
    t = floor_steps(it) * FLOOR_SPEED[it.get('size', 0)] / d
    return (it['x2'] - it['x']) * t, (it['y2'] - it['y']) * t


def floor_line(it, at=None):
    x, y = at if at is not None else (it['x'], it['y'])
    h = FLOOR_HALF[it.get('size', 0)]
    return [(x - h, y), (x + h, y)]


# ---------------------------------------------------------------- the block (the game's built-stage format)
def _head(cat, oid, typ):
    return struct.pack('>III', cat, oid, typ)


def block_order(poly):
    """the outline as a block holds it: closed, from its lowest point (then its leftmost). The game's outline code
    misses a corner's marks at the point its list starts with (seen in the emulator: a triangle listed from a corner
    of its top run): a ground's lowest point is never one"""
    k = min(range(len(poly)), key=lambda i: (round(poly[i][1], 3), poly[i][0]))
    pts = list(poly[k:]) + list(poly[:k])
    return pts + [pts[0]]


def to_block(d, doc=None, version=0):
    """the builder's items as the game's block (0x026386E8 reads it): bytes"""
    recs = []
    for it in d['items']:
        k = it['kind']
        if k in ('ground', 'lava'):
            polys = outlines(it)
            for poly in polys:
                pts = block_order(poly)
                if k == 'ground':
                    typ = int(it.get('look', 0))
                    b = _head(1, it['id'], typ) + struct.pack('>I', len(pts)) + \
                        b''.join(struct.pack('>ff', *q) for q in pts) + struct.pack('>I', 0)
                    if version:
                        b += struct.pack('>I', 0)
                else:
                    b = _head(5, it['id'], 7) + struct.pack('>I', len(pts)) + \
                        b''.join(struct.pack('>ff', *q) for q in pts)
                recs.append(b)
            continue
        typ = TYPE_OF[(k, int(it.get('size', 0)))]
        cat = TYPES[typ][1]
        if k == 'floor':
            b = _head(cat, it['id'], typ) + struct.pack('>Iffff', int(it.get('size', 0)), it['x'], it['y'], it['x2'],
                                                        it['y2'])
        elif k == 'cannon':
            b = _head(cat, it['id'], typ) + struct.pack('>fff', it['x'], it['y'], math.radians(it.get('angle', 0.0)))
        else:
            b = _head(cat, it['id'], typ) + struct.pack('>ff', it['x'], it['y'])
        recs.append(b)
    if len(recs) > MAX_OBJECTS:
        raise BuilderError('%d objects: the game\'s builder holds %d' % (len(recs), MAX_OBJECTS))
    head = struct.pack('>II', version, 0)
    off0 = len(head) + 4 + 4 * len(recs)
    offs, body = [], b''
    for r in recs:
        offs.append(off0 + len(body))
        body += r
    out = head + struct.pack('>I', len(recs)) + b''.join(struct.pack('>I', o) for o in offs) + body
    if len(out) > MAX_BLOCK:
        raise BuilderError('the block is %d bytes: the game takes %d' % (len(out), MAX_BLOCK))
    return out


def from_block(raw):
    """a block (bytes) as the builder's data: grounds and lava as outlines (`poly`), the parts as items"""
    def u32(o):
        return struct.unpack_from('>I', raw, o)[0]
    if len(raw) < 12:
        raise BuilderError('not a Stage Builder block (%d bytes)' % len(raw))
    ver = u32(0)
    n = u32(4)
    if n > 4096 or 8 + 12 * n + 4 > len(raw):
        raise BuilderError('not a Stage Builder block (its point list says %d)' % n)
    o = 8 + 12 * n
    m = u32(o)
    if m > MAX_OBJECTS or o + 4 + 4 * m > len(raw):
        raise BuilderError('not a Stage Builder block (%d objects)' % m)
    d = empty()
    d['items'] = []
    for k in range(m):
        r = u32(o + 4 + 4 * k)
        if r + 12 > len(raw):
            raise BuilderError('object %d outside the block' % k)
        cat, oid, typ = struct.unpack_from('>III', raw, r)
        if typ not in TYPES:
            raise BuilderError('object %d: no type %d' % (k, typ))
        q = r + 12
        kind = TYPES[typ][2]
        if kind in ('outline', 'shape'):
            cnt = u32(q)
            if cnt > MAX_POINTS:
                raise BuilderError('object %d: %d points (the game reads at most %d)' % (k, cnt, MAX_POINTS))
            pts = [list(struct.unpack_from('>ff', raw, q + 4 + 8 * i)) for i in range(cnt)]
            if len(pts) > 1 and math.dist(pts[0], pts[-1]) < 1e-4:
                pts = pts[:-1]
            if kind == 'outline':
                new_item(d, 'ground', look=typ, poly=[pts], id=oid)
            else:
                new_item(d, 'lava', poly=[pts], id=oid)
        elif kind == 'floor':
            size, x, y, x2, y2 = struct.unpack_from('>Iffff', raw, q)
            new_item(d, 'floor', size=1 if typ == 6 else 0, x=x, y=y, x2=x2, y2=y2, id=oid)
        elif kind == 'cannon':
            x, y, a = struct.unpack_from('>fff', raw, q)
            new_item(d, 'cannon', size=1 if typ == 10 else 0, x=x, y=y, angle=round(math.degrees(a), 3), id=oid)
        else:
            x, y = struct.unpack_from('>ff', raw, q)
            new_item(d, 'spring', size=1 if typ == 12 else 0, x=x, y=y, id=oid)
    d['next'] = max([it['id'] for it in d['items']] + [0]) + 1
    d['block_version'] = ver
    return d


def read_holder(raw):
    """(set, size, music, block) from the builder's holder as the game keeps it in memory ('SEDB' at +0x40, the block
    at +0x440); a bare block: (None, None, None, raw)"""
    if len(raw) >= 0x444 and raw[0x40:0x44] == b'SEDB':
        size, sset = raw[0x26A], raw[0x26B]
        music = struct.unpack_from('>I', raw, 0x26C)[0]
        n = struct.unpack_from('>I', raw, 0x80 + 0x1F0)[0] if len(raw) >= 0x274 else 0
        blk = raw[0x440:0x440 + (n if 0 < n <= MAX_BLOCK else MAX_BLOCK)]
        return sset, size, music, blk
    return None, None, None, raw


# ---------------------------------------------------------------- the looks' textures and model
def textures_of(look, sset, folder):
    """{'top' / 'side' / 'bar': RGBA} of a look (0-4) in a set (0-4) from the user's StageEdit folder (the game's own
    file names: 0x10082A68 .. ); 'bar' only where the set has one. (1.16) a look's own textures will come first"""
    import glob
    import os
    from . import formats as FM
    s = SETS[sset][0]
    out = {}
    for what, stem in (('top', 'top'), ('side', 'side'), ('bar', 'sideBar')):
        hits = sorted(glob.glob(os.path.join(folder, s, 'textures', '%s_%s%02d_type*.nut' % (s, stem, look + 1))))
        if hits:
            imgs = FM.nut_images(open(hits[0], 'rb').read(), 512)
            if imgs:
                img = np.array(next(iter(imgs.values())), copy=True)
                img[..., 3] = 255            # its alpha is the game's shader's mask, not a cut-out: drawn opaque
                out[what] = img
    return out


def lava_texture(sset, folder):
    import os
    from . import formats as FM
    p = os.path.join(folder, SETS[sset][0], 'textures', 'damageFloor.nut')
    if not os.path.exists(p):
        return None
    imgs = FM.nut_images(open(p, 'rb').read(), 512)
    if not imgs:
        return None
    img = np.array(next(iter(imgs.values())), copy=True)
    img[..., 3] = 255
    return img


def triangulate(poly):
    """ear clipping of a simple counter-clockwise polygon: [(i, j, k)]"""
    p = [tuple(q) for q in _ccw(poly)]
    idx = list(range(len(p)))
    if area(poly) < 0:
        idx = list(range(len(p)))
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def inside(q, a, b, c):
        return cross(a, b, q) >= -1e-12 and cross(b, c, q) >= -1e-12 and cross(c, a, q) >= -1e-12
    guard = 0
    while len(idx) > 3 and guard < 20 * len(p) * len(p):
        guard += 1
        n = len(idx)
        cut = False
        for k in range(n):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n]
            a, b, c = p[i0], p[i1], p[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(inside(p[j], a, b, c) for j in idx if j not in (i0, i1, i2) and cross(p[idx[idx.index(j) - 1]], p[j],
                                                                                          p[idx[(idx.index(j) + 1) % n]]) <= 1e-12):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            cut = True
            break
        if not cut:                                  # degenerate: fan the rest
            break
    for k in range(1, len(idx) - 1):
        tris.append((idx[0], idx[k], idx[k + 1]))
    return p, tris


def ground_scene(polys, look, sset, folder, z=0.0, tex=None):
    """the meshes of a look's grounds (meshio.Scene, game units): their front (side texture), the top band of each floor
    line (top texture, through the depth), the other sides (side texture) and a strip under each floor line on the
    front (the set's rim strip when it has one). The game draws its own mesh with its shader models: this is an
    approximation with its textures"""
    from . import meshio as MI
    sc = MI.Scene('builder')
    tex = tex if tex is not None else textures_of(look, sset, folder)
    for what in ('side', 'top', 'bar'):
        img = tex.get(what)
        if img is None and what != 'bar':
            img = np.full((64, 64, 4), (150, 140, 120, 255), np.uint8)
        if img is None:
            continue
        sc.materials['%s_%d' % (what, look)] = MI.Material('%s_%d' % (what, look), texture=('embedded', _png(img)))
    zf, zb = z + DEPTH / 2.0, z - DEPTH / 2.0
    pos = {'side': [], 'top': [], 'bar': []}
    uv = {'side': [], 'top': [], 'bar': []}
    for poly in polys:
        p, tris = triangulate(poly)
        for t in tris:                                   # the front
            for i in t:
                pos['side'].append((p[i][0], p[i][1], zf))
                uv['side'].append((p[i][0] / TILE, p[i][1] / TILE))
        n = len(p)
        for i in range(n):
            a, b = p[i], p[(i + 1) % n]
            k = line_kind(a, b)
            ll = math.dist(a, b)
            m = 'top' if k == 'floor' else 'side'
            quad = [(a[0], a[1], zf), (b[0], b[1], zf), (b[0], b[1], zb), (a[0], a[1], zf), (b[0], b[1], zb),
                    (a[0], a[1], zb)]
            us = [0.0, ll / TILE, ll / TILE, 0.0, ll / TILE, 0.0]
            vs = [0.0, 0.0, DEPTH / TILE, 0.0, DEPTH / TILE, DEPTH / TILE]
            pos[m] += quad
            uv[m] += list(zip(us, vs))
            if k == 'floor' and 'bar_%d' % look in sc.materials:
                zz = zf + 0.05
                quad = [(a[0], a[1] - BAND, zz), (b[0], b[1] - BAND, zz), (b[0], b[1], zz),
                        (a[0], a[1] - BAND, zz), (b[0], b[1], zz), (a[0], a[1], zz)]
                us = [0.0, 0.0, 1.0, 0.0, 1.0, 1.0]
                vs = [0.0, ll / (BAND * 8), ll / (BAND * 8), 0.0, ll / (BAND * 8), 0.0]
                pos['bar'] += quad
                uv['bar'] += list(zip(us, vs))
    for m in ('side', 'top', 'bar'):
        if not pos[m] or '%s_%d' % (m, look) not in sc.materials:
            continue
        P = np.asarray(pos[m], np.float64)
        sc.meshes.append(MI.Mesh('sb_%s_%d' % (m, look), P, np.arange(len(P)), uv=np.asarray(uv[m]),
                                 material='%s_%d' % (m, look)))
    return sc


def lava_scene(polys, sset, folder, z=0.0, img=None):
    from . import meshio as MI
    sc = MI.Scene('builder')
    img = img if img is not None else lava_texture(sset, folder)
    if img is None:
        img = np.full((64, 64, 4), (230, 80, 20, 255), np.uint8)
    sc.materials['lava'] = MI.Material('lava', texture=('embedded', _png(img)))
    zf = z + DEPTH / 2.0 + 0.3
    pos, uv = [], []
    for poly in polys:
        p, tris = triangulate(poly)
        for t in tris:
            for i in t:
                pos.append((p[i][0], p[i][1], zf))
                uv.append((p[i][0] / TILE, p[i][1] / TILE))
    if pos:
        P = np.asarray(pos, np.float64)
        sc.meshes.append(MI.Mesh('sb_lava', P, np.arange(len(P)), uv=np.asarray(uv), material='lava'))
    return sc


def _png(img):
    import io
    from PIL import Image
    b = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(img), 'RGBA').save(b, 'PNG')
    return b.getvalue()


# ---------------------------------------------------------------- names of what is made
def ground_col_name(iid, k):
    return 'COL_SB_G%03d_%02d' % (iid, k)


def lava_part(doc=None):
    return 'stc_sb_lava_set'


def look_part(look):
    return 'stc_sb_look%d_set' % (look + 1)


def floor_part(iid):
    return 'stc_sb_floor%03d_set' % iid


def floor_col_name(iid):
    return 'COL_SB_F%03d_through' % iid


def spring_part(iid):
    return 'dys_sb_spring%03d_set' % iid


def cannon_base(iid):
    return 'dyr_sb_cannon%03d' % iid


def is_made_part(name):
    return '_sb_' in name


def is_made_col(name):
    return name.startswith('COL_SB_')


def made_of(doc):
    """{'parts': [...], 'cols': [...], 'shapes': [subname], 'points': [subname]} of what the builder made"""
    d = data(doc)
    m = (d or {}).get('made') or {}
    return {k: list(m.get(k, [])) for k in ('parts', 'cols', 'shapes', 'points')}


def stats(doc):
    """counts against the game's pools: grounds (collisions), lines, vertices, ledges, objects"""
    g = ln = vx = le = obj = 0
    for it in items(doc):
        if it['kind'] == 'ground':
            for poly in outlines(it):
                pts, attrs, ledges = game_outline(poly)
                g += 1
                ln += len(attrs)
                vx += len(pts) - 1
                le += len(ledges) if it.get('ledges', True) else 0
                obj += 1
        elif it['kind'] == 'lava':
            obj += len(outlines(it))
        else:
            obj += 1
            if it['kind'] == 'floor':
                g += 1
                ln += 1
                vx += 2
    return {'grounds': g, 'lines': ln, 'vertices': vx, 'ledges': le, 'objects': obj}


def problems(doc, data_folder=''):
    """[(severity, text, item id)] of the builder's items: the game's limits, what the looks need, shapes outside the
    size's canvas, holes filled, a moving floor that doesn't move"""
    import os
    out = []
    d = data(doc)
    if d is None or not d['items']:
        return out
    st = stats(doc)
    if st['objects'] > MAX_OBJECTS:
        out.append(('error', 'Stage Builder: %d objects; the game\'s builder holds %d (a block of them would not load)'
                    % (st['objects'], MAX_OBJECTS), None))
    for k, cap in POOLS.items():
        if st[k] > cap:
            out.append(('warning', 'Stage Builder: %d %s; the game\'s StageEdit stage has room for %d (0x0264B228): fine '
                        'on a stage clone, too many for the game\'s own builder' % (st[k], k, cap), None))
    se = os.path.join(data_folder or '', 'stage', 'other', 'StageEdit')
    if not os.path.isdir(os.path.join(se, 'common', 'model')):
        out.append(('warning', 'Stage Builder: stage/other/StageEdit isn\'t in the game data folder: the looks (models, '
                    'textures) can\'t be made (plain colours; no moving floor, spring or cannon models)', None))
    if items(doc, 'cannon') and not os.path.isdir(os.path.join(data_folder or '', 'stage', 'melee', '64Jungle', 'model')):
        out.append(('error', 'Stage Builder: a cannon is Kongo Jungle 64\'s barrel cannon on a stage clone: '
                    'stage/melee/64Jungle isn\'t in the game data folder', None))
    x0, x1, y0, y1 = AREAS[int(d.get('size', 1))]
    for it in d['items']:
        if it['kind'] in ('ground', 'lava'):
            polys = outlines(it)
            if not polys:
                out.append(('warning', '%s: nothing drawn (erased away)' % title(it), it['id']))
                continue
            for poly in polys:
                if len(poly) > MAX_POINTS:
                    out.append(('error', '%s: %d points; the game reads %d' % (title(it), len(poly), MAX_POINTS), it['id']))
            hs = holes(it)
            if hs:
                out.append(('info', '%s: %d hole(s) filled (a ground of the game\'s builder is one outline)' % (
                    title(it), hs), it['id']))
            b = bounds(it)
            if b is not None and (b[0] < x0 or b[2] > x1 or b[1] < y0 or b[3] > y1):
                out.append(('info', '%s: outside the %s size\'s canvas (%g .. %g, %g .. %g): the game\'s builder '
                            'wouldn\'t let you draw there' % (title(it), SIZES[int(d.get('size', 1))][0].lower(),
                                                               x0, x1, y0, y1), it['id']))
        elif it['kind'] == 'floor' and math.dist((it['x'], it['y']), (it['x2'], it['y2'])) < 0.5:
            out.append(('info', '%s: its end is its start: it stays still' % title(it), it['id']))
    return out
