#!/usr/bin/env python3
"""Mewtwo's executable changes (fighters/mewtwo/README.md): the Time Stacks HUD (tools/mewtwo_cave.c, compiled with
clang --target=powerpc-unknown-eabi -mcpu=750, linked with ld.lld at CAVE) and the shadow ball's max count.

  python3 tools/mewtwo_cave.py --rpx IN.rpx [--out ARGS.txt] [--info]
  python3 tools/rpx_patch.py IN.rpx OUT.rpx $(cat ARGS.txt)

IN: any executable of the release chain (exe_v46z_ui10 + Greninja's cave, the master exe_v46z_gkb21_cemN), with or
without this cave (with it: rebuilt in place, the same words).
- CAVE - GROW: tools/exe_layout.py's region 'mewtwo' (0x04C10000 - 0x04C11000, past Cementoss's 0x04C10000; the text
  region grown to it: textregion / grow), the cave's header (mw_head: magic, version, the update it chained, its hook),
  code, read-only data and tables (.bss: zero in the RPX).
- PANEL_VT (InfoGadgetDmg's update, vtable 0x100871D8 + 0x3C, a data word with no relocation) = mw_panel_hook, which
  runs the update that was there (cem16: cem_panel_hook -> Greninja's gk_panel -> the trait badge -> the game's
  0x02661808) and then mw_panel.
- SB_COUNT 0x10099D08: Mewtwo's article list's shadow ball entry {kind 0x166, max count, 0x027B3E60, 0x027B41FC}:
  8 -> 12 (his up air makes 11 at once, each living 80 frames: the 9th - 11th would not be made).
Every word replaced is asserted first.

A standard step of the other panel caves' builds (tools/exe_layout.py): tools/cementoss_cave.py and
tools/gekkouga_clone_cave.py read the executable through `without()` (this cave taken out: the update word reads as
the update this cave chained, the count 8, the region 0), build their words, then `layer()` lays this cave over them:
their args carry it, its hook outermost and chaining theirs, once. Their `--no-mewtwo` leaves it out (the older
executables' args, byte for byte). `--undo` prints the two words that take this cave out of the chain by hand.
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

SRC_C = os.path.join(HERE, 'mewtwo_cave.c')
CAVE, GROW = R.span('mewtwo')   # 0x04C10000 - 0x04C11000
PANEL_VT = R.PANEL_VT
SB_COUNT = 0x10099D08
SB_KIND = 0x166
SB_OLD, SB_NEW = 8, 12
MAGIC = 0x4D573248              # 'MW2H'
HEAD_PREV = CAVE + 8            # the header's chained update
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


def region_words(img, lo=None, hi=None):
    """the cave region's words in IN (0 past the text's end)"""
    out = {}
    for a in range(CAVE if lo is None else lo, GROW if hi is None else hi, 4):
        try:
            out[a] = img.w(a)
        except KeyError:
            out[a] = 0
    return out


def home_of(img, hook):
    """(lo, hi) of this cave's region in IMG when `hook` is its mw_panel_hook (its header at the start of a region it
    has had: tools/exe_layout.py homes('mewtwo')), else None"""
    for lo, hi in R.homes('mewtwo'):
        if lo <= hook < hi:
            try:
                if img.w(lo) == MAGIC and img.w(lo + 12) == hook:
                    return lo, hi
            except KeyError:
                pass
    return None


def find(img):
    """(lo, hi) of the cave IMG has in the panel chain (its hook the update word), or None"""
    return home_of(img, img.w(PANEL_VT))


def without(img):
    """IMG seen without this cave (an R.View: the update word the update its header chained, the shadow ball count 8,
    its region 0); IMG itself when it has none"""
    home = find(img)
    if not home:
        return img
    return R.View(img, {PANEL_VT: img.w(home[0] + 8), SB_COUNT: SB_OLD}, zero=[home])


def build(img, base=None):
    """(words, info): the cave over IMG. IMG may have it already (rebuilt in place: seen through `without`). BASE: the
    executable the args go onto (default IMG): every word of a copy of this cave in it that the new one doesn't write
    is written 0 (rpx_patch.py writes only the words given)."""
    base = img if base is None else base
    again = find(img) is not None
    view = without(img)
    prev = view.w(PANEL_VT)
    assert 0x02000000 <= prev < 0x05000000, 'the panel update 0x%08X' % prev
    assert not any(lo <= prev < hi for lo, hi in R.homes('mewtwo')), 'the panel update 0x%08X: this cave\'s' % prev
    assert not any(region_words(view).values()), 'the cave region 0x%08X - 0x%08X is not free' % (CAVE, GROW)
    assert view.w(SB_COUNT - 4) == SB_KIND and view.w(SB_COUNT) in (SB_OLD, SB_NEW), \
        'the shadow ball entry: 0x%08X 0x%08X' % (view.w(SB_COUNT - 4), view.w(SB_COUNT))
    rel = view.relocs()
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
        if w:
            words[CAVE + i] = w
    # the words of a copy in BASE (here, or in a home it had) the new one doesn't write: 0
    old = find(base)
    for lo, hi in [(CAVE, GROW)] + ([old] if old else []):
        for a, w in region_words(base, lo, hi).items():
            if w and a not in words:
                words[a] = 0
    words[PANEL_VT] = syms['mw_panel_hook']
    words[SB_COUNT] = SB_NEW
    return words, dict(syms=syms, prev=prev, size=len(blob), end=end, again=again)


def layer(img, words, base=None):
    """(words, info): another cave's WORDS (built over `without(IMG)`) with this cave laid over them: its hook the
    update word, chaining the one WORDS put there (or the one IMG had). BASE: the executable the args go onto (default
    IMG). A word both write is refused, but the update word (this cave's) and a stale word of an old copy of this
    cave the other one writes now (its)."""
    base = img if base is None else base
    view = R.View(without(img), words)
    mine, info = build(view, base)
    out = dict(words)
    for a, w in mine.items():
        if a in words and a != PANEL_VT:
            assert w == 0 and not CAVE <= a < GROW, '0x%08X written by both caves' % a
            continue                                    # an old home's stale word: the other cave's now
        out[a] = w
    return out, info


def args(words):
    return R.grow_args(GROW) + ['0x%08X=0x%08X' % kv for kv in sorted(words.items())]


def undo_args(img):
    home = find(img)
    assert home, 'no Mewtwo cave in this executable'
    return ['0x%08X=0x%08X' % (PANEL_VT, img.w(home[0] + 8)), '0x%08X=0x%08X' % (SB_COUNT, SB_OLD)]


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
