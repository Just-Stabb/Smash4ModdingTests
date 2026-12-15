#!/usr/bin/env python3
"""Run the game's file resource heap (the allocator the select screen's portrait preloads use) in unicorn at a given
size and fill it, to see how much it really gives.

  python3 tools/resource_heap_emu.py RPX SIZE [--block N] [--count N]

The heap: ctor 0x032D2C0C, init 0x032D2DAC(heap, start, size, 0, 1, 1) as the resource system makes it
(0x033FA2A0 / 0x033FA358: its small-block pool 0x033757E0 in the block's start), alloc 0x032D2AC8(heap, size, align),
free 0x032D2AE0(heap, p); OS mutexes stubbed, memset / memcpy done in Python. Allocates --count blocks of --block
bytes (default 237696, a chr_13 portrait, 0x80-aligned as 0x032D4008 asks) and prints the first failure.
docs/kind-expansion.md "The panel portrait": the user's executable at 704 MiB (Extended Memory) gives 3000 portraits
(680 MiB): the heap's size is not what stopped the user's panel portraits at ~155 MB of the preload.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kind_expand_test import Emu  # noqa: E402

BASE = 0x80000000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rpx')
    ap.add_argument('size')
    ap.add_argument('--block', type=int, default=237696)
    ap.add_argument('--count', type=int, default=3000)
    a = ap.parse_args()
    size = int(a.size, 0)
    e = Emu(a.rpx)
    e.mu.mem_map(BASE, (size + 0xFFFF) & ~0xFFFF)
    for x in (0x04B80558, 0x04B80698, 0x04B80A68):          # OSInitMutex / OSLockMutex / OSUnlockMutex (imports)
        e.stub(x, lambda s: 0)

    def memset(s):
        if s.r(5):
            s.mu.mem_write(s.r(3), bytes([s.r(4) & 0xFF]) * s.r(5))
        return s.r(3)

    def memcpy(s):
        if s.r(5):
            s.mu.mem_write(s.r(3), bytes(s.mu.mem_read(s.r(4), s.r(5))))
        return s.r(3)
    e.stub(0x04B811D0, memset)
    e.stub(0x04B811C8, memcpy)
    h = e.alloc(0x200, b'\0')
    e.call(0x032D2C0C, h)
    e.call(0x032D2DAC, h, BASE, size, 0, 1, 1)
    used = 0
    for i in range(a.count):
        if not e.call(0x032D2AC8, h, a.block, 0x80):
            print('heap 0x%X: allocation %d of %d bytes failed, %d bytes (%.1f MiB) given' % (
                size, i, a.block, used, used / 2 ** 20))
            return
        used += a.block
    print('heap 0x%X: all %d allocations of %d bytes given: %d bytes (%.1f MiB)' % (size, a.count, a.block, used,
                                                                                       used / 2 ** 20))


if __name__ == '__main__':
    main()
