#!/usr/bin/env python3
"""The words that differ between two Wii U RPX files, section by section (the loadable sections' decompressed bytes).

    rpx_diff.py A.rpx B.rpx [--max N] [--range LO-HI]

Per section: its address, sizes, and the differing 32-bit words ("0x........ A ........ B ........"; runs of consecutive words
grouped), the first N of them (default 200) after the --range filter (memory addresses, LO inclusive, HI exclusive). Sections
are matched by address. Exit status 1 when anything differs. The files are only read.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rpx_patch  # noqa: E402


def sections(path):
    d, _shoff, _ent, secs = rpx_patch.load(path)
    return {s[3]: bytes(rpx_patch.section_data(d, s)) for s in secs if s[1] in (1, 8) and s[3] and s[5]}


def main(argv):
    args = [a for a in argv]
    mx, lo, hi = 200, 0, 1 << 32
    if "--max" in args:
        i = args.index("--max")
        mx = int(args[i + 1], 0)
        del args[i:i + 2]
    if "--range" in args:
        i = args.index("--range")
        lo, hi = (int(x, 0) for x in args[i + 1].split("-"))
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        return 2
    a, b = sections(args[0]), sections(args[1])
    differ = 0
    for addr in sorted(set(a) | set(b)):
        if addr not in a or addr not in b:
            print("section 0x%08X: only in %s" % (addr, "A" if addr in a else "B"))
            differ += 1
            continue
        x, y = a[addr], b[addr]
        n = min(len(x), len(y)) // 4 * 4
        words = []
        for o in range(0, n, 4):
            if x[o:o + 4] != y[o:o + 4] and lo <= addr + o < hi:
                words.append(o)
        if not words and len(x) == len(y):
            continue
        differ += 1
        print("section 0x%08X: %d / %d bytes, %d words differ%s" % (addr, len(x), len(y), len(words), "" if len(x) == len(y) else " (sizes differ)"))
        shown = 0
        for o in words:
            if shown >= mx:
                print("  ... and %d more" % (len(words) - shown))
                break
            print("  0x%08X A %08X B %08X" % (addr + o, struct.unpack(">I", x[o:o + 4])[0], struct.unpack(">I", y[o:o + 4])[0]))
            shown += 1
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
