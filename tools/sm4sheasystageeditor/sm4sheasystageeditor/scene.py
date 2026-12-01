"""The scene tree (1.3): the stage's objects as a hierarchy, Godot-style. Every object of the stage is a node: the model
parts, the collisions (their lines under them), the spawns, respawns, camera box, blast zone and item spawners, and
groups of your own. A node can be made the child of another (a collision of a model, a model of a collision, a spawn
of a model, anything of a group ...): it keeps where it is, and moves with its parent from then on.

What the game does with a link (shown in the tree for each one; README "The scene tree"):

- **bound**: a collision under an animated part (a `dyr_` folder with a skeleton) is written in the collision file as
  the game's own moving-platform binding (Kongo Jungle 64's): the rig flag, the part's folder as its link (subname),
  its points relative to the bone's rest position (use_start / start), and the bone when it is not the part's first
  (bone name + joint index; the game's own stages leave those empty: not confirmed). The game's stage code is what
  moves rigged collision each frame, and a new stage slot runs the game's generic stage, whose code moves none: from
  1.4, Sm4shCloneTool 2.5's executable patch (stage motion) makes the generic stage move a stage clone's bound
  collision with its bone (position, rotation, scale), so it moves in game (game_points: where the game puts it).
- **baked**: anything else under a parent (a model under a model or a collision, a collision under a still model or
  under another collision, a spawn / respawn / item spawner under a model or a collision): the editor moves it with
  its parent, and the files get its place as it is (a model's vertices, the points). Nothing in the game links them:
  the stage's model list has no parent field, and spawns are fixed points. A spawn under an animated part doesn't
  move with it in game.
- **editor only**: groups, names given to groups and points, hidden and locked: they only exist in the editor (kept in
  the project's sm4sheasystageeditor.json).

Node ids: `part:<folder>`, `col:<collision name>`, `spawn:<k>`, `respawn:<k>`, `camera:<k>`, `blast:<k>`, `item:<k>`,
`group:<n>`; (1.6) the gimmick sections `dmg:<k>` (damage shapes), `shape:<k>` (general shapes), `gpt:<k>` (general
points). The data (Scene.data) is plain JSON, kept with the stage (its undo snapshots) and saved in the project's
sm4sheasystageeditor.json under the stage (`tree`); a stage with none (an older project, a vanilla stage) starts flat,
with the collisions already rigged to a part under that part.
"""
import copy
import math
import re

import numpy as np

from . import _paths  # noqa: F401
from . import collision as C
from . import formats as FM
from . import gimmicks as GM
import lvd as L  # noqa: E402

VERSION = 1
POINT_KINDS = ('spawn', 'respawn', 'camera', 'blast', 'item', 'dmg', 'shape', 'gpt')
GIMMICK_KINDS = ('dmg', 'shape', 'gpt')        # (1.6)
KIND_TITLES = {'part': 'model part', 'col': 'collision', 'line': 'collision line', 'spawn': 'spawn',
               'respawn': 'respawn', 'camera': 'camera box', 'blast': 'blast zone', 'item': 'item spawner',
               'group': 'group', 'dmg': 'damage shape', 'shape': 'general shape', 'gpt': 'general point'}
# who can be a parent, and of what
PARENTS = ('part', 'col', 'group')
CHILDREN = ('part', 'col', 'spawn', 'respawn', 'item', 'group', 'dmg', 'shape', 'gpt')

STATUS_TEXT = {
    'root': 'as written',
    'bound': 'bound (moves in game)',
    'baked': 'baked',
    'editor': 'editor only',
    'live': 'live (works in game)',          # (1.6) gimmick elements the generic stage reads
    'code': 'stage code only',              # (1.6) ... and those only a stage's own code reads
}


class SceneError(Exception):
    pass


def kind(nid):
    return nid.split(':', 1)[0]


def key(nid):
    return nid.split(':', 1)[1]


def empty():
    return {'version': VERSION, 'parent': {}, 'bone': {}, 'groups': {}, 'labels': {}, 'hidden': [], 'locked': [],
            'order': [], 'hidden_groups': None,         # (1.10) View > Hide by group (groups.py; (1.12) None: the defaults)
            'view': {},                                 # (1.11) the editor's view of the stage: Smashville's guest set,
                                                        # the course layout shown (layouts.py); never written to it
            'builder': {}}                              # (1.15) the Stage Builder's items (builder.py)


# ---------------------------------------------------------------- ids <-> the editor's selections
def node_of(doc, sel):
    """the node a selection is (a line / point: its collision)"""
    if not sel:
        return None
    k = sel[0]
    lv = doc.lvd
    try:
        if k == 'part':
            return 'part:' + sel[1]
        if k in ('collision', 'line', 'vertex'):
            return 'col:' + lv.collisions[sel[1]].name
        if k in POINT_KINDS:
            return '%s:%d' % (k, sel[1])
        if k == 'group':
            return 'group:' + sel[1]
    except (IndexError, TypeError):
        return None
    return None


def sel_of(doc, nid):
    """the editor's selection of a node (None for a node that isn't there)"""
    k, v = kind(nid), key(nid)
    if k == 'part':
        return ('part', v) if v in doc.parts else None
    if k == 'col':
        ci = col_index(doc, v)
        return ('collision', ci) if ci is not None else None
    if k in POINT_KINDS:
        i = int(v)
        return (k, i) if i < len(_items(doc, k)) else None
    if k == 'group':
        return ('group', v) if v in doc.scene.data['groups'] else None
    return None


def col_index(doc, name):
    for i, c in enumerate(doc.lvd.collisions):
        if c.name == name:
            return i
    return None


def _items(doc, k):
    lv = doc.lvd
    return {'spawn': lv.spawns, 'respawn': lv.respawns, 'camera': lv.camera, 'blast': lv.blast, 'item': lv.items,
            'dmg': lv.damage, 'shape': lv.shapes, 'gpt': lv.points}[k]


def all_ids(doc):
    """every node, in the stage's own order (parts, collisions, spawns, respawns, boxes, item spawners, groups)"""
    out = ['part:' + n for n in doc.parts]
    out += ['col:' + c.name for c in doc.lvd.collisions]
    for k in POINT_KINDS:
        out += ['%s:%d' % (k, i) for i in range(len(_items(doc, k)))]
    out += ['group:' + g for g in doc.scene.data['groups']]
    return out


# ---------------------------------------------------------------- collision in world space
def col_offset(c):
    """(dx, dy) a collision's points are relative to: a rigged collision's start (use_start), else (0, 0)"""
    if C.rigged(c) and c.use_start:
        return float(c.start[0]), float(c.start[1])
    return 0.0, 0.0


def col_world(c):
    dx, dy = col_offset(c)
    return [[v[0] + dx, v[1] + dy] for v in c.verts]


def set_col_world(c, pts):
    dx, dy = col_offset(c)
    c.verts = [[float(x) - dx, float(y) - dy] for x, y in pts]
    C.refresh_ledges(c)


def bone_rest(part, bone=None):
    """(index, name, world 4x4) of a part's bone at rest (its first when bone is None or not found)"""
    bones = part.bones()
    if not bones:
        return None
    ws = FM.bone_worlds(bones)
    i = 0
    if bone:
        for k, b in enumerate(bones):
            if b.name == bone:
                i = k
                break
    return i, bones[i].name, ws[i]


def bindable(part):
    """a part a collision can be bound to in the game's way: an animated (dyr_) folder with a skeleton"""
    return part is not None and part.dynamic and bool(part.files.get('model.vbn')) and bool(part.bones())


def bind(c, part, bone=None, pts=None):
    """the collision written as bound to the part (Kongo Jungle 64's moving platforms): rig flag, link = the folder,
    points relative to the bone's rest position (use_start), the bone and its index when it isn't the first. (1.13)
    pts: its points (world; default: where they are). A bone whose rest is turned or scaled (rest_turned: the game
    turns / scales the points by it) gets its points stored un-turned by that rest, so the game draws them where they
    are"""
    pts = col_world(c) if pts is None else pts
    i, name, w = bone_rest(part, bone)
    c.flags[L.FLAG_RIG] = 1
    c.subname = part.name
    c.use_start = 1
    c.start = [float(w[0, 3]), float(w[1, 3]), 0.0]
    c.bone, c.unk3 = (name, i) if i > 0 else ('', -1)
    a, b, c_, d, tx, ty = game_transform(w)
    if abs(a - 1) > 1e-6 or abs(d - 1) > 1e-6 or abs(b) > 1e-6 or abs(c_) > 1e-6:
        inv = np.linalg.inv(np.array([[a, b], [c_, d]]))
        rel = (np.asarray(pts, dtype=np.float64).reshape(-1, 2) - [tx, ty]) @ inv.T
        c.verts = [[float(x), float(y)] for x, y in rel]
        C.refresh_ledges(c)
        return
    set_col_world(c, pts)


def out_of_plane(m, eps=1e-9):
    """(1.13) whether the 4x4 turns things out of the fighters' plane (about x or y)"""
    m = np.asarray(m, dtype=np.float64)
    return max(abs(m[2, 0]), abs(m[2, 1]), abs(m[0, 2]), abs(m[1, 2])) > eps * max(1.0, abs(m[:3, :3]).max())


def planar(m, centre=(0.0, 0.0, 0.0)):
    """(1.13) the part of a 4x4 that a 2D thing (collision, a point, a shape) takes: its even scale, its turn about the
    view axis (z) and where it puts `centre`; a 4x4 that keeps to the plane is itself"""
    m = np.asarray(m, dtype=np.float64)
    if not out_of_plane(m):
        return m
    lin = m[:3, :3]
    s = abs(np.linalg.det(lin)) ** (1.0 / 3.0)
    phi = math.atan2(lin[1, 0] - lin[0, 1], lin[0, 0] + lin[1, 1])
    out = np.eye(4)
    out[0, 0], out[0, 1], out[1, 0], out[1, 1] = s * math.cos(phi), -s * math.sin(phi), s * math.sin(phi), \
        s * math.cos(phi)
    c = np.r_[np.asarray(centre, dtype=np.float64)[:3], 1.0]
    to = m @ c
    out[:2, 3] = to[:2] - out[:2, :2] @ c[:2]
    return out


def bound_part(doc, c):
    """the part a collision follows in game (Sm4shCloneTool 2.5's stage motion): a rigged collision whose link (its
    subname, whole) is a model folder of the stage with a skeleton, or None"""
    if not C.rigged(c):
        return None
    part = doc.parts.get(c.subname or '')
    if bindable(part):
        return part
    from . import stage as ST                        # (1.12) the stages' own links: NAME__TAG__, NAME__BoneNN__, dyr_
    ln = ST.link_name(c.subname)
    for n in (ln, 'dyr_' + ln, ln[4:] if ln.startswith('dyr_') else None, 'dyr_' + ln + '_set'):
        p = doc.parts.get(n) if n else None
        if bindable(p) or (p is not None and p.files.get('model.vbn') and p.bones() and p.animation() is not None):
            return p
    return None


BONE_TAG = re.compile(r'__Bone(\d+)__', re.I)


def game_joint(c):
    """the joint the game follows: the collision's joint index (lvd unk3, the link's +0xA0), (1.12) else the bone its
    link names (NAME__BoneNN__), the first otherwise"""
    if int(c.unk3) >= 0:
        return int(c.unk3)
    m = BONE_TAG.search(c.subname or '')
    return int(m.group(1)) if m else 0


def game_transform(world):
    """(a, b, c, d, tx, ty): the 2D transform the game gives a bound collision's points from its joint's world matrix
    (4x4, column vectors), as Sm4shCloneTool 2.5's stage motion and the game's joint-follow object compute it: position
    the translation, rotation atan2(m10, m00), scale |column 0| and |column 1| (3D lengths); a point p goes to
    position + R(rotation) (scale x p)"""
    m = np.asarray(world, dtype=np.float64)
    rot = math.atan2(m[1, 0], m[0, 0])
    sx, sy = float(np.linalg.norm(m[:3, 0])), float(np.linalg.norm(m[:3, 1]))
    cs, sn = math.cos(rot), math.sin(rot)
    return cs * sx, -sn * sy, sn * sx, cs * sy, float(m[0, 3]), float(m[1, 3])


def apply_2d(t, pts):
    a, b, c_, d, tx, ty = t
    return [(tx + a * x + b * y, ty + c_ * x + d * y) for x, y in pts]


def game_points(c, part, frame=0, loop=True, anim=None, bones=None):
    """a bound collision's points where the game puts them at frame (its part's animation played as the game plays it:
    (1.5) looping every frame count - 1 frames, render.motion_frame), or None when the game doesn't move it (no
    skeleton, a joint it doesn't have); a collision not bound is None too"""
    if part is None:
        return None
    bones = part.bones() if bones is None else bones
    j = game_joint(c)
    if not bones or j >= len(bones):
        return None
    anim = part.animation() if anim is None else anim
    f = 0
    if anim is not None and anim.frames:
        from .render import motion_frame
        f = motion_frame(frame, anim.frames, loop)
    w = FM.bone_worlds(bones, anim, f)[j]
    return apply_2d(game_transform(w), [(float(v[0]), float(v[1])) for v in c.verts])


def rest_turned(part, c):
    """(degrees, sx, sy) of the bone's rest the game applies to the points, when it isn't (0, 1, 1); else None"""
    bones = part.bones() if part is not None else []
    j = game_joint(c)
    if not bones or j >= len(bones):
        return None
    a, _b, c_, d, _tx, _ty = game_transform(FM.bone_worlds(bones)[j])
    deg = math.degrees(math.atan2(c_, a))
    sx, sy = math.hypot(a, c_), math.hypot(_b, d)
    if abs(deg) < 0.01 and abs(sx - 1) < 1e-4 and abs(sy - 1) < 1e-4:
        return None
    return deg, sx, sy


def unbind(c):
    """the collision written as a plain, still collision (its points where they are)"""
    pts = col_world(c)
    c.flags[L.FLAG_RIG] = 0
    c.use_start = 0
    c.start = [0.0, 0.0, 0.0]
    c.bone, c.unk3 = '', -1
    c.subname = c.name[4:] if c.name.startswith('COL_') else c.name
    set_col_world(c, pts)


def transform_points(m, pts):
    a = np.asarray(pts, dtype=np.float64).reshape(-1, 2)
    q = np.c_[a, np.zeros(len(a))] @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
    return [[float(x), float(y)] for x, y in q[:, :2]]


def transform_collision(c, m):
    """the collision's points moved by the 4x4 m in world space (z = 0); its lines keep their sides"""
    set_col_world(c, transform_points(m, col_world(c)))
    C.refresh_normals(c)
    C.refresh_ledges(c)


# ---------------------------------------------------------------- the tree
class Scene:
    def __init__(self, data=None):
        self.data = empty()
        if data:
            self.load(data)

    def load(self, data):
        d = empty()
        for k in d:
            if k in data and isinstance(data[k], type(d[k])):
                d[k] = copy.deepcopy(data[k])
        self.data = d

    def state(self):
        return copy.deepcopy(self.data)

    def to_json(self):
        d = copy.deepcopy(self.data)
        d['hidden'] = sorted(set(d['hidden']))
        d['locked'] = sorted(set(d['locked']))
        return d

    # ---- queries
    def parent(self, nid):
        return self.data['parent'].get(nid)

    def ancestors(self, nid):
        out, seen = [], set()
        p = self.parent(nid)
        while p and p not in seen:
            out.append(p)
            seen.add(p)
            p = self.parent(p)
        return out

    def children(self, doc, nid):
        ids = all_ids(doc)
        kids = [i for i in ids if self.parent(i) == nid]
        return self._ordered(kids, ids)

    def roots(self, doc):
        ids = all_ids(doc)
        have = set(ids)
        return self._ordered([i for i in ids if self.parent(i) not in have], ids)

    def _ordered(self, kids, ids):
        order = {n: k for k, n in enumerate(self.data['order'])}
        nat = {n: k for k, n in enumerate(ids)}
        return sorted(kids, key=lambda n: (order.get(n, 10 ** 6 + nat.get(n, 0)), nat.get(n, 0)))

    def descendants(self, doc, nid):
        out = []
        for k in self.children(doc, nid):
            out.append(k)
            out += self.descendants(doc, k)
        return out

    def hidden(self, nid):
        """hidden itself or under a hidden node"""
        h = set(self.data['hidden'])
        return nid in h or any(a in h for a in self.ancestors(nid))

    def locked(self, nid):
        lk = set(self.data['locked'])
        return nid in lk or any(a in lk for a in self.ancestors(nid))

    def label(self, doc, nid):
        k, v = kind(nid), key(nid)
        if nid in self.data['labels']:
            return self.data['labels'][nid]
        if k == 'group':
            return self.data['groups'].get(v, v)
        if k in ('spawn', 'respawn'):
            return '%s %d' % (k.capitalize(), int(v) + 1)
        if k == 'camera':
            return 'Camera box' if v == '0' else 'Camera box %d' % (int(v) + 1)
        if k == 'blast':
            return 'Blast zone' if v == '0' else 'Blast zone %d' % (int(v) + 1)
        if k == 'item':
            return 'Item spawner %d' % (int(v) + 1)
        if k in GIMMICK_KINDS:
            return GM.label(k, _items(doc, k)[int(v)])
        return v

    def can_parent(self, doc, child, parent):
        """(ok, why not) for making child a child of parent (None: the top level)"""
        ck = kind(child)
        if ck not in CHILDREN:
            return False, 'the %s belongs to the whole stage: it stays at the top level' % KIND_TITLES.get(ck, ck)
        if parent is None:
            return True, ''
        pk = kind(parent)
        if pk not in PARENTS:
            return False, 'a %s can\'t have children (models, collisions and groups can)' % KIND_TITLES.get(pk, pk)
        if parent == child or parent in self.descendants(doc, child):
            return False, 'a node can\'t be put under itself or one of its own children'
        if sel_of(doc, parent) is None:
            return False, '%s is not in the stage' % parent
        return True, ''

    # ---- what a link means in game
    def status(self, doc, nid):
        """(code, explanation): 'root' (no parent: written as it is), 'bound', 'baked' or 'editor'"""
        k = kind(nid)
        if k == 'group':
            return 'editor', 'A group is the editor\'s own: the game has nothing like it (its children are written ' \
                             'where they are).'
        if k in GIMMICK_KINDS:
            code, text = GM.status(k, _items(doc, k)[int(key(nid))])
            if self.parent(nid) is not None:
                text += ' Under %s in the editor (attached): it moves, turns and is deleted with it there, and is written ' \
                        'where it is.' % self.label(doc, self.parent(nid))
                up = next((a for a in self.ancestors(nid) if kind(a) == 'part'), None)
                pp = doc.parts.get(key(up)) if up else None
                if pp is not None and (pp.dynamic or getattr(pp, 'stage_pose', None)):
                    text += (' %s moves in game, but a gimmick doesn\'t follow a bone: Sm4shCloneTool 2.10 makes its '
                             'ladders, springs, water and hazards once, where they are written (the model\'s rest '
                             'place).' % key(up))
            return code, text
        p = self.parent(nid)
        if k == 'part':                                  # (1.9) placed and posed by the stage's own code
            from . import placement as PL
            why = PL.code_placed(doc).get(key(nid))
            if why:
                return 'code', ('Placed by the stage\'s own code: %s. Its files don\'t say where it is, so the editor '
                                'hides it by default (Show it to see it in its rest pose, at its skeleton\'s rest '
                                'place). On a stage clone the game\'s generic stage draws it there: delete it, or '
                                'animate it with keys.' % why)
        if p is None or sel_of(doc, p) is None:
            return 'root', 'Written as it is.'
        pk = kind(p)
        if pk == 'group':
            above = [a for a in self.ancestors(nid) if kind(a) != 'group']
            if not above:
                return 'editor', 'In a group: only the editor groups them; written where it is.'
            p, pk = above[0], kind(above[0])
        part = doc.parts.get(key(p)) if pk == 'part' else None
        if k == 'col':
            c = doc.lvd.collisions[col_index(doc, key(nid))]
            if part is not None and bindable(part) and C.rigged(c) and c.subname == part.name:
                bones = part.bones()
                j = game_joint(c)
                bone = bones[j].name if j < len(bones) else '(none: joint %d)' % j
                text = ('Bound to %s (bone %s) in the collision file, as the game\'s own moving platforms are. In game '
                        'it moves with that bone (Sm4shCloneTool 2.5\'s stage motion, built into the project\'s '
                        'executable outputs: rebuild the project once with it): the bone\'s place, rotation and scale '
                        'every frame, and it carries whoever stands on it.' % (part.name, bone))
                if j >= len(bones):
                    text += ' Its joint index is past the part\'s bones: the game leaves it where it was saved.'
                turned = rest_turned(part, c)
                if turned:
                    text += (' The bone\'s rest is turned %.1f degrees / scaled %.2f x %.2f: the game applies it to the '
                             'points too, so in game it sits turned / scaled that way (the timeline shows it).' % turned)
                return 'bound', text
            what = 'a still model' if part is not None else 'another collision'
            return 'baked', ('Moves with %s in the editor; written where it is (%s can\'t move collision in game).'
                             % (self.label(doc, p), what))
        if k == 'part':
            extra = ' It doesn\'t follow that model\'s animation in game.' if part is not None and part.dynamic else ''
            return 'baked', ('Moves with %s in the editor; its vertices are written where they are: the stage\'s '
                             'model list has no parent, so in game it is a separate model.%s'
                             % (self.label(doc, p), extra))
        if k in ('spawn', 'respawn', 'item'):
            extra = ' Spawns don\'t move with a moving model in game.' if part is not None and part.dynamic else ''
            return 'baked', ('Moves with %s in the editor; written where it is (a fixed point in game).%s'
                             % (self.label(doc, p), extra))
        return 'baked', 'Written where it is.'

    # ---- keeping it in step with the stage
    def rename(self, old, new):
        d = self.data
        if old == new:
            return
        for m in (d['parent'], d['bone'], d['labels']):
            if old in m:
                m[new] = m.pop(old)
        for k in list(d['parent']):
            if d['parent'][k] == old:
                d['parent'][k] = new
        for lst in (d['hidden'], d['locked'], d['order']):
            for i, n in enumerate(lst):
                if n == old:
                    lst[i] = new

    def removed(self, doc, nid):
        """a node taken out of the stage: its children go to its parent"""
        d = self.data
        up = d['parent'].get(nid)
        for k in list(d['parent']):
            if d['parent'][k] == nid:
                if up is None:
                    del d['parent'][k]
                else:
                    d['parent'][k] = up
        self._drop(nid)

    def _drop(self, nid):
        d = self.data
        for m in (d['parent'], d['bone'], d['labels']):
            m.pop(nid, None)
        for lst in ('hidden', 'locked', 'order'):
            d[lst] = [n for n in d[lst] if n != nid]

    def shifted(self, k, gone):
        """item `gone` of a kind of points deleted: the later ones' ids move down one"""
        self._drop('%s:%d' % (k, gone))
        ren = {}
        d = self.data
        names = set(d['parent']) | set(d['parent'].values()) | set(d['labels']) | set(d['hidden']) | \
            set(d['locked']) | set(d['order'])
        for n in names:
            if n and kind(n) == k and int(key(n)) > gone:
                ren[n] = '%s:%d' % (k, int(key(n)) - 1)
        for old in sorted(ren, key=lambda n: int(key(n))):
            self.rename(old, ren[old])

    def sync(self, doc):
        """drops what is no longer in the stage, and puts a rigged collision not placed yet under its part"""
        have = set(all_ids(doc))
        d = self.data
        for n in list(d['parent']):
            if n not in have:
                self._drop(n)
            elif d['parent'][n] not in have:
                del d['parent'][n]
        for lst in ('hidden', 'locked', 'order'):
            d[lst] = [n for n in d[lst] if n in have]
        for m in ('bone', 'labels'):
            for n in list(d[m]):
                if n not in have:
                    del d[m][n]
        for c in doc.lvd.collisions:
            nid = 'col:' + c.name
            if nid in d['parent'] or not C.rigged(c):
                continue
            part = _link_part(doc, c)
            if part is not None:
                d['parent'][nid] = 'part:' + part.name

    def derive(self, doc):
        """a stage without a saved tree: flat, the rigged collisions under their parts"""
        self.sync(doc)


def _link_part(doc, c):
    from . import stage as ST
    ln = ST.link_name(c.subname)
    return doc.parts.get(ln) or doc.parts.get('dyr_' + ln) or next(
        (p for p in doc.parts.values() if c.bone and c.bone in {b.name for b in p.bones()}), None)


def world_point(doc, nid):
    """a node's own place (x, y) on the plane, for the panel's "relative to its parent": a part's first bone at rest
    (else its middle), a collision's first point, a point's position, a box's middle"""
    k, v = kind(nid), key(nid)
    if k == 'part':
        p = doc.parts.get(v)
        if p is None:
            return None
        r = bone_rest(p)
        if r is not None and np.abs(r[2][:3, 3]).max() > 1e-6:
            return float(r[2][0, 3]), float(r[2][1, 3])
        try:
            from . import render as RD
            lo, hi = RD.PartModel(p).bounds()
            if np.isfinite(lo).all():
                return float((lo[0] + hi[0]) / 2), float((lo[1] + hi[1]) / 2)
        except Exception:      # noqa: BLE001
            pass
        return 0.0, 0.0
    if k == 'col':
        ci = col_index(doc, v)
        if ci is None:
            return None
        w = col_world(doc.lvd.collisions[ci])
        return (w[0][0], w[0][1]) if w else None
    if k in ('spawn', 'respawn'):
        pt = _items(doc, k)[int(v)]
        return float(pt.x), float(pt.y)
    if k in ('camera', 'blast'):
        b = _items(doc, k)[int(v)]
        return (b.left + b.right) / 2, (b.top + b.bottom) / 2
    if k == 'item':
        it = doc.lvd.items[int(v)]
        pts = [p for s in it.sections for p in s.points]
        return (float(pts[0][0]), float(pts[0][1])) if pts else None
    if k in GIMMICK_KINDS:
        return GM.center(k, _items(doc, k)[int(v)])
    return None


def relative(doc, nid):
    """(dx, dy) of a node from its parent's own place, or None (no parent, a group)"""
    p = doc.scene.parent(nid)
    while p is not None and kind(p) == 'group':
        p = doc.scene.parent(p)
    if p is None:
        return None
    a, b = world_point(doc, nid), world_point(doc, p)
    if a is None or b is None:
        return None
    return a[0] - b[0], a[1] - b[1]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])
