#!/usr/bin/env python3
"""GigaMac v24: the neutral special cave (tools/gigamac_nspec_cave.py) against the GAME's own collision structures (with
tools/gigamac_nspec_cave_test.py; the cases that would have caught the v18 - v23 bug).

  python3 tools/gigamac_nspec_pass_test.py EXE.rpx [CAVE.py]

Unlike gigamac_nspec_cave_test.py, nothing the cave reads is laid out by hand:
- every attack container is made by the game's own constructor 0x02C0EC3C and init 0x02C0EEB4 (the call the
  AttackModule set-up makes at 0x02C0800C: r6 the owner's id, r7 id >> 28 stored as a BYTE at +0x1C), inside a block
  filled with 0xA5 (an uninitialised heap: the bytes the game never writes stay garbage);
- every collision node's mask words come from the game's node set-up 0x02C0E77C, from hitbox data with the hitbox's
  own fields (HitBits, Clang, Shieldable, ...);
- the real pair pass 0x02C0F6F0(A, B, flag) runs (the PAIR hook inside it), with only the team test 0x02C0F180, the
  hit-log test 0x02C0F2D0, the facing hook 0x04BE8D70, the shape test 0x02D42CEC and the record-list insert 0x037EE580
  stubbed; the records come from the manager's pool exactly as the pass writes them (0x30 bytes, +0x1D never written);
- RESOLVE (0x02C0A7C0) runs on the record the pass wrote for his side.
Exit 1 on a failure.
"""
import importlib.util
import os
import struct
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_MSR, UC_PPC_REG_CR, UC_PPC_REG_FPR1,  # noqa: E402
                               UC_PPC_REG_FPR28, UC_PPC_REG_FPR30)

cave_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TOOLS, 'gigamac_nspec_cave.py')
spec = importlib.util.spec_from_file_location('nspec_cave', cave_path)
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)

CTOR, INIT, NODE_SETUP, PASS = 0x02C0EC3C, 0x02C0EEB4, 0x02C0E77C, 0x02C0F6F0
TEAM_TEST, LOG_TEST, FACING_HOOK, SHAPES, INSERT = 0x02C0F180, 0x02C0F2D0, 0x04BE8D70, 0x02D42CEC, 0x037EE580
MANAGER_PTR = 0x10338CB0          # lis r12, 0x1034 / lwz r22, -0x7350(r12): the record pool
FAILS = []


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)


def dbits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bitsd(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


class Game(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.inserts, self.effects = [], []
        for a in range(0x02C0E77C, 0x02C0FC88, 4):         # paired-single saves / restores (unicorn has none): nops
            if self.w(a) >> 26 == 4:
                self.setw(a, 0x60000000)
        self.stub(TEAM_TEST, lambda e: 0)
        self.stub(LOG_TEST, lambda e: 0)
        self.stub(FACING_HOOK, lambda e: 1)
        self.stub(SHAPES, lambda e: 1)
        self.stub(INSERT, lambda e: e.inserts.append((e.r(3), e.r(4))))
        # the team object (container +0x20): vt +0x14 -> 0
        fn = self.alloc(4)
        self.stub(fn, lambda e: 0)
        vt = self.alloc(0x40, b'\0')
        self.setw(vt + 0x14, fn)
        self.team = self.alloc(0x10, b'\0')
        self.setw(self.team, vt)
        # the record pool
        pool = self.alloc(0x100, b'\0')
        self.recs = self.alloc(0x30 * 64)                          # 0xA5: the bytes the pass doesn't write
        nxt = self.alloc(4 * 64, b'\0')
        for i in range(64):
            self.setw(nxt + 4 * i, i + 1)
        self.setw(pool + 0xB8, 0)
        self.setw(pool + 0xBC, self.recs)
        self.setw(pool + 0xC0, nxt)
        self.setw(pool + 0xC4, self.alloc(64, b'\0'))
        self.setw(MANAGER_PTR, pool)
        # his EffectModule's request (vt +0x44)
        self.eff_fn = self.alloc(4)
        self.stub(self.eff_fn, lambda e: e.effects.append((e.r(4), e.r(5))) and 0)
        self.evt = self.alloc(0x100, b'\0')
        self.setw(self.evt + 0x44, self.eff_fn)
        self.params = self.alloc(0x100, b'\0')
        self.mu.mem_write(self.params + 0xDC, struct.pack('>f', 9.0))
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)

    def run(self, fn, *args):
        for i, v in enumerate(args):
            self.mu.reg_write(REGS[3 + i], v & 0xFFFFFFFF)
        return self.call(fn, *args)

    def owner(self, kind=None, status=0):
        """a fighter (kind, status) or, with kind None, a weapon: (accessor, id)"""
        if kind is None:
            return self.alloc(0x400, b'\0'), 0x10000123
        blk = self.alloc(0x7400 + 0x230, b'\0')
        acc = blk + C.FIGHTER_TO_ACC
        self.setw(blk + C.KIND_AT, kind)
        self.setw(blk + C.ACC, acc)
        st = self.alloc(0x80, b'\0')
        self.setw(acc + C.STATUS_MOD, st)
        self.setw(st + 0x48, status)
        em = self.alloc(0x40, b'\0')
        self.setw(em, self.evt)
        self.setw(acc + C.EFFECT_MOD, em)
        return acc, 0x00000001 + 0x10000 * (kind & 0xFF)

    def attack(self, owner, boxes):
        """an AttackModule (its container made by the game) with boxes {(part, id): fields}: (AM, container)"""
        acc, oid = owner
        am = self.alloc(0x200)                                    # 0xA5 garbage: the heap
        self.setw(am + 4, acc)
        nparts = max(p for p, _ in boxes) + 1
        entries = self.alloc(nparts * C.ENTRY, b'\0')
        lst = self.alloc(8, b'\0')
        self.setw(lst, nparts)
        self.setw(lst + 4, entries)
        cont = am + 8
        self.run(CTOR, cont)
        self.run(INIT, cont, self.team, lst, oid, oid >> 28, 0, 1)
        byid = {}
        for (part, hid), f in boxes.items():
            byid.setdefault(part, []).append(hid)
            data = self.alloc(0x84, b'\0')
            for off, v in f.items():
                self.mu.mem_write(data + off, bytes([v]))
            node = self.alloc(0x40, b'\0')
            self.run(NODE_SETUP, data, node, 0)
            self.mu.mem_write(node + 0x18, struct.pack('>ffff', -10.0, -10.0, 10.0, 10.0))
            self.mu.mem_write(node + 0x3C, b'\1')
            self.setw(entries + part * C.ENTRY + 0x18 + 4 * hid, node)
        for part, ids in byid.items():
            e = entries + part * C.ENTRY
            self.setw(e, min(ids))
            self.setw(e + 4, max(ids) - min(ids) + 1)
        return am, cont

    def pair_pass(self, a, b, flag=0):
        self.inserts = []
        self.run(PASS, a, b, flag)
        return self.inserts

    def resolve(self, own_am, other_am, rec, own_dmg=17.0, other_dmg=40.0):
        self.effects = []
        self.mu.reg_write(UC_PPC_REG_1, STACK + 0xF0000)
        for i, v in {31: own_am, 26: other_am, 25: rec, 12: self.params}.items():
            self.mu.reg_write(REGS[i], v)
        self.mu.reg_write(UC_PPC_REG_FPR28, dbits(own_dmg))
        self.mu.reg_write(UC_PPC_REG_FPR30, dbits(other_dmg / 2.0))
        self.mu.reg_write(UC_PPC_REG_FPR1, dbits(2.0))
        self.mu.emu_start(C.RESOLVE_HOOK, C.RESOLVE_HOOK + 16, count=100000)
        lt = bool((self.mu.reg_read(UC_PPC_REG_CR) >> 28) & 8)
        return ('loses' if lt else 'goes on'), list(self.effects)


# hitbox data bytes (0x02C0A96C's layout): +0x3F HitBits, +0x40 Ground/Air, +0x42 CollisionPart, +0x46 Clang,
# +0x49 Shieldable, +0x4A Reflectable, +0x4B Absorbable
def box(hitbits, clang, shieldable, refl=0, absb=0):
    return {0x3F: hitbits, 0x40: 3, 0x42: 15, 0x46: clang, 0x49: shieldable, 0x4A: refl, 0x4B: absb}


BODY = box(0, 1, 0)                                 # gm_ns_bbox: HitBits 0, Clang 1, not shieldable
LINE = box(0x3F, 1, 1)                              # gm_ns_line
FIREBALL = box(0x3F, 1, 1, 1, 1)                    # Mario's fireball: Clang 1
TRANSCENDENT = box(0x3F, 0, 1, 1, 1)                # a Clang 0 projectile
JAB = box(0x3F, 1, 1)                               # another fighter's attack


def rec_cat(g, rec):
    return bytes(g.mu.mem_read(rec + 0x1C, 1))[0]


def main():
    g = Game(sys.argv[1])
    for st in (C.ST_START, C.ST_PUNCH):
        him = g.owner(C.KIND, st)
        gm_am, gm = g.attack(him, {(C.PART_BODY, 3): BODY, (C.PART_BODY, 7): BODY})
        for what, f in (('a fireball (Clang 1)', FIREBALL), ('a transcendent projectile (Clang 0)', TRANSCENDENT)):
            w_am, w = g.attack(g.owner(), {(0, 0): f})
            for order in ('A', 'B'):
                ins = g.pair_pass(gm, w) if order == 'A' else g.pair_pass(w, gm)
                check('pass: his body boxes (0x%X, %s) vs %s: a record on both sides' % (st, order, what),
                      len(ins), 2)            # one record a side: the pass takes one node pair per entry (Part) pair
                mine = [r for e, r in ins if g.w(gm + 0xC) <= e < g.w(gm + 0xC) + 3 * C.ENTRY]
                theirs = [r for e, r in ins if g.w(w + 0xC) <= e < g.w(w + 0xC) + C.ENTRY]
                if not ins:
                    continue
                check('  his records name the other as a weapon (byte +0x1C = 1)',
                      sorted(set(rec_cat(g, r) for r in mine)), [1] if mine else [])
                check('  the projectile\'s records name him as a fighter (byte +0x1C = 0)',
                      sorted(set(rec_cat(g, r) for r in theirs)), [0] if theirs else [])
                if mine:
                    res, eff = g.resolve(gm_am, w_am, mine[0])
                    check('  resolve on his record: goes on, the guard mark (0x0100001F) at the record\'s +8',
                          (res, eff), ('goes on', [(C.MARK, mine[0] + 8)]))
        jab_am, jab = g.attack(g.owner(0x1, 0), {(0, 0): JAB})
        check('pass: his body boxes (0x%X) vs a fighter\'s attack: no record' % st, len(g.pair_pass(gm, jab)), 0)
        check('pass: a fighter\'s attack vs his body boxes (0x%X): no record' % st, len(g.pair_pass(jab, gm)), 0)
    him = g.owner(C.KIND, C.ST_PUNCH)
    line_am, line = g.attack(him, {(C.PART_LINE, 0): LINE})
    w_am, w = g.attack(g.owner(), {(0, 0): TRANSCENDENT})
    check('pass: his line (0x15B) vs a transcendent projectile: records', len(g.pair_pass(line, w)), 2)
    w_am, w = g.attack(g.owner(), {(0, 0): FIREBALL})
    check('pass: his line (0x15B) vs a fireball: records', len(g.pair_pass(w, line)), 2)
    jab_am, jab = g.attack(g.owner(0x1, 0), {(0, 0): JAB})
    check('pass: his line vs a fighter\'s attack: the game\'s (records)', len(g.pair_pass(line, jab)), 2)
    lm_am, lm = g.attack(g.owner(0x29, C.ST_PUNCH), {(C.PART_BODY, 3): BODY})
    w_am, w = g.attack(g.owner(), {(0, 0): FIREBALL})
    check('pass: Little Mac\'s HitBits-0 Part 2 in 0x15B vs a fireball: the game\'s (none)', len(g.pair_pass(lm, w)), 0)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
