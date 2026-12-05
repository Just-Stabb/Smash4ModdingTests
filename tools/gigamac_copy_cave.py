#!/usr/bin/env python3
"""Kirby copies Giga Mac (kind 0x49, fighter/gigamac: GigaMac v3) as Little Mac's copy: prints rpx_patch.py arguments
for an executable of the release chain that has kind 0x49 (tools/kind_expand.py with extra_kinds.json's "gigamac"
record: GigaMac v3's executable, tools/gigamac_exe_build.py); on an executable that has the cave, prints nothing.

  python3 tools/gigamac_copy_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/gigamac_test.py OUT.rpx BASE.rpx           (unicorn: this cave, his slot and the KO / rebirth path)

History: GigaMac_playable_v2 (tools/gigamac_css_cave.py, retired) put the Final Smash's transformation kind 0x3C on
the select screen (a hand-made id -> name row, save records, the random scan) and let Kirby copy it. v3 makes Giga Mac
his own kind 0x49 (kind_expand.py gives him id 67's name, save record and random scan natively), so only the copy part
is left here, re-keyed to 0x49; kind 0x3C is vanilla again (Little Mac's Final Smash, with v1's fixes).

copy_grant (0x02EFCD8C) refuses kinds >= 0x3A (0x02EFCDC8) and every copy table (hat, motions, params, the ~22
switches on the copy kind) has rows for kinds 0-0x39, so, as tools/kirby_copy_new_cave.py's Hero / Sephiroth, Giga
Mac is granted as another kind's copy: Little Mac's (0x29: the same Straight Lunge; Kirby's MSC then runs Giga Mac's
own game scripts, kirby.c "Giga Mac copy"). It is a **list** (COPY_ROWS at LIST_AT: {kind, granted kind, marker,
flags}, 16 bytes a row, 0xFFFFFFFF ends it, room for COPY_MAX rows), so another kind is one more row (no new hook):
every hook below looks the kind up in it and, when it isn't there, goes on to the stub it replaced
(kirby_copy_new_cave.py's: Supamario / Hero / Sephiroth):
1. copy_grant's map (0x02EFCDA4, bl kirby_copy_new_cave's grant_map -> copy_map): a listed kind -> r28 = its granted
   kind (the bound 0x3A then passes), the real kind kept in COPY_KIND; its store (0x02EFCEE0, bl grant_store ->
   copy_store): the granted kind in int 0x100000A4 (+0x290) and the row's marker in 0x100000A0 (+0x280). The marker is
   the kind itself (0x49), so no new copy's marker can be another's (1-3 Supamario / Hero / Sephiroth, 0x48 Cementoss).
2. the copy resources (hat model, motion packs; per player slot of the copied fighter) map the kind the same way:
   the loader 0x030C46A8 (r28; the real kind kept in kirby_copy_new_cave's res_kind, so its name swaps see it), its
   other user 0x030C5254 (r16) and the release 0x030C5BD0 (r23): a Giga Mac player's slot loads Little Mac's
   fighter/kirby/model/littlemaccap and motion/littlemacbody (the hat is Little Mac's).
3. the Kirby-copy voice bank (0x030C0FF8 cmplwi r29, 0x39: snd_se_vc_Kirby_copy_<Cap>, kind x 0x11 + 0xF): a row with
   COPY_VOICE loads the kind's own: fighter/gigamac/sound/snd_se_vc_Kirby_copy_Gigamac.nus3bank (the package ships
   Little Mac's file under that name: Kirby's Little Mac copy scripts play his copy voices from it). The Cap name is
   kind_expand.py's table's ("Gigamac").
4. the granted kind's params: Kirby's Little Mac copy reads Little Mac's vl ([mgr + 0x111C + 4 x 0x29], the special-param
   loader 0x02F1B8B0). Kind 0x49's own vl load case (kind_expand.py's, base Little Mac) loads Little Mac's first and its
   unload case releases it, so no hook is needed (v2's VL_GRANTS hooked kind 0x3C's game case for it).
Words: 0x02EFCDA4 / 0x02EFCEE0, 0x030C46A8 / 0x030C5254 / 0x030C5BD0, 0x030C0FF8 (bl into the region's code), the list
(5 words); none carries a relocation (the test checks).

Space: tools/exe_layout.py region 'gigamac_copy' (0x04C13000-0x04C14000, after status_trail's; the text grows to it):
  +0x000 'GMCP', +0x010 the copy list (COPY_MAX rows + the end), +0x0B0 COPY_KIND (RAM), +0x100 the copy code.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as XL  # noqa: E402
from ppcasm import Asm, ha  # noqa: E402

CAVE, LIMIT = XL.span('gigamac_copy')
MAGIC = 0x474D4350               # 'GMCP'
KIND, LITTLEMAC = 0x49, 0x29

COPY_VOICE = 1                   # flag: the kind's own Kirby-copy voice bank loads
COPY_ROWS = [                    # (kind, granted kind, marker in int 0x100000A0, flags)
    (KIND, LITTLEMAC, KIND, COPY_VOICE),     # Giga Mac as Little Mac's copy (Straight Lunge)
]
COPY_MAX = 8
LIST_AT = CAVE + 0x10
COPY_KIND_AT = CAVE + 0xB0
CODE_AT = CAVE + 0x100
HOOK_GRANT, HOOK_STORE = 0x02EFCDA4, 0x02EFCEE0
RES_HOOKS = ((0x030C46A8, 28, True), (0x030C5254, 16, False), (0x030C5BD0, 23, False))   # bl old stub
HOOK_VOICE = 0x030C0FF8          # cmplwi r29, 0x39 (bgt: no Kirby-copy voice bank)
HOOKS = (HOOK_GRANT, HOOK_STORE, HOOK_VOICE) + tuple(h for h, _r, _k in RES_HOOKS)


def slo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def one(text, at=0):
    a = Asm(at)
    a.asm(text)
    w = a.words()
    assert len(w) == 1
    return w[0]


def hi_lo(w_hi, w_lo):
    """lis rX, hi / addi rX, rX, lo -> the address"""
    return ((w_hi & 0xFFFF) << 16) + slo(w_lo)


def bl_target(at, x):
    off = x & 0x03FFFFFC
    return at + (off - 0x04000000 if off & 0x02000000 else off)


def is_branch(x, link):
    return x >> 26 == 18 and x & 3 == (1 if link else 0)


def patched(w):
    try:
        return w(CAVE) == MAGIC
    except KeyError:
        return False


def copy_state(w):
    """the words the cave hooks, read and asserted: {'grant', 'store', 'res': {hook: stub}, 'res_kind'}"""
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
    return '\n'.join(src)


def copy_list_words():
    assert len(COPY_ROWS) <= COPY_MAX and LIST_AT + 16 * COPY_MAX + 4 <= COPY_KIND_AT
    out = []
    for k, granted, marker, flags in COPY_ROWS:
        assert 0x3A <= k < 0x60 and granted < 0x3A and granted != 8, 'copy row 0x%X -> 0x%X' % (k, granted)
        out += [k, granted, marker, flags]
    return out + [0xFFFFFFFF]


def new_words(w):
    """{address: new word}: the magic, the list, the code, the hooks"""
    s = copy_state(w)
    a = Asm(CODE_AT)
    a.asm(copy_source(s))
    code = a.words()
    assert CODE_AT + 4 * len(code) <= LIMIT, 'copy code too big'
    lab = a.labels
    new = {CAVE: MAGIC}
    new.update({CODE_AT + 4 * i: x for i, x in enumerate(code)})
    for i, x in enumerate(copy_list_words()):
        new[LIST_AT + 4 * i] = x
    new[HOOK_GRANT] = one('bl 0x%08X' % lab['copy_map'], HOOK_GRANT)
    new[HOOK_STORE] = one('bl 0x%08X' % lab['copy_store'], HOOK_STORE)
    for hook, _r, _k in RES_HOOKS:
        new[hook] = one('bl 0x%08X' % lab['res_%X' % hook], hook)
    new[HOOK_VOICE] = one('bl 0x%08X' % lab['voice'], HOOK_VOICE)
    return new


def copy_labels(w):
    """the copy code's labels (w = the executable before the cave: its hooks still go to the stubs the code chains)"""
    a = Asm(CODE_AT)
    a.asm(copy_source(copy_state(w)))
    return a.labels


def words(w):
    """{address: (old, new)}: every word the cave writes. w(addr) -> the executable's word (KeyError past its text)"""
    assert not patched(w), 'already applied'
    out = {}
    for a, x in sorted(new_words(w).items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    return out


def rows(w):
    """the copy list of an executable with the cave ([] without)"""
    if not patched(w):
        return []
    out, a = [], LIST_AT
    while w(a) != 0xFFFFFFFF and a < COPY_KIND_AT:
        out.append(tuple(w(a + 4 * i) for i in range(4)))
        a += 16
    return out


def args(w):
    """the rpx_patch.py arguments ([] when the executable has the cave)"""
    if patched(w):
        return []
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the release chain with kind 0x49')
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
    sys.stderr.write('gigamac copy: %s\n' % ('%d words' % (len(out) - 2) if out else 'already applied'))


if __name__ == '__main__':
    main()
