#!/usr/bin/env python3
"""Lucario's executable changes (fighters/lucario/README.md "Aura Charges"): PLAYER_KEEP and the aura HUD
(tools/lucario_cave.c, compiled with clang --target=powerpc-unknown-eabi -mcpu=750, linked with ld.lld at CAVE).

  python3 tools/lucario_cave.py --rpx IN.rpx [--out ARGS.txt] [--info]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/lucario_cave_test.py OUT.rpx IN.rpx        (unicorn: the variable, the clear, the panel)

IN: an executable of the release chain with hv_var's variables, the clear-all chain and Mewtwo's panel hook (built on
GigaMac v24's d23e83f5, the newest of the chain), with or without this cave (with it: rebuilt in place, the same
words).
- CAVE - GROW: tools/exe_layout.py's region 'lucario' (0x04C1A000 - 0x04C1B000; the text grown to it): the header
  (lk_head: 'LKA1', version, the three words it hooked as they were), code, then lk_keep and the HUD's tables (.bss).
- hv_var's `hvv_zero` (a `b` to the next variable handler: Giga Mac's gf_var, ...) -> lk_var_hook, which answers
  0x3CF (PLAYER_KEEP: a float per player, docs/acmd-extra-commands.md) and hands every other index on.
- the clear-all chain's last `b 0x02FB349C` (tools/outline_cave.py clear_tail: Greninja's gk_clear's in d23e83f5) ->
  lk_clear (PLAYER_KEEP emptied), which goes on to 0x02FB349C.
- PANEL_VT (InfoGadgetDmg's update): lk_panel_hook, chaining the update that was there (read with Mewtwo's cave taken
  out: tools/mewtwo_cave.py without), then Mewtwo's cave laid over it (mewtwo_cave.layer: his hook outermost, chaining
  this one).
Every word replaced is asserted first.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as R  # noqa: E402
import mewtwo_cave as M  # noqa: E402

SRC_C = os.path.join(HERE, 'lucario_cave.c')
CAVE, GROW = R.span('lucario')
PANEL_VT = R.PANEL_VT
MAGIC = 0x4C4B4131              # 'LKA1'
H_PREV, H_NEXT, H_CLEAR, H_KEEP = CAVE + 8, CAVE + 12, CAVE + 16, CAVE + 20
CLEAR_BACK = 0x02FB349C
VAR = 0x3CF                     # PLAYER_KEEP (0x0F0003CF)
CFLAGS = M.CFLAGS


def b_to(at, to):
    off = to - at
    assert -0x2000000 <= off < 0x2000000
    return (18 << 26) | (off & 0x3FFFFFC)


def b_target(at, w):
    assert w >> 26 == 18 and not w & 3, '0x%08X: 0x%08X is no b' % (at, w)
    off = w & 0x3FFFFFC
    return at + (off - 0x4000000 if off & 0x2000000 else off)


def compile_link(workdir, defs):
    oc, elf, ld = (os.path.join(workdir, n) for n in ('c.o', 'cave.elf', 'cave.ld'))
    subprocess.run(['clang'] + CFLAGS + ['-c', SRC_C, '-o', oc], check=True)
    with open(ld, 'w') as f:
        f.write('SECTIONS {\n  .text 0x%08X : { *(.lkhead) *(.text*) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) }\n'
                '  .bss : { *(.bss*) *(.sbss*) *(COMMON) }\n'
                '  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }\n}\n' % CAVE)
    syms = ['--defsym=%s=0x%08X' % kv for kv in sorted(defs.items())]
    subprocess.run(['ld.lld', '-T', ld, '-o', elf, oc, '--no-dynamic-linker', '-static', '-e', '0'] + syms, check=True)
    saved = M.CAVE, M.GROW
    M.CAVE, M.GROW = CAVE, GROW                         # mewtwo_cave.read_elf's bounds
    try:
        return M.read_elf(elf)
    finally:
        M.CAVE, M.GROW = saved


def has(img):
    try:
        return img.w(CAVE) == MAGIC
    except KeyError:
        return False


def without(img):
    """IMG seen without this cave (an R.View: the three hooked words as its header kept them, its region 0); IMG itself
    when it has none. IMG may be seen without Mewtwo's cave (the panel word then this cave's hook) or not (then the
    header Mewtwo's cave chains is this cave's hook: kept, it is his builder's)"""
    if not has(img):
        return img
    words = {}
    import line_test_cave as LT
    hv = LT.find(img.w)['hvv_zero']
    words[hv] = b_to(hv, img.w(H_NEXT))
    ca = img.w(H_CLEAR)
    words[ca] = b_to(ca, CLEAR_BACK)
    if CAVE <= img.w(PANEL_VT) < GROW:
        words[PANEL_VT] = img.w(H_PREV)
    else:
        home = M.find(img)
        if home and CAVE <= img.w(home[0] + 8) < GROW:
            words[home[0] + 8] = img.w(H_PREV)
    return R.View(img, words, zero=[(CAVE, GROW)])


def build(img):
    """(words, info): this cave over IMG (seen without Mewtwo's cave: mewtwo_cave.without), IMG with or without it"""
    import line_test_cave as LT
    import outline_cave as OL
    again = has(img)
    view = without(img)
    s = LT.find(view.w)
    hv, nxt = s['hvv_zero'], s['hvv_next']
    assert view.w(hv) == b_to(hv, nxt)
    ct = OL.clear_tail(view.w)
    prev = view.w(PANEL_VT)
    assert 0x02000000 <= prev < 0x05000000 and not CAVE <= prev < GROW, 'the panel update 0x%08X' % prev
    assert not CAVE <= nxt < GROW and not CAVE <= ct < GROW
    for a in range(CAVE, GROW, 4):
        try:
            assert view.w(a) == 0, 'the cave region 0x%08X - 0x%08X is not free (0x%08X)' % (CAVE, GROW, a)
        except KeyError:
            break                                       # past the text: grown
    rel = view.relocs()
    assert not any(a + i in rel for a in (PANEL_VT, hv, ct) for i in range(4)), 'a hooked word has a relocation'
    defs = dict(lk_prev=prev, lk_hv_next=nxt, lk_ue_out=s['ue_out'], lk_clear_back=CLEAR_BACK)
    with tempfile.TemporaryDirectory() as td:
        blob, syms, end = compile_link(td, defs)
    blob = bytearray(blob)
    assert struct.unpack_from('>I', blob, 0)[0] == MAGIC and syms['lk_head'] == CAVE
    assert struct.unpack_from('>4I', blob, 8) == (prev, nxt, 0, syms['lk_keep'])
    struct.pack_into('>I', blob, 16, ct)
    words = {}
    for i in range(0, GROW - CAVE, 4):
        w = struct.unpack_from('>I', blob, i)[0] if i < len(blob) else 0
        try:
            old = img.w(CAVE + i)
        except KeyError:
            old = 0
        if w or old:
            words[CAVE + i] = w
    words[hv] = b_to(hv, syms['lk_var_hook'])
    words[ct] = b_to(ct, syms['lk_clear'])
    words[PANEL_VT] = syms['lk_panel_hook']
    return words, dict(syms=syms, prev=prev, next=nxt, clear_at=ct, hvv_zero=hv, size=len(blob), end=end, again=again,
                       ue_out=s['ue_out'])


def build_all(img):
    """(words, info): this cave over IMG (a kind_expand.Image), with Mewtwo's cave laid over it (his hook outermost)"""
    view = M.without(img)
    words, info = build(view)
    words, info['mewtwo'] = M.layer(view, words, img)
    return words, info


def args(words):
    return R.grow_args(max(GROW, M.GROW)) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--out')
    ap.add_argument('--info', action='store_true')
    a = ap.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    words, info = build_all(img)
    out = args(words)
    if a.out:
        open(a.out, 'w').write(' '.join(out) + '\n')
    else:
        print(' '.join(out))
    sys.stderr.write('lucario cave: 0x%08X - 0x%08X (%d bytes + .bss to 0x%08X, %d free), panel -> 0x%08X (chained '
                     '0x%08X), hvv_zero 0x%08X -> lk_var_hook (on to 0x%08X), clear 0x%08X -> lk_clear%s\n'
                     % (CAVE, CAVE + info['size'], info['size'], info['end'], GROW - info['end'],
                        info['syms']['lk_panel_hook'], info['prev'], info['hvv_zero'], info['next'], info['clear_at'],
                        ' (rebuilt over itself)' if info['again'] else ''))
    if a.info:
        for k, v in sorted(info['syms'].items(), key=lambda kv: kv[1]):
            sys.stderr.write('  0x%08X %s\n' % (v, k))


if __name__ == '__main__':
    main()
