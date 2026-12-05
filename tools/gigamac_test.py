#!/usr/bin/env python3
"""GigaMac v3's executable in unicorn: Giga Mac as kind 0x49 (character id 67), Kirby's copy of him, and the KO / rebirth
paths that turned v2's Giga Mac (kind 0x3C) back into Little Mac, on the built executable and the one it was built on.

  python3 tools/gigamac_test.py PATCHED.rpx BASE.rpx [--db ui_character_db.bin] [--args STEP.args ...]

PATCHED = tools/gigamac_exe_build.py's cross_f.rpx; BASE = what it was built on (gkb23_cem18 + status trail, 0dd953f0).
--db: the ui_character_db.bin the data side built (tools/gigamac_data.py; else a fake one: id i at position i, the new
kinds, then the 23 special ids). --args: the build's step argument files: every word that differs between the two files
must be one of theirs.

What it checks:
- the words: only the build's differ (with --args); no relocation on any in-place word the build changed (but kind_expand's
  own, which its own test checks); the copy cave is idempotent (nothing to do on PATCHED);
- character id -> UI name (0x0293DCCC): 67 -> "Gigamac" (null before), ids 59-66 and every other id as before;
- kind -> character id (0x0309FE50) on the database: kind 0x49 -> 67 (on both: the database row decides), with --db
  Little Mac 39, kind 0x3C 0xFF (not on the select screen: the Final Smash's transformation again), every other kind as before;
- the random-select set (0x02FFB610): positions 0 - 0x51 + 8 (position 67 Giga Mac included);
- the save records (0x02A53C54): position 67 a record of its own in kind_expand.py's region, the vanilla entries after
  the new ids their old records;
- Kirby's copy (the game's own code from each hook to its decision, every kind 0x00-0x5F): 0x49 granted as Little
  Mac's 0x29, the marker 0x49, his slot's copy resources by Little Mac's row, his own Kirby-copy voice bank; 0x3C
  (the transformation) refused again as vanilla; Cementoss 0x48 granted as Mario's 3, marker 0x48
  (kirby_cem_copy_cave.py, chained after this cave); Supamario / Hero / Sephiroth as before; every other kind as on
  BASE;
- the KO / rebirth paths (fighter entry): the rebirth request 0x02E44B44's choice at 0x02E44B8C (kinds 0x3A-0x3D:
  0x14ED = 2, the transformation's revert; any other: the normal rebirth) and the entry state machine's state 2 at
  0x02E46240 (kinds 0x3A-0x3D swap the entry's +0x10 / +0x14 kinds: Giga Mac -> Little Mac, v2's bug (a); any other:
  state 4, the normal rebirth): kind 0x49 the normal path on both, 0x3C the transformation's; and his vl load case
  loading Little Mac's vl (his base: Kirby's Little Mac copy reads it).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import gigamac_copy_cave as C  # noqa: E402
from kind_expand_test import Emu, stale_relocs, REGS  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_LR  # noqa: E402

KIND, UID, NAME = 0x49, 67, 'Gigamac'
N_NEW = 9                        # ids 59-67
fails = 0


def check(what, got, want):
    global fails
    ok = got == want
    fails += not ok
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    return ok


def words_of(path):
    import rpx_patch as R
    d, _o, _e, secs = R.load(path)
    out = {}
    for s in secs:
        if s[1] == 1 and s[3] and s[5]:
            data = bytes(R.section_data(d, s))
            for o in range(0, len(data) - 3, 4):
                out[s[3] + o] = struct.unpack('>I', data[o:o + 4])[0]
    return out


def db_entries(path):
    """[(id, kind, is_fighter)] by position"""
    if path:
        import s4param
        items = s4param.parse(open(path, 'rb').read())
        g = [it for it in items if isinstance(it, list) and it[0] == 'group'][0]
        return [(e[0][1], e[6][1], e[5][1]) for e in g[2]]
    ents = [(0, 0, 0)] + [(i, i - 1, 1) for i in range(1, 59)]
    ents += [(59 + j, 0x41 + j, 1) for j in range(N_NEW)]
    return ents + [(200 + j, 0, 0) for j in range(23)]


def fake_db(E, ents):
    arr = E.alloc(0x4C * len(ents), b'\0')
    for i, (cid, kind, fighter) in enumerate(ents):
        e = arr + 0x4C * i
        E.mu.mem_write(e + 3, bytes([cid & 0xFF]))
        E.setw(e + 0xC, fighter)
        E.setw(e + 0x10, kind)
    inner = E.alloc(0x10, b'\0')
    E.setw(inner + 8, len(ents))
    E.setw(inner + 0xC, arr)
    db = E.alloc(4, b'\0')
    E.setw(db, inner)
    return db


def random_set(path, ents):
    """the random-select set 0x02FFB610 builds: the positions whose bit it sets"""
    E = Emu(path)
    db = fake_db(E, ents)
    E.setw(0x102F7188, db)
    E.setw(0x1034069C, E.alloc(0x40, b'\0'))

    def init(E_):
        E_.mu.mem_write(E_.r(3), b'\0' * 12)
    E.stub(0x0301CAE8, init)
    E.stub(0x0309FB24, lambda E_: ents[E_.r(4)][0] if E_.r(4) < len(ents) else 0xFF)   # position -> id
    E.stub(0x0301BA44, lambda E_: 1)          # available
    E.stub(0x0293C40C, lambda E_: 1)          # the mask
    E.stub(0x030A04C0, lambda E_: 0)          # not a Mii
    E.stub(0x030A0EFC, lambda E_: 95)         # the bit it clears after the loop (none of the database's)
    obj = E.alloc(0x100, b'\0')
    E.call(0x02FFB610, obj)
    bits = bytes(E.mu.mem_read(obj + 0x98, 12))
    return [i for i in range(96) if struct.unpack('>I', bits[4 * (i >> 5):4 * (i >> 5) + 4])[0] >> (i & 31) & 1]


def records(path, count, idx):
    E = Emu(path)
    E.stub(0x03374578, lambda E_: E_.alloc(E_.r(3), b'\0'))
    arr = E.alloc(8, b'\0')
    E.setw(arr, 0x61000000)
    E.setw(arr + 4, count)
    return [E.call(K.SAVE_RECORD_GET, arr, i) for i in idx]


class Runner:
    """an executable in unicorn, run from an address until one of `stops` (each stop hooked once)"""

    def __init__(self, path):
        self.E = Emu(path)
        self.stops = set()
        self.hooked = set()
        self.hit = None
        self.calls = []
        for fn in (0x02EA6BC4, 0x02EA5D64):
            self.E.stub(fn, lambda E_, fn=fn: self.calls.append((fn, E_.r(3), E_.r(4))))
        self.obj = self.E.alloc(0x8000, b'\0')
        self.ints = self.E.alloc(0x400, b'\0')

    def run(self, at, regs, stops, count=400):
        for x in stops:
            if x not in self.hooked:
                self.hooked.add(x)

                def cb(mu, addr, size, ud):
                    if addr in self.stops:
                        self.hit = addr
                        mu.emu_stop()
                self.E.mu.hook_add(UC_HOOK_CODE, cb, None, x, x)
        self.stops, self.hit = set(stops), None
        self.E.mu.reg_write(UC_PPC_REG_1, 0x70000000 + 0xF0000)
        self.E.mu.reg_write(UC_PPC_REG_LR, 0x01000000)
        for r, v in regs.items():
            self.E.mu.reg_write(REGS[r], v & 0xFFFFFFFF)
        self.E.mu.emu_start(at, 0x01000000, count=count)
        return self.hit

    def grant(self, kind):
        """copy_grant from its map to its bound: (granted?, r28), then its store: (+0x290, +0x280)"""
        hit = self.run(C.HOOK_GRANT, {6: kind, 26: self.obj, 28: 0xDEAD, 7: self.ints, 0: 0x1234}, (0x02EFCDD0, 0x02EFD0E8))
        r28 = self.E.r(28)
        self.E.setw(0x70000000 + 0xF0000 + 0x6C, 0)
        if hit != 0x02EFCDD0:
            return False, r28, None
        self.E.setw(self.ints + 0x280, 0x5555)
        self.E.setw(self.ints + 0x290, 0x6666)
        self.run(C.HOOK_STORE, {7: self.ints, 28: r28, 6: self.obj}, (C.HOOK_STORE + 8,))
        return True, r28, (self.E.w(self.ints + 0x290), self.E.w(self.ints + 0x280))

    RES = ((0x030C46A8, 28, 0x030C46D0, 0x030C4D14), (0x030C5254, 16, 0x030C5274, 0x030C5BA8),
           (0x030C5BD0, 23, 0x030C5BE4, 0x030C5ECC))

    def res(self, hook, kind):
        h, reg, ok, skip = [x for x in self.RES if x[0] == hook][0]
        hit = self.run(hook, {4: kind, reg: 0xDEAD, 5: 0, 6: 0, 7: 0}, (ok, skip))
        return (hit == ok, self.E.r(reg) if hit == ok else None)

    def voice(self, kind):
        return self.run(0x030C0FF0, {29: kind}, (0x030C1000, 0x030C104C)) == 0x030C1000

    def rebirth(self, kind):
        """0x02E44B8C (the rebirth request's choice): the entry's +0x14ED"""
        e = self.obj
        self.E.mu.mem_write(e, b'\0' * 0x1600)
        self.E.mu.mem_write(e + 0x14E9, b'\0')                  # the active index 0: +0x10
        self.E.setw(e + 0x10, kind)
        self.E.setw(e + 0x14, 0x29)
        self.E.mu.mem_write(e + 0x14F4, b'\0')                  # not a stamina / life KO
        hit = self.run(0x02E44B8C, {30: e, 31: 0}, (0x02E44BB4, 0x02E44BC8))
        return {0x02E44BB4: 'transformation (+0x14ED = 2)', 0x02E44BC8: 'normal rebirth'}.get(hit, hit)

    def pairing(self, kind):
        """0x02E45670 (the entry set-up's transformation pairs): (+0x14EE, +0x14) after it"""
        e = self.obj
        self.E.mu.mem_write(e, b'\0' * 0x1600)
        self.E.setw(e + 0x10, kind)
        self.E.setw(e + 0x14, 0x7777)
        for fp in (0x02E45678, 0x02E45684):     # its lfs / stfs of +0x1528 (no FPU here): nop in this test's copy
            self.E.setw(fp, 0x60000000)
        self.run(0x02E45670, {31: e, 1: 0x70000000 + 0xF0000}, (0x02E456B0, 0x02E456E0, 0x02E45790))
        return self.E.mu.mem_read(e + 0x14EE, 1)[0], self.E.w(e + 0x14)

    def state2(self, kind):
        """0x02E46240 (the entry state machine, state 2): does it swap +0x10 / +0x14?"""
        e = self.obj
        self.E.mu.mem_write(e, b'\0' * 0x1600)
        self.E.setw(e + 0x10, kind)
        self.E.setw(e + 0x14, 0x29)
        hit = self.run(0x02E46240, {28: e}, (0x02E4625C, 0x02E4628C))
        return {0x02E4625C: 'swaps +0x10 / +0x14 (back to the other kind)', 0x02E4628C: 'state 4 (normal)'}.get(hit, hit)


def kirby_copy(patched, original):
    print('# Kirby\'s copy (copy_grant, the copy resources, the voice bank)')
    P, O = Runner(patched), Runner(original)
    kinds = range(0x60)
    gp, go = {k: P.grant(k) for k in kinds}, {k: O.grant(k) for k in kinds}
    check('copy_grant: kind 0x49 granted as Little Mac\'s 0x29, int 0x100000A4 = 0x29, the marker 0x100000A0 = 0x49',
          gp[KIND], (True, 0x29, (0x29, KIND)))
    check('before: kind 0x49 refused (the bound 0x3A)', go[KIND][0], False)
    check('Cementoss 0x48: Mario\'s copy 3, marker 0x48 (kirby_cem_copy_cave.py)', gp[0x48], (True, 3, (3, 0x48)))
    check('every other kind 0x00-0x5F but 0x48 / 0x49: the same on both', [hex(k) for k in kinds
                                                                           if k not in (0x48, KIND) and gp[k] != go[k]], [])
    check('Giga Bowser 0x3A, Wario-Man 0x3B, the transformation Giga Mac 0x3C, Mega Lucario 0x3D: refused',
          [gp[k][0] for k in (0x3A, 0x3B, 0x3C, 0x3D)], [False] * 4)
    check('Supamario / Hero / Sephiroth: 0x41 -> 3 marker 1, 0x45 / 0x42 -> 0x2C markers 2 / 3',
          [gp[k] for k in (0x41, 0x45, 0x42)], [(True, 3, (3, 1)), (True, 0x2C, (0x2C, 2)), (True, 0x2C, (0x2C, 3))])
    check('Little Mac 0x29 -> 0x29, marker 0', gp[0x29], (True, 0x29, (0x29, 0)))
    check('Kirby himself (8): refused', gp[8][0], False)
    res_kind = C.copy_state(K.Image(original).w)['res_kind']
    for hook, reg, _ok, _sk in Runner.RES:
        rp, ro = {k: P.res(hook, k) for k in kinds}, {k: O.res(hook, k) for k in kinds}
        check('copy resources 0x%08X (r%d): kind 0x49 by Little Mac\'s row (0x29); skipped before' % (hook, reg),
              (rp[KIND], ro[KIND]), ((True, 0x29), (False, None)))
        check('copy resources 0x%08X: every other kind but 0x48 the same on both' % hook,
              [hex(k) for k in kinds if k not in (0x48, KIND) and rp[k] != ro[k]], [])
        if hook == 0x030C46A8:
            P.res(hook, KIND)
            check('the loader keeps the real kind (0x49) for kirby_copy_new_cave.py\'s name swaps', P.E.w(res_kind), KIND)
    vp, vo = {k: P.voice(k) for k in kinds}, {k: O.voice(k) for k in kinds}
    check('Kirby-copy voice bank: kind 0x49\'s loads (snd_se_vc_Kirby_copy_Gigamac); not before', (vp[KIND], vo[KIND]),
          (True, False))
    check('Kirby-copy voice bank: every other kind the same on both', [hex(k) for k in kinds
                                                                       if k != KIND and vp[k] != vo[k]], [])
    check('the copy list: one row, then the end', [P.E.w(C.LIST_AT + 4 * i) for i in range(5)], C.copy_list_words())

    print('# KO / rebirth (fighter entry)')
    check('entry set-up 0x02E45670: Little Mac 0x29 pairs with 0x3C (+0x14EE 0x5C: his Final Smash transforms)',
          P.pairing(0x29), (0x5C, 0x3C))
    check('entry set-up 0x02E45670: kind 0x49 no transformation (+0x14EE 0, +0x14 untouched), as Cementoss 0x48',
          (P.pairing(KIND), P.pairing(0x48)), ((0, 0x7777), (0, 0x7777)))
    for k in (KIND, 0x3C, 0x29, 0x48):
        want = 'transformation (+0x14ED = 2)' if k == 0x3C else 'normal rebirth'
        check('rebirth request 0x02E44B8C, kind 0x%X: %s (patched; base the same)' % (k, want),
              (P.rebirth(k), O.rebirth(k)), (want, want))
        want = 'swaps +0x10 / +0x14 (back to the other kind)' if k == 0x3C else 'state 4 (normal)'
        check('entry state 2 0x02E46240, kind 0x%X: %s (patched; base the same)' % (k, want),
              (P.state2(k), O.state2(k)), (want, want))

    print('# kind 0x49\'s motion table (the Final Smash slots: Little Mac\'s KO punch animation)')
    import mtable
    img = K.Image(patched)
    hl = lambda a, b: (((img.w(a) & 0xFFFF) << 16) + ((img.w(b) & 0xFFFF) ^ 0x8000) - 0x8000) & 0xFFFFFFFF  # noqa
    case = img.w(hl(0x02E43150, 0x02E43158) + 4 * KIND)       # kind_expand.py's descriptor case: lis r3 / addi r3
    desc = hl(case, case + 4)
    tbl = img.w(img.w(desc + 4))
    lm = mtable.motion_table(patched, 0x29)['main']
    mt = [(img.w(tbl + 8 * i), img.w(tbl + 8 * i + 4)) for i in range(len(lm))]
    check('kind 0x49\'s descriptor (0x%08X): +0 = 0x49' % desc, img.w(desc), KIND)
    check('0x295 / 0x297 = SpecialN2 / SpecialAirN2 (flags 0x4); every other slot Little Mac\'s',
          ([mt[0x295], mt[0x297]], [hex(i) for i in range(len(lm)) if i not in (0x295, 0x297) and mt[i] != lm[i]]),
          ([(mtable.anim_hash('FitLittlemacBodyMainD00SpecialN2'), 4),
            (mtable.anim_hash('FitLittlemacBodyMainD00SpecialAirN2'), 4)], []))
    print('# kind 0x49\'s vl (Little Mac\'s with his: Kirby\'s Little Mac copy reads it)')
    t = lambda at: (((img.w(at) & 0xFFFF) << 16) + ((img.w(at + 8) & 0xFFFF) ^ 0x8000) - 0x8000) & 0xFFFFFFFF  # noqa
    load = img.w(t(0x02EA6C9C) + 4 * KIND)
    P.calls = []
    P.run(load, {29: P.obj, 3: P.obj, 4: KIND, 1: 0x70000000 + 0xF0000}, (load + 16,), count=40)
    check('his load case (0x%08X) first loads Little Mac\'s vl (vl_load(mgr, 0x29))' % load, P.calls[:1],
          [(0x02EA6BC4, P.obj, 0x29)])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('patched')
    p.add_argument('original')
    p.add_argument('--db', help='the ui_character_db.bin built for him')
    p.add_argument('--args', nargs='*', default=[], help='the build\'s step argument files')
    a = p.parse_args()
    pimg, oimg = K.Image(a.patched), K.Image(a.original)
    print('# %s (patched) vs %s' % (os.path.basename(a.patched), os.path.basename(a.original)))
    check('the copy cave: nothing to do on PATCHED (idempotent)', C.args(pimg.w), [])
    check('the copy cave: BASE hasn\'t it', C.patched(oimg.w), False)
    if a.args:
        want = {}
        for f in a.args:
            for x in open(f).read().split():
                if x.startswith('0x') and '=' in x:
                    ad, v = x.split('=')
                    want[int(ad, 16)] = int(v, 16)
        pw, ow = words_of(a.patched), words_of(a.original)
        diff = {x for x in set(pw) | set(ow) if pw.get(x, 0) != ow.get(x, 0)}
        check('every word that differs is the build\'s (%d words)' % len(diff), sorted(x for x in diff if x not in want), [])
        check('... with the build\'s values', [hex(x) for x in sorted(want) if pw.get(x, 0) != want[x]], [])
        inplace = sorted(x for x in diff if x < 0x04B80000)
        check('in-place words (%d): no relocation left on them' % len(inplace), stale_relocs(pimg, inplace), [])

    P, O = Emu(a.patched), Emu(a.original)
    print('# character id -> UI name (0x0293DCCC)')
    chrname = 0x0293DCCC
    ids = list(range(0, UID)) + list(range(UID + 1, 0xC8)) + list(range(0xC8, 0xE4)) + [0x190, 0xFFFF]
    check('every other id as before (%d ids)' % len(ids),
          [i for i in ids if P.cstr(P.call(chrname, i)) != O.cstr(O.call(chrname, i))], [])
    check('id %d -> %r' % (UID, NAME), P.cstr(P.call(chrname, UID)), NAME)
    check('id %d before: null (not listed)' % UID, O.call(chrname, UID), 0)

    print('# kind -> character id (0x0309FE50)')
    ents = db_entries(a.db)
    if a.db:
        check('--db: positions 0-%d are ids 0-%d, his row at %d (kind 0x49, a fighter)' % (UID, UID, UID),
              [e[0] for e in ents[:UID + 1]] + [ents[UID][1:]], list(range(UID + 1)) + [(KIND, 1)])
        check('--db: no fighter row of kind 0x3C (the transformation is off the select screen)',
              [i for i, e in enumerate(ents) if e[1] == 0x3C and e[2]], [])
    dp, do = fake_db(P, ents), fake_db(O, ents)
    check('patched: kind 0x49 -> %d' % UID, P.call(0x0309FE50, dp, KIND), UID)
    check('base: kind 0x49 -> %d too (the database row decides; the bound is the capacity already)' % UID,
          O.call(0x0309FE50, do, KIND), UID)
    if a.db:
        check('kind 0x3C -> 0xFF, Little Mac -> 39, Cementoss -> 66',
              [P.call(0x0309FE50, dp, k) for k in (0x3C, 0x29, 0x48)], [0xFF, 39, 66])
    check('every other kind 0x00-0x5F: the same id on both',
          [k for k in range(0x60) if k != KIND and P.call(0x0309FE50, dp, k) != O.call(0x0309FE50, do, k)], [])

    print('# random-select set (0x02FFB610)')
    rp = random_set(a.patched, ents)
    last = 0x51 + N_NEW - 1                 # (the game's 0x51 + the 8 new ids before him) + his
    check('patched: positions 0-%d (every one but the last, as the game), his %d among them' % (last, UID),
          (rp, UID in rp), (list(range(last + 1)), True))

    print('# save records (0x02A53C54)')
    hook = ((pimg.w(0x02A53C60) & 0xFFFF) << 16) + ((pimg.w(0x02A53C64) & 0xFFFF) ^ 0x8000) - 0x8000
    recs = ((pimg.w(hook + 36) & 0xFFFF) << 16) + ((pimg.w(hook + 40) & 0xFFFF) ^ 0x8000) - 0x8000
    got = records(a.patched, 82, list(range(82 + N_NEW + 1)))
    rec = lambda i: 0x61000000 + 0x50 * i       # noqa: E731
    check('positions 0-58: their own records', got[:59], [rec(i) for i in range(59)])
    check('the new characters 59-67: records of their own (kind_expand.py\'s, 0x%08X)' % recs, got[59:UID + 1],
          [recs + 0x50 * i for i in range(N_NEW)])
    check('the vanilla entries after them (positions 68-90): records 59-81', got[UID + 1:82 + N_NEW],
          [rec(i) for i in range(59, 82)])

    kirby_copy(a.patched, a.original)
    print('FAILS', fails)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
