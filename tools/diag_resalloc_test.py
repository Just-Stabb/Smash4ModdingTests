#!/usr/bin/env python3
"""Test tools/diag_resalloc_cave.py: run the file resource allocator 0x032D48C8 of the patched executable in unicorn
with a 1 MiB resource heap and ask it for 2 MiB, so the first attempt fails and it gives up; the OSReport veneer is
stubbed and its lines are checked (res-miss: the throttle and the node; res-heap: the heap's bytes in use / size and
the bytes asked for; res-fail). Then a 64 KiB request: nothing logged, the block given. The res-folder hook's replayed
`bl 0x032D4C88` is checked word for word.

  python3 tools/diag_resalloc_test.py PATCHED.rpx
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kind_expand_test import Emu  # noqa: E402
import diag_crumbs_cave as D  # noqa: E402

HEAPMEM = 0x80000000
HEAPSIZE = 0x100000


def main():
    rpx = sys.argv[1]
    e = Emu(rpx)
    fails = []

    def check(what, got, want):
        ok = got == want
        print('%s %s: %s' % ('ok  ' if ok else 'FAIL', what, got if ok else '%r, expected %r' % (got, want)))
        if not ok:
            fails.append(what)

    from unicorn.ppc_const import UC_PPC_REG_MSR
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)   # FP on (the stubs save f0-f13)
    e.mu.mem_map(HEAPMEM, HEAPSIZE)
    for x in (0x04B80558, 0x04B80698, 0x04B80A68):          # OS mutexes
        e.stub(x, lambda s: 0)

    def memset(s):
        if s.r(5):
            s.mu.mem_write(s.r(3), bytes([s.r(4) & 0xFF]) * s.r(5))
        return s.r(3)
    e.stub(0x04B811D0, memset)
    e.stub(0x04B811C8, lambda s: s.r(3))
    lines = []

    def osreport(s):
        fmt = s.cstr(s.r(3))
        assert fmt.startswith('S4DIAG %s k=%X a=%X b=%X'), fmt
        lines.append((s.cstr(s.r(4)), s.r(5), s.r(6), s.r(7)))
        return 0
    e.stub(D.OSREPORT_VENEER, osreport)
    h = e.alloc(0x200, b'\0')
    e.call(0x032D2C0C, h)
    e.call(0x032D2DAC, h, HEAPMEM, HEAPSIZE, 0, 1, 1)
    ctx = 0x81000000                                          # the resource system (its tables zero: nothing to purge)
    e.mu.mem_map(ctx, 0x140000)
    e.setw(ctx + 0x64, h)
    e.setw(ctx + 0x133A7C, 5)                                 # the throttle
    node = e.alloc(0x40, b'\0')
    e.setw(node + 0x20, 0x21C4380)
    e.setw(node + 0x28, 237696)
    used = e.w(h + 0xB8)
    r = e.call(0x032D48C8, ctx, 0x200000, 0x80, node, 0, 1, count=5000000)
    check('2 MiB from a 1 MiB heap: refused', r, 0)
    check('the lines', [x[0] for x in lines], ['res-miss', 'res-heap', 'res-fail'])
    if len(lines) == 3:
        check('res-miss: the throttle before, the node\'s offset / size', lines[0][1:], (5, 0x21C4380, 237696))
        check('res-heap: in use, size, asked', lines[1][1:], (used, HEAPSIZE, 0x200000))
        check('res-fail: asked, the node\'s offset / size', lines[2][1:], (0x200000, 0x21C4380, 237696))
    check('the throttle after (+0x32)', e.w(ctx + 0x133A7C), 5 + 0x32)
    del lines[:]
    e.setw(ctx + 0x133A7C, 0)
    r = e.call(0x032D48C8, ctx, 0x10000, 0x80, node, 0, 1, count=5000000)
    check('64 KiB: given', HEAPMEM <= r < HEAPMEM + HEAPSIZE, True)
    check('64 KiB: nothing logged', lines, [])
    # res-folder: its hook replays the bl it replaced
    hook = e.w(0x032DDB80)
    off = hook & 0x3FFFFFC
    stub = 0x032DDB80 + (off - 0x4000000 if off & 0x2000000 else off)
    x = stub
    while True:
        w = e.w(x)
        if w >> 26 == 18 and w & 1:
            o = w & 0x3FFFFFC
            o = o - 0x4000000 if o & 0x2000000 else o
            if x + o == 0x032D4C88:
                break
        x += 4
        assert x < stub + 0x80, 'no replayed bl 0x032D4C88 after the res-folder hook'
    nxt = e.w(x + 4)
    o = nxt & 0x3FFFFFC
    o = o - 0x4000000 if o & 0x2000000 else o
    check('res-folder: the replayed bl 0x032D4C88, then b back to 0x032DDB84', (nxt >> 26, x + 4 + o), (18, 0x032DDB84))
    print('%d failed' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
