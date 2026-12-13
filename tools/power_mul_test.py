#!/usr/bin/env python3
"""power_mul v1's tests (tools/power_mul_cave.py), in unicorn on the patched executable's own code.

  python3 tools/power_mul_test.py PATCHED.rpx BASE.rpx      (BASE: the executable it is built on, e.g. bb57c70e)

1. The executable: the builder's words over BASE and nothing else changed (every section, word by word); the hooked
   words had no relocation; the AttackModule's init stores 1.0 to every field the variables use (the default).
2. The variables through the real user_entry (acmd_ext's, the path every ACMD SET_FLOAT and MSC WorkModule float read
   / write takes) and the real acc_of: each of 0x3F8 - 0x3FC writes its own AttackModule field and reads it back; a
   negative / NaN value stores 0, a huge one 1000; an object whose AttackModule is not the game's reads 0 and is not
   written; an unknown WorkModule reads 0; the index next to them (0x3F7, 0x3FD) still goes on along the chain.
3. The damage and knockback (the game's power function 0x02C09278 and reaction function 0x02C095B8, with the game's
   own attack-data lookup and staling): nothing written -> the same damage in PATCHED and BASE, for damage (r6 = 0) and
   the knockback's damage (r6 = 1); POWER_MUL x1.5 -> both x1.5; POWER_MUL_5TH x2 -> the damage x2, the knockback's
   damage unchanged; POWER_MUL_STATUS x3 -> x3, then a status change (STATUS_AT, through pm_chg into got_hit's gh_chg)
   -> x1 again, the other multipliers kept, r28 / r30 / r31 / r1 and f0 - f13 untouched by the hook; they multiply
   together; REACTION_MUL / REACTION_MUL_3RD scale the reaction multiplier (REACTION_MUL not for a fixed-knockback
   hitbox, REACTION_MUL_3RD always); the init (respawn / KO) puts every one back to 1.
4. Throws (the thrown fighter's hit, 0x02C2292C, run from each hooked word to the one after it): nothing written -> the
   damage and the knockback's damage as in BASE; POWER_MUL not applied; POWER_MUL_STATUS x POWER_MUL_5TH on the damage,
   the knockback's damage without the 5th; a 5th of 0 gives 0 (no division); a thrower whose AttackModule isn't the
   game's -> untouched; f2 - f31 (but f28) and r19 / r24 / r1 / LR kept.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import power_mul_cave as PM  # noqa: E402
import kind_expand as K  # noqa: E402
import line_test_cave as LT  # noqa: E402
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from stage_slot_test import RET  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_FPR0, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR  # noqa: E402

FAILS = []
SP0 = STACK + 0xF0000
ACC_TABLE = 0x04B97000           # acc_of's (WorkModule, accessor) pairs
POWER, REACTION = 0x02C09278, 0x02C095B8
FIXED_KB = 0x02C09528            # AttackModule vt +0x12C (the hitbox has a fixed knockback)
STALE = 0x02C0DC78


def check(what, got, want):
    ok = got == want
    if not ok:
        FAILS.append(what)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))


def dbits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bitsd(q):
    return struct.unpack('>d', struct.pack('>Q', q))[0]


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def bitsf(b):
    return struct.unpack('>f', struct.pack('>I', b & 0xFFFFFFFF))[0]


def find_user_entry(w):
    sig = (0x9421FFC0, 0x7C0802A6, 0x90010044, 0xBF61001C, 0xD0210018, 0x7C7F1B78)
    for a in range(0x04B90000, 0x04BA0000, 4):
        if all(w(a + 4 * i) == x for i, x in enumerate(sig)):
            return a
    raise SystemExit('user_entry not found')


class World(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
        for lo, hi in ((POWER, POWER + 0x200), (REACTION, REACTION + 0xD0)):   # Gekko psq: unicorn can't run them
            for at in range(lo, hi, 4):
                if self.w(at) >> 26 in (4, 56, 57, 60, 61):
                    self.setw(at, 0x60000000)
        self.fixed = 0
        self.stub(FIXED_KB, lambda e: e.fixed)
        one = self.alloc(8)
        self.stub(one, lambda e: e.mu.reg_write(UC_PPC_REG_FPR1, dbits(1.0)))
        zero = self.alloc(8)
        self.stub(zero, lambda e: 0)
        # an accessor: +0x28 WorkModule, +0x50 AttackModule, +0x68 a module whose vt +0x264 says "no owner link",
        # +0x7C a module whose vt +0x4C gives 1.0
        self.acc = self.alloc(0x100, b'\0')
        self.wm = self.alloc(0x40, b'\0')
        m68, m7c = self.alloc(0x10, b'\0'), self.alloc(0x10, b'\0')
        vt68, vt7c = self.alloc(0x300, b'\0'), self.alloc(0x100, b'\0')
        self.setw(m68, vt68)
        self.setw(vt68 + 0x264, zero)
        self.setw(m7c, vt7c)
        self.setw(vt7c + 0x4C, one)
        self.setw(self.acc + 0x28, self.wm)
        self.setw(self.acc + 0x68, m68)
        self.setw(self.acc + 0x7C, m7c)
        self.am = self.alloc(0x140, b'\0')
        self.setw(self.acc + 0x50, self.am)
        self.data = self.alloc(0x100, b'\0')
        self.setw(self.data + 0x18, fbits(10.0))           # the hitbox's damage
        self.init_am()
        self.setw(ACC_TABLE, self.wm)
        self.setw(ACC_TABLE + 4, self.acc)

    def init_am(self):
        """the fields as the AttackModule's init leaves them (asserted in the executable: 1.0 from 0x10103428)"""
        am = self.am
        self.setw(am, PM.AM_VT)
        self.setw(am + 4, self.acc)
        for off in (0x74, 0x84, 0x88, 0x8C, 0x90, 0x94, 0x9C, 0xA0, 0xA8, 0xAC, 0xF0, 0xF4):
            self.setw(am + off, fbits(1.0))
        for off in (0x78, 0x7C, 0x80, 0xF8, 0xFC, 0xEC):
            self.setw(am + off, 0)
        self.setw(am + 0x100, 0x50000000)                   # no stale entry: the staling is 1
        self.setw(am + 0x40, self.data)
        self.mu.mem_write(am + 0x119, b'\0')

    def fcall(self, fn, *args, f=0.0):
        self.mu.reg_write(UC_PPC_REG_FPR1, dbits(f))
        r3 = self.call(fn, *args)
        return r3, bitsd(self.mu.reg_read(UC_PPC_REG_FPR1))

    def power(self, r6):
        return round(self.fcall(POWER, self.am, 0, 0, r6, f=1.0)[1], 4)

    def reaction(self):
        return round(self.fcall(REACTION, self.am, f=1.0)[1], 4)

    def field(self, off):
        return round(bitsf(self.w(self.am + off)), 4)


def exe_checks(patched, base):
    pi, bi = K.Image(patched), K.Image(base)
    words, L, s = PM.build(bi.w)
    diff = {}
    for b, d in pi.mem:
        for i in range(0, len(d) // 4 * 4, 4):
            a = b + i
            v = struct.unpack_from('>I', d, i)[0]
            try:
                old = bi.w(a)
            except KeyError:
                old = 0
            if v != old:
                diff[a] = v
    want = {a: v for a, v in words.items() if v != (bi.w(a) if a < PM.CAVE else 0)}
    check('the executable: only the builder\'s %d words differ from BASE' % len(want), diff == want, True)
    rel = bi.relocs()
    check('the hooked words (hvv_zero 0x%08X, STATUS_AT 0x%08X) have no relocation' % (s['hvv_zero'], PM.STATUS_AT),
          any(at + i in rel for at in (s['hvv_zero'], PM.STATUS_AT) for i in range(4)), False)
    check('hvv_zero -> pm_var, STATUS_AT -> pm_chg', (pi.w(s['hvv_zero']), pi.w(PM.STATUS_AT)),
          (LT.branch(s['hvv_zero'], L['pm_var']), LT.branch(PM.STATUS_AT, L['pm_chg'])))
    check('the header keeps the old targets (Lucario\'s lk_var_hook, got_hit\'s gh_chg)',
          (pi.w(PM.H_HV), pi.w(PM.H_CHG)), (s['hvv_next'], s['chg_next']))
    check('the init stores 1.0 (f31 = [0x10103428]) to all five fields', all(
        pi.w(a) == v for a, v in PM.INIT_STORES.items()) and pi.w(0x10103428) == 0x3F800000, True)
    check('a second run on PATCHED adds nothing', PM.args(pi.w), [])
    return s, L


def var_checks(patched, s):
    e = World(patched)
    ue = find_user_entry(e.w)

    def rd(ident, wm=None):
        return round(e.fcall(ue, wm or e.wm, 0x0F000000 | ident, 0, f=0.0)[1], 4)

    def wr(ident, v, wm=None):
        return round(e.fcall(ue, wm or e.wm, 0x0F000000 | ident, 1, f=float(v))[1], 4)
    for idx, name, off, _w in PM.VARS:
        e.init_am()
        check('%s (0x%X): 1 before a write' % (name, idx), rd(idx), 1.0)
        check('%s: a write gives its value back' % name, wr(idx, 2.5), 2.5)
        others = [o for _i, _n, o, _x in PM.VARS if o != off]
        check('%s: AttackModule +0x%X = 2.5, the other fields 1' % (name, off),
              (e.field(off), [e.field(o) for o in others]), (2.5, [1.0] * len(others)))
        check('%s: read back' % name, rd(idx), 2.5)
    e.init_am()
    wr(0x3FA, -3.0)
    check('a negative value stores 0', e.field(0x94), 0.0)
    wr(0x3FA, float('nan'))
    check('NaN stores 0', e.field(0x94), 0.0)
    wr(0x3FA, 1e9)
    check('1e9 stores the cap (1000)', e.field(0x94), 1000.0)
    e.init_am()
    rd(0x3F8)
    check('r1 back after the call', e.mu.reg_read(UC_PPC_REG_1), SP0)
    # another AttackModule class (a dummy): reads 0, writes ignored
    e.setw(e.am, 0x100FEEC4)
    check('not the game\'s AttackModule: reads 0', rd(0x3F8), 0.0)
    wr(0x3F8, 4.0)
    check('not the game\'s AttackModule: the write ignored', e.field(0x84), 1.0)
    e.init_am()
    stray = e.alloc(0x40, b'\0')
    check('a WorkModule acc_of doesn\'t know: reads 0', rd(0x3F8, stray), 0.0)
    check('0x3F7 / 0x3FD (not ours) still go on along the chain (Cementoss\'s: read 0, no field touched)',
          (rd(0x3F7), rd(0x3FD), wr(0x3FD, 7.0), [e.field(o) for _i, _n, o, _w in PM.VARS]),
          (0.0, 0.0, 7.0, [1.0] * 5))
    return e, ue, rd, wr


def damage_checks(patched, base, s):
    e, ue, rd, wr = var_checks(patched, s)
    b = World(base)
    check('nothing written: damage 10 in PATCHED and BASE (r6 = 0)', (e.power(0), b.power(0)), (10.0, 10.0))
    check('nothing written: the knockback\'s damage 10 in both (r6 = 1)', (e.power(1), b.power(1)), (10.0, 10.0))
    check('nothing written: the reaction multiplier 1 in both', (e.reaction(), b.reaction()), (1.0, 1.0))
    wr(0x3F8, 1.5)
    check('POWER_MUL 1.5: damage 15, the knockback\'s damage 15', (e.power(0), e.power(1)), (15.0, 15.0))
    wr(0x3F8, 1.0)
    wr(0x3FA, 2.0)
    check('POWER_MUL_5TH 2: damage 20, the knockback\'s damage still 10', (e.power(0), e.power(1)), (20.0, 10.0))
    wr(0x3F9, 3.0)
    check('POWER_MUL_STATUS 3 with POWER_MUL_5TH 2: damage 60, knockback\'s 30', (e.power(0), e.power(1)),
          (60.0, 30.0))
    # the status change: STATUS_AT -> pm_chg -> got_hit's gh_chg (the run stops at its first word)
    sm = e.alloc(0x100, b'\0')
    holder = e.alloc(0x40, b'\0')
    e.setw(sm + 0x9C, holder)
    e.setw(holder + 0x28, e.acc)
    e.setw(e.acc + 0x20, sm)
    regs = {28: 0x25, 30: sm, 31: 0x31313130}
    for r, v in regs.items():
        e.mu.reg_write(REGS[r], v)
    for k in range(14):
        e.mu.reg_write(UC_PPC_REG_FPR0 + k, dbits(100.0 + k))
    e.mu.reg_write(UC_PPC_REG_1, SP0)
    e.mu.reg_write(UC_PPC_REG_LR, 0x0BADBEE0)
    e.mu.emu_start(PM.STATUS_AT, s['chg_next'], count=2000)
    check('status change: out at got_hit\'s gh_chg with r28 / r30 / r31 / r1 / LR kept',
          ([e.r(r) for r in regs], e.mu.reg_read(UC_PPC_REG_1), e.mu.reg_read(UC_PPC_REG_LR)),
          (list(regs.values()), SP0, 0x0BADBEE0))
    check('status change: f0 - f13 untouched', [round(bitsd(e.mu.reg_read(UC_PPC_REG_FPR0 + k)), 3)
                                                 for k in range(14)], [100.0 + k for k in range(14)])
    check('status change: POWER_MUL_STATUS back to 1, POWER_MUL_5TH kept (damage 20, knockback\'s 10)',
          (e.field(0x90), e.field(0x94), e.power(0), e.power(1)), (1.0, 2.0, 20.0, 10.0))
    e.setw(e.acc + 0x20, e.alloc(0x10, b'\0'))
    wr(0x3F9, 3.0)
    e.mu.reg_write(REGS[30], sm)
    e.mu.reg_write(UC_PPC_REG_1, SP0)
    e.mu.emu_start(PM.STATUS_AT, s['chg_next'], count=2000)
    check('a StatusModule that isn\'t the accessor\'s: nothing reset', e.field(0x90), 3.0)
    e.init_am()
    wr(0x3FB, 1.2)
    check('REACTION_MUL 1.2: the reaction multiplier 1.2', e.reaction(), 1.2)
    e.fixed = 1
    check('REACTION_MUL: not for a fixed-knockback hitbox (1)', e.reaction(), 1.0)
    wr(0x3FC, 1.15)
    check('REACTION_MUL_3RD 1.15: every hitbox, fixed knockback too', e.reaction(), 1.15)
    e.fixed = 0
    check('both: 1.2 x 1.15', e.reaction(), round(bitsf(fbits(1.2)) * bitsf(fbits(1.15)), 4))
    e.init_am()
    throw_checks(e, b, wr)
    e.init_am()
    check('the init (a respawn / KO, a projectile\'s next shot): every multiplier 1, damage 10',
          ([rd(i) for i, _n, _o, _w in PM.VARS], e.power(0), e.reaction()), ([1.0] * 5, 10.0, 1.0))


def throw_run(e, at, f28, dmg=10.0):
    """THR_AT / THK_AT run to the word after it (the hook's way back): r19 the thrower's AttackModule, r24 the throw
    data (damage at +0x18); gives (f28, f1, f0 - f13 but f0 / f1 / f28, r19 / r24 / r1 / LR)"""
    data = e.alloc(0x40, b'\0')
    e.setw(data + 0x18, fbits(dmg))
    e.mu.reg_write(REGS[19], e.am)
    e.mu.reg_write(REGS[24], data)
    for k in range(32):
        e.mu.reg_write(UC_PPC_REG_FPR0 + k, dbits(100.0 + k))
    e.mu.reg_write(UC_PPC_REG_FPR0 + 28, dbits(f28))
    e.mu.reg_write(UC_PPC_REG_1, SP0)
    e.mu.reg_write(UC_PPC_REG_LR, 0x0BADBEE0)
    e.mu.emu_start(at, at + 4, count=200)
    fr = [round(bitsd(e.mu.reg_read(UC_PPC_REG_FPR0 + k)), 3) for k in range(32)]
    kept = [fr[k] for k in range(2, 32) if k != 28] == [100.0 + k for k in range(2, 32) if k != 28]
    return (round(fr[28], 4), round(fr[1], 4), kept,
            (e.r(19), e.r(24), e.mu.reg_read(UC_PPC_REG_1), e.mu.reg_read(UC_PPC_REG_LR)) == (e.am, data, SP0, 0x0BADBEE0))


def throw_checks(e, b, wr):
    """the throw's hit (0x02C2292C): its damage (THR_AT) and the damage its knockback is figured from (THK_AT)"""
    check('throw, nothing written: damage 10 in PATCHED and BASE, f2 - f31 / r19 / r24 / r1 / LR kept',
          (throw_run(e, PM.THR_AT, 0.0)[0::2], throw_run(b, PM.THR_AT, 0.0)[0]),
          ((10.0, True), 10.0))
    check('throw, nothing written: the knockback\'s damage 10 in both', (throw_run(e, PM.THK_AT, 10.0)[1:],
          throw_run(b, PM.THK_AT, 10.0)[1]), ((10.0, True, True), 10.0))
    wr(0x3F8, 1.5)
    check('throw: POWER_MUL left off throws (damage 10, the game sets it on objects itself)',
          throw_run(e, PM.THR_AT, 0.0)[0], 10.0)
    wr(0x3F8, 1.0)
    wr(0x3F9, 1.5)
    wr(0x3FA, 2.0)
    d = throw_run(e, PM.THR_AT, 0.0)
    check('throw: POWER_MUL_STATUS 1.5 x POWER_MUL_5TH 2 -> damage 30, registers kept', (d[0], d[2], d[3]),
          (30.0, True, True))
    k = throw_run(e, PM.THK_AT, 30.0)
    check('throw: the knockback\'s damage without the 5th (15), f28 still 30, f2 - f31 kept', k, (30.0, 15.0, True, True))
    wr(0x3FA, 0.0)
    check('throw: POWER_MUL_5TH 0 -> damage 0, the knockback\'s damage 0 (no division by 0)',
          (throw_run(e, PM.THR_AT, 0.0)[0], throw_run(e, PM.THK_AT, 0.0)[1]), (0.0, 0.0))
    e.setw(e.am, 0x10000000)
    wr2 = e.am
    e.setw(wr2 + 0x90, fbits(3.0))
    check('throw: a thrower whose AttackModule isn\'t the game\'s: damage as it is',
          (throw_run(e, PM.THR_AT, 0.0)[0], throw_run(e, PM.THK_AT, 10.0)[1]), (10.0, 10.0))
    e.setw(e.am, PM.AM_VT)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    patched, base = sys.argv[1:]
    s, _L = exe_checks(patched, base)
    damage_checks(patched, base, s)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
