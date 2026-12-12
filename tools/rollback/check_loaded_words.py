#!/usr/bin/env python3
"""Check the code words Cemu's Smash 4 patches compare at run time against what Cemu's loader leaves in memory (0174).

    check_loaded_words.py cross_f.rpx [more.rpx ...]

The patches check the game's code before hooking it ({ address, word, "what" } tables in cemu/patches/0*.patch, read with
memory_readU32 once the game is loaded). Their words are read from the exe file, but Cemu's RPL loader rewrites every place a
relocation points at a system library (an import): a call (REL24) is out of a bl's reach from the game's code, so the loader
makes it an absolute bla to a far-jump trampoline (RPLLoader_ApplySingleReloc). Run 109 (0172's pass 3) refused to install for
that: 0x03384EC8 read 0x48E10D63 (bla 0x00E10D60) for the exe's bl 0x04B78548 (nn_fp's GetFriendRelationship).

0174's RbWordAsLoaded takes a bl read as a bla, so a checked REL24 import call is reported as fine, unless its entry says the patch
hooks that word ("HOOK" in its text): a hook compares the exact word (HookExact) and is never placed on the loaded bla (0181: 0177's
hook at 0x02FF0BE0, coreinit's memcpy, never placed on any PC in runs 114 - 124). Any other relocation to an import (an address's
halves, a pointer) is an ERROR: the loaded word differs from the file's and no check allows it. The entries are the patches' as
applied in order (a line a later patch removes is gone).
Exit status 1 on an ERROR. The files are only read.
"""
import glob
import os
import re
import struct
import sys
import zlib

SHT_RELA = 4
SHT_RPL_IMPORTS = 0x80000002
R_PPC_REL24 = 10
TEXT_ADDR = 0x02000020   # cross_f's .text (the relocation section that targets it)


def import_relocs(path):
    """{offset: relocation type} for each relocation in .text whose symbol is in an import section."""
    d = open(path, "rb").read()
    shoff = struct.unpack(">I", d[0x20:0x24])[0]
    shentsize, shnum = struct.unpack(">HH", d[0x2E:0x32])
    secs = [struct.unpack(">10I", d[shoff + i * shentsize:shoff + i * shentsize + 40]) for i in range(shnum)]

    def data(i):
        s = secs[i]
        b = d[s[4]:s[4] + s[5]]
        return zlib.decompress(b[4:]) if s[2] & 0x08000000 else b

    out = {}
    for i, s in enumerate(secs):
        if s[1] != SHT_RELA or s[7] >= len(secs) or secs[s[7]][3] != TEXT_ADDR:
            continue
        r, st = data(i), data(s[6])
        for k in range(0, len(r) - 11, 12):
            off, info, _ = struct.unpack(">IIi", r[k:k + 12])
            sym = info >> 8
            shndx = struct.unpack(">H", st[sym * 16 + 14:sym * 16 + 16])[0]
            if shndx < len(secs) and secs[shndx][1] == SHT_RPL_IMPORTS:
                out[off] = info & 0xFF
    return out


def checked_words(repo, patches=None):
    """(patch, address, word, line) for each { 0x0XXXXXXX, 0xXXXXXXXX, ... } entry the patches add and no later patch removes."""
    pat = re.compile(r"\{\s*0x(0[0-9A-Fa-f]{7}),\s*0x([0-9A-Fa-f]{8})\b")
    live = {}                                  # an added line (without its +) -> its entries; a later patch's - line drops it
    paths = patches if patches is not None else sorted(glob.glob(os.path.join(repo, "cemu", "patches", "0*.patch")))
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if ln.startswith("+++") or ln.startswith("---") or ln[:1] not in "+-":
                    continue
                ms = list(pat.finditer(ln))
                if not ms:
                    continue
                key = ln[1:].strip()
                if ln.startswith("-"):
                    live.pop(key, None)
                else:
                    live[key] = [(os.path.basename(p), int(m.group(1), 16), int(m.group(2), 16), ln.strip()) for m in ms]
    return [e for es in live.values() for e in es]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    repo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    words = list(checked_words(repo))
    errors = 0
    for exe in argv[1:]:
        rel = import_relocs(exe)
        print(f"{os.path.basename(exe)}: {len(rel)} relocations to imports in .text; {len(words)} checked words in the patches")
        for patch, a, w, ln in words:
            t = rel.get(a, rel.get(a + 2))
            if t is None:
                continue
            if t == R_PPC_REL24 and (w & 0xFC000003) == 0x48000001 and "HOOK" in ln:
                errors += 1
                print(f"  ERROR  {patch} 0x{a:08x} 0x{w:08x}: an import call the patch hooks with its exact word: loaded as a bla, the "
                      f"hook is never placed: {ln[:100]}")
            elif t == R_PPC_REL24 and (w & 0xFC000003) == 0x48000001:
                print(f"  ok     {patch} 0x{a:08x} 0x{w:08x}: an import call, loaded as a bla (0174's RbWordAsLoaded allows it)")
            else:
                errors += 1
                print(f"  ERROR  {patch} 0x{a:08x} 0x{w:08x}: relocation type {t} to an import, the loaded word differs: {ln[:100]}")
    print(f"{errors} ERROR")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
