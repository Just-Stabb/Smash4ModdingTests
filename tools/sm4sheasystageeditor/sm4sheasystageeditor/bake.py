"""(1.16) The stage's code baked into its parts, for a stage clone (which runs the game's generic stage: no forms).

From the preview track (stagesim.Track) over one cycle (forms.bake_window; the forms switched off in the Forms panel
left out, the frames played as the playback plays them):
- **place**: each model the code moves becomes 1.5 keys on its skeleton's root bone(s) (a still model gets a one-bone
  skeleton at the origin first, as Animate with keys does; an stc_ folder becomes dyr_): the bone's world = the track's
  world matrix x its rest (position / rotation / uniform scale decomposed; rotation as the skeleton's Rz Ry Rx
  degrees), a key where the matrix changes and one on the frame before (so the interpolation is the recorded motion,
  frame by frame);
- **shown**: 1.9 visibility keys on every mesh of it (all off = hidden), on the same clock (Sm4shCloneTool 2.8 plays
  the .omo and the model.mta together);
- **copies** the code makes (MarioU's blocks, the icicles ...): the folder duplicated per copy (`<name>_c2_set` ...),
  each baked;
- **the lvd record** the code switches (camera range, blast zone, collisions: Castle Siege's rooms, MarioU's areas,
  Pokemon Stadium 2's types): general points `_tag_FRS0000` (x the cycle's frames, y the count) and `_tag_FRSnnnn` (x
  the frame, y the record) in the collision file, which Sm4shCloneTool 2.12 (stage_forms) switches in game with the
  game's own calls (0x0314AF98, 0x0314BC84, 0x0314B054).

Not baked (left as they are, reported): parts with an animation of their own (the bake would have to merge the
track's place into its root's keys: their .omo plays as in the files), parts whose skeleton is scaled unevenly at rest,
the random order beyond the recorded one (the seed's), hit / break / landing reactions, the stage's effects and
sounds.
"""
import copy
import math

import numpy as np

from . import formats as FM
from . import forms as FO
from . import keyframes as KF
from . import stage as ST

TAG = 'FRS'
MAX_BAKE = 32766                 # the model.mta's visibility keys hold their frame in 16 signed bits


class BakeError(Exception):
    pass


def quat_of(r):
    """quaternion (x, y, z, w) of a rotation matrix"""
    m = r
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        return ((m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s)
    if m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        return (0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s)
    if m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        return ((m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s)
    s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
    return ((m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s)


def euler_of(r):
    """(rx, ry, rz) radians with r = Rz(rz) Ry(ry) Rx(rx) (formats.euler_quat's order)"""
    sy = -r[2, 0]
    ry = math.asin(max(-1.0, min(1.0, sy)))
    if abs(sy) < 0.999999:
        rx = math.atan2(r[2, 1], r[2, 2])
        rz = math.atan2(r[1, 0], r[0, 0])
    else:
        rx = math.atan2(-r[1, 2], r[1, 1])
        rz = 0.0
    return rx, ry, rz


def decompose(m):
    """(t, rotation 3x3, scale (x, y, z)) of a 3 x 4 (or 4 x 4) world matrix = T R S (columns: R's x its scale); None
    when it can't be (sheared, mirrored, or flat on two axes or more). One axis flat (a scale of 0: a model the code
    flattens) is allowed: its rotation column made from the other two"""
    a = np.asarray(m, np.float64).reshape(-1, 4)[:3]
    t = a[:, 3]
    s = np.linalg.norm(a[:, :3], axis=0)
    zero = s < 1e-6
    if zero.sum() > 1 or not np.isfinite(a).all():
        return None
    r = np.zeros((3, 3))
    for k in range(3):
        if not zero[k]:
            r[:, k] = a[:, k] / s[k]
    if zero.any():
        k = int(np.argmax(zero))
        r[:, k] = np.cross(r[:, (k + 1) % 3], r[:, (k + 2) % 3])
    if np.abs(r.T @ r - np.eye(3)).max() > 2e-3 or np.linalg.det(r) < 0:
        return None
    return t, r, [float(x) for x in s]


def _world(p, q, s):
    return FM.trs(p, q, s)


def _unwrap(prev, cur):
    out = []
    for p, c in zip(prev, cur):
        while c - p > 180.0:
            c -= 360.0
        while c - p < -180.0:
            c += 360.0
        out.append(c)
    return out


def root_keys(bone, m):
    """(dpos, drot degrees, dscl) on a root bone so that its world = m x its rest world (formats.trs: T R S, the
    rest's rotation then the key's, the rest's scale times the key's: keyframes.local)"""
    w = np.eye(4)
    w[:3, :4] = np.asarray(m, np.float64).reshape(3, 4)
    q0 = FM.euler_quat(bone.rot)
    s0 = [float(v) for v in bone.scl]
    if any(abs(v) < 1e-9 for v in s0):
        return None
    d = decompose(w @ _world([float(v) for v in bone.pos], q0, s0))
    if d is None:
        return None
    t, r, s = d
    p0 = np.asarray(bone.pos, np.float64)
    r0 = FM.quat_mat(q0)
    rd = r0.T @ r
    rx, ry, rz = euler_of(rd)
    return ([float(v) for v in t - p0], [math.degrees(rx), math.degrees(ry), math.degrees(rz)],
            [s[k] / s0[k] for k in range(3)])


def _why_not(m, f):
    if decompose(m) is None:
        return 'its matrix at frame %d is sheared or mirrored (keys hold a turn, a move and a scale per axis)' % int(f)
    return ('its code scales it along axes its skeleton\'s root is turned from (frame %d: in the root\'s own frame that '
            'is a shear, which keys can\'t hold)' % int(f))


def frames_of(tr, doc, ents=None):
    """the recorded frames the bake plays, in order (one cycle, the forms switched off left out)"""
    ents = ents if ents is not None else FO.entries(doc, tr)
    w0, w1 = FO.bake_window(tr, ents)
    skip = FO.skip_spans(doc, ents)
    out = []
    for f in range(w0, w1):
        if any(a <= f < b for a, b in skip):
            continue
        out.append(f)
    if len(out) > MAX_BAKE:
        out = out[:MAX_BAKE]
    return out


def bake(ed):
    """the stage's track baked into its parts (one undo step): {'baked': [parts], 'copies': {part: [new folders]},
    'left': {part: why}, 'frames', 'window', 'schedule': [(frame, record)]}"""
    doc = ed.doc
    tr = getattr(doc, 'preview_track', None)
    if tr is None or not tr.frames:
        raise BakeError('the stage\'s own code hasn\'t run (no preview track): nothing to bake')
    ents = ed.forms()
    fr = frames_of(tr, doc, ents)
    if len(fr) < 2:
        raise BakeError('nothing left to bake (every form is switched off)')
    frs = np.asarray(fr, np.int64)
    L = len(fr)
    hidden = set(FO.hidden_parts(doc, ents))
    rep = {'baked': [], 'copies': {}, 'left': {}, 'frames': L, 'window': FO.bake_window(tr, ents), 'schedule': []}
    plan = []
    for name, copies in sorted(tr.parts().items()):
        p = doc.parts.get(name)
        if p is None or p.keyed:
            continue
        if not tr.moved(name) and len(copies) < 2:
            continue
        if not p.files.get('model.nud'):
            continue
        plan.append((name, copies))

    def go():
        for name, copies in plan:
            idx = [i for i, k in enumerate(tr.keys) if k[0] == name]
            targets = [name]
            for c in range(1, len(idx)):
                new = doc.unique_part_name(name.replace('_set', '') + '_c%d_set' % (c + 1) if name.endswith('_set')
                                           else name + '_c%d' % (c + 1))
                src = doc.parts[name]
                doc.parts[new] = ST.Part(new, copy.deepcopy(src.files), copy.deepcopy(src.anims),
                                         origin='copied from %s (a copy its stage\'s code makes)' % name)
                doc.parts[new].keys = None
                targets.append(new)
                rep['copies'].setdefault(name, []).append(new)
            for k, tgt in zip(idx, targets):
                ok, got = _bake_one(ed, tgt, tr, k, frs, L, tgt in hidden or name in hidden)
                if not ok:
                    rep['left'][tgt] = got
                else:
                    rep['baked'].append(got)
        v = doc.scene.data.setdefault('view', {})
        v['baked'] = sorted(set(v.get('baked', [])) | set(rep['baked']))    # (kept with the project: not code-placed)
        sched = _schedule(tr, frs)
        _write_schedule(doc, sched, L)
        rep['schedule'] = sched
        doc.scene.sync(doc)
    ed.edit('bake the stage\'s code into its parts', go)
    return rep


def _bake_one(ed, name, tr, k, frs, L, off):
    """(True, the part's name now) or (False, why not)"""
    doc = ed.doc
    p = doc.parts[name]
    mats = tr._mat_series(k, frs).astype(np.float64)
    shown = tr._shown_series(k, frs).astype(np.uint8)
    if off:
        shown[:] = 0
    # a flat matrix (a scale of 0: Kalos's Pokemon appearing from nothing) is drawn hidden (stagesim's rule): hidden
    # there, the nearest real matrix held
    m3 = mats.reshape(-1, 3, 4)[:, :, :3]
    ok = (np.linalg.norm(m3, axis=1) >= 1e-6).sum(axis=1) >= 2
    if not ok.any():
        return False, 'every matrix the track gives it is flat (placed from something the emulation doesn\'t make)'
    if not ok.all():
        shown[~ok] = 0
        idx = np.where(ok, np.arange(len(ok)), -1)
        idx = np.maximum.accumulate(idx)
        first = int(np.argmax(ok))
        idx[idx < 0] = first
        mats = mats[idx]
    own = p.animation()
    if own is not None or (p.files.get('model.mta') and not p.keyed):
        return _bake_merged(ed, name, own, mats, shown, frs, L)
    if any(KF.needs_skeleton(p)):
        KF.give_skeleton(p, (0.0, 0.0, 0.0))
    bones = p.bones()
    roots = [b for b in bones if b.parent < 0] or bones[:1]
    if not roots:
        return False, 'no skeleton could be made for it'
    anim = KF.new(L, 'loop', (0.0, 0.0, 0.0))
    change = [0] + [i for i in range(1, L) if not np.array_equal(mats[i], mats[i - 1])]
    want = sorted(set(change) | {i - 1 for i in change if i > 0})
    for b in roots:
        prev = None
        chans = {'pos': [], 'rot': [], 'scl': []}     # (built in order: KF.put re-sorts a list each key)
        for i in want:
            v = root_keys(b, mats[i])
            if v is None:
                return False, _why_not(mats[i], frs[i])
            dpos, drot, dscl = v
            if prev is not None:
                drot = _unwrap(prev, drot)
            prev = drot
            for ch, val in (('pos', dpos), ('rot', drot), ('scl', dscl)):
                chans[ch].append([int(i), [float(x) for x in val], 'linear'])
        KF.store(anim, b.name, create=True).update(chans)
    _vis_keys(anim, p, shown, L)
    new = _dyr(ed, name)
    p = doc.parts[new]
    p.keys = anim
    ed._anim_number(p)
    ed._rebake(p)
    return True, new


def _vis_keys(anim, p, shown, L):
    if shown.all():
        return
    sc = [0] + [i for i in range(1, L) if shown[i] != shown[i - 1]]
    vis = KF.store(anim, KF.VIS, create=True)
    for mesh in KF.mesh_names(p):
        vis[mesh] = [[int(i), [1.0 if shown[i] else 0.0], 'step'] for i in sc]


def _dyr(ed, name):
    new = KF.dyr_name(name)
    if new == name:
        return name
    if new in ed.doc.parts:
        new = ed.doc.unique_part_name(new)
    ed._rename(name, new)
    return new


def _bake_merged(ed, name, own, mats, shown, frs, L):
    """a part with an animation of its own (or a material animation): one .omo of L + 1 frames, every bone its own
    animation at the match's frame (the game loops it from the match's start), its root bone(s) placed by the track
    (root' = the track's matrix x the root's own); the visibility as a model.mta (a part with a material animation of
    its own and hidden at some frame: left, the two would have to be merged)"""
    import omo as O
    doc = ed.doc
    p = doc.parts[name]
    merged_mta = None
    by_scale = False
    if p.files.get('model.mta') and not shown.all():
        merged_mta = _merge_mta(p, shown, frs, L)
        # its model.mta swaps textures (a pattern the vendored writer doesn't write): kept as it is, on its own clock,
        # and the part hidden by its root's scale 0 in the .omo instead of visibility keys
        by_scale = merged_mta is None
    if any(KF.needs_skeleton(p)):
        if own is not None:
            return False, 'its animation has no skeleton to play on'
        KF.give_skeleton(p, (0.0, 0.0, 0.0))
    bones = p.bones()
    if not bones:
        return False, 'it has no skeleton'
    n = own.frames if own is not None else 1
    out = O.Omo.__new__(O.Omo)
    out.head = KF.HEAD
    out.frames = L + 1
    out.nodes = []
    hashes = [b.hash & 0xFFFFFFFF for b in bones]
    animated = {nd[1] for nd in own.nodes} if own is not None else set()
    for bi, b in enumerate(bones):
        h = hashes[bi]
        root = b.parent < 0
        if h not in animated and not root:
            continue
        rest = (tuple(float(v) for v in b.pos), tuple(FM.euler_quat(b.rot)), tuple(float(v) for v in b.scl))
        pos, rot, scl = [], [], []
        for k in range(L + 1):
            kk = k if k < L else 0
            g = (int(frs[kk]) % (n - 1)) if n > 1 else 0
            smp = own.sample(h, g) if h in animated else None
            pp, qq, ss = smp if smp is not None else rest
            if root:
                w = np.eye(4)
                w[:3, :4] = mats[kk].reshape(3, 4)
                d = decompose(w @ _world(pp, qq, ss))
                if d is None:
                    return False, _why_not(mats[kk], frs[kk])
                t, r, sc = d
                pp, qq, ss = tuple(t), tuple(quat_of(r)), tuple(sc)
                if by_scale and not shown[kk]:
                    ss = (0.0, 0.0, 0.0)
            pos.append(tuple(float(v) for v in pp))
            rot.append(tuple(float(v) for v in qq))
            scl.append(tuple(float(v) for v in ss))
        O.set_node(out, h, pos, rot, scl)
    new = _dyr(ed, name)
    p = doc.parts[new]
    p.anims = {a: b for a, b in p.anims.items() if not a.lower().endswith('.omo')}
    p.anims[KF.omo_name(p)] = out.encode()
    if merged_mta is not None:
        p.files['model.mta'] = merged_mta
    elif not shown.all() and not by_scale:
        anim = KF.new(L, 'loop')
        _vis_keys(anim, p, shown, L)
        p.files['model.mta'] = KF.bake_mta(anim, p)
    return True, new


def _merge_mta(p, shown, frs, L):
    """the part's own material animation played on the match's clock over the baked cycle (L + 1 frames: its curves
    repeated on its own length), with the bake's visibility (and its own) on every mesh; None: it swaps textures"""
    import mta
    try:
        own = mta.read(p.files['model.mta'])
    except Exception:               # noqa: BLE001
        return None
    n = L + 1
    g = [int(frs[k if k < L else 0]) for k in range(n)]
    mats = []
    for m in own['mats']:
        if m.get('pattern'):
            return None
        props = []
        for pr in m['props']:
            vals = pr['values']
            fc = max(1, len(vals))
            props.append(dict(name=pr['name'], values=[vals[x % fc] for x in g]))
        mats.append(dict(name=m['name'], hash=m['hash'], props=props))
    period = max(1, int(own['frames']))
    ownvis = {}
    for v in own['vis']:
        ks = sorted((int(f), int(st)) for f, st, _ in v['keys'])
        ownvis[v['name']] = ks
    vis = []
    for mesh in KF.mesh_names(p):
        out, prev = [], None
        ks = ownvis.get(mesh)
        for k in range(n):
            on = int(shown[k if k < L else 0])
            if on and ks:
                gg = g[k] % period
                st = ks[0][1]
                for f, s_ in ks:
                    if f <= gg:
                        st = s_
                on = 1 if st else 0
            if on != prev:
                out.append((k, on))
                prev = on
        vis.append((mesh, out))
    return mta.write(n, mats, rate=60, unk=KF.MTA_UNK, vis=vis)


def _schedule(tr, frs):
    """[(baked frame, lvd record)] where the live record changes (the first at 0)"""
    s = tr.lvd.get('record')
    if s is None or len(set(s.v)) < 2:
        return []
    out = []
    last = None
    for i, f in enumerate(frs):
        v = s.at(int(f))
        v = 0 if v is None else int(v)
        if v != last:
            out.append((i, v))
            last = v
    return out if len({v for _f, v in out}) > 1 else []


def baked(doc):
    """the parts a bake placed (the editor's notes: their .omo / keys carry the stage's code; never code-placed)"""
    try:
        return set(doc.scene.data.get('view', {}).get('baked', []))
    except AttributeError:
        return set()


def schedule_points(lv):
    return [e for e in lv.points if (e.subname or '').startswith('_tag_' + TAG)]


def _write_schedule(doc, sched, L):
    from . import gimmicks as GM
    lv = doc.lvd
    lv.points[:] = [e for e in lv.points if e not in schedule_points(lv)]
    if not sched:
        return
    lv.points.append(GM.new_point('_tag_%s0000' % TAG, float(L), float(len(sched)), 0.0, TAG, 0))
    for n, (f, r) in enumerate(sched, 1):
        lv.points.append(GM.new_point('_tag_%s%04d' % (TAG, n), float(f), float(r), 0.0, TAG, n))


def read_schedule(lv):
    """(cycle frames, [(frame, record)]) of a collision file's schedule points (None: none)"""
    pts = {(e.subname or '')[5:12]: e for e in schedule_points(lv)}
    head = pts.get(TAG + '0000')
    if head is None:
        return None
    out = []
    for n in range(1, int(round(float(head.y))) + 1):
        e = pts.get('%s%04d' % (TAG, n))
        if e is None:
            break
        out.append((int(round(float(e.x))), int(round(float(e.y)))))
    return int(round(float(head.x))), out


def describe(rep):
    s = 'baked the stage\'s code into %d part(s) over %d frames (recorded frames %d-%d)' % (
        len(rep['baked']), rep['frames'], rep['window'][0], rep['window'][1])
    if rep['copies']:
        s += '; copies made into folders: %s' % ', '.join('%s x%d' % (n, len(v) + 1) for n, v in rep['copies'].items())
    if rep['schedule']:
        s += '; lvd record schedule: %s (Sm4shCloneTool 2.12 switches it in game)' % ', '.join(
            'frame %d -> %d' % x for x in rep['schedule'][:8])
    if rep['left']:
        s += '; not baked: %s' % '; '.join('%s (%s)' % x for x in sorted(rep['left'].items()))
    return s
