#!/usr/bin/env python3
"""Mewtwo's executable changes (fighters/mewtwo/README.md): the Time Stacks HUD (tools/mewtwo_cave.c, compiled with
clang --target=powerpc-unknown-eabi -mcpu=750, linked with ld.lld at CAVE) and the shadow ball's max count.

  python3 tools/mewtwo_cave.py --rpx IN.rpx [--out ARGS.txt] [--info]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)

IN: the master executable (exe_v46z_gkb21_cem16: Cementoss's cave over Greninja's) or one this already built (then
the new build replaces its own words: the panel update it chained is read back from its header).
- CAVE 0x04C10000 - GROW 0x04C11000: the text region grown past Cementoss's 0x04C10000 (textregion / grow, as his
  cave's second region was), the cave's header (mw_head: magic, version, the update it chained, its hook), code,
  read-only data and tables (.bss: zero in the RPX).
- PANEL_VT (InfoGadgetDmg's update, vtable 0x100871D8 + 0x3C, a data word with no relocation) = mw_panel_hook, which
  runs the update that was there (cem16: cem_panel_hook -> Greninja's gk_panel -> the trait badge -> the game's
  0x02661808) and then mw_panel.
- SB_COUNT 0x10099D08: Mewtwo's article list's shadow ball entry {kind 0x166, max count, 0x027B3E60, 0x027B41FC}:
  8 -> 12 (his up air makes 11 at once, each living 80 frames: the 9th - 11th would not be made).
Every word replaced is asserted first. Rebuilding Cementoss's or Greninja's cave over this executable (their builders
read the panel word as their own): run theirs on the executable without this (`--undo` prints the args that put
PANEL_VT back to the update this one chained), then this one again over theirs.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SRC_C = os.path.join(HERE, 'mewtwo_cave.c')
CAVE = 0x04C10000
GROW = 0x04C11000
PANEL_VT = 0x100871D8 + 0x3C
SB_COUNT = 0x10099D08
SB_KIND = 0x166
SB_OLD, SB_NEW = 8, 12
MAGIC = 0x4D573248              # 'MW2H'
HEAD_PREV = CAVE + 8
CFLAGS = ['--target=powerpc-unknown-eabi', '-mcpu=750', '-O2', '-ffreestanding', '-fno-builtin', '-fno-pic',
          '-fno-common', '-fno-stack-protector', '-fno-jump-tables', '-Wall', '-Werror']


def compile_link(workdir):
    oc, elf, ld = (os.path.join(workdir, n) for n in ('c.o', 'cave.elf', 'cave.ld'))
    subprocess.run(['clang'] + CFLAGS + ['-c', SRC_C, '-o', oc], check=True)
    with open(ld, 'w') as f:
        f.write('SECTIONS {\n  .text 0x%08X : { *(.mwhead) *(.text*) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) }\n'
                '  .bss : { *(.bss*) *(.sbss*) *(COMMON) }\n'
                '  /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }\n}\n' % CAVE)
    subprocess.run(['ld.lld', '-T', ld, '-o', elf, oc, '--no-dynamic-linker', '-static', '-e', '0'], check=True)
    return read_elf(elf)


def read_elf(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fELF' and d[5] == 2, 'a big-endian ELF'
    shoff, = struct.unpack_from('>I', d, 0x20)
    shentsize, shnum, shstrndx = struct.unpack_from('>HHH', d, 0x2E)
    secs = [struct.unpack_from('>10I', d, shoff + i * shentsize) for i in range(shnum)]
    strtab = secs[shstrndx]
    name = lambda off, base: d[base + off:d.index(b'\0', base + off)].decode()  # noqa: E731
    blob = bytearray()
    end = CAVE
    symtab = None
    for s in secs:
        typ, flags, addr, off, size = s[1], s[2], s[3], s[4], s[5]
        if flags & 2 and size:                          # SHF_ALLOC
            assert CAVE <= addr and addr + size <= GROW, '%s 0x%08X + 0x%X outside the cave' % (name(s[0], strtab[4]),
                                                                                                addr, size)
            end = max(end, addr + size)
            if typ != 8:
                if len(blob) < addr + size - CAVE:
                    blob += bytes(addr + size - CAVE - len(blob))
                blob[addr - CAVE:addr - CAVE + size] = d[off:off + size]
        if typ == 2:
            symtab = s
    syms = {}
    strs = secs[symtab[6]]
    for i in range(symtab[5] // 16):
        st_name, st_value, _sz, _info, _o, shndx = struct.unpack_from('>IIIBBH', d, symtab[4] + 16 * i)
        if st_name and shndx:
            syms[name(st_name, strs[4])] = st_value
    return bytes(blob), syms, end


def region_words(img):
    """the cave region's words in IN (0 past the text's end)"""
    out = {}
    for a in range(CAVE, GROW, 4):
        try:
            out[a] = img.w(a)
        except KeyError:
            out[a] = 0
    return out


def chained(img):
    """(the update the hook runs first, whether IN already has this cave)"""
    cur = img.w(PANEL_VT)
    if CAVE <= cur < GROW:
        assert img.w(CAVE) == MAGIC and img.w(CAVE + 12) == cur, 'PANEL_VT 0x%08X in the cave, no header' % cur
        return img.w(HEAD_PREV), True
    assert 0x02000000 <= cur < CAVE, 'the panel update 0x%08X' % cur
    return cur, False


def build(img):
    prev, again = chained(img)
    old = region_words(img)
    if not again:
        assert not any(old.values()), 'the cave region 0x%08X - 0x%08X is not free' % (CAVE, GROW)
    assert img.w(SB_COUNT - 4) == SB_KIND and img.w(SB_COUNT) in (SB_OLD, SB_NEW), \
        'the shadow ball entry: 0x%08X 0x%08X' % (img.w(SB_COUNT - 4), img.w(SB_COUNT))
    rel = img.relocs()
    assert not any(a in rel for a in (PANEL_VT, PANEL_VT + 1, PANEL_VT + 2, PANEL_VT + 3, SB_COUNT)), \
        'a hooked word has a relocation'
    with tempfile.TemporaryDirectory() as td:
        blob, syms, end = compile_link(td)
    blob = bytearray(blob)
    assert struct.unpack_from('>I', blob, 0)[0] == MAGIC and syms['mw_head'] == CAVE
    assert struct.unpack_from('>I', blob, 12)[0] == syms['mw_panel_hook']
    struct.pack_into('>I', blob, 8, prev)
    words = {}
    for i in range(0, GROW - CAVE, 4):
        w = struct.unpack_from('>I', blob, i)[0] if i < len(blob) else 0
        if w or old.get(CAVE + i):
            words[CAVE + i] = w
    words[PANEL_VT] = syms['mw_panel_hook']
    words[SB_COUNT] = SB_NEW
    return words, dict(syms=syms, prev=prev, size=len(blob), end=end, again=again)


def args(words):
    return ['textregion:0x%X' % (GROW - 0x02000000), 'grow:0x%08X' % GROW] + \
        ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def undo_args(img):
    prev, again = chained(img)
    assert again, 'no Mewtwo cave in this executable'
    return ['0x%08X=0x%08X' % (PANEL_VT, prev), '0x%08X=0x%08X' % (SB_COUNT, SB_OLD)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--out')
    ap.add_argument('--info', action='store_true')
    ap.add_argument('--undo', action='store_true', help='print the args that unhook the panel (the cave left inert)')
    a = ap.parse_args()
    import kind_expand as K
    img = K.Image(a.rpx)
    if a.undo:
        print(' '.join(undo_args(img)))
        return
    words, info = build(img)
    out = args(words)
    if a.out:
        open(a.out, 'w').write(' '.join(out) + '\n')
    else:
        print(' '.join(out))
    sys.stderr.write('mewtwo cave: 0x%08X - 0x%08X (%d bytes + .bss to 0x%08X, %d free), panel -> 0x%08X (chained '
                     '0x%08X)%s, shadow ball max %d\n' % (CAVE, CAVE + info['size'], info['size'], info['end'],
                                                          GROW - info['end'], info['syms']['mw_panel_hook'],
                                                          info['prev'], ' (rebuilt over itself)' if info['again'] else '',
                                                          SB_NEW))
    if a.info:
        for k, v in sorted(info['syms'].items(), key=lambda kv: kv[1]):
            sys.stderr.write('  0x%08X %s\n' % (v, k))


if __name__ == '__main__':
    main()
