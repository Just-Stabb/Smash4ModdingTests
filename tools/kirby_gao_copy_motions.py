#!/usr/bin/env python3
"""Kirby's Incineroar copy body motions (fighters/kirby/specials.md "Incineroar copy"): Incineroar's own Darkest
Lariat (the port's FitKoopaBodyMainD00SpecialN / SpecialAirN, 118 frames each, from Ultimate's
fighter/gaogaen/motion/body/c00/f00specialn / f00specialairn) retargeted onto Kirby, as the Bowser copy's loop slots in
fighter/kirby/motion/gaogaenbody (main.pac, kirbypt1.pac, kirbypt2.pac; tools/kirby_copy_more_cave.py loads that
folder in place of koopabody for an Incineroar player's slot).

  python3 tools/kirby_gao_copy_motions.py GAO_MAIN_PAC GAO_VBN KIRBY_VBN KOOPABODY_DIR OUT_MOTION_DIR [--check]

GAO_MAIN_PAC: Incineroar's fighter/gaogaen/motion/body/main.pac. GAO_VBN: his model/body/c00/model.vbn. KIRBY_VBN:
Kirby's fighter/kirby/model/body/c00/model.vbn. KOOPABODY_DIR: Kirby's own fighter/kirby/motion/koopabody (its six
entries a pack are copied; the two loop slots replaced).

Ultimate's Kirby plays his own copy motion (kirby/motion/copy_gaogaen: not available here), Kirby-shaped, with the
same timing as Incineroar's (Kirby's copy scripts and Incineroar's game_specialn share their frames). Here the
lariat is Incineroar's motion on Kirby's body (an approximation of Kirby's own: the same spin, arms out, and frames).

The Bowser copy has six slots, found by the CRC32 of their file names (Kirby's static motion table):
FitKirbyKoopaBody{Main,Kirbypt1,Kirbypt2}D00SpecialN{Start,,End}.omo and SpecialAirN{Start,,End}.omo (motions 0x211 /
0x215 / 0x219, 0x21D / 0x221 / 0x225). Kirby's MSC (kirby.c "Copy: Incineroar") plays only the loop slots (0x215
ground, 0x221 air) for the whole lariat; the start / end slots are Kirby's own Fire Breath ones, kept.

Retarget: kirby_cem_copy_motions.retarget (the 26 shared bones' world turns, change from the bind pose; Kirby's bind
translations and scales), on his posed world turns made pure rotations first (polar(): his lariat's limb scale keys
shear the world matrices below them; Kirby keeps his own scale). The part packs hold Kirby's face bones at their bind pose with the main motion's frame count.
--check: every 7th written frame's world turns against the target (after the OMO quantisation), the part frame counts.
"""
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
from kirby_copy_motions import s4_skeleton, FACE_BONES  # noqa: E402
import kirby_cem_copy_motions as CM  # noqa: E402

SLOTS = (('SpecialN', 'FitKoopaBodyMainD00SpecialN'), ('SpecialAirN', 'FitKoopaBodyMainD00SpecialAirN'))
PREFIX = 'FitKirbyKoopaBody'
PACKS = CM.PACKS
FRAMES = 118


def polar(world):
    """{name: world 4x4} with each turn made a pure rotation (the nearest one, SVD): his lariat scales his limbs
    (x 1.1 - 1.4, Ultimate's scale keys), which shears the world matrices of the bones below; Kirby takes the turn only"""
    out = {}
    for k, m in world.items():
        u, _s, vt = np.linalg.svd(np.asarray(m, np.float64)[:3, :3])
        r = u @ vt
        if np.linalg.det(r) < 0:
            u[:, -1] *= -1
            r = u @ vt
        q = np.array(m, np.float64)
        q[:3, :3] = r
        out[k] = q
    return out


def build(gao_pac, gao_vbn, kirby_vbn, koopa_dir, out_dir, log=print):
    import ultimate_fighter as uf
    gskel, kskel = s4_skeleton(gao_vbn), s4_skeleton(kirby_vbn)
    gb = CM.fk(gskel, lambda _n, _h, b: b)
    kb = CM.fk(kskel, lambda _n, _h, b: b)
    pac = dict(omo.pac_read(gao_pac))
    own = {pk: dict(omo.pac_read(os.path.join(koopa_dir, pk + '.pac'))) for pk, _l in PACKS}
    bones = {'main': CM.SHARED, 'kirbypt1': tuple(FACE_BONES['kirbypt1'].values()),
             'kirbypt2': tuple(FACE_BONES['kirbypt2'].values())}
    hashes = {n: h for n, _p, h, _b in kskel}
    targets = {}
    for slot, src in SLOTS:
        o = omo.Omo(pac[src + '.omo'])
        assert o.frames == FRAMES, (src, o.frames)
        locs, worlds = [], []
        for gw in CM.cem_frames(o, gskel):
            loc, w = CM.retarget(polar(gw), gb, kskel, kb)
            locs.append(loc)
            worlds.append(w)
        n = len(locs)
        targets[slot] = [{b: CM.rot(w[b]) for b in CM.SHARED} for w in worlds]
        for pk, label in PACKS:
            name = '%s%sD00%s.omo' % (PREFIX, label, slot)
            assert name in own[pk], name
            head = omo.Omo(own[pk][name]).head
            out = omo.Omo(b'OMO ' + head + struct.pack('>HHH', 0, n, 0) + struct.pack('>III', 0x20, 0x20, 0x20))
            for b in bones[pk]:
                uf._node(out, hashes[b], [l[b][0] for l in locs], [l[b][1] for l in locs], [l[b][2] for l in locs])
            own[pk][name] = out.encode()
        log('%s: %d frames (%s)' % (slot, n, src))
    os.makedirs(out_dir, exist_ok=True)
    for pk, _l in PACKS:
        omo.pac_write(os.path.join(out_dir, pk + '.pac'), sorted(own[pk].items()))
    return targets, kskel


def check(out_dir, targets, kskel):
    bad = 0
    for slot, _s in SLOTS:
        o = omo.Omo(dict(omo.pac_read(os.path.join(out_dir, 'main.pac')))['%sMainD00%s.omo' % (PREFIX, slot)])
        for pk in ('kirbypt1', 'kirbypt2'):
            p = omo.Omo(dict(omo.pac_read(os.path.join(out_dir, pk + '.pac')))['%s%sD00%s.omo' % (
                PREFIX, pk.capitalize(), slot)])
            if p.frames != o.frames:
                print('FAIL %s %s: %d frames, main %d' % (slot, pk, p.frames, o.frames), file=sys.stderr)
                bad += 1
        worst = 0.0
        for fr in range(0, o.frames, 7):
            def local(_n, h, bind, fr=fr):
                s = o.sample(h, fr)
                return CM.mat(*s) if s else bind
            w = CM.fk(kskel, local)
            for b in CM.SHARED:
                d = CM.rot(w[b]).T @ targets[slot][fr][b]
                worst = max(worst, np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1))))
        ok = worst < 0.5 and o.frames == FRAMES
        bad += not ok
        print('%s %s: %d frames, worst world turn off the target %.3f degrees' % (
            'ok  ' if ok else 'FAIL', slot, o.frames, worst), file=sys.stderr)
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 5:
        sys.exit(__doc__)
    targets, kskel = build(*args, log=lambda s: print(s, file=sys.stderr))
    if '--check' in sys.argv:
        sys.exit(1 if check(args[4], targets, kskel) else 0)


if __name__ == '__main__':
    main()
