#!/usr/bin/env python3
"""Cementoss v3.4.2: forward air, the jabs (his forward tilt is jab 1: cem_jab) and down air, the script and motion
side (fighters/cementoss/README.md "v3.4.2").

  python3 -I tools/cementoss_v342.py motions BODY_IN BODY_OUT HIS_VBN
  python3 -I tools/cementoss_v342.py scripts GAME_IN GAME_OUT BODY HIS_VBN
  python3 -I tools/cementoss_v342.py report GAME BODY HIS_VBN [OLD_GAME OLD_BODY]

BODY_IN / GAME_IN: v3.4.1's motion/body/main.pac and script/animcmd/body/game.bin; BODY (scripts / report): the
motions built by `motions` (the down air's hitboxes follow his scaled legs).

The user: "Cementoss' forward air and forward tilt/jab hitboxes are much larger than the visual", "Forward air and
Forward tilt/jab should be large and match the effect as well, but not so large that it extends as far as it used to no
where near the visual", "Hitboxes are fine reaching into the depth axis, just not missing opponents who may not be on
the axis Cementoss is standing in", "make Cementoss' legs larger and hitboxes larger for down air; it's hard to hit".

Every hitbox made here is on TransN (bone 0) with its centre on the plane he stands in (depth 0), never off it
(directly or through a bone that moves in depth); its height / forward follow what is drawn, frame by frame where it
moves. TransN is turned 20 degrees toward the camera in his MHUR-sourced motions (the facing rule, README "Facing
fix": yaw -20 in the jabs, forward air, Wait ...), so a bone-0 offset straight ahead (X 0) lands sin 20 x Z off the
plane: v3.4.1's forward air's far sphere (Z 29.36) sat 10.0 into the depth, its jab sphere 3.6. The offsets written
here are the plane's point taken into TransN's frame at that motion frame (X = -sin 20 x forward, Z = cos 20 x
forward): the centre's depth 0 (`report` checks it frame by frame) (the same ID made again each frame: its hit log is kept, Hitbox_Hold given again after it as its help says).
Damage, angles, knockback, hitlag, the Extra fields (HitstopMul, SelfHitstopFrames ...) and IDs come from v3.4.1's
own hitboxes (the template each sphere is copied from); the cement mark (x2 its damage) follows every hitbox.

- jabs 1 / 2 (C00Attack11 / 12): the hand's glow (PtcCementossHandGlow on his hand, from the v3.4.1 effect.bin and
  ptcl: visible extents per frame) followed frame by frame by ID 0; ID 1 on the hit light (PtcCementossAtkLight,
  EFFECT_FLIP at TransN Y 0.65 Z 19.5: low in front) from the frame it shows.
- jab 3 (C00Attack13): its burst (PtcCementossJab3 emitters 0 - 2: the dense part; emitter 4's fading ring that
  grows to 37 ahead not covered) by ID 0 at the burst's centre; ID 1 on its floor light (Jab3Light) from frame 15.
- forward air (C05AttackAirF): the swinging hand's glow followed (ID 0), the hit light (ID 1) from frame 15.
- down air (C05AttackAirLw): his legs x DAIR_LEG_PEAK (LLegJ / RLegJ scale, the whole leg with them: thigh, shin,
  foot), up from frame 3, held over the link hits and the chop, back to 1 by frame 26; the hitboxes on the scaled
  legs' own places frame by frame (their depth dropped), each radius x DAIR_SIZE.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CEMENT_MUL = 2.0                # every hitbox of his x2 on his cement (cementoss_v33.CEMENT_ALL)
CEMENT_VAR = 0x0F000317         # VAR_23 (cementoss_build.CEMENT_VAR)
HIT = ('Hitbox', 'Special_Hitbox', 'Extra_Special_Hitbox')

# the hit light (PtcCementossAtkLight): EFFECT_FLIP at TransN (0, 0.65, 19.5); visible Z 13.8 - 22.9, Y -3.9 - 5.2
# (on the plane: 18.3 ahead at its middle). Covered from its near edge to its middle (19.0 ahead): its far half, low
# on the floor, isn't, so the move's reach stays short of v3.4.1's (21.0 on the plane at hand height)
LIGHT = (2.5, 15.0, 4.0)        # (Y, Z, radius)

# per move: {window's first frame: [(frame, [(ID, template, Y, Z, radius)])]}; template: which v3.4.1 hitbox of that
# window the sphere copies ('t0' its first; dair: 'sweet' / 'sour' / 'link'). Frames are the scripts' (motion frames)
JAB1 = {14: [(14, [(0, 't0', 14.0, 9.0, 6.0), (1, 't0') + LIGHT]),             # glow Z 5.7 - 12.7, Y 10.5 - 17.5
             (15, [(0, 't0', 8.0, 8.2, 6.5)]),                                 # Z 3.5 - 12.9, Y 3.2 - 12.6
             (16, [(0, 't0', 4.5, 6.0, 7.0)])]}                                # Z 0.7 - 12.4 / -3.5 - 10.6, Y -2.7 - 11.4
JAB2 = {11: [(11, [(0, 't0', 15.0, 6.0, 5.5)]),                                # glow Z 4.8 - 7.1, Y 14.3 - 16.7
             (12, [(0, 't0', 9.5, 6.8, 5.5)]),                                 # Z 4.4 - 9.1, Y 7.2 - 11.9
             (13, [(0, 't0', 4.5, 3.0, 6.0), (1, 't0') + LIGHT])]}             # Z -1.4 - 5.7, Y 0.5 - 7.5; light at 13
# jab 3's burst: EFFECT_FOLLOW at TransN (-1.3, 13.4, 11.7); emitters 0 - 2 Z 4.5 - 22.2, Y 5.5 - 21.3 at their widest
JAB3_C = (13.4, 12.0)
JAB3_LIGHT = (2.5, 12.5, 4.5)   # Jab3Light: Z 7.7 - 16.8, Y -4.6 - 4.6 (from frame 15)
JAB3 = {12: [(12, [(0, 't0') + JAB3_C + (7.5,)])],
        18: [(18, [(0, 't0') + JAB3_C + (7.5,), (1, 't0') + JAB3_LIGHT])],
        23: [(23, [(0, 't0') + JAB3_C + (8.0,), (1, 't0') + JAB3_LIGHT])]}
# forward air: the hand's glow (Z -6.7 - 10.4, Y 12.9 - 30) as the arm swings up; the light from 15
FAIR = {13: [(13, [(0, 't0', 15.0, 6.5, 7.5)]),                                # glow Z 3.2 - 8.6, Y 12.9 - 19.6
             (15, [(0, 't0', 19.5, 6.0, 8.0), (1, 't0') + LIGHT]),             # Z -0.7 - 10.4, Y 15.4 - 26.3
             (17, [(0, 't0', 22.5, 2.0, 8.5)])]}                               # Z -6.7 - 10.1, Y 15.6 - 30.0
FAIR_FIRST = FAIR[13][0][1][0]  # the first frame's sphere: cem_fair_aim_x / _y (cementoss.c) aim the chase at it

DAIR_LEG_PEAK = 1.5             # his legs' scale over the hits (Ness's up air head: cementoss_v33's curve)
DAIR_LEG_KEYS = [(3, 1.0), (7, DAIR_LEG_PEAK), (20, DAIR_LEG_PEAK), (26, 1.0)]
DAIR_SIZE = 1.5                 # the hitboxes' radii x this (v3.4.1's: link 3.6 / 2.6 / 3.0, chop 5.04 / 3.64 / 3.0)
DAIR_LINK = (10, 13)            # the link hits' frames (Remove at 13)
DAIR_CHOP = (14, 16)            # the chop (Hit_Reset at 14, Remove at 16)
LEGS = {'L': ('LLegJ', 'LKneeJ', 'LFootJ', 'LToeN'), 'R': ('RLegJ', 'RKneeJ', 'RFootJ', 'RToeN')}


def leg_scale(f):
    k = DAIR_LEG_KEYS
    if f <= k[0][0]:
        return k[0][1]
    for (a, sa), (b, sb) in zip(k, k[1:]):
        if f <= b:
            u = (f - a) / float(b - a)
            u = u * u * (3 - 2 * u)
            return sa + (sb - sa) * u
    return k[-1][1]


def dair_points(w):
    """the scaled legs' points (Y, Z) in a frame's world: the thigh's middle (v3.4.1's LLegJ X 1.8 of its 3.5), the
    shin a third down from the knee (LKneeJ X 1.4), the ankle (LFootJ X 0.6)"""
    out = {}
    for side, (leg, knee, foot, toe) in LEGS.items():
        P = {n: np.array(w[n])[:3, 3] for n in (leg, knee, foot, toe)}
        pts = {'thigh': (P[leg] + P[knee]) / 2, 'shin': P[knee] + (P[foot] - P[knee]) / 3.0,
               'foot': P[foot] + 0.3 * (P[toe] - P[foot])}
        for k, v in pts.items():
            out[side + k] = (float(v[1]), float(v[2]), float(v[0]))     # (Y up, Z forward, X depth)
    return out


def dair_plan(o, bones):
    """{window: [(frame, spheres)]} from the scaled motion. Link hits (IDs 0 - 5, angle 365): both thighs, both
    shins, both ankles; the chop: the sweetspot IDs 0 - 3 on both thighs and shins (v3.4.1's bones and offsets), the
    sourspot IDs 4 / 5 on the ankles (the feet); radii v3.4.1's x DAIR_SIZE. Where they overlap the lower ID wins (the
    sweetspot down to about the shin's middle)"""
    import omo
    plan = {}

    def at(f, parts):
        p = dair_points(omo.world(o, bones, f))
        return (f, [(i, t) + p[side + pt][:2] + (r * DAIR_SIZE,) for i, (t, side, pt, r) in enumerate(parts)])
    plan[DAIR_LINK[0]] = [at(f, [('link', 'L', 'thigh', 3.6), ('link', 'R', 'thigh', 3.6), ('link', 'L', 'shin', 2.6),
                                 ('link', 'R', 'shin', 2.6), ('link', 'L', 'foot', 3.0), ('link', 'R', 'foot', 3.0)])
                          for f in range(*DAIR_LINK)]
    plan[DAIR_CHOP[0]] = [at(f, [('sweet', 'L', 'thigh', 5.04), ('sweet', 'R', 'thigh', 5.04), ('sweet', 'L', 'shin', 3.64),
                                 ('sweet', 'R', 'shin', 3.64), ('sour', 'L', 'foot', 3.0), ('sour', 'R', 'foot', 3.0)])
                          for f in range(*DAIR_CHOP)]
    return plan


def _p(c):
    return dict(zip(c.info.get('syntax') or [], c.params))


def local(o, bones, f, y, z):
    """a point on his plane (depth 0, y up, z forward: model space) in TransN's own frame at motion frame f"""
    import omo
    M = np.array(omo.world(o, bones, min(f, o.frames - 1))['TransN'], float)
    R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    return R.T @ (np.array([0.0, y, z]) - M[:3, 3])


def rebuild(sc, plan, o, bones, templates=None):
    """the script with each hitbox window's hitboxes (and their marks / holds) replaced by the plan's spheres (their
    centres on his plane at their frame: `local`)"""
    from cementoss_build import C
    import cementoss_borrow as BR
    out, fr, i, done = [], 0.0, 0, set()
    while i < len(sc):
        c = sc[i]
        if c.name == 'FRAME':
            fr = float(c.params[0])
        elif c.name == 'WAIT':
            fr += float(c.params[0])
        if c.name in HIT and int(fr) in plan and int(fr) not in done:
            start = int(fr)
            j, win = i, []
            while j < len(sc) and sc[j].name != 'Remove_All_Hitboxes' and sc[j].name not in ('FRAME', 'WAIT'):
                win.append(sc[j])
                j += 1
            hits = [x for x in win if x.name in HIT]
            held = {int(_p(x)['ID']) for x in win if x.name == 'Hitbox_Hold'}
            tmpl = dict(templates or {})
            tmpl.setdefault('t0', hits[0])
            for f, spheres in plan[start]:
                if f != start:
                    out.append(C('FRAME', Frames=float(f)))
                for (hid, t, y, z, r) in spheres:
                    h = _clone(tmpl[t])
                    lx, ly, lz = local(o, bones, f, y, z)
                    for k, v in (('ID', hid), ('Bone', 0), ('X', round(lx, 3)), ('Y', round(ly, 3)), ('Z', round(lz, 3)),
                                 ('Size', round(r, 3))):
                        BR.set_p(h, k, v)
                    out.append(h)
                    out.append(C('SET_FLOAT', Value=round(float(_p(h)['Damage']) * CEMENT_MUL, 2), Variable=CEMENT_VAR))
                    if held:
                        out.append(C('Hitbox_Hold', ID=hid, Mode=1))
            done.add(start)
            i = j
            continue
        out.append(c)
        i += 1
    assert done == set(plan), (sorted(done), sorted(plan))
    return out


def _clone(c):
    import copy
    return copy.deepcopy(c)


def motions(bin_, bout, his_vbn):
    import omo
    import nud_preview as NP
    import ultimate_fighter as UF
    hb, _ = NP.vbn_bind(his_vbn)
    hashes = {n: h for n, _p, h in hb}
    out = []
    for name, data in omo.pac_read(bin_):
        if name.endswith('MainC05AttackAirLw.omo'):
            o = omo.Omo(data)
            for bone in ('LLegJ', 'RLegJ'):
                bh = hashes[bone]
                smp = [o.sample(bh, f) for f in range(o.frames)]
                assert all(s is not None for s in smp), bone
                assert all(max(abs(c - 1.0) for c in s[2]) < 1e-4 for s in smp), (bone, 'already scaled')
                scl = [(leg_scale(f),) * 3 for f in range(o.frames)]
                UF._node(o, bh, np.array([s[0] for s in smp]), np.array([s[1] for s in smp]), np.array(scl))
                new = o.nodes.pop()
                at = [k for k, nd in enumerate(o.nodes) if nd[1] == bh]
                o.nodes[at[0]] = new
            print('C05AttackAirLw: LLegJ / RLegJ x %.2f (frames %d - %d), back to 1 by %d'
                  % (DAIR_LEG_PEAK, DAIR_LEG_KEYS[1][0], DAIR_LEG_KEYS[2][0], DAIR_LEG_KEYS[-1][0]))
            data = o.encode()
        out.append((name, data))
    omo.pac_write(bout, out)


def _motion(pac, key):
    import omo
    d = dict(omo.pac_read(pac))
    return omo.Omo(d[[k for k in d if k.endswith('Main%s.omo' % key)][0]])


def scripts(gin, gout, body, his_vbn):
    import acmd
    import omo
    g = acmd.ACMDFile.load(gin)
    bones = omo.vbn_read(his_vbn)
    S = lambda n: g.scripts[acmd.crc(n)]       # noqa: E731

    def put(n, sc):
        g.scripts[acmd.crc(n)] = sc
    put('attack11', rebuild(S('attack11'), JAB1, _motion(body, 'C00Attack11'), bones))
    put('attack12', rebuild(S('attack12'), JAB2, _motion(body, 'C00Attack12'), bones))
    put('attack13', rebuild(S('attack13'), JAB3, _motion(body, 'C00Attack13'), bones))
    put('attackairf', rebuild(S('attackairf'), FAIR, _motion(body, 'C05AttackAirF'), bones))
    sc = S('attackairlw')
    after, tm = False, {}
    for c in sc:
        if c.name == 'Hit_Reset':
            after = True
        if c.name in HIT:
            hid = int(_p(c)['ID'])
            if not after and hid == 0:
                tm['link'] = c
            if after and hid == 0:
                tm['sweet'] = c
            if after and hid == 4:
                tm['sour'] = c
    assert set(tm) == {'link', 'sweet', 'sour'}, tm
    o = _motion(body, 'C05AttackAirLw')
    put('attackairlw', rebuild(sc, dair_plan(o, bones), o, bones, tm))
    g.save(gout)
    print('game.bin: jab 1 / 2 / 3, forward air, down air hitboxes on TransN, centres on his plane')


MOVES = [('jab 1', 'attack11', 'C00Attack11'), ('jab 2', 'attack12', 'C00Attack12'), ('jab 3', 'attack13', 'C00Attack13'),
         ('forward air', 'attackairf', 'C05AttackAirF'), ('down air', 'attackairlw', 'C05AttackAirLw')]


def active(g, name):
    """[(frame, [(ID, bone, X, Y, Z, size)])] for each frame a hitbox is out (the last made per ID)"""
    import acmd
    sc = g.scripts[acmd.crc(name)]
    fr, live, frames = 0.0, {}, {}
    ev = []
    for c in sc:
        if c.name == 'FRAME':
            fr = float(c.params[0])
        elif c.name == 'WAIT':
            fr += float(c.params[0])
        ev.append((fr, c))
    end = int(max(f for f, _c in ev)) + 1
    k = 0
    for f in range(end + 1):
        while k < len(ev) and ev[k][0] <= f:
            c = ev[k][1]
            if c.name in HIT:
                p = _p(c)
                live[int(p['ID'])] = (int(p['ID']), int(p['Bone']), float(p['X']), float(p['Y']), float(p['Z']),
                                      float(p['Size']))
            elif c.name == 'Remove_All_Hitboxes':
                live = {}
            k += 1
        if live:
            frames[f] = sorted(live.values())
    return sorted(frames.items())


def placed(o, bones, f, h):
    """a hitbox's centre (X depth, Y up, Z forward) in his model space at a motion frame (its bone's world, the
    offset in the bone's own frame, the bone's scale not applied to it)"""
    import omo
    w = omo.world(o, bones, min(f, o.frames - 1))
    # hitbox bones are joint ids (model.jtb: JOINTS); bone 0 TransN
    M = np.array(w[JOINTS[h[1]]], float)
    R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
    return R @ np.array(h[2:5]) + M[:3, 3]


JOINTS = {0: 'TransN', 4: 'LLegJ', 5: 'LKneeJ', 6: 'LFootJ', 7: 'LToeN', 8: 'RLegJ', 9: 'RKneeJ', 10: 'RFootJ'}


def report(game, body, his_vbn, old_game=None, old_body=None):
    import acmd
    import omo
    bones = omo.vbn_read(his_vbn)
    sets = [('new', acmd.ACMDFile.load(game), body)]
    if old_game:
        sets.insert(0, ('old', acmd.ACMDFile.load(old_game), old_body or body))
    for label, script, mot in MOVES:
        for tag, g, pac in sets:
            o = _motion(pac, mot)
            reach = [-1e9, 1e9, -1e9, 1e9, 0.0]   # on his plane: forward, back, top, bottom; |depth| of centres
            print('%s (%s) %s:' % (label, script, tag))
            for f, hs in active(g, script):
                row = []
                for h in hs:
                    c = placed(o, bones, f, h)
                    rp = float(np.sqrt(max(h[5] ** 2 - c[0] ** 2, 0.0)))     # its circle on the plane (depth 0)
                    reach[0] = max(reach[0], c[2] + rp)
                    reach[1] = min(reach[1], c[2] - rp)
                    reach[2] = max(reach[2], c[1] + rp)
                    reach[3] = min(reach[3], c[1] - rp)
                    reach[4] = max(reach[4], abs(c[0]))
                    row.append('ID%d bone %d r %.2f: depth %+.2f, up %.2f, forward %.2f (on the plane r %.2f)'
                               % (h[0], h[1], h[5], c[0], c[1], c[2], rp))
                print('  frame %2d: %s' % (f, '; '.join(row)))
            print('  on his plane: forward to %.1f, back to %.1f, up to %.1f, down to %.1f; centres off the plane at most '
                  '%.2f' % tuple(reach))


def main():
    a = sys.argv[1:]
    if a[:1] == ['motions'] and len(a) == 4:
        motions(*a[1:])
    elif a[:1] == ['scripts'] and len(a) == 5:
        scripts(*a[1:])
    elif a[:1] == ['report'] and len(a) in (4, 6):
        report(*a[1:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
