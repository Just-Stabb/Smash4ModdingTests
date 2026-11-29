#!/usr/bin/env python3
"""Cementoss v2.7: his jabs' forward travel, from MHUR's root motion (the montages have bEnableRootMotion: MHUR moves
him by the clip's Root bone; his Smash motions are built without it). Writes the C function cem_jab_d(n, f): how far
(units) jab n (1 - 3) has carried him forward by its Smash frame f, piecewise linear between the clip's 30 fps keys
placed on Smash frames by the montage's play-rate windows (tools/cementoss_mhur_timing.py), jab 1's travel x 0.5 from
its AN_SetRootMotionScale (_scale 0.5, clip 0.017 s) to the next one (0.5 s, _scale unset: 1 taken).

  python3 tools/cementoss_jab_root.py ANIM_DIR RAW_ANIM_DIR > block.c      (then pasted between the markers in
                                                                          fighters/cementoss/cementoss.c)
ANIM_DIR: the rip's .../Ch101/Animation (psa); RAW_ANIM_DIR: MHUR's raw .../Character/Ch101/Animation (montages).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cementoss_mhur_timing as T  # noqa: E402
import ue4_fighter as U  # noqa: E402

K = 23.5 / 180.1
CLIPS = ('at001_Attack1', 'at002_Attack2', 'at003_Attack3')
SCALE = {'at001_Attack1': (0.017, 0.5, 0.5)}        # AN_SetRootMotionScale windows: (from, to, scale)


def real_of(speed):
    def real(t):
        r = 0.0
        pts = sorted(set([0.0, t] + [a for a, b, _ in speed if a < t] + [b for a, b, _ in speed if b < t]))
        for a, b in zip(pts, pts[1:]):
            m = (a + b) / 2
            rate = 1.0
            for s0, s1, rr in speed:
                if s0 <= m < s1:
                    rate = rr
            r += (b - a) / rate
        return r
    return real


def knots(anim, raw, clip):
    _names, keys = U.read_psa(os.path.join(anim, 'at', clip + '.psa'))
    fwd = -keys[:, 0, 1]                                # the Root bone; MHUR's forward is -Y
    real = real_of(T.read_clip(raw, 'at', clip)['speed'])
    lo, hi, sc = SCALE.get(clip, (0, 0, 1.0))
    d = [0.0]
    for i in range(1, len(fwd)):
        dy = fwd[i] - fwd[i - 1]
        if lo <= (i - 1) / 30.0 < hi:
            dy *= sc
        d.append(d[-1] + dy)
    out = []
    for i in range(len(fwd)):
        k = (round(60 * real(i / 30.0), 2), round(d[i] * K, 3))
        if not out or abs(k[1] - out[-1][1]) > 0.02 or i == len(fwd) - 1:
            out.append(k)
    return out


def main():
    anim, raw = sys.argv[1], sys.argv[2]
    print('// ---- generated: tools/cementoss_jab_root.py (MHUR\'s jab root motion: units forward by Smash frame f) ----')
    print('float cem_jab_d(int n, float f)')
    print('{')
    for k, clip in enumerate(CLIPS):
        ks = knots(anim, raw, clip)
        print('    if (n == %d)                        // %s: %.1f units in all' % (k + 1, clip, ks[-1][1]))
        print('    {')
        for (f0, d0), (f1, d1) in zip(ks, ks[1:]):
            print('        if (f <= %.2ff)' % f1)
            print('        {')
            print('            return %.3ff + (%.3ff) * (f - %.2ff) / %.2ff;' % (d0, d1 - d0, f0, max(f1 - f0, 0.01)))
            print('        }')
        print('        return %.3ff;' % ks[-1][1])
        print('    }')
    print('    return 0;')
    print('}')
    print('// ---- end of the generated jab root motion ----')


if __name__ == '__main__':
    main()
