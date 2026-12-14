#!/usr/bin/env python3
"""TEMPORARY diagnostic executable (the select screen's missing panel portraits, docs/kind-expansion.md "The panel
portrait"): OSReport lines from the file resource system's allocator and folder loader, so Cemu's log shows which
allocation fails, for which file, how full the heap is and what the failure throttle holds. Not for the normal
chain build (tools/exe_chain.py); built on the chain's output. Prints rpx_patch.py arguments.

  python3 tools/rpx_patch.py CHAIN.rpx OUT.rpx $(python3 tools/diag_resalloc_cave.py --rpx CHAIN.rpx)

Uses tools/diag_crumbs_cave.py's machinery (the OSReport veneer, one `b` hook per step, every volatile register
saved) with these steps instead of its fighter ones, in CAVE (its own 0x04BAA000 is taken in the chain's executable;
0x04C06000 - 0x04C07000 is unused space of Cementoss's region 2, nothing branches to or addresses it: checked
against --rpx, zeros). Each line is
`S4DIAG <step> k=<..> a=<..> b=<..> n=<serial>` (Cemu: Debug > Logging > "Coreinit Logging"):

- res-folder (0x032DDB80, the folder load 0x032DDB48's packed branch, folders of 4 MB or more decompressed):
  k = the folder's decompressed size, a = the default resource heap's bytes in use ([ctx+0x64] +0xB8),
  b = that heap's size (+0xB4). The order these come in is the order the folders load.
- res-miss (0x032D4910, the allocator 0x032D48C8's first attempt failed): k = the failure throttle
  [ctx+0x133A7C] before this failure, a / b = the node's package offset / decompressed size (+0x20 / +0x28; a folder
  for a whole span, a file in the one-at-a-time fallback).
- res-heap (0x032D4940, the heap the retry uses, 0x032D3FE8): k = its bytes in use (+0xB8), a = its size (+0xB4),
  b = the bytes asked for.
- res-fail (0x032D4BFC, the allocator gives up: returns 0): k = the bytes asked for, a / b = the node's offset /
  decompressed size.

The heap fields (+0xB4 size, +0xB8 bytes in use, +0xA4 / +0xAC the top and its high-water mark) were read from the
heap code run in unicorn (tools/resource_heap_emu.py's set-up: 3 x 1 MiB taken -> +0xB8 0x300000).
Writable data: the crumb counter in the cave (inside the rollback snapshot's cave region 0x04B77E20 - 0x04C1F000).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import diag_crumbs_cave as D  # noqa: E402

S = D.SLOT
CAVE, LIMIT = 0x04C06000, 0x04C07000


def node_ab(tag):
    """r5 / r6 = the node r29's (its alias's) +0x20 / +0x28; 0 / 0 with no node"""
    return ('li r5, 0\nli r6, 0\ncmpwi r29, 0\nbeq %(t)s_d\nlwz r7, 0(r29)\ncmpwi r7, 0\nbne %(t)s_h\nmr r7, r29\n'
            '%(t)s_h:\nlwz r5, 0x20(r7)\nlwz r6, 0x28(r7)\n%(t)s_d:' % dict(t=tag))


STEPS = [
    ('res-folder', 0x032DDB80, None,                    # bl 0x032D4C88 (r3 ctx, r6 the folder node)
     'lwz r8, %d(r1)\nlwz r7, 0(r8)\ncmpwi r7, 0\nbne rf_h\nmr r7, r8\nrf_h:\nlwz r4, 0x28(r7)\nlis r9, 0x40\n'
     'cmplw r4, r9\nblt skip\nlwz r9, %d(r1)\nlwz r9, 0x64(r9)\ncmpwi r9, 0\nbeq skip\nlwz r5, 0xB8(r9)\n'
     'lwz r6, 0xB4(r9)' % (S(6), S(3)),
     'a packed folder of 4 MB or more starts loading (0x032DDB48): k = its size, a / b = the heap in use / size'),
    ('res-miss', 0x032D4910, 0x2C1E0000,                # cmpwi r30, 0: the first attempt returned 0
     'addis r7, r26, 0x13\nlwz r4, 0x3A7C(r7)\n' + node_ab('rm'),
     'the allocator\'s first attempt failed (0x032D48C8): k = the throttle, a / b = the node\'s offset / size'),
    ('res-heap', 0x032D4940, 0x7C781B78,                # mr r24, r3: the heap of the retry
     'lwz r7, %d(r1)\ncmpwi r7, 0\nbeq skip\nlwz r4, 0xB8(r7)\nlwz r5, 0xB4(r7)\nmr r6, r27' % S(3),
     'the heap the retry uses: k = in use, a = its size, b = the bytes asked for'),
    ('res-fail', 0x032D4BFC, 0x38000000,                # li r0, 0: the allocator returns 0
     'mr r4, r27\n' + node_ab('rx'),
     'the allocator gave up (returns 0): k = the bytes asked for, a / b = the node\'s offset / size'),
]


def args(rpx):
    D.all_steps = lambda orig: STEPS
    D.CAVE, D.LIMIT = CAVE, LIMIT
    D.TRAP_RANGES = ()
    return D.args(rpx)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True, help='the executable it goes on (tools/exe_chain.py\'s output)')
    ap.add_argument('--steps', action='store_true', help='list the steps')
    a = ap.parse_args()
    if a.steps:
        for i, s in enumerate(STEPS):
            print('%2d %-11s 0x%08X  %s' % (i + 1, s[0], s[1], s[4]))
        return
    print(' '.join(args(a.rpx)))


if __name__ == '__main__':
    main()
