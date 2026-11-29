#!/usr/bin/env python3
"""Cementoss v2.6.1: where his balls appear (the user: "they spawn too far away from Cementoss' hand"). Reads his built
body motions and skeleton and writes the C function cem_hand_d(kind, aimf, axis): the throwing hand's palm (the middle of
the hand joint and the middle finger's first joint) on the frame the ball is thrown, per aim step (the strips interleave
13 aims, 15 degrees apart, from straight down: frame = 13 x t + aim step), in his model space: axis 0 forward (his
model's Z, x his facing in world X), axis 1 up (Y), from his position (his feet), linear between aim steps.

  kind 0 alpha, ground (D00SpecialNShot)     kind 1 alpha, air (D00SpecialAirNShot): the right hand (the thrower)
  kind 2 gamma, ground (D03SpecialLwLight)   kind 3 gamma, air (D03SpecialAirLwLight): between both palms (MHUR's
                                             AN_ProjectileNotify: socket chest + (15, -50, 0) cm, in front of his chest,
                                             where both hands push)
  t: the strip frame of the throw (cementoss.c: alpha cem_a_fire() 1, gamma's fling 1)

  python3 tools/cementoss_hand_table.py MAIN_PAC MODEL_VBN > block.c   (pasted between the markers in cementoss.c)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omo  # noqa: E402

KINDS = (('FitMarioBodyMainD00SpecialNShot', ('R',)), ('FitMarioBodyMainD00SpecialAirNShot', ('R',)),
         ('FitMarioBodyMainD03SpecialLwLight', ('L', 'R')), ('FitMarioBodyMainD03SpecialAirLwLight', ('L', 'R')))
T_FIRE = 1
STEPS = 13


def palms(pac, bones):
    """[[(forward, up)] x 13 aim steps] per kind"""
    out = []
    for name, sides in KINDS:
        o = omo.Omo(pac[name + '.omo'])
        row = []
        for k in range(STEPS):
            w = omo.world(o, bones, STEPS * T_FIRE + k)
            pts = []
            for s in sides:
                for b in (s + 'HandN', s + '_middlefinger_A'):
                    pts.append((w[b][2][3], w[b][1][3]))
            row.append((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
        out.append(row)
    return out


def main():
    pac = dict(omo.pac_read(sys.argv[1]))
    bones = omo.vbn_read(sys.argv[2])
    tab = palms(pac, bones)
    print('// ---- generated: tools/cementoss_hand_table.py (his throwing palm at the throw, per aim step) ----')
    print('float cem_hand_k(int kind, int k, int axis)')
    print('{')
    for kind, row in enumerate(tab):
        print('    if (kind == %d)                     // %s' % (kind, KINDS[kind][0][16:]))
        print('    {')
        for axis in (0, 1):
            vals = [r[axis] for r in row]
            print('        if (axis == %d)' % axis)
            print('        {')
            for k, v in enumerate(vals[:-1]):
                print('            if (k == %d) { return %.2ff; }' % (k, v))
            print('            return %.2ff;' % vals[-1])
            print('        }')
        print('    }')
    print('    return 0;')
    print('}')
    print('// ---- end of the generated hand table ----')


if __name__ == '__main__':
    main()
