#!/usr/bin/env python3
"""(2.1) FBX / COLLADA animations into a fighter: the readers, the convention found from the rest pose, the split into
the fighter's motion packs, and the import of such files through a build.

  python3 tools/sm4shclonetool/tests/anim_import_test.py WORK DATA [VFIGHTER] [VANILLA.rpx] [EXTRA_FIGHTER_DIR ...]

DATA: the fixtures' data folder (fighter/<name>/model/body/c00/model.vbn + motion/body/*.pac: every fighter that has
both); VFIGHTER: the vanilla fighter folder (Kirby's model.vbn for his copy packs motion/foxbody, motion/szerosuitbody);
EXTRA_FIGHTER_DIR: more vanilla fighter folders (<dir>/model/body/c00/model.vbn, <dir>/motion/body/), optional.

Vanilla motions are written as files by the small writers below (not the tool's code): COLLADA with matrix channels and
with separate translate / rotate / scale channels (nested animations, clips), FBX binary and ASCII (Blender's bone axes
and the game's own; Y-up and Z-up; unit scales other than 1; pre / post rotations, a rotation order, rotation pivots;
linear, constant and cubic keys; two takes), each imported back and compared with the vanilla .omo files frame by
frame (every bone's local transform in its pack, every bone's world transform). With assimp (`assimp` on the path):
a COLLADA file converted to FBX and an FBX to COLLADA by assimp, imported the same way. Then the edge cases (missing,
extra bones, a refused convention, a frame range, takes) and a build that imports FBX / COLLADA files into a fighter
(the package's packs, the records, the plan's report, nothing written outside the package).
"""
import os
import shutil
import struct
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
sys.path.insert(0, HERE)
from sm4shclonetool import anim_import as AI  # noqa: E402
from sm4shclonetool import importer as I  # noqa: E402
from sm4shclonetool import pac as PAC  # noqa: E402
import omo as O  # noqa: E402

RES, FAILS = [], []
TICKS = 46186158000
RAW_LOCAL, RAW_WORLD = 1e-4, 1e-3       # the conversion (before the .omo's 16-bit quantization)
LOCAL_TOL, WORLD_TOL = 1e-3, 1e-2       # the .omo files: 16-bit steps (range / 65535) a track, added up along a chain
BLENDER_K = AI.BLENDER_K


def check(what, got, want=True):
    ok = got == want
    RES.append('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    print(RES[-1], flush=True)
    return ok


# ---------------------------------------------------------------- vanilla motions
class Fighter:
    def __init__(self, label, vbn, motion_dir):
        self.label = label
        self.packs = []
        for f in sorted(os.listdir(motion_dir)):
            if f.lower().endswith('.pac'):
                self.packs.append((f[:-4].lower(), PAC.Pac.load(os.path.join(motion_dir, f)).entries))
        self.skel = AI.Skeleton(open(vbn, 'rb').read(), self.packs, label)
        self.by_hash = {h: i for i, h in enumerate(self.skel.hashes)}

    def motion(self, tail):
        """{stem: Omo} of a motion (its file name's tail after [A-Z]NN), main first"""
        import re
        out = {}
        for stem, ents in self.packs:
            for n, d in ents:
                if re.search(r'[A-Z]\d\d%s\.omo$' % re.escape(tail), n) and d[:4] == b'OMO ':
                    out[stem] = O.Omo(d)
        return out

    def locals(self, mot, frames=None):
        """[bone][F, 4, 4] game locals of a motion: each bone from the first pack (main first) that animates it, the
        rest pose otherwise"""
        sk = self.skel
        n = frames or mot['main'].frames
        out = [np.broadcast_to(sk.rest[i], (n, 4, 4)).copy() for i in range(len(sk.names))]
        done = set()
        for stem in ['main'] + sorted(k for k in mot if k != 'main'):
            o = mot.get(stem)
            if o is None:
                continue
            for nd in o.nodes:
                b = self.by_hash.get(nd[1])
                if b is None or b in done:
                    continue
                done.add(b)
                out[b] = np.array([O.trs(*o.sample(nd[1], min(f, o.frames - 1))) for f in range(n)])
        return out

    def worlds(self, loc):
        sk = self.skel
        w = [None] * len(sk.names)
        for i in sk.order:
            p = sk.parents[i]
            w[i] = loc[i] if p < 0 else w[p] @ loc[i]
        return w


def omo_locals(fighter, blobs, n):
    """[bone][F, 4, 4] of converted omo files {stem: bytes} (rest for the bones none has)"""
    mot = {k: O.Omo(v) for k, v in blobs.items()}
    return fighter.locals(mot, n)


def compare(fighter, mot, res, first=0, n=None, raw=None):
    """(worst local difference over the bones each vanilla pack animates, in the pack the import wrote, worst world
    difference, problems); raw: a list, gets (local, world) of the conversion before the .omo quantization"""
    sk = fighter.skel
    n = n or mot['main'].frames - first
    van = fighter.locals(mot)
    blobs = dict(res.parts, main=res.main)
    got = omo_locals(fighter, blobs, n)
    probs = []
    worst_l = 0.0
    for stem, o in mot.items():
        bones = [fighter.by_hash[nd[1]] for nd in o.nodes if nd[1] in fighter.by_hash]
        if stem != 'main' and stem not in blobs:
            moved = max(float(np.abs(van[b][first:first + n] - sk.rest[b]).max()) for b in bones) if bones else 0
            if moved > 2 * AI.REST_TOL:
                probs.append('%s: not written, its bones move (%.4f)' % (stem, moved))
            continue
        co = O.Omo(blobs[stem])
        if co.frames != n:
            probs.append('%s: %d frames, want %d' % (stem, co.frames, n))
            continue
        for b in bones:
            if co.node(sk.hashes[b]) is None:
                probs.append('%s: %s missing' % (stem, sk.names[b]))
                continue
            worst_l = max(worst_l, float(np.abs(got[b] - van[b][first:first + n]).max()))
    wv = fighter.worlds([v[first:first + n] for v in van])
    wg = fighter.worlds(got)
    worst_w = max(float(np.abs(a - b).max()) for a, b in zip(wv, wg))
    if raw is not None:
        anim = {fighter.by_hash[nd[1]] for o in mot.values() for nd in o.nodes if nd[1] in fighter.by_hash}
        rl = max(float(np.abs(res.locals[b] - van[b][first:first + n]).max()) for b in anim)
        rw = max(float(np.abs(a - b).max()) for a, b in zip(wv, fighter.worlds(res.locals)))
        raw[:] = [rl, rw]
    return worst_l, worst_w, probs


# ---------------------------------------------------------------- the file side of a convention
class Convention:
    """file world = A * D * game world * D^-1 * K (A: [alpha R_A | t_A], D: positions x s); the file's nodes: an
    optional armature node (its transform `arm`, a part of A), then the bones with the fighter's parents"""

    def __init__(self, k=np.eye(3), ra=np.eye(3), alpha=1.0, s=1.0, ta=(0, 0, 0), arm=None):
        self.k, self.ra, self.alpha, self.s, self.ta = np.asarray(k, float), np.asarray(ra, float), alpha, s, \
            np.asarray(ta, float)
        self.arm = arm                       # None: no armature node; 'A': the armature carries A; else a 4x4

    def file_locals(self, fighter, gl):
        """game locals [bone][F, 4, 4] -> (armature 4x4 or None, file locals [bone][F, 4, 4])"""
        sk = fighter.skel
        gw = fighter.worlds(gl)
        a = AI.affine(self.alpha * self.ra, self.ta)
        d = np.diag([self.s, self.s, self.s, 1.0])
        k4 = AI.affine(self.k, np.zeros(3))
        wf = [a @ d @ w @ np.linalg.inv(d) @ k4 for w in gw]
        arm = None if self.arm is None else (a if isinstance(self.arm, str) else np.asarray(self.arm, float))
        out = []
        for i in range(len(sk.names)):
            p = sk.parents[i]
            if p >= 0:
                out.append(np.linalg.solve(wf[p], wf[i]))
            else:
                out.append(np.linalg.solve(np.broadcast_to(arm, wf[i].shape), wf[i]) if arm is not None else wf[i])
        return arm, out


def euler_of(r, order='XYZ'):
    """[F, 3, 3] -> [F, 3] degrees (x, y, z) for the order (the axes in the order they apply), unwrapped"""
    if order == 'XYZ':                       # R = Rz Ry Rx
        cy = np.hypot(r[:, 0, 0], r[:, 1, 0])
        g = cy < 1e-6                         # gimbal lock: z = 0
        y = np.arctan2(-r[:, 2, 0], cy)
        x = np.where(g, np.arctan2(-r[:, 1, 2], r[:, 1, 1]), np.arctan2(r[:, 2, 1], r[:, 2, 2]))
        z = np.where(g, 0.0, np.arctan2(r[:, 1, 0], r[:, 0, 0]))
    elif order == 'ZXY':                     # R = Ry Rx Rz
        cx = np.hypot(r[:, 1, 0], r[:, 1, 1])
        g = cx < 1e-6
        x = np.arctan2(-r[:, 1, 2], cx)
        z = np.where(g, 0.0, np.arctan2(r[:, 1, 0], r[:, 1, 1]))
        y = np.where(g, np.arctan2(-r[:, 2, 0], r[:, 0, 0]), np.arctan2(r[:, 0, 2], r[:, 2, 2]))
    else:
        raise ValueError(order)
    return np.degrees(np.unwrap(np.stack([x, y, z], 1), axis=0))


def trs_of(m, order='XYZ', pre=None, post=None):
    """[F, 4, 4] -> translation, Euler (degrees; the rotation between pre and post^-1), scale"""
    t = m[:, :3, 3]
    lin = m[:, :3, :3]
    s = np.linalg.norm(lin, axis=1)
    s[np.linalg.det(lin) < 0, 0] *= -1        # a mirror: a negative x scale
    r = lin / s[:, None, :]
    if pre is not None:
        r = pre.T @ r
    if post is not None:
        r = r @ post
    return t, euler_of(r, order), s


# ---------------------------------------------------------------- COLLADA writer
def _farr(a):
    return ' '.join('%.9g' % x for x in np.asarray(a, dtype=np.float64).ravel())


def write_dae(path, fighter, gl, conv, mode='matrix', up='Y_UP', meter=1.0, ids='blender', extra=(), drop=(),
              clips=None, interp='LINEAR'):
    """a COLLADA file of the game locals gl: mode 'matrix' (a matrix channel a bone) or 'trs' (translate, rotateZ /
    rotateY / rotateX, scale channels, nested in an animation a bone); extra: leaf joints added (name, parent bone);
    drop: bones left out; clips: [(name, first frame, last frame)]"""
    sk = fighter.skel
    arm, fl = conv.file_locals(fighter, gl)
    n = len(gl[0])
    times = np.arange(n) / 60.0
    keep = [i for i in range(len(sk.names)) if sk.names[i] not in drop]
    # a dropped bone's children hang from its parent (their file locals through it)
    gw = fighter.worlds(gl)
    a = AI.affine(conv.alpha * conv.ra, conv.ta)
    d = np.diag([conv.s, conv.s, conv.s, 1.0])
    k4 = AI.affine(conv.k, np.zeros(3))
    wf = [a @ d @ w @ np.linalg.inv(d) @ k4 for w in gw]

    def fparent(i):
        p = sk.parents[i]
        while p >= 0 and sk.names[p] in drop:
            p = sk.parents[p]
        return p
    loc = {}
    for i in keep:
        p = fparent(i)
        if p >= 0:
            loc[i] = np.linalg.solve(wf[p], wf[i])
        else:
            loc[i] = np.linalg.solve(np.broadcast_to(arm, wf[i].shape), wf[i]) if arm is not None else wf[i]
    rest_w = [a @ d @ w @ np.linalg.inv(d) @ k4 for w in fighter.worlds([sk.rest[i][None] for i in range(len(sk.names))])]
    rest = {}
    for i in keep:
        p = fparent(i)
        rest[i] = np.linalg.solve(rest_w[p], rest_w[i]) if p >= 0 else (
            np.linalg.solve(arm[None], rest_w[i]) if arm is not None else rest_w[i])
    nid = (lambda nm: 'Armature_' + nm) if ids == 'blender' else (lambda nm: 'node-' + nm)
    anims, nodes_xml = [], {}
    for i in keep:
        name = sk.names[i]
        m = loc[i]
        if mode == 'matrix':
            el = '<matrix sid="transform">%s</matrix>' % _farr(rest[i][0])
            src = nid(name) + '-anim'
            interps = ' '.join([interp] * n)
            anims.append(
                '<animation id="%s"><source id="%s-in"><float_array id="%s-in-a" count="%d">%s</float_array>'
                '<technique_common><accessor source="#%s-in-a" count="%d"><param name="TIME" type="float"/></accessor>'
                '</technique_common></source><source id="%s-out"><float_array id="%s-out-a" count="%d">%s</float_array>'
                '<technique_common><accessor source="#%s-out-a" count="%d" stride="16"><param name="TRANSFORM" '
                'type="float4x4"/></accessor></technique_common></source><source id="%s-ip"><Name_array id="%s-ip-a" '
                'count="%d">%s</Name_array><technique_common><accessor source="#%s-ip-a" count="%d"><param '
                'name="INTERPOLATION" type="name"/></accessor></technique_common></source><sampler id="%s-s"><input '
                'semantic="INPUT" source="#%s-in"/><input semantic="OUTPUT" source="#%s-out"/><input '
                'semantic="INTERPOLATION" source="#%s-ip"/></sampler><channel source="#%s-s" target="%s/transform"/>'
                '</animation>' % (src, src, src, n, _farr(times), src, n, src, src, 16 * n, _farr(m), src, n, src, src,
                                  n, interps, src, n, src, src, src, src, src, nid(name)))
        else:
            t, e, s = trs_of(m)
            t0, e0, s0 = trs_of(rest[i])
            el = ('<translate sid="translate">%s</translate><rotate sid="rotateZ">0 0 1 %s</rotate>'
                  '<rotate sid="rotateY">0 1 0 %s</rotate><rotate sid="rotateX">1 0 0 %s</rotate>'
                  '<scale sid="scale">%s</scale>' % (_farr(t0[0]), '%.9g' % e0[0, 2], '%.9g' % e0[0, 1],
                                                       '%.9g' % e0[0, 0], _farr(s0[0])))
            subs = []
            for sid, target, vals, stride in (('translate', 'translate', t, 3), ('rotZ', 'rotateZ.ANGLE', e[:, 2], 1),
                                              ('rotY', 'rotateY.ANGLE', e[:, 1], 1),
                                              ('rotX', 'rotateX.ANGLE', e[:, 0], 1), ('scale', 'scale', s, 3)):
                src = '%s-%s' % (nid(name), sid)
                vals = np.asarray(vals).reshape(n, stride)
                const = np.allclose(vals, vals[0])
                ip = 'STEP' if const else interp
                extra_src, extra_in = '', ''
                if ip == 'BEZIER':          # tangents a third of the way to the neighbours: the same curve as linear
                    tin, tout = np.zeros((n, 2 * stride)), np.zeros((n, 2 * stride))
                    for c in range(stride):
                        prv = np.vstack([vals[:1], vals[:-1]])[:, c]
                        nxt = np.vstack([vals[1:], vals[-1:]])[:, c]
                        tp = np.concatenate([times[:1], times[:-1]])
                        tn = np.concatenate([times[1:], times[-1:]])
                        tin[:, 2 * c], tin[:, 2 * c + 1] = times - (times - tp) / 3, vals[:, c] - (vals[:, c] - prv) / 3
                        tout[:, 2 * c], tout[:, 2 * c + 1] = times + (tn - times) / 3, vals[:, c] + (nxt - vals[:, c]) / 3
                    for sem, arr in (('IN_TANGENT', tin), ('OUT_TANGENT', tout)):
                        extra_src += ('<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array>'
                                      '<technique_common><accessor source="#%s-%s-a" count="%d" stride="%d"><param '
                                      'name="X" type="float"/><param name="Y" type="float"/></accessor>'
                                      '</technique_common></source>' % (src, sem, src, sem, arr.size, _farr(arr), src,
                                                                        sem, n, 2 * stride))
                        extra_in += '<input semantic="%s" source="#%s-%s"/>' % (sem, src, sem)
                subs.append(
                    '<animation id="%s"><source id="%s-in"><float_array id="%s-in-a" count="%d">%s</float_array>'
                    '<technique_common><accessor source="#%s-in-a" count="%d"><param name="TIME" type="float"/>'
                    '</accessor></technique_common></source><source id="%s-out"><float_array id="%s-out-a" count="%d">'
                    '%s</float_array><technique_common><accessor source="#%s-out-a" count="%d" stride="%d"/>'
                    '</technique_common></source><source id="%s-ip"><Name_array id="%s-ip-a" count="%d">%s'
                    '</Name_array><technique_common><accessor source="#%s-ip-a" count="%d"/></technique_common>'
                    '</source>%s<sampler id="%s-s"><input semantic="INPUT" source="#%s-in"/><input semantic="OUTPUT" '
                    'source="#%s-out"/><input semantic="INTERPOLATION" source="#%s-ip"/>%s</sampler><channel '
                    'source="#%s-s" target="%s/%s"/></animation>' % (
                        src, src, src, n, _farr(times), src, n, src, src, vals.size, _farr(vals), src, n, stride, src,
                        src, n, ' '.join([ip] * n), src, n, extra_src, src, src, src, src, extra_in, src, nid(name),
                        target))
            anims.append('<animation id="%s-anim">%s</animation>' % (nid(name), ''.join(subs)))
        nodes_xml[i] = '<node id="%s" name="%s" sid="%s" type="JOINT">%s' % (nid(name), name, name, el)

    def tree(i):
        kids = [j for j in keep if fparent(j) == i]
        leaves = ''.join('<node id="%s" name="%s" sid="%s" type="JOINT"><matrix sid="transform">%s</matrix></node>'
                         % (nid(nm), nm, nm, _farr(np.eye(4) @ AI.translation(np.array([0, 1.0, 0])))) for nm, par in
                         extra if par == sk.names[i])
        return nodes_xml[i] + ''.join(tree(j) for j in kids) + leaves + '</node>'
    roots = ''.join(tree(i) for i in keep if fparent(i) < 0)
    if arm is not None:
        roots = '<node id="Armature" name="Armature" type="NODE"><matrix sid="transform">%s</matrix>%s</node>' % (
            _farr(arm), roots)
    clip_xml = ''
    if clips:
        clip_xml = '<library_animation_clips>%s</library_animation_clips>' % ''.join(
            '<animation_clip id="clip-%d" name="%s" start="%.9g" end="%.9g">%s</animation_clip>' % (
                k, nm, a / 60.0, b / 60.0, ''.join('<instance_animation url="#%s"/>' % x.split('"')[1] for x in anims))
            for k, (nm, a, b) in enumerate(clips))
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" '
           'version="1.4.1"><asset><unit name="unit" meter="%g"/><up_axis>%s</up_axis></asset><library_animations>%s'
           '</library_animations>%s<library_visual_scenes><visual_scene id="Scene" name="Scene">%s</visual_scene>'
           '</library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (
               meter, up, ''.join(anims), clip_xml, roots))
    open(path, 'w').write(xml)


# ---------------------------------------------------------------- FBX writer (binary 7400 and ASCII 7.4)
class N:
    """an FBX node: name, props [(type, value)], children"""

    def __init__(self, name, props=(), kids=()):
        self.name, self.props, self.kids = name, list(props), list(kids)


def P(name, typ, label, flags, *vals):
    out = [('S', name), ('S', typ), ('S', label), ('S', flags)]
    for v in vals:
        out.append(('S', v) if isinstance(v, str) else ('D', float(v)) if isinstance(v, float) else ('I', int(v))
                   if typ in ('int', 'enum', 'bool') else ('L', int(v)) if typ == 'KTime' else ('D', float(v)))
    return N('P', out)


def _bin_prop(t, v):
    if t in ('S', 'R'):
        b = v if isinstance(v, bytes) else v.encode('latin-1')
        return t.encode() + struct.pack('<I', len(b)) + b
    if t == 'NAME':
        cls, nm = v
        b = (nm + '\x00\x01' + cls).encode('latin-1')
        return b'S' + struct.pack('<I', len(b)) + b
    if t in ('I', 'L', 'D', 'F', 'Y', 'C'):
        return t.encode() + struct.pack({'I': '<i', 'L': '<q', 'D': '<d', 'F': '<f', 'Y': '<h', 'C': '<?'}[t], v)
    if t in ('d', 'f', 'l', 'i'):
        fmt = {'d': 'd', 'f': 'f', 'l': 'q', 'i': 'i'}[t]
        if t == 'f':
            raw = b''.join(struct.pack('<I', x) if isinstance(x, int) and x > 0xFFFF else struct.pack('<f', x) for x in v)
        else:
            raw = struct.pack('<%d%s' % (len(v), fmt), *v)
        enc = 0
        if len(v) > 8:
            raw, enc = zlib.compress(raw), 1
        return t.encode() + struct.pack('<III', len(v), enc, len(raw)) + raw
    raise ValueError(t)


def _bin_node(n, at):
    props = b''.join(_bin_prop(t, v) for t, v in n.props)
    nm = n.name.encode()
    head_len = 13 + len(nm) + len(props)
    body = b''
    pos = at + head_len
    for k in n.kids:
        b = _bin_node(k, pos)
        body += b
        pos += len(b)
    if n.kids:
        body += bytes(13)
    end = at + head_len + len(body)
    return struct.pack('<IIIB', end, len(n.props), len(props), len(nm)) + nm + props + body


def write_fbx_binary(path, top):
    out = bytearray(b'Kaydara FBX Binary  \x00\x1a\x00' + struct.pack('<I', 7400))
    for n in top:
        out += _bin_node(n, len(out))
    out += bytes(13)
    open(path, 'wb').write(bytes(out))


def _asc_val(t, v):
    if t == 'S':
        return '"%s"' % v
    if t == 'NAME':
        return '"%s::%s"' % (v[0], v[1])
    if t in ('D', 'F'):
        return repr(float(v))
    if t in ('I', 'L', 'Y'):
        return str(int(v))
    if t == 'C':
        return 'T' if v else 'F'
    raise ValueError(t)


def _asc_node(n, ind):
    pad = '\t' * ind
    arr = [p for p in n.props if p[0] in ('d', 'f', 'l', 'i')]
    if arr:
        t, v = arr[0]
        vals = ','.join(str(int(x)) if (t in ('l', 'i') or isinstance(x, int)) else repr(float(x)) for x in v)
        return '%s%s: *%d {\n%s\ta: %s\n%s}\n' % (pad, n.name, len(v), pad, vals, pad)
    s = '%s%s: %s' % (pad, n.name, ', '.join(_asc_val(t, v) for t, v in n.props))
    if n.kids:
        s += ' {\n' + ''.join(_asc_node(k, ind + 1) for k in n.kids) + pad + '}'
    return s + '\n'


def write_fbx_ascii(path, top):
    text = '; FBX 7.4.0 project file\n; written by anim_import_test\n\n' + ''.join(_asc_node(n, 0) for n in top)
    open(path, 'w').write(text)


def _curve(cid, times_ticks, vals, kind, ascii_=False):
    n = len(vals)
    if kind == 'cubic':                      # slopes (per second) from the neighbours; exact at the keys
        t = np.asarray(times_ticks, dtype=np.float64) / TICKS
        sl = np.gradient(np.asarray(vals, dtype=np.float64), t) if n > 1 else np.zeros(1)
        flags, data, refs = [], [], []
        for k in range(n):
            flags.append(0x08 | 0x400)
            data += [float(sl[k]), float(sl[min(k + 1, n - 1)]), 218434821, 0]
            refs.append(1)
    elif kind == 'constant':
        flags, data, refs = [0x02], [0.0, 0.0, 218434821, 0], [n]
    else:
        flags, data, refs = [24836], [0.0, 0.0, 218434821, 0], [n]
    return N('AnimationCurve', [('L', cid), ('NAME', ('AnimCurve', '')), ('S', '')], [
        N('Default', [('D', float(vals[0]))]), N('KeyVer', [('I', 4009)]),
        N('KeyTime', [('l', [int(x) for x in times_ticks])]), N('KeyValueFloat', [('f', [float(x) for x in vals])]),
        N('KeyAttrFlags', [('i', flags)]), N('KeyAttrDataFloat', [('f', data)]), N('KeyAttrRefCount', [('i', refs)])])


def fbx_tree(fighter, takes, conv, up=1, unit=1.0, timemode=3, order='XYZ', prerot=False, pivots=False,
             extra=(), drop=(), keys='linear', armature_type='Null', limb='LimbNode', templates=True, bind=False):
    """the FBX node tree of takes [(name, game locals, first tick frame)]: the first take's rest = the fighter's VBN rest
    under the convention; order: the bones' rotation order; prerot: PreRotation = the rest rotation, PostRotation 10
    degrees about X on every third bone; pivots: a rotation pivot on every bone (the translation compensated)"""
    sk = fighter.skel
    rest_gl = [sk.rest[i][None] for i in range(len(sk.names))]
    arm, rest_fl = conv.file_locals(fighter, rest_gl)
    keep = [i for i in range(len(sk.names)) if sk.names[i] not in drop]
    a = AI.affine(conv.alpha * conv.ra, conv.ta)
    d = np.diag([conv.s, conv.s, conv.s, 1.0])
    k4 = AI.affine(conv.k, np.zeros(3))

    def fparent(i):
        p = sk.parents[i]
        while p >= 0 and sk.names[p] in drop:
            p = sk.parents[p]
        return p

    def file_loc(gl):
        gw = fighter.worlds(gl)
        wf = [a @ d @ w @ np.linalg.inv(d) @ k4 for w in gw]
        out = {}
        for i in keep:
            p = fparent(i)
            out[i] = np.linalg.solve(wf[p], wf[i]) if p >= 0 else (
                np.linalg.solve(np.broadcast_to(arm, wf[i].shape), wf[i]) if arm is not None else wf[i])
        return out
    rest = file_loc(rest_gl)
    ford = {'XYZ': 0, 'ZXY': 4}[order]
    ids = {i: 1000000 + i for i in keep}
    arm_id = 999999
    pre, post, piv = {}, {}, {}
    objects, conns = [], []
    for i in keep:
        r0 = rest[i][0]
        lin = r0[:3, :3] / np.linalg.norm(r0[:3, :3], axis=0)
        pre[i] = lin if prerot else None
        post[i] = AI.euler(np.array([10.0, 0, 0]), 'XYZ') if prerot and i % 3 == 0 else None
        piv[i] = np.array([0.3 * ((i % 5) - 2), 0.2, -0.1 * (i % 3)]) * conv.s if pivots else None

    def channels(m, i):
        t, e, s = trs_of(m, order, pre[i], post[i])
        if piv[i] is not None:
            rr = m[:, :3, :3] / np.linalg.norm(m[:, :3, :3], axis=1)[:, None, :]
            t = t - piv[i] + rr @ piv[i]
        return t, e, s
    for i in keep:
        t, e, s = channels(rest[i], i)
        props = [P('RotationOrder', 'enum', '', '', ford), P('InheritType', 'enum', '', '', 1),
                 P('Lcl Translation', 'Lcl Translation', '', 'A', *map(float, t[0])),
                 P('Lcl Rotation', 'Lcl Rotation', '', 'A', *map(float, e[0])),
                 P('Lcl Scaling', 'Lcl Scaling', '', 'A', *map(float, s[0]))]
        if not templates:
            props = props[2:] if ford == 0 else props
        if pre[i] is not None:
            props.append(P('RotationActive', 'bool', '', '', 1))
            props.append(P('PreRotation', 'Vector3D', 'Vector', '', *map(float, euler_of(pre[i][None])[0])))
            if post[i] is not None:
                props.append(P('PostRotation', 'Vector3D', 'Vector', '', *map(float, euler_of(post[i][None])[0])))
        if piv[i] is not None:
            props.append(P('RotationPivot', 'Vector3D', 'Vector', '', *map(float, piv[i])))
        objects.append(N('Model', [('L', ids[i]), ('NAME', ('Model', sk.names[i])), ('S', limb)],
                         [N('Version', [('I', 232)]), N('Properties70', [], props)]))
        p = fparent(i)
        conns.append(N('C', [('S', 'OO'), ('L', ids[i]), ('L', ids[p] if p >= 0 else (arm_id if arm is not None else 0))]))
    nid = [5000000]

    def new_id():
        nid[0] += 1
        return nid[0]
    for nm, par in extra:                # leaf bones the fighter doesn't have (Blender's *_end)
        e_id = new_id()
        objects.append(N('Model', [('L', e_id), ('NAME', ('Model', nm)), ('S', limb)], [N('Properties70', [], [
            P('Lcl Translation', 'Lcl Translation', '', 'A', 0.0, 1.0 * conv.s, 0.0)])]))
        conns.append(N('C', [('S', 'OO'), ('L', e_id), ('L', ids[sk.index[par]])]))
    if arm is not None:
        t, e, s = trs_of(arm[None])
        objects.append(N('Model', [('L', arm_id), ('NAME', ('Model', 'Armature')), ('S', armature_type)], [
            N('Properties70', [], [P('Lcl Translation', 'Lcl Translation', '', 'A', *map(float, t[0])),
                                   P('Lcl Rotation', 'Lcl Rotation', '', 'A', *map(float, e[0])),
                                   P('Lcl Scaling', 'Lcl Scaling', '', 'A', *map(float, s[0]))])]))
        conns.append(N('C', [('S', 'OO'), ('L', arm_id), ('L', 0)]))
    for tname, gl, first in takes:
        nfr = len(gl[0])
        fl = file_loc(gl)
        st_id, lay_id = new_id(), new_id()
        ticks = [(first + f) * (TICKS // 60) for f in range(nfr)]
        objects.append(N('AnimationStack', [('L', st_id), ('NAME', ('AnimStack', tname)), ('S', '')], [
            N('Properties70', [], [P('LocalStart', 'KTime', 'Time', '', ticks[0]),
                                   P('LocalStop', 'KTime', 'Time', '', ticks[-1])])]))
        objects.append(N('AnimationLayer', [('L', lay_id), ('NAME', ('AnimLayer', 'BaseLayer')), ('S', '')], [
            N('Properties70', [], [P('Weight', 'Number', '', 'A', 100.0)])]))
        conns.append(N('C', [('S', 'OO'), ('L', lay_id), ('L', st_id)]))
        for i in keep:
            t, e, s = channels(fl[i], i)
            for prop, vals in (('Lcl Translation', t), ('Lcl Rotation', e), ('Lcl Scaling', s)):
                cn = new_id()
                objects.append(N('AnimationCurveNode', [('L', cn), ('NAME', ('AnimCurveNode', prop[4])), ('S', '')], [
                    N('Properties70', [], [P('d|%s' % ax, 'Number', '', 'A', float(vals[0, k]))
                                           for k, ax in enumerate('XYZ')])]))
                conns.append(N('C', [('S', 'OO'), ('L', cn), ('L', lay_id)]))
                conns.append(N('C', [('S', 'OP'), ('L', cn), ('L', ids[i]), ('S', prop)]))
                for k, ax in enumerate('XYZ'):
                    col = vals[:, k]
                    kind = 'constant' if np.allclose(col, col[0], atol=1e-7) else keys
                    cid = new_id()
                    objects.append(_curve(cid, ticks if kind != 'constant' else ticks[:1] + ticks[-1:],
                                          col if kind != 'constant' else col[:1].tolist() + col[-1:].tolist(), kind))
                    conns.append(N('C', [('S', 'OP'), ('L', cid), ('L', cn), ('S', 'd|' + ax)]))
    if bind:
        gw = fighter.worlds(rest_gl)
        wf = [a @ d @ w @ np.linalg.inv(d) @ k4 for w in gw]
        pnodes = [N('PoseNode', [], [N('Node', [('L', ids[i])]), N('Matrix', [('d', list(map(float, wf[i][0].T.ravel())))])])
                  for i in keep]
        objects.append(N('Pose', [('L', new_id()), ('NAME', ('Pose', 'BIND_POSES')), ('S', 'BindPose')],
                         [N('Type', [('S', 'BindPose')]), N('NbPoseNodes', [('I', len(pnodes))])] + pnodes))
    gs = N('GlobalSettings', [], [N('Version', [('I', 1000)]), N('Properties70', [], [
        P('UpAxis', 'int', 'Integer', '', up), P('UpAxisSign', 'int', 'Integer', '', 1),
        P('FrontAxis', 'int', 'Integer', '', 2 if up == 1 else 1), P('FrontAxisSign', 'int', 'Integer', '', 1),
        P('CoordAxis', 'int', 'Integer', '', 0), P('CoordAxisSign', 'int', 'Integer', '', 1),
        P('UnitScaleFactor', 'double', 'Number', '', float(unit)), P('TimeMode', 'enum', '', '', timemode),
        P('CustomFrameRate', 'double', 'Number', '', 60.0 if timemode == 14 else -1.0)])])
    top = [N('FBXHeaderExtension', [], [N('FBXHeaderVersion', [('I', 1003)]), N('FBXVersion', [('I', 7400)])]), gs]
    if templates:
        top.append(N('Definitions', [], [N('Version', [('I', 100)]), N('ObjectType', [('S', 'Model')], [
            N('PropertyTemplate', [('S', 'FbxNode')], [N('Properties70', [], [
                P('RotationOrder', 'enum', '', '', 0), P('Lcl Scaling', 'Lcl Scaling', '', 'A', 1.0, 1.0, 1.0)])])])]))
    top += [N('Objects', [], objects), N('Connections', [], conns)]
    return top


# ---------------------------------------------------------------- the checks
def rx(deg):
    return AI.euler(np.array([deg, 0.0, 0.0]), 'XYZ')


ZUP = rx(90.0)                       # game +Y -> file +Z


def roundtrip(fighter, tail, work, assimp):
    mot = fighter.motion(tail)
    if 'main' not in mot:
        return
    gl = fighter.locals(mot)
    n = mot['main'].frames
    d = os.path.join(work, 'files')
    os.makedirs(d, exist_ok=True)
    tag = '%s_%s' % (fighter.label, tail)
    ends = [(fighter.skel.names[i] + '_end', fighter.skel.names[i]) for i in range(len(fighter.skel.names))
            if not any(p == i for p in fighter.skel.parents)][:6]
    other = fighter.locals(mot)
    other = [x[::-1].copy() for x in other]           # a second take: the motion backwards
    variants = [
        ('DAE matrix channels, the game\'s axes, Y-up, unit 1', 'dae', dict(mode='matrix'), Convention()),
        ('DAE translate / rotate / scale channels (nested), Blender\'s bone axes, Z-up, unit 0.01 m (positions x100), '
         '*_end leaves, BEZIER keys, clip "Second" of two', 'dae',
         dict(mode='trs', up='Z_UP', meter=0.01, extra=ends, interp='BEZIER', clips=[('First', 0, 3), ('Second', 0, n - 1)],
              _take='Second'),
         Convention(k=BLENDER_K, ra=ZUP, s=100.0, arm='A')),
        ('FBX binary, Blender\'s bone axes, Z-up in the root bone, unit 100 (m), *_end leaves, linear keys', 'fbxb',
         dict(up=2, unit=100.0, extra=ends), Convention(k=BLENDER_K, ra=ZUP)),
        ('FBX ASCII, the game\'s axes, Y-up, unit 1 (cm), positions x100, cubic keys', 'fbxa',
         dict(up=1, unit=1.0, keys='cubic'), Convention(s=100.0)),
        ('FBX binary, the game\'s axes, PreRotation / PostRotation, rotation order ZXY, rotation pivots, 30 fps, '
         'take "Second" of two, a bind pose', 'fbxb',
         dict(order='ZXY', prerot=True, pivots=True, timemode=6, _takes=True, bind=True), Convention()),
        ('FBX ASCII, Blender\'s bone axes, Z-up and scale 0.01 in an armature node (positions x100), no templates',
         'fbxa', dict(up=2, unit=1.0, templates=False),
         Convention(k=BLENDER_K, ra=ZUP, alpha=0.01, s=100.0, arm='A')),
        ('FBX binary, mirrored scene (left-handed: x flipped), the game\'s axes', 'fbxb', dict(up=1),
         Convention(ra=np.eye(3), alpha=-1.0)),
    ]
    for k, (what, kind, opts, conv) in enumerate(variants):
        take = opts.pop('_take', None)
        two = opts.pop('_takes', False)
        p = os.path.join(d, '%s_%d.%s' % (tag, k, 'dae' if kind == 'dae' else 'fbx'))
        if kind == 'dae':
            write_dae(p, fighter, gl, conv, **opts)
        else:
            tk = [('First', other, 0), ('Second', gl, 0)] if two else [('Take 001', gl, 0)]
            top = fbx_tree(fighter, tk, conv, **opts)
            (write_fbx_binary if kind == 'fbxb' else write_fbx_ascii)(p, top)
            take = 'Second' if two else None
        try:
            res = AI.convert(p, fighter.skel, take=take)
        except AI.AnimError as e:
            check('%s %s: %s: imported' % (fighter.label, tail, what), str(e), 'imported')
            continue
        raw = []
        wl, ww, probs = compare(fighter, mot, res, raw=raw)
        ok = check('%s %s (%d frames): %s: every bone of every pack as vanilla (conversion: local %.1e, world %.1e; '
                   'the .omo files: local %.1e, world %.1e; parts %s)' % (
                       fighter.label, tail, n, what, raw[0], raw[1], wl, ww, ', '.join(sorted(res.parts)) or 'none'),
                   (raw[0] < RAW_LOCAL, raw[1] < RAW_WORLD, wl < LOCAL_TOL, ww < WORLD_TOL, probs, res.info['frames']),
                   (True, True, True, True, [], n))
        if k in (1, 2, 4, 6) and ok:
            want_axes = 'Blender' if conv.k is BLENDER_K else 'game\'s own'
            check('%s %s: %s: the convention found: %s; up %s; mirrored %s; position scale %.4g' % (
                fighter.label, tail, what, res.info['bone_axes'][:24], res.info['up'], res.info['mirrored'],
                res.info['position_scale']),
                (want_axes in res.info['bone_axes'], res.info['up'], res.info['mirrored'],
                 round(res.info['position_scale'], 4)),
                (True, '+Z' if conv.ra is ZUP else '+Y', conv.alpha < 0, round(1 / conv.s, 4)))
    # assimp: an independent writer (its exporters write its ticks as the times: 1000 a second from a COLLADA
    # source, the frame rate from an FBX one; the import's "ticks" option reads them)
    if assimp and tail == 'Attack11' and fighter.label in ('szerosuit', 'koopa'):
        for src, fmt, ext in (('%s_0.dae', 'fbx', 'fbx'), ('%s_0.dae', 'fbxa', 'fbx'), ('%s_0.dae', 'collada', 'dae'),
                              ('%s_2.fbx', 'collada', 'dae'), ('%s_2.fbx', 'fbx', 'fbx')):
            inp = os.path.join(d, src % tag)
            out = os.path.join(d, '%s_assimp_%s_from_%s.%s' % (tag, fmt, src[3:].replace('.', ''), ext))
            r = subprocess.run([assimp, 'export', inp, out, '-f' + fmt], capture_output=True, text=True)
            what = 'assimp\'s %s of %s' % (fmt, os.path.basename(inp))
            if r.returncode or not os.path.exists(out):
                check('%s: written' % what, (r.returncode, r.stdout[-300:] + r.stderr[-300:]), (0, ''))
                continue
            try:
                sc = AI.load(out)
                ticks = (sc.span[1] - sc.span[0]) / ((n - 1) / 60.0)
                ticks = min((1.0, 24.0, 30.0, 60.0, 1000.0), key=lambda x: abs(x - ticks))
                res = AI.convert(out, fighter.skel, ticks=None if ticks == 1.0 else ticks)
            except AI.AnimError as e:
                check('%s %s: %s: imported' % (fighter.label, tail, what), str(e), 'imported')
                continue
            raw = []
            wl, ww, probs = compare(fighter, mot, res, raw=raw)
            check('%s %s: %s (%s, ticks %g): as vanilla (conversion: local %.1e, world %.1e; .omo: local %.1e, world '
                  '%.1e; %s; up %s)' % (fighter.label, tail, what, res.info['format'], ticks, raw[0], raw[1], wl, ww,
                                       res.info['bone_axes'][:24], res.info['up']),
                  (raw[0] < LOCAL_TOL, raw[1] < RAW_WORLD, wl < LOCAL_TOL, ww < WORLD_TOL, probs),
                  (True, True, True, True, []))          # (assimp's FBX: single-precision Euler angles)
            os.unlink(out)
    for f in os.listdir(d):                  # the written files (disk): kept only with S4CT_KEEP_FILES
        if f.startswith(tag + '_') and not os.environ.get('S4CT_KEEP_FILES'):
            os.unlink(os.path.join(d, f))


def curve_checks():
    """the key evaluators on curves with known values between the keys"""
    tk = TICKS // 60
    t = np.array([0, 10, 20, 40]) * tk
    v = np.array([0.0, 2.0, -1.0, 5.0])

    def node(flags, data, refs):
        return ('AnimationCurve', [1, b'', b''], [('KeyTime', [list(map(int, t))], []), ('KeyValueFloat', [list(v)], []),
                                                  ('KeyAttrFlags', [flags], []), ('KeyAttrDataFloat', [data], []),
                                                  ('KeyAttrRefCount', [refs], [])])
    w13 = struct.unpack('<f', struct.pack('<I', 0x0D050D05))[0]
    frames = np.array([0, 5, 10, 15, 30, 40, 45]) / 60.0
    lin = AI.FbxCurve(node([4], [0, 0, w13, 0], [4]), False)(frames)
    const = AI.FbxCurve(node([2], [0, 0, w13, 0], [4]), False)(frames)
    # a cubic through (0, 0), (10/60, 2) with slopes s0, s1: Hermite reference
    s = [3.0, -6.0, 12.0, 0.0]
    data = []
    for k in range(4):
        data += [s[k], s[min(k + 1, 3)], w13, 0]
    cub = AI.FbxCurve(node([8, 8, 8, 8], data, [1, 1, 1, 1]), False)

    def herm(x):
        tt = t / TICKS
        i = min(np.searchsorted(tt, x, 'right') - 1, 2)
        dt = tt[i + 1] - tt[i]
        u = (x - tt[i]) / dt
        return ((2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * dt * s[i] + (-2 * u ** 3 + 3 * u ** 2) *
                v[i + 1] + (u ** 3 - u ** 2) * dt * s[i + 1])
    got = cub(frames)
    want = np.array([herm(x) for x in frames[:-1]] + [5.0])
    # weighted: right weight 0.5 / next-left 0.2 on the first key (eWeightedRight | eWeightedNextLeft)
    wb = (int(0.2 * 9999) << 16) | int(0.5 * 9999)
    wdata = [s[0], s[1], wb, 0] + data[4:]
    cw = AI.FbxCurve(node([8 | 0x03000000, 8, 8, 8], wdata, [1, 1, 1, 1]), False)
    # the Bezier with those weights, solved densely for the time
    uu = np.linspace(0, 1, 200001)
    dt = 10 / 60.0
    x1, x2 = 0.5 * dt, dt - 0.2 * dt
    y1, y2 = 0 + s[0] * 0.5 * dt, 2 - s[1] * 0.2 * dt
    bx = 3 * (1 - uu) ** 2 * uu * x1 + 3 * (1 - uu) * uu * uu * x2 + uu ** 3 * dt
    by = 3 * (1 - uu) ** 2 * uu * y1 + 3 * (1 - uu) * uu * uu * y2 + uu ** 3 * 2
    xq = np.array([2, 5, 8]) / 60.0
    wwant = np.interp(xq, bx, by)
    check('FBX curves: linear / constant keys between the keys; cubic = the Hermite of the slopes; weighted tangents = '
          'their Bezier (max error %.1e)' % max(float(np.abs(got - want).max()), float(np.abs(cw(xq) - wwant).max())),
          (np.allclose(lin, [0, 1, 2, 0.5, 2, 5, 5]), np.allclose(const, [0, 0, 2, 2, -1, 5, 5]),
           np.allclose(got, want, atol=1e-6), np.allclose(cw(xq), wwant, atol=1e-4)), (True, True, True, True))
    # TCB with zero tension / continuity / bias = Catmull-Rom
    tcb = AI.FbxCurve(node([8 | 0x200] * 4, [0.0, 0.0, 0.0, 0] * 4, [1, 1, 1, 1]), False)
    rs, ls = tcb.slopes()
    tt = t / TICKS
    cr = (v[2] - v[0]) / (tt[2] - tt[0])
    check('FBX curves: TCB keys (0, 0, 0) get the Catmull-Rom slope (%.4f)' % rs[1], abs(rs[1] - cr) < 1e-9 and
          abs(ls[0] - cr) < 1e-9, True)
    # COLLADA: BEZIER control points, STEP, LINEAR
    c = AI.DaeCurve(np.array([0.0, 1.0]), np.array([[0.0], [1.0]]), ['BEZIER', 'BEZIER'],
                    np.array([[0.0, 0.0], [0.5, 1.0]]), np.array([[0.5, 0.0], [1.0, 1.0]]), 1)
    xq = np.array([0.25, 0.5, 0.75])
    uu = np.linspace(0, 1, 100001)
    bx = 3 * (1 - uu) ** 2 * uu * 0.5 + 3 * (1 - uu) * uu * uu * 0.5 + uu ** 3
    by = 3 * (1 - uu) * uu * uu * 1.0 + uu ** 3
    st = AI.DaeCurve(np.array([0.0, 1.0, 2.0]), np.array([[0.0], [1.0], [3.0]]), ['STEP'] * 3, None, None, 1)
    m0 = np.eye(4)
    m1 = AI.affine(AI.euler(np.array([0, 0, 90.0])), [2.0, 0, 0]) @ AI.scaling(np.array([2.0, 2.0, 2.0]))
    mc = AI.DaeCurve(np.array([0.0, 1.0]), np.stack([m0.ravel(), m1.ravel()]), ['LINEAR'] * 2, None, None, 16)
    mid = mc(np.array([0.5]))[0].reshape(4, 4)
    want_mid = AI.affine(AI.euler(np.array([0, 0, 45.0])), [1.0, 0, 0]) @ AI.scaling(np.array([1.5, 1.5, 1.5]))
    check('COLLADA matrix channels between keys: rotation slerped, translation / scale lerped (no shrinking)',
          (bool(np.allclose(mid, want_mid, atol=1e-9)), bool(np.allclose(mc(np.array([1.0]))[0], m1.ravel()))),
          (True, True))
    check('COLLADA curves: BEZIER (ease in / out) = its control points\' curve, STEP holds', (
        np.allclose(c(xq)[:, 0], np.interp(xq, bx, by), atol=1e-4), np.allclose(st(np.array([0.5, 1.5, 2.5]))[:, 0],
                                                                               [0, 1, 3])), (True, True))


def edge_checks(fighter, work):
    sk = fighter.skel
    mot = fighter.motion('Attack11') or fighter.motion(sorted(
        n.split('Main')[-1][3:-4] for st, e in fighter.packs if st == 'main' for n, _d in e)[0])
    gl = fighter.locals(mot)
    n = mot['main'].frames
    d = os.path.join(work, 'files')
    # missing bones: a finger, a hand helper, and a middle bone (WaistN) left out
    drop = [x for x in ('WaistN', 'LHaveN', 'RIndex2N') if x in sk.index]
    p = os.path.join(d, 'missing.dae')
    write_dae(p, fighter, gl, Convention(), mode='matrix', drop=drop)
    res = AI.convert(p, sk)
    got = omo_locals(fighter, dict(res.parts, main=res.main), n)
    van = fighter.locals(mot)
    wv, wg = fighter.worlds(van), fighter.worlds(got)
    held_rest = all(np.abs(got[sk.index[b]] - sk.rest[sk.index[b]]).max() < 1e-5 for b in drop)
    kids = [i for i in range(len(sk.names)) if sk.parents[i] >= 0 and sk.names[sk.parents[i]] in drop]
    kids_world = max(float(np.abs(wv[i] - wg[i]).max()) for i in kids) if kids else 0.0
    check('missing bones (%s): reported as held at the rest pose, held there; their children keep their world '
          'transforms (%.1e)' % (', '.join(drop), kids_world),
          (sorted(set(drop) & set(res.info['held'])), held_rest, kids_world < WORLD_TOL),
          (sorted(drop), True, True))
    # extra bones: *_end leaves and helpers are reported, skipped
    p = os.path.join(d, 'extra.fbx')
    extra = [('HelperA', sk.names[0]), ('Spine_end', sk.names[min(5, len(sk.names) - 1)])]
    write_fbx_binary(p, fbx_tree(fighter, [('Take 001', gl, 0)], Convention(), extra=extra))
    res = AI.convert(p, sk)
    wl, ww, probs = compare(fighter, mot, res)
    check('extra bones in the file (HelperA, Spine_end): reported as skipped, the rest imported as vanilla',
          (sorted(res.info['skipped']), wl < LOCAL_TOL and ww < WORLD_TOL and not probs), (['HelperA', 'Spine_end'], True))
    # refused: every bone's rest turned a different way (not this skeleton's rest pose)
    rng = np.random.RandomState(7)
    bad = [x.copy() for x in gl]
    rot = [AI.euler(rng.uniform(-60, 60, 3), 'XYZ') for _ in sk.names]
    rest_bad = [AI.affine(sk.rest[i][:3, :3] @ rot[i], sk.rest[i][:3, 3]) for i in range(len(sk.names))]
    fake = type('F', (), {})()
    fake.skel = type('S', (), {})()
    fake.skel.__dict__.update(sk.__dict__)
    fake.skel.rest = np.array(rest_bad)
    fake.worlds = lambda loc: Fighter.worlds(fake, loc)
    fake.by_hash = fighter.by_hash
    p = os.path.join(d, 'refused.fbx')
    write_fbx_binary(p, fbx_tree(fake, [('Take 001', bad, 0)], Convention()))
    try:
        AI.convert(p, sk)
        msg = 'imported'
    except AI.AnimError as e:
        msg = str(e)
    check('a file whose rest pose is not the fighter\'s (every bone turned): refused ("%s...")' % msg[:150],
          'does not match' in msg, True)
    # another fighter's skeleton: refused
    # a frame range: file frames 5-15
    p = os.path.join(d, 'range.fbx')
    write_fbx_binary(p, fbx_tree(fighter, [('Take 001', gl, 0)], Convention()))
    res = AI.convert(p, sk, want='5-15')
    wl, ww, probs = compare(fighter, mot, res, first=5, n=11)
    check('a frame range (5-15 of %d): 11 frames, vanilla\'s frames 5-15 (local %.1e)' % (n, wl),
          (res.info['frames'], wl < LOCAL_TOL and ww < WORLD_TOL, probs), (11, True, []))
    # a frame range in a 30 fps file: file frames 2-6 = game frames 4-12
    p = os.path.join(d, 'range30.fbx')
    write_fbx_binary(p, fbx_tree(fighter, [('Take 001', gl, 0)], Convention(), timemode=6))
    res = AI.convert(p, sk, want=(2, 6))
    wl, ww, probs = compare(fighter, mot, res, first=4, n=9)
    check('a frame range in a 30 fps file (its frames 2-6 = the game\'s 4-12): 9 frames as vanilla\'s',
          (res.info['frames'], wl < LOCAL_TOL and ww < WORLD_TOL, probs), (9, True, []))
    # takes: an unknown one refused with the list; a COLLADA clip's span
    p2 = os.path.join(d, 'takes.fbx')
    write_fbx_ascii(p2, fbx_tree(fighter, [('Idle', gl, 0), ('Swing', gl, 0)], Convention()))
    try:
        AI.convert(p2, sk, take='Nope')
        msg = ''
    except AI.AnimError as e:
        msg = str(e)
    res = AI.convert(p2, sk, take='swing')
    check('takes: an unknown take refused with the file\'s takes listed; one chosen by name (any case); the first by '
          'default', ('Idle, Swing' in msg, res.info['take'], AI.convert(p2, sk).info['take']), (True, 'Swing', 'Idle'))
    p3 = os.path.join(d, 'clips.dae')
    write_dae(p3, fighter, gl, Convention(), clips=[('Whole', 0, n - 1), ('Middle', 3, 9)])
    res = AI.convert(p3, sk, take='Middle')
    wl, ww, probs = compare(fighter, mot, res, first=3, n=7)
    check('a COLLADA clip (Middle: 3-9): its span, 7 frames as vanilla\'s', (res.info['frames'], wl < LOCAL_TOL, probs),
          (7, True, []))
    # a given scale: positions x the scale
    res = AI.convert(p, sk, scale=0.5)
    m = O.Omo(res.main)
    h = sk.hashes[next(b for b in (fighter.by_hash.get(nd[1]) for nd in mot['main'].nodes)
                       if b is not None and sk.parents[b] >= 0 and np.linalg.norm(sk.rest[b][:3, 3]) > 1)]
    a0 = np.array(m.sample(h, 0)[0])
    b0 = np.array(mot['main'].sample(h, 0)[0])
    check('a given scale (0.5): positions halved, reported as given', (bool(np.allclose(a0, b0 * 0.5, atol=1e-3)),
                                                                      res.info['scale_given']), (True, True))
    # parts: "all" / "none"
    res_all = AI.convert(p, sk, auto_parts='all')
    res_none = AI.convert(p, sk, auto_parts='none')
    check('parts: "all" writes every part pack whose bones the file has (%s), "none" only main' % ', '.join(
        sorted(res_all.parts)), (sorted(res_all.parts) == sorted(res_all.forced), res_none.parts),
        (True, {}))


def other_skeleton_check(a, b, work):
    """a's motion on b's skeleton: refused"""
    mot = a.motion(sorted(n.split('Main')[-1][3:-4] for st, e in a.packs if st == 'main' for n, _d in e)[0])
    p = os.path.join(work, 'files', 'other_%s_on_%s.dae' % (a.label, b.label))
    write_dae(p, a, a.locals(mot), Convention())
    try:
        AI.convert(p, b.skel)
        msg = 'imported'
    except AI.AnimError as e:
        msg = str(e)
    check('%s\'s animation onto %s\'s skeleton: refused ("%s...")' % (a.label, b.label, msg[:120]), msg != 'imported',
          True)


def malformed_checks(work):
    d = os.path.join(work, 'files')
    cases = {'cut.fbx': b'Kaydara FBX Binary  \x00\x1a\x00' + struct.pack('<I', 7400) + struct.pack('<III', 0xFFFFFF, 1, 1),
             'six.fbx': b'; FBX 6.1.0 project file\nFBXHeaderExtension: {\n}\nObjects: {\n}\n',
             'junk.fbx': b'\x00\x01garbage' * 10, 'bad.dae': b'<COLLADA><library_visual_scenes>',
             'empty.dae': b'<?xml version="1.0"?><COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" '
                          b'version="1.4.1"><library_visual_scenes><visual_scene id="s"/></library_visual_scenes>'
                          b'</COLLADA>'}
    out = []
    for nm, blob in cases.items():
        p = os.path.join(d, nm)
        open(p, 'wb').write(blob)
        try:
            AI.load(p)
            out.append((nm, 'read'))
        except AI.AnimError:
            out.append((nm, 'refused'))
        except Exception as e:                   # noqa: BLE001
            out.append((nm, 'raised %s' % type(e).__name__))
    check('malformed files (a cut binary FBX, FBX 6, junk, broken / empty COLLADA): refused with a message',
          out, [(nm, 'refused') for nm in cases])


# ---------------------------------------------------------------- a build with FBX / COLLADA motions
def snapshot(*dirs):
    import hashlib
    out = {}
    for d in dirs:
        for root, _ds, fs in os.walk(d):
            for f in fs:
                p = os.path.join(root, f)
                out[p] = hashlib.sha1(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else 'link'
    return out


def build_checks(work, data, exe, zss, s4c=None):
    import tempfile
    from sm4shclonetool.session import Session
    from sm4shclonetool import exe as X
    inp = os.path.join(work, 'build_in')
    os.makedirs(inp, exist_ok=True)
    mot = zss.motion('Attack11')
    gl = zss.locals(mot)
    dae = os.path.join(inp, 'Spin.dae')
    write_dae(dae, zss, gl, Convention(k=BLENDER_K, ra=ZUP, s=100.0, arm='A'), mode='trs', up='Z_UP', meter=0.01)
    fbx = os.path.join(inp, 'SpinB.fbx')
    write_fbx_binary(fbx, fbx_tree(zss, [('Take 001', gl, 0)], Convention(k=BLENDER_K, ra=ZUP), up=2, unit=100.0))
    hand = os.path.join(inp, 'Hand.fbx')
    write_fbx_ascii(hand, fbx_tree(zss, [('Take 001', gl, 0)], Convention()))
    proj = os.path.join(work, 'project')
    if os.path.exists(proj):
        shutil.rmtree(proj)
    os.makedirs(proj)
    items = [{'what': 'motion', 'target': 'szerosuit', 'name': 'FbxSpin', 'omo': fbx, 'copy': 'Attack11'},
             {'what': 'motion', 'target': 'szerosuit', 'name': 'DaeSpin', 'omo': dae, 'loop': True, 'frames': '2-12'},
             {'what': 'motion', 'target': 'szerosuit', 'name': 'OmoSpin', 'omo': os.path.join(inp, 'spin.omo'),
              'parts': {'lhand': hand}}]
    open(os.path.join(inp, 'spin.omo'), 'wb').write(PAC.Pac.load(os.path.join(
        data, 'fighter', 'szerosuit', 'motion', 'body', 'main.pac')).get('FitSZerosuitBodyMainC00Attack11.omo'))
    before_in = snapshot(inp, os.path.join(data, 'fighter', 'szerosuit'))
    tmp_before = set(os.listdir(tempfile.gettempdir()))
    log = []
    s = Session(data, proj, exe, None, log=log.append)
    _reg, _r, errors, _n, files, exe_items = s.plan([], [], items)
    rep = [f for f in files if 'convention' in f]
    check('plan: the FBX / COLLADA motions convert (%d reports: the convention and the frames); no errors' % len(rep),
          (errors, len(rep), all('frames' in f and 'convention:' in f for f in rep)), ([], 3, True))
    for f in rep:
        print('     ' + f[:400])
    bad = s.plan([], [], [dict(items[0], name='Bad', omo=os.path.join(work, 'files', 'refused.fbx')),
                          dict(items[0], name='Bad2', take='Nope')])[2]
    check('plan: a refused convention and an unknown take are errors (%d)' % len(bad), len(bad), 2)
    pre = snapshot(proj)
    try:
        s.build([], [], imports=[dict(items[0], name='Bad', omo=os.path.join(work, 'files', 'refused.fbx'))])
        raised = False
    except Exception:                            # noqa: BLE001
        raised = True
    check('build with a refused file: refused, the project untouched', (raised, snapshot(proj) == pre), (True, True))
    s = Session(data, proj, exe, None, log=log.append)
    summary = s.build([], [], imports=items)
    pkg = os.path.join(proj, 'INSTALL_TO_data')
    root = os.path.join(pkg, 'fighter', 'szerosuit', 'motion', 'body')
    mp = PAC.Pac.load(os.path.join(root, 'main.pac'))
    reg = s.reg
    recs = {r['name']: r for r in reg['imports']['motions']['szerosuit']}
    skel_key, skel = I.skeleton(I.Target(reg, 'szerosuit', pkg, data))
    want_f = AI.convert(fbx, skel)
    want_d = AI.convert(dae, skel, want='2-12')
    check('build: 3 motions (FbxSpin, DaeSpin, OmoSpin) numbered after the game\'s, their .omo in main.pac = the '
          'conversion of the file', ([n for _t, n, _i in summary['imported']['motions']],
                                     mp.get('FitSZerosuitBodyMainZ00FbxSpin.omo') == want_f.main,
                                     mp.get('FitSZerosuitBodyMainZ00DaeSpin.omo') == want_d.main,
                                     O.Omo(mp.get('FitSZerosuitBodyMainZ00DaeSpin.omo')).frames),
          (['FbxSpin', 'DaeSpin', 'OmoSpin'], True, True, 11))
    parts_ok = []
    for nm, res in (('FbxSpin', want_f), ('DaeSpin', want_d)):
        for stem, blob in res.parts.items():
            pp = PAC.Pac.load(os.path.join(root, stem + '.pac'))
            tag = I._part_tag(pp, 'FitSZerosuitBody') or stem.capitalize()
            pname = 'FitSZerosuitBody%sZ00%s.omo' % (tag, nm)
            parts_ok.append((stem, pp.get(pname) == blob, recs[nm]['part_hashes'].get(stem) == PAC.anim_hash(pname)))
    hp = PAC.Pac.load(os.path.join(root, 'lhand.pac')).get('FitSZerosuitBodyLhandZ00OmoSpin.omo')
    hand_res = AI.convert(hand, skel)
    check('build: the part animations the files move (%s) in their packs, their hashes in the records; an FBX as an '
          '.omo motion\'s lhand part = that file\'s left-hand bones' % ', '.join(sorted(want_f.parts)),
          (all(a and b for _s, a, b in parts_ok), len(parts_ok) >= 2, hp == hand_res.forced.get('lhand'),
           recs['OmoSpin']['part_hashes'].get('lhand') == PAC.anim_hash('FitSZerosuitBodyLhandZ00OmoSpin')),
          (True, True, True, True))
    wl, ww, probs = compare(zss, mot, want_f)
    check('build: FbxSpin\'s files match vanilla Attack11 (local %.1e, world %.1e)' % (wl, ww),
          (wl < LOCAL_TOL, ww < WORLD_TOL, probs), (True, True, []))
    logtext = '\n'.join(log)
    check('build log: each converted file\'s report (format, convention, frames)', all(
        ('motion %s: %s' % (n, f) in logtext) for n, f in (('FbxSpin', 'SpinB.fbx'), ('DaeSpin', 'Spin.dae'))), True)
    after_in = snapshot(inp, os.path.join(data, 'fighter', 'szerosuit'))
    tmp_after = {x for x in set(os.listdir(tempfile.gettempdir())) - tmp_before if 's4ct' in x or 'anim' in x}
    check('nothing written outside the project: the input files, the data folder unchanged, no temporary files left',
          (after_in == before_in, sorted(tmp_after)), (True, []))
    if exe:
        e5 = os.path.join(proj, 'INSTALL_TO_code', 'cross_f.rpx')
        mreg = X.inspect(e5)['registry']
        mrec = {r['name']: r for r in mreg['imports']['motions']['szerosuit']}
        check('the executable: its marker has the 3 motions with their part hashes',
              ({k: v['part_hashes'] for k, v in mrec.items()}, sorted(mrec)),
              ({k: v['part_hashes'] for k, v in recs.items()}, ['DaeSpin', 'FbxSpin', 'OmoSpin']))
        o = os.path.join(work, 'import_exe_test.txt')
        with open(o, 'w') as f:
            rc = subprocess.call([sys.executable, os.path.join(HERE, 'import_exe_test.py'), e5, exe], stdout=f,
                                 stderr=subprocess.STDOUT)
        text = open(o).read()
        check('import_exe_test on this build (the grown motion table with the converted animations\' hashes, the part '
              'tables with their part hashes): %d ok (exit %d)' % (text.count('\nok ') + text.startswith('ok '), rc),
              [x for x in text.splitlines() if x.startswith('FAIL')] + ([] if rc == 0 else ['exit %d' % rc]), [])
    # a rebuild: the same files
    s = Session(data, proj, exe, None, log=lambda t: None)
    snap = snapshot(pkg)
    s.build([], [], imports=items)
    check('a rebuild with the same FBX / COLLADA imports: the package unchanged', snapshot(pkg) == snap, True)
    if s4c:
        import import_test as IT
        n0 = len(IT.RES)
        IT.sm4shcommand(work, proj, data, s.reg.get('imports') or {}, s4c, fighters=('szerosuit',))
        RES.extend(IT.RES[n0:])
        FAILS.extend(r[5:] for r in IT.RES[n0:] if r.startswith('FAIL'))
    return proj


def run(work, data, vfighter=None, exe=None, extra=(), s4c=None):
    os.makedirs(os.path.join(work, 'files'), exist_ok=True)
    fighters = []
    for nm in sorted(os.listdir(os.path.join(data, 'fighter'))):
        vbn = os.path.join(data, 'fighter', nm, 'model', 'body', 'c00', 'model.vbn')
        md = os.path.join(data, 'fighter', nm, 'motion', 'body')
        if os.path.exists(vbn) and os.path.exists(os.path.join(md, 'main.pac')):
            fighters.append(Fighter(nm, vbn, md))
    kvbn = os.path.join(vfighter or '', 'kirby', 'model', 'body', 'c00', 'model.vbn')
    for sub in ('foxbody', 'szerosuitbody'):
        md = os.path.join(data, 'fighter', 'kirby', 'motion', sub)
        if vfighter and os.path.exists(kvbn) and os.path.exists(os.path.join(md, 'main.pac')):
            fighters.append(Fighter('kirby_' + sub, kvbn, md))
    for d in extra:
        vbn = os.path.join(d, 'model', 'body', 'c00', 'model.vbn')
        if os.path.exists(vbn) and os.path.exists(os.path.join(d, 'motion', 'body', 'main.pac')):
            fighters.append(Fighter(os.path.basename(os.path.normpath(d)), vbn, os.path.join(d, 'motion', 'body')))
    check('fighters with motions to round-trip: %s' % ', '.join(f.label for f in fighters), len(fighters) >= 2, True)
    assimp = shutil.which('assimp')
    if not assimp:
        RES.append('skip assimp (an independent FBX / COLLADA writer) is not installed')
        print(RES[-1])
    curve_checks()
    for f in fighters:
        tails = [t for t in ('Attack11', 'Wait1', 'SpecialHi') if f.motion(t)]
        if not tails:
            names = sorted({n.split('Main', 1)[-1][3:-4] for st, e in f.packs if st == 'main' for n, _d in e})
            tails = names[:2]
        for t in tails[:3 if f.label == 'szerosuit' else 1]:
            roundtrip(f, t, work, assimp)
    zss = next((f for f in fighters if f.label == 'szerosuit'), fighters[0])
    edge_checks(zss, work)
    others = [f for f in fighters if f is not zss]
    if others:
        other_skeleton_check(others[0], zss, work)
    malformed_checks(work)
    if os.path.exists(os.path.join(data, 'fighter', 'szerosuit', 'script', 'animcmd', 'body', 'motion.mtable')):
        build_checks(work, data, exe, zss, s4c)


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    work, data = a[0], a[1]
    vfighter = a[2] if len(a) > 2 and a[2] != '-' else None
    exe = a[3] if len(a) > 3 and a[3] != '-' else None
    run(work, data, vfighter, exe, a[4:], os.environ.get('SM4SHCOMMAND_RUN'))
    print('\n%d checks, %d failed' % (len(RES), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
