#!/usr/bin/env python3
"""PowerPC disassembly of an address range of a Wii U RPX (e.g. cross_f.rpx), each word with its relocation.

    rpx_disasm.py FILE.rpx ADDRESS [COUNT | -END]      (COUNT words, default 16; or up to END, exclusive)

Each line: the address, the word, capstone's text, and the relocation the loader applies there (rpx_reloc_at.py's words:
"REL24 -> coreinit::memcpy (import)" when it points at a system library: Cemu's loader rewrites such a word, so a hook must
never sit on it). Needs capstone (pip install capstone). The file is only read.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rpx_patch  # noqa: E402
import rpx_reloc_at  # noqa: E402


def disasm_range(path, start, count):
    from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
    md = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    d, _shoff, _ent, secs = rpx_patch.load(path)
    relocs = rpx_reloc_at.Relocs(d, secs)
    cache = {}
    out = []
    for k in range(count):
        a = start + 4 * k
        w = rpx_patch.read_u32(d, secs, a, cache)
        ins = list(md.disasm(w.to_bytes(4, "big"), a))
        text = ("%s %s" % (ins[0].mnemonic, ins[0].op_str)).strip() if ins else ".word 0x%08x" % w
        rel = "; ".join(relocs.text_at(a))
        out.append("0x%08X  %08X  %-34s%s" % (a, w, text, ("  [" + rel + "]") if rel else ""))
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    start = int(argv[1], 0) & ~3
    count = 16
    if len(argv) > 2:
        count = (int(argv[2][1:], 0) - start + 3) // 4 if argv[2].startswith("-") else int(argv[2], 0)
    print("\n".join(disasm_range(argv[0], start, max(count, 0))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
