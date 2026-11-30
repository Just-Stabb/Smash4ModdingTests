"""Collision editing on the z = 0 plane: line kinds, surface materials, normals, ledges, the edit operations and the
checks.

A collision (lvd Collision) is a chain of vertices; line i joins vertex i and i + 1 and has a normal (pointing out of
the solid, e.g. (0, 1) for a floor) and 12 material bytes (byte 3 the surface kind, byte 10 flags: 0x40 left ledge,
0x80 right ledge, 0x10 no wall jump). A closed outline repeats its first vertex at the end (as the game's own
outlines). A ledge ("cliff") is a grab point at a line's end with its side (-1 left, 1 right) and the line's index.
The whole collision can be a drop-through (soft) platform (flags[3]).
"""
import math

from . import _paths  # noqa: F401
import lvd as L  # noqa: E402

# the surface kinds (material byte 3), named as the community's CollisionAttribute_cafe table names the game's
# CollisionAttribute_cafe.bin rows (reference/spreadsheets: Sm4sh_params.xlsx); traction from the same table. (1.6) The
# damage floors (that table's damage type 1-4) as the game's code treats them in a new stage slot: gimmicks.py
KINDS = [
    (0x00, 'Basic', 1.0), (0x01, 'Rock', 1.0), (0x02, 'Grass / leaves', 1.5), (0x03, 'Soil / dirt', 1.0),
    (0x04, 'Wood', 1.0), (0x05, 'Light metal', 1.0), (0x06, 'Heavy metal', 1.0), (0x07, 'Carpet / cloth', 1.0),
    (0x08, 'Fence', 1.0), (0x09, 'Fortress (Subspace stage)', 1.0), (0x0A, 'Water (splash)', 1.0), (0x0B, 'Bubbles', 1.0),
    (0x0C, 'Ice (slippery)', 0.1), (0x0D, 'Snow', 1.0), (0x0E, 'Ice 2 (slippery)', 0.2), (0x0F, 'Game & Watch', 1.0),
    (0x10, 'Ice 3 (slippery)', 0.1), (0x11, 'Cardboard', 1.0), (0x12, 'Spikes (damage: Stage > Damage floors, stage clones)', 1.0),
    (0x13, 'Lava (damage: Stage > Damage floors, stage clones)', 1.0),
    (0x14, 'Frostbite (damage: Stage > Damage floors, stage clones)', 1.0),
    (0x15, 'Large bubbles', 1.0), (0x16, 'Cloud', 1.0), (0x17, 'Subspace (unconfirmed)', 1.0), (0x18, 'Stone 2', 1.0),
    (0x19, '(unnamed 0x19)', 1.0), (0x1A, 'Mario Bros.', 1.0), (0x1B, 'Metal 2', 1.0), (0x1C, 'Sand', 1.0),
    (0x1D, 'Home-Run Stadium (unconfirmed)', 1.0), (0x1E, '(unnamed 0x1E)', 1.0), (0x1F, 'Hurt (damage floor, works in a new stage)', 1.0),
    (0x20, '(unnamed 0x20)', 1.0),
]
KIND_NAMES = {k: n for k, n, _t in KINDS}
FLAG_NAMES = [(L.LEDGE_LEFT, 'left ledge'), (L.LEDGE_RIGHT, 'right ledge'), (L.NO_WALL_JUMP, 'no wall jump')]
FLOOR_ANGLE = 50.0          # the editor's labels: a line whose normal is within 50 degrees of up is a floor
EPS = 1e-3


def kind_name(k):
    return KIND_NAMES.get(k, 'unknown 0x%02X' % k)


# ------------------------------------------------------------ geometry
def is_closed(c):
    return len(c.verts) >= 4 and math.dist(c.verts[0], c.verts[-1]) < EPS


def line_count(c):
    return max(0, len(c.verts) - 1)


def left_normal(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return (-dy / n, dx / n) if n > 1e-9 else (0.0, 1.0)


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1))


def outward_sign(c):
    """+1 when the left-hand normal (-dy, dx) of each line points out of the shape, -1 when the right-hand one does
    (a closed outline: by its winding; an open chain: the side most of its lines face up from)"""
    if is_closed(c):
        return 1 if signed_area(c.verts) < 0 else -1
    up = 0.0
    for i in range(line_count(c)):
        n = left_normal(c.verts[i], c.verts[i + 1])
        ln = math.dist(c.verts[i], c.verts[i + 1])
        up += n[1] * ln
    return 1 if up >= 0 else -1


def auto_normal(c, i, sign=None):
    s = outward_sign(c) if sign is None else sign
    n = left_normal(c.verts[i], c.verts[i + 1])
    return [n[0] * s, n[1] * s]


def auto_normals(c):
    s = outward_sign(c)
    c.normals = [auto_normal(c, i, s) for i in range(line_count(c))]


def refresh_normals(c, lines=None):
    """recompute the normals of the given lines (all by default) from their vertices, keeping the side each one faces
    (the sign of its current normal against the line's left-hand normal)"""
    for i in (range(line_count(c)) if lines is None else lines):
        if not 0 <= i < line_count(c):
            continue
        n = left_normal(c.verts[i], c.verts[i + 1])
        old = c.normals[i] if i < len(c.normals) else n
        s = 1 if old[0] * n[0] + old[1] * n[1] >= 0 else -1
        c.normals[i] = [n[0] * s, n[1] * s]


def flip_normal(c, i):
    c.normals[i] = [-c.normals[i][0], -c.normals[i][1]]


def line_type(n):
    """'floor' / 'wall' / 'ceiling' by the normal's direction (the editor's labels)"""
    ang = math.degrees(math.atan2(abs(n[0]), n[1]))
    if ang <= FLOOR_ANGLE:
        return 'floor'
    if ang >= 180 - FLOOR_ANGLE:
        return 'ceiling'
    return 'wall'


def slope(c, i):
    a, b = c.verts[i], c.verts[i + 1]
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def drop_through(c):
    return bool(c.flags[L.FLAG_DROP])


def set_drop_through(c, on):
    c.flags[L.FLAG_DROP] = 1 if on else 0


def rigged(c):
    return bool(c.flags[L.FLAG_RIG])


# ------------------------------------------------------------ ledges
def ledges(c):
    """[(cliff index, side 'L' / 'R', line, (x, y))]"""
    return [(k, 'L' if cl.angle < 0 else 'R', cl.line, (cl.x, cl.y)) for k, cl in enumerate(c.cliffs)]


def ledge_point(c, line, side):
    a, b = c.verts[line], c.verts[line + 1]
    return (a if a[0] <= b[0] else b) if side == 'L' else (b if a[0] <= b[0] else a)


def set_ledge(c, line, side, on):
    """a ledge at the line's left (L) / right (R) end: the cliff entry and the line's material flag"""
    bit = L.LEDGE_LEFT if side == 'L' else L.LEDGE_RIGHT
    c.cliffs = [cl for cl in c.cliffs if not (cl.line == line and (cl.angle < 0) == (side == 'L'))]
    m = c.mats[line]
    if on:
        m[L.MAT_FLAGS] |= bit
        x, y = ledge_point(c, line, side)
        base = c.subname or (c.name[4:] if c.name.startswith('COL_') else c.name)
        c.cliffs.append(L.cliff('CLIFF_%s%s' % (base, side), '%s%s' % (base, side), x, y, -1 if side == 'L' else 1,
                                line))
        c.cliffs.sort(key=lambda cl: (cl.line, cl.angle))
    else:
        m[L.MAT_FLAGS] &= ~bit & 0xFF


def has_ledge(c, line, side):
    return any(cl.line == line and (cl.angle < 0) == (side == 'L') for cl in c.cliffs)


def refresh_ledges(c):
    """ledge points follow their line's end"""
    for cl in c.cliffs:
        if 0 <= cl.line < line_count(c):
            x, y = ledge_point(c, cl.line, 'L' if cl.angle < 0 else 'R')
            cl.x, cl.y = float(x), float(y)
            cl.start = [float(x), float(y), 0.0]


# ------------------------------------------------------------ edits
def move_vertex(c, i, x, y):
    closed = is_closed(c)
    c.verts[i] = [float(x), float(y)]
    lines = [i - 1, i]
    if closed and i in (0, len(c.verts) - 1):
        j = len(c.verts) - 1 if i == 0 else 0
        c.verts[j] = [float(x), float(y)]
        lines += [j - 1, j]
    refresh_normals(c, lines)
    refresh_ledges(c)


def translate(c, dx, dy):
    c.verts = [[v[0] + dx, v[1] + dy] for v in c.verts]
    refresh_ledges(c)


def insert_vertex(c, line, x=None, y=None):
    """splits line at (x, y) (default its middle): the new vertex is line + 1; both halves keep the line's
    material and normal; ledges move with their end"""
    a, b = c.verts[line], c.verts[line + 1]
    if x is None:
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    c.verts.insert(line + 1, [float(x), float(y)])
    c.normals.insert(line + 1, list(c.normals[line]))
    m = bytearray(c.mats[line])
    left_end_first = a[0] <= b[0]
    # the ledge flags stay on the half at their end
    m2 = bytearray(m)
    for bit, at_first in ((L.LEDGE_LEFT, left_end_first), (L.LEDGE_RIGHT, not left_end_first)):
        if at_first:
            m2[L.MAT_FLAGS] &= ~bit & 0xFF
        else:
            m[L.MAT_FLAGS] &= ~bit & 0xFF
    c.mats[line] = m
    c.mats.insert(line + 1, m2)
    for cl in c.cliffs:
        if cl.line > line:
            cl.line += 1
        elif cl.line == line:
            first = (cl.angle < 0) == left_end_first
            if not first:
                cl.line += 1
    refresh_normals(c, [line, line + 1])
    refresh_ledges(c)
    return line + 1


def delete_vertex(c, i):
    """removes vertex i; its two lines become one (keeping the first's material / normal). Returns False when the
    chain has fewer than 2 vertices left (delete the collision)"""
    closed = is_closed(c)
    n = len(c.verts)
    if closed and i in (0, n - 1):
        # the shared first / last vertex: the outline starts at the next one
        c.verts = c.verts[1:-1] + [c.verts[1]]
        c.normals = c.normals[1:] + []
        c.mats = c.mats[1:]
        c.cliffs = [_shift(cl, -1) for cl in c.cliffs if cl.line != 0]
        refresh_normals(c)
        refresh_ledges(c)
        return len(c.verts) >= 2
    if i == 0 or i == n - 1:
        line = 0 if i == 0 else n - 2
        del c.verts[i]
        del c.normals[line]
        del c.mats[line]
        c.cliffs = [cl for cl in c.cliffs if cl.line != line]
        if i == 0:
            c.cliffs = [_shift(cl, -1) for cl in c.cliffs]
    else:
        # lines i - 1 and i become one: ledges at its two ends stay (on the merged line), one at the point removed goes
        gone = c.verts[i]
        keep = []
        for cl in c.cliffs:
            if cl.line in (i - 1, i):
                p = ledge_point(c, cl.line, 'L' if cl.angle < 0 else 'R')
                if math.dist(p, gone) < EPS:
                    continue
                cl.line = i - 1
            elif cl.line > i:
                cl.line -= 1
            keep.append(cl)
        m = c.mats[i - 1]
        for bit, side in ((L.LEDGE_LEFT, 'L'), (L.LEDGE_RIGHT, 'R')):
            m[L.MAT_FLAGS] &= ~bit & 0xFF
        del c.verts[i]
        del c.normals[i]
        del c.mats[i]
        c.cliffs = keep
        for cl in keep:
            if cl.line == i - 1:
                m[L.MAT_FLAGS] |= L.LEDGE_LEFT if cl.angle < 0 else L.LEDGE_RIGHT
        refresh_normals(c, [i - 1])
    refresh_ledges(c)
    return len(c.verts) >= 2


def _shift(cl, d):
    cl.line += d
    return cl


def split_at_line(c, line):
    """deletes line `line`: returns the chains left [(verts, normals, mats, cliffs)] (0, 1 or 2)"""
    out = []
    if is_closed(c):
        # an outline with a gap: one open chain starting after the line
        vs = c.verts[:-1]
        k = line + 1
        verts = vs[k:] + vs[:k]
        if len(verts) >= 2:
            order = list(range(k, len(c.normals))) + list(range(0, line))
            out.append((verts, [c.normals[j] for j in order], [c.mats[j] for j in order],
                        [_reline(cl, order) for cl in c.cliffs if cl.line in order]))
        return out
    a = (c.verts[:line + 1], c.normals[:line], c.mats[:line], [cl for cl in c.cliffs if cl.line < line])
    b = (c.verts[line + 1:], c.normals[line + 1:], c.mats[line + 1:],
         [_shift(cl, -(line + 1)) for cl in c.cliffs if cl.line > line])
    return [x for x in (a, b) if len(x[0]) >= 2]


def _reline(cl, order):
    cl.line = order.index(cl.line)
    return cl


def new_collision(doc_lv, points, closed=False, drop=False, kind=0, name=None):
    """a new collision through points [(x, y)] (closed: the first point repeated at the end); normals worked out
    (outward for an outline, up for an open chain / platform)"""
    pts = [[float(x), float(y)] for x, y in points]
    if closed and math.dist(pts[0], pts[-1]) > EPS:
        pts.append(list(pts[0]))
    have = {c.name for c in doc_lv.collisions}
    if name is None:
        k = 1
        stem = 'COL_00_Platform%02d_through' if drop else 'COL_00_Floor%02d'
        while stem % k in have:
            k += 1
        name = stem % k
    c = L.collision(name, pts, [[0.0, 1.0]] * (len(pts) - 1), [L.material(kind) for _ in range(len(pts) - 1)],
                    drop_through=drop)
    c.subname = name[4:] if name.startswith('COL_') else name
    auto_normals(c)
    if drop:
        for i, n in enumerate(c.normals):
            if n[1] < 0:
                c.normals[i] = [-n[0], -n[1]]
    return c


def chain_to_collision(proto, verts, normals, mats, cliffs, name):
    import copy
    c = copy.deepcopy(proto)
    c.name = name
    c.subname = name[4:] if name.startswith('COL_') else name
    for a in ('raw_name', 'raw_subname'):
        if hasattr(c, a):
            delattr(c, a)
    c.verts, c.normals, c.mats, c.cliffs = [list(v) for v in verts], [list(n) for n in normals], \
        [bytearray(m) for m in mats], list(cliffs)
    return c


def nearest_on_segment(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    ll = dx * dx + dy * dy
    t = 0.0 if ll < 1e-12 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / ll))
    q = (ax + t * dx, ay + t * dy)
    return q, math.dist(p, q), t


# ------------------------------------------------------------ checks
class Issue:
    def __init__(self, severity, text, ref=None):
        self.severity, self.text, self.ref = severity, text, ref

    def __repr__(self):
        return '%s: %s' % (self.severity.upper(), self.text)


def _floor_under(lv, x, y, reach=60.0):
    """the nearest floor line under (x, y) within reach: its height, or None"""
    best = None
    for c in lv.collisions:
        for i in range(line_count(c)):
            if i >= len(c.normals) or line_type(c.normals[i]) != 'floor':
                continue
            a, b = c.verts[i], c.verts[i + 1]
            lo, hi = min(a[0], b[0]), max(a[0], b[0])
            if lo - 0.5 <= x <= hi + 0.5 and hi - lo > 1e-6:
                t = (x - a[0]) / (b[0] - a[0])
                fy = a[1] + t * (b[1] - a[1])
                if fy <= y + 2.0 and y - fy <= reach and (best is None or fy > best):
                    best = fy
    return best


def check(lv):
    """[Issue] for the stage's collision, spawns and boxes"""
    out = []
    for ci, c in enumerate(lv.collisions):
        nl = line_count(c)
        tag = '%s' % c.name
        if len(c.verts) < 2:
            out.append(Issue('error', '%s: fewer than 2 points' % tag, ('collision', ci)))
            continue
        if len(c.normals) != nl or len(c.mats) != nl:
            out.append(Issue('error', '%s: %d lines but %d normals / %d materials' % (tag, nl, len(c.normals),
                                                                                    len(c.mats)), ('collision', ci)))
            continue
        closed = is_closed(c)
        types = [line_type(n) for n in c.normals]
        if not closed and not drop_through(c) and nl >= 3 and ('wall' in types or 'ceiling' in types) and \
                math.dist(c.verts[0], c.verts[-1]) > EPS:
            out.append(Issue('warning', '%s: an outline with walls that is not closed (its ends (%.1f, %.1f) and '
                                        '(%.1f, %.1f) are apart): fighters may get inside it from the gap'
                             % ((tag,) + tuple(c.verts[0]) + tuple(c.verts[-1])), ('vertex', ci, 0)))
        sign = outward_sign(c)
        for i in range(nl):
            a, b = c.verts[i], c.verts[i + 1]
            n = c.normals[i]
            if math.dist(a, b) < 1e-4:
                out.append(Issue('error', '%s line %d: zero length' % (tag, i), ('line', ci, i)))
                continue
            ln = math.hypot(*n)
            if abs(ln - 1) > 0.01:
                out.append(Issue('error', '%s line %d: its normal is not a unit vector (length %.3f)' % (tag, i, ln),
                                 ('line', ci, i)))
            ln_ = left_normal(a, b)
            along = abs(n[0] * ln_[0] + n[1] * ln_[1])
            if along < 0.98:
                out.append(Issue('warning', '%s line %d: its normal is not at right angles to the line (Auto normal '
                                            'fixes it)' % (tag, i), ('line', ci, i)))
            want = (ln_[0] * sign, ln_[1] * sign)
            if drop_through(c):
                if n[1] <= 0:
                    out.append(Issue('error', '%s line %d: a drop-through platform facing down (its normal points '
                                              'down): flip it' % (tag, i), ('line', ci, i)))
            elif closed and n[0] * want[0] + n[1] * want[1] < 0:
                out.append(Issue('error', '%s line %d: its normal points into the shape (a %s seen from inside): '
                                          'flip it' % (tag, i, line_type(n)), ('line', ci, i)))
        for k, cl in enumerate(c.cliffs):
            side = 'L' if cl.angle < 0 else 'R'
            if not 0 <= cl.line < nl:
                out.append(Issue('error', '%s: ledge %s names line %d, which it does not have' % (tag, cl.name, cl.line),
                                 ('collision', ci)))
                continue
            if line_type(c.normals[cl.line]) != 'floor':
                out.append(Issue('error', '%s: ledge %s is on line %d, a %s (ledges hang from floors)'
                                 % (tag, cl.name, cl.line, line_type(c.normals[cl.line])), ('line', ci, cl.line)))
            p = ledge_point(c, cl.line, side)
            if math.dist(p, (cl.x, cl.y)) > 0.5:
                out.append(Issue('error', '%s: ledge %s at (%.1f, %.1f) is not at its line\'s %s end (%.1f, %.1f)'
                                 % (tag, cl.name, cl.x, cl.y, 'left' if side == 'L' else 'right', p[0], p[1]),
                                 ('line', ci, cl.line)))
            # a corner: the next line beyond that end drops away (a wall / ceiling) or the chain ends there
            end_first = (p == c.verts[cl.line]) or math.dist(p, c.verts[cl.line]) < EPS
            nb = cl.line - 1 if end_first else cl.line + 1
            if closed:
                nb %= nl
            if 0 <= nb < nl and line_type(c.normals[nb]) == 'floor':
                out.append(Issue('warning', '%s: ledge %s is not on a corner (the line beyond it, %d, is a floor too)'
                                 % (tag, cl.name, nb), ('line', ci, cl.line)))
            bit = L.LEDGE_LEFT if side == 'L' else L.LEDGE_RIGHT
            if not c.mats[cl.line][L.MAT_FLAGS] & bit:
                out.append(Issue('warning', '%s: ledge %s: its line\'s %s-ledge flag is off'
                                 % (tag, cl.name, 'left' if side == 'L' else 'right'), ('line', ci, cl.line)))
        for i, m in enumerate(c.mats):
            for bit, side in ((L.LEDGE_LEFT, 'L'), (L.LEDGE_RIGHT, 'R')):
                if m[L.MAT_FLAGS] & bit and not has_ledge(c, i, side):
                    out.append(Issue('warning', '%s line %d: the %s-ledge flag is on but there is no ledge point'
                                     % (tag, i, 'left' if side == 'L' else 'right'), ('line', ci, i)))
            if m[L.MAT_KIND] not in KIND_NAMES:
                out.append(Issue('warning', '%s line %d: surface kind 0x%02X is not one of the known kinds'
                                 % (tag, i, m[L.MAT_KIND]), ('line', ci, i)))
    # a ledge where another collision's floor carries on (two touching shapes): fighters would hang in mid-floor
    for ci, c in enumerate(lv.collisions):
        for cl in c.cliffs:
            for cj, d in enumerate(lv.collisions):
                if cj == ci or drop_through(d):
                    continue
                for i in range(line_count(d)):
                    if i >= len(d.normals) or line_type(d.normals[i]) != 'floor':
                        continue
                    q, dist, t = nearest_on_segment((cl.x, cl.y), d.verts[i], d.verts[i + 1])
                    if dist < 0.5:
                        out.append(Issue('warning', '%s: ledge %s at (%.1f, %.1f) touches %s\'s floor (line %d): not '
                                                    'a corner fighters can hang from' % (c.name, cl.name, cl.x, cl.y,
                                                                                        d.name, i),
                                         ('line', ci, cl.line)))
                        break
    if not lv.collisions:
        out.append(Issue('error', 'the stage has no collision: fighters fall through'))
    for what, items in (('spawn', lv.spawns), ('respawn', lv.respawns)):
        for k, p in enumerate(items):
            if what == 'spawn' and _floor_under(lv, p.x, p.y) is None:
                out.append(Issue('warning', '%s %s at (%.1f, %.1f) is not over a floor within 60 units'
                                 % (what, p.name, p.x, p.y), (what, k)))
            for b in lv.blast:
                if not (b.left < p.x < b.right and b.bottom < p.y < b.top):
                    out.append(Issue('error', '%s %s is outside the blast zone' % (what, p.name), (what, k)))
    if len(lv.spawns) < 4:
        out.append(Issue('warning', 'fewer than 4 spawn points (%d): a 4-player match needs 4, 8-player Smash 8'
                         % len(lv.spawns)))
    for b in lv.camera:
        if b.left >= b.right or b.bottom >= b.top:
            out.append(Issue('error', 'camera box %s is empty or upside down' % b.name, ('camera', 0)))
        for z in lv.blast:
            if not (z.left < b.left and b.right < z.right and z.bottom < b.bottom and b.top < z.top):
                out.append(Issue('warning', 'the camera box reaches past the blast zone', ('camera', 0)))
    for z in lv.blast:
        if z.left >= z.right or z.bottom >= z.top:
            out.append(Issue('error', 'blast zone %s is empty or upside down' % z.name, ('blast', 0)))
    if not lv.blast:
        out.append(Issue('error', 'the stage has no blast zone'))
    if not lv.camera:
        out.append(Issue('error', 'the stage has no camera box'))
    return out
