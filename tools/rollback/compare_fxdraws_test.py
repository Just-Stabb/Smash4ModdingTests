#!/usr/bin/env python3
"""Tests of compare_fxdraws.py: a draw whose uniform block moved shows as unmatched with both blocks' floats; a draw a
frame later than in the reference matches within the slack."""
import os
import shutil
import struct
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_fxdraws  # noqa: E402


def block(*vals):
    return b''.join(struct.pack('>f', v) for v in vals).hex()


def line(frame, since, h, hexs):
    return 'D %d g%d r1 s%d vs 00000000000000aa ps 00000000000000bb ve47f00000+40#%s:%s\n' % (frame, frame + 1000, since, h, hexs)


def main():
    d = tempfile.mkdtemp()
    ref = os.path.join(d, 'ref.txt')
    live = os.path.join(d, 'live.txt')
    with open(ref, 'w') as f:
        f.write(line(100, 9, '11111111', block(1, 2, 3)))
        f.write(line(101, 9, '22222222', block(4, 5, 6)))
    with open(live, 'w') as f:
        f.write(line(101, 9, '11111111', block(1, 2, 3)))   # a frame later: matches
        f.write(line(102, 0, '33333333', block(40, 50, 60)))  # moved: unmatched, right after a restore
    rc = compare_fxdraws.main([live, ref])
    assert rc == 1, rc
    import io
    import contextlib
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        compare_fxdraws.main([live, ref])
    t = out.getvalue()
    assert 'unmatched 1' in t and 'since the last restore: 0 1' in t and '40 50 60' in t and '4 5 6' in t, t
    with open(live, 'w') as f:
        f.write(line(101, 9, '11111111', block(1, 2, 3)))
    assert compare_fxdraws.main([live, ref]) == 0
    assert compare_fxdraws.main([live, os.path.join(d, 'none.txt')]) == 2
    shutil.rmtree(d)
    print('compare_fxdraws: all passed')


if __name__ == '__main__':
    main()
