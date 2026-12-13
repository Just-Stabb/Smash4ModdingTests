#!/usr/bin/env python3
"""Cemu's hash of an RPX file (the crash log's "RPXHash: ........", CafeSystem.cpp's generateHashFromRawRPXData), and its SHA-1.

    cemu_rpx_hash.py FILE.rpx [FILE.rpx ...]

h = 0x3416DCBF; for each byte c of the whole file: h = rotl(h, 3) + c (32-bit). The file is only read.
"""
import hashlib
import sys


def cemu_hash(data):
    h = 0x3416DCBF
    for c in data:
        h = (((h << 3) | (h >> 29)) + c) & 0xFFFFFFFF
    return h


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    for p in argv:
        data = open(p, "rb").read()
        print("%08x  sha1 %s  %d bytes  %s" % (cemu_hash(data), hashlib.sha1(data).hexdigest(), len(data), p))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
