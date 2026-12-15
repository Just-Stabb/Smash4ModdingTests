#!/usr/bin/env python3
"""Tests tools/yuya_motions.py's phase 2 fixes (fighters/yuya/README.md "Phase 2 fixes: size, shield, idle") on made-up
skeletons and motions; no game files.

  python3 tools/yuya_motions_test.py

- repeat_pieces: a loop played N times drops the repeated end frame between cycles (Wait1: 51 anm frames x 3 -> 151
  joined, 301 game frames), keeps a single cycle as is;
- throw_joint_from_base: ThrowN (the shield's joint 26) taken from the base motion relative to TransN, sized by the hip
  heights, frame for frame when the lengths match and stretched otherwise, turned with TransN; the other bones kept.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asbr_anim_to_omo as C  # noqa: E402
import yuya_motions as Y  # noqa: E402

fails = 0


def check(what, ok, detail=''):
    global fails
    print('%s  %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ' (%s)' % detail))
    if not ok:
        fails += 1


NAMES = ['TransN', 'RotN', 'HipN', 'ThrowN']
PARENT = [-1, 0, 1, 1]
HASH = [0x524406E2, 0x11111111, 0x22222222, 0x7C8816FC]


class Tgt:
    """the target the converter keys (bones as asbr_anim_to_omo.Target's: dicts with name / parent / hash)"""
    def __init__(self):
        self.bones = [dict(name=n, parent=p, hash=h) for n, p, h in zip(NAMES, PARENT, HASH)]
        self.index = {n: i for i, n in enumerate(NAMES)}

    def locals(self, R, P, S):
        return C.Target.locals(self, R, P, S)


def base_motion(n, hip=10.0):
    """Rosalina-like: ThrowN 10.2 up, z from +3.8 to -3.8 over the motion; HipN `hip` up"""
    t = Tgt()
    R = np.tile(np.eye(3), (n, 4, 1, 1))
    P = np.zeros((n, 4, 3))
    P[:, 1] = (0, 0, 0)
    P[:, 2] = (0, hip, 0)
    z = np.linspace(3.8, -3.8, n)
    P[:, 3, 1], P[:, 3, 2] = 10.2, z
    lp, lq, ls = t.locals(R, P, np.ones((n, 4, 3)))
    return C.omo_bytes(t, lp, lq, ls), [(nm, p, h) for nm, p, h in zip(NAMES, PARENT, HASH)]


def clip(n, hip=8.0, yaw=0.0, at=(0.0, 0.0, 0.0)):
    c = np.cos(yaw)
    s = np.sin(yaw)
    rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    R = np.tile(rot, (n, 4, 1, 1))
    P = np.zeros((n, 4, 3)) + np.asarray(at)
    P[:, 2] += rot @ np.array([0, hip, 0])
    P[:, 3] += rot @ np.array([0.5, -1.3, 0.2])          # the bind under RotN: at the feet
    t = Tgt()
    lp, lq, ls = t.locals(R, P, np.ones((n, 4, 3)))
    return C.Clip(times=list(range(n)), frames=n, lp=lp, lq=lq, ls=ls, R=R, P=P, W=None)


def main():
    # repeat_pieces
    one = [('bas_nut', 0, 50)]
    three = Y.repeat_pieces(one, 3)
    n, _p = C.joined(None, three)
    check('repeat_pieces: x3 joined %d frames (3 x 50 + 1), game frames %d' % (n, 2 * (n - 1) + 1),
          three == [('bas_nut', 0, 49)] * 2 + one and n == 151 and 2 * (n - 1) + 1 == 301, str(three))
    check('repeat_pieces: x1 untouched', Y.repeat_pieces(one, 1) == one)
    multi = [('a', 0, 5), ('b', 0, 20)]
    check('repeat_pieces: a two-piece loop drops only its last frame per cycle',
          Y.repeat_pieces(multi, 2) == [('a', 0, 5), ('b', 0, 19), ('a', 0, 5), ('b', 0, 20)])

    # throw_joint_from_base: same length, frame for frame; k = 8 / 10
    bo, bones = base_motion(361)
    t = Tgt()
    cl = clip(361)
    k = Y.throw_joint_from_base(t, cl, bo, bones)
    th = cl.P[:, 3]
    check('ThrowN: k = his hip / the base\'s (8 / 10)', abs(k - 0.8) < 1e-3, k)
    check('ThrowN: 0.8 x 10.2 up on every frame (was -1.3: the feet)', np.allclose(th[:, 1], 8.16, atol=0.02),
          th[:3, 1])
    check('ThrowN: the base\'s tilt frame for frame (z 0.8 x 3.8 -> 0.8 x -3.8)',
          abs(th[0, 2] - 3.04) < 0.02 and abs(th[180, 2]) < 0.02 and abs(th[360, 2] + 3.04) < 0.02,
          (th[0, 2], th[180, 2], th[360, 2]))
    check('ThrowN: the other bones kept', np.allclose(cl.P[:, 2], (0, 8, 0)) and np.allclose(cl.P[:, 0], 0))
    # the locals agree with the worlds (what omo_bytes writes)
    W = np.zeros((361, 3))
    for f in (0, 200):
        R1, p1 = np.eye(3), np.zeros(3)
        for i in (0, 1, 3):
            q = cl.lq[f, i]
            x, y, z, w = q
            r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            p1 = p1 + R1 @ cl.lp[f, i]
            R1 = R1 @ r
        W[f] = p1
    check('ThrowN: its locals rebuilt (the chain gives the new world position)',
          np.allclose(W[0], th[0], atol=1e-4) and np.allclose(W[200], th[200], atol=1e-4), (W[0], th[0]))

    # another length: stretched; TransN turned and moved: ThrowN follows TransN's frame
    bo, bones = base_motion(8)
    cl = clip(21, hip=10.0, yaw=np.pi / 2, at=(5.0, 0.0, 0.0))
    Y.throw_joint_from_base(Tgt(), cl, bo, bones)
    th = cl.P[:, 3]
    # yaw 90: local +z -> world +x
    check('stretched 8 -> 21 frames: ends at the base\'s ends, turned with TransN, from its position',
          np.allclose(th[0], (5.0 + 3.8, 10.2, 0), atol=0.02) and np.allclose(th[20], (5.0 - 3.8, 10.2, 0), atol=0.02)
          and np.allclose(th[10], (5.0, 10.2, 0), atol=0.02), (th[0], th[10], th[20]))
    # k clamped
    bo, bones = base_motion(8, hip=10.0)
    cl = clip(8, hip=2.0)
    k = Y.throw_joint_from_base(Tgt(), cl, bo, bones)
    check('k clamped to 0.75 - 1.25 (a hip 2 / 10: 0.75)', abs(k - 0.75) < 1e-9, k)
    print('%d failed' % fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
