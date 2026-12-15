#!/usr/bin/env python3
"""Incineroar (gaogaen) v7: his air specials' kinetic set-ups on the game's own KineticModule (fighters/gaogaen/README.md
"v7").

  python3 -I tools/gaogaen_kinetic_test.py GAME.rpx

tools/cementoss_kinetic_test.py's Sim (the RPX's fighter KineticModule in unicorn: its constructor, the kinetic-type
setter, the per-frame update of energies 0 - 4, the MSC handlers) with his air stats (fighter_param_vl: air speed 0.88,
air brake 0.015, gravity 0.126, max fall 1.76). Each case runs the MSC KineticModule calls gaogaen.c makes (in its
order: gao_s_air_kinetic, gao_s_air_control, func_2319, the bound in gao_hi_main) and then frames of the update,
checking his vertical / horizontal speed:
- v6's air Alolan Whip (func_2270, then type 0x11 alone, to the motion's end): no vertical speed at all, ever (the
  user's "stalls but never begins falling": Smash 4's 0x11 enables the motion energy only);
- v7's phases: frame 0 his fall goes on (gravity from his speed), MOVE_START the motion alone (no fall: the stall),
  MOVE_END his fall from 0 at his gravity up to his max fall, his speed braking at his air brake, AIR_CONTROL the
  control energy on with its limit 0.7 x his air speed;
- the air toss: no vertical speed (Ultimate's S_THROW clears gravity), x 0.2 of his speed braking 0.25 to 0;
- the hit (S_LARIAT / S_SHOULDER): the motion alone, then the fall from 0 (FLAG_ENABLE_GRAVITY);
- Cross Chop's bound: its rise (1.3 up, then his gravity), the stop energy's 1.0 braking 0.02, and the control energy on
  (v4 - v6 had none: "can't drift during the bounce").
Not modelled: the stick (the control energy's update reads ControlModule, faked here: it is checked on and limited, not
moved), energies 5 - 7. Exits 1 on a failure.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cementoss_kinetic_test as K  # noqa: E402

GAO = dict(K.MARIO)
GAO.update({0x3000014: 0.06, 0x3000015: 0.01, 0x3000016: 0.88, 0x3000017: 0.015, 0x3000018: 0.126, 0x3000019: 1.76,
            0x300001a: 0.015, 0x300001b: 2.816})
AIR_BRAKE, CATCH_X, CATCH_BRAKE, STABLE = 0.015, 0.2, 0.25, 0.7
FAILS = []


def check(ok, what):
    print('%s %s' % ('ok  ' if ok else 'FAIL', what))
    if not ok:
        FAILS.append(what)


def fresh(rpx, vx=1.0, vy=-1.0):
    """in the air (Fall's type 0: gravity + control) moving vx, vy"""
    S = K.Sim(rpx, GAO)
    S.settype(0)
    S.msc(0xe, 1, 0, 0.0, vy, 0.0, 0.0, 0.0)
    S.msc(0xb, 1)
    S.msc(0xe, 2, 0, vx, 0.0, 0.0, 0.0, 0.0)
    S.msc(0xb, 2)
    return S


def func_2270(S):
    for i in range(4):
        S.msc(0xc, i)


def air_kinetic(S, phase):
    """gaogaen.c gao_s_air_kinetic (KineticModuleF(0 / 1, -1): the sum)"""
    vx, vy = S.total()
    if phase >= 2:
        vy = 0.0
    func_2270(S)
    S.settype(0x11)
    if phase == 1:
        return
    S.msc(0xc, 0)
    S.msc(0xe, 1, 0, 0.0, vy, 0.0, 0.0, 0.0)
    S.msc(0xb, 1)
    S.msc(0xe, 3, 9, vx, 0.0, 0.0, 0.0, 0.0)
    S.msc(0x10, 3, AIR_BRAKE, 0.0)
    S.msc(0xb, 3)
    if phase == 3:
        air_control(S)


def air_control(S):
    S.msc(0xe, 2, 0, 0.0, 0.0, 0.0, 0.0, 0.0)
    S.msc(0x15, 2, GAO[0x3000016] * STABLE, 100.0)
    S.msc(0xb, 2)


def frames(S, n):
    return [tuple(round(v, 4) for v in S.frame()) for _ in range(n)]


def main():
    rpx = sys.argv[1]
    # v6: 0x11 alone
    S = fresh(rpx)
    func_2270(S)
    S.settype(0x11)
    v = frames(S, 80)
    check(all(y == 0 for _x, y in v), 'v6 air start (type 0x11 alone): no vertical speed in 80 frames (the user\'s '
          '"never begins falling"): %s' % (v[-1],))
    # v7
    S = fresh(rpx, 1.0, -1.0)
    sx = S.total()[0]                    # (his air speed's cap: 0.88)
    air_kinetic(S, 0)
    v0 = frames(S, 1)[0]
    check(v0[1] < -1.0 and abs(v0[1] + 1.0 + 0.126) < 1e-3 and abs(v0[0] - (sx - AIR_BRAKE)) < 1e-3,
          'v7 frame 0: his fall goes on (-1 - 0.126), his speed (%.3f) braking 0.015: %s' % (sx, v0))
    air_kinetic(S, 1)
    v = frames(S, 38)
    check(all(x == 0 and y == 0 for x, y in v), 'v7 MOVE_START - 38: no speed but the motion\'s (the stall): %s'
          % (v[-1],))
    S.put_e4(0.0, 0.0)
    # the dash's last speed from the motion energy isn't modelled (Sim's motion energy has no animation): 1.3 forward
    e0 = S.energy(0)
    S.e.setw(e0, K.f2w(1.3))
    vx0 = S.total()[0]
    air_kinetic(S, 2)
    v = frames(S, 28)
    ys = [y for _x, y in v]
    check(abs(ys[0] + 0.126) < 1e-3 and min(ys) >= -1.76 - 1e-3 and ys[-1] < ys[0],
          'v7 MOVE_END: his fall from 0 at 0.126 a frame, no faster than 1.76: %s ... %s' % (v[0], v[-1]))
    check(abs(v[0][0] - (vx0 - AIR_BRAKE)) < 2e-3 and v[-1][0] < v[0][0],
          'v7 MOVE_END: his speed (%.3f) braking at his air brake 0.015: %s ... %s' % (vx0, v[0], v[-1]))
    air_control(S)
    st = S.state(2)
    check(st['on'] == 1, 'v7 AIR_CONTROL: the control energy on (limit 0.7 x 0.88): %s' % (st,))
    v2 = frames(S, 5)
    check(all(y < 0 for _x, y in v2), 'v7 AIR_CONTROL: his fall goes on: %s' % (v2[-1],))
    # the toss
    S = fresh(rpx, 1.5, -0.8)
    vx = S.total()[0] * CATCH_X
    func_2270(S)
    S.settype(0x11)
    S.msc(0xc, 0)
    S.msc(0xe, 3, 9, vx, 0.0, 0.0, 0.0, 0.0)
    S.msc(0x10, 3, CATCH_BRAKE, 0.0)
    S.msc(0xb, 3)
    v = frames(S, 20)
    check(all(y == 0 for _x, y in v) and abs(v[0][0]) < 0.3 + 1e-3 and v[-1][0] == 0,
          'the air toss: no fall, x 0.2 of his speed (0.3) braking 0.25 to 0: %s ... %s' % (v[0], v[-1]))
    # the hit
    S = fresh(rpx, 0.5, -0.4)
    air_kinetic(S, 1)
    v = frames(S, 10)
    check(all(y == 0 for _x, y in v), 'the air hit (Lariat / Shoulder): no fall before FLAG_ENABLE_GRAVITY')
    air_kinetic(S, 2)
    v = frames(S, 30)
    check(v[0][1] < 0 and v[-1][1] < v[0][1], 'the air hit: falls from 0 after FLAG_ENABLE_GRAVITY (not floating at '
          '0.05 a frame as v6): %s ... %s' % (v[0], v[-1]))
    # Cross Chop's bound
    S = fresh(rpx, 0.0, -3.0)
    func_2270(S)
    S.settype(0x11)
    S.msc(0xe, 1, 0, 0.0, 1.3, 0.0, 0.0, 0.0)
    S.msc(0x15, 1, 2.3)
    S.msc(0x14, 1, 2.3)
    S.msc(0xb, 1)
    S.msc(0xe, 3, 9, 1.0, 0.0, 0.0, 0.0, 0.0)
    S.msc(0x10, 3, 0.02, 0.0)
    S.msc(0xb, 3)
    S.msc(0xe, 2, 0, 0.0, 0.0, 0.0, 0.0, 0.0)
    S.msc(0x15, 2, GAO[0x3000016] * 0.5, 100.0)
    S.msc(0xb, 2)
    v = frames(S, 12)
    check(abs(v[0][1] - (1.3 - 0.126)) < 1e-3 and abs(v[0][0] - 0.98) < 1e-3 and S.state(2)['on'] == 1,
          'Cross Chop\'s bound: 1.3 up less his gravity, 1.0 forward braking 0.02, the control energy on: %s %s'
          % (v[0], S.state(2)))
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
