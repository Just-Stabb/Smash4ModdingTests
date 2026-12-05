#!/usr/bin/env python3
"""Runs the game functions tools/gigamac_css_cave.py changes, in unicorn, on the patched and the unpatched executable.

  python3 tools/gigamac_css_test.py PATCHED.rpx ORIGINAL.rpx [--db ui_character_db.bin]

PATCHED = ORIGINAL + $(python3 tools/gigamac_css_cave.py --rpx ORIGINAL.rpx). --db: the ui_character_db.bin the data
side built (tools/gigamac_css_data.py); its entries make the fake database (else one is made: id i at position i,
the executable's new kinds, Giga Mac, then the 23 special ids).

What it checks (U = his id: 67 on the Cementoss executables, 66 before him; N = the executable's new ids before him):
- the words: only the cave's own differ between the two files (every section compared word for word; the text grown
  to the region's end), the in-place ones decode to what the cave says, no relocation is left on them, the cave is
  idempotent (nothing to do on PATCHED);
- character id -> UI name (0x0293DCCC): U -> "Littlemacg" (null before), every other id as before;
- kind -> character id (0x0309FE50) on a database with his row: kind 0x3C -> U on both executables (the database row
  is what makes it: no executable change), 0xFF without the row; every other kind unchanged;
- the random-select set (0x02FFB610, the game's own loop; its callees stubbed from the database): positions 0 - 81 + N
  (+ 1 with the cave: his row moves the last special entry down one);
- the save records (0x02A53C54): positions < 59 their own, 59 .. 58 + N the new characters' (now the region's records),
  U his own (new), the vanilla entries after him their old records (position - N - 1), past them the null record;
- Kirby's copy (the game's own code from each hook to the branch that decides, every kind 0x00-0x5F, on both
  executables): copy_grant's map and bound (0x02EFCDA4 -> 0x02EFCDCC: granted, or refused at 0x02EFD0E8) and its
  store (int 0x100000A4 / the marker 0x100000A0); the three copy-resource checks (0x030C46A8 / 0x030C5254 / 0x030C5BD0:
  loaded or skipped, the kind they load by, the loader's kept real kind); the Kirby-copy voice bank bound (0x030C0FF8);
  his vl load / unload cases loading / releasing Little Mac's vl (the loader stubbed). Kind 0x3C: granted as 0x29 with
  marker 0x3C, Little Mac's resources, his voice bank, Little Mac's vl with his, on the patched one, refused / skipped /
  nothing on the original; every other kind (Giga Bowser 0x3A, Wario-Man 0x3B, Mega Lucario 0x3D, the new kinds, the
  vanilla ones, Supamario / Hero / Sephiroth's map) the same on both.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rpx_patch as R  # noqa: E402
import kind_expand as K  # noqa: E402
import gigamac_css_cave as C  # noqa: E402
from kind_expand_test import Emu, stale_relocs, MD, REGS  # noqa: E402
from unicorn import UC_HOOK_CODE  # noqa: E402
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_LR  # noqa: E402

fails = 0


def check(what, got, want):
    global fails
    ok = got == want
    fails += not ok
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    return ok


def words_of(path):
    """{address: word} of every loaded section (text, data, rodata)"""
    d, _o, _e, secs = R.load(path)
    out = {}
    for s in secs:
        if s[1] == 1 and s[3] and s[5]:
            data = bytes(R.section_data(d, s))
            for o in range(0, len(data) - 3, 4):
                out[s[3] + o] = struct.unpack('>I', data[o:o + 4])[0]
    return out


def dis(word, addr):
    ins = list(MD.disasm(struct.pack('>I', word), addr))
    return '%s %s' % (ins[0].mnemonic, ins[0].op_str) if ins else '?'


def db_entries(path, n_new, uid):
    """[(id, kind, is_fighter)] by position"""
    if path:
        import s4param
        items = s4param.parse(open(path, 'rb').read())
        g = [it for it in items if isinstance(it, list) and it[0] == 'group'][0]
        return [(e[0][1], e[6][1], e[5][1]) for e in g[2]]
    ents = [(0, 0, 0)] + [(i, i - 1, 1) for i in range(1, 59)]
    ents += [(59 + j, 0x41 + j, 1) for j in range(n_new)]
    if uid is not None:
        ents.append((uid, C.KIND, 1))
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
        for fn in (C.VL_LOAD, C.VL_UNLOAD):
            self.E.stub(fn, lambda E_, fn=fn: self.calls.append((fn, E_.r(3), E_.r(4))))
        self.obj = self.E.alloc(0x8000, b'\0')
        self.ints = self.E.alloc(0x400, b'\0')

    def run(self, at, regs, stops):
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
        self.E.mu.emu_start(at, 0x01000000, count=400)
        return self.hit

    def grant(self, kind):
        """copy_grant from its map to its bound: (granted?, r28), then its store: (+0x290, +0x280)"""
        hit = self.run(C.HOOK_GRANT, {6: kind, 26: self.obj, 28: 0xDEAD, 7: self.ints, 0: 0x1234}, (0x02EFCDD0, 0x02EFD0E8))
        r28 = self.E.r(28)
        assert self.E.w(0x70000000 + 0xF0000 + 0x6C) == 0x1234, 'copy_grant\'s saved LR (r0) lost'
        self.E.setw(0x70000000 + 0xF0000 + 0x6C, 0)
        if hit != 0x02EFCDD0:
            return False, r28, None
        self.E.setw(self.ints + 0x280, 0x5555)
        self.E.setw(self.ints + 0x290, 0x6666)
        assert self.run(C.HOOK_STORE, {7: self.ints, 28: r28, 6: self.obj}, (C.HOOK_STORE + 4,)) == C.HOOK_STORE + 4
        return True, r28, (self.E.w(self.ints + 0x290), self.E.w(self.ints + 0x280))

    RES = ((0x030C46A8, 28, 0x030C46D0, 0x030C4D14), (0x030C5254, 16, 0x030C5274, 0x030C5BA8),
           (0x030C5BD0, 23, 0x030C5BE4, 0x030C5ECC))

    def res(self, hook, kind):
        h, reg, ok, skip = [x for x in self.RES if x[0] == hook][0]
        hit = self.run(hook, {4: kind, reg: 0xDEAD, 5: 0, 6: 0, 7: 0}, (ok, skip))
        return (hit == ok, self.E.r(reg) if hit == ok else None)

    def voice(self, kind):
        return self.run(0x030C0FF0, {29: kind}, (0x030C1000, 0x030C104C)) == 0x030C1000


def kirby_copy(patched, original, oimg):
    """Kirby's copy of Giga Mac: the game's code from each hook to its decision, on both executables"""
    print('# Kirby\'s copy (copy_grant, the copy resources, the voice bank, the vl)')
    cs = C.copy_state(oimg.w)
    P, O = Runner(patched), Runner(original)
    rows = {k: (g, m, f) for k, g, m, f in C.COPY_ROWS}
    kinds = range(0x60)
    gp, go = {k: P.grant(k) for k in kinds}, {k: O.grant(k) for k in kinds}
    check('copy_grant: kind 0x3C granted as Little Mac\'s 0x29, int 0x100000A4 = 0x29, the marker 0x100000A0 = 0x3C',
          gp[0x3C], (True, 0x29, (0x29, 0x3C)))
    check('before: kind 0x3C refused (the bound 0x3A)', go[0x3C][0], False)
    check('every other kind 0x00-0x5F: the same on both (granted / refused, the kind granted, the store, the marker)',
          [hex(k) for k in kinds if k not in rows and gp[k] != go[k]], [])
    check('Giga Bowser 0x3A, Wario-Man 0x3B, Mega Lucario 0x3D: still refused', [gp[k][0] for k in (0x3A, 0x3B, 0x3D)],
          [False] * 3)
    check('Supamario / Hero / Sephiroth (kirby_copy_new_cave.py, chained): 0x41 -> 3 marker 1, 0x45 / 0x42 -> 0x2C '
          'markers 2 / 3', [gp[k] for k in (0x41, 0x45, 0x42)],
          [(True, 3, (3, 1)), (True, 0x2C, (0x2C, 2)), (True, 0x2C, (0x2C, 3))])
    check('a vanilla copy after them: Little Mac 0x29 -> 0x29, marker 0', gp[0x29], (True, 0x29, (0x29, 0)))
    check('Kirby himself (8): refused', gp[8][0], False)
    for hook, reg, _ok, _sk in Runner.RES:
        rp, ro = {k: P.res(hook, k) for k in kinds}, {k: O.res(hook, k) for k in kinds}
        check('copy resources 0x%08X (r%d): kind 0x3C loads by Little Mac\'s row (0x29); skipped before' % (hook, reg),
              (rp[0x3C], ro[0x3C]), ((True, 0x29), (False, None)))
        check('copy resources 0x%08X: every other kind the same on both' % hook,
              [hex(k) for k in kinds if k not in rows and rp[k] != ro[k]], [])
        if hook == 0x030C46A8:
            P.res(hook, 0x3C)
            check('the loader keeps the real kind (0x3C) for kirby_copy_new_cave.py\'s name swaps (0x%08X)' % cs['res_kind'],
                  P.E.w(cs['res_kind']), 0x3C)
            P.res(hook, 0x45)
            check('... and Hero\'s (0x45) still', P.E.w(cs['res_kind']), 0x45)
    vp, vo = {k: P.voice(k) for k in kinds}, {k: O.voice(k) for k in kinds}
    check('Kirby-copy voice bank: kind 0x3C\'s loads (snd_se_vc_Kirby_copy_LittlemacG); not before', (vp[0x3C], vo[0x3C]),
          (True, False))
    check('Kirby-copy voice bank: every other kind the same on both (0-0x39 but Kirby, none past)',
          [hex(k) for k in kinds if k not in rows and vp[k] != vo[k]], [])
    for k, g, load, ub in cs['vl']:
        for tag, R_ in (('patched', P), ('original', O)):
            R_.calls = []
            mgr = R_.obj
            hit = R_.run(load, {29: mgr, 26: 0x26, 27: 0x27}, (load + 4,))
            sp = R_.E.r(1)
            check('%s: kind 0x%X\'s vl load case %s' % (tag, k, 'loads 0x%X\'s vl first, then runs its own first word '
                                                       '(r3 = r1 + 8)' % g if tag == 'patched' else 'loads nothing else'),
                  (hit, R_.calls, R_.E.r(3) == sp + 8, sp, R_.E.r(26), R_.E.r(27), R_.E.r(29)),
                  (load + 4, [(C.VL_LOAD, mgr, g)] if tag == 'patched' else [], True, 0x70000000 + 0xF0000, 0x26, 0x27,
                   mgr))
            R_.calls = []
            hit = R_.run(ub, {30: mgr}, (C.VL_UNLOAD_TAIL,))
            check('%s: kind 0x%X\'s vl unload case\'s end (0x%08X) %s, then the tail' % (
                tag, k, ub, 'releases 0x%X\'s vl' % g if tag == 'patched' else 'releases nothing else'),
                  (hit, R_.calls), (C.VL_UNLOAD_TAIL, [(C.VL_UNLOAD, mgr, g)] if tag == 'patched' else []))
    check('the copy list: %d row(s), then the end' % len(C.COPY_ROWS),
          [P.E.w(C.LIST_AT + 4 * i) for i in range(4 * len(C.COPY_ROWS) + 1)], C.copy_list_words())


def main():
    p = argparse.ArgumentParser()
    p.add_argument('patched')
    p.add_argument('original')
    p.add_argument('--db', help='the ui_character_db.bin built for him')
    a = p.parse_args()
    pimg, oimg = K.Image(a.patched), K.Image(a.original)
    print('# %s (patched) vs %s' % (os.path.basename(a.patched), os.path.basename(a.original)))

    # ------------------------------------------------------------ the words
    exp = C.words(oimg.w)
    uid = C.next_id(oimg.w)
    n = uid - C.FIRST_UI
    check('the cave reads the original as unpatched, id %d (%d new ids before him)' % (uid, n),
          C.read_state(oimg.w)['patched'], False)
    check('the patched executable has it (nothing to do: idempotent)', C.args(pimg.w), [])
    check('his id in the patched executable', C.ui_id(pimg.w), uid)
    pw, ow = words_of(a.patched), words_of(a.original)
    diff = {x for x in set(pw) | set(ow) if pw.get(x, 0) != ow.get(x, 0)}
    check('the words that differ are the cave\'s (%d)' % len(exp), sorted(diff), sorted(x for x in exp if exp[x][0] != exp[x][1]))
    check('... with the cave\'s values', [pw[x] for x in sorted(exp)], [exp[x][1] for x in sorted(exp)])
    check('the text grown to the region\'s end', pimg.text_end(), C.LIMIT)
    check('no other address past the original\'s text',
          sorted(x for x in pw if x not in ow and pw[x] and not C.CAVE <= x < C.LIMIT), [])
    inplace = sorted(x for x in exp if x < C.CAVE)
    for x in inplace:
        print('     0x%08X: %-26s -> %s' % (x, dis(exp[x][0], x), dis(exp[x][1], x)))
    check('in-place words: no relocation left on them', stale_relocs(pimg, inplace), [])
    cs = C.copy_state(oimg.w)
    copy_hooks = sorted([C.HOOK_GRANT, C.HOOK_STORE, C.HOOK_VOICE] + [h for h, _r, _k in C.RES_HOOKS] +
                        [x for _k, _g, ld, ub in cs['vl'] for x in (ld, ub)])
    check('in-place words: 3 in the name stub, the random-select count, 4 in kind_expand.py\'s save hook, the %d copy '
          'hooks' % len(copy_hooks),
          [x for x in inplace if not C.CHR_STUB < x < C.CHR_STUB + 16 and x != C.RANDOM_SELECT and x not in copy_hooks],
          [x for x in inplace if C.read_state(oimg.w)['hook'] <= x < C.read_state(oimg.w)['hook'] + 0x70])
    check('the copy hooks all changed', [x for x in copy_hooks if x not in inplace], [])

    P, O = Emu(a.patched), Emu(a.original)

    # ------------------------------------------------------------ id -> UI name
    print('# character id -> UI name (0x0293DCCC)')
    chrname = 0x0293DCCC
    ids = list(range(0, uid)) + list(range(uid + 1, 0xC8)) + list(range(0xC8, 0xE4)) + [0x190, 0xFFFF]
    check('every other id as before (%d ids)' % len(ids), [i for i in ids if P.cstr(P.call(chrname, i)) != O.cstr(O.call(chrname, i))], [])
    check('the new characters 59-%d keep their names' % (uid - 1), [P.cstr(P.call(chrname, i)) for i in range(59, uid)],
          [O.cstr(O.call(chrname, i)) for i in range(59, uid)])
    check('id %d -> %r' % (uid, C.UI_NAME), P.cstr(P.call(chrname, uid)), C.UI_NAME)
    check('id %d before: null (no name: not listed)' % uid, O.call(chrname, uid), 0)

    # ------------------------------------------------------------ kind -> id
    print('# kind -> character id (0x0309FE50)')
    ents = db_entries(a.db, n, uid)
    if a.db:
        check('--db: positions 0-%d are ids 0-%d, his row at %d (kind 0x3C, a fighter)' % (uid, uid, uid),
              [e[0] for e in ents[:uid + 1]] + [ents[uid][1:]], list(range(uid + 1)) + [(C.KIND, 1)])
    bare = [e for e in ents if e[0] != uid]
    dbs = {}
    for tag, E in (('patched', P), ('original', O)):
        dbs[tag] = (fake_db(E, ents), fake_db(E, bare))
    for tag, E in (('patched', P), ('original', O)):
        check('%s: kind 0x3C -> %d with his row' % (tag, uid), E.call(0x0309FE50, dbs[tag][0], C.KIND), uid)
        check('%s: kind 0x3C -> 0xFF without it' % tag, E.call(0x0309FE50, dbs[tag][1], C.KIND), 0xFF)
    check('every other kind 0x00-0x60: the same id on both',
          [k for k in range(0x61) if k != C.KIND and P.call(0x0309FE50, dbs['patched'][0], k)
           != O.call(0x0309FE50, dbs['original'][0], k)], [])
    if a.db:
        check('--db: Little Mac (kind 0x29) -> 39', P.call(0x0309FE50, dbs['patched'][0], 0x29), 39)

    # ------------------------------------------------------------ random select
    print('# random-select set (0x02FFB610)')
    rp, ro = random_set(a.patched, ents), random_set(a.original, ents)
    last = C.RANDOM_GAME + n
    check('patched: positions 0-%d (every one but the last, as the game)' % last, rp, list(range(last + 1)))
    check('original: positions 0-%d (one short with his row in)' % (last - 1), ro, list(range(last)))
    check('his position %d is in it' % uid, uid in rp, True)

    # ------------------------------------------------------------ save records
    print('# save records (0x02A53C54)')
    st = C.read_state(oimg.w)
    old_recs, new_recs = st['recs'], C.RECS_AT
    first = C.FIRST_UI
    total = C.SAVE_RECORDS + n + 1
    idx = list(range(total + 1)) + [500]
    got = records(a.patched, C.SAVE_RECORDS, idx)
    old = records(a.original, C.SAVE_RECORDS, list(range(C.SAVE_RECORDS + n + 1)) + [500])
    rec = lambda i: 0x61000000 + C.SAVE_RECORD_SIZE * i       # noqa: E731
    check('positions 0-58: their own records (= unpatched)', got[:first], old[:first])
    check('the new characters 59-%d: records of their own (the region\'s, not kind_expand.py\'s 0x%08X)' % (uid - 1, old_recs),
          got[first:uid], [new_recs + C.SAVE_RECORD_SIZE * i for i in range(n)])
    check('before: the same characters had kind_expand.py\'s', old[first:uid], [old_recs + C.SAVE_RECORD_SIZE * i for i in range(n)])
    check('his position %d: a record of his own' % uid, got[uid], new_recs + C.SAVE_RECORD_SIZE * n)
    check('before: his position read the first special entry\'s record', old[uid], rec(first))
    check('the vanilla entries after him (positions %d-%d): records %d-%d' % (uid + 1, total - 1, first, C.SAVE_RECORDS - 1),
          got[uid + 1:total], [rec(i) for i in range(first, C.SAVE_RECORDS)])
    check('past them: the game\'s null record', got[total:], [old[-1]] * 2)
    check('the records are in the region, zero', bytes(P.mu.mem_read(new_recs, C.SAVE_RECORD_SIZE * (n + 1))),
          bytes(C.SAVE_RECORD_SIZE * (n + 1)))
    check('another count (not the 82 character records): as the game', records(a.patched, 40, [10, 39, 40, 60]),
          records(a.original, 40, [10, 39, 40, 60]))

    kirby_copy(a.patched, a.original, oimg)

    print('FAILS', fails)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
