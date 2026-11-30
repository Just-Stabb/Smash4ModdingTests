#!/usr/bin/env python3
"""Cementoss v3.2: MHUR's face rig in his motions (fighters/cementoss/README.md "v3.2: the face").

v1 folded MHUR's ~70 face bones into `face` (the face didn't deform). v3.2 keeps the ones that move something
(fighters/cementoss/ue4_config.json `keep_late`, after v1's 81 bones so their indices stay): the 20 eyelids, 8 cheeks,
16 lips and the alternate-geometry type bones. This tool keys them in his motions from MHUR's own face animations
(Animation/fa, the Ch101 face rig; every costume's face rig is the same):

- what MHUR's face animations hold (read from the psa, checked against the bind): fa000_FaceIdle (3 s: eyelids / eyes
  open with one blink at 1.17 s), fa006_FaceAct001 (eyelids, cheeks, lips: his emote face), the lip poses fa100 -
  fa105. fa001 - fa005, fa007, fa008 (FaceAttackPre / Attack / DmgWeak / DmgStrong / Death, FaceAct002 / 003) move no
  bone: MHUR changes those faces by geometry (the type bones' alternate plates, shown by bone scale at run time: the
  scale isn't in the animation data) and material hide flags (ANS_MaterialVisiblity HideA / HideB), so they aren't
  keyed here (README: the user's decision);
- the blink (Smash fighters blink in their waits: Mario's material_anime_eyelid.pac blinks in A00Wait2 / 3 only):
  FaceIdle's eyelids and eyes in A00Wait2 / A00Wait3, a stretch of it with its blink in the middle of the motion;
- MHUR's ANS_FacialAnimation windows (their blends are 0: a cut) with a bone pose, at MHUR's time (these clips play
  at rate 1, from their frame 0: Smash frame = 60 x MHUR seconds): FaceAct001 in the side taunt (em007 0.134 s +
  0.454), the down taunt (em003 0.886 + 0.747) and the third win (em008 0.630 + 1.691). The up taunt's window is
  FaceAttackPre (no bones).

Locals: a face bone's local in his skeleton is MHUR's UE local (rotation r_parent^T r_child, translation x 0.13: its
bind is MHUR's, turned and scaled as a whole), so the psa keys go in as they are. Outside a window the bones hold their
bind (the same as every other motion, which doesn't key them).

  python3 -I tools/cementoss_face.py motions SRC VBN BODY.pac OUT_BODY.pac RESULT.pac OUT_RESULT.pac
  python3 -I tools/cementoss_face.py preview SRC MODEL_DIR BODY.pac RESULT.pac OUT.png
SRC: his rip (.../Ch101); VBN: a costume's model.vbn (v3.2's, with the face bones).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
import ue4_fighter as U  # noqa: E402

CONFIG = os.path.join(os.path.dirname(HERE), 'fighters', 'cementoss', 'ue4_config.json')
TYPES = ('eyetype_A', 'eyetype_B', 'eyetype_C', 'eyetype_D', 'facetype_X', 'mouthtype_A', 'mouthtype_B', 'wrinkle')
BLINK_BONES = ('eyelid', 'L_eye', 'R_eye')          # FaceIdle's blink: the eyelids and the eyes
BLINK = ['A00Wait2', 'A00Wait3']                      # body motions with FaceIdle's blink (as Mario's eyelid pac)
# (pac, motion) -> [(fa pose, MHUR window start s, duration s, clip start frame at 30 fps)]
WINDOWS = {
    ('body', 'J01AppealS'): [('fa006_FaceAct001', 0.134, 0.4539, 0)],      # em007 0 - 57
    ('body', 'J01AppealLw'): [('fa006_FaceAct001', 0.8862, 0.7471, 0)],    # em003 0 - 50
    ('result', 'J02Win3'): [('fa006_FaceAct001', 0.6301, 1.6912, 0)],      # em008 0 - 91
}


def face_bones():
    cfg = json.load(open(CONFIG))
    return [n for n in cfg['keep_late'] if n not in TYPES] + ['L_eye', 'R_eye']


def fa_locals(src, name, scale=0.13):
    """{bone: [(quaternion xyzw for omo, translation in Smash units)] per frame at 60 fps} of a face animation"""
    names, keys = U.read_psa(os.path.join(src, 'Animation', 'fa', name + '.psa'))
    idx = {n: i for i, n in enumerate(names)}
    out = {}
    for b in face_bones():
        k = keys[:, idx[b]]
        fr = []
        for f in range(len(k)):
            q = np.array([-k[f, 3], -k[f, 4], -k[f, 5], k[f, 6]])        # ue_world's convention (a non-root bone)
            q /= np.linalg.norm(q)
            fr.append((U.mat2q(U.qmat(q)), k[f, 0:3] * scale))
        # 30 -> 60 fps: in-betweens
        f60 = []
        for a, b2 in zip(fr[:-1], fr[1:]):
            f60.append(a)
            f60.append((U.slerp(a[0], b2[0], 0.5), (a[1] + b2[1]) / 2))
        f60.append(fr[-1])
        out[b] = f60
    return out


def bind_locals(vbn):
    """{bone: (quaternion, translation)} of a model.vbn's bind (its locals)"""
    import nud_preview
    bb, world = nud_preview.vbn_bind(vbn)
    world = [np.array(m) for m in world]
    out = {}
    for i, (n, p, _h) in enumerate(bb):
        m = world[i] if not 0 <= p < len(bb) else np.linalg.inv(world[p]) @ world[i]
        r = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
        out[n] = (U.mat2q(r), m[:3, 3].copy())
    return out, {n: h for n, _p, h in bb}, [n for n, _p, _h in bb]


def blink_centre(idle):
    """the frame (60 fps) of FaceIdle's blink: its upper eyelid's furthest from the first frame"""
    t = np.array([p for _q, p in idle['LT_eyelid_A']])
    return int(np.argmax(np.linalg.norm(t - t[0], axis=1)))


def add_tracks(data, tracks, hashes, order):
    """an OMO with tracks {bone: [(q, t)] per frame} appended (in vbn order: vanilla lists tracks in the model's
    bone order, tools/omo_sort.py); the motion's own tracks untouched"""
    import ultimate_fighter as UF
    o = omo.Omo(data)
    for b in order:
        if b not in tracks:
            continue
        fr = tracks[b]
        assert len(fr) == o.frames, (b, len(fr), o.frames)
        UF._node(o, hashes[b], np.array([t for _q, t in fr]), np.array([q for q, _t in fr]), np.ones((o.frames, 3)))
        new = o.nodes.pop()
        at = [k for k, n in enumerate(o.nodes) if n[1] == hashes[b]]
        if at:                              # a bone the motion already keys (the eyes): its track replaced in place
            o.nodes[at[0]] = new
        else:
            o.nodes.append(new)
    return o.encode()


def plan(src, vbn):
    """{(pac, motion): fn(frames) -> tracks}"""
    bind, hashes, order = bind_locals(vbn)
    idle = fa_locals(src, 'fa000_FaceIdle')
    c = blink_centre(idle)
    poses = {}

    def blink(n):
        start = c - n // 2
        return {b: [idle[b][(start + f) % len(idle[b])] for f in range(n)]
                for b in face_bones() if any(k in b for k in BLINK_BONES)}

    def window(spec):
        def fn(n):
            out = {b: [bind[b]] * n for b in face_bones()}
            for pose, t0, d, a in spec:
                if pose not in poses:
                    poses[pose] = fa_locals(src, pose)
                f0 = int(round(60.0 * (t0 - a / 30.0)))
                f1 = int(round(60.0 * (t0 + d - a / 30.0)))
                for b in face_bones():
                    for f in range(max(0, f0), min(n, f1)):
                        out[b][f] = poses[pose][b][0]
            return out
        return fn
    jobs = {('body', m): blink for m in BLINK}
    jobs.update({k: window(v) for k, v in WINDOWS.items()})
    return jobs, hashes, order, c


def motions(src, vbn, body_in, body_out, res_in, res_out):
    jobs, hashes, order, c = plan(src, vbn)
    print('FaceIdle blink at frame %d (60 fps)' % c)
    for pac, pin, pout in (('body', body_in, body_out), ('result', res_in, res_out)):
        ents = omo.pac_read(pin)
        out = []
        for name, data in ents:
            key = name.split('Main', 1)[-1][:-4] if name.endswith('.omo') else None
            job = jobs.get((pac, key))
            if job is not None:
                n = omo.Omo(data).frames
                data = add_tracks(data, job(n), hashes, order)
                print('%s %s: %d frames, %d face tracks' % (pac, key, n, len(job(n))))
            out.append((name, data))
        omo.pac_write(pout, out)


def _basis(head, leye, reye):
    """a view frame for the face: x from his right eye to his left, z out of the face, y up"""
    mid = (leye + reye) / 2
    x = leye - reye
    x /= np.linalg.norm(x)
    f = mid - head
    f -= x * (f @ x)
    f /= np.linalg.norm(f)
    y = np.cross(f, x)
    return mid, np.array([x, y, f])


def _ue_face(src, pose_locals):
    """MHUR's own: the Default psk skinned by UE (bind locals, the face bones from pose_locals {bone: (UE quaternion
    xyzw, UE translation)}): (items for nud_preview.draw (one per material, its colour texture), view frame (mid, basis),
    {point: position} of the face's points)"""
    path = os.path.join(src, 'Model', 'Default', 'Mesh', 'SK_Ch101_Default_00.psk')
    p = U.Psk(path)
    bind = p.bind_world()
    qs = [q for _n, _p, q, _t in p.bones]
    ts = [t for _n, _p, _q, t in p.bones]
    for k, n in enumerate(p.names):
        if n in pose_locals:
            qs[k], ts[k] = pose_locals[n]
    cur = U.ue_world(p.parent, qs, ts)
    skin = []
    for (r0, p0), (r1, p1) in zip(bind, cur):
        m0, m1 = np.eye(4), np.eye(4)
        m0[:3, :3], m0[:3, 3] = r0, p0
        m1[:3, :3], m1[:3, 3] = r1, p1
        skin.append(m1 @ np.linalg.inv(m0))
    pos = np.zeros((len(p.points), 3))
    tot = np.zeros(len(p.points))
    P = np.c_[p.points, np.ones(len(p.points))]
    for w, pt, b in p.weights:
        pos[pt] += w * (skin[b] @ P[pt])[:3]
        tot[pt] += w
    pos /= np.maximum(tot, 1e-9)[:, None]
    head = p.names.index('head')
    mid, B = _basis(cur[head][1], cur[p.names.index('L_eye')][1], cur[p.names.index('R_eye')][1])
    rel = (pos - mid) @ B.T * 0.13
    items = []
    for m in sorted(set(p.fmat.tolist())):
        sel = p.fmat == m
        wed = p.faces[sel]
        used = np.unique(wed)
        remap = np.full(len(p.wpoint), -1)
        remap[used] = np.arange(len(used))
        wp = rel[p.wpoint[used]]
        tri = remap[wed]
        fn = np.cross(wp[tri[:, 1]] - wp[tri[:, 0]], wp[tri[:, 2]] - wp[tri[:, 0]])
        nrm = np.zeros_like(wp)
        for k in range(3):
            np.add.at(nrm, tri[:, k], fn)
        col, _ao = U.textures_of(path, p.mats[m])
        items.append(dict(name=p.mats[m], pos=wp, nrm=nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9),
                          tri=tri, uv=p.wuv[used], img=U.load_rgba(col), wrap=(1, 1), cull=0))
    return items, rel


def _desc(p, i):
    out = set()
    for k in range(len(p.names)):
        q = p.parent[k]
        while q >= 0:
            if q == i:
                out.add(k)
                break
            q = p.parent[q]
    return out


def preview(src, model_dir, body, res, out_png):
    """his face (c00, his textures) at key frames, next to MHUR's own (the Default psk skinned in UE by the same face
    pose, MHUR's textures): both seen face on (a frame from the head bone and the eyes). Prints how far his posed face
    vertices are from MHUR's (the same points: his model keeps MHUR's vertex order per material)"""
    import nud_preview as NP
    from PIL import Image
    items, bones, bind = NP.load(model_dir)
    pacs = {'body': dict(omo.pac_read(body)), 'result': dict(omo.pac_read(res))}
    jobs, _h, _o, c = plan(src, os.path.join(model_dir, 'model.vbn'))
    bl, hs, order = bind_locals(os.path.join(model_dir, 'model.vbn'))
    names, keys = {}, {}
    for fa in ('fa000_FaceIdle', 'fa006_FaceAct001'):
        names[fa], keys[fa] = U.read_psa(os.path.join(src, 'Animation', 'fa', fa + '.psa'))
    n2 = omo.Omo(pacs['body'][[n for n in pacs['body'] if n.endswith('A00Wait2.omo')][0]]).frames
    shots = [('body', 'A00Wait2', 0, 'fa000_FaceIdle', (c - n2 // 2) // 2, 'Wait2 f0'),
             ('body', 'A00Wait2', n2 // 2 - 1, 'fa000_FaceIdle', (c - 1) // 2, 'Wait2 f%d: the blink' % (n2 // 2 - 1)),
             ('body', 'J01AppealS', 20, 'fa006_FaceAct001', 0, 'side taunt f20: FaceAct001'),
             ('result', 'J02Win3', 80, 'fa006_FaceAct001', 0, 'win 3 f80: FaceAct001'),
             ('body', 'J01AppealS', 60, None, 0, 'side taunt f60: bind')]
    size, view = 300, (0.0, -0.6, 3.6)

    def near(its):
        return [dict(it, tri=it['tri'][(np.abs(it['pos'][it['tri']]).max(axis=(1, 2)) < view[2])]) for it in its]
    rows = []
    for pac, m, f, fa, ff, text in shots:
        data = pacs[pac][[n for n in pacs[pac] if n.endswith('Main%s.omo' % m)][0]]
        o = omo.Omo(data)
        # the game holds a bone the motion doesn't key at its bind (vanilla Mario's motions key none of his fingers,
        # HatN, FaceN); omo.world takes identity there: the bind added as constant tracks for the render
        have = {nd[1] for nd in o.nodes}
        o = omo.Omo(add_tracks(data, {b: [bl[b]] * o.frames for b in bl if hs[b] not in have}, hs, order))
        posed = NP.pose(items, bones, bind, o, f)
        w = omo.world(o, bones, f)
        mid, B = _basis(np.array(w['HeadN'])[:3, 3], np.array(w['L_eye'])[:3, 3], np.array(w['R_eye'])[:3, 3])
        rel = [dict(it, pos=(it['pos'] - mid) @ B.T, nrm=it['nrm'] @ B.T) for it in posed]
        a = NP.label(NP.draw(near(rel), size, view), 'ours: ' + text)
        pl = {}
        if fa:
            idx = {n: k for k, n in enumerate(names[fa])}
            for bn in face_bones():
                k = keys[fa][min(ff, len(keys[fa]) - 1), idx[bn]]
                pl[bn] = (k[3:7], k[0:3])
        mh, _pts = _ue_face(src, pl)
        b = NP.label(NP.draw(near(mh), size, view), 'MHUR: %s' % (('%s f%d' % (fa, ff)) if fa else 'bind'))
        # the eye / lip region's vertices: his (the big face polygons) against MHUR's, same order per material
        errs = []
        for it, mi in zip([rel[k] for k in (34, 36, 37, 38)], [1, 3, 4, 5]):
            mm = [x for x in mh if x is not None][mi]
            if len(it['pos']) == len(mm['pos']):
                errs.append(float(np.abs(it['pos'] - mm['pos']).max()))
        print('%-28s max |his - MHUR| over the face materials: %s' % (text, ['%.4f' % e for e in errs]))
        rows.append(np.concatenate([a, b], 1))
    Image.fromarray(np.concatenate(rows, 0)).save(out_png)
    print(out_png)


def main():
    a = sys.argv[1:]
    if a[:1] == ['motions'] and len(a) == 7:
        motions(*a[1:])
    elif a[:1] == ['preview'] and len(a) == 6:
        preview(*a[1:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
