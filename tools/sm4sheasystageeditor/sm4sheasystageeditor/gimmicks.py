"""(1.6) The collision file's gimmick sections: damage shapes, general shapes, general points (and, read only,
enemy generators), what the game does with each, and the damage floors.

What the game does (v288, read in its code; the user guide's "Gimmicks (1.6)" has the summary):

- Every `param/*.lvd` of a stage is loaded by StageBase (0x03147410: `*.lvd`), its elements filed by kind and handed to
  the stage class's `notify_loaded_lvd_element` / `filter_loaded_lvd_element` (vtable +0x34C / +0x354; StageBase's own
  do nothing: 0x0314B9C8 `blr`, 0x0314B9CC `li r3, 1`). Only stage classes' own code looks the gimmick elements up.
- The one generic use of the gimmick sections: StageBase's lvd setup (0x0314B060) reads the **Final Smash points**
  (general points tagged `_tag____0000_Kirifuda<Pikmin|Ike1|Ike2|Ness|Pit>`, type 4: 0x03160E78 through the tag
  lookup 0x03160DBC) for every stage, a new stage slot's too. Every other general point / shape and every damage shape
  is read only by a stage class (Luigi's Mansion's pillars: `0x03142A48(stage, name)` from 0x02D19C44; Castle Siege:
  0x02D0E610 / 0x02D0E6B0): a new stage slot (the generic StageBaseCafe) keeps them but nothing uses them.
- **Damage floors**: a surface kind whose CollisionAttribute_cafe row has a damage type (1 spikes 0x12, 2 lava 0x13,
  3 frostbite 0x14, 4 hurt 0x1F: the community sheet's column after traction) makes the fighter's ground code
  (0x02C3895C) ask the stage (0x03142764): types 1-3 call vtable +0x35C, StageBase's 0x0314C218 answers 0 (no attack),
  so they hurt only on stages whose class overrides it (Mario Maker 0x024886B8, Orbital Gate 0x02C9BC8C, the Great
  Cave Offensive 0x02CA49EC, My Stage 0x0264AF88, 0x024D1B24); type 4 calls +0x364, StageBase's 0x0314C330 answers 1
  with a default attack (the generic stage's: 25.0 at +0x1C, angle 361 at +0x24, 100 at +0x28, 50 at +0x30), so
  **Hurt lines hurt in a new stage slot**, spikes / lava / frostbite lines don't.
- Ladders (GconEventLadder, ctor 0x02A878D4: 75m, Wrecking Crew, Palutena's Temple), springs (GconEventSpring,
  0x0312B814: Windy Hill, PAC-LAND, Flat Zone X, Gaur Plain, Palutena's Temple, Boxing Ring) and area gimmicks
  (GconArea 0x031280C0, kind 0xA: Delfino Plaza 0x02D06E80, Wuhu Island 0x02CEB1C0, ...) are made by stage classes'
  own code, with positions in that code (none of them reads an lvd section): not in the files at all.
"""
import copy
import math

from . import _paths  # noqa: F401
import lvd as L  # noqa: E402

# the scene's kinds for the three sections
SECTIONS = {'dmg': 'damage', 'shape': 'shapes', 'gpt': 'points'}
TITLES = {'dmg': 'damage shape', 'shape': 'general shape', 'gpt': 'general point'}
SHAPE_TYPES = {1: 'point', 2: 'circle', 3: 'rectangle', 4: 'path'}
DAMAGE_TYPES = {2: 'sphere', 3: 'capsule'}

# the Final Smash points StageBase reads on every stage (0x03160E78; the tags at 0x1016C5A4..0x1016C614)
KIRIFUDA = [
    ('Pikmin', 'Olimar\'s Final Smash (End of Day)'),
    ('Ike1', 'Ike\'s Final Smash (Great Aether), its first point'),
    ('Ike2', 'Ike\'s Final Smash (Great Aether), its second point (none: the first point is used)'),
    ('Ness', 'Ness\'s Final Smash (PK Starstorm) (none: Ike\'s second point is used)'),
    ('Pit', 'Pit\'s Final Smash (Three Sacred Treasures)'),
]
KIRIFUDA_TAG = '_tag____0000_Kirifuda'

# damage floors: CollisionAttribute_cafe's damage type of a surface kind, and whether a new stage slot hurts with it
DAMAGE_FLOORS = {0x12: (1, 'spikes'), 0x13: (2, 'lava'), 0x14: (3, 'frostbite'), 0x1F: (4, 'hurt')}
LIVE_DAMAGE_FLOORS = (0x1F,)


def section(lv, k):
    return getattr(lv, SECTIONS[k])


def tag_id(code, n):
    """the game's id of a `_tag_<CODE><nnnn>` element: the three letters 5 bits each (A = 1) << 14, plus the number
    (Cave's AIR0001 = 0x014C8001, End_f's GEN0001 = 0x072B8001); `____` tags have id 0"""
    if not code or code.strip('_') == '':
        return 0
    v = 0
    for ch in code.upper()[:3]:
        v = v << 5 | (ord(ch) - 64 if 'A' <= ch <= 'Z' else 0)
    return (v << 14) + int(n)


def _name(prefix, subname):
    return (prefix + subname)[:31]


def _fresh(e, name, subname):
    e.name, e.subname = name, subname
    for a in ('raw_name', 'raw_subname', 'raw_bone'):
        if hasattr(e, a):
            delattr(e, a)
    return e


# ---------------------------------------------------------------- making new ones (the game's naming)
def new_rect(subname, left, right, bottom, top, code='EDT', n=1):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralRect_', subname), subname)
    g.id = tag_id(code, n)
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 3, [float(left), float(right), float(bottom), float(top)], []
    g.start = [(left + right) / 2.0, (bottom + top) / 2.0, 0.0]
    return g


def new_circle(subname, x, y, r, code='EDT', n=1):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralCircle_', subname), subname)
    g.id = tag_id(code, n)
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 2, [float(x), float(y), float(r), 0.0], []
    g.start = [float(x), float(y), 0.0]
    return g


def new_path(subname, points):
    g = _fresh(L.GeneralShape('', '', L.MAGIC_1), _name('GeneralPath_', subname), subname)
    g.id = 0
    g.shape = L.Shape()
    g.shape.type, g.shape.v, g.shape.points = 4, [0.0] * 4, [[float(x), float(y)] for x, y in points]
    g.start = [float(points[0][0]), float(points[0][1]), 0.0]
    return g


def new_point(subname, x, y, z=0.0, code='____', n=0):
    p = _fresh(L.GeneralPoint('', '', L.MAGIC_1), _name('GeneralPoint3D_', subname), subname)
    p.id, p.type, p.x, p.y, p.z, p.pad = tag_id(code, n), 4, float(x), float(y), float(z), bytes(16)
    p.start = [float(x), float(y), float(z)]
    return p


def final_smash_point(which, x, y):
    return new_point(KIRIFUDA_TAG + which, x, y)


def new_damage(role, shape, subname, x, y, radius, dx=0.0, dy=20.0):
    """role 'damager' (hurts fighters) / 'damagee' (takes hits); shape 'sphere' / 'capsule' (from (x, y) along
    (dx, dy)), as the game's: Cave's trucks (DamagerSphere), Luigi's Mansion's pillars (DamageeCapsule)"""
    prefix = ('Damager' if role == 'damager' else 'Damagee') + ('Sphere_' if shape == 'sphere' else 'Capsule_')
    d = _fresh(L.DamageShape('', '', L.MAGIC_1), _name(prefix, subname), subname)
    d.type = 2 if shape == 'sphere' else 3
    if d.type == 2:
        d.v = [float(x), float(y), 0.0, float(radius), 0.0, 0.0, 0.0, 0.0]
    else:
        d.v = [float(x), float(y), 0.0, float(dx), float(dy), 0.0, float(radius), 0.0]
    d.use_start, d.start = 1, [0.0, 0.0, 0.0]
    d.tail_byte = 0
    return d


# ---------------------------------------------------------------- what each one is
def kirifuda(e):
    """the Final Smash point's name (Pikmin, Ike1 ...) or None"""
    if isinstance(e, L.GeneralPoint) and e.subname.startswith(KIRIFUDA_TAG):
        w = e.subname[len(KIRIFUDA_TAG):]
        return w if w in {k for k, _ in KIRIFUDA} else None
    return None


def shape_kind(k, e):
    if k == 'dmg':
        return DAMAGE_TYPES.get(e.type, 'type %d' % e.type)
    if k == 'shape':
        return SHAPE_TYPES.get(e.shape.type, 'type %d' % e.shape.type)
    return 'point'


def role(k, e):
    if k == 'dmg':
        if e.name.startswith('Damager'):
            return 'damager'
        if e.name.startswith('Damagee'):
            return 'damagee'
        return 'damage'
    return ''


def label(k, e):
    w = kirifuda(e) if k == 'gpt' else None
    if w:
        return 'Final Smash point (%s)' % w
    if k == 'dmg':
        r = role(k, e)
        return '%s %s' % (r.capitalize() if r != 'damage' else 'Damage', e.name.split('_', 1)[-1] or e.subname)
    sub = e.subname or e.name
    short = sub.split('_tag_', 1)[-1].lstrip('_') if '_tag_' in sub else sub
    return '%s %s' % ({'dmg': 'Damage', 'shape': 'Shape', 'gpt': 'Point'}[k], short or '(unnamed)')


def live(k, e):
    """read by the generic stage (a new stage slot)"""
    return k == 'gpt' and kirifuda(e) is not None


def status(k, e):
    """('live' | 'code', explanation)"""
    if live(k, e):
        w = kirifuda(e)
        what = dict(KIRIFUDA)[w]
        return 'live', ('Read by every stage, a new stage slot\'s too (StageBase\'s lvd setup, 0x03160E78): %s. Its '
                        'place is where that Final Smash happens.' % what)
    if k == 'dmg':
        r = role(k, e)
        what = {'damager': 'a shape that hurts fighters (Cave\'s trucks)',
                'damagee': 'a shape that takes hits (Luigi\'s Mansion\'s pillars, Castle Siege\'s statues, Master '
                           'Fortress\'s weak points)'}.get(r, 'a damage shape')
        return 'code', ('%s. Only a stage\'s own code reads damage shapes (by name, 0x03142A48): a new stage slot (the '
                        'generic stage) keeps it in its file but nothing uses it.%s'
                        % (what[0].upper() + what[1:],
                           ' Linked to %s.' % e.subname if e.use_start and e.subname.startswith(('dyr_', 'dys_', 'stc_'))
                           else ''))
    if k == 'shape':
        return 'code', ('A %s that a stage\'s own code reads by its tag (wind areas, hiding places, paths...): a new '
                        'stage slot keeps it in its file but nothing uses it.' % shape_kind(k, e))
    return 'code', ('A point that a stage\'s own code reads by its tag (barrel cannons, treasure chests, pillars...): '
                    'a new stage slot keeps it in its file but nothing uses it.')


# ---------------------------------------------------------------- geometry (on the fighters' plane)
def center(k, e):
    if k == 'gpt':
        return float(e.x), float(e.y)
    if k == 'dmg':
        if e.type == 3:
            return e.v[0] + e.v[3] / 2.0, e.v[1] + e.v[4] / 2.0
        return float(e.v[0]), float(e.v[1])
    s = e.shape
    if s.type == 3:
        return (s.v[0] + s.v[1]) / 2.0, (s.v[2] + s.v[3]) / 2.0
    if s.type == 4:
        pts = s.points or [[0.0, 0.0]]
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return float(s.v[0]), float(s.v[1])


def _circle(x, y, r, n=32):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def outline(k, e):
    """(points, closed) to draw it with on the plane"""
    if k == 'gpt':
        return [(e.x, e.y)], False
    if k == 'dmg':
        v = e.v
        if e.type == 3:
            (ax, ay), (bx, by), r = (v[0], v[1]), (v[0] + v[3], v[1] + v[4]), abs(v[6])
            ang = math.atan2(by - ay, bx - ax)
            pts = [(bx + r * math.cos(ang - math.pi / 2 + math.pi * i / 12), by + r * math.sin(ang - math.pi / 2 +
                                                                                            math.pi * i / 12))
                   for i in range(13)]
            pts += [(ax + r * math.cos(ang + math.pi / 2 + math.pi * i / 12), ay + r * math.sin(ang + math.pi / 2 +
                                                                                             math.pi * i / 12))
                    for i in range(13)]
            return pts, True
        return _circle(v[0], v[1], abs(v[3])), True
    s = e.shape
    if s.type == 3:
        l, r, b, t = s.v
        return [(l, b), (r, b), (r, t), (l, t)], True
    if s.type == 2:
        return _circle(s.v[0], s.v[1], abs(s.v[2])), True
    if s.type == 4:
        return [tuple(p) for p in s.points], False
    return [(s.v[0], s.v[1])], False


def handles(k, e):
    """[(handle, (x, y))]: what can be dragged ('c' the whole, 'r' the radius, 'e' a capsule's end, 'l' / 'r' / 'b' /
    't' a rectangle's sides as corners 'lb', 'rt', a path's points 0, 1, ...)"""
    if k == 'gpt':
        return [('c', (e.x, e.y))]
    if k == 'dmg':
        v = e.v
        if e.type == 3:
            return [('c', (v[0], v[1])), ('e', (v[0] + v[3], v[1] + v[4])),
                    ('r', (v[0] + v[3] + abs(v[6]), v[1] + v[4]))]
        return [('c', (v[0], v[1])), ('r', (v[0] + abs(v[3]), v[1]))]
    s = e.shape
    if s.type == 3:
        l, r, b, t = s.v
        return [('c', ((l + r) / 2, (b + t) / 2)), ('lb', (l, b)), ('rb', (r, b)), ('rt', (r, t)), ('lt', (l, t))]
    if s.type == 2:
        return [('c', (s.v[0], s.v[1])), ('r', (s.v[0] + abs(s.v[2]), s.v[1]))]
    if s.type == 4:
        return [(i, tuple(p)) for i, p in enumerate(s.points)]
    return [('c', (s.v[0], s.v[1]))]


def _restart(k, e):
    """the entry's start (the game's own keep it at the shape's middle / the point; a linked damage shape at 0)"""
    if k == 'dmg':
        return
    x, y = center(k, e)
    if k == 'shape' and e.shape.type == 4 and e.shape.points:
        x, y = e.shape.points[0]
    z = e.start[2] if len(e.start) > 2 else 0.0
    if k == 'gpt':
        z = e.z
    e.start = [float(x), float(y), float(z)]


def move(k, e, dx, dy):
    if k == 'gpt':
        e.x, e.y = e.x + dx, e.y + dy
    elif k == 'dmg':
        e.v[0] += dx
        e.v[1] += dy
    else:
        s = e.shape
        if s.type == 3:
            s.v = [s.v[0] + dx, s.v[1] + dx, s.v[2] + dy, s.v[3] + dy]
        elif s.type == 4:
            s.points = [[p[0] + dx, p[1] + dy] for p in s.points]
        else:
            s.v[0] += dx
            s.v[1] += dy
    _restart(k, e)


def drag(k, e, h, x, y):
    """handle h of the entry to (x, y)"""
    if h == 'c':
        cx, cy = handles(k, e)[0][1]
        move(k, e, x - cx, y - cy)
        return
    if k == 'dmg':
        v = e.v
        if h == 'e':
            v[3], v[4] = x - v[0], y - v[1]
        elif h == 'r':
            ox, oy = (v[0] + v[3], v[1] + v[4]) if e.type == 3 else (v[0], v[1])
            v[6 if e.type == 3 else 3] = max(0.1, math.hypot(x - ox, y - oy))
        return
    s = e.shape
    if isinstance(h, int):
        s.points[h] = [float(x), float(y)]
    elif s.type == 3 and h in ('lb', 'rb', 'rt', 'lt'):
        l, r, b, t = s.v
        l, r = (x, r) if h[0] == 'l' else (l, x)
        b, t = (y, t) if h[1] == 'b' else (b, y)
        s.v = [min(l, r), max(l, r), min(b, t), max(b, t)]
    elif s.type == 2 and h == 'r':
        s.v[2] = max(0.1, math.hypot(x - s.v[0], y - s.v[1]))
    _restart(k, e)


def transform(k, e, m):
    """moved by a 4x4 world matrix (a parent's move in the scene tree): its places, sizes kept"""
    def tp(x, y):
        return (m[0][0] * x + m[0][1] * y + m[0][3], m[1][0] * x + m[1][1] * y + m[1][3])
    if k == 'shape' and e.shape.type == 4:
        e.shape.points = [list(tp(*p)) for p in e.shape.points]
        _restart(k, e)
        return
    if k == 'dmg' and e.type == 3:
        a = tp(e.v[0], e.v[1])
        b = tp(e.v[0] + e.v[3], e.v[1] + e.v[4])
        e.v[0], e.v[1], e.v[3], e.v[4] = a[0], a[1], b[0] - a[0], b[1] - a[1]
        return
    cx, cy = center(k, e)
    nx, ny = tp(cx, cy)
    move(k, e, nx - cx, ny - cy)


def fields(k, e):
    """[(field, value)] Properties edits: x / y (its middle), and its sizes"""
    out = [('x', center(k, e)[0]), ('y', center(k, e)[1])]
    if k == 'gpt':
        out.append(('z', e.z))
    elif k == 'dmg':
        if e.type == 3:
            out += [('dx', e.v[3]), ('dy', e.v[4]), ('radius', e.v[6])]
        else:
            out.append(('radius', e.v[3]))
    elif e.shape.type == 3:
        out += [('width', e.shape.v[1] - e.shape.v[0]), ('height', e.shape.v[3] - e.shape.v[2])]
    elif e.shape.type == 2:
        out.append(('radius', e.shape.v[2]))
    return out


def set_field(k, e, f, val):
    val = float(val)
    if f in ('x', 'y'):
        cx, cy = center(k, e)
        move(k, e, val - cx if f == 'x' else 0.0, val - cy if f == 'y' else 0.0)
    elif f == 'z' and k == 'gpt':
        e.z = val
        _restart(k, e)
    elif k == 'dmg':
        if f == 'radius':
            e.v[6 if e.type == 3 else 3] = max(0.1, val)
        elif f == 'dx':
            cx, cy = center(k, e)
            e.v[3] = val
            e.v[0] = cx - val / 2
        elif f == 'dy':
            cx, cy = center(k, e)
            e.v[4] = val
            e.v[1] = cy - val / 2
    elif f in ('width', 'height') and e.shape.type == 3:
        l, r, b, t = e.shape.v
        cx, cy = (l + r) / 2, (b + t) / 2
        val = max(0.1, val)
        if f == 'width':
            l, r = cx - val / 2, cx + val / 2
        else:
            b, t = cy - val / 2, cy + val / 2
        e.shape.v = [l, r, b, t]
        _restart(k, e)
    elif f == 'radius' and e.shape.type == 2:
        e.shape.v[2] = max(0.1, val)


def in_box(pt, box):
    return box.left < pt[0] < box.right and box.bottom < pt[1] < box.top


# ---------------------------------------------------------------- the checks
def check(lv, Issue):
    """the gimmick checks (Issue: collision.Issue)"""
    out = []
    have = {kirifuda(p) for p in lv.points} - {None}
    for k in ('dmg', 'shape', 'gpt'):
        for i, e in enumerate(section(lv, k)):
            ref = (k, i)
            c = center(k, e)
            for b in lv.blast:
                if not in_box(c, b) and not (k == 'dmg' and e.use_start):
                    out.append(Issue('warning', '%s is outside the blast zone' % label(k, e), ref))
            if k == 'dmg' and abs(e.v[6 if e.type == 3 else 3]) <= 0:
                out.append(Issue('error', '%s has no radius' % label(k, e), ref))
            if k == 'shape' and e.shape.type == 3 and (e.shape.v[0] >= e.shape.v[1] or e.shape.v[2] >= e.shape.v[3]):
                out.append(Issue('error', '%s is an empty or upside-down rectangle' % label(k, e), ref))
            if k == 'shape' and e.shape.type == 4 and len(e.shape.points) < 2:
                out.append(Issue('warning', '%s is a path of fewer than 2 points' % label(k, e), ref))
            if k == 'gpt' and kirifuda(e):
                if e.type != 4:
                    out.append(Issue('error', '%s: the game reads it only as a 3D point (type 4; it has %d)'
                                     % (label(k, e), e.type), ref))
                ok = any(math.dist(c, v) < 400 for cc in lv.collisions for v in cc.verts) if lv.collisions else True
                if not ok:
                    out.append(Issue('warning', '%s is far from the stage\'s collision' % label(k, e), ref))
    code = sum(1 for k in ('dmg', 'shape', 'gpt') for e in section(lv, k) if not live(k, e))
    if code:
        out.append(Issue('info', '%d gimmick element(s) (damage shapes, general shapes / points) are read only by a '
                                 'stage\'s own code: a new stage slot keeps them but nothing uses them (Gimmicks (1.6))'
                         % code))
    for w in ('Pikmin', 'Ike1', 'Ness'):
        if w not in have:
            out.append(Issue('info', 'no Final Smash point "%s" (the game\'s stages all have one): %s happens where the '
                                     'game falls back to (Stage > Add Final Smash points)' % (w, dict(KIRIFUDA)[w])))
    floors = {}
    for ci, c in enumerate(lv.collisions):
        for li, m in enumerate(c.mats):
            kd = m[L.MAT_KIND]
            if kd in DAMAGE_FLOORS:
                floors.setdefault(kd, []).append((ci, li))
    for kd, where in sorted(floors.items()):
        name = DAMAGE_FLOORS[kd][1]
        if kd in LIVE_DAMAGE_FLOORS:
            out.append(Issue('info', '%d %s line(s): a new stage slot hurts with the generic stage\'s own attack '
                                     '(a stage\'s own damage, e.g. the Great Cave Offensive\'s danger zones, is its '
                                     'code\'s)' % (len(where), name), ('line',) + where[0]))
        else:
            out.append(Issue('warning', '%d %s line(s): in a new stage slot they don\'t hurt (the generic stage has no '
                                        'attack for %s floors; only some stages\' own code gives one): use the Hurt '
                                        'surface (0x1F) for a damage floor' % (len(where), name, name),
                             ('line',) + where[0]))
    return out


# ---------------------------------------------------------------- enemy generators (read only)
class EnemyGenerator(L.Entry):
    """lvd section 6 (Smash Forge's EnemyGenerator): spawn shapes, zone shapes, an id, spawn ids, zone ids. Only the
    Master Core battle's End_f_enemy_NN.lvd files have them (read by that stage's own code); kept byte for byte."""

    def read(self, r):
        self.read_head(r)
        self.m0 = r.take(2)
        self.spawns = []
        for _ in range(r.i32()):
            m = r.u8()
            s = L.Shape()
            s.read(r)
            self.spawns.append((m, s))
        self.m1 = r.take(2)
        self.zones = []
        for _ in range(r.i32()):
            m = r.u8()
            s = L.Shape()
            s.read(r)
            self.zones.append((m, s))
        self.m2 = r.take(2)
        self.gen_unk1 = r.i32()
        self.m3 = r.take(1)
        self.id = r.i32()
        self.m4 = r.take(1)
        self.spawn_ids = []
        for _ in range(r.i32()):
            self.spawn_ids.append((r.take(1), r.i32()))
        self.m5 = r.take(1)
        self.gen_unk2 = r.i32()
        self.m6 = r.take(1)
        self.zone_ids = []
        for _ in range(r.i32()):
            self.zone_ids.append((r.take(1), r.i32()))

    def write(self):
        import struct
        b = self.head() + self.m0 + struct.pack('>i', len(self.spawns))
        for m, s in self.spawns:
            b += bytes([m]) + s.write()
        b += self.m1 + struct.pack('>i', len(self.zones))
        for m, s in self.zones:
            b += bytes([m]) + s.write()
        b += self.m2 + struct.pack('>i', self.gen_unk1) + self.m3 + struct.pack('>i', self.id) + self.m4
        b += struct.pack('>i', len(self.spawn_ids))
        for m, v in self.spawn_ids:
            b += m + struct.pack('>i', v)
        b += self.m5 + struct.pack('>i', self.gen_unk2) + self.m6 + struct.pack('>i', len(self.zone_ids))
        for m, v in self.zone_ids:
            b += m + struct.pack('>i', v)
        return b


_SECTIONS = [(n, EnemyGenerator if n == 'enemy' else c) for n, c in L.SECTIONS]


class LVD(L.LVD):
    """vendor/lvd.py's LVD that reads the enemy generators too (End_f's enemy files), so the sections after them are
    read as well; everything else as before (a section it can't read stops it, the rest kept as bytes). Its own copy
    of vendor/lvd.py's read / write over this section list (the vendored module's list is left alone)."""

    def read(self, d):
        r = L.R(d)
        self.head = r.take(10)
        self.stop = len(_SECTIONS)
        for k, (name, cls) in enumerate(_SECTIONS):
            start = r.o
            r.u8()
            n = r.i32()
            if n and cls is None:
                r.o = start
                self.stop = k
                break
            items = []
            for _ in range(n):
                e = cls()
                e.read(r)
                items.append(e)
            setattr(self, name, items)
        self.tail = d[r.o:]

    def write(self):
        import struct
        b = bytearray(self.head)
        for name, cls in _SECTIONS[:getattr(self, 'stop', len(_SECTIONS))]:
            items = getattr(self, name)
            if cls is None:
                assert not items
            b += b'\x01' + struct.pack('>i', len(items))
            for e in items:
                b += e.write()
        return bytes(b) + self.tail


def copy_entry(e):
    return copy.deepcopy(e)
