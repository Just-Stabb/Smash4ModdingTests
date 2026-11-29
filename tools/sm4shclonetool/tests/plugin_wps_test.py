#!/usr/bin/env python3
"""The shipped Aroma plugin (aroma/sm4shclonetool.wps) as Aroma's plugin loader (WiiUPluginLoaderBackend) reads it,
so a plugin that a console refuses can't ship again (2.1.1: 1.5 - 2.1 shipped one that every console refused with
"Failed to load plugin"):

- its .wups.meta: wups= a version every loader since May 2024 accepts (0.8.1; a 0.9.x plugin is refused, "Incompatible
  version.", by any loader older than that WUPS), name=Sm4shCloneTool, version= the tool's own;
- every section the loader places (SHF_ALLOC) asks for at most 0x40 alignment: the loader puts .text and .data in
  buffers aligned to 0x40 only and refuses ("Failed to load plugin: <path>", nothing after it) a section whose
  sh_addralign the buffer does not meet (1.5 - 2.1: .text at 0x100, from the code cave's .balign 256);
- .text is small (under 256 KB: 1.x reserved the 1 MB code cave there, in the loader's text buffer);
- the code cave's reserve (sCave, in .bss) is patchset.AROMA_CAVE_KB KB + 64 KB, the room the tool checks a patch
  against;
- every import comes from coreinit or Aroma's kernel / notification / function patcher modules;
- (2.3) it uses Aroma's FunctionPatcher for its hooks (libfunctionpatcher's FunctionPatcher_AddFunctionPatch /
  RemoveFunctionPatch linked in, the module's name "homebrew_functionpatcher" for OSDynLoad_Acquire), and removes them
  when the game ends (an ON_APPLICATION_ENDS hook, beside INITIALIZE / DEINITIALIZE_PLUGIN and ON_APPLICATION_START);
- its buildtimestamp is before Jan 25 2026: the loader since v0.4.0 (2026-04) disables a WUPS 0.7.1 - 0.9.0 plugin
  built on or after that day as possibly having newlib's "reent bug" (PluginManagement.cpp hasPossiblyReentBug; the
  Makefile sets the build date to its May 2024 toolchain's).

  python3 tools/sm4shclonetool/tests/plugin_wps_test.py [PLUGIN.wps]
"""
import datetime
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
from sm4shclonetool import VERSION  # noqa: E402
from sm4shclonetool import patchset as PS  # noqa: E402

WPS = os.path.join(TOOL, 'aroma', 'sm4shclonetool.wps')
# the WUPS versions every Aroma plugin loader since v0.3.3 (2024-05-10) accepts: 0.8.1 came in on 2024-05-05
# (PluginMetaInformationFactory.cpp); 0.8.2 (2024-12), 0.9.0 (2026-01) and 0.9.1 (2026-04) only in later loaders
WUPS_OK = ('0.8.1',)
TEXT_MAX = 256 * 1024
ALIGN_MAX = 0x40
# (2.3) homebrew_functionpatcher: Aroma's FunctionPatcher module, which the plugin's hooks go through (its memory is
# out of the game's branches' reach). The libfunctionpatcher it is built with (aroma/Makefile) finds the module at run
# time (OSDynLoad_Acquire / FindExport, coreinit imports), as libnotifications finds homebrew_notifications, so the
# .wps has no import from either; both are allowed so that a library that links them directly (as libkernel links
# homebrew_kernel) still passes: they are modules of every Aroma (FunctionPatcherModule is one of its base modules).
IMPORTS_OK = ('coreinit', 'homebrew_kernel', 'homebrew_notifications', 'homebrew_functionpatcher')
# the WUPS 0.8.1 hook types (wups/hooks.h wups_loader_hook_type_t) the plugin must have
HOOKS_NEEDED = {15: 'INITIALIZE_PLUGIN', 16: 'DEINITIALIZE_PLUGIN', 17: 'ON_APPLICATION_START', 21: 'ON_APPLICATION_ENDS'}

REENT_THRESHOLD = datetime.date(2026, 1, 25)
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')

SHF_ALLOC, SHF_RPL_ZLIB = 0x2, 0x08000000
SHT_SYMTAB, SHT_NOBITS, SHT_RPL_IMPORTS = 2, 8, 0x80000002


class Rpl:
    """the sections of a Wii U RPL / .wps (big-endian ELF32; a section with SHF_RPL_ZLIB holds u32 size + zlib)"""

    def __init__(self, data):
        if data[:4] != b'\x7fELF' or data[4] != 1 or data[5] != 2:
            raise ValueError('not a big-endian ELF32 file')
        shoff, = struct.unpack_from('>I', data, 0x20)
        shentsize, shnum, shstrndx = struct.unpack_from('>HHH', data, 0x2E)
        self.d = data
        self.secs = [struct.unpack_from('>10I', data, shoff + i * shentsize) for i in range(shnum)]
        names = self.data(shstrndx)
        self.names = [names[s[0]:names.index(b'\0', s[0])].decode() for s in self.secs]

    def data(self, i):
        _n, typ, flags, _a, off, size = self.secs[i][:6]
        if typ == SHT_NOBITS or size == 0:
            return b''
        b = self.d[off:off + size]
        if flags & SHF_RPL_ZLIB:
            n, = struct.unpack_from('>I', b, 0)
            b = zlib.decompress(b[4:])
            if len(b) != n:
                raise ValueError('section %d: inflated %d bytes, the header says %d' % (i, len(b), n))
        return b

    def size(self, i):
        """the section's size in memory (inflated / NOBITS)"""
        s = self.secs[i]
        return s[5] if s[1] == SHT_NOBITS else len(self.data(i))

    def index(self, name):
        return self.names.index(name)

    def meta(self):
        kv = {}
        for e in self.data(self.index('.wups.meta')).split(b'\0'):
            k, eq, v = e.decode('latin-1').partition('=')
            if eq and k not in kv:
                kv[k] = v
        return kv

    def symbols(self):
        """{name: (value, size, section index)}"""
        out = {}
        for i, s in enumerate(self.secs):
            if s[1] != SHT_SYMTAB:
                continue
            sym, strs = self.data(i), self.data(s[6])
            for o in range(0, len(sym), 16):
                st_name, val, size, _info, _other, shndx = struct.unpack_from('>IIIBBH', sym, o)
                if st_name:
                    out[strs[st_name:strs.index(b'\0', st_name)].decode()] = (val, size, shndx)
        return out

    def imports(self):
        """[(module, kind, symbol)] from the .fimport_* / .dimport_* sections and the symbols in them"""
        mods = {}
        for i, s in enumerate(self.secs):
            if s[1] == SHT_RPL_IMPORTS:
                b = self.data(i)
                mods[i] = (b[8:b.index(b'\0', 8)].decode(), self.names[i].split('_')[0].lstrip('.'))
        out = [(m, k, n) for n, (_v, _s, shn) in self.symbols().items() if shn in mods for m, k in [mods[shn]]]
        return sorted(out), sorted(set(m for m, _k in mods.values()))


def build_date(stamp):
    """the loader's parseBuildDate: "Mmm dd yyyy ..." (month at 0, day at 4, year at 7); None where it reads 0"""
    if not stamp or len(stamp) < 11 or stamp[:3] not in MONTHS:
        return None
    day, year = re.match(r'\s*(\d*)', stamp[4:]).group(1), re.match(r'\s*(\d*)', stamp[7:]).group(1)
    try:
        return datetime.date(int(year), MONTHS.index(stamp[:3]) + 1, int(day))
    except ValueError:
        return None


def checks(path=WPS):
    """[(what, got, want)]"""
    r = Rpl(open(path, 'rb').read())
    meta = r.meta()
    out = [('the .wps\'s .wups.meta: wups=%s (one of %s, accepted by every Aroma plugin loader since May 2024), '
            'name=%s, version=%s (the tool\'s v%s)' % (meta.get('wups'), '/'.join(WUPS_OK), meta.get('name'),
                                                       meta.get('version'), VERSION),
            (meta.get('wups') in WUPS_OK, meta.get('name'), meta.get('version')),
            (True, 'Sm4shCloneTool', 'v' + VERSION))]
    alloc = [(r.names[i], s[8]) for i, s in enumerate(r.secs) if s[2] & SHF_ALLOC]
    out.append(('the .wps\'s loaded sections ask for at most 0x%X alignment (the loader\'s buffers; more: "Failed to '
                'load plugin"): %s' % (ALIGN_MAX, ', '.join('%s %d' % a for a in alloc)),
                [a for a in alloc if a[1] > ALIGN_MAX], []))
    text = r.size(r.index('.text'))
    out.append(('the .wps\'s .text: %d KB (under %d KB; the cave is not in it)' % (text >> 10, TEXT_MAX >> 10),
                text < TEXT_MAX, True))
    cave = r.symbols().get('sCave')
    want = PS.AROMA_CAVE_KB * 1024 + 0x10000
    out.append(('the .wps\'s code cave reserve: sCave in .bss, %s bytes (patchset.AROMA_CAVE_KB %d KB + 64 KB)'
                % (cave[1] if cave else '-', PS.AROMA_CAVE_KB),
                (cave is not None and r.names[cave[2]] == '.bss', cave[1] if cave else None), (True, want)))
    imps, mods = r.imports()
    bad = [i for i in imps if i[0] not in IMPORTS_OK]
    out.append(('the .wps\'s imports (%d functions / data from %s) are from %s only'
                % (len(imps), ', '.join(mods), ', '.join(IMPORTS_OK)), bad, []))
    syms = r.symbols()
    ro = b''.join(r.data(i) for i, n in enumerate(r.names) if n in ('.rodata', '.data'))
    hk = r.data(r.index('.wups.hooks')) if '.wups.hooks' in r.names else b''
    types = {struct.unpack_from('>I', hk, o)[0] for o in range(0, len(hk) - 7, 8)}
    out.append(('(2.3) the .wps hooks the game through Aroma\'s FunctionPatcher (FunctionPatcher_InitLibrary / '
                'AddFunctionPatch / RemoveFunctionPatch linked, "homebrew_functionpatcher" looked up) and has the hooks '
                '%s (the game\'s hooks removed at ON_APPLICATION_ENDS)' % ', '.join(HOOKS_NEEDED.values()),
                ([f for f in ('FunctionPatcher_InitLibrary', 'FunctionPatcher_AddFunctionPatch',
                              'FunctionPatcher_RemoveFunctionPatch') if f not in syms],
                 b'homebrew_functionpatcher\0' in ro, sorted(set(HOOKS_NEEDED) - types)), ([], True, [])))
    wv = tuple(int(x) for x in meta.get('wups', '0.0.0').split('.'))
    bd = build_date(meta.get('buildtimestamp'))
    out.append(('the .wps\'s buildtimestamp "%s" is before %s (WUPS %s: the loader disables a 0.7.1 - 0.9.0 plugin built '
                'on or after it, the "reent bug")' % (meta.get('buildtimestamp'), REENT_THRESHOLD, meta.get('wups')),
                not ((0, 7, 1) <= wv < (0, 9, 1)) or (bd is not None and bd < REENT_THRESHOLD), True))
    return out


def main():
    fails = 0
    for what, got, want in checks(sys.argv[1] if len(sys.argv) > 1 else WPS):
        ok = got == want
        fails += not ok
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
