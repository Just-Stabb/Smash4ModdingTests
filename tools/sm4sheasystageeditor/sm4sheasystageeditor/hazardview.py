"""(1.11) The stage's hazards drawn with what they hit / take hits with and where they go: the shapes and paths a
stage's code makes, read from its files and from its code (as traced), each in its group of View > Hide by group
("Hazards: hit / hurt shapes", "Hazards: paths").

- **Smashville's balloons** (`dyr_BalloonA..C_set`): flown by their own animation (their world matrix is the identity:
  the balloon code 0x025CDDB4 sets it, 0x03159248), so their **flight path** is their root bone's over that animation;
  each takes hits with a gimmick (0x025CDBE8: 0x03133A8C(0, 0, 2, 1), one shape 0x03133FF0): a **sphere of radius
  params +0x90 at params +0x8C above the balloon** (its `XVillage_stdat.bin` words after the guest sets: 3.0 and 10.0;
  with a battle setting (0x025CDB68: settings +0x6C and 0x03010124(0xE)) a capsule from the balloon up to +0x8C).
- **Kongo Jungle 64's barrels** (any `NAME_move_set` with `NAME_set` / `NAME_in_set`, copied ones too): the barrel goes
  where `NAME_move_set`'s joint 0 goes (0x023EE39C): its **path** is that joint over its animation; its **capture
  area** (Kongo Jungle 64's data +0xB8 / +0xBC: 15 x 15, or a 1.8 barrel rectangle's size) is drawn round it now.
- **Hyrule Castle 64's tornado** (the stage itself, its `Hyrule64_f_stdat.bin`): its 4 **path segments** and the
  **catch area** (the triangle at each segment's start), as its deserializer reads them (gimmicks.hyrule_tornado).
- **Moving platforms**: a part with collision bound to it (the scene's bound links): its bound joint's **path** over
  its animation.
- **Conveyors**: Mario Maker's `Conveyor` rectangles: a **direction** both ways (its code picks one at random a match,
  0x0248A7F8).

Everything here is in the world's x / y (the fighters' plane), at the frame shown."""
import math

import numpy as np

from . import formats as FM
from . import gimmicks as GM
from . import render as RD

SHAPES, PATHS, GROUNDS = 'hz:shapes', 'hz:paths', 'hz:grounds'
GROUPS = [(SHAPES, 'Hazards: hit / hurt shapes (from the stage\'s code)'),
          (PATHS, 'Hazards: paths and directions (from the stage\'s code)'),
          (GROUNDS, 'Collision the stage\'s code makes (emulated)')]
BARREL_CAPTURE = (15.0, 15.0)           # Kongo Jungle 64's barrel data +0xB8 / +0xBC
BALLOONS = ('dyr_BalloonA_set', 'dyr_BalloonB_set', 'dyr_BalloonC_set')
PATH_SAMPLES = 64


class _Bones:
    def __init__(self, part):
        self.bones = part.bones()
        self.anim = part.animation()
        sp = getattr(part, 'stage_pose', None)
        self.place = np.array(sp['matrix'], dtype=np.float64) if sp and sp.get('matrix') else None

    @property
    def frames(self):
        return self.anim.frames if self.anim is not None else 0

    def world(self, frame, joint=0):
        if not self.bones:
            return None
        f = RD.motion_frame(frame, self.anim.frames, True) if self.anim is not None else 0
        w = FM.bone_worlds(self.bones, self.anim, f)
        if joint >= len(w):
            return None
        m = w[joint]
        if self.place is not None:
            m = self.place @ m
        return float(m[0, 3]), float(m[1, 3])


_CACHE = {}


def _bones(part):
    key = (part.name, id(part.files.get('model.vbn')), tuple(sorted((k, len(v)) for k, v in part.anims.items())),
           id(getattr(part, 'stage_pose', None)))
    hit = _CACHE.get(part.name)
    if hit is None or hit[0] != key:
        try:
            hit = (key, _Bones(part))
        except Exception:           # noqa: BLE001
            hit = (key, None)
        _CACHE[part.name] = hit
    return hit[1]


def _path(b, joint=0):
    hit = getattr(b, '_paths', {}).get(joint)
    if hit is not None:
        return hit
    b._paths = getattr(b, '_paths', {})
    b._paths[joint] = out = _path_of(b, joint)
    return out


def _path_of(b, joint):
    n = b.frames
    if n <= 1:
        return []
    step = max(1.0, (n - 1) / PATH_SAMPLES)
    out, f = [], 0.0
    while f <= n - 1:
        p = b.world(f, joint)
        if p is not None:
            out.append(p)
        f += step
    return out


def _circle(x, y, r, n=24):
    return [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _rect(cx, cy, w, h):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def _balloon_values(doc):
    """(height, radius) of a balloon's hurt sphere: Smashville's stdat words +0x8C / +0x90 (the words after its guest
    sets), else the game's file's 10.0 / 3.0"""
    raw = doc.files.get('param/%s_stdat.bin' % doc.name)
    try:
        tk = GM.stdat_tokens(raw)
        i = 0
        while tk[i][0] != 0x20:
            i += 1
        i += 1 + 5 * tk[i][1]
        for _ in range(2):
            m = tk[i][1]
            i += 1
            for _ in range(m):
                i += 1 + tk[i][1]
        return float(tk[i + 2][1]), float(tk[i + 3][1])
    except Exception:               # noqa: BLE001
        return 10.0, 3.0


def items(doc, frame=0, bound=None):
    """[{'group', 'kind', 'pts', 'closed', 'label', 'owner'}] of what to draw at the frame; bound: {part name: joint}
    of the parts with bound collision (scene.py's links), else found here"""
    out = []
    parts = doc.parts
    # Smashville's balloons
    if any(b in parts for b in BALLOONS):
        h, r = _balloon_values(doc)
        for n in BALLOONS:
            p = parts.get(n)
            b = _bones(p) if p is not None else None
            if b is None:
                continue
            path = _path(b)
            if len(path) > 1:
                out.append({'group': PATHS, 'kind': 'path', 'pts': path, 'closed': False,
                            'label': '%s flight' % n[4:-4], 'owner': n})
            at = b.world(frame)
            if at is not None:
                out.append({'group': SHAPES, 'kind': 'hurt', 'pts': _circle(at[0], at[1] + h, r), 'closed': True,
                            'label': '%s (takes hits)' % n[4:-4], 'owner': n})
    # barrels: NAME_move_set with NAME_set
    lv = doc.lvd
    brl = {GM.hazard_name(e): e for e in lv.shapes if GM.tag_code(e) and GM.tag_code(e)[0] == 'BRL'}
    for n, p in parts.items():
        if not n.endswith('_move_set'):
            continue
        stem = n[:-len('_move_set')]
        if stem + '_set' not in parts:
            continue
        b = _bones(p)
        if b is None:
            continue
        path = _path(b)
        if len(path) > 1:
            out.append({'group': PATHS, 'kind': 'path', 'pts': path, 'closed': False,
                        'label': '%s path' % stem[4:] if stem.startswith('dyr_') else stem, 'owner': n})
        at = b.world(frame)
        if at is not None:
            w, hh = BARREL_CAPTURE
            e = brl.get(stem)
            if e is not None:
                w, hh = e.shape.v[1] - e.shape.v[0], e.shape.v[3] - e.shape.v[2]
            out.append({'group': SHAPES, 'kind': 'catch', 'pts': _rect(at[0], at[1], w, hh), 'closed': True,
                        'label': 'barrel capture', 'owner': n})
    # Hyrule Castle 64's own tornado (the stage's stdat; a clone's is its _tag_TW points, drawn with the gimmicks)
    raw = doc.files.get('param/%s_stdat.bin' % doc.name)
    if raw and all(t in parts for t in GM.TORNADO_PARTS) and not GM.tornado_segments(lv):
        try:
            t = GM.hyrule_tornado(raw)
        except Exception:           # noqa: BLE001
            t = None
        if t:
            for k, s in enumerate(t['segments']):
                out.append({'group': PATHS, 'kind': 'arrow', 'pts': [(s[0], s[1]), (s[2], s[3])], 'closed': False,
                            'label': 'tornado path %d' % (k + 1), 'owner': 'dyr_twister_set'})
                a = t['area']
                out.append({'group': SHAPES, 'kind': 'catch',
                            'pts': [(s[0] + a[0], s[1] + a[1]), (s[0] + a[2], s[1] + a[3]),
                                    (s[0] + a[4], s[1] + a[5])], 'closed': True,
                            'label': 'tornado catch area' if k == 0 else '', 'owner': 'dyr_twister_set'})
    # moving platforms: their bound joint's path
    if bound is None:
        bound = {}
        from . import scene as SC
        for c in lv.collisions:
            part = SC.bound_part(doc, c)
            if part is not None:
                bound[part.name] = SC.game_joint(c)
    for n, j in sorted(bound.items()):
        p = parts.get(n)
        if p is None or n.endswith('_move_set') or n in BALLOONS:
            continue
        b = _bones(p)
        if b is None:
            continue
        path = _path(b, j)
        if len(path) > 1 and max(math.dist(path[0], q) for q in path) > 1.0:
            out.append({'group': PATHS, 'kind': 'path', 'pts': path, 'closed': False,
                        'label': '%s path' % n, 'owner': n})
    # Mario Maker's conveyors: both ways (its code picks one at random)
    for e in lv.shapes:
        if 'Conveyor' in (e.subname or '') and e.shape.type == 3 and not GM.tag_code(e) == ('CNV',):
            if GM.tag_code(e) and GM.tag_code(e)[0] == 'CNV':
                continue
            l, r, b_, t_ = e.shape.v
            cy = (b_ + t_) / 2
            out.append({'group': PATHS, 'kind': 'both', 'pts': [(l + (r - l) * 0.2, cy), (r - (r - l) * 0.2, cy)],
                        'closed': False, 'label': '', 'owner': e.subname})
    # (1.14) the collision the stage's own code makes (75m's lifts ...), where its emulated code has it at the frame
    tr = getattr(doc, 'preview_track', None)
    if tr is not None and not getattr(doc, 'clone', None):
        for i, pts in enumerate(tr.ground_at(frame)):
            if len(pts) >= 2:
                out.append({'group': GROUNDS, 'kind': 'ground', 'pts': pts, 'closed': False,
                            'label': '', 'owner': ''})
    return out
