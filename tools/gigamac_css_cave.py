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
The CSS words (gkb23_cem18 0dd953f0 -> 9489a098 with the copy part): 0x0293DCD0 lis r3, 0x4BA -> 0x4C1, 0x0293DCD4 li r4, 0x5B -> 0x5C,
0x0293DCD8 addi r3, r3, 0x9B8 -> 0x3000, 0x02FFB644 li r23, 0x59 -> 0x5A, 0x04BA0F24 cmplwi r4, 0x43 -> 0x44,
0x04BA0F34 / 38 lis r12, 0x4BA / addi 0xC90 -> 0x4C1 / 0x3300, 0x04BA0F44 addi r4, r4, -8 -> -9; 0x04C13000-0x04C132EB
the table and the name (187 words); the text grown to 0x04C14000.
What it doesn't need: kind -> character id (0x0309FE50) is the first database entry with +0x0C set and the kind
(bound cmpwi r4, capacity - 1: 0x3C passes), so his ui_character_db row alone makes it return 67, on any executable
(gigamac_css_test.py shows it on the old ones too); character id -> kind (0x0309FDC8) is the row's +0x10.

Kirby's copy of Giga Mac (the same cave; fighters/littlemacg/README.md "Kirby's copy"). copy_grant (0x02EFCD8C) refuses
kinds >= 0x3A (0x02EFCDC8) and every copy table (hat, motions, params, the ~22 switches on the copy kind) has rows for
kinds 0-0x39, so, as tools/kirby_copy_new_cave.py's Hero / Sephiroth, Giga Mac is granted as another kind's copy:
Little Mac's (0x29: the same Straight Lunge; Kirby's MSC then runs Giga Mac's own game scripts, kirby.c "Giga Mac
copy"). It is a **list** (COPY_ROWS at +0x600: {kind, granted kind, marker, flags}, 16 bytes a row, 0xFFFFFFFF ends
it, room for COPY_MAX rows), so another kind is one more row (no new hook): every hook below looks the kind up in it
and, when it isn't there, goes on to the stub it replaced (kirby_copy_new_cave.py's: Supamario / Hero / Sephiroth):
1. copy_grant's map (0x02EFCDA4, bl kirby_copy_new_cave's grant_map -> copy_map): a listed kind -> r28 = its granted
   kind (the bound 0x3A then passes), the real kind kept in COPY_KIND; its store (0x02EFCEE0, bl grant_store ->
   copy_store): the granted kind in int 0x100000A4 (+0x290) and the row's marker in 0x100000A0 (+0x280). The marker is
   the kind itself (0x3C), so no new copy's marker can be another's (1-3 are Supamario / Hero / Sephiroth's).
2. the copy resources (hat model, motion packs; per player slot of the copied fighter) map the kind the same way:
   the loader 0x030C46A8 (r28; the real kind kept in kirby_copy_new_cave's res_kind, so its name swaps see it), its
   other user 0x030C5254 (r16) and the release 0x030C5BD0 (r23): a Giga Mac player's slot loads Little Mac's
   fighter/kirby/model/littlemaccap and motion/littlemacbody (the hat is Little Mac's).
3. the Kirby-copy voice bank (0x030C0FF8 cmplwi r29, 0x39: snd_se_vc_Kirby_copy_<Cap>, kind x 0x11 + 0xF): a row with
   COPY_VOICE loads the kind's own: fighter/littlemacg/sound/snd_se_vc_Kirby_copy_LittlemacG.nus3bank (the package
   ships Little Mac's file under that name: Kirby's Little Mac copy scripts play his copy voices from it).
4. the granted kind's params with the fighter (kirby_copy_pool_cave.py fix 1: the copy's code reads the granted kind's
   vl, [mgr + 0x111C + 4 x 0x29], the special-param loader 0x02F1B8B0): Giga Mac's own vl load case (0x02EA8AE8, the
   game's, not kind_expand.py's) first loads Little Mac's (refcounted: `mr r3, r29; li r4, 0x29; bl 0x02EA6BC4`, then
   its replaced `addi r3, r1, 8`), and his unload case's last `b 0x02EA6AF4` (0x02EA6A34) releases it first.
   (VL_GRANTS; his case's early exit when his vl wasn't loaded, 0x02EA6A14, skips the release, as it skips his own.)
Giga Mac's copy words (gkb23_cem18): 0x02EFCDA4 / 0x02EFCEE0, 0x030C46A8 / 0x030C5254 / 0x030C5BD0, 0x030C0FF8,
0x02EA8AE8 (bl) and 0x02EA6A34 (b) into the region's code (0x04C13700-0x04C1385C), the list at 0x04C13600 (5 words);
none carries a relocation (the test checks). In all: 295 words on the Cementoss executables (16 in place, 187 + 92 in
the region), 293 on ui12 / gkb23 (one name-table row fewer).
Another kind for Kirby to copy: a COPY_ROWS row {kind, the old kind it is granted as, marker (its own kind), flags}
(+ VL_GRANTS when its vl load case doesn't load the granted kind's, + its Kirby-copy voice bank file with COPY_VOICE),
then rebuild from the executable before this cave. Giga Bowser (0x3A), Wario-Man (0x3B) and Mega Lucario (0x3D) are
not listed: still refused.

Space: tools/exe_layout.py region 'gigamac_css' (0x04C13000-0x04C14000, after status_trail's; the text grows to it).
  +0x000 the name table (92 x 8), +0x2E0 "Littlemacg", +0x300 the 9 save records (0x2D0, zero in the RPX),
  +0x600 the copy list (COPY_MAX rows + the end), +0x6A0 COPY_KIND (RAM), +0x700 the copy code.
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

# Kirby's copy (see the docstring)
COPY_VOICE = 1                   # flag: the kind's own Kirby-copy voice bank loads
COPY_ROWS = [                    # (kind, granted kind, marker in int 0x100000A0, flags)
    (0x3C, 0x29, 0x3C, COPY_VOICE),     # Giga Mac as Little Mac's copy (Straight Lunge)
]
COPY_MAX = 8
VL_GRANTS = [(0x3C, 0x29)]       # (kind, granted kind): the granted kind's vl loads with the kind's (the game's case)
LIST_AT = CAVE + 0x600
COPY_KIND_AT = CAVE + 0x6A0
CODE_AT = CAVE + 0x700
HOOK_GRANT, HOOK_STORE = 0x02EFCDA4, 0x02EFCEE0
RES_HOOKS = ((0x030C46A8, 28, True), (0x030C5254, 16, False), (0x030C5BD0, 23, False))   # bl old stub
HOOK_VOICE = 0x030C0FF8          # cmplwi r29, 0x39 (bgt: no Kirby-copy voice bank)
VL_LOAD, VL_UNLOAD, VL_UNLOAD_TAIL = 0x02EA6BC4, 0x02EA5D64, 0x02EA6AF4
LOAD_SWITCH, UNLOAD_SWITCH = 0x02EA6C9C, 0x02EA5DAC      # lis r0, hi; ...; addic r0, r0, lo: the vl case tables
VL_CASE_FIRST = 0x38610008       # addi r3, r1, 8: Giga Mac's load case's first word (the game's)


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
    new.update(copy_words(w))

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


def bl_target(at, x):
    off = x & 0x03FFFFFC
    return at + (off - 0x04000000 if off & 0x02000000 else off)


def is_branch(x, link):
    return x >> 26 == 18 and x & 3 == (1 if link else 0)


def case_table(w, at):
    """a vl switch's case table: `lis r0, hi` at `at`, `addic r0, r0, lo` two words on"""
    w1, w2 = w(at), w(at + 8)
    assert w1 >> 16 == 0x3C00 and w2 >> 16 == 0x3000, 'vl switch at 0x%08X' % at
    return (((w1 & 0xFFFF) << 16) + slo(w2)) & 0xFFFFFFFF


def copy_state(w):
    """the words the copy part hooks, read and asserted: {'grant', 'store', 'res': {hook: stub}, 'res_kind', 'vl':
    [(kind, granted, load word address, unload b address)]}"""
    s = {}
    x = w(HOOK_GRANT)
    assert is_branch(x, True), '0x%08X: 0x%08X, not kirby_copy_new_cave.py\'s bl' % (HOOK_GRANT, x)
    s['grant'] = bl_target(HOOK_GRANT, x)
    g = s['grant']
    assert w(g) >> 16 == 0x3D80 and w(g + 4) >> 16 == 0x90CC and w(g + 8) == one('mr r28, r6'), \
        '0x%08X: not kirby_copy_new_cave.py\'s grant_map' % g
    x = w(HOOK_STORE)
    assert is_branch(x, True), '0x%08X: 0x%08X, not kirby_copy_new_cave.py\'s bl' % (HOOK_STORE, x)
    s['store'] = bl_target(HOOK_STORE, x)
    assert w(s['store']) == one('stw r28, 0x290(r7)'), '0x%08X: not grant_store' % s['store']
    s['res'] = {}
    for hook, reg, keep in RES_HOOKS:
        x = w(hook)
        assert is_branch(x, True), '0x%08X: 0x%08X, not weapon_expand / kirby_copy_new_cave\'s bl' % (hook, x)
        t = bl_target(hook, x)
        s['res'][hook] = t
        if keep:
            assert w(t) >> 16 == 0x3D80 and w(t + 4) >> 16 == 0x908C and w(t + 8) == one('mr r%d, r4' % reg), \
                '0x%08X: not kirby_copy_new_cave.py\'s res stub' % t
            s['res_kind'] = hi_lo(w(t), w(t + 4))
        else:
            assert w(t) == one('mr r%d, r4' % reg), '0x%08X: not kirby_copy_new_cave.py\'s res stub' % t
    assert w(HOOK_VOICE) == one('cmplwi r29, 0x39') and w(HOOK_VOICE + 4) >> 16 == 0x4181, \
        '0x%08X: not the Kirby-copy voice bank bound' % HOOK_VOICE
    lt, ut = case_table(w, LOAD_SWITCH), case_table(w, UNLOAD_SWITCH)
    s['vl'] = []
    for k, granted in VL_GRANTS:
        load = w(lt + 4 * k)
        assert w(load) == VL_CASE_FIRST, 'kind 0x%X: load case 0x%08X starts 0x%08X' % (k, load, w(load))
        a = w(ut + 4 * k)
        for _i in range(64):            # the case's own end: its first unconditional b to the tail
            if is_branch(w(a), False) and bl_target(a, w(a)) == VL_UNLOAD_TAIL:
                break
            a += 4
        else:
            raise AssertionError('kind 0x%X: no end in its unload case' % k)
        s['vl'].append((k, granted, load, a))
    return s


def copy_source(s):
    """the copy code (at CODE_AT) for copy_state s"""
    lst = LIST_AT - 16
    src = ['copy_map:',                         # copy_grant's mr r28, r6 (r6 = the kind); r12 / r28 / cr0 free
           'lis r12, 0x%X' % ha(COPY_KIND_AT), 'stw r6, %d(r12)' % slo(COPY_KIND_AT),
           'lis r28, 0x%X' % ha(lst), 'addi r28, r28, %d' % slo(lst),
           'cm_loop:', 'lwzu r12, 16(r28)', 'cmpwi r12, -1', 'beq cm_old', 'cmplw r12, r6', 'bne cm_loop',
           'lwz r28, 4(r28)', 'blr',
           'cm_old:', 'b 0x%08X' % s['grant'],
           'copy_store:',                       # stw r28, 0x290(r7) and the marker; r0 / r11 / r12 free
           'lis r12, 0x%X' % ha(COPY_KIND_AT), 'lwz r12, %d(r12)' % slo(COPY_KIND_AT),
           'lis r11, 0x%X' % ha(lst), 'addi r11, r11, %d' % slo(lst),
           'cs_loop:', 'lwzu r0, 16(r11)', 'cmpwi r0, -1', 'beq cs_old', 'cmplw r0, r12', 'bne cs_loop',
           'stw r28, 0x290(r7)', 'lwz r0, 8(r11)', 'stw r0, 0x280(r7)', 'blr',
           'cs_old:', 'b 0x%08X' % s['store']]
    for hook, reg, keep in RES_HOOKS:           # mr rR, r4 and the map; rR / r12 / cr0 free
        t = 'r%X' % hook
        src += ['res_%X:' % hook, 'lis r%d, 0x%X' % (reg, ha(lst)), 'addi r%d, r%d, %d' % (reg, reg, slo(lst)),
                '%s_loop:' % t, 'lwzu r12, 16(r%d)' % reg, 'cmpwi r12, -1', 'beq %s_old' % t, 'cmplw r12, r4',
                'bne %s_loop' % t]
        if keep:
            src += ['lis r12, 0x%X' % ha(s['res_kind']), 'stw r4, %d(r12)' % slo(s['res_kind'])]
        src += ['lwz r%d, 4(r%d)' % (reg, reg), 'blr', '%s_old:' % t, 'b 0x%08X' % s['res'][hook]]
    src += ['voice:',                           # cmplwi r29, 0x39; a listed kind with COPY_VOICE: eq (not gt)
            'lis r12, 0x%X' % ha(lst), 'addi r12, r12, %d' % slo(lst),
            'v_loop:', 'lwzu r11, 16(r12)', 'cmpwi r11, -1', 'beq v_old', 'cmplw r11, r29', 'bne v_loop',
            'lwz r11, 12(r12)', 'andi. r11, r11, %d' % COPY_VOICE, 'beq v_old', 'cmplw r29, r29', 'blr',
            'v_old:', 'cmplwi r29, 0x39', 'blr']
    for k, granted, _load, _ub in s['vl']:
        src += ['vl_load_%x:' % k,              # bl from the load case's first word; r29 = the manager
                'mflr r0', 'stwu r1, -0x10(r1)', 'stw r0, 0x14(r1)',
                'mr r3, r29', 'li r4, 0x%X' % granted, 'bl 0x%08X' % VL_LOAD,
                'lwz r0, 0x14(r1)', 'mtlr r0', 'addi r1, r1, 0x10',
                'addi r3, r1, 8', 'blr',        # the replaced word
                'vl_unload_%x:' % k,            # b from the unload case's end; r30 = the manager
                'mr r3, r30', 'li r4, 0x%X' % granted, 'bl 0x%08X' % VL_UNLOAD, 'b 0x%08X' % VL_UNLOAD_TAIL]
    return '\n'.join(src)


def copy_list_words():
    assert len(COPY_ROWS) <= COPY_MAX and LIST_AT + 16 * COPY_MAX + 4 <= COPY_KIND_AT
    out = []
    for k, granted, marker, flags in COPY_ROWS:
        assert 0x3A <= k < 0x60 and granted < 0x3A and granted != 8, 'copy row 0x%X -> 0x%X' % (k, granted)
        out += [k, granted, marker, flags]
    return out + [0xFFFFFFFF]


def copy_words(w):
    """{address: new word}: the Kirby copy part (list, code, hooks)"""
    s = copy_state(w)
    a = Asm(CODE_AT)
    a.asm(copy_source(s))
    code = a.words()
    assert CODE_AT + 4 * len(code) <= LIMIT, 'copy code too big'
    lab = a.labels
    new = {CODE_AT + 4 * i: x for i, x in enumerate(code)}
    for i, x in enumerate(copy_list_words()):
        new[LIST_AT + 4 * i] = x
    new[HOOK_GRANT] = one('bl 0x%08X' % lab['copy_map'], HOOK_GRANT)
    new[HOOK_STORE] = one('bl 0x%08X' % lab['copy_store'], HOOK_STORE)
    for hook, _r, _k in RES_HOOKS:
        new[hook] = one('bl 0x%08X' % lab['res_%X' % hook], hook)
    new[HOOK_VOICE] = one('bl 0x%08X' % lab['voice'], HOOK_VOICE)
    for k, _g, load, ub in s['vl']:
        new[load] = one('bl 0x%08X' % lab['vl_load_%x' % k], load)
        new[ub] = one('b 0x%08X' % lab['vl_unload_%x' % k], ub)
    return new


def copy_labels(w):
    """the copy code's labels (w = the executable before the cave: its hooks still go to the stubs the code chains)"""
    a = Asm(CODE_AT)
    a.asm(copy_source(copy_state(w)))
    return a.labels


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
