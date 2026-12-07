#!/usr/bin/env python3
"""Giga Mac v21: his JumpSquat motion spread over his 14-frame jumpsquat (main.pac).

The user (v21): "make his jumpsquat animation slower to match his startup". v17 made the jumpsquat 14 frames
(kind 0x49's jump_squat_frame; Little Mac's 5). JumpSquat (status 0xA) plays motion 0x18,
FitLittlemacBodyMainA03JumpSquat.omo, from its init func_584 at rate = the motion's end frame / jump_squat_frame
(+ 0.001 under 1), and takes off in its exec func_489 on the frame the next step reaches the end. The end frame
(MotionModule(0, motion), exe 0x02C5E808: fctiwz of 0x033101B0) is the omo's frame count (u16 at +0x10) - 1.0. So the
motion was already slowed (end 2 / 14 + 0.001 = 0.144 a frame), but the omo is 3 frames of which only 2 are poses:
frame 0 (the crouch starting) and frame 1, frame 2 a copy of frame 1 (26 bones: up to 54 degrees between 0 and 1,
0.0 between 1 and 2). At 0.144 the crouch is complete at motion frame 1, the squat's 8th frame, and then stands
still for the other 6 (and with no blending between omo frames it is two snaps). Vanilla's 5 frames (rate 0.401) show
the same two poses in 2.5 frames: the omo was made for a 5-frame squat.

This writes a 15-frame JumpSquat in its place: frame k = frame 0 -> frame 1 at k / 13 (quaternion slerp, positions
and scales linear), frames 13 and 14 the deep pose (the vanilla omo's held end, kept). Its end frame 14 / 14 = rate
1.0 exactly: one omo frame a game frame, the crouch going down through the whole squat and reaching the deep pose on
the take-off frame (the squat's 14th, motion frame 13), not before. The 14 frames don't change: func_584 / func_489
count jump_squat_frame whatever the motion's length (rate 1.0 steps are exact; an end over 14 would be rate > 1, no
+ 0.001, and float steps that reach the end a frame late). Every way into the jump (standing, walking, dash, run,
turn, squat, shield, the air run's / ledge run's ground jump) is status 0xA with the same init, so the same motion and
rate (tools/gigamac_airrun_msc_test.py R).

usage: gigamac_jumpsquat.py MAIN.pac OUT.pac      (MAIN.pac: v14's motion/body/main.pac; only that omo changes)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omo as O  # noqa: E402

NAME = 'FitLittlemacBodyMainA03JumpSquat.omo'
FRAMES = 15            # the new omo's frame count
DEEP = 13              # the first frame at the deep pose (frames DEEP .. FRAMES - 1)


def slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        q = [x + (y - x) * t for x, y in zip(a, b)]
    else:
        th = math.acos(d)
        s0, s1 = math.sin((1 - t) * th) / math.sin(th), math.sin(t * th) / math.sin(th)
        q = [s0 * x + s1 * y for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def stretch(data):
    src = O.Omo(data)
    assert src.frames == 3, src.frames
    p0 = {n[1]: src.sample(n[1], 0) for n in src.nodes}
    p1 = {n[1]: src.sample(n[1], 1) for n in src.nodes}
    out = O.Omo(data)
    out.frames = FRAMES
    ts = [min(1.0, k / float(DEEP)) for k in range(FRAMES)]
    for n in list(out.nodes):
        h, keys = n[1], n[3]
        if all(k == keys[0] for k in keys):
            n[3] = [keys[0]] * FRAMES              # the same on every frame: kept as it is
            continue
        tr = O.tracks(out, h)
        (a_p, a_r, a_s), (b_p, b_r, b_s) = p0[h], p1[h]
        O.set_node(out, h,
                   pos=[lerp(a_p, b_p, t) for t in ts] if 'pos' in tr else None,
                   rot=[slerp(a_r, b_r, t) for t in ts] if 'rot' in tr else None,
                   scl=[lerp(a_s, b_s, t) for t in ts] if 'scl' in tr else None)
    return out.encode()


def build(main_pac, out_pac):
    ents = O.pac_read(main_pac)
    names = [e[0] for e in ents]
    assert NAME in names, NAME
    O.pac_write(out_pac, [(n, stretch(d) if n == NAME else d) for n, d in ents])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(*sys.argv[1:])


if __name__ == '__main__':
    main()
