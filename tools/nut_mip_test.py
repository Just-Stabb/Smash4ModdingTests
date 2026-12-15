#!/usr/bin/env python3
"""tools/nut.py's mip chains (write_ntwu(mips=True), mip_layout, decode of a level):

  python3 tools/nut_mip_test.py [VANILLA_FIGHTER_DIR ...]      (e.g. .../fighter: the game's model.nut files, read only)

1. Without mips write_ntwu is as before (one level, swizzle 0xD0000, the same header and layout).
2. With mips, for BC1 / BC3 / RGBA8 of square, flat and odd sizes: a full chain to 1 x 1 (levels, GX2 mip size and
   mipOffset list, the header's own (image size, mip size) list, sizes and offsets), every level decoding to the box
   filtered level before it (as that image written as a texture of its own: RGBA8 exactly); an entry's own fourth
   item keeps one level.
3. With the game's files given: mip_layout gives every vanilla model texture's own image size, pitch, mip size,
   first 1D level and mipOffset list (its swizzle's bank bits passed in), and the vanilla header's 0x30 list is
   (image size, mip size, 0 ...) as ours.
"""
import glob
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nut  # noqa: E402

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)
        print('FAIL', what)


def single_level():
    rng = np.random.default_rng(3)
    img = rng.integers(0, 255, (48, 80, 4), dtype=np.uint8)
    d, ts = nut.load_bytes(nut.write_ntwu([(0x40000001, 0x33, img)]))
    t = ts[0]
    check((t.levels, t.swizzle, t.header_size, t.mip_size, t.mip_off - t.hp) == (1, 0xD0000, 0x50, 0, 0),
          'single level: levels / swizzle / header / mips %r' % ((t.levels, hex(t.swizzle), t.header_size,
                                                                 t.mip_size, t.mip_off - t.hp),))
    check(np.abs(nut.decode(d, t).astype(int) - img).mean() < 40, 'single level decodes')


def smooth(w, h, seed):
    """a texture-like image: gradients and a few soft blobs (BC's error on noise says nothing)"""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w] / max(w, h)
    img = np.stack([x * 255, y * 255, (x + y) * 127, 255 - y * 200], -1)
    for _ in range(4):
        cx, cy, r = rng.random(3)
        img += 80 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (0.02 + 0.1 * r))[..., None] * rng.random(4)
    return np.clip(img, 0, 255).astype(np.uint8)


def chains():
    for w, h in ((64, 64), (256, 32), (100, 37), (1024, 512), (8, 8), (3, 5)):
        imgs = [(0x40000000 + i, f, smooth(w, h, i)) for i, f in enumerate((0x31, 0x33, 0x1A))]
        data = nut.write_ntwu(imgs, mips=True)
        d, ts = nut.load_bytes(data)
        for (i, f, im), t in zip(imgs, ts):
            n = nut.mip_count(w, h)
            lay, isz, msz, first1d, offs = nut.mip_layout(f, w, h, n)
            check((t.levels, t.image_size, t.mip_size, t.mip_offsets, t.swizzle) == (n, isz, msz, offs, first1d << 16),
                  '%dx%d %X: GX2 levels / sizes / offsets' % (w, h, f))
            check(max(w >> (n - 1), h >> (n - 1)) == 1, '%dx%d: chain to 1 x 1' % (w, h))
            hs = t.header_size
            check(hs == 0x50 + -(-4 * n // 16) * 16, '%dx%d %X: header size %X' % (w, h, f, hs))
            lst = struct.unpack('>2I', d[t.hp + 0x30:t.hp + 0x38])
            check(lst == (isz, msz) and not any(d[t.hp + 0x38:t.hp + hs - 0x20]),
                  '%dx%d %X: header list %r' % (w, h, f, lst))
            check(struct.unpack('>I', d[t.hp + 8:t.hp + 12])[0] == isz + msz and
                  struct.unpack('>I', d[t.hp:t.hp + 4])[0] == isz + msz + hs and d[t.hp + 0x11] == n,
                  '%dx%d %X: header data size / levels' % (w, h, f))
            check(t.mip_off == t.data_off + isz, '%dx%d %X: mips right after the image' % (w, h, f))
            ref = im
            for lv in range(n):
                dec = nut.decode(d, t, lv)
                check(dec.shape[:2] == (max(1, h >> lv), max(1, w >> lv)), '%dx%d %X level %d size' % (w, h, f, lv))
                # the level's blocks are the box-filtered level before it, encoded as a texture of its own would be
                d1, t1 = nut.load_bytes(nut.write_ntwu([(1, f, ref)]))
                one = nut.decode(d1, t1[0])
                check(np.array_equal(dec, one), '%dx%d %X level %d: not the encoded half' % (w, h, f, lv))
                if f == 0x1A:
                    check(np.array_equal(dec, ref), '%dx%d RGBA8 level %d exact' % (w, h, lv))
                if lv + 1 < n:
                    ref = nut._half(ref)
    # an entry's own flag: one level (a lookup ramp)
    ramp = np.zeros((32, 256, 4), dtype=np.uint8)
    d, ts = nut.load_bytes(nut.write_ntwu([(1, 0x31, ramp, False), (2, 0x31, ramp)], mips=True))
    check([t.levels for t in ts] == [1, 9], 'per-entry mips flag: %r' % [t.levels for t in ts])
    # the half: floor sizes, 2 x 2 means
    a = np.arange(5 * 3 * 4, dtype=np.uint8).reshape(5, 3, 4)
    hlf = nut._half(a)
    check(hlf.shape == (2, 1, 4) and hlf[0, 0, 0] == np.rint((a[0, 0, 0] + a[0, 1, 0] + a[1, 0, 0] + a[1, 1, 0]) / 4.0),
          'half: %r' % (hlf.shape,))


def vanilla(dirs):
    n = 0
    for root in dirs:
        for f in sorted(glob.glob(os.path.join(root, '*', 'model', '*', '*', 'model.nut'))):
            try:
                d, ts = nut.load(f)
            except AssertionError:
                continue
            for t in ts:
                if t.dim != 1 or t.depth != 1 or (t.fmt & 0x3F) not in (0x31, 0x32, 0x33, 0x34, 0x35, 0x1A):
                    continue
                n += 1
                lay, isz, msz, first1d, offs = nut.mip_layout(t.fmt & 0x3F, t.w, t.h, t.levels, t.swizzle)
                check((isz, lay[0][4], msz, offs) == (t.image_size, t.pitch, t.mip_size, t.mip_offsets) and
                      (t.levels == 1 or first1d == t.swizzle >> 16),
                      '%s %08X %dx%d x%d: layout' % (f, t.tex_id or 0, t.w, t.h, t.levels))
                if t.levels > 1:
                    lst = struct.unpack('>2I', d[t.hp + 0x30:t.hp + 0x38])
                    check(lst == (t.image_size, t.mip_size), '%s %08X: header list %r' % (f, t.tex_id or 0, lst))
    print('vanilla textures checked:', n)
    check(n > 0 or not dirs, 'no vanilla textures found in %s' % dirs)


def main():
    single_level()
    chains()
    vanilla(sys.argv[1:])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
