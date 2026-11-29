#!/usr/bin/env python3
"""Cementoss v2.5 (the user's bug 38: the air tech didn't stop the knockback in game): runs the game's own code in
unicorn to show where a launched fighter's knockback speed lives and which MSC KineticModule ops reach it.

  python3 tools/cementoss_tech_kinetic_test.py RPX

- The hit's knockback (the fighter's damage event handler, 0x02E7BF50 - 0x02E7BFB4) is given to the kinetic energy
  with id 4 through 0x02C5474C(id, accessor, type 1, &speed, ...): it gets energy 4 (KineticModule vt +0x54), resets
  it (its vt +0x1C: type, speed) and turns it on (+0x18 = 1). Run here with a fake KineticModule whose energies log
  their calls: energy 4, reset with the speed, enabled.
- MSC KineticModule op 0x11 (set an energy's speed: what "speed x 0.3" did before v2.2) knows energies 0 - 3 only:
  energy 4 goes to the handler's assert and nothing is set (tools/kinetic_push_test.py, Sephiroth test 154).
- Op 0xC (energy 4: v2.2 - v2.4's "damage energy off") only clears the energy's enabled byte (+0x18), which the next
  knockback, and the damage energy's own handling, turn back on (0x02C5474C stores 1 again).
- Op 0x7 (energy 4) calls the energy's own clear-speed (its vt +0x24): what Smash 4's own tech does (Mario's MSC, the
  passive check func_801 -> `KineticModule(0x7, 0x4)` with ground correction 1), and what the tech does from v2.5.
The energies here are fakes (their vtables log which entry is called); the module handlers and 0x02C5474C are the
game's. Paired-single saves / loads (which unicorn can't run) are nops.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from unicorn.ppc_const import UC_PPC_REG_MSR  # noqa: E402
from kind_expand_test import Emu  # noqa: E402

FIGHTER_HANDLER = 0x02E79100
BASE_HANDLER = 0x02C510C4
DAMAGE_SET = 0x02C5474C
ASSERT = 0x032C4E20
FAILS = []


def check(what, got, want):
    ok = got == want
    print('%s %s: %r%s' % ('ok  ' if ok else 'FAIL', what, got, '' if ok else ' (want %r)' % (want,)))
    if not ok:
        FAILS.append(what)


def f2w(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def w2f(w):
    return struct.unpack('>f', struct.pack('>I', w))[0]


def main():
    e = Emu(sys.argv[1])
    e.mu.reg_write(UC_PPC_REG_MSR, e.mu.reg_read(UC_PPC_REG_MSR) | 0x2000)
    for lo, n in ((FIGHTER_HANDLER, 0x300), (BASE_HANDLER, 0x1000), (DAMAGE_SET, 0x30)):
        for i in range(n):
            a = lo + 4 * i
            if e.w(a) >> 26 in (4, 56, 57, 60, 61):
                e.setw(a, 0x60000000)
    log = []
    e.stub(ASSERT, lambda em: log.append(('assert', em.r(4))))
    energies = {}
    evt = e.alloc(0x100, b'\0')
    for o in range(0, 0x100, 4):                        # each energy vtable entry: a stub logging its offset
        f = e.alloc(8, b'\0')
        e.mu.mem_write(f, struct.pack('>II', 0x38600000, 0x4E800020))

        def cb(em, o=o):
            k = [i for i, a in energies.items() if a == em.r(3)]
            ent = ('vt', o, k[0] if k else None)
            if o == 0x1C:                               # reset(type, &speed)
                ent += (em.r(4), round(w2f(em.w(em.r(5))), 4), round(w2f(em.w(em.r(5) + 4)), 4))
            log.append(ent)
        e.stub(f, cb)
        e.setw(evt + o, f)
    for k in range(6):
        en = e.alloc(0x40, b'\0')
        e.setw(en + 0x1C, evt)
        energies[k] = en
    kvt = e.alloc(0x200, b'\0')
    get = e.alloc(8, b'\0')
    e.mu.mem_write(get, struct.pack('>II', 0x38600000, 0x4E800020))

    def get_energy(em):
        log.append(('get', em.r(4)))
        return energies.get(em.r(4), 0)
    e.stub(get, get_energy)
    for o in range(0, 0x200, 4):
        e.setw(kvt + o, get)
    km = e.alloc(0x200, b'\0')
    e.setw(km, kvt)
    acc = e.alloc(0x100, b'\0')
    e.setw(acc + 0x34, km)                              # the accessor's KineticModule
    e.setw(km + 4, acc)                                 # the module's owner (op 7 checks its first word's top bits)

    def msc(*words):
        args = e.alloc(0x40, b'\0')
        for i, w in enumerate(words):
            e.setw(args + 4 * i, w)
        frame = e.alloc(0x10, b'\0')
        e.setw(frame, args)
        e.setw(frame + 4, len(words))
        del log[:]
        e.call(FIGHTER_HANDLER, km, frame)
        return list(log)

    # the knockback: 0x02C5474C(4, accessor, 1, &speed, &out) as the damage handler calls it
    spd = e.alloc(0x10, b'\0')
    e.setw(spd, f2w(3.5))
    e.setw(spd + 4, f2w(2.25))
    out = e.alloc(0x20, b'\0')
    del log[:]
    e.setw(energies[4] + 0x18, 0)
    e.call(DAMAGE_SET, 4, acc, 1, spd, out)
    check('a hit\'s knockback goes to energy 4 (reset: type 1, the speed) and turns it on',
          [g for g in log if g[0] in ('get', 'vt')] + [('on', bytes(e.mu.mem_read(energies[4] + 0x18, 1))[0])],
          [('get', 4), ('vt', 0x1C, 4, 1, 3.5, 2.25), ('on', 1)])
    got = msc(0x11, 4, f2w(1.0), 0)
    check('op 0x11 on energy 4 (a speed set): the assert, nothing set',
          [g for g in got if g[0] in ('get', 'assert', 'vt')], [('assert', 0xA9)])
    got = msc(0xC, 4)
    check('op 0xC on energy 4 (v2.4: off): only its enabled byte cleared',
          ([g for g in got if g[0] in ('get', 'vt')], bytes(e.mu.mem_read(energies[4] + 0x18, 1))[0]), ([('get', 4)], 0))
    got = msc(0x7, 4)
    check('op 0x7 on energy 4 (Smash\'s own tech, v2.5\'s): the energy\'s clear-speed (its vt +0x24)',
          [g for g in got if g[0] in ('get', 'vt', 'assert')], [('get', 4), ('vt', 0x24, 4)])
    got = msc(0xE, 3, 6, f2w(1.74), 0, 0, 0, 0)
    check('op 0xE on energy 3 (the tech\'s push): its reset with (1.74, 0), type 6',
          [g for g in got if g[0] in ('get', 'vt', 'assert')], [('get', 3), ('vt', 0x1C, 3, 6, 1.74, 0.0)])
    print('%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
