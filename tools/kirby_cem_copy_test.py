#!/usr/bin/env python3
"""Tests tools/kirby_cem_copy_cave.py's patch in unicorn, with the executables' own code (the vanilla code around each
hook and every older cave's stub it meets on the way run as they are).

  python3 tools/kirby_cem_copy_test.py PATCHED.rpx ORIGINAL.rpx

ORIGINAL is the executable the cave was laid on (gkb23_cem18, or it with GigaMac v2's cave, or GigaMac v3's step 4:
tools/gigamac_exe_build.py). Run with
ORIGINAL twice, it fails (the old executable refuses Cementoss); with the patched one it passes:
- the region free in ORIGINAL, the hooked words vanilla (or another cave's bl), no branch into them;
- the only words that differ: the region, the eight hooks, Mario's copy header (no word rewritten by a relocation);
- copy_grant (0x02EFCDA4 - 0x02EFCDD0, then its store 0x02EFCEE0 - 0x02EFCEE8), kinds 0 - 0x50: Cementoss (0x48)
  granted as Mario's copy (r28 = 3, int 0x100000A4 = 3, the marker 0x100000A0 = 0x48); every other kind exactly as
  in ORIGINAL (granted or refused, r28, both ints);
- the copy-resource loader (0x030C46A8 - its bound), its other user (0x030C5254 - ) and the release (0x030C5BD0 - ):
  0x48 passes as 3, every other kind as in ORIGINAL; the names its slot reads (0x030C4704 - 0x030C471C: the motion
  folder, r10 its first byte; 0x030C4830 - 0x030C483C: the hat): "cementoss" / "cementosscap" for 0x48, every
  other kind's ORIGINAL's;
- the pool builder (0x02EFDC68 - 0x02EFDC90), every weapon kind 0 - the last new one, flags on / off, owner loaded or
  not: Cementoss's kinds (0x1A5 - 0x1A8) pooled only with him loaded; every other kind as in ORIGINAL;
- Mario's copy header: ORIGINAL's records, then the ball (0x1A5) and the pillar (0x1A6), Mario's fireball spawner.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kirby_cem_copy_cave as C  # noqa: E402
import kirby_copy_pool_test as PT  # noqa: E402
from kirby_copy_new_test import Img, reloc_clashes, bl_target  # noqa: E402
from unicorn import UcError, UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_PC  # noqa: E402

FAIL = []
INTS = 0x7F002000               # Kirby's int array (+0x280 marker, +0x290 copy kind)
OBJ = 0x7F003000                # copy_grant's r26 / the store's r6 (read only)
REC = 0x7F004000                # a pool record
STACK = PT.STACK
ZERO = PT.ZERO


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    if not ok:
        FAIL.append(what)


def run(mu, start, stops, regs, count=300):
    """run from start until one of stops; the stop reached (None: neither)"""
    hit = []

    def cb(uc, addr, _size, _u):
        if addr in stops:
            hit.append(addr)
            uc.emu_stop()
    h = mu.hook_add(UC_HOOK_CODE, cb)
    for r, v in regs.items():
        PT.setr(mu, r, v)
    PT.setr(mu, 1, STACK)
    try:
        mu.emu_start(start, 0xFFFFFFFC, count=count)
    except UcError as e:
        hit.append('fault %s at 0x%08X' % (e, mu.reg_read(UC_PPC_REG_PC)))
    mu.hook_del(h)
    return hit[0] if hit else None


def emu(img):
    mu = PT.emu(img)
    mu.mem_map(0x7F010000, 0x10000)
    return mu


def cstr(mu, a):
    s = b''
    while len(s) < 64:
        c = bytes(mu.mem_read(a, 1))
        if c == b'\0':
            break
        s += c
        a += 1
    return s.decode('latin1')


def grant(mu, k):
    """copy_grant's start for kind k: (granted?, r28, marker, copy kind) (the store run when granted)"""
    mu.mem_write(INTS, b'\x55' * 0x400)
    regs = {r: 0x1000 + r for r in range(32)}
    regs.update({6: k, 26: ZERO, 3: 0x7F010000, 4: 0x7F010000, 5: 0, 7: 0x7F010000, 0: 0x0200ABCD})
    stop = run(mu, 0x02EFCDA4, {0x02EFCDD0, 0x02EFD0E8}, regs)
    r28 = PT.reg(mu, 28)
    lr_kept = struct.unpack('>I', bytes(mu.mem_read(STACK + 0x6C, 4)))[0] == 0x0200ABCD
    if stop != 0x02EFCDD0:
        return (stop == 0x02EFD0E8 and 'refused' or stop, r28, lr_kept)
    regs = {6: OBJ, 7: INTS, 28: r28, 11: 0x11, 12: 0x12}
    stop2 = run(mu, 0x02EFCEE0, {0x02EFCEE8}, regs)
    marker, kind = struct.unpack('>I', bytes(mu.mem_read(INTS + 0x280, 4)))[0], \
        struct.unpack('>I', bytes(mu.mem_read(INTS + 0x290, 4)))[0]
    return ('granted' if stop2 == 0x02EFCEE8 else stop2, r28, lr_kept, hex(marker), hex(kind))


def resources(mu, img, k):
    """the loader's map, the two names, its other user's and the release's map for an entry of kind k"""
    regs = {r: 0x2000 + r for r in range(32)}
    regs.update({4: k, 5: 0, 6: 0, 7: 0})
    stop = run(mu, 0x030C46A8, {0x030C46D0, 0x030C4D14}, regs)
    out = [stop, PT.reg(mu, 28)]
    if stop == 0x030C46D0:
        r28 = PT.reg(mu, 28)
        stop = run(mu, 0x030C4704, {0x030C471C, 0x030C47F4}, {28: r28, 10: 0x55, 12: 0x66})
        out += [stop, cstr(mu, PT.reg(mu, 7)), PT.reg(mu, 10)]
        stop = run(mu, 0x030C4830, {0x030C4840, 0x030C4D14},
                   {21: 4 * r28, 23: 0x1041A7B8, 7: 0, 11: 0x55, 12: 0x66})
        out += [stop, cstr(mu, PT.reg(mu, 7)) if stop == 0x030C4840 else None]
    stop = run(mu, 0x030C5254, {0x030C5274, 0x030C5BA8}, {4: k, 6: 0, 16: 0xDEAD, 12: 0x66})
    out += [stop, PT.reg(mu, 16)]
    stop = run(mu, 0x030C5BD0, {0x030C5BE4, 0x030C5ECC}, {4: k, 3: 0, 23: 0xDEAD, 12: 0x66})
    out += [stop, PT.reg(mu, 23)]
    return out


def pool(mu, kind, flags, count=5):
    mu.mem_write(REC, struct.pack('>4I', kind | flags, count, 0x02F1AC88, 0))
    regs = {r: 0x3000 + r for r in range(32)}
    regs.update({12: REC, 18: 0, 19: 0xDEAD})
    stop = run(mu, 0x02EFDC68, {0x02EFDC90, 0x02EFDCEC, 0x02EFDD08}, regs)
    return stop, PT.reg(mu, 19), PT.reg(mu, 16) if stop == 0x02EFDC90 else None


def main():
    new, old = Img(sys.argv[1]), Img(sys.argv[2])

    def ow(a):
        try:
            return old.w(a)
        except KeyError:
            return 0
    # ---- the original
    for at, orig, text in C.HOOKS:
        w = old.w(at)
        check('original 0x%08X `%s` (or another cave\'s bl)' % (at, text), w == orig or (w >> 26, w & 3) == (18, 1), True)
    for a in range(C.CAVE, C.LIMIT, 4):
        if ow(a):
            check('region 0x%08X free in the original' % a, ow(a), 0)
            break
    into = []
    for at, _o, _t in C.HOOKS:
        for a in range(at - 0x8000, at + 0x8000, 4):
            try:
                w = old.w(a)
            except KeyError:
                continue
            op = w >> 26
            if op == 18 and not w & 2 and bl_target(a, w) == at:
                into.append(hex(a))
            if op == 16 and not w & 2 and a + (((w & 0xFFFC) ^ 0x8000) - 0x8000) == at:
                into.append(hex(a))
    check('no branch into a hooked word', into, [])
    # ---- what changed
    changed = []
    for (b, d), (b2, d2) in zip(new.segs, old.segs):
        assert b == b2
        for o in range(0, min(len(d), len(d2)), 4):
            if d[o:o + 4] != d2[o:o + 4]:
                changed.append(b + o)
        for o in range(len(d2), len(d), 4):
            if d[o:o + 4] != b'\0\0\0\0':
                changed.append(b + o)
    allowed = {at for at, _o, _t in C.HOOKS} | {C.MARIO_HDR, C.MARIO_HDR + 4}
    check('only the region, the hooks and Mario\'s copy header changed',
          [hex(a) for a in changed if a not in allowed and not C.CAVE <= a < C.LIMIT], [])
    check('every hook changed', sorted(hex(a) for a in allowed if a not in changed), [])
    check('no word the build changed is rewritten by a relocation', reloc_clashes(new, old), [])
    # ---- Mario's copy list
    recs0 = [tuple(old.w(old.w(C.MARIO_HDR) + 16 * i + 4 * j) for j in range(4)) for i in range(old.w(C.MARIO_HDR + 4))]
    hdr = new.w(C.MARIO_HDR)
    recs = [tuple(new.w(hdr + 16 * i + 4 * j) for j in range(4)) for i in range(new.w(C.MARIO_HDR + 4))]
    check('Mario\'s copy list: the original\'s records, then the ball and the pillar (articles 6 / 7)',
          recs, recs0 + list(C.NEW_RECORDS))
    # ---- behaviour, new against old
    mn, mo = emu(new), emu(old)
    bad = []
    for k in range(0x51):
        gn, go = grant(mn, k), grant(mo, k)
        if k == C.KIND:
            check('copy_grant: Cementoss granted as Mario\'s copy (r28 3, LR saved, marker 0x48, kind 3)', gn,
                  ('granted', 3, True, '0x48', '0x3'))
            print('     (original: %r)' % (go,))
        elif gn != go:
            bad.append((hex(k), gn, go))
    check('copy_grant: every other kind 0 - 0x50 as in the original', bad, [])
    bad = []
    for k in range(0x51):
        rn, ro = resources(mn, new, k), resources(mo, old, k)
        if k == C.KIND:
            check('copy resources: Cementoss\'s slot loads as 3, motion/cementossbody, model/cementosscap; other '
                  'user / release 3', rn, [0x030C46D0, 3, 0x030C471C, 'cementoss', ord('c'), 0x030C4840,
                                           'cementosscap', 0x030C5274, 3, 0x030C5BE4, 3])
            print('     (original: %r)' % (ro,))
        elif rn != ro:
            bad.append((hex(k), rn, ro))
    check('copy resources: every other kind 0 - 0x50 as in the original', bad, [])
    import kirby_copy_pool_cave as P
    vl_new, refcnt = P.layout()
    own = P.new_owners()
    last = max(own)
    bad, cem = [], []
    for kind in range(last + 2):
        o = own.get(kind)
        for flags in (0, 0x40000000, 0x80000000):
            for present in (False, True):
                loaded = set(range(0x60)) - ({o} if (o is not None and not present) else set())
                PT.set_loaded(mn, loaded, vl_new, refcnt)
                PT.set_loaded(mo, loaded, vl_new, refcnt)
                pn, po = pool(mn, kind, flags), pool(mo, kind, flags)
                if o == C.KIND and flags != 0x80000000:      # the top bit: the builder skips the record first
                    want = (0x02EFDC90, 5, 5) if present else (0x02EFDCEC, 0, None)
                    if pn != want:
                        cem.append((hex(kind), flags, present, pn, want))
                elif pn != po:
                    bad.append((hex(kind), flags, present, pn, po))
    check('pool: Cementoss\'s weapons (0x1A5 - 0x1A8) pooled only with him loaded', cem, [])
    check('pool: every other weapon kind 0 - 0x%X as in the original' % (last + 1), bad, [])
    print('%d failures' % len(FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
