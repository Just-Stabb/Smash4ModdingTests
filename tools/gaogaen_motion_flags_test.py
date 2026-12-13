#!/usr/bin/env python3
"""tools/gaogaen_motion_flags.py's checks.

  python3 tools/gaogaen_motion_flags_test.py OUT.rpx IN.rpx

IN: Incineroar v3's executable (4edb0479) or v4's (34572ef7, FLAGS already there); OUT: IN with the builder's words
(rpx_patch.py). Checked: every slot of FLAGS has Ultimate's flags in OUT and Bowser's (or, on v4's, already Ultimate's)
in IN, with the animation it plays unchanged; every NEW slot (v5) empty in IN and its animation / flags in OUT; nothing
else in the loaded
sections differs; the builder gives nothing more on OUT (a second run adds nothing); kind 0x43's other slots, and every
other kind's motion table (Kirby's copy builders' rows among them), are byte for byte IN's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gaogaen_motion_flags as MF  # noqa: E402
import kind_expand as K  # noqa: E402

PROBLEMS = []


def check(name, ok, detail=''):
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, (': ' + detail) if detail and not ok else ''))
    if not ok:
        PROBLEMS.append(name)


def main():
    out, inp = sys.argv[1:3]
    a, b = K.Image(out), K.Image(inp)
    _d, _m, t, n = MF.table(b)
    _d2, _m2, t2, n2 = MF.table(a)
    check('the table found at the same place in both (0x%08X, %d entries)' % (t, n), (t, n) == (t2, n2))
    wrong = []
    for i, (old, new, _anim, _u) in sorted(MF.FLAGS.items()):
        if b.w(t + 8 * i + 4) not in (old, new) or a.w(t + 8 * i + 4) != new or a.w(t + 8 * i) != b.w(t + 8 * i):
            wrong.append('0x%X (in 0x%X, out 0x%X)' % (i, b.w(t + 8 * i + 4), a.w(t + 8 * i + 4)))
    check('%d slots: Bowser\'s flags in, Ultimate\'s out, the same animation' % len(MF.FLAGS), not wrong, ', '.join(wrong))
    wrong = []
    for i, (anim, fl, _u) in sorted(MF.NEW.items()):
        if (b.w(t + 8 * i), b.w(t + 8 * i + 4)) != (0, 0) or (a.w(t + 8 * i), a.w(t + 8 * i + 4)) != (MF.crc(anim), fl):
            wrong.append('0x%X (in 0x%08X / 0x%X, out 0x%08X / 0x%X)' % (
                i, b.w(t + 8 * i), b.w(t + 8 * i + 4), a.w(t + 8 * i), a.w(t + 8 * i + 4)))
    check('%d new slots: empty in, their animation and Ultimate\'s flags out' % len(MF.NEW), not wrong, ', '.join(wrong))
    want = {t + 8 * i + 4 for i in MF.FLAGS} | {t + 8 * i + k for i in MF.NEW for k in (0, 4)}
    diff = []
    for (ba, da), (bb, db) in zip(a.mem, b.mem):
        if ba != bb:
            diff.append('section 0x%08X / 0x%08X' % (ba, bb))
            continue
        for o in range(0, min(len(da), len(db)) - 3, 4):
            if da[o:o + 4] != db[o:o + 4] and ba + o not in want:
                diff.append('0x%08X' % (ba + o))
                if len(diff) > 8:
                    break
        if len(da) != len(db):
            diff.append('section 0x%08X size %d / %d' % (ba, len(da), len(db)))
    check('nothing else changed in the loaded sections', not diff, ', '.join(diff[:8]))
    check('a second run adds nothing', MF.build(a) == {})
    rel = b.relocs()
    check('no changed word has a relocation', not any(w + k in rel for w in want for k in range(4)))
    print('%d problem(s)' % len(PROBLEMS))
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main())
