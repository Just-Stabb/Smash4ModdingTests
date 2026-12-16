#!/usr/bin/env python3
"""Yuya's drain on the damage panels (fighters/yuya/README.md "Drain HUD"): tools/yuya_drain_hud_cave.c, compiled with
clang --target=powerpc-unknown-eabi -mcpu=750 and linked with ld.lld at CAVE, put in the panel update chain.

  python3 tools/yuya_drain_hud_cave.py --rpx IN.rpx [--out ARGS.txt] [--info]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)
  python3 tools/yuya_drain_hud_cave_test.py OUT.rpx IN.rpx      (unicorn: the words, the chain, the panel)

IN: the release chain's executable after team_vars (exe_chain.py), with or without this cave (with it: rebuilt in
place, the same words).
- CAVE - GROW: tools/exe_layout.py's region 'yuya_drain_hud' (0x04C36000 - 0x04C37000; the text grown to it): the header
  (yd_head: 'YDH1', version, the update it chained), code, then the atoms and the per-slot tables (.bss).
- PANEL_VT (InfoGadgetDmg's update, a data word with no relocation): yd_panel_hook, chaining the update that was there
  (read with Mewtwo's cave taken out: tools/mewtwo_cave.py without, i.e. Lucario's hook), then Mewtwo's cave laid over
  it (mewtwo_cave.layer: his hook outermost, his header now chaining this one). Those two words and the region are all
  it writes; no code word, no import relocation.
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

SRC_C = os.path.join(HERE, 'yuya_drain_hud_cave.c')
CAVE, GROW = R.span('yuya_drain_hud')
PANEL_VT = R.PANEL_VT
MAGIC = 0x59444831              # 'YDH1'
H_PREV = CAVE + 8
CFLAGS = M.CFLAGS


def compile_link(workdir, defs):
    oc, elf, ld = (os.path.join(workdir, n) for n in ('c.o', 'cave.elf', 'cave.ld'))
    subprocess.run(['clang'] + CFLAGS + ['-c', SRC_C, '-o', oc], check=True)
    with open(ld, 'w') as f:
        f.write('SECTIONS {\n  .text 0x%08X : { *(.ydhead) *(.text*) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) }\n'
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
    """IMG seen without this cave (an R.View: the panel word, or Mewtwo's header word that chains this cave, back to
    the update this cave chained; its region 0); IMG itself when it has none"""
    if not has(img):
        return img
    words = {}
    if CAVE <= img.w(PANEL_VT) < GROW:
        words[PANEL_VT] = img.w(H_PREV)
    else:
        home = M.find(img)
        if home and CAVE <= img.w(home[0] + 8) < GROW:
            words[home[0] + 8] = img.w(H_PREV)
    return R.View(img, words, zero=[(CAVE, GROW)])


def build(img):
    """(words, info): this cave over IMG (seen without Mewtwo's cave: mewtwo_cave.without), IMG with or without it"""
    again = has(img)
    view = without(img)
    prev = view.w(PANEL_VT)
    assert 0x02000000 <= prev < 0x05000000 and not CAVE <= prev < GROW, 'the panel update 0x%08X' % prev
    for a in range(CAVE, GROW, 4):
        try:
            assert view.w(a) == 0, 'the cave region 0x%08X - 0x%08X is not free (0x%08X)' % (CAVE, GROW, a)
        except KeyError:
            break                                       # past the text: grown
    rel = view.relocs()
    assert not any(PANEL_VT + i in rel for i in range(4)), 'the panel word has a relocation'
    with tempfile.TemporaryDirectory() as td:
        blob, syms, end = compile_link(td, dict(yd_prev=prev))
    blob = bytearray(blob)
    assert struct.unpack_from('>I', blob, 0)[0] == MAGIC and syms['yd_head'] == CAVE
    assert struct.unpack_from('>I', blob, 8)[0] == prev
    words = {}
    for i in range(0, GROW - CAVE, 4):
        w = struct.unpack_from('>I', blob, i)[0] if i < len(blob) else 0
        try:
            old = img.w(CAVE + i)
        except KeyError:
            old = 0
        if w or old:
            words[CAVE + i] = w
    words[PANEL_VT] = syms['yd_panel_hook']
    return words, dict(syms=syms, prev=prev, size=len(blob), end=end, again=again)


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
    sys.stderr.write('yuya_drain_hud cave: 0x%08X - 0x%08X (%d bytes + .bss to 0x%08X, %d free), panel -> 0x%08X '
                     '(chained 0x%08X)%s\n' % (CAVE, CAVE + info['size'], info['size'], info['end'], GROW - info['end'],
                                               info['syms']['yd_panel_hook'], info['prev'],
                                               ' (rebuilt over itself)' if info['again'] else ''))
    if a.info:
        for k, v in sorted(info['syms'].items(), key=lambda kv: kv[1]):
            sys.stderr.write('  0x%08X %s\n' % (v, k))


if __name__ == '__main__':
    main()
