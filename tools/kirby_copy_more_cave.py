#!/usr/bin/env python3
"""Kirby copies Incineroar (kind 0x43, fighter/gaogaen): prints rpx_patch.py arguments for an executable of the
release chain that has tools/gigamac_copy_cave.py's copy list and tools/kirby_cem_copy_cave.py's cave (Incineroar v3's
4edb0479 and on); on an executable that has this cave, prints nothing.

  python3 tools/kirby_copy_more_cave.py --rpx IN.rpx [--out ARGS.txt]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(python3 tools/kirby_copy_more_cave.py --rpx IN.rpx)
  python3 tools/kirby_copy_more_test.py OUT.rpx IN.rpx          (unicorn, the executable's own code)

fighters/kirby/specials.md "Incineroar copy", fighters/kirby/README.md. copy_grant (0x02EFCD8C) refuses kinds >= 0x3A,
so, as Giga Mac (0x49 -> Little Mac's copy) and Cementoss (0x48 -> Mario's), Incineroar is granted as another kind's
copy: **Bowser's (0xF)**, Incineroar's base (kind_expand.py: his vl load case loads Bowser's first, so the copy's
special params are there). Kirby's MSC runs Ultimate's Kirby Darkest Lariat in Bowser's copy status (kirby.c "Copy:
Incineroar", gaok_*), told by the marker.
1. gigamac_copy_cave.py's copy list (LIST_AT 0x04C13010, rows {kind, granted, marker, flags}, 0xFFFFFFFF ends it): the
   row (0x43, 0xF, 0x43, COPY_VOICE) in place of the end mark, the end mark after it. Every hook of that cave reads the
   list, so this one row gives: copy_grant's map (r28 = 0xF) and store (int 0x100000A4 = 0xF, the marker 0x100000A0 =
   0x43), the copy resources' map (his slot loads as Bowser's: the loader, its other user, the release) and the voice
   bank (COPY_VOICE: fighter/gaogaen/sound/snd_se_vc_Kirby_copy_Gaogaen.nus3bank, kind_expand.py's name; this package
   ships it with Ultimate's vc_kirby_copy_gaogaen_01 and Darkest Lariat's five sounds, tools/kirby_gao_copy_sound.py).
2. the two names the resource loader reads for his slot (as kirby_cem_copy_cave.py's for Cementoss): the motion folder
   (0x030C4714, kirby_cem_copy_cave.py's `bl body`; r7 the name from 0x1041A6D0, r10 its first byte) "gaogaen" ->
   motion/gaogaenbody (his lariat retargeted onto Kirby: tools/kirby_gao_copy_motions.py), and the hat (0x030C4834,
   its `bl hat`; r7 the name from 0x1041A7B8) "gaogaencap" -> model/gaogaencap/cNN (tools/kirby_gao_copy_hat.py), when
   kirby_cem_copy_cave.py's RES_KIND (the entry's real kind, which its loader hook 0x030C46AC keeps) is 0x43. Each stub
   ends with a `b` to the stub it replaced (kirby_cem_copy_cave.py's, which then replays the word), so Cementoss's
   names still work; on a vanilla word it replays the word itself.
No article list: the lariat makes none (Bowser's copy list is copied by copy_grant as for a Bowser copy; its fire
breath's pool is zeroed by kirby_copy_pool_cave.py when no Bowser is loaded, and Kirby's MSC never makes it).
Registers: the stubs use r12 (free there: kirby_cem_copy_cave.py's own stubs use it) and set r7 (and r10 for the
motion folder) only for kind 0x43; cr0 is set by the replayed compare after them. No hooked word carries a relocation
(kirby_copy_more_test.py checks every changed word).

Space: tools/exe_layout.py region 'kirby_copy_more' (0x04C24000 - 0x04C25000; the text grows to it):
  +0x000 'KCMR', +0x004 / +0x008 the hooked words found (bl targets, for the record), +0x010 the names, then the code.
A second run on its own output prints nothing (the magic); it lays on an executable with or without the other caves
built after 4edb0479 (they hook neither word nor the list).
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as XL  # noqa: E402
import gigamac_copy_cave as G  # noqa: E402
import kirby_cem_copy_cave as C  # noqa: E402
from ppcasm import Asm, ha  # noqa: E402

CAVE, LIMIT = XL.span('kirby_copy_more')
MAGIC = 0x4B434D52              # 'KCMR'
KIND = 0x43                     # Incineroar
GRANTED = 0xF                   # as Bowser's copy
ROW = (KIND, GRANTED, KIND, G.COPY_VOICE)
NAMES = ('gaogaen', 'gaogaencap')
OFF_NAMES = 0x10
HOOK_BODY = C.HOOK_BODY         # (0x030C4714, 0x2C0A0000, 'cmpwi r10, 0')
HOOK_HAT = C.HOOK_HAT           # (0x030C4834, 0x89670000, 'lbz r11, 0(r7)')
HOOKS = (HOOK_BODY, HOOK_HAT)
RES_KIND = C.CAVE + 8           # kirby_cem_copy_cave.py's res_kind (its loader hook stores r4, the entry's kind)


def slo(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def patched(w):
    try:
        return w(CAVE) == MAGIC
    except KeyError:
        return False


def state(w):
    """what the cave reads: {'end': the list's end-mark address, 'rows', 'tails': {hook: bl target or None}}"""
    assert G.patched(w), 'no gigamac_copy_cave.py copy list (0x%08X)' % G.CAVE
    assert w(C.CAVE) == C.MAGIC, 'no kirby_cem_copy_cave.py cave (0x%08X): its RES_KIND is needed' % C.CAVE
    # the res_kind store at the loader: kirby_cem_copy_cave.py's `res` stub, lis r12, res_kind@ha / stw r4, res_kind@l
    x = w(C.HOOK_RES[0])
    assert G.is_branch(x, True), '0x%08X: 0x%08X, not kirby_cem_copy_cave.py\'s bl' % (C.HOOK_RES[0], x)
    t = G.bl_target(C.HOOK_RES[0], x)
    assert w(t) == G.one('lis r12, 0x%X' % ha(RES_KIND)) and w(t + 4) == G.one('stw r4, %d(r12)' % slo(RES_KIND)), \
        '0x%08X: not kirby_cem_copy_cave.py\'s res stub (res_kind 0x%08X)' % (t, RES_KIND)
    s = {'rows': G.rows(w), 'tails': {}}
    a = G.LIST_AT
    while w(a) != 0xFFFFFFFF:
        a += 16
        assert a < G.LIST_AT + 16 * G.COPY_MAX, 'copy list full'
    s['end'] = a
    assert a + 16 <= G.LIST_AT + 16 * G.COPY_MAX, 'copy list full (COPY_MAX %d)' % G.COPY_MAX
    assert all(w(a + 4 * i) == 0 for i in range(1, 5)), 'the words after the copy list\'s end are not free'
    assert KIND not in [r[0] for r in s['rows']], 'kind 0x%X already in the copy list' % KIND
    for at, orig, text in HOOKS:
        x = w(at)
        if x == orig:
            s['tails'][at] = None
        else:
            assert G.is_branch(x, True), '0x%08X: 0x%08X, not `%s` (0x%08X) nor a bl' % (at, x, text, orig)
            t = G.bl_target(at, x)
            assert not CAVE <= t < LIMIT
            s['tails'][at] = t
    return s


def words_of(text):
    b = text.encode() + b'\0'
    b += b'\0' * (-len(b) % 4)
    return ['.word 0x%08X' % struct.unpack('>I', b[i:i + 4])[0] for i in range(0, len(b), 4)]


def tail(s, hook):
    at, _o, text = hook
    t = s['tails'][at]
    return [text, 'blr'] if t is None else ['b 0x%08X' % t]


def source(s):
    tb, th = s['tails'][HOOK_BODY[0]], s['tails'][HOOK_HAT[0]]
    src = ['.word 0x%08X' % MAGIC, '.word 0x%08X' % (tb or 0), '.word 0x%08X' % (th or 0), '.word 0',
           's_body:'] + words_of(NAMES[0]) + ['s_hat:'] + words_of(NAMES[1])
    # the motion folder: r7 the name, r10 its first byte (the loader's compare replayed by the tail)
    src += ['body:', 'lis r12, 0x%X' % ha(RES_KIND), 'lwz r12, %d(r12)' % slo(RES_KIND), 'cmplwi r12, 0x%X' % KIND,
            'bne body_t', 'lis r7, s_body@ha', 'addi r7, r7, s_body@l', 'lbz r10, 0(r7)', 'body_t:'] + \
        tail(s, HOOK_BODY)
    # the hat: r7 the name (the tail's lbz r11, 0(r7) reads it)
    src += ['hat:', 'lis r12, 0x%X' % ha(RES_KIND), 'lwz r12, %d(r12)' % slo(RES_KIND), 'cmplwi r12, 0x%X' % KIND,
            'bne hat_t', 'lis r7, s_hat@ha', 'addi r7, r7, s_hat@l', 'hat_t:'] + tail(s, HOOK_HAT)
    return '\n'.join(src)


def build(s):
    a = Asm(CAVE)
    a.asm(source(s))
    code = a.words()
    assert CAVE + 4 * len(code) <= LIMIT, 'kirby copy more cave too big'
    lab = a.labels
    assert lab['s_body'] == CAVE + OFF_NAMES
    new = {CAVE + 4 * i: x for i, x in enumerate(code)}
    new[HOOK_BODY[0]] = C.bl(HOOK_BODY[0], lab['body'])
    new[HOOK_HAT[0]] = C.bl(HOOK_HAT[0], lab['hat'])
    for i, x in enumerate(ROW + (0xFFFFFFFF,)):
        new[s['end'] + 4 * i] = x
    return a, new


def words(w):
    """{address: (old, new)}: every word the cave writes, its old value asserted (the region free, the list's end
    mark and the free words after it, the hooks as state() found them)"""
    assert not patched(w), 'already applied'
    s = state(w)
    _a, new = build(s)
    out = {}
    for a, x in sorted(new.items()):
        try:
            o = w(a)
        except KeyError:            # past the text: the grown part reads zero
            o = 0
        if CAVE <= a < LIMIT:
            assert o == 0, '0x%08X: 0x%08X in the region (not free)' % (a, o)
        elif a == s['end']:
            assert o == 0xFFFFFFFF
        elif s['end'] < a < s['end'] + 20:
            assert o == 0
        else:
            assert a in (HOOK_BODY[0], HOOK_HAT[0])
            t = s['tails'][a]
            assert o == ([h[1] for h in HOOKS if h[0] == a][0] if t is None else C.bl(a, t))
        out[a] = (o, x)
    return out


def args(w):
    if patched(w):
        return []
    return XL.grow_args(LIMIT) + ['0x%08X=0x%08X' % (a, n) for a, (_o, n) in sorted(words(w).items())]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpx', required=True, help='an executable with gigamac_copy_cave.py and kirby_cem_copy_cave.py')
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
        asm, _new = build(s)
        print('kirby copy more cave: 0x%08X-0x%08X (%d words); copy row %s at 0x%08X; chained: %s' % (
            CAVE, asm.pc, (asm.pc - CAVE) // 4, ', '.join('0x%X' % x for x in ROW), s['end'],
            ', '.join('0x%08X -> 0x%08X' % (h, t) for h, t in sorted(s['tails'].items()) if t) or 'none'),
            file=sys.stderr)
    else:
        print('kirby copy more cave: already applied', file=sys.stderr)


if __name__ == '__main__':
    main()
