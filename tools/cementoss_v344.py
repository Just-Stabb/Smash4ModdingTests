#!/usr/bin/env python3
"""Cementoss v3.4.4: the air side special's body hit (fighters/cementoss/README.md "v3.4.4"), the script side.

  python3 -I tools/cementoss_v344.py scripts GAME_IN GAME_OUT
  python3 -I tools/cementoss_v344.py check GAME [VL]

GAME_IN: v3.4.2's script/animcmd/body/game.bin (the latest that changed it); VL: his
param/fighter/fighter_param_vl_cementoss.bin (its hurtboxes; `check` measures every sphere against them).

The user: "Also please add a body hit to Cementoss' air side special during the fall loop. The hitbox should be
extremely weak with good base knockback and no growth. It should also be smaller than his hurtbox inside of his core and
on his arms. The move should send up and away from him and send opponents into tumble without hitting them too hard. It
should do 4%".

- The fall loop is beta's dive (cementoss.c cem_b_loop phase 11: motion slot 0x21E SpecialAirSDive, sa011, restarted
  every 15 frames (cem_b_dive_len) until he lands or 90 frames pass). Its game script (empty before) makes the hitboxes
  at its frame 0, before any FRAME: out from the dive's first frame, made again (the same IDs, the same part) at each
  restart. Not on the flip (SpecialAirS, 0x21D), the landing slam (SpecialAirSLand, 0x21F) or the air ending
  (SpecialAirSEnd, 0x220): those two scripts start with Remove_All_Hitboxes (a motion change alone leaves hitboxes out);
  leaving the status removes them too.
- Damage 4, KBG 0, WKB 0, BKB 96 (fixed knockback: KBG 0 leaves only BKB x the game's multipliers, so weight and percent
  don't change it; Smash 4 tumbles from 80; the lowest multiplier that applies is a crouching victim's 0.85
  (fighter_param_common 0x0200004D): 96 x 0.85 = 81.6 > 80; rage only raises it (1 - 1.15)). Angle 60 (up and away);
  facing restriction none (plain Hitbox: the victim is sent away from him on whichever side it is). Hitlag x 0.5,
  shield damage +0, SFX small punch, element normal, clang 1, rebound 0, grounded and aerial victims, one part (an
  opponent is hit once by the set).
- Spheres inside his hurtboxes (vl group 5, each on its own bone, the same bone space as ACMD's offsets): on each
  hurtbox's axis, the radius below the capsule's: the waist / chest capsule (WaistN, r 2.408) x 2, each upper arm
  (R / LShoulderJ, r 1.074) and forearm (R / LArmJ, r 1.295).
- The cement mark (cementoss_build.CEMENT_VAR, x2 its damage) set with them and cleared at the removal, as every hitbox
  of his.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DAMAGE = 4.0
ANGLE = 60
KBG = 0
BKB = 96
HITLAG = 0.5
TUMBLE = 80.0
CROUCH = 0.85                   # fighter_param_common 0x0200004D: KB multiplier while crouching
CEMENT_MUL = 2.0                # every hitbox of his x2 on his cement (cementoss_v33.CEMENT_ALL)
CEMENT_VAR = 0x0F000317         # VAR_23 (cementoss_build.CEMENT_VAR)
DIVE, LAND, END, FLIP = 'specialairsdive', 'specialairsland', 'specialairsend', 'specialairs'

# (ID, bone (joint id), X along it, radius, its hurtbox: (bone, x1, x2, radius) from vl group 5)
SPHERES = [
    (0, 0xC, 2.2, 2.0, 'waist / chest (WaistN)'),
    (1, 0xC, 5.0, 2.0, 'waist / chest (WaistN)'),
    (2, 0x15, 1.53, 0.85, 'right upper arm (RShoulderJ)'),
    (3, 0xF, 1.53, 0.85, 'left upper arm (LShoulderJ)'),
    (4, 0x16, 1.96, 1.05, 'right forearm (RArmJ)'),
    (5, 0x10, 1.96, 1.05, 'left forearm (LArmJ)'),
]


def _hit(i, bone, x, r):
    from cementoss_build import C
    return C('Hitbox', **{'ID': i, 'Part': 0, 'Bone': bone, 'Damage': DAMAGE, 'Angle': ANGLE, 'KBG': KBG, 'FKB': 0,
                          'BKB': BKB, 'Size': r, 'X': x, 'Y': 0.0, 'Z': 0.0, 'Effect': 0, 'Trip': 0.0, 'Hitlag': HITLAG,
                          'SDI': 1.0, 'Clang': 1, 'Rebound': 0, 'ShieldDamage': 0, 'SFXLevel': 0, 'SFXType': 1,
                          'Ground/Air': 3, 'Direct/Indirect': 1, 'Type': 6})


def scripts(gin, gout):
    import acmd
    from cementoss_build import C
    g = acmd.ACMDFile.load(gin)
    for n in (DIVE, LAND, END):
        assert [c.name for c in g.scripts[acmd.crc(n)]] == ['Script_End'], n      # empty before (v2's emptied slots)
    dive = []
    for i, bone, x, r, _w in SPHERES:
        dive.append(_hit(i, bone, x, r))
        dive.append(C('SET_FLOAT', Value=DAMAGE * CEMENT_MUL, Variable=CEMENT_VAR))
    g.scripts[acmd.crc(DIVE)] = dive + [acmd.Command(acmd.END)]
    for n in (LAND, END):
        g.scripts[acmd.crc(n)] = [C('Remove_All_Hitboxes'), C('SET_FLOAT', Value=0.0, Variable=CEMENT_VAR),
                                  acmd.Command(acmd.END)]
    g.save(gout)
    print('game.bin: the air side special\'s dive: %d body hitboxes (%.0f %%, angle %d, KBG %d, BKB %d); removed at its '
          'landing / air ending' % (len(SPHERES), DAMAGE, ANGLE, KBG, BKB))


def hurtboxes(vl):
    """{bone: (x1, y1, z1, x2, y2, z2, radius)} from vl group 5"""
    import vl_shapes
    js = vl_shapes.read(vl) if hasattr(vl_shapes, 'read') else None
    if js is None:
        import subprocess
        import json
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            out = f.name
        subprocess.run([sys.executable, os.path.join(HERE, 'vl_shapes.py'), vl, '--json', out], check=True,
                       capture_output=True)
        js = json.load(open(out))
        os.unlink(out)
    return {h['bone']: (h['x1'], h['y1'], h['z1'], h['x2'], h['y2'], h['z2'], h['radius']) for h in js['hurtboxes']}


def inside(h, x, y, z, r):
    """the sphere's distance past the capsule's surface (<= 0: inside it), and the capsule's radius"""
    import numpy as np
    a, b = np.array(h[0:3]), np.array(h[3:6])
    p = np.array([x, y, z])
    d = b - a
    t = min(max(float((p - a) @ d / max(d @ d, 1e-9)), 0.0), 1.0)
    return float(np.linalg.norm(p - (a + t * d))) + r - h[6], h[6]


def knockback(bkb, kbg, damage, percent, weight, mul=1.0):
    """Smash 4's knockback: ((((p / 10 + p x d / 20) x 200 / (w + 100) x 1.4) + 18) x kbg / 100 + bkb) x mul; p the
    victim's percent after the hit"""
    p = percent + damage
    return ((((p / 10.0 + p * damage / 20.0) * 200.0 / (weight + 100.0) * 1.4) + 18.0) * kbg / 100.0 + bkb) * mul


def check(game, vl=None):
    import acmd
    g = acmd.ACMDFile.load(game)
    fails = []

    def ok(c, what):
        print('%s %s' % ('ok  ' if c else 'FAIL', what))
        if not c:
            fails.append(what)
    dive = g.scripts[acmd.crc(DIVE)]
    hits = [c for c in dive if c.name == 'Hitbox']
    ok(len(hits) == len(SPHERES) and all(c.name != 'FRAME' for c in dive[:dive.index(hits[-1])]) if hits else False,
       'the dive (%s) makes %d hitboxes at its frame 0 (out from its first frame, again at each 15-frame restart)'
       % (DIVE, len(hits)))
    ok(not any(c.name in ('Remove_All_Hitboxes', 'Delete_Hitbox') for c in dive), 'the dive never removes them')
    for n in (LAND, END):
        sc = g.scripts[acmd.crc(n)]
        ok(sc and sc[0].name == 'Remove_All_Hitboxes', '%s starts with Remove_All_Hitboxes (none after the loop)' % n)
    ok(not any('itbox' in c.name and c.name != 'Remove_All_Hitboxes' for c in g.scripts[acmd.crc(FLIP)]),
       'the flip into the dive (%s) has no hitbox' % FLIP)
    for c in hits:
        p = dict(zip(acmd.INFO[c.ident]['syntax'], c.params))
        ok(abs(p['Damage'] - 4.0) < 1e-6 and p['KBG'] == 0 and p['FKB'] == 0 and p['BKB'] == BKB and
           p['Angle'] == ANGLE and p['Part'] == 0 and p['Effect'] == 0 and p['Hitlag'] <= 0.5 + 1e-6 and
           p['ShieldDamage'] == 0 and p['Ground/Air'] == 3,
           'hitbox %d: 4 %%, KBG 0, WKB 0, BKB %d, angle %d, part 0, normal, hitlag x%.2f, shield +0: %s'
           % (p['ID'], BKB, ANGLE, p['Hitlag'], [round(v, 3) if isinstance(v, float) else v for v in c.params]))
    if vl:
        hb = hurtboxes(vl)
        for c in hits:
            p = dict(zip(acmd.INFO[c.ident]['syntax'], c.params))
            h = hb.get(p['Bone'])
            past, hr = inside(h, p['X'], p['Y'], p['Z'], p['Size']) if h else (1e9, 0)
            ok(h is not None and past < -0.05 and p['Size'] < hr,
               'hitbox %d on bone 0x%X: radius %.2f, inside its hurtbox (capsule radius %.3f): %.2f inside its surface'
               % (p['ID'], p['Bone'], p['Size'], hr, -past))
    # tumble: KB 80 at least for every weight (the lightest: Jigglypuff 62; the heaviest: Bowser 135) at 0 and 150 %,
    # standing and crouching (x 0.85), no rage (x 1: the least)
    for w, who in ((62, 'Jigglypuff (62)'), (135, 'Bowser (135)')):
        for pc in (0.0, 150.0, 999.0):
            for mul, how in ((1.0, 'standing'), (CROUCH, 'crouching')):
                kb = knockback(BKB, KBG, DAMAGE, pc, w, mul)
                ok(kb > TUMBLE and kb < 100.5, 'knockback on %s at %.0f %% %s: %.1f (tumble from %.0f; no more than BKB)'
                   % (who, pc, how, kb, TUMBLE))
    print('%d failures' % len(fails))
    return not fails


def main():
    a = sys.argv[1:]
    if a[:1] == ['scripts'] and len(a) == 3:
        scripts(*a[1:])
    elif a[:1] == ['check'] and len(a) in (2, 3):
        sys.exit(0 if check(*a[1:]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
