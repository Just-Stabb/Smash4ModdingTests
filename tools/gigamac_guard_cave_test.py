#!/usr/bin/env python3
"""GigaMac v14 / v15's guard point and catch cave (tools/gigamac_guard_cave.py) in unicorn, on fake fighters in the patched executable.

  python3 tools/gigamac_guard_cave_test.py PATCHED.rpx [BEFORE.rpx]

The game functions the cave calls are stubbed (recording their arguments): the ShieldModule's group init 0x0200C858
and group state 0x0200BD8C, the attacker AttackModule's vt +0x194 (hit data); Little Mac's own code past each hook
(0x02F0AF74, 0x02F0C278, 0x02F0C538) is a stub that records it was reached (the hooks' fall-through).
Checked:
- words: the patched file has every word, the hooks' words in BEFORE are Little Mac's, no relocation on a hooked word,
  his vtable 0x10138058's slots 0 / 42 / 43 name the hooked words, the region is free in BEFORE;
- setup (slot 0, entered at its first word): kind 0x49: Little Mac's setup runs first with the slot's r3 / r4 / r5,
  then group 2 is built (0x0200C858(M, desc, 2); desc: the shapes, 3, bytes 0 0 0 1; each shape's points, radius,
  joint, type 2) and its 3 shapes switched off (0x0200BD8C(M, 0 / 1 / 2, 0, 2)), the setup's r3 returned, the
  non-volatile registers and the stack kept; kind 0x49 without a ShieldModule: only Little Mac's setup; Little Mac
  (0x29), his Final Smash Giga Mac (0x3C), Kirby (0x1): only Little Mac's setup (r0 = the caller's LR, as his first
  word leaves it), nothing built;
- slot 42 (0x02F0C274): kind 0x49, group 2: float 0x01000006 = the damage, 0x01000007 = the hit data's +0x34 (1.0
  with no hit data / no AttackModule), flag 0x21000010 on, the other floats / flags untouched, registers kept, Little
  Mac's code not reached; group 1 / group 0 / kind 0x29: Little Mac's code reached with r1 - 0x40 (the replaced stwu)
  and nothing written;
- slot 43 (0x02F0C534): kind 0x49 in 0x160 or (v15) 0x15E with 0x21000010 on: 0 and message +8 |= 1, Little Mac's
  code not reached; without the flag, in another status (0x15F, 0x153), or kind 0x29: Little Mac's code reached with
  r1 - 0x70, the message untouched (0x15F not on an executable with v24's step 10c: gigamac_guard_hold_cave_test.py);
- slot 38 (v15, 0x02F0CF04): kind 0x49 in 0x160, event 8 with TargetStatus 0x3F: 0, the event's +0x18 = 1 (accepted),
  +0x1C = 0x1A (ThrowN), flag 0x21000011 on (the other flags kept), registers and stack kept; another event (4, 0xF),
  TargetStatus (0xBD), status (0x15E, 0x35: the common handler's own), or kind (0x29, 0x3C): 1 (the stub's), the event
  and the flags untouched.
Exit 1 on a failure.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gigamac_guard_cave as C  # noqa: E402
import gigamac_guard_hold_cave as HOLD  # noqa: E402
import kind_expand as K  # noqa: E402
from kind_expand_test import Emu, REGS, STACK  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_MSR, UC_PPC_REG_0, UC_PPC_REG_LR  # noqa: E402

FAILS = []
LM_SETUP_BODY, LM_S42_BODY, LM_S43_BODY = C.SETUP_HOOK + 4, C.SLOT42_HOOK + 4, C.SLOT43_HOOK + 4
SP0 = STACK + 0xF0000


def check(what, got, want):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    return ok


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def bitsf(w):
    return round(struct.unpack('>f', struct.pack('>I', w))[0], 4)


class Run(Emu):
    def __init__(self, path):
        super().__init__(path)
        self.calls = []
        self.hitdata = 0
        self.stub(C.GROUP_INIT, lambda e: e.rec('init', 3, 4, 5))
        self.stub(C.GROUP_STATE, lambda e: e.rec('state', 3, 4, 5, 6))
        self.stub(LM_SETUP_BODY, self.lm_setup)
        self.stub(LM_S42_BODY, lambda e: e.rec('lm42', 1, 3, 4, 5))
        self.stub(LM_S43_BODY, lambda e: (e.rec('lm43', 1, 3, 4, 5), 0x77)[1])
        self.am_fn = self.alloc(4)
        self.stub(self.am_fn, lambda e: (e.rec('hitdata', 3, 4, 5), e.hitdata)[1])

    def lm_setup(self, e):
        self.calls.append(('lm_setup', self.r(3), self.r(4), self.r(5), self.mu.reg_read(UC_PPC_REG_0)))
        return 0x1234

    def rec(self, name, *regs):
        self.calls.append((name,) + tuple(self.r(i) for i in regs))

    def run(self, fn, *args):
        self.calls = []
        for i in range(14, 32):
            self.mu.reg_write(REGS[i], 0x5A5A0000 + i)
        self.mu.reg_write(UC_PPC_REG_MSR, self.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)     # FP on
        r = self.call(fn, *args)
        kept = all(self.r(i) == 0x5A5A0000 + i for i in range(14, 32))
        return r, kept, self.mu.reg_read(UC_PPC_REG_1) - SP0

    def fighter(self, kind, status=C.STATUS, shield=True):
        f = self.alloc(0x80, b'\0')
        acc = self.alloc(0x7400, b'\0')
        self.setw(f + C.KIND_AT, kind)
        self.setw(f + C.ACC, acc)
        st = self.alloc(0x80, b'\0')
        self.setw(acc + C.STATUS_MOD, st)
        self.setw(st + 0x48, status)
        wm, cats, sw = self.alloc(0x20, b'\0'), self.alloc(0x40, b'\0'), self.alloc(0x20, b'\0')
        floats, flags = self.alloc(0x40), self.alloc(0x10)
        self.setw(wm + 8, cats)
        self.setw(cats + 4, sw)
        self.setw(sw + 4, floats)
        self.setw(sw + 0x14, flags)
        self.setw(acc + C.WORK, wm)
        for i in range(16):
            self.setw(floats + 4 * i, fbits(100.0 + i))
        self.setw(flags, 0x0000C00F)
        self.setw(flags + 4, 0x12345678)
        m = 0
        if shield:
            m = self.alloc(0x50, b'\0')
            self.setw(acc + C.SHIELD, m)
        return dict(f=f, acc=acc, m=m, floats=floats, flags=flags, st=st)

    def floats(self, fk):
        return [bitsf(self.w(fk['floats'] + 4 * i)) for i in range(16)]

    def flagw(self, fk):
        return self.w(fk['flags']), self.w(fk['flags'] + 4)

    def message(self, damage=12.5, group=2, am=True, hid=3, part=1):
        msg = self.alloc(0x40, b'\0')
        rec = self.alloc(0x40, b'\0')
        self.mu.mem_write(rec + 0x26, bytes([hid]))
        self.mu.mem_write(rec + 0x29, bytes([part]))
        a = 0
        if am:
            a = self.alloc(0x10, b'\0')
            vt = self.alloc(0x200, b'\0')
            self.setw(a, vt)
            self.setw(vt + 0x194, self.am_fn)
        self.setw(msg + 8, a)
        self.setw(msg + 0xC, fbits(damage))
        self.setw(msg + 0x10, rec)
        self.setw(msg + 0x14, group)
        return msg


def words_checks(patched, before):
    p = C.patches()
    pimg = K.Image(patched)
    if HOLD.patched(pimg.w):  # v24's step 10c rewrote v15's `bne s43_lm` (gigamac_guard_hold_cave_test.py checks it)
        hold = HOLD.patches()
        p = {a: w for a, w in p.items() if not (a in hold and pimg.w(a) == hold[a][1])}
    import gigamac_uspec_cave as U
    if U.present(pimg.w):  # v27 re-pointed v15's slot-38 `bne s38_one` to its uh_s38 (0x162 accepted too)
        import line_test_cave as LT
        at = U._guard()[0]
        p = {a: w for a, w in p.items() if a != at}
        check('v27 (gigamac_uspec): slot 38\'s bne s38_one now a bne into its region (uh_s38)',
              (pimg.w(at) >> 26, U.CAVE <= LT.bcdecode(at, pimg.w(at)) < U.LIMIT), (16, True))
    check('the patched executable has every word', [hex(a) for a, w in sorted(p.items()) if pimg.w(a) != w][:4], [])
    check('its vtable slots 0 / 42 / 43 / 38 name the hooked words',
          [hex(pimg.w(C.VTABLE + 0xC + 8 * s)) for s in (0, 42, 43, 38)],
          [hex(C.SETUP_HOOK), hex(C.SLOT42_HOOK), hex(C.SLOT43_HOOK), hex(C.SLOT38_HOOK)])
    if before:
        img = K.Image(before)
        check('the hooks\' words in BEFORE are Little Mac\'s', [hex(img.w(a)) for a in sorted(C.ORIGINAL)],
              [hex(C.ORIGINAL[a]) for a in sorted(C.ORIGINAL)])
        check('no relocation on a hooked word', [hex(a) for a in C.ORIGINAL if a in img.relocs()], [])

        def w0(a):
            try:
                return img.w(a)
            except KeyError:
                return 0
        check('the region is free in BEFORE', [hex(a) for a in range(C.CAVE, C.LIMIT, 4) if w0(a)][:4], [])


def setup_checks(e):
    labels = C.build()[1]
    fk = e.fighter(C.KIND)
    r, kept, sp = e.run(C.SETUP_HOOK, 0xAAAA0003, fk['f'], 0xAAAA0005)
    names = [c[0] for c in e.calls]
    check('setup 0x49: Little Mac\'s setup, the group, its 3 shapes off', names,
          ['lm_setup', 'init', 'state', 'state', 'state'])
    check('setup 0x49: Little Mac\'s setup gets the slot\'s r3 / r4 / r5', e.calls[0][1:4],
          (0xAAAA0003, fk['f'], 0xAAAA0005))
    desc = labels['desc']
    check('setup 0x49: 0x0200C858(M, desc, 2)', e.calls[1][1:], (fk['m'], desc, 2))
    check('setup 0x49: 0x0200BD8C(M, shape, 0, 2) for 0 / 1 / 2', [c[1:] for c in e.calls[2:]],
          [(fk['m'], i, 0, 2) for i in range(3)])
    check('setup 0x49: r3 = Little Mac\'s setup\'s, registers and stack kept', (r, kept, sp), (0x1234, True, 0))
    d = [e.w(desc + 4 * i) for i in range(3)]
    check('the desc: the shapes, 3, bytes 0 0 0 1', d, [labels['shapes'], 3, 0x00000001])
    for i, s in enumerate(C.SHAPES):
        a = labels['shapes'] + 0x20 * i
        got = [bitsf(e.w(a + 4 * j)) for j in range(7)] + [e.w(a + 0x1C) >> 16, (e.w(a + 0x1C) >> 8) & 0xFF]
        want = [round(v, 4) for v in s['p1'] + s['p2'] + (s['radius'],)] + [s['joint'], 2]
        check('shape %d: p1 / p2 / radius / joint / capsule' % i, got, want)
    fk = e.fighter(C.KIND, shield=False)
    e.run(C.SETUP_HOOK, 3, fk['f'], 5)
    check('setup 0x49 without a ShieldModule: Little Mac\'s setup only', [c[0] for c in e.calls], ['lm_setup'])
    for kind in (0x29, 0x3C, 0x1):
        fk = e.fighter(kind)
        e.mu.reg_write(UC_PPC_REG_LR, 0)
        r, kept, sp = e.run(C.SETUP_HOOK, 0xAAAA0003, fk['f'], 0xAAAA0005)
        got = [(c[0],) + c[1:] for c in e.calls]
        from kind_expand_test import RET
        check('setup kind 0x%X: Little Mac\'s setup only, r0 = the caller\'s LR' % kind, got,
              [('lm_setup', 0xAAAA0003, fk['f'], 0xAAAA0005, RET)])


def slot42_checks(e):
    fk = e.fighter(C.KIND)
    hd = e.alloc(0x80, b'\0')
    e.setw(hd + 0x34, fbits(1.5))
    e.hitdata = hd
    msg = e.message(damage=12.5, group=2)
    before = e.floats(fk)
    r, kept, sp = e.run(C.SLOT42_HOOK, 0, fk['f'], msg)
    after = e.floats(fk)
    check('slot 42, group 2: the hit data asked (id 3, part 1)', [c[0] for c in e.calls] + [e.calls[0][2:]],
          ['hitdata', (3, 1)])
    check('slot 42, group 2: float 6 = damage, 7 = its hitlag multiplier', after[6:8], [12.5, 1.5])
    check('slot 42, group 2: the other floats untouched', after[:6] + after[8:], before[:6] + before[8:])
    check('slot 42, group 2: flag 0x21000010 on, the rest kept', e.flagw(fk), (0x0001C00F, 0x12345678))
    check('slot 42, group 2: registers and stack kept', (kept, sp), (True, 0))
    for am, hdv, what in ((True, 0, 'no hit data'), (False, 0, 'no AttackModule')):
        fk = e.fighter(C.KIND)
        e.hitdata = hdv
        e.run(C.SLOT42_HOOK, 0, fk['f'], e.message(damage=7.0, group=2, am=am))
        check('slot 42, group 2, %s: multiplier 1.0, flag on' % what, (e.floats(fk)[6:8], e.flagw(fk)[0]),
              ([7.0, 1.0], 0x0001C00F))
    for kind, group, what in ((C.KIND, 1, 'group 1'), (C.KIND, 0, 'group 0'), (0x29, 2, 'Little Mac, group 2')):
        fk = e.fighter(kind)
        e.hitdata = hd
        msg = e.message(group=group)
        before = e.floats(fk)
        r, kept, sp = e.run(C.SLOT42_HOOK, 0, fk['f'], msg)
        check('slot 42, %s: Little Mac\'s code (r1 - 0x40), nothing written' % what,
              ([c[0] for c in e.calls], e.calls[0][1] - SP0 if e.calls else None, e.floats(fk) == before,
               e.flagw(fk)), (['lm42'], -0x40, True, (0x0000C00F, 0x12345678)))


def slot43_checks(e):
    fk = e.fighter(C.KIND)
    e.setw(fk['flags'], 0x0001C00F)
    msg = e.message()
    b8 = bytes(e.mu.mem_read(msg + 8, 1))[0]
    r, kept, sp = e.run(C.SLOT43_HOOK, 0, fk['f'], msg)
    check('slot 43, 0x49 in 0x160 with the flag: 0, handled bit, not Little Mac\'s code',
          (r, bytes(e.mu.mem_read(msg + 8, 1))[0], [c[0] for c in e.calls], kept, sp), (0, b8 | 1, [], True, 0))
    fk = e.fighter(C.KIND, status=C.LEAP)
    e.setw(fk['flags'], 0x0001C00F)
    msg = e.message()
    b8 = bytes(e.mu.mem_read(msg + 8, 1))[0]
    r, kept, sp = e.run(C.SLOT43_HOOK, 0, fk['f'], msg)
    check('slot 43, 0x49 in 0x15E (the leap, v15) with the flag: 0, handled bit, not Little Mac\'s code',
          (r, bytes(e.mu.mem_read(msg + 8, 1))[0], [c[0] for c in e.calls], kept, sp), (0, b8 | 1, [], True, 0))
    cases = [(C.KIND, C.STATUS, 0x0000C00F, 'no flag'), (C.KIND, 0x15F, 0x0001C00F, 'status 0x15F'),
             (C.KIND, 0x153, 0x0001C00F, 'status 0x153'), (0x29, C.STATUS, 0x0001C00F, 'Little Mac')]
    if HOLD.patched(e.w):     # v24's step 10c answers 0x15F too: tools/gigamac_guard_hold_cave_test.py checks it
        print('note: v24\'s guard hold (GMH1) is in this executable: 0x15F left to gigamac_guard_hold_cave_test.py')
        cases = [c for c in cases if c[1] != 0x15F]
    for kind, status, flag, what in cases:
        fk = e.fighter(kind, status=status)
        e.setw(fk['flags'], flag)
        msg = e.message()
        word = e.w(msg + 8)
        r, kept, sp = e.run(C.SLOT43_HOOK, 0, fk['f'], msg)
        check('slot 43, %s: Little Mac\'s code (r1 - 0x70), message untouched' % what,
              ([c[0] for c in e.calls], e.calls[0][1] - SP0 if e.calls else None, e.w(msg + 8) == word, r),
              (['lm43'], -0x70, True, 0x77))


def event(e, kind=8, target=0x3F):
    ev = e.alloc(0x40, b'\0')
    e.setw(ev + 8, kind)
    e.setw(ev + 0x10, 0x10000123)
    e.setw(ev + 0x1C, 0xFFFFFFFF)
    e.setw(ev + 0x20, target)
    return ev


def slot38_checks(e):
    fk = e.fighter(C.KIND)
    ev = event(e)
    r, kept, sp = e.run(C.SLOT38_HOOK, 0, fk['f'], ev)
    check('slot 38, 0x49 in 0x160, event 8, TargetStatus 0x3F: 0 (handled), accepted, held at ThrowN',
          (r, bytes(e.mu.mem_read(ev + 0x18, 1))[0], e.w(ev + 0x1C), e.w(ev + 8), e.w(ev + 0x20)),
          (0, 1, 0x1A, 8, 0x3F))
    check('slot 38, accepted: flag 0x21000011 on, the rest kept', e.flagw(fk), (0x0002C00F, 0x12345678))
    check('slot 38, accepted: registers and stack kept, nothing called', (kept, sp, e.calls), (True, 0, []))
    for kind, status, evk, target, what in ((C.KIND, C.STATUS, 4, 0x3F, 'event 4'),
                                            (C.KIND, C.STATUS, 0xF, 0x3F, 'event 0xF'),
                                            (C.KIND, C.STATUS, 8, 0xBD, 'TargetStatus 0xBD'),
                                            (C.KIND, C.LEAP, 8, 0x3F, 'status 0x15E'),
                                            (C.KIND, 0x35, 8, 0x3F, 'status 0x35 (Catch: the common handler)'),
                                            (0x29, C.STATUS, 8, 0x3F, 'Little Mac'),
                                            (0x3C, C.STATUS, 8, 0x3F, 'Giga Mac (Final Smash)')):
        fk = e.fighter(kind, status=status)
        ev = event(e, evk, target)
        before = bytes(e.mu.mem_read(ev, 0x40))
        r, kept, sp = e.run(C.SLOT38_HOOK, 0, fk['f'], ev)
        check('slot 38, %s: 1 (the stub\'s), the event and the flags untouched' % what,
              (r, bytes(e.mu.mem_read(ev, 0x40)) == before, e.flagw(fk), kept, sp),
              (1, True, (0x0000C00F, 0x12345678), True, 0))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    patched = sys.argv[1]
    before = sys.argv[2] if len(sys.argv) > 2 else None
    words_checks(patched, before)
    e = Run(patched)
    setup_checks(e)
    slot42_checks(e)
    slot43_checks(e)
    slot38_checks(e)
    print('%d failure(s)' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
