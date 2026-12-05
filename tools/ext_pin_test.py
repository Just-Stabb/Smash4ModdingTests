#!/usr/bin/env python3
"""Unicorn test of the Extra hitbox extras fix (tools/ext_pin_cave.py, acmd_ext_cave.py PIN / ext_alloc) on a whole
executable, through the executable's own code:

  python3 tools/ext_pin_test.py EXE.rpx [EXE.rpx ...]

Each executable runs the same checks; the exit status is 1 when any fails. An executable without the fix (exe_v46z_ui10,
gkb21, cem18, ...) fails the long-lived checks (that is the bug); one with it (exe_v46z_ui11, gkb22, gkb22_cem16, gkb22_cem18) passes
them all. Code run, nothing stubbed:
- set_attack's slot hook (0x02C0874C -> hitbox_hold's hh_slotset -> acmd_ext's slot_set -> back), for every hitbox put
  in a slot (an Extra one or a plain one);
- acmd_ext's ext_record (the Extra commands' record step, as their handlers call it): the entry choice and the copy;
- the victim handler's hitstun store (0x02C25C88 -> hk_stun -> find_copy on the hit info's +0x44 copy of the slot);
- the victim handler's launch vector store (0x02C25BF0 - 0x02C25C04 -> hitbox_hold's hh_vec: HH_EXT[n] of an Extra
  hitbox, valid while acmd_ext's entry n is still that hitbox's).
The objects: 8 fighters (AttackModule of 10 slots) plus CPU copies of them (their own objects) and articles (7 slots),
each its own accessor / module / slots in a mapped heap, as in a match. The Extra hitboxes' HitstunMul tells them apart:
the hit's hitstun (knockback x 0.4) shows whose extras the hit found.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_ext_cave as C  # noqa: E402
import hitbox_hold_cave as H  # noqa: E402
import kind_expand as K  # noqa: E402
from acmd_ext_test import run, r32, w32, f2bits  # noqa: E402
from stage_slot_test import machine, RET  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_19,  # noqa: E402
                               UC_PPC_REG_26, UC_PPC_REG_27, UC_PPC_REG_28, UC_PPC_REG_30, UC_PPC_REG_FPR27,
                               UC_PPC_REG_FPR28)

HEAP, HEAP_SIZE = 0x50000000, 0x200000
PAR, EXT, HI, REC, STACK = 0x501F0000, 0x501F0100, 0x501F1000, 0x501F2000, 0x7F00E000
KB = 15                                 # every hit's knockback: plain hitstun 6.0


def lis_addi(hi, lo):
    return ((hi & 0xFFFF) << 16) + ((lo & 0xFFFF) - ((lo & 0x8000) << 1))


def btarget(at, w):
    off = w & 0x3FFFFFC
    return (at + off - (0x4000000 if off & 0x2000000 else 0)) & 0xFFFFFFFF


class Match:
    def __init__(self, exe):
        img = K.Image(exe)
        self.mu = mu = machine(exe)
        mu.mem_map(HEAP, HEAP_SIZE)
        a, _w, _h = C.build()
        self.ext_record = a.addr('ext_record')
        assert img.w(C.SLOT_SET) >> 26 == 18 and img.w(H.VEC_AT) >> 26 == 18, 'no acmd_ext / hitbox_hold hooks'
        hs = btarget(H.SLOTSET_AT, img.w(H.SLOTSET_AT))       # hh_slotset: li; mtctr; lis r11; addi r11 (hh_ext)
        self.hh_ext = lis_addi(img.w(hs + 8), img.w(hs + 12))
        self.objs = []
        self.free = HEAP

    def obj(self, nslot):
        """a fighter (10 slots) / an article (7): accessor, AttackModule, slots, WorkModule"""
        mu, at = self.mu, self.free
        self.free += 0x100 + 0x84 * 10 + 0x100
        acc, am, wm, slots = at, at + 0x60, at + 0xB0, at + 0x100
        w32(mu, acc + 0x50, am)
        w32(mu, acc + 0x28, wm)
        w32(mu, am + 0x3C, nslot)
        w32(mu, am + 0x40, slots)
        self.objs.append(acc)
        return acc

    def slot(self, acc, i):
        return r32(self.mu, r32(self.mu, acc + 0x50) + 0x40) + 0x84 * i

    def put(self, acc, i, bkb=KB, angle=361, bone=0):
        """set_attack: the hitbox's data in the slot, then its slot hook (hh_slotset -> slot_set -> back)"""
        mu, s = self.mu, self.slot(acc, i)
        mu.mem_write(s, b'\0' * 0x68)
        mu.mem_write(s + 0x18, struct.pack('>ff', 1.2, 6.0))
        mu.mem_write(s + 0x20, struct.pack('>4i', angle, 0, 0, bkb))
        w32(mu, s + 0x3C, bone)
        am = r32(mu, acc + 0x50)
        run(mu, H.SLOTSET_AT, H.SLOTSET_AT + 4, {UC_PPC_REG_26: s, UC_PPC_REG_28: am})

    def extra(self, acc, i, hs, bkb=KB, angle=361):
        """an Extra hitbox (HitstunMul hs): the hitbox, then ext_record with its extras"""
        self.put(acc, i, bkb, angle)
        w32(self.mu, PAR, i)
        self.mu.mem_write(EXT, struct.pack('>ffifif', hs, 0.0, 0, 0.0, 0, 0.0))
        run(self.mu, self.ext_record, RET, {UC_PPC_REG_3: acc, UC_PPC_REG_4: PAR, UC_PPC_REG_5: EXT})

    def pinned(self):
        """how many table entries a slot still holds (its tag TAG | n and the entry's check words)"""
        mu, n = self.mu, 0
        for k in range(C.ENTRIES):
            e = C.TABLE + C.ENTRY * k
            s = r32(mu, e)
            if not (HEAP <= s < HEAP + HEAP_SIZE):
                continue
            t = struct.unpack('>H', mu.mem_read(s + C.TAG_OFF, 2))[0]
            if t == (C.TAG | k) and all(r32(mu, e + x) == r32(mu, s + y) for x, y in
                                        ((4, 0x20), (8, 0x24), (0xC, 0x28), (0x10, 0x2C), (0x2C, 0x3C))):
                n += 1
        return n

    def tag(self, acc, i):
        return struct.unpack('>H', self.mu.mem_read(self.slot(acc, i) + C.TAG_OFF, 2))[0]

    def copy(self, acc, i):
        """the hit info's copy of the slot (0x02C21330's 0x68 bytes), as a hit of that hitbox holds it"""
        return bytes(self.mu.mem_read(self.slot(acc, i), 0x68))

    def hitstun(self, data, victim):
        """the victim handler's hitstun store with a hit info holding data: the hitstun (KB x 0.4, with extras)"""
        mu = self.mu
        mu.mem_write(HI + 0x44, data)
        mu.reg_write(UC_PPC_REG_FPR28, f2bits(KB * 0.4))
        run(mu, C.HIT_STUN, C.HIT_STUN + 4, {UC_PPC_REG_27: victim, UC_PPC_REG_28: HI, UC_PPC_REG_30: REC})
        return round(struct.unpack('>f', mu.mem_read(REC + 0x30, 4))[0], 3)

    def hit(self, acc, i, victim=None):
        return self.hitstun(self.copy(acc, i), victim or self.objs[-1])

    def hold(self, acc, i, mode):
        """Hitbox_Hold(i, mode) on an Extra hitbox: hh_mark's HH_EXT[n] = {slot, mode}"""
        n = self.tag(acc, i) & 0xFF
        assert self.tag(acc, i) >> 8 == 0xEC
        w32(self.mu, self.hh_ext + 8 * n, self.slot(acc, i))
        w32(self.mu, self.hh_ext + 8 * n + 4, mode)

    def vector(self, acc, i, x=0.414, y=0.0):
        """the victim's launch vector store (hh_vec) for a grounded victim hit by slot i: (x, y) as stored"""
        mu = self.mu
        mu.mem_write(HI + 0x44, self.copy(acc, i))
        mu.mem_write(STACK + 0xC, struct.pack('>ff', x, y))
        mu.reg_write(UC_PPC_REG_FPR27, f2bits(13.8))
        run(mu, 0x02C25BF0, 0x02C25C04, {UC_PPC_REG_1: STACK, UC_PPC_REG_28: HI, UC_PPC_REG_19: 0, UC_PPC_REG_30: REC})
        return tuple(round(v, 4) for v in struct.unpack('>ff', mu.mem_read(REC + 0xC, 8)))


def want_hs(hs):
    return round(KB * 0.4 * hs if hs > 0 else KB * 0.4 - hs, 3)


def tests(exe):
    fails = []

    def check(what, got, want):
        ok = got == want
        if not ok:
            fails.append(what)
        print('  %s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))

    m = Match(exe)
    fighters = [m.obj(10) for _ in range(8)]
    cpus = [m.obj(10) for _ in range(4)]            # CPU copies / same-kind fighters: their own objects
    articles = [m.obj(7) for _ in range(12)]
    victim = m.obj(10)
    # the others' multi-hits: 4 IDs per fighter / CPU copy, 2 per article (68 hitboxes out at once, re-issued in turn)
    others = [(o, i) for o in fighters[1:] + cpus for i in range(4, 8)] + [(o, i) for o in articles for i in (4, 5)]

    def spam(n, hs=2.0, start=0):
        """n Extra commands from the other objects' slots, in turn (each re-issues its hitbox: a multi-hit)"""
        for k in range(n):
            o, i = others[(start + k) % len(others)]
            m.extra(o, i, hs, bkb=30 + (start + k) % 50)

    # 1. the long-lived hitbox: fighter 0's ID 0, out the whole time; 300 Extra commands by everyone else; then it hits
    f0 = fighters[0]
    m.extra(f0, 0, -4.0)
    check('long-lived Extra hitbox (HitstunMul -4), hit at once: 10 frames', m.hit(f0, 0, victim), want_hs(-4.0))
    m.hold(f0, 0, 2)
    done = 0
    for n in (127, 128, 129, 300):
        spam(n - done, start=done)
        done = n
        check('... after %d other Extra commands (7 fighters, 4 CPU copies, 12 articles): still 10 frames' % n,
              m.hit(f0, 0, victim), want_hs(-4.0))
    check('... its Hitbox_Hold(0, 2) mark (HH_EXT[n]) still found: the launch held (0, 0)', m.vector(f0, 0),
          (0.0, 0.0))
    every = [m.hit(o, i, victim) for o, i in others]
    check('... and every other object\'s current Extra hitbox (%d) has its own extras (x2: 12 frames)' % len(others),
          sorted(set(every)), [want_hs(2.0)])

    # 2. many long-lived hitboxes at once (3 per fighter, 2 per article), then 500 Extra commands from 6 slots
    lived = [(f, i, -1.0 - (k % 7)) for k, (f, i) in enumerate((f, i) for f in fighters for i in range(1, 4))]
    lived += [(a, i, 0.25 * (2 + k % 9)) for k, (a, i) in enumerate((a, i) for a in articles for i in range(2))]
    for o, i, hs in lived:
        m.extra(o, i, hs)
    busy = [(o, i) for o in cpus[:2] for i in range(3)]
    for k in range(500):
        o, i = busy[k % len(busy)]
        m.extra(o, i, 3.0, bkb=40)
    got = [m.hit(o, i, victim) for o, i, _hs in lived]
    check('%d long-lived Extra hitboxes (fighters and articles) through 500 Extra commands: each its own extras'
          % len(lived), got, [want_hs(hs) for _o, _i, hs in lived])
    check('... fighter 0\'s first one too (848 Extra commands after it)', m.hit(f0, 0, victim),
          want_hs(-4.0))
    check('... the busy multi-hits: their latest extras', sorted(set(m.hit(o, i, victim) for o, i in busy)),
          [want_hs(3.0)])

    # 3. re-issued IDs: every hit keeps its own hitbox's extras, also hits still being handled after the re-issue (the
    #    long-lived ones above taken out first: plain hitboxes in their slots)
    for o2, i2, _hs in lived:
        m.put(o2, i2)
    o = fighters[5]
    copies = []
    for hs in (-1.0, -2.0, -3.0, 1.5, 2.5, -6.0):
        m.extra(o, 9, hs)
        copies.append(m.copy(o, 9))
        spam(5, start=7)
    check('a multi-hit re-issued 6 times (5 Extra commands between): each hit\'s own extras, read after the last',
          [m.hitstun(c, victim) for c in copies], [want_hs(h) for h in (-1.0, -2.0, -3.0, 1.5, 2.5, -6.0)])
    check('... and the slot\'s current hitbox: the last', m.hit(o, 9, victim), want_hs(-6.0))

    # 4. a plain hitbox on the same ID drops them (and its Hitbox_Hold mark); its entry is free again
    m.put(f0, 0)
    check('a plain hitbox on fighter 0\'s ID 0: tag 0, plain hitstun 6', (m.tag(f0, 0), m.hit(f0, 0, victim)),
          (0, 6.0))
    check('... its HH_EXT mark gone with it: the launch as the game', m.vector(f0, 0), (0.414, 0.0))
    m.put(o, 9)
    check('a plain hitbox on the re-issued ID: plain', m.hit(o, 9, victim), 6.0)
    spam(400, start=3)
    m.extra(f0, 0, -5.0)
    spam(300, start=11)
    check('entries freed by plain hitboxes are used again: a new long-lived one through 300 more', m.hit(f0, 0, victim),
          want_hs(-5.0))

    # 5. objects gone (their memory cleared: no tag): their entries are free again
    gone = [m.obj(10) for _ in range(5)]
    for g in gone:
        for i in range(10):
            m.extra(g, i, -2.0)
    for g in gone:
        m.mu.mem_write(m.slot(g, 0), b'\0' * 0x84 * 10)
    keep = [m.obj(10) for _ in range(5)]
    for g in keep:
        for i in range(10):
            m.extra(g, i, -3.0)
    spam(260, start=5)
    check('50 hitboxes of 5 objects cleared, 50 new long-lived ones (%d out): all keep their extras through 260 more'
          % m.pinned(),
          sorted(set(m.hit(g, i, victim) for g in keep for i in range(10))), [want_hs(-3.0)])
    check('... and fighter 0\'s', m.hit(f0, 0, victim), want_hs(-5.0))

    # 6. every entry held (128 live Extra hitboxes: more than a match has): the next in turn is taken (ui10's choice)
    for g in keep:
        for i in range(10):
            m.put(g, i)
    m.put(f0, 0)
    live = m.pinned()
    held = [(g, i) for g in [m.obj(10) for _ in range(13)] for i in range(10)][:C.ENTRIES - live]
    for k, (g, i) in enumerate(held):
        m.extra(g, i, -1.0 - (k % 5))
    out = held + others
    wants = [want_hs(-1.0 - (k % 5)) for k in range(len(held))] + [want_hs(2.0)] * len(others)
    before = [m.hit(g, i, victim) for g, i in out]
    check('%d + %d live Extra hitboxes (%d entries held), each its own extras' % (live, len(held), m.pinned()),
          before, wants)
    m.extra(f0, 0, -7.0)
    after = [m.hit(g, i, victim) for g, i in out]
    check('one more: it gets its extras (an entry is taken, no hang)', m.hit(f0, 0, victim), want_hs(-7.0))
    check('... exactly one of the 128 lost its (the one in turn), the rest kept',
          sum(1 for x, y in zip(before, after) if x != y), 1)
    return fails


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    bad = 0
    for exe in sys.argv[1:]:
        print(exe)
        f = tests(exe)
        print('%s: %s' % (os.path.basename(exe), 'all ok' if not f else '%d FAIL' % len(f)))
        bad += bool(f)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
