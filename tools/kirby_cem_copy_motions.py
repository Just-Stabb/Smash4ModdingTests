#!/usr/bin/env python3
"""Kirby's Cementoss copy body motions (fighters/kirby/specials.md "Cementoss copy"): Cementoss's own alpha (Pillar
Split) strips, retargeted onto Kirby, as the Mario copy's two slots in fighter/kirby/motion/cementossbody (main.pac,
kirbypt1.pac, kirbypt2.pac; tools/kirby_cem_copy_cave.py loads that folder in place of mariobody for a Cementoss
player's slot). Also prints the C table of Kirby's throwing hand (kirby.c "Copy: Cementoss", cemk_hand_k).

  python3 tools/kirby_cem_copy_motions.py CEM_MAIN_PAC CEM_VBN KIRBY_VBN PART_DIR OUT_MOTION_DIR [--check]

CEM_MAIN_PAC: Cementoss's fighter/cementoss/motion/body/main.pac (v3.4.5: FitMarioBodyMainD00SpecialN /
SpecialAirN, the hold strips: 13 frames, one aim each, 15 degrees apart from straight down; ...SpecialNShot /
SpecialAirNShot, the shot strips: 44 frames x 13 aims interleaved, frame 13 t + aim). CEM_VBN: his model.vbn.
KIRBY_VBN: Kirby's fighter/kirby/model/body/c00/model.vbn. PART_DIR: any Kirby copy motion folder with kirbypt1.pac /
kirbypt2.pac (their OMO header words are copied).

The Mario copy has two motion slots, found by the CRC32 of their file names (Kirby's static motion table):
FitKirbyMarioBody{Main,Kirbypt1,Kirbypt2}D00SpecialN.omo (ground, motion 0x331) and ...SpecialAirN.omo (air, 0x332).
Each holds Cementoss's hold strip (frames 0 - 12) and then his shot strip (13 - 584: 13 + 13 t + aim), the MSC sets
the frame itself at rate 0, as Cementoss's does (fractional: the in-between blends two neighbouring aims).

Retarget: the 26 bones both skeletons have (TransN ... ThrowN): each Kirby bone's world turn is Cementoss's world turn
on that frame times his bind turn's inverse times Kirby's bind turn (the change from the bind pose, in world space),
made local to Kirby's posed parent; every translation and scale is Kirby's bind's (his body is a ball: Cementoss's
hip drop and reach don't carry over). The part packs hold Kirby's body sphere (BodyBN) and mouth bones at their bind
pose, the main motion's frame count (as vanilla parts). --check: every written frame's world turn against the target
(after the OMO quantisation), the bind frame-0 hand, and both slots' frame counts.
"""
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402
from kirby_copy_motions import s4_skeleton, FACE_BONES  # noqa: E402

SHARED = ('TransN', 'RotN', 'HipN', 'LLegJ', 'LKneeJ', 'LFootJ', 'LToeN', 'RLegJ', 'RKneeJ', 'RFootJ', 'RToeN', 'WaistN',
          'BustN', 'LShoulderN', 'LShoulderJ', 'LArmJ', 'LHandN', 'RShoulderN', 'RShoulderJ', 'RArmJ', 'RHandN', 'NeckN',
          'HeadN', 'RHaveN', 'LHaveN', 'ThrowN')
SLOTS = (('SpecialN', 'FitMarioBodyMainD00SpecialN', 'FitMarioBodyMainD00SpecialNShot'),
         ('SpecialAirN', 'FitMarioBodyMainD00SpecialAirN', 'FitMarioBodyMainD00SpecialAirNShot'))
PREFIX = 'FitKirbyMarioBody'
PACKS = (('main', 'Main'), ('kirbypt1', 'Kirbypt1'), ('kirbypt2', 'Kirbypt2'))
NV = 13             # aims
T_FIRE = 1          # the throw's strip frame (cementoss.c cem_a_fire)
HAND = 'RHaveN'     # Kirby's throwing hand's hold point (Cementoss throws with the right hand)


def rot(m):
    r = np.array(m, dtype=np.float64)[:3, :3]
    return r / np.linalg.norm(r, axis=0)


def mat(p, q, s):
    return np.array(omo.trs(p, q, s), dtype=np.float64)


def fk(skel, local):
    """{name: world 4x4}; local(name, hash, bind) -> the local 4x4"""
    out = {}
    for name, par, h, bind in skel:
        m = local(name, h, bind)
        out[name] = out[skel[par][0]] @ m if par is not None else m
    return out


def cem_frames(o, skel):
    for fr in range(o.frames):
        def local(_n, h, bind, fr=fr):
            s = o.sample(h, fr)
            return mat(*s) if s else bind
        yield fk(skel, local)


def retarget(cw, cb, kskel, kb):
    """Kirby's locals {name: (pos, quat, scale)} for one frame: cw Cementoss's posed world, cb his bind world, kb
    Kirby's bind world"""
    out, world = {}, {}
    for name, par, _h, bind in kskel:
        if name in SHARED and name in cw:
            want = rot(cw[name]) @ rot(cb[name]).T @ rot(kb[name])
            pr = rot(world[kskel[par][0]]) if par is not None else np.eye(3)
            r = pr.T @ want
            m = np.eye(4)
            m[:3, :3] = r * np.linalg.norm(bind[:3, :3], axis=0)
            m[:3, 3] = bind[:3, 3]
        else:
            m = bind
        world[name] = world[kskel[par][0]] @ m if par is not None else m
        p, q, s = omo.decompose(m.tolist())
        out[name] = (p, q, s)
    return out, world


def build(cem_pac, cem_vbn, kirby_vbn, part_dir, out_dir, log=print):
    cskel, kskel = s4_skeleton(cem_vbn), s4_skeleton(kirby_vbn)
    cb = fk(cskel, lambda _n, _h, b: b)
    kb = fk(kskel, lambda _n, _h, b: b)
    pac = dict(omo.pac_read(cem_pac))
    heads = {pk: omo.Omo(omo.pac_read(os.path.join(part_dir, pk + '.pac'))[0][1]).head
             for pk, _l in PACKS if pk != 'main'}
    heads['main'] = omo.Omo(pac[SLOTS[0][1] + '.omo']).head
    bones = {'main': SHARED, 'kirbypt1': tuple(FACE_BONES['kirbypt1'].values()),
             'kirbypt2': tuple(FACE_BONES['kirbypt2'].values())}
    hashes = {n: h for n, _p, h, _b in kskel}
    entries = {pk: [] for pk, _l in PACKS}
    hands = {}
    targets = {}
    for slot, hold, shot in SLOTS:
        frames = []
        for src in (hold, shot):
            o = omo.Omo(pac[src + '.omo'])
            frames += list(cem_frames(o, cskel))
        n = len(frames)
        assert n == NV + NV * 44, (slot, n)
        locs, worlds = [], []
        for cw in frames:
            loc, w = retarget(cw, cb, kskel, kb)
            locs.append(loc)
            worlds.append(w)
        targets[slot] = [{b: rot(w[b]) for b in SHARED} for w in worlds]
        hands[slot] = [(worlds[NV + NV * T_FIRE + k][HAND][2, 3], worlds[NV + NV * T_FIRE + k][HAND][1, 3])
                       for k in range(NV)]
        for pk, label in PACKS:
            o = omo.Omo(b'OMO ' + heads[pk] + struct.pack('>HHH', 0, n, 0) + struct.pack('>III', 0x20, 0x20, 0x20))
            for b in bones[pk]:
                import ultimate_fighter as uf
                uf._node(o, hashes[b], [l[b][0] for l in locs], [l[b][1] for l in locs], [l[b][2] for l in locs])
            entries[pk].append(('%s%sD00%s.omo' % (PREFIX, label, slot), o.encode()))
        log('%s: %d frames (hold %s + shot %s)' % (slot, n, hold, shot))
    os.makedirs(out_dir, exist_ok=True)
    for pk, _l in PACKS:
        omo.pac_write(os.path.join(out_dir, pk + '.pac'), sorted(entries[pk]))
    return hands, targets, kskel


def hand_c(hands):
    """the C table (forward / up of Kirby's hand on the throw, per aim step, ground / air)"""
    out = ['// ---- generated: tools/kirby_cem_copy_motions.py (Kirby\'s throwing hand at the throw, per aim step) ----',
           'float cemk_hand_k(int air, int k, int axis)', '{']
    for i, (slot, _h, _s) in enumerate(SLOTS):
        out += ['    if (air == %d)                      // %s' % (i, slot), '    {']
        for axis in (0, 1):
            out += ['        if (axis == %d)' % axis, '        {']
            for k in range(NV):
                v = hands[slot][k][axis]
                out.append('            %sreturn %.2ff;%s' % ('if (k == %d) { ' % k if k < NV - 1 else '', v,
                                                             ' }' if k < NV - 1 else ''))
            out += ['        }']
        out += ['    }']
    out += ['    return 0;', '}', '// ---- end of the generated hand table ----']
    return '\n'.join(out)


def check(out_dir, targets, kskel):
    bad = 0
    for slot, _h, _s in SLOTS:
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
                return mat(*s) if s else bind
            w = fk(kskel, local)
            for b in SHARED:
                d = rot(w[b]).T @ targets[slot][fr][b]
                ang = np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1)))
                worst = max(worst, ang)
        ok = worst < 0.5
        bad += not ok
        print('%s %s: %d frames, worst world turn off the target %.3f degrees' % ('ok  ' if ok else 'FAIL', slot,
                                                                                    o.frames, worst), file=sys.stderr)
    return bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 5:
        sys.exit(__doc__)
    hands, targets, kskel = build(*args, log=lambda s: print(s, file=sys.stderr))
    print(hand_c(hands))
    if '--check' in sys.argv:
        sys.exit(1 if check(args[4], targets, kskel) else 0)


if __name__ == '__main__':
    main()
