#!/usr/bin/env python3
"""Unicorn test of tools/got_hit_cave.py (Got_Hit_Check / Got_Hit_Get / Got_Hit_Reset) in the patched executable:

  python3 tools/got_hit_cave_test.py PATCHED.rpx BASE.rpx

BASE: the executable it is built on (GigaMac v27, 7ff4603c); PATCHED: BASE + the cave. Every hook runs inside the game's
own code, on fighters laid out as the game's (the fighter table's entries of 0x76B0 = the fighter objects: +0 id, +0xC /
+0x28 the accessor = fighter + 0x230, +0x7494 = accessor +0x7264 the StatusModule, its +0x9C the fighter):
- words: the patched file holds exactly the builder's words over BASE, every hooked word is the game's / the chain's b
  in BASE, the trampolines and the region were free, present(), building over itself refused;
- the command tables (the game's CRC search 0x02BEE154, both script loaders, the handler fetch): 3000 - 3002, 5 / 5 / 2
  words, the handlers; every command BASE knows keeps its index (its own new ones their sizes and handlers);
- a normal hit (DamageModule vt +0x94 0x02C22EF0 run whole: the game's armour check 0x02C24C88, the owner's decision a
  stub answering "react unless armoured"): HURT + FLINCH, its decision (r3) kept; an armoured one (the armour container's
  status armour): HURT + ARMOR, r3 1;
- a shield hit (the shield-hit event 0x02E35794 from 0x02E357D0, after its paired-single saves, to 0x02E35808): SHIELD in
  0x1B - 0x1E, COUNTER in Wait, the replaced lwz r0, 8(r29) and r25 kept; a fighter object whose accessor does not hold its
  StatusModule: nothing;
- an invincible hit (the hurt record's handler 2 0x02C4235C to 0x02C423D0, its two vt calls stubs): INVINCIBLE only when
  the attacker's vt +0xA4 is 0 and the part's vt +0x104 is 1; mulli r11 replayed, r27 kept;
- the pair pass (0x02C0F8EC - 0x02C0F900 / 0x02C0FBD0: gigamac_nspec's far call to its pair, the game's mask test
  0x02D42C44, PASS_HOOK; the shape tests stubbed): intangible contact (an attack node meeting a normal / invincible part,
  w1 state 3) with an intangible part (w0 4): INTANGIBLE for the hurt container's HitModule's object, the pass skipped as
  before; no overlap, another field not meeting, a shield container, a HitAllStates attack (7: the game's meeting), a
  normal part (the game's meeting): nothing; the node words untouched, the non-volatile registers and stack kept;
- sources and who: a fighter's hitbox (slot), a projectile (its owner's slot through the owner module), a reflected one
  (REFLECTED, the reflector's slot), an item with no owner (OTHER, slot 0), a projectile whose owner is gone;
- When 0 / 1: the motion step (FRAME_HOOK 0x02C5F430 -> gh_frame, acmd_ext's chained code stubbed) empties FRESH only;
  a status change (0x02E88D00 -> gh_chg -> var_reset's vr_chg, real) makes SINCE = FRESH (a hit of the frame stays,
  older ones go), none for the same kind; GRABBED on CapturePull / a command grab's first status, not on their
  follow-ups;
- the commands: Kinds (0 = 0xCF, the what / source bits), From (0, slots, 14, targets 1 / 12 / 13, nobody: False), every
  Target (0, 1 nearest, 2 last hit, 3-10, 11 last attacker through the MSC WorkModule wrapper stub, 12 this attack's hit,
  13 owner: an article's fighter / a fighter itself), Got_Hit_Get's two variables (WorkModule set_float stub), the
  execute flag, the step, the non-volatile registers; Got_Hit_Reset (SINCE only); the set-up (WM_RESET via its
  trampoline, var_reset's chained code stubbed) freeing the entry with every register and CR kept; a full table.
Stubbed (Python): the object handles 0x02BF2108 / 0x02BEF50C, the WorkModule's get / set_float, the MSC WorkModule
wrapper (Target 11), the owner's reaction decision, handler 2's two vt calls, the shape tests. Exit 1 on a failure.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import got_hit_cave as G  # noqa: E402
import exe_layout as XL  # noqa: E402
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from stage_slot_test import RET  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_CR, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR)  # noqa: E402

FAILS = []
SP0 = STACK + 0xF0000
CRC_TABLE, COUNT, SIZES_T, HANDLERS_T = 0x100FAAB8, 584, 0x100FA198, 0x10350ED8
ACC_VAR, LAST_ATTACKER, WORK_W = 0x0F0002BC, 0x10000065, 0x030B2B28
F2A = 0x230                          # the fighter object -> its accessor
VAR, AVAR = 0x0F000300, 0x0F000301   # VAR_0 / VAR_1


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    return ok


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def dbits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bitsd(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class World(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        self.objs = {}                   # object id -> its BattleObject
        self.floats = {}                 # (WorkModule, ID) -> float bits (get_float)
        self.sets = []                   # set_float calls (accessor's WorkModule, ID, value)
        self.msc_int = 0                 # the MSC WorkModule wrapper's answer (Target 11's LAST_ATTACKER)
        self.decide_calls = []
        self.shape_ans = [0, 0]
        self.shape_calls = []
        self.vt_a4, self.vt_104 = 0, 1
        self.stub(G.HANDLE, self.handle)
        self.stub(G.GONE, lambda e: 0 if e.w(e.r(3)) else 1)
        self.stub(G.SHAPE1, lambda e: (e.shape_calls.append((1, e.r(3), e.r(4))), e.shape_ans[0])[1])
        self.stub(G.SHAPE2, lambda e: (e.shape_calls.append((2, e.r(3), e.r(4))), e.shape_ans[1])[1])
        self.stub(WORK_W, lambda e: e.msc_int)
        mgr = self.alloc(0x40, b'\0')
        self.setw(G.MGR, mgr)
        # the WorkModule class: vt +0x44 get_float, +0x4C set_float (stubs)
        self.wm_vt = self.alloc(0x100, b'\0')
        self.getf, self.setf = self.alloc(8), self.alloc(8)
        self.stub(self.getf, self.get_float)
        self.stub(self.setf, self.set_float)
        self.setw(self.wm_vt + 0x44, self.getf)
        self.setw(self.wm_vt + 0x4C, self.setf)
        # the owner (DamageModule +0x68): vt +0x14C the reaction decision (stub: react unless the armour check said so)
        self.own_vt = self.alloc(0x200, b'\0')
        dec = self.alloc(8)
        self.stub(dec, lambda e: (e.decide_calls.append((e.r(4), e.r(5), e.r(6))), e.r(6))[1])
        self.setw(self.own_vt + 0x14C, dec)
        # handler 2's vt calls: the attacker AttackModule's +0xA4, the HitModule's +0x104
        self.am_vt, self.hm_vt = self.alloc(0x200, b'\0'), self.alloc(0x200, b'\0')
        a4, h104 = self.alloc(8), self.alloc(8)
        self.stub(a4, lambda e: e.vt_a4)
        self.stub(h104, lambda e: e.vt_104)
        self.setw(self.am_vt + 0xA4, a4)
        self.setw(self.hm_vt + 0x104, h104)
        # the fighter table: 4 fighter objects of 0x76B0 (slots 1-4)
        self.ftab = self.alloc(4 * G.FIGHTER_ENTRY, b'\0')
        t = self.alloc(0x20, b'\0')
        p = self.alloc(0x10, b'\0')
        self.setw(G.FIGHTERS, p)
        self.setw(p, t)
        self.setw(t, self.ftab)
        self.setw(t + 8, 4)
        self.f = [None] + [self.fighter(k) for k in range(1, 5)]

    # ---- stubs
    def handle(self, e):
        e.setw(e.r(4), e.objs.get(e.r(5), 0))

    def get_float(self, e):
        v = e.floats.get((e.r(3), e.r(4)), 0)
        e.mu.reg_write(UC_PPC_REG_FPR1, dbits(struct.unpack('>f', struct.pack('>I', v))[0]))

    def set_float(self, e):
        e.sets.append((e.r(3), e.r(4), round(bitsd(e.mu.reg_read(UC_PPC_REG_FPR1)), 3)))

    # ---- objects
    def fighter(self, slot):
        F = self.ftab + (slot - 1) * G.FIGHTER_ENTRY
        acc = F + F2A
        fid = slot * 0x10 + 1                  # category 0
        self.setw(F, fid)
        self.setw(F + 4, 0x10 + slot)          # kind
        self.setw(F + 0xC, acc)
        self.mu.mem_write(F + 0x1E, b'\x04')
        self.setw(F + G.F_ACC, acc)
        sm = self.alloc(0x100, b'\0')
        self.setw(F + G.F_STATUS, sm)          # = acc + 0x7264
        self.setw(acc + 0x20, sm)
        self.setw(sm + 0x9C, F)
        wm = self.alloc(0x40, b'\0')
        self.setw(wm, self.wm_vt)
        self.setw(acc + 0x28, wm)
        dm = self.alloc(0x100, b'\0')          # DamageModule: +4 accessor, +0x10 the armour container, +0x68 owner
        self.setw(dm + 4, acc)
        self.mu.mem_write(dm + 0x14, struct.pack('>i12xi12x', -1, -1))
        own = self.alloc(0x10, b'\0')
        self.setw(own, self.own_vt)
        self.setw(dm + 0x68, own)
        self.setw(F + 0x74C0, dm)
        hm = self.alloc(0x40, b'\0')           # HitModule: +4 accessor, +8 its hurt container
        self.setw(hm, self.hm_vt)
        self.setw(hm + 4, acc)
        self.setw(hm + 8 + 0x14, 1)
        self.setw(hm + 8 + 0x18, fid)
        self.mu.mem_write(hm + 8 + 0x1C, bytes([0, 0xA5, 0x5A, 0xC3]))
        am = self.alloc(0x200, b'\0')          # AttackModule: +4 accessor, +8 its attack container
        self.setw(am, self.am_vt)
        self.setw(am + 4, acc)
        self.setw(am + 8 + 0xC, self.alloc(20 * 0x174, b'\0'))
        self.setw(am + 8 + 0x18, fid)
        self.mu.mem_write(am + 8 + 0x1C, bytes([0, 0xA5, 0x5A, 0xC3]))
        self.setw(acc + 0x50, am)
        self.objs[fid] = F
        return dict(F=F, acc=acc, id=fid, sm=sm, wm=wm, dm=dm, hm=hm, am=am, slot=slot)

    def article(self, oid, owner_id=None, link_id=None, reflected=False):
        """a weapon / item: its BattleObject (+0 id, +0xC accessor, +0x1E live), owner module +0x34, LinkModule link 0"""
        bo = self.alloc(0x40, b'\0')
        acc = self.alloc(0x100, b'\0')
        self.setw(bo, oid)
        self.setw(bo + 0xC, acc)
        self.mu.mem_write(bo + 0x1E, b'\x04')
        own = self.alloc(0x40, b'\0')
        self.setw(own + 0x34, 0x50000000 if owner_id is None else owner_id)
        self.setw(acc + 0x6C, own)
        lm, lvt = self.alloc(0x10, b'\0'), self.alloc(0x100, b'\0')
        has, lid = self.alloc(8), self.alloc(8)
        self.stub(has, lambda e: 0 if link_id is None else 1)
        self.stub(lid, lambda e: 0x50000000 if link_id is None else link_id)
        self.setw(lvt + 0x5C, has)
        self.setw(lvt + 0x6C, lid)
        self.setw(lm, lvt)
        self.setw(acc + 0x68, lm)
        rm = self.alloc(0x40, b'\0')
        self.setw(rm, G.REFLECT_VT)
        self.setw(rm + 0x1C, 1 if reflected else 0)
        self.setw(acc + 0x7C, rm)
        wm = self.alloc(0x40, b'\0')
        self.setw(wm, self.wm_vt)
        self.setw(acc + 0x28, wm)
        am = self.alloc(0x200, b'\0')
        self.setw(am, self.am_vt)
        self.setw(am + 4, acc)
        self.setw(am + 8 + 0xC, self.alloc(4 * 0x174, b'\0'))
        self.setw(am + 8 + 0x18, oid)
        self.mu.mem_write(am + 8 + 0x1C, bytes([oid >> 28, 0xA5, 0x5A, 0xC3]))
        self.objs[oid] = bo
        return dict(bo=bo, acc=acc, id=oid, wm=wm, am=am)

    # ---- running the game's code
    def prime(self):
        for i in range(14, 32):
            self.mu.reg_write(REGS[i], 0x5A5A0000 + i)
        self.mu.reg_write(UC_PPC_REG_1, SP0)
        self.mu.reg_write(UC_PPC_REG_LR, RET)

    def kept(self, skip=()):
        return all(self.r(i) == 0x5A5A0000 + i for i in range(14, 32) if i not in skip) and \
            self.mu.reg_read(UC_PPC_REG_1) == SP0

    def go(self, start, until, regs, stops=()):
        self.prime()
        for i, v in regs.items():
            self.mu.reg_write(REGS[i], v & 0xFFFFFFFF)
        hooks = []
        self.stopped = None
        for s in stops:
            def cb(mu, a, size, ud, s=s):
                self.stopped = s
                mu.emu_stop()
            hooks.append(self.mu.hook_add(UC_HOOK_CODE, cb, None, s, s))
        self.mu.emu_start(start, until, count=400000)
        for h in hooks:
            self.mu.hook_del(h)
        return self.stopped or self.pc()

    def pc(self):
        from unicorn.ppc_const import UC_PPC_REG_PC
        return self.mu.reg_read(UC_PPC_REG_PC)

    # ---- the table
    def entry(self, acc):
        for n in range(G.N):
            e = G.TABLE_AT + n * G.ENTRY
            if self.w(e) == acc:
                return e
        return None

    def bytes_of(self, acc, fresh=False):
        e = self.entry(acc)
        if e is None:
            return None
        blk = bytes(self.mu.mem_read(e + (G.FRESH if fresh else G.SINCE), 36))
        return {(s, k): blk[9 * s + k] for s in range(4) for k in range(9) if blk[9 * s + k]}


SRC = {0: 'FIGHTER', 1: 'PROJECTILE', 2: 'REFLECTED', 3: 'OTHER'}


def named(d):
    """{(source, slot): bits} -> sorted [(SOURCE, slot, 'HURT+FLINCH')]"""
    if d is None:
        return None
    return sorted((SRC[s], k, '+'.join(n for n, b in G.KINDS if v & b)) for (s, k), v in d.items())


def main():
    exe, base = sys.argv[1], sys.argv[2]
    img, bimg = K.Image(exe), K.Image(base)
    words, L, s = G.build(bimg.w)
    import motion_trail_cave as MT     # a later cave chained in front (motion_trail v1): its words, and only those
    later = {}
    if MT.present(img.w):
        mlo, mhi = XL.span('motion_trail')
        for a in (s['lk_none'], s['s1'], s['s2'], s['f'], G.WM_RESET):
            w = img.w(a)
            if w >> 26 == 18 and (mlo <= LT.bdecode(a, w) < mhi or LT.bdecode(a, w) == MT.MT_TRAMP):
                later[a] = w
    check('the patched file holds the builder\'s words over BASE%s' % (
          ' (motion_trail chained in front at %s)' % ' '.join('0x%08X' % a for a in sorted(later)) if later else ''),
          [hex(a) for a, w in sorted(words.items()) if img.w(a) != w and a not in later], [])
    check('BASE: the hooked words the game\'s (damage, invincible, shield, pass beq)',
          [hex(bimg.w(a)) for a in sorted(G.ORIGINAL)], [hex(G.ORIGINAL[a]) for a in sorted(G.ORIGINAL)])
    check('BASE: status / frame / set-up words a cave\'s b (var_reset vr_chg, acmd_ext apc_fhook, var_reset vr_wmreset)',
          [bimg.w(a) >> 26 for a in sorted(G.CHAINED)], [18, 18, 18])
    check('the patched chain: each hook\'s stub ends in the b BASE had',
          [s['next_%08X' % a] for a in sorted(G.CHAINED)],
          [LT.bdecode(a, bimg.w(a)) for a in sorted(G.CHAINED)])
    check('BASE: the trampolines free; the pair site gigamac_nspec\'s far call (its pair)',
          (bimg.w(G.PASS_TRAMP), bimg.w(G.WMR_TRAMP), s['pair_fn'] is not None), (0, 0, True))
    check('the table past the code, inside the region', (L['gh_hands'] + 4 * len(G.NAMES) <= G.TABLE_AT,
                                                        G.TABLE_AT + G.N * G.ENTRY), (True, G.LIMIT))
    check('present() patched / BASE', (G.present(img.w), G.present(bimg.w)), (True, False))
    try:
        G.build(img.w)
        check('building over itself refused', False, True)
    except AssertionError:
        check('building over itself refused', True, True)
    check('relocations: none on a hooked word',
          [hex(a) for a in list(G.ORIGINAL) + list(G.CHAINED) if a in bimg.relocs() or a + 2 in bimg.relocs()], [])

    e = World(exe)
    om = World(base)
    mu = e.mu

    # ---- command tables (the game's code)
    def run(m, start, stop, regs):
        m.prime()
        for r, v in regs.items():
            m.mu.reg_write(REGS[r], v & 0xFFFFFFFF)
        m.mu.emu_start(start, stop, count=400000)

    def lookup(m, c):
        run(m, 0x02BEE154, RET, {3: c})
        return m.r(3)
    BUF = e.alloc(0x100, b'\0')
    obuf = om.alloc(0x100, b'\0')

    def size_of(m, c, buf):
        m.mu.mem_write(buf, b'\0' * 0x40)
        m.setw(buf, c)
        run(m, 0x02BEE2B4, 0x02BEE2D8, {28: buf, 29: 0, 30: 1, 4: SIZES_T})
        a = m.r(29)
        m.mu.mem_write(buf, b'\0' * 0x40)
        m.setw(buf, c)
        run(m, 0x02BEE3B4, 0x02BEE3D8, {28: buf, 4: 0, 29: 1, 30: SIZES_T})
        return a, m.r(4)

    def fetch(m, i):
        run(m, 0x02BEE84C, 0x02BEE854, {7: i, 29: HANDLERS_T, 12: 0x55})
        return m.r(0)
    new = {G.crc(n): G.INDEX + k for k, n in enumerate(G.NAMES)}
    pairs = [(om.w(CRC_TABLE + 8 * i), om.w(CRC_TABLE + 8 * i + 4)) for i in range(COUNT)]
    labels = json.load(open(os.path.join(HERE, 'Sm4shCommand', 'param_labels.json')))
    known = sorted(int(k, 16) for k in labels if int(k, 16) not in new)
    check('CRCs %s: not game commands, not another command Sm4shCommand knows' % ' '.join('0x%08X' % c for c in new),
          [c for c in new if c in dict(pairs) or c in known], [])
    check('Got_Hit_Check / _Get / _Reset -> 3000 - 3002; unknown to BASE; an unknown CRC -1',
          ([lookup(e, c) for c in new], [lookup(om, c) for c in new], lookup(e, 0x12345678)),
          (list(new.values()), [0xFFFFFFFF] * 3, 0xFFFFFFFF))
    check('sizes in both loaders: 5, 5, 2', [size_of(e, c, BUF) for c in new], [(5, 5), (5, 5), (2, 2)])
    check('handlers', [fetch(e, i) for i in new.values()], [L['h_ghc'], L['h_ghg'], L['h_ghr']])
    known_idx = {c: lookup(om, c) for c in known}
    known_idx = {c: i for c, i in known_idx.items() if i != 0xFFFFFFFF}
    check('every command BASE knows (%d) keeps its index' % len(known_idx),
          [hex(c) for c, i in known_idx.items() if lookup(e, c) != i], [])
    news = sorted(c for c, i in known_idx.items() if i >= COUNT)
    wrapped = {}                        # motion_trail v1: Motion_Get's handler is its mg_wrap (on to h_mget)
    if later:
        mlo, mhi = XL.span('motion_trail')
        mg = G.crc('Motion_Get')
        if mg in known_idx and mlo <= fetch(e, known_idx[mg]) < mhi:
            wrapped[mg] = fetch(e, known_idx[mg])
    check('... the earlier caves\' commands (%d) their sizes and handlers%s' % (
          len(news), ' (Motion_Get\'s: motion_trail\'s mg_wrap 0x%08X)' % wrapped[G.crc('Motion_Get')] if wrapped else ''),
          [hex(c) for c in news if c not in wrapped and
           (size_of(e, c, BUF), fetch(e, known_idx[c])) != (size_of(om, c, obuf), fetch(om, known_idx[c]))], [])
    check('... vanilla sizes / handlers', [hex(c) for c, i in pairs[::6] if size_of(e, c, BUF) != size_of(om, c, obuf)
                                           or fetch(e, i) != fetch(om, i)], [])

    # ---- the world: fighters P1 - P4 (slots 1-4), a projectile of P2's, a reflected one (P1 reflected P3's), an
    # item nobody owns, P1's article, a projectile whose owner (an item) is gone
    P1, P2, P3, P4 = e.f[1:5]
    W2 = e.article(0x10000101, owner_id=P2['id'])
    RW = e.article(0x10000102, owner_id=P1['id'], link_id=P3['id'], reflected=True)
    IT = e.article(0x40000103)
    ART = e.article(0x10000104, owner_id=None, link_id=P1['id'])        # an arrow: only its link 0 (Link's) knows
    GONE = e.article(0x10000105, owner_id=0x40000999)                   # its owner (an item) not there
    # chained code stubbed: acmd_ext's apc_fhook (li r0, 1; b back), var_reset's vr_wmreset (its word; b back)
    fnext, wnext = s['next_%08X' % G.FRAME_HOOK], s['next_%08X' % G.WM_RESET]
    e.setw(fnext, 0x38000001)
    e.setw(fnext + 4, LT.branch(fnext + 4, G.FRAME_HOOK + 4))
    e.setw(wnext, 0x807F0028)
    e.setw(wnext + 4, LT.branch(wnext + 4, G.WM_RESET + 4))

    def hit(f, attacker_id, armoured=False, kb=50.0):
        """DamageModule vt +0x94, the whole function: -> its return (the decision)"""
        dm = f['dm']
        e.mu.mem_write(dm + 0x10, struct.pack('>I', 1 if armoured else 0))
        hi = e.alloc(0xE4, b'\0')
        e.mu.mem_write(hi + 0xC, struct.pack('>ff', 8.0, kb))
        e.setw(hi + 0x2C, attacker_id)
        r = e.go(0x02C22EF0, RET, {3: dm, 4: hi})
        return e.r(3), r == RET and e.kept()

    def step(f):
        mm = e.alloc(0x10, b'\0')
        e.setw(mm + 4, f['acc'])
        e.go(G.FRAME_HOOK, G.FRAME_HOOK + 4, {31: mm})
        return e.r(0) == 1 and e.kept(skip=(31,))

    def status(f, new):
        e.go(G.STATUS_AT, G.STATUS_AT + 4, {28: new, 30: f['sm']})
        return e.w(f['sm'] + 0x48) == new and e.kept(skip=(28, 30))

    def cmd(name, acc, params, execute=1, flag_skip=False):
        state, flag, prm = e.alloc(0x20, b'\0'), e.alloc(0x20, b'\0'), e.alloc(0x20, b'\0')
        e.setw(state + 4, 0x1000)
        e.setw(state + 8, 0xFFFFFFFF)
        e.setw(state + 0xC, 0x77)
        e.mu.mem_write(flag + 8, bytes([execute]))
        e.mu.mem_write(prm, struct.pack('>%di' % len(params), *params))
        e.sets = []
        e.go(L[G.HANDLERS[name]], RET, {3: acc, 5: state, 6: flag, 7: prm})
        return dict(r3=e.r(3), step=e.w(state + 4) - 0x1000, cond=e.w(state + 0xC), kept=e.kept(), sets=list(e.sets))

    def chk_(acc, target=0, when=0, kinds=0, frm=0):
        return cmd('Got_Hit_Check', acc, [target, when, kinds, frm])['cond']

    def get(acc, target=0, when=0, av=AVAR):
        r = cmd('Got_Hit_Get', acc, [target, when, VAR, av])
        return [(i, v) for _w, i, v in r['sets']]

    # ---- nothing yet
    r = cmd('Got_Hit_Check', P1['acc'], [0, 0, 0, 0])
    check('Got_Hit_Check(0, 0, 0, 0), never hit: False (its 0x77 overwritten), returns 2, steps 5 words, registers kept',
          (r['cond'], r['r3'], r['step'], r['kept']), (0, 2, 20, True))
    check('Got_Hit_Get(0, 0, VAR_0, VAR_1), never hit: 0, 0', get(P1['acc']), [(VAR, 0.0), (AVAR, 0.0)])

    # ---- a normal hit: P2's hitbox on P1
    dec, ok = hit(P1, P2['id'])
    check('normal hit: DamageModule vt +0x94 returns the decision 0 (reacted), registers kept', (dec, ok), (0, True))
    check('... the owner asked with the victim\'s accessor, the hit info, not armoured', e.decide_calls[-1][::2],
          (P1['acc'], 0))
    check('... P1: SINCE and FRESH = FIGHTER slot 2 HURT+FLINCH', (named(e.bytes_of(P1['acc'])), named(e.bytes_of(P1['acc'], True))),
          ([('FIGHTER', 2, 'HURT+FLINCH')],) * 2)
    check('Check(0, 0 / 1, 0 = 0xCF): True, True', (chk_(P1['acc']), chk_(P1['acc'], when=1)), (1, 1))
    check('Check Kinds 1 / 2 / 4 (armour) / 8 / 16 / 32 / 64 / 128', [chk_(P1['acc'], kinds=k) for k in (1, 2, 4, 8, 16, 32, 64, 128)],
          [1, 1, 0, 0, 0, 0, 0, 0])
    check('Check Kinds 1+256 (by a fighter) / 1+512 (projectile) / 1+1024 / 1+2048 / 0x300 (any what, fighter or projectile)',
          [chk_(P1['acc'], kinds=k) for k in (257, 513, 1025, 2049, 0x300)], [1, 0, 0, 0, 1])
    check('Check From 4 (slot 2) / 3 (slot 1) / 14 (no fighter) / 5 (slot 3)', [chk_(P1['acc'], frm=f) for f in (4, 3, 14, 5)],
          [1, 0, 0, 0])
    check('Get: 1+2+256 = 259, attacker slot 2', get(P1['acc']), [(VAR, 259.0), (AVAR, 2.0)])
    check('Get with AttackerVariable 0: only VAR', get(P1['acc'], av=0), [(VAR, 259.0)])
    check('P2 (the attacker) untouched: never hit', (chk_(P2['acc']), e.bytes_of(P2['acc'])), (0, None))

    # ---- When: the motion step empties FRESH only
    check('the motion step (FRAME_HOOK -> gh_frame -> the chain, li r0, 1): r31 and the rest kept', step(P1), True)
    check('... When 1 now False, When 0 still True', (chk_(P1['acc'], when=1), chk_(P1['acc'])), (0, 1))
    check('... Get When 1: 0, attacker 0; When 0 259, 2', (get(P1['acc'], when=1), get(P1['acc'])),
          ([(VAR, 0.0), (AVAR, 0.0)], [(VAR, 259.0), (AVAR, 2.0)]))
    check('a status change (Wait 0 -> 0x48): SINCE = FRESH (empty): When 0 False; var_reset\'s vr_chg stored the kind',
          (status(P1, 0x48), chk_(P1['acc'])), (True, 0))
    hit(P1, P2['id'])
    check('a hit, then a status change before the motion step: the new status sees it (SINCE = FRESH)',
          (status(P1, 0x49), chk_(P1['acc']), chk_(P1['acc'], when=1)), (True, 1, 1))
    check('the same kind again (no change): SINCE kept', (status(P1, 0x49), named(e.bytes_of(P1['acc']))),
          (True, [('FIGHTER', 2, 'HURT+FLINCH')]))
    step(P1)
    status(P1, 0)

    # ---- an armoured hit: P3 on P1
    dec, ok = hit(P1, P3['id'], armoured=True)
    check('armoured hit (status armour in the container): the decision 1 (no reaction) returned, registers kept', (dec, ok), (1, True))
    check('... the owner told it was armoured (r6 1)', e.decide_calls[-1][2], 1)
    check('... FIGHTER slot 3 HURT+ARMOR', named(e.bytes_of(P1['acc'], True)), [('FIGHTER', 3, 'HURT+ARMOR')])
    check('Check Kinds 4 / 2 / 1 (When 1), From 5 (slot 3)', [chk_(P1['acc'], when=1, kinds=k) for k in (4, 2, 1)] +
          [chk_(P1['acc'], when=1, frm=5)], [1, 0, 1, 1])
    check('Get When 1: 1+4+256 = 261, slot 3', get(P1['acc'], when=1), [(VAR, 261.0), (AVAR, 3.0)])
    step(P1)

    # ---- a shield hit (event 0x10's handler from after its paired-single saves)
    def shield(f, attacker_id, st):
        e.setw(f['sm'] + 0x48, st)
        e.setw(f['F'] + 0x7538, 0)                 # no specializer (slot 42 skipped)
        e.setw(f['F'] + 8, 0x1234)
        msg, rec = e.alloc(0x40, b'\0'), e.alloc(0x40, b'\0')
        e.setw(msg + 0x10, rec)
        e.setw(rec + 0x18, attacker_id)
        e.prime()
        e.mu.reg_write(REGS[1], SP0 - 0xA8)        # (the prologue's stwu / stmw / stfd done)
        for i, v in {3: f['F'], 4: msg}.items():
            e.mu.reg_write(REGS[i], v)
        e.mu.emu_start(0x02E357D0, 0x02E35808, count=200000)
        kept = all(e.r(i) == 0x5A5A0000 + i for i in range(14, 29) if i != 25) and e.r(29) == f['F'] and e.r(30) == msg
        return e.r(0), e.r(25), kept
    r0, r25, kept = shield(P1, P3['id'], 0x1C)
    check('shield hit in Guard (0x1C): the replaced lwz r0, 8(r29), r25 0x102F0000, registers kept', (r0, r25, kept),
          (0x1234, 0x102F0000, True))
    check('... FIGHTER slot 3 SHIELD; Check Kinds 8 True, 1 False, 0 True', (named(e.bytes_of(P1['acc'], True)),
          chk_(P1['acc'], when=1, kinds=8), chk_(P1['acc'], when=1, kinds=1), chk_(P1['acc'], when=1)),
          ([('FIGHTER', 3, 'SHIELD')], 1, 0, 1))
    step(P1)
    for st in (0x1B, 0x1D, 0x1E):
        shield(P1, P3['id'], st)
    check('GuardOn / GuardOff / GuardDamage: SHIELD too', named(e.bytes_of(P1['acc'], True)), [('FIGHTER', 3, 'SHIELD')])
    step(P1)
    shield(P1, W2['id'], 0)
    check('a projectile on a shield shape in Wait (a counter): PROJECTILE slot 2 COUNTER; Kinds 128 / 8',
          (named(e.bytes_of(P1['acc'], True)), chk_(P1['acc'], when=1, kinds=128), chk_(P1['acc'], when=1, kinds=8)),
          ([('PROJECTILE', 2, 'COUNTER')], 1, 0))
    step(P1)
    sm = e.w(P1['F'] + G.F_STATUS)
    e.setw(P1['F'] + G.F_STATUS, e.alloc(0x100, b'\0'))
    shield(P1, P3['id'], 0x1C)
    check('a fighter object whose accessor\'s StatusModule is another: nothing', e.bytes_of(P1['acc'], True), {})
    e.setw(P1['F'] + G.F_STATUS, sm)
    status(P1, 0)

    # ---- invincible: handler 2 from its entry to after the hook
    def inv(f, attacker, a4, h104):
        e.vt_a4, e.vt_104 = a4, h104
        rec = e.alloc(0x40, b'\0')
        e.setw(rec + 0x18, attacker['id'])
        e.mu.mem_write(rec + 0x26, bytes([1, 2, 3, 0]))
        end = e.go(0x02C4235C, G.INV_BACK, {3: f['hm'], 4: attacker['am'], 5: rec, 6: 2})
        return end == G.INV_BACK, e.r(11), e.r(27)
    done, r11, r27 = inv(P1, P4, 0, 1)
    check('invincible hit (the attacker\'s vt +0xA4 0, the part\'s vt +0x104 1): reached 0x02C423D0, r11 = 2 x 0x174, r27 1',
          (done, r11, r27), (True, 2 * 0x174, 1))
    check('... FIGHTER slot 4 INVINCIBLE; Check Kinds 0 False (not a real hit), 16 True, 16 From 6 True',
          (named(e.bytes_of(P1['acc'], True)), chk_(P1['acc'], when=1), chk_(P1['acc'], when=1, kinds=16),
           chk_(P1['acc'], when=1, kinds=16, frm=6)), ([('FIGHTER', 4, 'INVINCIBLE')], 0, 1, 1))
    check('Get When 1: 16+256 = 272, slot 4', get(P1['acc'], when=1), [(VAR, 272.0), (AVAR, 4.0)])
    step(P1)
    inv(P1, P4, 0, 0)
    inv(P1, P4, 1, 1)
    check('a normal part (vt +0x104 0) / an attack that ignores invincibility (vt +0xA4 1): nothing (r27 0)',
          e.bytes_of(P1['acc'], True), {})

    # ---- the pair pass: intangible contact
    A_W0, A_W1, B_W1 = 0xFFFFFFFF, 0xFFFFF3FF, 0xFFFFFFFF

    def node(w0, w1):
        n = e.alloc(0x80, b'\0')
        e.mu.mem_write(n, struct.pack('>II', w0, w1))
        return n

    def b_w0(state_bits):
        return 0xFFFFF0FF | (state_bits << 8)

    def contact(victim, attacker, b_state=4, a_w1=A_W1, b_cont_type=1, shapes=(1, 0)):
        e.shape_ans, e.shape_calls = list(shapes), []
        an, bn = node(A_W0, a_w1), node(b_w0(b_state), B_W1)
        ac = attacker['am'] + 8
        bc = victim['hm'] + 8
        e.setw(bc + 0x14, b_cont_type)
        ae, be = e.w(ac + 0xC), e.alloc(0x174, b'\0')
        end = e.go(G.PAIR_HOOK, G.PASS_SKIP, {26: an, 21: bn, 30: ac, 31: bc, 23: ae, 24: be}, stops=(G.PASS_MEET,))
        e.setw(bc + 0x14, 1)
        same = (e.w(bn), e.w(bn + 4), e.w(an), e.w(an + 4)) == (b_w0(b_state), B_W1, A_W0, a_w1)
        kept = e.kept(skip=(21, 23, 24, 26, 30, 31)) and (e.r(21), e.r(26), e.r(30), e.r(31)) == (bn, an, ac, bc)
        return {G.PASS_SKIP: 'skip', G.PASS_MEET: 'meet'}.get(end, hex(end)), same and kept, len(e.shape_calls)
    check('intangible part (w0 4) touched by P2\'s projectile, the shapes overlapping: the pass skips it as before (no '
          'record), nodes untouched, registers kept, the first shape test said yes', contact(P1, W2), ('skip', True, 1))
    check('... PROJECTILE slot 2 INTANGIBLE (its owner through the owner module)', named(e.bytes_of(P1['acc'], True)),
          [('PROJECTILE', 2, 'INTANGIBLE')])
    check('Check Kinds 0 False, 32 True, 32+512 True, 32+256 False, 32 From 4 True, 32 From 3 False',
          [chk_(P1['acc'], when=1)] + [chk_(P1['acc'], when=1, kinds=k) for k in (32, 544, 288)] +
          [chk_(P1['acc'], when=1, kinds=32, frm=f) for f in (4, 3)], [0, 1, 1, 0, 1, 0])
    step(P1)
    check('the second shape test (a capsule) overlapping: INTANGIBLE (fighter P3: slot 3)',
          (contact(P1, P3, shapes=(0, 1)), named(e.bytes_of(P1['acc'], True))), (('skip', True, 2), [('FIGHTER', 3, 'INTANGIBLE')]))
    step(P1)
    res = [contact(P1, P3, shapes=(0, 0)), contact(P1, P3, a_w1=A_W1 & 0xFFFFFF1F),     # (bits 5-7: 0)
           contact(P1, P3, b_cont_type=2)]
    check('no contact: the shapes apart / another field not meeting / a shield container: skipped, nothing recorded',
          ([r[:2] for r in res], e.bytes_of(P1['acc'], True)), ([('skip', True)] * 3, {}))
    check('a normal part (w0 1) / an invincible part (2): the game\'s meeting, nothing of ours, no shape test by us',
          (contact(P1, P3, b_state=1), contact(P1, P3, b_state=2), e.bytes_of(P1['acc'], True)),
          (('meet', True, 0), ('meet', True, 0), {}))
    check('a HitAllStates attack (w1 7) on the intangible part: the masks meet: the game\'s (meet), nothing of ours',
          (contact(P1, P3, a_w1=0xFFFFF7FF), e.bytes_of(P1['acc'], True)), (('meet', True, 0), {}))

    # ---- sources and who
    hit(P2, RW['id'])
    check('P1 reflected P3\'s projectile onto P2: REFLECTED, the reflector\'s slot 1 (the owner module), Kinds 1024 / 512',
          (named(e.bytes_of(P2['acc'], True)), chk_(P2['acc'], when=1, kinds=1024), chk_(P2['acc'], when=1, kinds=512),
           chk_(P2['acc'], when=1, frm=3), get(P2['acc'], when=1)),
          ([('REFLECTED', 1, 'HURT+FLINCH')], 1, 0, 1, [(VAR, 1024.0 + 3), (AVAR, 1.0)]))
    step(P2)
    hit(P2, IT['id'])
    check('an item nobody owns: OTHER, slot 0; Kinds 2048 / From 14 True, From 3 False; Get 2048+3, attacker 0',
          (named(e.bytes_of(P2['acc'], True)), chk_(P2['acc'], when=1, kinds=2048), chk_(P2['acc'], when=1, frm=14),
           chk_(P2['acc'], when=1, frm=3), get(P2['acc'], when=1)),
          ([('OTHER', 0, 'HURT+FLINCH')], 1, 1, 0, [(VAR, 2048.0 + 3), (AVAR, 0.0)]))
    step(P2)
    hit(P2, ART['id'])
    check('an arrow whose owner module is empty: its LinkModule link 0 (P1): PROJECTILE slot 1',
          named(e.bytes_of(P2['acc'], True)), [('PROJECTILE', 1, 'HURT+FLINCH')])
    step(P2)
    hit(P2, GONE['id'])
    hit(P2, 0x50000000)
    check('a projectile whose owner (an item) is gone: PROJECTILE slot 0; no attacker (0x50000000): OTHER slot 0',
          named(e.bytes_of(P2['acc'], True)), [('OTHER', 0, 'HURT+FLINCH'), ('PROJECTILE', 0, 'HURT+FLINCH')])
    step(P2)
    status(P2, 0x10)

    # ---- targets (from P1's script; P2 hit by P3 this frame)
    hit(P2, P3['id'])
    acc_id = lambda t: ACC_VAR + t      # noqa: E731
    e.floats = {(P1['wm'], acc_id(1)): P2['acc'], (P1['wm'], acc_id(2)): P3['acc'], (P1['wm'], acc_id(4)): P2['acc'],
                (P1['wm'], acc_id(3)): P1['acc'], (P1['wm'], acc_id(5)): P3['acc'], (P1['wm'], ACC_VAR + 0x3F): P2['acc']}
    e.msc_int = 1                       # LAST_ATTACKER: slot index 1 -> target 4 (P2)
    got = [chk_(P1['acc'], target=t, when=1) for t in (0, 1, 2, 3, 4, 5, 11, 12, 6)]
    check('Targets from P1 (P2 hit this frame): 0 self F, 1 nearest (P2) T, 2 last hit (P3) F, 3 slot 1 F, 4 slot 2 T, '
          '5 slot 3 F, 11 last attacker (MSC slot index 1: P2) T, 12 this attack\'s hit (P2) T, 6 (slot 4: nobody) F',
          got, [0, 1, 0, 0, 1, 0, 1, 1, 0])
    check('Get(4, 1): P2\'s 3+256, slot 3', get(P1['acc'], target=4, when=1), [(VAR, 259.0), (AVAR, 3.0)])
    check('Target 13 from P1 (a fighter: itself) False; from P1\'s article (owner by link 0: P1) False; P2\'s projectile '
          '(owner P2) True', (chk_(P1['acc'], target=13, when=1), chk_(ART['acc'], target=13, when=1),
                              chk_(W2['acc'], target=13, when=1)), (0, 0, 1))
    check('a Target that is nobody (14; 7: slot 5 not in the table): False, nothing stored by Get (0, 0)',
          (chk_(P1['acc'], target=14, when=1), chk_(P1['acc'], target=7, when=1), get(P1['acc'], target=7, when=1)),
          (0, 0, [(VAR, 0.0), (AVAR, 0.0)]))
    # From by targets: the trade (P1's attack hit P2: target 12; was P1 hit by P2?)
    hit(P1, P2['id'])
    check('From 12 (the fighter P1\'s attack hit: P2) True: a trade; From 2 (last hit: P3) False; From 1 (nearest P2) True',
          [chk_(P1['acc'], when=1, frm=f) for f in (12, 2, 1)], [1, 0, 1])
    e.floats[(W2['wm'], acc_id(3))] = P1['acc']        # (its own position_vars: Target 3 = slot 1, P1)
    check('From 13 from P2\'s projectile\'s script on P1 (who hit P1? its owner P2: True); From 11 (P2) True',
          (cmd('Got_Hit_Check', W2['acc'], [3, 1, 0, 13])['cond'], chk_(P1['acc'], when=1, frm=11)), (1, 1))
    e.msc_int = 9                       # LAST_ATTACKER out of range
    check('From 11 with no last attacker: False', chk_(P1['acc'], when=1, frm=11), 0)
    step(P1)
    step(P2)

    # ---- an article checking its owner's hits; an article's own hits
    hit(P1, P4['id'])
    check('P1\'s article: Got_Hit_Check(13 owner, 1) True (P1 hit by P4), From 6 True, From 4 False',
          [cmd('Got_Hit_Check', ART['acc'], [13, 1, 0, f])['cond'] for f in (0, 6, 4)], [1, 1, 0])
    step(P1)

    # ---- reset, execute flag
    hit(P1, P2['id'])
    r = cmd('Got_Hit_Reset', P1['acc'], [0])
    check('Got_Hit_Reset(0): returns 2, steps 2 words, registers kept; When 0 False, When 1 still True',
          (r['r3'], r['step'], r['kept'], chk_(P1['acc']), chk_(P1['acc'], when=1)), (2, 8, True, 0, 1))
    hit(P1, P3['id'])
    r = cmd('Got_Hit_Reset', P1['acc'], [0], execute=0)
    check('not executing: Reset does nothing (stepped), Get stores nothing', (r['step'], chk_(P1['acc']),
          cmd('Got_Hit_Get', P1['acc'], [0, 0, VAR, AVAR], execute=0)['sets']), (8, 1, []))
    r = cmd('Got_Hit_Check', P1['acc'], [0, 0, 0, 0], execute=0)
    check('a condition still answers when not executing (as Hit_Check)', r['cond'], 1)
    cmd('Got_Hit_Reset', P1['acc'], [4])
    check('Got_Hit_Reset(4) from P1: P2\'s SINCE emptied, P1\'s kept', (e.bytes_of(P2['acc']), chk_(P1['acc'])), ({}, 1))
    step(P1)

    # ---- grabbed
    status(P1, 0)
    check('Wait -> CapturePull (0x3F): GRABBED, FIGHTER slot 0 (the grabber not read); Kinds 64 / 0 True, From 14 True',
          (status(P1, 0x3F), named(e.bytes_of(P1['acc'])), chk_(P1['acc'], kinds=64), chk_(P1['acc']),
           chk_(P1['acc'], frm=14), chk_(P1['acc'], kinds=1)), (True, [('FIGHTER', 0, 'GRABBED')], 1, 1, 1, 0))
    step(P1)
    status(P1, 0x40)
    status(P1, 0x44)
    check('CapturePull -> CaptureWait -> Thrown: no new GRABBED (SINCE = FRESH: empty)', e.bytes_of(P1['acc']), {})
    for frm, to, want in ((0x10, 0xB8, 1), (0, 0xBA, 1), (0xBA, 0xBB, 0), (0, 0x124, 1), (0xED, 0xEE, 0), (0, 0x72, 0)):
        status(P1, frm)
        step(P1)
        status(P1, to)
        got = chk_(P1['acc'], kinds=64)
        check('0x%X -> 0x%X: GRABBED %d' % (frm, to, want), got, want)
        step(P1)
    status(P1, 0)

    # ---- the set-up frees the entry
    hit(P1, P2['id'])
    e.prime()
    e.mu.reg_write(REGS[31], P1['acc'])
    for i in (0, 3, 4, 10, 11, 12):
        e.mu.reg_write(REGS[i], 0x7A7A0000 + i)
    e.mu.reg_write(UC_PPC_REG_CR, 0x24824888)
    e.mu.emu_start(G.WM_RESET, G.WM_RESET + 4, count=100000)
    check('the set-up (WM_RESET -> trampoline -> gh_wmr -> the chain): P1\'s entry freed; r0 r4 r10-r12, CR, r31 kept, '
          'r3 its WorkModule (the replayed word)',
          (e.entry(P1['acc']), [e.r(i) for i in (0, 4, 10, 11, 12)], e.mu.reg_read(UC_PPC_REG_CR), e.r(3), e.kept(skip=(31,))),
          (None, [0x7A7A0000 + i for i in (0, 4, 10, 11, 12)], 0x24824888, P1['wm'], True))
    check('... Check False', chk_(P1['acc']), 0)

    # ---- full table: the oldest replaced
    used = [n for n in range(G.N) if e.w(G.TABLE_AT + n * G.ENTRY)]
    fills = [e.alloc(0x40, b'\0') for _ in range(G.N - len(used))]
    for a in fills:
        hm = e.alloc(0x20, b'\0')
        e.setw(hm, e.hm_vt)
        e.setw(hm + 4, a)
        inv(dict(hm=hm), P4, 0, 1)
    nxt = e.w(L['gh_dbg'] + 4 * G.DBG.index('next'))
    extra = e.alloc(0x20, b'\0')
    hm = e.alloc(0x20, b'\0')
    e.setw(hm, e.hm_vt)
    e.setw(hm + 4, extra)
    inv(dict(hm=hm), P4, 0, 1)
    check('a full table (%d): the next one replaces entry %d (gh_next) and the round robin moves on' % (G.N, nxt),
          (e.w(G.TABLE_AT + nxt * G.ENTRY), e.w(L['gh_dbg'] + 4 * G.DBG.index('next')), named(e.bytes_of(extra, True))),
          (extra, (nxt + 1) % G.N, [('FIGHTER', 4, 'INVINCIBLE')]))
    dbg = [e.w(L['gh_dbg'] + 4 * i) for i in range(len(G.DBG))]
    print('gh_dbg: ' + ', '.join('%s %d' % (n, v) for n, v in zip(G.DBG, dbg)))

    # ---- BASE: the same game code, nothing recorded (sanity of the stand-ins)
    hi = om.alloc(0xE4, b'\0')
    om.mu.mem_write(hi + 0xC, struct.pack('>ff', 8.0, 50.0))
    end = om.go(0x02C22EF0, RET, {3: om.f[1]['dm'], 4: hi})
    check('BASE: the same hit through the game\'s own function: to its end, decision 0', (end, om.r(3)), (RET, 0))

    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
