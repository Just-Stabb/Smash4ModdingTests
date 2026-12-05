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
  U his own (new), the vanilla entries after him their old records (position - N - 1), past them the null record.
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
from kind_expand_test import Emu, stale_relocs, MD  # noqa: E402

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
    check('in-place words: 3 in the name stub, the random-select count, 4 in kind_expand.py\'s save hook',
          [x for x in inplace if not C.CHR_STUB < x < C.CHR_STUB + 16 and x != C.RANDOM_SELECT],
          [x for x in inplace if C.read_state(oimg.w)['hook'] <= x < C.read_state(oimg.w)['hook'] + 0x70])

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

    print('FAILS', fails)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
