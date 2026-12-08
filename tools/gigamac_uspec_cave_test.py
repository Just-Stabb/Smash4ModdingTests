#!/usr/bin/env python3
"""Unicorn test of tools/gigamac_uspec_cave.py (GigaMac v27: Hitbox_KB_Weight / Throw_KB_Weight, slot 38 in 0x162):

  python3 tools/gigamac_uspec_cave_test.py PATCHED.rpx BASE.rpx

BASE: the executable it is built on (Lucario's 87ba777c); PATCHED: BASE + the cave (rpx_patch.py with
gigamac_uspec_cave.py --rpx BASE). Checked, with the game's own code around every hook:
- words: the patched file holds exactly the builder's words, the knockback function around the hook is the game's;
- the command tables (the game's CRC search, both script loaders, the handler fetch): the two commands get 2900 / 2901,
  3 words, their handlers; every command the base knows keeps its index, size and handler;
- the handlers (fighter-like AttackModule: 10 slots, 8 absolute-attack entries): WT entries {object, W, its damage,
  angle, KBG, FKB, BKB}; ID -1 (the used slots only), bad IDs / Kinds, no AttackModule, not executing (stepped over),
  W 0 clears, variables (get_float / get_int, NEG -> 0: clears), full table (the oldest replaced);
- the knockback function (0x02C21760 - 0x02C21918, its result in f31) against the base with the same victim: no entry
  = the game's bit for bit; Hitbox_KB_Weight(ID, 100): a light (weight factor 1.3) and a heavy (0.8) victim get the
  base's knockback at factor 1.0, equal to each other; W 60 = the base at 200 / 160; set knockback (FKB) too; the
  throw's data (Throw_KB_Weight) and a copy of it with the same words; a stale entry (the slot's numbers changed),
  another hitbox's data, an element the game doesn't weigh (bury 0xB), +0x63 set: the game's;
- slot 38 (the guard cave's capture): kind 0x49 in 0x162 accepted as in 0x160 (flag 0x21000011, ThrowN); 0x163,
  0x15E, Little Mac in 0x162: refused (the stub's 1), 0x160 still accepted.
Exit 1 on a failure.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_uspec_cave as U  # noqa: E402
import kind_expand as K  # noqa: E402
import acmd_ext_test  # noqa: E402
from acmd_ext_test import check, r32, w32, run, RET, CRC_TABLE, COUNT, SIZES, HANDLERS, BUF  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,  # noqa: E402
                               UC_PPC_REG_7, UC_PPC_REG_12, UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_30,
                               UC_PPC_REG_FPR0)

REG = lambda n: UC_PPC_REG_0 + n          # noqa: E731
FPR = lambda n: UC_PPC_REG_FPR0 + n       # noqa: E731
ACC, AM, SLOTS, STATE, FLAG, PARAMS = 0x10370000, 0x10371000, 0x10372000, 0x10373000, 0x10374000, 0x10375000
HI, ABS, STUBS, VALS = 0x10376000, 0x10377000, 0x10379000, 0x10379800
WM, WM_VT, COMMON, DM, VICT, VICT_VT = 0x1037A000, 0x1037A100, 0x1037A200, 0x1037A400, 0x1037A600, 0x1037A700
COMMON_PTR = 0x102FDC70
NSLOT = 10


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def d2bits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bits2d(b):
    return struct.unpack('>d', struct.pack('>Q', b))[0]


def stub_float(mu, at, val_at):
    hi = (val_at + 0x8000) >> 16
    for i, w in enumerate((0x3D800000 | hi, 0xC02C0000 | (val_at & 0xFFFF), 0x4E800020)):
        w32(mu, at + 4 * i, w)


def stub_int(mu, at, val_at):
    hi = (val_at + 0x8000) >> 16
    for i, w in enumerate((0x3D800000 | hi, 0x806C0000 | (val_at & 0xFFFF), 0x4E800020)):
        w32(mu, at + 4 * i, w)


def main():
    exe, base = sys.argv[1], sys.argv[2]
    img, bimg = K.Image(exe), K.Image(base)
    words, L, s = U.build(bimg.w)
    import got_hit_cave as G
    gw = {}
    if G.present(img.w):                # got_hit over it (re-points the chain words: its builder's words there)
        gw, _GL, _gs = G.build(lambda x: words[x] if x in words else bimg.w(x))
        check('got_hit over it: its builder\'s words', [hex(a) for a, w in sorted(gw.items()) if img.w(a) != w], [])
    check('the patched file holds the builder\'s words', [hex(a) for a, w in sorted(words.items())
                                                          if img.w(a) != w and a not in gw], [])
    check('... and around the knockback hook the game\'s words', [hex(a) for a in range(0x02C21700, 0x02C21940, 4)
                                                                  if a != U.KB_HOOK and img.w(a) != bimg.w(a)], [])
    check('WT past the code, inside the region', (L['wt_hands'] + 8 <= U.WT_AT, U.WT_AT + U.WT_N * U.WT_ENTRY),
          (True, U.LIMIT))
    check('present() on the patched exe / the base', (U.present(img.w), U.present(bimg.w)), (True, False))
    try:
        U.build(img.w)
        check('building over itself refused', False, True)
    except AssertionError:
        check('building over itself refused', True, True)
    om, pm = machine(base), machine(exe)

    # ---- command tables
    pairs = [(r32(om, CRC_TABLE + 8 * i), r32(om, CRC_TABLE + 8 * i + 4)) for i in range(COUNT)]
    new = {U.crc(n): U.W_INDEX + k for k, n in enumerate(U.NAMES)}
    check('CRCs 0x1D8F8EED / 0x209B836A, not game commands', (sorted(new), [c for c in new if c in dict(pairs)]),
          ([0x1D8F8EED, 0x209B836A], []))

    def lookup(mu, c):
        run(mu, 0x02BEE154, RET, {UC_PPC_REG_3: c})
        return mu.reg_read(UC_PPC_REG_3)

    def size_of(mu, c):
        mu.mem_write(BUF, b'\0' * 0x40)
        w32(mu, BUF, c)
        run(mu, 0x02BEE2B4, 0x02BEE2D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_29: 0, UC_PPC_REG_30: 1, UC_PPC_REG_4: SIZES})
        return mu.reg_read(UC_PPC_REG_29)

    def size2_of(mu, c):
        mu.mem_write(BUF, b'\0' * 0x40)
        w32(mu, BUF, c)
        run(mu, 0x02BEE3B4, 0x02BEE3D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_4: 0, UC_PPC_REG_29: 1, UC_PPC_REG_30: SIZES})
        return mu.reg_read(UC_PPC_REG_4)

    def fetch(mu, i):
        run(mu, 0x02BEE84C, 0x02BEE854, {UC_PPC_REG_7: i, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
        return mu.reg_read(UC_PPC_REG_0)
    check('Hitbox_KB_Weight, Throw_KB_Weight -> 2900, 2901', [lookup(pm, c) for c in new], list(new.values()))
    check('... unknown to the base', [lookup(om, c) for c in new], [0xFFFFFFFF] * 2)
    check('unknown CRC -> -1', lookup(pm, 0x12345678), 0xFFFFFFFF)
    check('sizes: 3 words in both loaders', [(size_of(pm, c), size2_of(pm, c)) for c in new], [(3, 3)] * 2)
    check('handlers h_hkw / h_tkw', [fetch(pm, i) for i in new.values()], [L['h_hkw'], L['h_tkw']])
    labels = json.load(open(os.path.join(HERE, 'Sm4shCommand', 'param_labels.json')))
    known = sorted(int(k, 16) for k in labels if int(k, 16) not in new)
    known_idx = {c: lookup(om, c) for c in known}
    known_idx = {c: i for c, i in known_idx.items() if i != 0xFFFFFFFF}
    check('every command the base knows (%d CRCs) keeps its index' % len(known_idx),
          [hex(c) for c, i in known_idx.items() if lookup(pm, c) != i], [])
    news = sorted(c for c, i in known_idx.items() if i >= COUNT)
    check('... the earlier caves\' commands (%d: Lucario\'s too) keep their sizes and handlers' % len(news),
          [hex(c) for c in news if (size_of(pm, c), size2_of(pm, c), fetch(pm, known_idx[c])) !=
           (size_of(om, c), size2_of(om, c), fetch(om, known_idx[c]))], [])
    check('... every vanilla command its size', [hex(c) for c, _i in pairs[::5] if size_of(pm, c) != size_of(om, c)], [])
    check('vanilla handlers unchanged', [i for _, i in pairs[::7] if fetch(pm, i) != r32(om, HANDLERS + 4 * i)], [])

    # ---- a fighter: 10 hitbox slots (8, 9 never used), 8 absolute-attack (throw) entries
    for mu in (pm, om):
        w32(mu, ACC + 0x50, AM)
        w32(mu, AM + 0x3C, NSLOT)
        w32(mu, AM + 0x40, SLOTS)
        w32(mu, AM + 0x48, ABS)
        w32(mu, ACC + 0x28, WM)
        w32(mu, WM, WM_VT)
        stub_float(mu, STUBS, VALS)
        stub_int(mu, STUBS + 0x10, VALS + 4)
        w32(mu, WM_VT + 0x44, STUBS)
        w32(mu, WM_VT + 0x84, STUBS + 0x10)
    slot = lambda i: SLOTS + 0x84 * i              # noqa: E731
    absent = lambda k: ABS + 0x98 * k              # noqa: E731

    def put(mu, at, size, angle=45, kbg=100, fkb=0, bkb=40, dmg=10.0, elem=0):
        mu.mem_write(at, b'\0' * size)
        mu.mem_write(at + 0x18, struct.pack('>ff', dmg, 3.0))
        mu.mem_write(at + 0x20, struct.pack('>4i', angle, kbg, fkb, bkb))
        mu.mem_write(at + 0x43, bytes([elem]))
    for mu in (pm, om):
        for i in range(NSLOT):
            if i < 8:
                put(mu, slot(i), 0x84, angle=40 + i)
            else:
                mu.mem_write(slot(i), b'\0' * 0x84)
        for k in range(8):
            put(mu, absent(k), 0x98, angle=45, kbg=110, bkb=45, dmg=8.0 + k)
    wt = lambda n: (r32(pm, U.WT_AT + U.WT_ENTRY * n), round(struct.unpack('>f', pm.mem_read(U.WT_AT + U.WT_ENTRY * n + 4, 4))[0], 3))  # noqa: E501,E731
    live = lambda: sorted((o, w) for o, w in (wt(n) for n in range(U.WT_N)) if o)  # noqa: E731

    def cmd(name, ident, weight, execute=1):
        w32(pm, STATE + 4, 0x1000)
        w32(pm, STATE + 8, 0xFFFFFFFF)
        pm.mem_write(FLAG + 8, bytes([execute]))
        wb = weight if isinstance(weight, int) else fbits(weight)
        pm.mem_write(PARAMS, struct.pack('>iI', ident, wb))
        for r in range(14, 32):
            pm.reg_write(REG(r), 0x1000 + r)
        run(pm, L['h_hkw' if name == 'h' else 'h_tkw'], RET, {UC_PPC_REG_3: ACC, UC_PPC_REG_5: STATE,
                                                              UC_PPC_REG_6: FLAG, UC_PPC_REG_7: PARAMS})
        kept = [r for r in range(14, 32) if r != 1 and pm.reg_read(REG(r)) != 0x1000 + r]
        return pm.reg_read(UC_PPC_REG_3), r32(pm, STATE + 4) - 0x1000, kept, bytes(pm.mem_read(PARAMS, 8))

    r = cmd('h', 2, 100.0)
    check('Hitbox_KB_Weight(2, 100): returns 2, steps 3 words, callee-saved kept, its words untouched',
          r, (2, 12, [], struct.pack('>iI', 2, fbits(100.0))))
    e0 = bytes(pm.mem_read(U.WT_AT, U.WT_ENTRY))
    check('... WT[0] = {slot 2, 100, damage 10, angle 42, KBG 100, FKB 0, BKB 40, 0}', e0,
          struct.pack('>IfIiiii', slot(2), 100.0, fbits(10.0), 42, 100, 0, 40) + b'\0' * 4)
    check('... the hitbox itself untouched', bytes(pm.mem_read(slot(2), 0x84)), bytes(om.mem_read(slot(2), 0x84)))
    cmd('h', 2, 80.0)
    check('again with 80: the same entry, W 80', live(), [(slot(2), 80.0)])
    cmd('h', 2, 0.0)
    check('Weight 0: cleared', live(), [])
    cmd('h', 3, 100.0, execute=0)
    check('not executing: nothing (stepped)', live(), [])
    for bad in (10, 64, -2):
        cmd('h', bad, 100.0)
    check('ID 10 / 64 / -2: nothing', live(), [])
    cmd('h', -1, 100.0)
    check('ID -1: the 8 used slots (8, 9 never used left out)', live(), [(slot(i), 100.0) for i in range(8)])
    cmd('h', -1, -5.0)
    check('ID -1, Weight -5: all cleared', live(), [])
    cmd('t', 0, 100.0)
    check('Throw_KB_Weight(0, 100): the absolute-attack entry 0', live(), [(absent(0), 100.0)])
    cmd('t', 8, 100.0)
    cmd('t', -1, 100.0)
    check('Kind 8 / -1: nothing', live(), [(absent(0), 100.0)])
    cmd('t', 0, 0.0)
    pm.mem_write(VALS, struct.pack('>fi', 100.0, 60))
    cmd('h', 1, 0x0F000003)
    cmd('h', 4, 0x1F000381)
    check('variables: a float VAR (100.0), a New_Var int (60)', live(), [(slot(1), 100.0), (slot(4), 60.0)])
    cmd('h', 1, 0x0F000003 | 0x00400000)
    check('|NEG (-100 -> 0): clears', live(), [(slot(4), 60.0)])
    cmd('h', 4, 0.0)
    w32(pm, ACC + 0x50, 0)
    cmd('h', 0, 100.0)
    check('no AttackModule: nothing (no crash)', live(), [])
    w32(pm, ACC + 0x50, AM)
    # full: 32 entries in use, a 33rd replaces the oldest (wt_next)
    for n in range(U.WT_N):
        w32(pm, U.WT_AT + U.WT_ENTRY * n, 0x10390000 + 0x100 * n)
        w32(pm, U.WT_AT + U.WT_ENTRY * n + 4, fbits(50.0))
    nxt = r32(pm, L['wt_dbg'] + 0xC)
    cmd('h', 5, 100.0)
    check('full: the oldest (wt_next %d) replaced, wt_next advanced' % nxt,
          (wt(nxt), r32(pm, L['wt_dbg'] + 0xC)), ((slot(5), 100.0), (nxt + 1) % U.WT_N))
    pm.mem_write(U.WT_AT, b'\0' * U.WT_N * U.WT_ENTRY)

    # ---- the knockback function
    for mu in (pm, om):
        w32(mu, DM + 0x68, VICT)
        w32(mu, DM + 4, 0x1234)
        w32(mu, VICT, VICT_VT)
        for k, off in enumerate((0x11C, 0x114, 0x104)):
            stub_float(mu, STUBS + 0x20 + 0x10 * k, VALS + 0x10 + 4 * k)
            w32(mu, VICT_VT + off, STUBS + 0x20 + 0x10 * k)
        hi = (VALS + 0x1C + 0x8000) >> 16
        for i, w in enumerate((0x3D800000 | hi, 0xC00C0000 | ((VALS + 0x1C) & 0xFFFF), 0xEC200072, 0x4E800020)):
            w32(mu, STUBS + 0x60 + 4 * i, w)
        w32(mu, VICT_VT + 0x12C, STUBS + 0x60)
        w32(mu, COMMON_PTR, COMMON)
        mu.mem_write(COMMON, struct.pack('>9f', 0, 0, 1.0, 18.0, 1.4, 0.01, 18.0, 0.01, 2500.0))

    def knockback(mu, data_at, dmg=10.0, weight=1.0, rage=1.0):
        """data_at: the data the hit passes (r4 -> r29): a slot itself, or a copy at HI"""
        mu.mem_write(VALS + 0x10, struct.pack('>4f', weight, 1.0, 0.0, 1.0))
        mu.mem_write(DM + 0xD8, struct.pack('>4f', 1.0, 1.0, 1.0, 1.0))
        for n, v in ((1, dmg), (2, dmg), (3, rage), (4, 1.0)):
            mu.reg_write(FPR(n), d2bits(v))
        mu.reg_write(FPR(31), d2bits(-7.0))
        run(mu, 0x02C21760, 0x02C21918, {UC_PPC_REG_3: DM, UC_PPC_REG_4: data_at, UC_PPC_REG_5: 0x5555,
                                         UC_PPC_REG_6: 0x6666})
        return bits2d(mu.reg_read(FPR(31)))

    for wf in (1.3, 1.0, 0.8):
        check('no entry, weight factor %.1f: the game\'s, bit for bit' % wf,
              knockback(pm, slot(3), weight=wf), knockback(om, slot(3), weight=wf))
    g10 = knockback(om, slot(3), weight=1.0)
    check('sanity: lighter = more knockback in the game', knockback(om, slot(3), weight=1.3) > g10 >
          knockback(om, slot(3), weight=0.8), True)
    hits0 = r32(pm, L['wt_dbg'] + 4)
    cmd('h', 3, 100.0)
    for dmg in (10.0, 60.0):
        g = knockback(om, slot(3), weight=1.0, dmg=dmg)
        got = [knockback(pm, slot(3), weight=wf, dmg=dmg) for wf in (1.3, 0.8, 1.0)]
        check('Hitbox_KB_Weight(3, 100), %d%%: light (1.3), heavy (0.8), 100 (1.0) all the game\'s at 1.0 (%.3f)'
              % (dmg, g), got, [g, g, g])
    check('... with rage 1.15 too', knockback(pm, slot(3), weight=0.8, rage=1.15),
          knockback(om, slot(3), weight=1.0, rage=1.15))
    check('... the hits counted (wt_dbg +4)', r32(pm, L['wt_dbg'] + 4) - hits0, 7)
    check('another hitbox (slot 4, no entry): its own weight', knockback(pm, slot(4), weight=1.3),
          knockback(om, slot(4), weight=1.3))
    cmd('h', 3, 60.0)
    check('Weight 60: the game\'s at 200 / 160', knockback(pm, slot(3), weight=0.8),
          knockback(om, slot(3), weight=struct.unpack('>f', struct.pack('>f', 200.0 / 160.0))[0]))
    cmd('h', 3, 100.0)
    pm.mem_write(HI, bytes(pm.mem_read(slot(3), 0x84)))
    check('a copy of the hitbox with the same words (add_damage\'s): weighed as 100',
          knockback(pm, HI, weight=1.3), g10)
    pm.mem_write(HI + 0x2C, struct.pack('>i', 41))
    check('a copy with another BKB: its own weight', knockback(pm, HI, weight=1.3),
          knockback_copy(om, pm, HI, 1.3, knockback))
    for elem, what in ((0xB, 'bury (element 0xB: not weighed by the game)'), ):
        pm.mem_write(slot(3) + 0x43, bytes([elem]))
        om.mem_write(slot(3) + 0x43, bytes([elem]))
        check('%s: the game\'s (1.0 for everyone)' % what, knockback(pm, slot(3), weight=1.3),
              knockback(om, slot(3), weight=1.3))
        pm.mem_write(slot(3) + 0x43, b'\0')
        om.mem_write(slot(3) + 0x43, b'\0')
    for mu in (pm, om):
        mu.mem_write(slot(3) + 0x63, b'\1')
    check('+0x63 set: the game\'s', knockback(pm, slot(3), weight=1.3), knockback(om, slot(3), weight=1.3))
    for mu in (pm, om):
        mu.mem_write(slot(3) + 0x63, b'\0')
    # stale: a new hitbox in slot 3 with other numbers
    for mu in (pm, om):
        put(mu, slot(3), 0x84, angle=80, bkb=60)
    check('stale (slot 3 now holds another hitbox: BKB 60, angle 80): its own weight',
          knockback(pm, slot(3), weight=1.3), knockback(om, slot(3), weight=1.3))
    for mu in (pm, om):
        put(mu, slot(3), 0x84, angle=43)
    check('the same numbers back (the same move again): weighed again', knockback(pm, slot(3), weight=1.3), g10)
    cmd('h', 3, 0.0)
    check('cleared: its own weight', knockback(pm, slot(3), weight=1.3), knockback(om, slot(3), weight=1.3))
    # set knockback (FKB)
    for mu in (pm, om):
        put(mu, slot(6), 0x84, fkb=80, kbg=50, bkb=20)
    cmd('h', 6, 100.0)
    gf = knockback(om, slot(6), weight=1.0)
    check('set knockback (FKB 80): light / heavy = the game\'s at 1.0 (%.3f)' % gf,
          [knockback(pm, slot(6), weight=w) for w in (1.3, 0.8)], [gf, gf])
    # the throw: Throw_KB_Weight(0, 100); the throw passes a copy of the entry
    cmd('t', 0, 100.0)
    pm.mem_write(HI, bytes(pm.mem_read(absent(0), 0x98)))
    om.mem_write(HI, bytes(om.mem_read(absent(0), 0x98)))
    gt = knockback(om, HI, weight=1.0, dmg=8.0)
    check('Throw_KB_Weight(0, 100): the thrown light / heavy fighter = the game\'s at 1.0 (%.3f)' % gt,
          [knockback(pm, HI, weight=w, dmg=8.0) for w in (1.3, 0.8)], [gt, gt])
    check('... the entry itself too', knockback(pm, absent(0), weight=0.8, dmg=8.0), gt)
    check('... the second data (Kind 1, other damage): its own weight', knockback(pm, absent(1), weight=0.8, dmg=9.0),
          knockback(om, absent(1), weight=0.8, dmg=9.0))
    for mu in (pm, om):
        put(mu, absent(0), 0x98, angle=361, kbg=100, bkb=60, dmg=3.0)
    check('a new Throw_Specifier in Kind 0 (other numbers): its own weight', knockback(pm, absent(0), weight=0.8),
          knockback(om, absent(0), weight=0.8))

    # v27's moves with their own numbers (tools/gigamac_up_special.py: the user's game.bin's jab, the side special's
    # throw; the up special's launch): a light (weight 70: 200 / 170) and a heavy (135: 200 / 235) fighter get the same
    # knockback, the game's for weight 100
    lw, hw = [struct.unpack('>f', struct.pack('>f', 200.0 / (w + 100.0)))[0] for w in (70.0, 135.0)]
    for what, at, size, kw, name in (
            ('the jab (Jab 3: 9 %, 70 degrees, KBG 70, BKB 65)', slot(7), 0x84, dict(angle=70, kbg=70, bkb=65, dmg=9.0),
             'h'),
            ('the up special\'s launch (9 %, 45 degrees, KBG 40, BKB 72)', slot(7), 0x84,
             dict(angle=45, kbg=40, bkb=72, dmg=9.0), 'h'),
            ('the side special\'s throw (20 %, 280 degrees, KBG 95, BKB 50)', absent(2), 0x98,
             dict(angle=280, kbg=95, bkb=50, dmg=20.0), 't')):
        for mu in (pm, om):
            put(mu, at, size, **kw)
        cmd(name, 7 if name == 'h' else 2, 100.0)
        if name == 't':
            pm.mem_write(HI, bytes(pm.mem_read(at, size)))
            om.mem_write(HI, bytes(om.mem_read(at, size)))
            at = HI
        for pct in (10.0, 60.0, 150.0):
            g = knockback(om, at, weight=1.0, dmg=pct)
            got = [knockback(pm, at, weight=w, dmg=pct) for w in (lw, hw)]
            check('v27 %s at %d%%: light (70) and heavy (135) the same, the game\'s at 100 (%.2f; unweighed: light %.2f, '
                  'heavy %.2f)' % (what, pct, g, knockback(om, at, weight=lw, dmg=pct),
                                   knockback(om, at, weight=hw, dmg=pct)), got, [g, g])
        cmd(name, 7 if name == 'h' else 2, 0.0)

    # ---- slot 38 in 0x162 (the guard cave's capture)
    import gigamac_guard_cave_test as GT
    e = GT.Run(exe)
    G = GT.C
    for status, ok in ((U.UH_STATUS, True), (G.STATUS, True), (0x163, False), (G.LEAP, False), (0x15F, False)):
        fk = e.fighter(G.KIND, status=status)
        ev = GT.event(e)
        before = bytes(e.mu.mem_read(ev, 0x40))
        r, kept, sp = e.run(G.SLOT38_HOOK, 0, fk['f'], ev)
        if ok:
            check('slot 38, 0x49 in 0x%X, event 8, TargetStatus 0x3F: accepted, ThrowN, flag 0x21000011' % status,
                  (r, bytes(e.mu.mem_read(ev + 0x18, 1))[0], e.w(ev + 0x1C), e.flagw(fk), kept, sp),
                  (0, 1, 0x1A, (0x0002C00F, 0x12345678), True, 0))
        else:
            check('slot 38, 0x49 in 0x%X: refused (the stub\'s 1), untouched' % status,
                  (r, bytes(e.mu.mem_read(ev, 0x40)) == before, e.flagw(fk), kept, sp),
                  (1, True, (0x0000C00F, 0x12345678), True, 0))
    for kind in (0x29, 0x3C):
        fk = e.fighter(kind, status=U.UH_STATUS)
        ev = GT.event(e)
        r, kept, sp = e.run(G.SLOT38_HOOK, 0, fk['f'], ev)
        check('slot 38, kind 0x%X in 0x162: refused' % kind, (r, e.flagw(fk)), (1, (0x0000C00F, 0x12345678)))
    fk = e.fighter(G.KIND, status=U.UH_STATUS)
    ev = GT.event(e, 4, 0x3F)
    r, kept, sp = e.run(G.SLOT38_HOOK, 0, fk['f'], ev)
    check('slot 38, 0x162, event 4: refused', (r, e.flagw(fk)), (1, (0x0000C00F, 0x12345678)))
    print('%d failed' % (acmd_ext_test.fails + len(GT.FAILS)))
    sys.exit(1 if acmd_ext_test.fails or GT.FAILS else 0)


def knockback_copy(om, pm, at, wf, knockback):
    """the base's knockback for the copy at `at` in pm (written to the base's HI)"""
    om.mem_write(HI, bytes(pm.mem_read(at, 0x84)))
    return knockback(om, HI, weight=wf)


if __name__ == '__main__':
    main()
