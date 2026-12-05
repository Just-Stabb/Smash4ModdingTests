#!/usr/bin/env python3
"""Giga Mac (littlemacg, kind 0x3C) on the character select screen, as character id 67: prints rpx_patch.py arguments
for any executable of the release chain (exe_v46z_ui10 / ui12 and their _diag, Greninja's gkbN, Cementoss's _cemN, the
cem15 base Cementoss's cave is laid over); asserts every word it changes; on an executable that has it, prints nothing.
His id is the one after the executable's new ids (59 + N): 67 in the Cementoss executables (N = 8: Cementoss is 66;
the user's, gkb23_cem16 / gkb23_cem18 / cem15), 66 in ui12 / gkb23 (N = 7, no Cementoss). The data
(tools/gigamac_css_data.py) takes the database's next id and checks it is the executable's (--rpx), as port_check R4.

  python3 tools/gigamac_css_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_css_test.py OUT.rpx IN.rpx          (unicorn, the executable's own code)

The data side (ui_character_db row 67 = kind 0x3C, the other UI databases, melee.msbt, portraits) is
tools/gigamac_css_data.py; this is what the executable needs besides (docs/new-fighter-slot.md "The UI side",
tools/kind_expand.py 5 / 5b, which gave ids 59-66 the same three things):
1. the character id -> UI name table (0x0293DCCC: lis r3 / li r4, count / addi r3 / b 0x0293E92C, a linear search of
   {u32 id, char *name}): kind_expand.py's copy (83 + N rows: the game's and ids 59 .. 58 + N) is followed by its other
   tables, so the region holds a copy with {67, "Littlemacg"} appended and the reader points at it with count + 1. The name
   builds his portrait files (chr_NN_Littlemacg_01.nut), his MmelChara labels, and is the select list's "has a name"
   test (0x0293FD40 +0x4C);
2. the random-select scan (0x02FFB644 li r23: the database positions scanned into the 96-bit set) + 1 (0x59 -> 0x5A:
   kind_expand.py's 0x51 + N);
3. the save's per-character records (kind_expand.py's hook at 0x02A53C60, SAVE_RECORD_GET 0x02A53C54): database
   position 67 is his (new: a record of its own), the vanilla entries after it move down N + 1, not N. The hook's four
   words change: the new ids' end (cmplwi r4, 67 -> 68), the move (addi r4, r4, -8 -> -9) and its records' address
   (lis / addi: N x 0x50 in kind_expand.py's cave -> N + 1 x 0x50 here; RAM only, zero at boot, as theirs were: their
   records start empty again either way).
The words (gkb23_cem18 0dd953f0 -> 17586da6): 0x0293DCD0 lis r3, 0x4BA -> 0x4C1, 0x0293DCD4 li r4, 0x5B -> 0x5C,
0x0293DCD8 addi r3, r3, 0x9B8 -> 0x3000, 0x02FFB644 li r23, 0x59 -> 0x5A, 0x04BA0F24 cmplwi r4, 0x43 -> 0x44,
0x04BA0F34 / 38 lis r12, 0x4BA / addi 0xC90 -> 0x4C1 / 0x3300, 0x04BA0F44 addi r4, r4, -8 -> -9; 0x04C13000-0x04C132EB
the table and the name (187 words); the text grown to 0x04C14000.
What it doesn't need: kind -> character id (0x0309FE50) is the first database entry with +0x0C set and the kind
(bound cmpwi r4, capacity - 1: 0x3C passes), so his ui_character_db row alone makes it return 67, on any executable
(gigamac_css_test.py shows it on the old ones too); character id -> kind (0x0309FDC8) is the row's +0x10.

Space: tools/exe_layout.py region 'gigamac_css' (0x04C13000-0x04C14000, after status_trail's; the text grows to it).
  +0x000 the name table (92 x 8), +0x2E0 "Littlemacg", +0x300 the 9 save records (0x2D0, zero in the RPX).
No relocation is involved (the reader's were moved to the dead word by kind_expand.py; checked by the test).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as XL  # noqa: E402
from ppcasm import Asm, ha  # noqa: E402

CAVE, LIMIT = XL.span('gigamac_css')
KIND, UI_NAME = 0x3C, 'Littlemacg'
TABLE_AT = CAVE
NAME_AT = CAVE + 0x2E0
RECS_AT = CAVE + 0x300

# kind_expand.py's words, for N new ids 59 - 58 + N (N = 8 in the Cementoss executables, 7 before him)
CHR_STUB = 0x0293DCCC            # mr r5, r3 / lis r3, hi / li r4, 0x53 + N / addi r3, r3, lo / b 0x0293E92C
CHR_GAME_COUNT = 0x53            # the game's 83 rows
RANDOM_SELECT, RANDOM_GAME = 0x02FFB644, 0x51     # li r23, 0x51 + N
SAVE_HOOK = 0x02A53C60           # lis r12, hook@ha / addi r12, hook@l / mtctr r12 / bctr
SAVE_RECORDS, SAVE_RECORD_SIZE, FIRST_UI = 82, 0x50, 59
CEMENTOSS_N = 8                  # the user's executables (Cementoss's, kind 0x48 = id 66): Giga Mac is id 67
SAVE_RECORD_MAKE, SAVE_RECORD_NONE = 0x02A53C7C, 0x02A53C94


def slo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def one(text, at=0):
    a = Asm(at)
    a.asm(text)
    w = a.words()
    assert len(w) == 1
    return w[0]


def save_hook(at, n, recs):
    """kind_expand.py's save-record hook (5b) for n new ids from 59, records at recs: its 28 words"""
    a = Asm(at)
    a.asm('''
        lwz r12, 4(r3)
        cmplwi r12, %(old)d
        bne sr_plain
        cmplwi r4, %(first)d
        blt sr_plain
        cmplwi r4, %(end)d
        bge sr_moved
        addi r4, r4, -%(first)d
        mulli r4, r4, %(size)d
        lis r12, 0x%(rh)X
        addi r12, r12, %(rl)d
        add r4, r12, r4
        b sr_make
sr_moved:
        addi r4, r4, -%(n)d
sr_plain:
        cmplw r4, r12
        bge sr_none
        mulli r0, r4, %(size)d
        lwz r12, 0(r3)
        add r4, r12, r0
sr_make:
        addi r3, r1, 0xC
        lis r12, 0x%(mh)X
        addi r12, r12, %(ml)d
        mtctr r12
        bctr
sr_none:
        lis r12, 0x%(nh)X
        addi r12, r12, %(nl)d
        mtctr r12
        bctr''' % dict(old=SAVE_RECORDS, first=FIRST_UI, end=FIRST_UI + n, n=n, size=SAVE_RECORD_SIZE,
                       rh=ha(recs), rl=slo(recs), mh=ha(SAVE_RECORD_MAKE), ml=slo(SAVE_RECORD_MAKE),
                       nh=ha(SAVE_RECORD_NONE), nl=slo(SAVE_RECORD_NONE)))
    w = a.words()
    assert len(w) == 28
    return w


def hi_lo(w_hi, w_lo):
    """lis rX, hi / addi rX, rX, lo -> the address"""
    return ((w_hi & 0xFFFF) << 16) + slo(w_lo)


def read_state(w):
    """the executable's words this cave changes, read and asserted: {'table', 'count', 'hook', 'recs', 'patched'}"""
    s = {}
    hi, cnt, lo = w(CHR_STUB + 4), w(CHR_STUB + 8), w(CHR_STUB + 12)
    assert w(CHR_STUB) == one('mr r5, r3') and w(CHR_STUB + 16) == one('b 0x0293E92C', CHR_STUB + 16), \
        '0x%08X: not the character-name stub' % CHR_STUB
    assert hi >> 16 == 0x3C60 and lo >> 16 == 0x3863 and cnt >> 16 == 0x3880, 'the character-name stub\'s words'
    s['table'], s['count'] = hi_lo(hi, lo), cnt & 0xFFFF
    s['patched'] = s['table'] == TABLE_AT
    hk = [w(SAVE_HOOK + 4 * i) for i in range(4)]
    assert hk[2:] == [one('mtctr r12'), one('bctr')] and hk[0] >> 16 == 0x3D80 and hk[1] >> 16 == 0x398C, \
        '0x%08X: not kind_expand.py\'s save-record hook (an executable without new kinds?)' % SAVE_HOOK
    s['hook'] = hi_lo(hk[0], hk[1])
    s['recs'] = hi_lo(w(s['hook'] + 4 * 9), w(s['hook'] + 4 * 10))
    s['random'] = w(RANDOM_SELECT)
    return s


def words(w):
    """{address: (old, new)}: every word the cave writes. w(addr) -> the executable's word (KeyError past its text)"""
    s = read_state(w)
    assert not s['patched'], 'already applied'
    n = s['count'] - CHR_GAME_COUNT                 # the executable's new ids: 59 .. 58 + n
    uid = FIRST_UI + n                              # his: the next one (67 with Cementoss's 66)
    # 1. the name table
    assert 0x04BA0000 <= s['table'] < 0x04BB0000, 'the name table at 0x%08X: not kind_expand.py\'s' % s['table']
    rows = [(w(s['table'] + 8 * i), w(s['table'] + 8 * i + 4)) for i in range(s['count'])]
    ids = [i for i, _p in rows]
    assert n >= 1 and ids[0] == 0xFFFFFFFF and ids[-n:] == list(range(FIRST_UI, uid)), \
        'unexpected name table (ids %s)' % ids[-n:]
    assert uid not in ids and uid <= 0xC7, 'id %d' % uid
    new = {}
    blob = b''.join(struct.pack('>II', i, p) for i, p in rows + [(uid, NAME_AT)])
    assert TABLE_AT + len(blob) <= NAME_AT
    name = UI_NAME.encode() + b'\0'
    name += b'\0' * (-len(name) % 4)
    for base, data in ((TABLE_AT, blob), (NAME_AT, name)):
        for o in range(0, len(data), 4):
            new[base + o] = struct.unpack('>I', data[o:o + 4])[0]
    assert NAME_AT + len(name) <= RECS_AT and RECS_AT + SAVE_RECORD_SIZE * (n + 1) <= LIMIT
    new[CHR_STUB + 4] = one('lis r3, 0x%X' % ha(TABLE_AT))
    new[CHR_STUB + 8] = one('li r4, %d' % (s['count'] + 1))
    new[CHR_STUB + 12] = one('addi r3, r3, %d' % slo(TABLE_AT))
    # 2. random select
    assert s['random'] == one('li r23, %d' % (RANDOM_GAME + n)), '0x%08X: 0x%08X, not li r23, 0x%X' % (
        RANDOM_SELECT, s['random'], RANDOM_GAME + n)
    assert RANDOM_GAME + n + 1 <= 96, 'the random-select set holds 96 database entries'
    new[RANDOM_SELECT] = one('li r23, %d' % (RANDOM_GAME + n + 1))
    # 3. save records: the hook rebuilt for n + 1 ids, its records here
    old_hook = save_hook(s['hook'], n, s['recs'])
    for i, x in enumerate(old_hook):
        assert w(s['hook'] + 4 * i) == x, '0x%08X: 0x%08X, not kind_expand.py\'s hook word 0x%08X (%d ids)' % (
            s['hook'] + 4 * i, w(s['hook'] + 4 * i), x, n)
    for i, x in enumerate(save_hook(s['hook'], n + 1, RECS_AT)):
        if x != old_hook[i]:
            new[s['hook'] + 4 * i] = x
    assert len([a for a in new if a < CAVE]) == 3 + 1 + 4, 'expected 8 words outside the region'

    def old(a):
        try:
            return w(a)
        except KeyError:            # past the text: the grown part reads zero
            return 0
    out = {}
    for a, x in sorted(new.items()):
        o = old(a)
        if CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    for a in range(RECS_AT, RECS_AT + SAVE_RECORD_SIZE * (n + 1), 4):
        assert old(a) == 0, 'the records\' space at 0x%08X is not free' % a
    return out


def ui_id(w):
    """his character id in an executable: the name table's row named UI_NAME (None without the cave); before the cave,
    the id it would give (59 + the executable's new ids)"""
    s = read_state(w)
    if not s['patched']:
        return None
    for i in range(s['count']):
        if w(s['table'] + 8 * i + 4) == NAME_AT:
            return w(s['table'] + 8 * i)
    return None


def next_id(w):
    """the id the cave gives him on this executable (it hasn't the cave yet)"""
    return FIRST_UI + read_state(w)['count'] - CHR_GAME_COUNT


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if read_state(w)['patched']:
        return []
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the release chain')
    p.add_argument('--out', help='write the arguments here (else stdout)')
    a = p.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    out = args(img.w)
    text = ' '.join(out)
    if a.out:
        open(a.out, 'w').write(text + '\n')
    else:
        print(text)
    sys.stderr.write('gigamac css: %d words%s\n' % (len(out) - 2 if out else 0, ', id %d' % next_id(img.w) if out
                                                     else ' (already applied)'))


if __name__ == '__main__':
    main()
