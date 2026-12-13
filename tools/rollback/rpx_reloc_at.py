#!/usr/bin/env python3
"""The relocations of a Wii U RPX at given addresses, and the import each one points to.

    rpx_reloc_at.py FILE.rpx ADDRESS [ADDRESS ...]

For each address (its 4-byte word): one line per relocation that writes into the word, "TYPE -> library::symbol (import)" when its
symbol is in an import section (Cemu's loader rewrites that word: no hook may sit on it), else "TYPE -> 0x........ (+addend)".
Nothing after the address: no relocation. Exit status 1 when any address has an import relocation. The file is only read.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rpx_patch  # noqa: E402

SHT_RELA = 4
SHT_RPL_IMPORTS = 0x80000002
NAMES = {1: "ADDR32", 4: "ADDR16_LO", 5: "ADDR16_HI", 6: "ADDR16_HA", 10: "REL24", 11: "REL14", 109: "GHS_REL16_HA", 110: "GHS_REL16_HI",
         111: "GHS_REL16_LO"}


def _cstr(b, o):
    e = b.find(b"\0", o)
    return b[o:e if e >= 0 else len(b)].decode("latin-1")


class Relocs:
    """Every relocation of every relocation section, by the word it writes (address & ~3)."""

    def __init__(self, d, secs):
        self.by_word = {}
        shstr = rpx_patch.section_data(d, secs[struct.unpack(">H", bytes(d[0x32:0x34]))[0]])
        names = [_cstr(shstr, s[0]) for s in secs]
        for s in secs:
            if s[1] != SHT_RELA or s[6] >= len(secs):
                continue
            rel = rpx_patch.section_data(d, s)
            symsec = secs[s[6]]
            sym = rpx_patch.section_data(d, symsec)
            strtab = rpx_patch.section_data(d, secs[symsec[6]]) if symsec[6] < len(secs) else b""
            for k in range(0, len(rel) - 11, 12):
                off, info, add = struct.unpack(">IIi", rel[k:k + 12])
                si, typ = info >> 8, info & 0xFF
                name_off, value = struct.unpack(">II", sym[si * 16:si * 16 + 8])
                shndx = struct.unpack(">H", sym[si * 16 + 14:si * 16 + 16])[0]
                imp = shndx < len(secs) and secs[shndx][1] == SHT_RPL_IMPORTS
                lib = names[shndx].split("import_", 1)[-1] if imp else ""
                self.by_word.setdefault(off & ~3, []).append((off, typ, value, add, imp, lib, _cstr(strtab, name_off) if strtab else ""))

    def text_at(self, addr):
        out = []
        for off, typ, value, add, imp, lib, name in self.by_word.get(addr & ~3, []):
            t = NAMES.get(typ, "type %d" % typ) + ("@+%d" % (off & 3) if off & 3 else "")
            if imp:
                out.append("%s -> %s::%s (import)" % (t, lib, name or "?"))
            else:
                out.append("%s -> 0x%08X%s%s" % (t, value, " %+#x" % add if add else "", " (%s)" % name if name else ""))
        return out

    def imports_at(self, addr):
        return [r for r in self.by_word.get(addr & ~3, []) if r[4]]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    d, _shoff, _ent, secs = rpx_patch.load(argv[0])
    r = Relocs(d, secs)
    bad = 0
    for a in argv[1:]:
        addr = int(a, 0)
        bad += bool(r.imports_at(addr))
        print("0x%08X %s" % (addr, "; ".join(r.text_at(addr))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
