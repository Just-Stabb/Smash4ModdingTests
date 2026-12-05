#!/usr/bin/env python3
"""Kirby copies Cementoss (kind 0x48): prints rpx_patch.py arguments for an executable of the release chain
(gkb23_cem18 and on, with or without GigaMac v2's select-screen cave or tools/gigamac_copy_cave.py's: GigaMac v3 lays
it last, tools/gigamac_exe_build.py); on an executable that has it, prints nothing.

  python3 tools/kirby_cem_copy_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/kirby_cem_copy_test.py OUT.rpx IN.rpx          (unicorn, the executable's own code)

fighters/kirby/specials.md "Cementoss copy". Why Kirby refused him (gkb23_cem18): Kirby's copy tables have rows for
kinds 0 - 0x39 only, so copy_grant (0x02EFCD8C) returns at its bound (0x02EFCDC8 `cmplwi r28, 0x3A; bge`) for kind
0x48, and kirby_copy_new_cave.py's map (0x41 / 0x45 / 0x42) has no row for him; the copy-resource loader (0x030C4694,
one call per match entry) returns at the same bound (0x030C46C8), so no hat or motions would load for his slot either.
As Supamario's copy, he is granted as **Mario's copy (3)**: Mario's copy status (0x19A), special params (the loader
0x02F1B8B0 reads [mgr + 0x111C + 4 x 3]: Mario's vl, which Cementoss's vl load case loads first as his base) and copy
list; Kirby's int 0x100000A0 (the copy marker) = 0x48 tells his MSC which it really is (a new copy's marker is its own
kind, as Giga Mac's 0x3C).

Every hook is on a vanilla word next to an older cave's (none of kirby_copy_new_cave.py's, kirby_copy_pool_cave.py's
or the Giga Mac caves' words: v2's gigamac_css_cave.py, retired, and v3's gigamac_copy_cave.py), so the caves
don't chain; were one of these words already hooked (a `bl`), the stub
calls it last in place of the replayed word (a tail `b`, the same return address):
1. copy_grant, 0x02EFCDAC `mr r29, r7` (after kirby_copy_new_cave.py's map at 0x02EFCDA4; r6 = the copied kind
   still, r12 loaded at 0x02EFCDB0, cr0 set at 0x02EFCDB4): the kind kept in GRANT_KIND, 0x48 -> r28 = 3;
2. copy_grant, 0x02EFCEE4 `lwz r0, 0x10(r6)` (after its store at 0x02EFCEE0, which put r28 in int 0x100000A4
   (+0x290) and kirby_copy_new_cave.py's marker 0 in 0x100000A0 (+0x280); r7 = the int array, r12 dead): the
   marker 0x48 when GRANT_KIND is 0x48;
3. the copy-resource loader 0x030C46AC `mr r29, r5` (after weapon_expand.py's / kirby_copy_new_cave.py's map of r28
   at 0x030C46A8; r4 = the entry's kind, cr0 set at 0x030C46B8): the kind kept in RES_KIND, 0x48 -> r28 = 3; its
   other user 0x030C5258 `mr r31, r6` (0x48 -> r16 = 3) and the release 0x030C5BD4 `cmpwi r23, -1` (0x48 -> r23 = 3,
   then the compare replayed);
4. the two names the loader reads for that slot: the motion folder (0x030C4714 `cmpwi r10, 0`, r7 = the name from
   0x1041A6D0, r10 its first byte: "cementoss" -> motion/cementossbody, r10 read again) and the hat (0x030C4834
   `lbz r11, 0(r7)`, r7 = the name from 0x1041A7B8: "cementosscap" -> model/cementosscap/cNN);
5. articles: Mario's copy list (header 0x101355A4, no relocation on its words) copied here with two more records, the
   copy's articles 6 and 7: Cementoss's cement ball (weapon 0x1A5, max 5) and pillar (0x1A6, max 6), both with
   the spawner his own records use (Mario's fireball's 0x02F1AC88); their files load with Cementoss (who must be in
   the match), so no reserve entry;
6. the pool builder (0x02EFDB88; copy_grant builds the copy's weapon pools from the list), 0x02EFDC80 `cmpwi r19, 0`
   (after kirby_copy_pool_cave.py's stub at 0x02EFDC74, which zeroes the count of a weapon whose owner isn't loaded
   for kinds up to 0x1A0 only; r11 / r12 / cr7 dead, the compare replayed): the same for the kinds after it, by
   extra_kinds.json's owners (0x1A5 - 0x1A8 Cementoss's): no cement ball in a Mario copy's pool without him (its
   param getter reads his vl).
No voice hook: the Mario copy's voices / sounds are not played (Kirby's MSC silences the copy motion's scripts and
plays his own sounds).

Space: tools/exe_layout.py region 'kirby_cem_copy' (0x04C14000 - 0x04C15000; the text grows to it):
  +0x000 'KCEM', GRANT_KIND, RES_KIND, +0x010 the names, +0x030 the owner table, then the list (16-aligned), the code.
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as XL  # noqa: E402
from ppcasm import Asm  # noqa: E402

CAVE, LIMIT = XL.span('kirby_cem_copy')
MAGIC = 0x4B43454D              # 'KCEM'
KIND = 0x48                     # Cementoss
GRANTED = 3                     # as Mario's copy
MARKER = 0x48                   # int 0x100000A0
NAMES = ('cementoss', 'cementosscap')

# (hook, original word, its text (replayed), what)
HOOK_GRANT = (0x02EFCDAC, 0x7CFD3B78, 'mr r29, r7')
HOOK_STORE = (0x02EFCEE4, 0x80060010, 'lwz r0, 0x10(r6)')
HOOK_RES = (0x030C46AC, 0x7CBD2B78, 'mr r29, r5')
HOOK_RES2 = (0x030C5258, 0x7CDF3378, 'mr r31, r6')
HOOK_REL = (0x030C5BD4, 0x2C17FFFF, 'cmpwi r23, -1')
HOOK_BODY = (0x030C4714, 0x2C0A0000, 'cmpwi r10, 0')
HOOK_HAT = (0x030C4834, 0x89670000, 'lbz r11, 0(r7)')
HOOK_POOL = (0x02EFDC80, 0x2C130000, 'cmpwi r19, 0')
HOOKS = (HOOK_GRANT, HOOK_STORE, HOOK_RES, HOOK_RES2, HOOK_REL, HOOK_BODY, HOOK_HAT, HOOK_POOL)

MARIO_HDR = 0x101355A4          # [COPY_TABLE 0x1038281C + 4 x 3]: Mario's copy header {records, count}
SPAWNER = 0x02F1AC88            # Mario's fireball's spawner (Cementoss's own records use it)
NEW_RECORDS = ((0x1A5, 5, SPAWNER, 0), (0x1A6, 6, SPAWNER, 0))     # articles 6 (ball), 7 (pillar)
POOL_FIRST = 0x1A1              # kirby_copy_pool_cave.py's owner table ends at 0x1A0
NO_OWNER = 0xFF
PARAM_MGR = 0x102FF448
OFF_NAMES = 0x10
OFF_OWNERS = 0x30


def sx16(v):
    return v - 0x10000 if v & 0x8000 else v


def bl_target(at, w):
    off = w & 0x03FFFFFC
    return at + (off - 0x04000000 if off & 0x02000000 else off)


def owners():
    """[owner fighter kind or NO_OWNER] for weapon kinds POOL_FIRST .. the last new one (extra_kinds.json)"""
    import kirby_copy_pool_cave as P
    own = P.new_owners()
    last = max(own)
    return [own.get(k, NO_OWNER) for k in range(POOL_FIRST, last + 1)]


def refcnt_off():
    import kirby_copy_pool_cave as P
    return P.layout()[1]


def state(w):
    """what the cave reads from the executable: {'patched', 'tails' {hook: None (vanilla) or a bl target to chain},
    'mario' [records]}"""
    s = {'patched': w(CAVE) == MAGIC if _has(w, CAVE) else False, 'tails': {}}
    for at, orig, text in HOOKS:
        x = w(at)
        if x == orig:
            s['tails'][at] = None
        elif x >> 26 == 18 and x & 3 == 1 and not (CAVE <= bl_target(at, x) < LIMIT):
            s['tails'][at] = bl_target(at, x)       # another cave's: called last (its stub replays the word)
        elif not s['patched']:
            raise AssertionError('0x%08X: 0x%08X, not `%s` (0x%08X) nor a bl' % (at, x, text, orig))
    recs, n = w(MARIO_HDR), w(MARIO_HDR + 4)
    s['mario_at'] = recs
    s['mario'] = [tuple(w(recs + 16 * i + 4 * j) for j in range(4)) for i in range(n)]
    return s


def _has(w, a):
    try:
        w(a)
        return True
    except KeyError:
        return False


def words_of(s):
    b = s.encode() + b'\0'
    b += b'\0' * (-len(b) % 4)
    return ['.word 0x%08X' % struct.unpack('>I', b[i:i + 4])[0] for i in range(0, len(b), 4)]


def tail(s, hook):
    at, _o, text = hook
    t = s['tails'][at]
    return [text, 'blr'] if t is None else ['b 0x%08X' % t]


def source(s):
    own = owners()
    last = POOL_FIRST + len(own) - 1
    recs = [r for r in s['mario'] if r not in NEW_RECORDS] + list(NEW_RECORDS)
    src = ['.word 0x%08X' % MAGIC, 'grant_kind:', '.word 0', 'res_kind:', '.word 0xFFFFFFFF', '.word 0',
           's_body:'] + words_of(NAMES[0]) + ['s_hat:'] + words_of(NAMES[1])
    pad = OFF_OWNERS // 4 - (3 + 1 + len(words_of(NAMES[0])) + len(words_of(NAMES[1])))
    assert pad >= 0
    src += ['.word 0'] * pad
    tab = own + [NO_OWNER] * (-len(own) % 4)
    src += ['owner_tab:'] + ['.word 0x%08X' % int.from_bytes(bytes(tab[i:i + 4]), 'big') for i in range(0, len(tab), 4)]
    n = OFF_OWNERS // 4 + len(tab) // 4
    src += ['.word 0'] * (-n % 4)
    src += ['mario_list:'] + ['.word 0x%08X' % x for r in recs for x in r]
    # 1. copy_grant: keep the kind, Cementoss -> Mario's copy
    src += ['grant:', 'lis r12, grant_kind@ha', 'stw r6, grant_kind@l(r12)', 'cmplwi r6, 0x%X' % KIND,
            'bne grant_t', 'li r28, %d' % GRANTED, 'grant_t:'] + tail(s, HOOK_GRANT)
    # 2. ... and his marker
    src += ['store:', 'lis r12, grant_kind@ha', 'lwz r12, grant_kind@l(r12)', 'cmplwi r12, 0x%X' % KIND,
            'bne store_t', 'li r12, 0x%X' % MARKER, 'stw r12, 0x280(r7)', 'store_t:'] + tail(s, HOOK_STORE)
    # 3. the copy resources: the loader (kind kept), its other user, the release
    src += ['res:', 'lis r12, res_kind@ha', 'stw r4, res_kind@l(r12)', 'cmplwi r4, 0x%X' % KIND, 'bne res_t',
            'li r28, %d' % GRANTED, 'res_t:'] + tail(s, HOOK_RES)
    src += ['res2:', 'cmplwi r4, 0x%X' % KIND, 'bne res2_t', 'li r16, %d' % GRANTED, 'res2_t:'] + tail(s, HOOK_RES2)
    src += ['rel:', 'cmplwi r4, 0x%X' % KIND, 'bne rel_t', 'li r23, %d' % GRANTED, 'rel_t:'] + tail(s, HOOK_REL)
    # 4. the names: his slot's motion folder (r10 its first byte again) and hat
    src += ['body:', 'lis r12, res_kind@ha', 'lwz r12, res_kind@l(r12)', 'cmplwi r12, 0x%X' % KIND, 'bne body_t',
            'lis r7, s_body@ha', 'addi r7, r7, s_body@l', 'lbz r10, 0(r7)', 'body_t:'] + tail(s, HOOK_BODY)
    src += ['hat:', 'lis r12, res_kind@ha', 'lwz r12, res_kind@l(r12)', 'cmplwi r12, 0x%X' % KIND, 'bne hat_t',
            'lis r7, s_hat@ha', 'addi r7, r7, s_hat@l', 'hat_t:'] + tail(s, HOOK_HAT)
    # 6. the pool: no instances of a new weapon kind whose owner's params aren't loaded (r17 the record's kind word)
    src += ['pool:', 'clrlwi r12, r17, 2', 'cmplwi cr7, r12, 0x%X' % POOL_FIRST, 'blt cr7, pool_t',
            'cmplwi cr7, r12, 0x%X' % last, 'bgt cr7, pool_t',
            'lis r11, owner_tab@ha', 'addi r11, r11, owner_tab@l', 'add r11, r11, r12',
            'lbz r11, %d(r11)' % -POOL_FIRST,
            'cmplwi cr7, r11, 0x%X' % NO_OWNER, 'beq cr7, pool_t',
            'slwi r11, r11, 2',
            'lis r12, 0x%X' % ((PARAM_MGR + 0x8000) >> 16), 'lwz r12, %d(r12)' % sx16(PARAM_MGR & 0xFFFF),
            'cmpwi cr7, r12, 0', 'beq cr7, pool_t',
            'add r12, r12, r11', 'lwz r12, 0x%X(r12)' % refcnt_off(),
            'cmpwi cr7, r12, 0', 'bne cr7, pool_t',
            'li r19, 0',
            'pool_t:'] + tail(s, HOOK_POOL)
    return '\n'.join(src), recs


def bl(at, to):
    return (18 << 26) | ((to - at) & 0x03FFFFFC) | 1


def build(s):
    text, recs = source(s)
    a = Asm(CAVE)
    a.asm(text)
    code = a.words()
    assert CAVE + 4 * len(code) <= LIMIT, 'kirby cem copy cave too big'
    lab = a.labels
    assert lab['s_body'] == CAVE + OFF_NAMES and lab['owner_tab'] == CAVE + OFF_OWNERS and lab['mario_list'] % 16 == 0
    new = {CAVE + 4 * i: x for i, x in enumerate(code)}
    for hook, name in ((HOOK_GRANT, 'grant'), (HOOK_STORE, 'store'), (HOOK_RES, 'res'), (HOOK_RES2, 'res2'),
                       (HOOK_REL, 'rel'), (HOOK_BODY, 'body'), (HOOK_HAT, 'hat'), (HOOK_POOL, 'pool')):
        new[hook[0]] = bl(hook[0], lab[name])
    new[MARIO_HDR] = lab['mario_list']
    new[MARIO_HDR + 4] = len(recs)
    return a, new, recs


def words(w):
    """{address: (old, new)}"""
    s = state(w)
    assert not s['patched'], 'already applied'
    _a, new, _r = build(s)
    out = {}
    for a, x in sorted(new.items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        out[a] = (o, x)
    return out


def args(w):
    if state(w)['patched']:
        return []
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable of the release chain (gkb23_cem18 on)')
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
    if out:
        s = state(img.w)
        asm, _new, recs = build(s)
        chained = ['0x%08X -> 0x%08X' % (h, t) for h, t in sorted(s['tails'].items()) if t is not None]
        print('kirby cem copy cave: 0x%08X-0x%08X (%d words); Mario copy list %d records at 0x%08X; chained: %s' % (
            CAVE, asm.pc, (asm.pc - CAVE) // 4, len(recs), asm.labels['mario_list'], ', '.join(chained) or 'none'),
            file=sys.stderr)
    else:
        print('kirby cem copy cave: already applied', file=sys.stderr)


if __name__ == '__main__':
    main()
