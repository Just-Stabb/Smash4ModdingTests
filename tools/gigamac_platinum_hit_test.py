#!/usr/bin/env python3
"""GigaMac v24's safety net for the down special's stun (fighters/gigamac/README.md "GigaMac v24"). The v23 bug "Platinum doesn't appear" (opponents pulled, never stunned): the stun is ONLY the stand's ACMD hit,
so his move silently loses it whenever the stand isn't made / dies before its frame. Checks on his compiled MSC
(the v23 simulator, tools/gigamac_dspecial_msc_test.py DSim), tap and hold, an opponent inside the area:
  H1 a fighter pulled is one the stun hit must reach (the pull's capsule is the hit's: gm_pl_in)
  H2 with no stand report (VAR_28 < 3: the stand never ran), he makes the hit himself on its frame (id 4, 2 %, 361,
     BKB 10, Y 24, Z 2 -> 78 in his frame, r 26, Ground/Air 3) and removes it 2 frames later; the frame after,
     the targets in hitstun get 28 frames
  H3 with the report (the stand runs), he makes no hit of his own
  H4 (v24) hold: with no report he stays in 0x155 until his own hit is removed (its frame + 2: the hold's hit frame is
     the move's last, and the change to Wait would clear the hit first); with the report the move ends as before; tap:
     the move's end the same either way
v23's MSC fails H2 (nothing makes the stun when the stand is missing); the v24 fallback diff passes.
  python3 tools/gigamac_platinum_hit_test.py GIGAMAC.mscsb fighters/gigamac/gigamac.c
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gigamac_dspecial_msc_test as D  # noqa: E402

FAILS = []


def check(what, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else '  ' + detail))
    if not ok:
        FAILS.append(what)


def run_move(c, held, report):
    s = D.ground(c, held=held, others=[(1, 40.0, 0.0, 0x0, 0, 0.0, 0x3)])   # slot 1: 40 ahead of him
    s.sts, s.made_step = [], None
    for k in range(40):
        if report:
            s.floats[0x0f000300 + 28] = 3.0           # the stand's report (its first frame)
        s.others[1]['hs'] = 4.0 if any(a[1] == 4 for _f, a in s.box_log if a[0] == 0x272c) else 0.0
        n = len(s.box_log)
        s.step()
        s.sts.append(s.G('global4'))
        if any(a[0] == 0x272c and a[1] == 4 for _f, a in s.box_log[n:]):
            s.made_step = k + 1
    return s


def main():
    D.MSC = D.ar.MSC = D.ns.MSC = sys.argv[1]
    c = sys.argv[2]
    for held, h in ((False, 10), (True, 30)):
        tag = 'hold' if held else 'tap'
        s = run_move(c, held, report=False)
        pulled = sorted(set(sl for _f, sl, _q, _v in s.writes))
        check('H1 %s: slot 1 pulled' % tag, pulled == [1], str(pulled))
        made = [(f, a) for f, a in s.box_log if a[0] == 0x272c and a[1] == 4]
        ok = len(made) == 1 and made[0][0] == h
        check('H2 %s: no stand report -> his own stun hit (id 4) on frame %d' % (tag, h), ok, str([f for f, _a in made]))
        if made:
            a = made[0][1]
            vals = (a[4], a[5], a[6], a[8], a[9], a[11], a[12], a[-2], a[-1])
            want = (2.0, 361, 0, 10, 26.0, 24.0, 2.0, 24.0, 78.0)
            got = tuple(D.i2f(v) if isinstance(want[i], float) else v for i, v in enumerate(vals))
            check('H2 %s: 2 %%, 361, KBG 0, BKB 10, r 26, Y 24, Z 2 -> 78' % tag,
                  all(abs(g - w) < 1e-4 for g, w in zip(got, want)), str(got))
        gone = [f for f, a in s.box_log if a[0] == 0x2718 and a[1] == 4]
        check('H2 %s: removed on frame %d' % (tag, h + 2), gone[:1] == [h + 2], str(gone))
        hs = s.floats.get(0x0f000060)
        check('H2 %s: the target hit: hitstun 28 the frame after' % tag, hs is not None and abs(hs - 28.0) < 1e-4,
              str(hs))
        wait = [x for x in s.sts if x != 0x155][:1]     # (the mock's Wait: 0xA6, its item check)
        own_end = s.sts.index(wait[0]) + 1 if wait else None
        own_made = s.made_step
        s = run_move(c, held, report=True)
        made = [f for f, a in s.box_log if a[0] == 0x272c and a[1] == 4]
        check('H3 %s: stand reported -> no hit of his own' % tag, made == [], str(made))
        wait = [x for x in s.sts if x != 0x155][:1]
        end = s.sts.index(wait[0]) + 1 if wait else None
        if held:
            # v24: the hold's hit is the ground move's last frame: with no report he stays in 0x155 until his own
            # hit is removed (hit + 2), so the change to Wait doesn't clear it first; with the report, as before
            check('H4 hold: no report -> his hit made in 0x155 (step %s) and he stays in it 2 more frames, out (Wait) on the '
                  'step its removal comes (%s); with the report out on step %s (the stand\'s hit, its frame %d, is the '
                  'stand\'s whatever his status)' % (own_made, own_end, end, h),
                  None not in (own_made, own_end, end) and own_end == own_made + 2 and end <= own_made)
        else:
            check('H4 tap: the move\'s end the same with or without the report (step %s / %s)' % (own_end, end),
                  own_end == end)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
