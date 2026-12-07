#!/usr/bin/env python3
"""GigaMac v18's neutral special cave (tools/gigamac_nspec_cave.py) in unicorn: both hooks run at their places in the
game's code (from the far call's first word to the word after the fourth), on fake fighters / weapons.

  python3 tools/gigamac_nspec_cave_test.py PATCHED.rpx [BEFORE.rpx]

Stubbed (recording their arguments): the node mask test 0x02D42C44 (its answer chosen per case), his EffectModule's
vt +0x44 (the effect request). Checked:
- words: the patched file has every word, the hooks' words in BEFORE are the game's, no relocation on them, no branch
  into them from around, the region is free in BEFORE;
- PAIR (0x02C0F8EC - 0x02C0F8F8): the mask test called with the pass's nodes (r26, r21); his line (Part 0 in 0x15B)
  against a projectile in the clank pass: 1 whatever the masks; his body boxes (Part 2 in 0x157 / 0x15B) against a
  projectile: 1, against a fighter's attack: 0 even when the masks meet; either side (A or B); the line against a
  fighter's attack: the game's answer; in the attack / hurtbox pass the body boxes 0, the line the game's; a shield
  (pass 2, 0) against the body boxes 0, against the line the game's; his pull (Part 1), Part 0 in 0x157, the body Part
  in his KO punch (0x15D), Little Mac (0x29) with the line's Part in 0x15B: the game's; cr0 = cmpwi r3, 0; the
  non-volatile registers and the stack kept;
- RESOLVE (0x02C0A7C0 - 0x02C0A7CC): f29 = f30 x f1 (the replaced fmuls); his line (id 0 in 0x15B) and body boxes (ids
  3 / 7 in 0x157 / 0x15B) go on (cr0 not LT) whatever the damages (17 against 40); a body box against a projectile
  (record +0x1C 1): the guard mark 0x0100001F at the record's +8, size 2.0, his EffectModule, r6 0x10575A30, r7 0,
  r8 -1, r9 / r10 0; against a fighter's attack: no mark; the other side his line / body box: it loses (LT) even with
  40 against 17; his pull (id 1), id 0 in 0x157, id 8, Little Mac: the game's compare (both ways); registers kept.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_nspec_cave as C  # noqa: E402
import kind_expand as K  # noqa: E402
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_MSR, UC_PPC_REG_CR, UC_PPC_REG_FPR1, UC_PPC_REG_FPR12,  # noqa: E402
                               UC_PPC_REG_FPR28, UC_PPC_REG_FPR29, UC_PPC_REG_FPR30)

FAILS = []
SP0 = STACK + 0xF0000


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    return ok


def dbits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bitsd(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class Run(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.calls = []
        self.mask_ans = 0
        self.stub(C.MASKS, lambda e: (e.rec('masks', 3, 4), e.mask_ans)[1])
        self.eff_fn = self.alloc(4)
        self.stub(self.eff_fn, self.effect)
        self.vt = self.alloc(0x100, b'\0')
        self.setw(self.vt + 0x44, self.eff_fn)
        self.params = self.alloc(0x100, b'\0')
        self.mu.mem_write(self.params + 0xDC, struct.pack('>f', 9.0))

    def rec(self, name, *regs):
        self.calls.append((name,) + tuple(self.r(i) for i in regs))

    def effect(self, e):
        f1 = round(bitsd(self.mu.reg_read(UC_PPC_REG_FPR1)), 4)
        self.calls.append(('effect',) + tuple(self.r(i) for i in range(3, 11)) + (f1,))
        return 0

    def fighter(self, kind, status):
        """(the AttackModule, its container), the fighter laid out as the game's: accessor = fighter + 0x230"""
        blk = self.alloc(0x7400 + 0x230, b'\0')
        acc = blk + C.FIGHTER_TO_ACC
        self.setw(blk + C.KIND_AT, kind)
        self.setw(blk + C.ACC, acc)
        st = self.alloc(0x80, b'\0')
        self.setw(acc + C.STATUS_MOD, st)
        self.setw(st + 0x48, status)
        em = self.alloc(0x40, b'\0')
        self.setw(em, self.vt)
        self.setw(acc + C.EFFECT_MOD, em)
        am = self._am(acc, 0)
        return dict(am=am, cont=am + 8, em=em)

    def weapon(self, kind=0x49):
        wacc = self.alloc(0x400, b'\0')
        am = self._am(wacc, C.WEAPON)
        return dict(am=am, cont=am + 8, em=0)

    def _am(self, acc, cat, ctype=0):
        am = self.alloc(0x200, b'\0')
        self.setw(am + 4, acc)
        cont = am + 8
        self.setw(cont + 0xC, self.alloc(20 * C.ENTRY, b'\0'))
        self.setw(cont + 0x14, ctype)
        self.setcat(cont, cat)
        return am

    def container(self, ctype, cat=0):
        c = self.alloc(0x40, b'\0')
        self.setw(c + 0xC, self.alloc(4 * C.ENTRY, b'\0'))
        self.setw(c + 0x14, ctype)
        self.setcat(c, cat)
        return c

    def setcat(self, at, cat):
        """a category as the game stores it (container / record +0x1C: a BYTE, id >> 28; the init 0x02C0EEB4 `stb r7,
        0x1C(r3)`, the pair pass `stb r18, 0x1C(r15)`); the next three bytes are never written by the game: garbage"""
        self.mu.mem_write(at + 0x1C, bytes([cat, 0xA5, 0x5A, 0xC3]))

    def entry(self, cont, part):
        return self.w(cont + 0xC) + part * C.ENTRY

    def prime(self):
        self.calls = []
        for i in range(14, 32):
            self.mu.reg_write(REGS[i], 0x5A5A0000 + i)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)     # FP on
        self.mu.reg_write(UC_PPC_REG_1, SP0)

    def kept(self, skip=()):
        return all(self.r(i) == 0x5A5A0000 + i for i in range(14, 32) if i not in skip) and \
            self.mu.reg_read(UC_PPC_REG_1) == SP0

    def pair(self, a_cont, a_part, b_cont, b_part, masks):
        self.prime()
        self.mask_ans = masks
        regs = {26: 0x11110026, 21: 0x11110021, 30: a_cont, 31: b_cont,
                23: self.entry(a_cont, a_part), 24: self.entry(b_cont, b_part)}
        for i, v in regs.items():
            self.mu.reg_write(REGS[i], v)
        self.mu.emu_start(C.PAIR_HOOK, C.PAIR_HOOK + 16, count=100000)
        r3 = self.r(3)
        eq = bool((self.mu.reg_read(UC_PPC_REG_CR) >> 28) & 2)
        kept = all(self.r(i) == v for i, v in regs.items()) and self.kept(skip=regs)
        return r3, eq == (r3 == 0), kept, [c for c in self.calls if c[0] == 'masks']

    def resolve(self, own_am, other_am, own_id, other_id, rec_cat, own_dmg, other_dmg):
        self.prime()
        rec = self.alloc(0x40, b'\0')
        self.mu.mem_write(rec + 8, struct.pack('>fff', 1.5, 2.5, 0.0))
        self.setcat(rec, rec_cat)
        self.mu.mem_write(rec + 0x26, bytes([other_id, own_id]))
        regs = {31: own_am, 26: other_am, 25: rec, 12: self.params}
        for i, v in regs.items():
            self.mu.reg_write(REGS[i], v)
        self.mu.reg_write(UC_PPC_REG_FPR28, dbits(own_dmg))
        self.mu.reg_write(UC_PPC_REG_FPR30, dbits(other_dmg / 2.0))
        self.mu.reg_write(UC_PPC_REG_FPR1, dbits(2.0))
        self.mu.emu_start(C.RESOLVE_HOOK, C.RESOLVE_HOOK + 16, count=100000)
        lt = bool((self.mu.reg_read(UC_PPC_REG_CR) >> 28) & 8)
        f29 = round(bitsd(self.mu.reg_read(UC_PPC_REG_FPR29)), 4)
        kept = all(self.r(i) == v for i, v in regs.items() if i != 12) and self.kept(skip=regs)
        return ('goes on' if not lt else 'loses'), f29, kept, [c for c in self.calls if c[0] == 'effect'], rec


def words_checks(patched, before):
    p = C.patches()
    pimg = K.Image(patched)
    check('the patched executable has every word', [hex(a) for a, w in sorted(p.items()) if pimg.w(a) != w][:4], [])
    if not before:
        return
    img = K.Image(before)
    check('the hooks\' words in BEFORE are the game\'s', [hex(img.w(a)) for a in sorted(C.ORIGINAL)],
          [hex(C.ORIGINAL[a]) for a in sorted(C.ORIGINAL)])
    check('no relocation on a hooked word', [hex(a) for a in C.ORIGINAL if a in img.relocs()], [])
    hooked = set(C.ORIGINAL)
    into = []
    for base in (C.PAIR_HOOK, C.RESOLVE_HOOK):
        for a in range(base - 0x4000, base + 0x4000, 4):
            x = img.w(a)
            if x >> 26 in (16, 18) and not x & 2:
                off = x & (0x3FFFFFC if x >> 26 == 18 else 0xFFFC)
                top = 0x2000000 if x >> 26 == 18 else 0x8000
                t = a + (off - 2 * top if off & top else off)
                if t in hooked and t not in (C.PAIR_HOOK, C.RESOLVE_HOOK):
                    into.append(hex(a))
    check('no branch lands inside the replaced words (+-16 KB)', into, [])

    def w0(a):
        try:
            return img.w(a)
        except KeyError:
            return 0
    check('the region is free in BEFORE', [hex(a) for a in range(C.CAVE, C.LIMIT, 4) if w0(a)][:4], [])


def pair_checks(e):
    gm = lambda st: e.fighter(C.KIND, st)    # noqa: E731
    wp = e.weapon()
    fo = e.fighter(0x1, 0)                   # another fighter's attack
    hurt, shield = e.container(1), e.container(2)
    L, P, B = C.PART_LINE, 1, C.PART_BODY
    for masks in (0, 1):
        g = gm(C.ST_PUNCH)
        r = e.pair(g['cont'], L, wp['cont'], 0, masks)
        check('pair: line (A, 0x15B) vs a projectile, masks %d: 1, cr0, registers kept, the masks asked (r26, r21)'
              % masks, r, (1, True, True, [('masks', 0x11110026, 0x11110021)]))
        r = e.pair(wp['cont'], 0, g['cont'], L, masks)
        check('pair: a projectile vs line (B), masks %d: 1' % masks, r[:3], (1, True, True))
        for st in (C.ST_START, C.ST_PUNCH):
            g = gm(st)
            check('pair: body boxes (A, 0x%X) vs a projectile, masks %d: 1' % (st, masks),
                  e.pair(g['cont'], B, wp['cont'], 0, masks)[:3], (1, True, True))
            check('pair: a projectile vs body boxes (B, 0x%X), masks %d: 1' % (st, masks),
                  e.pair(wp['cont'], 1, g['cont'], B, masks)[:3], (1, True, True))
            check('pair: body boxes (0x%X) vs a fighter\'s attack, masks %d: 0' % (st, masks),
                  e.pair(g['cont'], B, fo['cont'], 0, masks)[:3], (0, True, True))
            check('pair: a fighter\'s attack vs body boxes (B, 0x%X), masks %d: 0' % (st, masks),
                  e.pair(fo['cont'], 0, g['cont'], B, masks)[:3], (0, True, True))
            check('pair: body boxes (0x%X) vs a hurtbox (pass 0, 1), masks %d: 0' % (st, masks),
                  e.pair(g['cont'], B, hurt, 0, masks)[:3], (0, True, True))
            check('pair: a shield vs body boxes (pass 2, 0, 0x%X), masks %d: 0' % (st, masks),
                  e.pair(shield, 0, g['cont'], B, masks)[:3], (0, True, True))
        g = gm(C.ST_PUNCH)
        for what, args in (('line vs a fighter\'s attack', (g['cont'], L, fo['cont'], 0)),
                           ('a fighter\'s attack vs line', (fo['cont'], 0, g['cont'], L)),
                           ('line vs a hurtbox', (g['cont'], L, hurt, 0)),
                           ('a shield vs line', (shield, 0, g['cont'], L)),
                           ('his pull (Part 1) vs a projectile', (g['cont'], P, wp['cont'], 0)),
                           ('Part 0 in 0x157 vs a projectile', (gm(C.ST_START)['cont'], L, wp['cont'], 0)),
                           ('Part 2 in 0x15D (KO punch) vs a projectile', (gm(0x15D)['cont'], B, wp['cont'], 0)),
                           ('Little Mac\'s Part 0 in 0x15B vs a projectile', (e.fighter(0x29, C.ST_PUNCH)['cont'], L,
                                                                             wp['cont'], 0)),
                           ('two projectiles', (wp['cont'], 0, e.weapon()['cont'], 0))):
            check('pair: %s, masks %d: the game\'s (%d)' % (what, masks, masks), e.pair(*(args + (masks,)))[:3],
                  (masks, True, True))


def resolve_checks(e):
    wp = e.weapon()
    fo = e.fighter(0x1, 0)
    for st, oid in ((C.ST_PUNCH, 0), (C.ST_START, 3), (C.ST_PUNCH, 3), (C.ST_PUNCH, 7)):
        g = e.fighter(C.KIND, st)
        what = 'line' if oid == 0 else 'body box %d' % oid
        res, f29, kept, eff, rec = e.resolve(g['am'], wp['am'], oid, 0, C.WEAPON, 17.0, 40.0)
        want_eff = [] if oid == 0 else [('effect', g['em'], C.MARK, rec + 8, C.ZERO_VEC, 0, 0xFFFFFFFF, 0, 0, 2.0)]
        check('resolve: his %s (0x%X, 17) vs a projectile (40): goes on, f29 = 40, %s' %
              (what, st, 'no mark' if oid == 0 else 'the guard mark at the contact, size 2'),
              (res, f29, kept, eff), ('goes on', 40.0, True, want_eff))
        res, f29, kept, eff, rec = e.resolve(g['am'], fo['am'], oid, 2, 0, 17.0, 40.0)
        check('resolve: his %s (0x%X, 17) vs a fighter\'s attack (40): goes on, no mark' % (what, st),
              (res, kept, eff), ('goes on', True, []))
        res, f29, kept, eff, rec = e.resolve(wp['am'], g['am'], 0, oid, 0, 40.0, 17.0)
        check('resolve: a projectile (40) vs his %s (0x%X, 17): loses, no mark' % (what, st),
              (res, f29, kept, eff), ('loses', 17.0, True, []))
        res, f29, kept, eff, rec = e.resolve(fo['am'], g['am'], 0, oid, 0, 40.0, 17.0)
        check('resolve: a fighter\'s attack (40) vs his %s (0x%X, 17): loses' % (what, st), (res, kept), ('loses', True))
    for what, own_st, own_kind, oid in (('his pull (id 1)', C.ST_PUNCH, C.KIND, 1),
                                        ('id 0 in 0x157', C.ST_START, C.KIND, 0),
                                        ('id 8 in 0x15B', C.ST_PUNCH, C.KIND, 8),
                                        ('Little Mac\'s id 0 in 0x15B', C.ST_PUNCH, 0x29, 0)):
        g = e.fighter(own_kind, own_st)
        for od, td, want in ((17.0, 40.0, 'loses'), (40.0, 17.0, 'goes on'), (20.0, 11.0, 'goes on'),
                             (20.0, 11.5, 'loses')):
            res, f29, kept, eff, rec = e.resolve(g['am'], wp['am'], oid, 0, C.WEAPON, od, td)
            check('resolve: %s (%g) vs a projectile (%g): the game\'s (%s)' % (what, od, td, want),
                  (res, f29, kept, eff), (want, td, True, []))
            res, f29, kept, eff, rec = e.resolve(wp['am'], g['am'], 0, oid, 0, od, td)
            check('resolve: a projectile (%g) vs %s (%g): the game\'s (%s)' % (od, what, td, want),
                  (res, kept, eff), (want, True, []))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    patched = sys.argv[1]
    before = sys.argv[2] if len(sys.argv) > 2 else None
    words_checks(patched, before)
    e = Run(patched)
    pair_checks(e)
    resolve_checks(e)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
