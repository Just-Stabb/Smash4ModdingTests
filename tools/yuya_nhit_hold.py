#!/usr/bin/env python3
"""Yuya's Stand-on neutral special throw (body 0x265 StandOnSpecialNHit, ASBR PL_ANM_SPA_S_14 spa_08_hit): where the
caught fighter is held (report 2026-12-19, fighters/yuya/README.md "Neutral special: the held fighter").

The caught fighter hangs on Yuya's ThrowN (joint 26). The follow-up conversion (tools/yuya_motions.py --follow-ups)
left ThrowN where his base motion had it, 6.5 in front of him at 11.1 up (model units). Highway Star plays
HsSpecialNHit (tico 148) at his place for that motion, 6.4 in front of Yuya (tico.c yy_offset_fwd from the vl preset,
at Yuya's size 1), so the fighter hung inside Highway Star's own body and his rush (his fists 2 - 7.6 further forward
on the hits' frames) struck the air in front of it. ASBR holds the victim in front of Highway Star, where the rush
lands. Here ThrowN's forward place is set to Highway Star's place + the farthest his fists reach on each hit's frame
(game 17 / 49 / 73 / 97, the ME_DAMAGE_SET_DIRECT frames, tools/yuya_followups_acmd.py g1) + MARGIN (the victim's
front half): that on the hit frames, linear between them (the rush pushes the victim on from the first, shorter hit),
held before the first and after the last; its height and its rotation are kept (the fighter's own ThrownF pose hangs
from it).

  python3 -I tools/yuya_nhit_hold.py BODY_MAIN.pac TICO_MAIN.pac BODY.vbn TICO.vbn OUT_BODY_MAIN.pac [--hs-fwd 6.403]
  python3 -I tools/yuya_nhit_hold.py --check BODY_MAIN.pac TICO_MAIN.pac BODY.vbn TICO.vbn [--hs-fwd 6.403]

Only that one motion changes; every other entry of the pack is written back byte for byte.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omo  # noqa: E402

BODY_MOTION = 'FitRosettaBodyMainD00StandOnSpecialNHit.omo'
TICO_MOTION = 'FitRosettaTicoMainD00HsSpecialNHit.omo'
HIT_FRAMES = (17, 49, 73, 97)       # the pre-hits (game frames; the throw itself is 139)
HS_FWD = 6.403                      # Highway Star's place in front of Yuya for 0x265 (yuya_msc_test.py NH, vl preset)
MARGIN = 2.0                        # the held fighter's front half: the fists land on its front, not its middle
FISTS = ('LHandN', 'RHandN')


def reach(tico_omo, tico_bones):
    """the farthest Highway Star's fists are in front of his TransN on the hits' frames, and each frame's"""
    per = []
    for f in HIT_FRAMES:
        w = omo.world(tico_omo, tico_bones, min(f, tico_omo.frames - 1))
        per.append((f, max(w[n][2][3] for n in FISTS), [round(w[n][1][3], 2) for n in FISTS]))
    return max(p[1] for p in per), per


def throw_track(body_omo, body_bones):
    """ThrowN's (world position, local rotation, local scale) each frame, and its parent's world"""
    names = [b[0] for b in body_bones]
    th = names.index('ThrowN')
    parent = body_bones[th][1]
    h = body_bones[th][2]
    out = []
    for f in range(body_omo.frames):
        w = omo.world(body_omo, body_bones, f)
        s = body_omo.sample(h, f)
        out.append((w['ThrowN'], w[body_bones[parent][0]], s))
    return h, out


def build(body_pac, tico_pac, body_vbn, tico_vbn, hs_fwd=HS_FWD):
    body = omo.pac_read(body_pac)
    tico = dict(omo.pac_read(tico_pac))
    bb, tb = omo.vbn_read(body_vbn), omo.vbn_read(tico_vbn)
    names = [n for n, _ in body]
    if BODY_MOTION not in names or TICO_MOTION not in tico:
        raise SystemExit('no %s / %s in the packs' % (BODY_MOTION, TICO_MOTION))
    bo = omo.Omo(dict(body)[BODY_MOTION])
    to = omo.Omo(tico[TICO_MOTION])
    far, per = reach(to, tb)
    keys = [(f, hs_fwd + r + MARGIN) for f, r, _ys in per]

    def z_at(f):
        if f <= keys[0][0]:
            return keys[0][1]
        for (f0, z0), (f1, z1) in zip(keys, keys[1:]):
            if f <= f1:
                return z0 + (z1 - z0) * (f - f0) / float(f1 - f0)
        return keys[-1][1]
    h, tr = throw_track(bo, bb)
    pos, rot, scl = [], [], []
    for f, (wt, wp, s) in enumerate(tr):
        target = [row[:] for row in wt]
        target[2][3] = z_at(f)
        local = omo.mul(omo.inv(wp), target)
        pos.append(tuple(local[i][3] for i in range(3)))
        rot.append(tuple(s[1]) if s else (0.0, 0.0, 0.0, 1.0))
        scl.append(tuple(s[2]) if s else (1.0, 1.0, 1.0))
    had = omo.tracks(bo, h)
    omo.set_node(bo, h, pos=pos, rot=rot if 'rot' in had else None, scl=scl if 'scl' in had else None)
    data = bo.encode()
    out = [(n, data if n == BODY_MOTION else d) for n, d in body]
    return out, dict(z=keys, far=far, per=per, before=(round(tr[0][0][2][3], 3), round(tr[0][0][1][3], 3)),
                     frames=bo.frames)


def check(body_pac, tico_pac, body_vbn, tico_vbn, hs_fwd=HS_FWD):
    """the held point against the fists on every hit frame: (frame, ThrowN forward, fists' farthest, gap)"""
    body = dict(omo.pac_read(body_pac))
    tico = dict(omo.pac_read(tico_pac))
    bb, tb = omo.vbn_read(body_vbn), omo.vbn_read(tico_vbn)
    bo, to = omo.Omo(body[BODY_MOTION]), omo.Omo(tico[TICO_MOTION])
    rows = []
    for f in HIT_FRAMES:
        w = omo.world(bo, bb, f)
        wt = omo.world(to, tb, min(f, to.frames - 1))
        fist = hs_fwd + max(wt[n][2][3] for n in FISTS)
        rows.append((f, round(w['ThrowN'][2][3], 3), round(w['ThrowN'][1][3], 3), round(fist, 3),
                     round(w['ThrowN'][2][3] - fist, 3)))
    return rows


def main():
    a = sys.argv[1:]
    hs = HS_FWD
    if '--hs-fwd' in a:
        i = a.index('--hs-fwd')
        hs, a = float(a[i + 1]), a[:i] + a[i + 2:]
    if a and a[0] == '--check':
        rows = check(*a[1:5], hs_fwd=hs)
        bad = [r for r in rows if not MARGIN - 0.05 <= r[4] <= MARGIN + 0.05]
        for r in rows:
            print('frame %3d: ThrowN %.2f forward, %.2f up; the fists reach %.2f; gap %.2f' % r)
        print('%d of %d hit frames with the held point %.1f past the fists' % (len(rows) - len(bad), len(rows),
                                                                                    MARGIN))
        sys.exit(1 if bad else 0)
    if len(a) != 5:
        sys.exit(__doc__)
    out, info = build(*a[:4], hs_fwd=hs)
    omo.pac_write(a[4], out)
    print('%s: ThrowN %s (forward, up) -> forward %s on the hit frames (%d frames): Highway Star %.3f + the fists + %.1f'
          % (BODY_MOTION, info['before'], ', '.join('%d: %.3f' % k for k in info['z']), info['frames'], hs, MARGIN))
    for f, z, ys in info['per']:
        print('  hit frame %d: fists %.2f in front of him (heights %s)' % (f, z, ys))


if __name__ == '__main__':
    main()
