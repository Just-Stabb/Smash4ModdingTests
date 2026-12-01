#!/usr/bin/env python3
"""The executable patch as data (1.5, patchset.py): the Aroma plugin's patch file and the Cemu graphic pack, checked
against the patched rpx and run in the existing emulations.

  python3 tools/sm4shclonetool/tests/patchset_test.py PATCHED.rpx VANILLA.rpx WORK [PICKS]

PATCHED: an executable the tool patched (run_all's build 3); VANILLA: the executable it was patched from.
Checks:
- export: from VANILLA with PATCHED's registry; the same patch set from PATCHED itself (its vanilla view);
- the patch set applied at the tool's own base without veneers = PATCHED's memory image byte for byte (the code
  section, every data section), but for the marker block; its game words = the words PATCHED's marker records;
- the plugin file: read back = the patch set; its cave with the veneers undone = the rpx's cave;
- relocated as the 2.3 plugin places it (the cave in its memory at 0x81238000, as the memory mapping module's memory
  at 0x80000000 and up, every hook through FunctionPatcher's jump stub, which clobbers r11 / ctr, the bl hooks
  through the plugin's stubs: patchset.apply_far with FunctionPatcherMock) and as Cemu evaluates the graphic pack (a
  256-aligned cave at 0x01800100): the hook emulations of extras_test.py (results call, sound aliases, Kirby's grant /
  resources / names / voice bound / copy scripts / copy bank) and random_select_test.py (refill, pick, remove, count,
  helper, stage refill), (2.5) stage_motion_test.py (bound collision following its bone on the stage clones, carrying
  a fighter; vanilla stages untouched), (2.9) stage_extras_test.py (Hyrule Castle 64's tornado, restarting animations,
  the item area event), (2.6) stage_gimmicks_test.py (the damage floors' answer, the ladders, springs
  and water the setup makes; vanilla stages untouched), (2.7) stage_hazards_test.py (conveyors, wind, the barrel cannon,
  damage shapes, breaking / falling platforms), (2.8) stage_anim_test.py (animations once / on an event), (2.10) stage_logic_test.py (the
  stage logic interpreter and its example rule sets), and the
  custom-move map 0x02A4D40C, all as on PATCHED; every hook made through
  FunctionPatcher, every veneer reaching its target; the hooks' liveness proof (meta far_hooks);
- the plugin's own C code (aroma/src/patch_core.c, compiled for this PC with plugin_host.c and its mock
  FunctionPatcher): the same game words, hooks, jump stubs and cave bytes (stubs included) as patchset.apply_far with
  the cave at 0x8xxxxxxx; it refuses (and writes nothing) on a changed word, a damaged file, another title, a changed
  word under another update version (any update number with v288's code is accepted, 2.2.1), a 2.2 (format 1) patch,
  a hook FunctionPatcher refuses (the hooks added before it removed), a cave too big for the plugin;
- the Cemu files parsed by a strict parser of Cemu's patches.txt (Cemuhook) syntax and expression rules (labels,
  ha() / lo(), 8 MB cave-relative addresses, module addresses inside its sections), rules.txt's [Definition];
  moduleMatches = Cemu's checksum of the vanilla file;
- ppcflow's register decoder against capstone on the game's code (when capstone is installed).
"""
import contextlib
import io
import os
import re
import shutil
import struct
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
sys.path.insert(0, HERE)
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import patchset as PS  # noqa: E402
from sm4shclonetool import gamerel as G  # noqa: E402
from sm4shclonetool import ppcflow as FL  # noqa: E402
from sm4shclonetool import clone_extras as CE  # noqa: E402
from sm4shclonetool import roster as R  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402

FAILS = []
PLUGIN_BASE = 0x00908000            # 2.2's assumed plugin area (below 0x02000000), = LINK mod 0x10000: patchset.apply
FAR_BUF = 0x81234560                # (2.3) the plugin's .bss buffer in the memory mapping module's memory (unaligned)
FAR_BASE = 0x81238000               # the cave in it, = LINK mod 0x10000
CEMU_BASE = 0x01800100              # a Cemu code cave (256-aligned, from 0x01800000), not = LINK mod 0x10000


def check(what, got, want=True):
    ok = got == want
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)), flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class Overlay:
    """an executable's memory with words replaced and an extra block (the cave), for the emulations"""

    def __init__(self, vanilla, words, base, blob, reg, extra=None):
        self.v = Rpx(vanilla)
        self.secs = self.v.secs
        self.words = dict(words)
        self.base, self.blob, self.reg = base, bytes(blob), reg
        self.extra = dict(extra or {})          # (2.3) more blocks: FunctionPatcher's jump heap

    def memory(self):
        out = {}
        for a, b in self.v.memory().items():
            b = bytearray(b)
            for w, v in self.words.items():
                if a <= w < a + len(b):
                    struct.pack_into('>I', b, w - a, v)
            out[a] = bytes(b)
        out[self.base] = self.blob
        out.update(self.extra)
        return out

    def r32(self, a):
        if a in self.words:
            return self.words[a]
        if self.base <= a < self.base + len(self.blob):
            return struct.unpack_from('>I', self.blob, a - self.base)[0]
        for b, blob in self.extra.items():
            if b <= a < b + len(blob):
                return struct.unpack_from('>I', blob, a - b)[0]
        return self.v.r32(a)


def plugin_image(ps, vanilla, base):
    """patchset.apply (2.2's plugin, Cemu's placement) at base on the vanilla image: (game words, cave bytes)"""
    img = PS.Image(Rpx(vanilla))
    words = PS.apply(ps, img.read, img.write, base)
    cave = b''.join(struct.pack('>I', img.extra[base + i]) for i in range(0, ps.size, 4))
    return words, cave


def far_image(ps, vanilla, base=FAR_BASE, refuse_at=None):
    """(2.3) patchset.apply_far at base on the vanilla image through FunctionPatcherMock: (every game word written,
    hooks included {addr: word}, the cave and its stubs, the mock, apply_far's result)"""
    img = PS.Image(Rpx(vanilla))
    fp = PS.FunctionPatcherMock(img.read, img.write, refuse_at=refuse_at)
    r = PS.apply_far(ps, img.read, img.write, base, fp)
    cave = b''.join(struct.pack('>I', img.extra[base + i]) for i in range(0, r['size'], 4))
    words = dict(r['words'])
    words.update({p['addr']: p['word'] for p in fp.patches})
    return words, cave, fp, r


def far_overlay(ps, vanilla, reg, base=FAR_BASE):
    """(2.3) the game as the 2.3 plugin leaves it, for the emulations: the hooks `ba` to FunctionPatcher's jump stubs
    (lis r11 / ori r11 / mtctr r11 / bctr, the jump heap at patchset.FP_HEAP), the cave and the bl hooks' stubs at
    base (0x8xxxxxxx)"""
    words, cave, fp, r = far_image(ps, vanilla, base)
    return Overlay(vanilla, words, base, cave, reg, extra={PS.FP_HEAP: fp.heap_bytes()}), fp


# ---------------------------------------------------------------- (2.4) the game where a console's loader puts it
CON_DC, CON_DD = 0x0A000000, 0x01004000      # the code at 0x0C000000 (a Wii U's), the data moved too (not by 64 KB)


class Moved:
    """the game's link addresses -> where the loader put them (and back): its code and data groups' moves (the
    moved ranges must not overlap the link ranges, so either way is unambiguous)"""

    def __init__(self, con, deltas):
        self.r = [(lo, hi, deltas.get(g, 0)) for g, (lo, hi) in ((G.CODE, con['code']), (G.DATA, con['data']))]
        self.deltas = dict(deltas)
        for lo, hi, d in self.r:
            assert not d or not (lo < hi + d and lo + d < hi), 'overlapping move'

    def to(self, v):
        for lo, hi, d in self.r:
            if lo <= v < hi:
                return (v + d) & 0xFFFFFFFF
        return v

    def back_data(self, v):
        lo, hi, d = self.r[1]
        return (v - d) & 0xFFFFFFFF if lo + d <= v < hi + d else v

    def back(self, v):
        for lo, hi, d in self.r:
            if lo + d <= v < hi + d:
                return (v - d) & 0xFFFFFFFF
        return v


class TransUc:
    """a unicorn engine whose callers use the game's link addresses (the emulations' hard-wired game addresses, the
    registers they set and read, the addresses they read and write) over a game loaded where a console puts it"""

    def __init__(self, uc, mv):
        self._uc, self._mv = uc, mv

    def mem_map(self, a, n, *x):
        return self._uc.mem_map(a, n, *x)

    def mem_write(self, a, d):
        return self._uc.mem_write(self._mv.to(a), d)

    def mem_read(self, a, n):
        return self._uc.mem_read(self._mv.to(a), n)

    def reg_write(self, r, v):
        return self._uc.reg_write(r, self._mv.to(v & 0xFFFFFFFF))

    def reg_read(self, r):
        # lr / pc back to the link address (a hook's return); the other registers as they are: a value can be an id
        # in the moved range (a sound id 0x0C24....), and a moved pointer still works (to() keeps it)
        # (a data pointer, returned by a getter, back too)
        from unicorn import ppc_const as P
        v = self._uc.reg_read(r)
        return self._mv.back(v) if r in (P.UC_PPC_REG_LR, P.UC_PPC_REG_PC) else self._mv.back_data(v)

    def emu_start(self, b, u, timeout=0, count=0):
        return self._uc.emu_start(self._mv.to(b), self._mv.to(u), timeout, count)

    def hook_add(self, htype, cb, user_data=None, begin=1, end=0, *a):
        from unicorn import UC_HOOK_CODE
        mv = self._mv
        if htype == UC_HOOK_CODE:
            f = lambda uc, addr, size, ud: cb(self, mv.back(addr), size, ud)  # noqa: E731
        else:
            f = lambda uc, acc, addr, size, v, ud: cb(self, acc, mv.back(addr), size, v, ud)  # noqa: E731
        if begin <= end:
            begin, end = mv.to(begin), mv.to(end)
        return self._uc.hook_add(htype, f, user_data, begin, end, *a)

    def __getattr__(self, k):
        return getattr(self._uc, k)


_TRANS = {'mv': None}


def trans_uc(module):
    """module's Uc (an emulation's unicorn) replaced by one that makes a TransUc while _TRANS['mv'] is set"""
    real = module.__dict__.get('_RealUc') or module.Uc
    module._RealUc = real

    def make(*a):
        u = real(*a)
        return TransUc(u, _TRANS['mv']) if _TRANS['mv'] else u
    module.Uc = make


class RelocOverlay(Overlay):
    """(2.4) Overlay of the game as the console's loader leaves it (its code and data moved by mv, every relocation
    of the file applied: gamerel.relocated_memory) with the patch's words at their moved addresses (words: {console
    address: word}); r32 takes link addresses"""

    def __init__(self, vanilla, words, base, blob, reg, mv, extra=None):
        Overlay.__init__(self, vanilla, words, base, blob, reg, extra)
        self.mv = mv
        self.secs = [list(x) for x in self.v.secs]
        for x in self.secs:
            if x[1] == 8 and x[3]:
                x[3] = mv.to(x[3])
        self._mem = None

    def memory(self):
        if self._mem is None:
            out = {}
            for a, b in G.relocated_memory(self.v, self.mv.deltas, G.GameRelocs(self.v, strict=False)).items():
                b = bytearray(b)
                for w, val in self.words.items():
                    if a <= w < a + len(b):
                        struct.pack_into('>I', b, w - a, val)
                out[a] = bytes(b)
            out[self.base] = self.blob
            out.update(self.extra)
            self._mem = out
        return self._mem

    def r32(self, a):
        c = self.mv.to(a)
        if c in self.words:
            return self.words[c]
        for b, blob in self.memory().items():
            if b <= c < b + len(blob):
                return struct.unpack_from('>I', blob, c - b)[0]
        raise KeyError(hex(a))


def console_image(ps, vanilla, deltas, base=FAR_BASE):
    """(2.4) apply_far with the game where a console puts it: (every game word written, hooks included {console addr:
    word}, the cave and its stubs, the mock, apply_far's result, the relocated memory)"""
    mem = G.relocated_memory(Rpx(vanilla), deltas)
    ext = {}

    def read(a):
        if a in ext:
            return ext[a]
        for b, d in mem.items():
            if b <= a < b + len(d):
                return struct.unpack_from('>I', d, a - b)[0]
        raise KeyError(hex(a))

    def write(a, w):
        ext[a] = w & 0xFFFFFFFF
    fp = PS.FunctionPatcherMock(read, write)
    r = PS.apply_far(ps, read, write, base, fp, deltas)
    cave = b''.join(struct.pack('>I', ext[base + i]) for i in range(0, r['size'], 4))
    words = dict(r['words'])
    words.update({p['addr']: p['word'] for p in fp.patches})
    return words, cave, fp, r, mem


def console_overlay(ps, vanilla, reg, deltas, base=FAR_BASE):
    words, cave, fp, r, _mem = console_image(ps, vanilla, deltas, base)
    return RelocOverlay(vanilla, words, base, cave, reg, Moved(ps.console, deltas),
                        extra={PS.FP_HEAP: fp.heap_bytes()}), fp


def rpx_console_overlay(patched, reg, deltas):
    """(2.4) the tool's patched cross_f.rpx as a console's loader leaves it: moved by deltas, every relocation of the
    file applied (the game's and the ones the tool added for its own words). Its code space is in its .text, so it
    moves with the code (the overlay's base: its link address, the cave labels where the emulations expect them)"""
    x = Rpx(patched)
    gr = G.GameRelocs(x, strict=False)
    mv = Moved({'code': gr.ranges[G.CODE], 'data': gr.ranges[G.DATA]}, deltas)
    return RelocOverlay(patched, {}, PS.LINK, b'\0' * 4, reg, mv)


# ---------------------------------------------------------------- the emulations on an overlay
def emulate(name, overlay, patched, vanilla, reg, picks, fp=None):
    """extras_test.py / random_select_test.py and the custom-move map on the overlay; [failed check names].
    fp (2.3): the FunctionPatcherMock whose jump stubs the overlay holds: which of them the emulations run is counted
    (each one writes r11 and ctr, as on the console)"""
    import extras_test as ET
    import random_select_test as RT
    import stage_motion_test as MT
    import stage_gimmicks_test as GT
    import stage_hazards_test as HT
    import stage_anim_test as AT
    import stage_extras_test as XT
    import stage_logic_test as LT
    real_find = X.find_marker
    real_rpx = (ET.Rpx, RT.Rpx, MT.Rpx, GT.Rpx, HT.Rpx, AT.Rpx, XT.Rpx, LT.Rpx)
    real_m = (ET.M, RT.M, MT.M, GT.M, HT.M)
    ran = set()
    real_uc = (ET.Uc, RT.Uc, MT.Uc, GT.Uc, HT.Uc)
    mv = getattr(overlay, 'mv', None)
    trans_uc(ET)
    trans_uc(RT)
    trans_uc(MT)
    trans_uc(GT)
    trans_uc(HT)
    from unicorn import UC_HOOK_CODE

    def hooked(cls):
        class H(cls):
            def __init__(self, path, *a):
                _TRANS['mv'] = mv if path == 'OVERLAY' else None     # (2.4) the game where the console put it
                try:
                    cls.__init__(self, path, *a)
                finally:
                    _TRANS['mv'] = None
                if path == 'OVERLAY' and fp is not None and fp.jumps:
                    self.mu.hook_add(UC_HOOK_CODE, lambda uc, addr, size, ud: ran.add(addr & ~(PS.FP_SLOT - 1)),
                                     begin=min(fp.jumps), end=max(fp.jumps))
        return H
    ET.M, RT.M, MT.M, GT.M, HT.M = hooked(ET.M), hooked(RT.M), hooked(MT.M), hooked(GT.M), hooked(HT.M)

    def find(x):
        if isinstance(x, Overlay):
            return x.base, {'registry': x.reg}
        return real_find(x)

    def rpx(path):
        return overlay if path == 'OVERLAY' else Rpx(path)

    def labels(m, v):
        lay = X.layout(PS.LINK, reg)
        _w, info = CE.build(v.w, reg['fighters'], R.KINDS.index, *lay['extras'])
        return {k: a - PS.LINK + overlay.base for k, a in info['labels'].items()}
    out = []
    X.find_marker = find
    ET.Rpx = RT.Rpx = MT.Rpx = GT.Rpx = HT.Rpx = AT.Rpx = XT.Rpx = LT.Rpx = rpx
    ml = ET.m_labels
    ET.m_labels = labels
    try:
        mods = [(ET, ['extras_test.py', 'OVERLAY', vanilla]), (RT, ['random_select_test.py', 'OVERLAY', str(picks)])]
        if reg.get('stages'):                       # (2.5) stage motion: the generic stage's update on the image
            mods.append((MT, ['stage_motion_test.py', 'OVERLAY']))
            mods.append((GT, ['stage_gimmicks_test.py', 'OVERLAY']))   # (2.6) the stage file's gimmicks
            mods.append((HT, ['stage_hazards_test.py', 'OVERLAY']))    # (2.7) its hazards
            mods.append((AT, ['stage_anim_test.py', 'OVERLAY']))       # (2.8) its animations' events
            mods.append((XT, ['stage_extras_test.py', 'OVERLAY']))     # (2.9) the tornado, restarts, items
            mods.append((LT, ['stage_logic_test.py', 'OVERLAY']))      # (2.10) the stage logic
        for mod, argv in mods:
            del mod.FAILS[:]
            buf = io.StringIO()
            sys.argv = argv
            with contextlib.redirect_stdout(buf):
                try:
                    mod.main()
                except SystemExit:
                    pass
            text = buf.getvalue()
            oks = sum(1 for x in text.splitlines() if x.startswith('ok'))
            check('%s: %s on the relocated image: %d ok, 0 failed' % (name, argv[0], oks),
                  ([x for x in text.splitlines() if x.startswith('FAIL')][:3], oks > 10), ([], True))
            out += list(mod.FAILS)
        # the custom-move map (run_all's customs_check), as on the patched rpx
        mo, mp = ET.M('OVERLAY'), ET.M(patched)

        def ids(m):
            got = []
            for i in range(64):
                m.run(0x02A4D40C, ET.RET, {3: i})
                got.append(m.r(3))
            return got
        check('%s: the custom-move map 0x02A4D40C, ids 0-63 = the patched rpx\'s' % name, ids(mo), ids(mp))
    finally:
        X.find_marker = real_find
        ET.Rpx, RT.Rpx, MT.Rpx, GT.Rpx, HT.Rpx, AT.Rpx, XT.Rpx, LT.Rpx = real_rpx
        ET.M, RT.M, MT.M, GT.M, HT.M = real_m
        ET.Uc, RT.Uc, MT.Uc, GT.Uc, HT.Uc = real_uc
        ET.m_labels = ml
    if fp is not None:
        nb = sum(1 for p in fp.patches if p['jump'] in ran)
        check('%s: the emulations went through FunctionPatcher\'s jump stubs (r11 / ctr clobbered) at %d of the %d hooks '
              '(%s)' % (name, nb, len(fp.patches), ', '.join('0x%08X' % p['addr'] for p in fp.patches
                                                             if p['jump'] in ran)), nb > 0, True)
    return out


# ---------------------------------------------------------------- a strict Cemu patches.txt / rules.txt reader
class CemuError(Exception):
    pass


def cemu_eval(expr, syms):
    """Cemu's ExpressionParser on what the tool writes: numbers, symbols, + - * / and parentheses, ha() / hi() / lo()"""
    toks = re.findall(r'0[xX][0-9A-Fa-f]+|\d+|[A-Za-z_$][A-Za-z0-9_.$]*|[()+\-*/]|\S', expr)
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def take():
        t = peek()
        pos[0] += 1
        return t

    def atom():
        t = take()
        if t is None:
            raise CemuError('expression ends early: %r' % expr)
        if t == '(':
            v = add()
            if take() != ')':
                raise CemuError('parentheses mismatch: %r' % expr)
            return v
        if t == '-':
            return -atom()
        if re.match(r'0[xX]', t):
            return int(t, 16)
        if t.isdigit():
            return int(t)
        if re.match(r'[A-Za-z_$]', t):
            if peek() == '(':
                take()
                v = add()
                if take() != ')':
                    raise CemuError('parentheses mismatch: %r' % expr)
                v &= 0xFFFFFFFF
                f = t.lower()
                if f in ('ha', 'ha16'):
                    return ((v >> 16) + ((v >> 15) & 1)) & 0xFFFF
                if f in ('hi', 'hi16'):
                    return (v >> 16) & 0xFFFF
                if f in ('lo', 'lo16'):
                    return v & 0xFFFF
                raise CemuError('unknown function %s' % t)
            if t not in syms:
                raise CemuError('unknown symbol %s' % t)
            return syms[t]
        raise CemuError('unexpected %r in %r' % (t, expr))

    def mul():
        v = atom()
        while peek() in ('*', '/'):
            op = take()
            r = atom()
            v = v * r if op == '*' else v // r
        return v

    def add():
        v = mul()
        while peek() in ('+', '-'):
            op = take()
            r = mul()
            v = v + r if op == '+' else v - r
        return v
    if '@' in expr:
        raise CemuError('the tool writes no @ modifiers (their meaning changed in Cemu 2.7): %r' % expr)
    v = add()
    if pos[0] != len(toks):
        raise CemuError('trailing tokens in %r' % expr)
    if not 0 <= v < 1 << 32:
        raise CemuError('%r = %d is not a 32-bit value' % (expr, v))
    return v


def cemu_parse(text, cave_base, sections):
    """patches.txt (Cemuhook format, as Cemu's ParseCemuhookPatchesTxtInternal reads it) -> (group, moduleMatches,
    {address: word} with the cave at cave_base, cave size). sections: [(lo, hi)] of the module's loaded sections."""
    group, matches, syms, entries = None, [], {}, []
    for n, raw in enumerate(text.split('\n'), 1):
        line = raw
        for c in ';#':
            if c in line:
                line = line[:line.index(c)]
        line = line.strip()
        if not line:
            continue
        if line.startswith('['):
            if not line.endswith(']') or group is not None:
                raise CemuError('line %d: a second group or a bad group line' % n)
            group = line[1:-1]
            continue
        if group is None:
            raise CemuError('line %d: outside a group' % n)
        m = re.match(r'(?i)moduleMatches\s*=\s*(.*)$', line)
        if m:
            for v in m.group(1).split(','):
                if not re.match(r'\s*0x[0-9A-Fa-f]{1,8}\s*$', v):
                    raise CemuError('line %d: moduleMatches value %r' % (n, v))
                matches.append(int(v, 16))
            continue
        m = re.match(r'0[xX]([0-9A-Fa-f]{1,8})\s*=\s*(.*)$', line)
        if m:
            addr, ins = int(m.group(1), 16), m.group(2).strip()
            d = re.match(r'(?i)\.int\s+(.+)$', ins)
            if not d or ',' in d.group(1):
                raise CemuError('line %d: only ".int <one expression>" is written: %r' % (n, ins))
            entries.append((n, addr, d.group(1)))
            continue
        m = re.match(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$', line)
        if m:
            v = cemu_eval(m.group(2), {})
            syms[m.group(1)] = cave_base + v if v <= 8 * 1024 * 1024 else v     # _relocateAddress
            continue
        raise CemuError('line %d: invalid syntax %r' % (n, line))
    if group is None or not matches:
        raise CemuError('no group / no moduleMatches')
    words, size = {}, 0
    for n, addr, expr in entries:
        if addr <= 8 * 1024 * 1024:
            at = cave_base + addr
            size = max(size, addr + 4)
        elif any(lo <= addr and addr + 4 <= hi for lo, hi in sections):
            at = addr
        else:
            raise CemuError('line %d: 0x%08X is neither in the code cave nor in a section of the module' % (n, addr))
        if addr & 3:
            raise CemuError('line %d: unaligned word' % n)
        if at in words:
            raise CemuError('line %d: 0x%08X written twice' % (n, at))
        words[at] = cemu_eval(expr, syms)
    return group, matches, words, size


def rules_parse(text):
    if not text.startswith('[Definition]'):
        raise CemuError('rules.txt must start with [Definition]')
    kv = {}
    for line in text.split('\n')[1:]:
        if line.strip():
            k, _, v = line.partition('=')
            kv[k.strip()] = v.strip()
    for k in ('titleIds', 'name', 'path', 'version'):
        if k not in kv:
            raise CemuError('rules.txt has no %s' % k)
    tids = [int(t, 16) for t in kv['titleIds'].split(',')]
    if not kv['path'].startswith('"') or int(kv['version']) < 3:
        raise CemuError('rules.txt path / version')
    return tids, kv


# ---------------------------------------------------------------- the plugin's C code on this PC
def host_harness(work):
    exe = os.path.join(work, 'plugin_host')
    src = [os.path.join(HERE, 'plugin_host.c'), os.path.join(TOOL, 'aroma', 'src', 'patch_core.c')]
    cc = shutil.which('gcc') or shutil.which('cc')
    if not cc:
        return None
    r = subprocess.run([cc, '-O2', '-Wall', '-Wextra', '-Werror', '-o', exe] + src, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr)
        return False
    return exe


def probe_words(ps, read, dc=0, dd=0):
    """(2.4) the game's words the plugin's search reads (patchset.console_probes: the code signature, the probes'
    lis / addi, the data signature) at their addresses with the code moved by dc and the data by dd"""
    c = ps.console
    out = {}
    for a, _w in c['sig']:
        out[a + dc] = read(a + dc)
    for ha_a, lo_a, _g, _t in c['probes']:
        for a in (ha_a, lo_a):
            out[a + dc] = read(a + dc)
    for a, _w in c['dsig']:
        out[a + dd] = read(a + dd)
    return out


def mem_reader(mem):
    def read(a):
        for b, d in mem.items():
            if b <= a < b + len(d) - 3:
                return struct.unpack_from('>I', d, a - b)[0]
        raise KeyError(hex(a))
    return read


def run_host(exe, work, patch_bytes, memwords, cave_addr, tid, ver, refuse_at=-1, again=None, blocks=None):
    """the plugin's C code on this PC: {'rc', 'msg', 'base', ..., 'w': [(addr, word)] written by the plugin, 'p':
    [(addr, replacement, jump, word)] hooks added (the mock FunctionPatcher), 'j': {addr: word} their jump data,
    'changed': the game's words not as they were at the end, 'cave': the cave and its stubs}"""
    pf, mf, cf = (os.path.join(work, n) for n in ('h.patch', 'h.mem', 'h.cave'))
    open(pf, 'wb').write(patch_bytes)
    open(mf, 'wb').write(b''.join(struct.pack('>II', a, w) for a, w in sorted(memwords.items())))
    envv = dict(os.environ)
    if again:
        envv['S4CT_HOST_AGAIN'] = again
    bf = os.path.join(work, 'h.blk')
    if blocks:                                         # (2.4) a whole memory image
        with open(bf, 'wb') as f:
            for a, b in sorted(blocks.items()):
                f.write(struct.pack('>II', a, len(b)) + bytes(b))
        envv['S4CT_HOST_BLOCKS'] = bf
    r = subprocess.run([exe, pf, mf, '0x%X' % cave_addr, '0x%X' % tid, str(ver), cf, str(refuse_at)],
                       capture_output=True, text=True, env=envv)
    out = {'w': [], 'p': [], 'j': {}}
    for line in r.stdout.splitlines():
        k, _, v = line.partition(' ')
        if k == 'w':
            a, w = v.split()
            out['w'].append((int(a, 16), int(w, 16)))
        elif k == 'p':
            out['p'].append(tuple(int(x, 16) for x in v.split()))
        elif k == 'j':
            a, w = v.split()
            out['j'][int(a, 16)] = int(w, 16)
        else:
            out[k] = v
    out['cave'] = open(cf, 'rb').read() if os.path.exists(cf) else b''
    for p in (pf, mf, cf, bf):
        if os.path.exists(p):
            os.unlink(p)
    return out


# ---------------------------------------------------------------- ppcflow against capstone
def decoder_check(vanilla):
    try:
        import capstone
    except ImportError:
        print('     (capstone not installed: the decoder cross-check is skipped)')
        return
    import random
    md = capstone.Cs(capstone.CS_ARCH_PPC, capstone.CS_MODE_32 | capstone.CS_MODE_BIG_ENDIAN)
    md.detail = True
    x = Rpx(vanilla)
    i = x.text_index()
    base, dat = x.secs[i][3], bytes(x.data(i))
    random.seed(5)
    stores = re.compile(r'^(st|stfs|stfd|psq_st|cmp|tw|dcb|icbi|mtcrf|mtspr|mtlr|mtctr|mtxer)')
    bad, n, unknown = [], 0, 0
    for o in random.sample(range(len(dat) // 4), 60000):
        a = base + 4 * o
        w = struct.unpack_from('>I', dat, 4 * o)[0]
        ins = list(md.disasm(dat[4 * o:4 * o + 4], a))
        if not ins:
            continue
        c = ins[0]
        mine = FL.decode(w, a)
        if mine[0] == 'unknown':
            unknown += 1
            continue
        if mine[0] not in ('op',) or c.mnemonic.startswith(('b', 'sc', 'rfi')) or w >> 26 in (4, 56, 57, 60, 61):
            continue                    # (opcodes 4, 56, 57, 60, 61: the Espresso's paired singles, which capstone reads as VSX)
        regs = []
        for op in c.operands:
            if op.type == 1:
                regs.append(c.reg_name(op.reg))
            elif op.type == 3 and op.mem.base and c.reg_name(op.mem.base):
                regs.append(('mem', c.reg_name(op.mem.base)))
        names = [r if isinstance(r, str) else r[1] for r in regs if r]
        imp_r = {c.reg_name(r) for r in c.regs_read} & FL.ALL
        imp_w = {c.reg_name(r) for r in c.regs_write} & FL.ALL
        gpr = [r for r in names if r in FL.ALL]
        mn = c.mnemonic.rstrip('.')
        if stores.match(mn):
            want_r, want_w = set(gpr), set()
            if re.match(r'^st.*u', mn) or re.match(r'^(stfsu|stfdu|psq_stu)', mn):
                want_w = {names[-1]} if mn.endswith('x') is False else {gpr[1]}
            if mn == 'stmw':
                want_r = {'r%d' % k for k in range(int(gpr[0][1:]), 32)} | set(gpr[1:])
        elif mn.startswith(('l', 'psq_l')) and mn not in ('li', 'lis'):
            dest = gpr[0] if not mn.startswith(('lf', 'psq_l')) else None
            want_r = set(gpr[1:]) if dest else set(gpr)
            want_w = {dest} if dest else set()
            if re.match(r'^l.*u', mn) and mn not in ('lmw',):
                want_w |= {gpr[1] if dest else gpr[0]}
            if mn == 'lmw':
                want_w = {'r%d' % k for k in range(int(gpr[0][1:]), 32)}
        elif mn in ('li', 'lis'):
            want_r, want_w = set(), {gpr[0]}
        elif mn in ('mflr', 'mfctr', 'mfcr', 'mftb', 'mfxer', 'mfspr'):
            want_r, want_w = set(), {gpr[0]}
        elif mn.startswith(('f', 'ps_', 'mtfsf', 'mffs', 'cr', 'mcrf', 'isync', 'sync', 'eieio', 'nop')):
            continue
        else:
            want_r, want_w = set(gpr[1:]), {gpr[0]} if gpr else set()
            if mn in ('rlwimi', 'insrwi', 'inslwi'):
                want_r.add(gpr[0])
            if mn in ('addi', 'addis') and len(c.operands) == 3 and c.operands[1].type == 2:
                want_r = set()
        want_r |= imp_r
        want_w |= imp_w
        mr, mw = set(mine[1]), set(mine[2])
        n += 1
        if (mr, mw) != (want_r, want_w) and (mr | {'r0'}, mw) != (want_r | {'r0'}, want_w):
            bad.append('%08X %s %s: %s / %s, capstone %s / %s' % (a, c.mnemonic, c.op_str, sorted(mr), sorted(mw),
                                                                 sorted(want_r), sorted(want_w)))
    check('ppcflow.decode: the registers read / written of %d sampled game instructions = capstone\'s operands '
          '(%d unknown to it, treated as reading everything)' % (n, unknown), bad[:4], [])


def main():
    patched, vanilla, work = sys.argv[1:4]
    picks = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
    os.makedirs(work, exist_ok=True)
    base, rec = X.find_marker(Rpx(patched))
    reg = rec['registry']

    # ---------------------------------------------------------------- export
    ps = PS.export(vanilla, reg, log=lambda s: print('     ' + s), work=work)
    ps2 = PS.export(patched, reg, log=lambda s: None, work=work)
    check('the patch set from the patched rpx (its vanilla view) = the one from the vanilla rpx',
          (ps2.sites == ps.sites, ps2.blob == ps.blob, ps2.cave_relocs == ps.cave_relocs), (True, True, True))
    check('its game words are the words the patched rpx\'s marker records (%d), with the same originals'
          % len(rec['orig']), {'0x%08X' % s['addr']: s['orig'] for s in ps.sites}, rec['orig'])

    # ---------------------------------------------------------------- byte for byte at the link base
    v, p = Rpx(vanilla), Rpx(patched)
    vm, pm = v.memory(), p.memory()
    sites = {s['addr']: s['new'] for s in ps.sites}
    diff, extra = [], 0
    for a, blob in pm.items():
        img = bytearray(vm.get(a, b''))
        img += bytes(len(blob) - len(img))
        for w, val in sites.items():
            if a <= w < a + len(blob):
                struct.pack_into('>I', img, w - a, val)
        if a <= PS.LINK < a + len(blob):
            o = PS.LINK - a
            img[o:o + len(ps.blob_link)] = ps.blob_link
            lo, hi = o, o + 0x4000                             # the marker block: the rpx's own
            img[lo:hi] = blob[lo:hi]
            extra = len(blob) - o
        if bytes(img) != blob:
            diff.append(hex(a))
    check('the patch set applied at 0x%08X (no veneers) = the patched rpx\'s memory image byte for byte (every '
          'section; the code space %d bytes, the cave %d of them; but for the marker block)' % (PS.LINK, extra,
                                                                                        len(ps.blob_link)), diff, [])
    check('the patched rpx changes no section the patch set doesn\'t know of', sorted(pm) == sorted(vm), True)

    # ---------------------------------------------------------------- the plugin file
    pb = PS.plugin_bytes(ps)
    rp = PS.read_plugin(pb)
    check('the plugin file (%d bytes) reads back: its words, cave relocations, cave, titles, v288' % len(pb),
          ([(s['addr'], s['orig'], s['new'], s['kind']) for s in rp.sites] ==
           [(s['addr'], s['orig'], s['new'], s['kind']) for s in ps.sites], rp.cave_relocs == ps.cave_relocs,
           rp.blob == ps.blob, list(rp.titles) == list(PS.TITLE_IDS), rp.version), (True, True, True, True, 288))
    bad = bytearray(pb)
    bad[100] ^= 1
    try:
        PS.read_plugin(bytes(bad))
        crc = False
    except PS.PatchError:
        crc = True
    check('a damaged plugin file is refused (CRC)', crc, True)
    # undo the veneers: every branch to a veneer, re-made to the veneer's target at the link base
    vt = {at: (t, r) for at, t, r in ps.veneers}
    und = bytearray(rp.blob[:len(ps.blob_link)])
    nb = 0
    for o in range(0, len(und), 4):
        w = struct.unpack_from('>I', und, o)[0]
        if w >> 26 == 18 and not w & 2:
            t = FL.decode(w, o)[3][0] & 0xFFFFFFFF
            if t in vt:
                struct.pack_into('>I', und, o, PS._b(PS.LINK + o, vt[t][0], w & 1))
                nb += 1
    check('the plugin file\'s cave with its %d veneered branches made direct again = the rpx\'s cave (%d veneers)'
          % (nb, len(ps.veneers)), bytes(und) == ps.blob_link, True)
    good = all(struct.unpack_from('>4I', rp.blob, at) == (0x3C000000 | (int(r[1:]) << 21) | (t >> 16),
                                                          0x60000000 | (int(r[1:]) * 0x210000) | (t & 0xFFFF),
                                                          0x7C0903A6 | (int(r[1:]) << 21), 0x4E800420)
               for at, t, r in ps.veneers)
    check('every veneer is lis / ori / mtctr / bctr to its target, its register dead there (ppcflow)', good, True)

    # ---------------------------------------------------------------- relocated: the plugin's placement (2.3)
    rel = [s for s in ps.sites if s['kind'] == PS.K_REL24]
    fc = ps.meta.get('far_hook_check') or {}
    check('(2.3) the patch\'s meta: far_hooks 1, the liveness proof of r11 / ctr at its %d hooks (%d b, %d bl: '
          'ppcflow, through the cave and back into the game)' % (len(rel), fc.get('b', 0), fc.get('bl', 0)),
          (ps.meta.get('far_hooks'), fc.get('b', 0) + fc.get('bl', 0), fc.get('regs'), rp.format, rp.meta.get('far_hooks')),
          (1, len(rel), ['r11', 'ctr'], 3, 1))
    words, cave, fp, far = far_image(ps, vanilla, FAR_BASE)
    stub_at, stubs, total = PS.far_layout(ps)
    good = []
    for s_, (a, r_), p_ in zip(rel, far['hooks'], fp.patches):
        tgt = FL.decode(s_['new'], s_['addr'])[3][0] - PS.LINK + FAR_BASE
        if s_['new'] & 1:
            st = struct.unpack_from('>4I', cave, r_ - FAR_BASE)
            ok = (st[:3] == tuple(PS.far_stub(a, r_, tgt)[:3]) and FL.decode(st[3], r_ + 12)[3][0] == tgt
                  and FL.decode(st[2], r_ + 8)[2] == {'lr'})
        else:
            ok = r_ == tgt
        jw = [fp.jumps.get(p_['jump'] + 4 * i) for i in range(4)]
        good.append(ok and a == s_['addr'] == p_['addr'] and p_['word'] == 0x48000002 | p_['jump'] and
                    jw == [0x3D600000 | (r_ >> 16), 0x616B0000 | (r_ & 0xFFFF), 0x7D6903A6, 0x4E800420])
    check('relocated to 0x%08X (the memory mapping module\'s memory): every one of the %d game -> cave branches is a '
          'FunctionPatcher hook (ba to its jump stub, lis r11 / ori r11 / mtctr r11 / bctr) to its cave target (b) or '
          'to a stub past the cave that sets lr = hook + 4 and branches to it (%d bl); no hook written by the plugin '
          'itself' % (FAR_BASE, len(rel), sum(1 for _a, o in stubs if o is not None)),
          (all(good), len(good) == len(rel) == len(fp.patches), set(far['words']) & {s_['addr'] for s_ in rel}),
          (True, True, set()))
    dfar = (FAR_BASE - PS.LINK) & 0xFFFFFFFF
    by = {x['addr']: x for x in ps.sites}
    check('... its other %d game words written as in the file (abs) or moved with the cave (ha16 / addr32); the bl '
          'hooks\' stubs past the cave (from cave + 0x%X, %d bytes in all)' % (len(far['words']), stub_at, total),
          ([a for a, w in far['words'].items() if w != PS.site_word(by[a]['new'], by[a]['kind'], dfar, a)][:5],
           len(far['words']) + len(rel) == len(ps.sites), stub_at >= ps.size, len(cave)), ([], True, True, total))
    ov, fpo = far_overlay(ps, vanilla, reg, FAR_BASE)
    emulate('plugin (0x%08X, through FunctionPatcher)' % FAR_BASE, ov, patched, vanilla, reg, picks, fp=fpo)

    # ---------------------------------------------------------------- (2.4) where a console puts the game
    gs = ps.meta.get('game_relocs') or {}
    check('(2.4) the patch\'s absolute game addresses are classified by construction (copies %s, made by the '
          'generators %s, veneers %s; the cave: %s; the game words: %s; their originals the loader relocates: %s); no '
          'lis pair builds an undeclared game address' % (gs.get('how', {}).get('copy'), gs.get('how', {}).get('made'),
                                                          gs.get('how', {}).get('veneer'), gs.get('cave'), gs.get('new'),
                                                          gs.get('orig')),
          (len(ps.unclassified['pairs']), rp.game_relocs == ps.game_relocs, rp.console == ps.console,
           [(x['orel'], x['grel']) for x in rp.sites] == [(x['orel'], x['grel']) for x in ps.sites]), (0, True, True, True))
    print('     cross-check: %d word(s) of the patch hold a value in the game\'s sections but are no address by '
          'construction (byte / motion / hash tables), e.g. %s' % (len(ps.unclassified['values']), ', '.join(
              '%s 0x%X = 0x%08X' % (k[0], k[1], w) for k, w in ps.unclassified['values'][:4])))
    first = [x for x in ps.sites if x['addr'] < 0x0C000000][:64]
    print('     the first 64 game words: %d of their originals are relocated by the loader (a console\'s 2.3.6 report: '
          '52 of 64 matched at 0x0C000000)' % sum(1 for x in first if x['orel']))
    vx_, gr_ = Rpx(vanilla), G.GameRelocs(Rpx(vanilla))
    check('(2.4) the game\'s file is linked for its own addresses (every code / data relocation\'s value is in it)',
          gr_.check_prelinked(), [])
    for dd in (0, CON_DD):
        deltas = {G.CODE: CON_DC, G.DATA: dd}
        cmem = G.relocated_memory(vx_, deltas, gr_)
        cread = mem_reader(cmem)
        lay = PS.find_layout(rp, cread, lambda a: any(b <= a < b + len(d_) for b, d_ in cmem.items()), blocks=cmem)
        check('(2.4) the game relocated as a console\'s loader does (code at 0x%08X, data at 0x%08X): the plugin\'s '
              'search finds it (one place, the probes and the data signature agree)'
              % (0x02000000 + CON_DC, 0x10000000 + dd), (lay['dc'], lay['dd'], lay['matches']), (CON_DC, dd, 1))
        cov, cfp = console_overlay(ps, vanilla, reg, deltas)
        emulate('plugin, the game at 0x%08X / 0x%08X' % (0x02000000 + CON_DC, 0x10000000 + dd), cov, patched, vanilla,
                reg, picks, fp=cfp)
    # (2.4) the patched rpx: its own relocation entries for its words (exe.add_game_relocs), applied by a console's
    # loader with the rest
    prec = X.find_marker(Rpx(patched))[1]
    added = sum(len(Rpx(patched).data(int(k))) - n for k, n in (prec.get('rela_sizes') or {}).items()) // 12
    check('(2.4) the patched rpx has a relocation entry for each of its words with a game / code space address (%d '
          'added; the file info\'s tempSize grown with them: 0x%X -> 0x%X)' % (added, prec.get('temp_size') or 0,
                                                                          X.temp_size(Rpx(patched))),
          (added, X.temp_size(Rpx(patched)) > (prec.get('temp_size') or 1 << 32)), (len(PS.rpx_relocations(ps)), True))
    for dd in (0, CON_DD):
        deltas = {G.CODE: CON_DC, G.DATA: dd}
        rov = rpx_console_overlay(patched, reg, deltas)
        _w, _c, _f, crc_, _m = console_image(ps, vanilla, deltas)
        plain = [x for x in ps.sites if x['kind'] == PS.K_ABS and not x.get('sym')]
        check('(2.4) the patched rpx relocated as a console\'s loader does (code at 0x%08X, data at 0x%08X): its %d '
              'plain game words = the plugin\'s there' % (0x02000000 + CON_DC, 0x10000000 + dd, len(plain)),
              [hex(x['addr']) for x in plain if rov.r32(x['addr']) != crc_['words'][crc_['at'][x['addr']]]][:5], [])
        emulate('patched rpx, moved by its relocations (code at 0x%08X, data at 0x%08X)' % (0x02000000 + CON_DC,
                                                                                             0x10000000 + dd),
                rov, patched, vanilla, reg, picks)
    lay0 = PS.find_layout(rp, v.r32, lambda a: v.has(a), blocks=v.memory())
    check('(2.4) at the link addresses (Cemu\'s 0x02000000) the search finds the game there: nothing moves',
          (lay0['dc'], lay0['dd'], lay0['matches']), (0, 0, 1))

    # ---------------------------------------------------------------- the C code
    exe = host_harness(work)
    if exe is None:
        print('     (no C compiler: the plugin code check is skipped)')
    else:
        check('the plugin\'s patch_core.c builds on this PC (-Wall -Wextra -Werror)', bool(exe), True)
        mem = {s['addr']: v.r32(s['addr']) for s in ps.sites}
        probes = probe_words(ps, v.r32)                # (2.4) the game's words its search reads
        mem.update(probes)
        tid = PS.TITLE_IDS[0]

        def same(h, base):
            """the C code's run = patchset.apply_far's at base, through the same mock FunctionPatcher"""
            w_, c_, fp_, r_ = far_image(ps, vanilla, base)
            return (h.get('rc'), int(h.get('base', '0'), 16), int(h.get('total', '0')),
                    h['w'] == [(s_['addr'], r_['words'][s_['addr']]) for s_ in ps.sites if s_['kind'] != PS.K_REL24],
                    h['p'] == [(p_['addr'], p_['repl'], p_['jump'] or 0, p_['word']) for p_ in fp_.patches],
                    h['j'] == fp_.jumps, h['cave'] == c_,
                    h.get('changed') == str(sum(1 for s_ in ps.sites if w_[s_['addr']] != s_['orig']))), \
                ('0', base, r_['size'], True, True, True, True, True)
        h = run_host(exe, work, pb, mem, FAR_BUF, tid, 288)
        got, want = same(h, FAR_BASE)
        check('the plugin\'s C code at a buffer at 0x%08X (the memory mapping module\'s memory): the cave at 0x%08X, the '
              'same %d game words (in order), %d FunctionPatcher hooks and their jump stubs, the cave bytes and its %d '
              'stubs as patchset.apply_far (%s)' % (FAR_BUF, FAR_BASE, len(far['words']), len(far['hooks']),
                                                    sum(1 for _a, o in stubs if o is not None), h.get('msg')), got, want)
        h2 = run_host(exe, work, pb, mem, 0x8F001234, tid, -1)
        check('... a buffer at 0x8F001234: the cave at 0x8F008000, as patchset.apply_far there; update version unknown '
              '(-1): accepted', *same(h2, 0x8F008000))
        h4 = run_host(exe, work, pb, mem, 0x00A01234, tid, 288)
        check('... a buffer below 0x02000000 (0x00A01234: 2.2\'s assumed module heap): the cave at 0x00A08000, the hooks '
              'FunctionPatcher\'s direct ba (no jump stub), as patchset.apply_far there', *same(h4, 0x00A08000))
        h3 = run_host(exe, work, pb, mem, FAR_BUF, tid, 304)
        check('2.2.1: update v304 with v288\'s code (a console\'s number for the same cross_f.rpx): accepted, the same '
              'words, hooks and cave as v288 (%s)' % h3.get('msg'),
              (h3.get('rc'), h3['w'] == h['w'], h3['p'] == h['p'], h3['cave'] == h['cave']), ('0', True, True, True))
        m3 = dict(mem)
        m3[ps.sites[5]['addr']] ^= 4
        old = bytearray(pb)                                # a 2.2 file: format 1, its hooks never checked
        struct.pack_into('>I', old, 8, 1)
        struct.pack_into('>I', old, len(old) - 4, zlib.crc32(bytes(old[:-4])) & 0xFFFFFFFF)
        old2 = bytearray(pb)                               # (2.4) a 2.3 file: format 2, link addresses only
        struct.pack_into('>I', old2, 8, 2)
        struct.pack_into('>I', old2, len(old2) - 4, zlib.crc32(bytes(old2[:-4])) & 0xFFFFFFFF)
        big = PS.PatchSet()                                # a cave (with its stubs) past the plugin's 512 KB
        big.sites, big.cave_relocs, big.meta = ps.sites, ps.cave_relocs, ps.meta
        big.game_relocs, big.console, big.unclassified = ps.game_relocs, ps.console, ps.unclassified
        big.blob = ps.blob + bytes(PS.AROMA_CAVE_KB * 1024 + 0x10000 - len(ps.blob))
        try:
            PS.apply_far(ps, mem.get, lambda a, w: None, FAR_BASE, PS.FunctionPatcherMock(mem.get, lambda a, w: None,
                                                                                          refuse_at=7))
            py_refused = False
        except PS.PatchError:
            py_refused = True
        mall = {a: w ^ 4 if a not in probes else w for a, w in mem.items()}   # (2.3.1) every word different
        mpat = dict(mem)                                   # (2.3.2) the patched rpx of this project in use
        for st in ps.sites:
            mpat[st['addr']] = words[st['addr']] if st['kind'] == PS.K_ABS else mpat[st['addr']] ^ 4
        cases = [('a word of the game changed (another mod)', run_host(exe, work, pb, m3, FAR_BUF, tid, 288), '6'),
                 ('a damaged file', run_host(exe, work, bytes(bad), mem, FAR_BUF, tid, 288), '1'),
                 ('another title (Mario Kart 8)', run_host(exe, work, pb, mem, FAR_BUF, 0x000500001010EC00, 288), '3'),
                 ('update v272 whose code differs (a changed word)', run_host(exe, work, pb, m3, FAR_BUF, tid, 272),
                  '6'),
                 ('(2.3) a 2.2 patch file (format 1: its hooks not checked for FunctionPatcher; "rebuild it")',
                  run_host(exe, work, bytes(old), mem, FAR_BUF, tid, 288), '2'),
                 ('(2.3) the 8th hook, refused by FunctionPatcher (the 7 added before it removed; patchset.apply_far '
                  'refuses it too: %s)' % py_refused, run_host(exe, work, pb, mem, FAR_BUF, tid, 288, refuse_at=7), '9'),
                 ('(2.3) a cave and stubs bigger than the plugin\'s %d KB' % PS.AROMA_CAVE_KB,
                  run_host(exe, work, PS.plugin_bytes(big), mem, FAR_BUF, tid, 304), '5'),
                 ('(2.3.1) a modified executable (every word different, update v304)',
                  run_host(exe, work, pb, mall, FAR_BUF, tid, 304), '6'),
                 ('(2.3.2) the tool\'s patched cross_f.rpx of this project in use (both routes at once)',
                  run_host(exe, work, pb, mpat, FAR_BUF, tid, 304), '6'),
                 ('(2.4) a 2.3 patch file (format 2: link addresses only; "rebuild it with 2.4")',
                  run_host(exe, work, bytes(old2), mem, FAR_BUF, tid, 304), '2')]
        for what, r, code in cases:
            check('the plugin\'s C code refuses %s (rc %s: %s) and writes nothing' % (what, r.get('rc'), r.get('msg')),
                  (r.get('rc'), r['w'], r['p'], r.get('changed')), (code, [], [], '0'))
        check('the 2.2 and 2.3 files\' refusals say to rebuild them with 2.4 (%s)' % cases[9][1].get('msg'),
              ('2.4' in cases[4][1].get('msg', ''), '2.4' in cases[9][1].get('msg', '')), (True, True))
        check('2.3.1: a mostly different executable is named as a modified cross_f.rpx in use (%s)' % cases[7][1].get('msg'),
              ('modified cross_f.rpx' in cases[7][1].get('msg', ''), 'modified' in cases[0][1].get('msg', '')),
              (True, False))
        check('2.3.2: the patched rpx in use is named as both routes at once (%s)' % cases[8][1].get('msg'),
              'not both' in cases[8][1].get('msg', ''), True)
        bk = [int(x) for x in cases[7][1].get('badkind', '0 0 0 0').split()]
        check('2.3.4: a refusal records the mismatching words for the SD card report (by kind %s, %s samples)'
              % (bk, cases[7][1].get('nsample')), (sum(bk) == len(ps.sites), cases[7][1].get('nsample')), (True, '16'))
        # (2.3.3) the game starts again with its code still loaded (Smash 4 restarts itself at boot)
        k1 = run_host(exe, work, pb, mem, FAR_BUF, tid, 304, again='keep')
        nh = sum(1 for st in ps.sites if st['kind'] == PS.K_REL24)
        check('2.3.3: a second start with the first start\'s words still in the code (hooks taken off at the end): '
              'applied again, every hook added again (%s)' % k1.get('msg2'),
              (k1.get('rc2'), 'again' in k1.get('msg2', ''), int(k1.get('again2', 0)) > 0, k1.get('hooks2')),
              ('0', True, True, str(nh)))
        k2 = run_host(exe, work, pb, mem, FAR_BUF, tid, 304, again='restore')
        check('2.3.3: at the game\'s end the plugin puts every word back (none left: %s), so the next start is a first '
              'start (%s)' % (k2.get('left'), k2.get('msg2')),
              (k2.get('left'), k2.get('rc2'), k2.get('again2')), ('0', '0', '0'))

        # (2.4) the game where a console's loader put it
        for dd in (0, CON_DD):
            deltas = {G.CODE: CON_DC, G.DATA: dd}
            wc, cc, fpc, rc_, cmem = console_image(ps, vanilla, deltas)
            cread = mem_reader(cmem)
            at = rc_['at']
            cm = {at[x['addr']]: cread(at[x['addr']]) for x in ps.sites}
            cprobes = probe_words(ps, cread, CON_DC, dd)
            cm.update(cprobes)
            where = 'the game\'s code at 0x%08X, its data at 0x%08X' % (0x02000000 + CON_DC, 0x10000000 + dd)

            def csame(h):
                return (h.get('rc'), h.get('found'), int(h.get('dc', '0'), 16), int(h.get('dd', '0'), 16),
                        h['w'] == [(at[x['addr']], rc_['words'][at[x['addr']]]) for x in ps.sites
                                   if x['kind'] != PS.K_REL24],
                        h['p'] == [(p_['addr'], p_['repl'], p_['jump'] or 0, p_['word']) for p_ in fpc.patches],
                        h['j'] == fpc.jumps, h['cave'] == cc,
                        h.get('changed') == str(sum(1 for x in ps.sites if wc[at[x['addr']]] != cm[at[x['addr']]]))), \
                    ('0', '1', CON_DC, dd, True, True, True, True, True)
            hc = run_host(exe, work, pb, cm, FAR_BUF, tid, 304)
            nrel = [int(x) for x in hc.get('nrel', '').split()]
            check('(2.4) the plugin\'s C code with %s: found (%s keys, %s match), the same %d game words at their moved '
                  'addresses, %d hooks at the moved sites, jump stubs, cave and stubs as patchset.apply_far there (%d '
                  'words moved; the originals checked as the loader relocated them: %s; %s)'
                  % (where, hc.get('keys'), hc.get('matches'), len(rc_['words']), len(rc_['hooks']),
                     int(hc.get('moved', 0)), sum(nrel[:8]), hc.get('msg')), *csame(hc))
            if dd:                                     # the whole image: the search over every mapped page
                hb = run_host(exe, work, pb, {a: w for a, w in cm.items() if a not in cprobes}, FAR_BUF, tid, 304,
                              blocks=cmem)
                check('(2.4) ... the same over the whole relocated image (%d MB: every page the search reads; %s key '
                      'words found, %s whole signature)' % (sum(len(b) for b in cmem.values()) >> 20, hb.get('keys'),
                                                            hb.get('matches')), *csame(hb))
            # the refusals: nothing written
            k0 = ps.console['sig'][0][0] + CON_DC
            nokey = dict(cm)
            nokey[k0] ^= 1
            twice = dict(cm)
            for a_, w_ in ps.console['sig']:
                twice[a_ + CON_DC - 0x01000000] = w_
            badprobe = dict(cm)
            pa = ps.console['probes'][-1][0] + CON_DC          # a data probe's lis: the data elsewhere
            badprobe[pa] = (badprobe[pa] & 0xFFFF0000) | ((badprobe[pa] + 1) & 0xFFFF)
            unrel = dict(cm)                               # the originals not relocated (the link file's words)
            for x in ps.sites:
                unrel[at[x['addr']]] = x['orig']
            one = dict(cm)
            one[at[ps.sites[5]['addr']]] ^= 4
            nod = dict(cm)
            for a_, _w in ps.console['dsig']:
                nod[a_ + dd] ^= 0x20
            ccases = [('the game\'s code not found (its signature\'s key word changed)', nokey, '10'),
                      ('the game\'s code found twice (its signature also at 0x01000000 lower)', twice, '10'),
                      ('a probe of the data disagreeing with the others', badprobe, '10'),
                      ('the data signature not at the data\'s address', nod, '10'),
                      ('the originals as the file has them (not relocated as the loader does)', unrel, '6'),
                      ('one relocated original changed', one, '6')]
            for what, mm_, code in ccases:
                r = run_host(exe, work, pb, mm_, FAR_BUF, tid, 304)
                py = None
                try:
                    PS.find_layout(rp, lambda a, m_=mm_: m_.get(a, 0xDEADBEEF), lambda a, m_=mm_: a in m_,
                                   blocks={a: struct.pack('>I', w) for a, w in mm_.items()})
                except PS.PatchError as e:
                    py = str(e)
                check('(2.4) %s: the C code refuses %s (rc %s: %s) and writes nothing%s' % (
                    where, what, r.get('rc'), r.get('msg'), '' if code != '10' else '; find_layout too (%s)' % py),
                    (r.get('rc'), r['w'], r['p'], r.get('changed'), code != '10' or py is not None),
                    (code, [], [], '0', True))
            kc = run_host(exe, work, pb, cm, FAR_BUF, tid, 304, again='keep')
            check('(2.4) %s: 2.3.3\'s second start with the first start\'s words still there: applied again (%s)'
                  % (where, kc.get('msg2')), (kc.get('rc2'), 'again' in kc.get('msg2', '')), ('0', True))
            kr = run_host(exe, work, pb, cm, FAR_BUF, tid, 304, again='restore')
            check('(2.4) %s: at the game\'s end every word back (none left), the next start a first start'
                  % where, (kr.get('left'), kr.get('rc2'), kr.get('again2')), ('0', '0', '0'))

    # ---------------------------------------------------------------- Cemu
    text, multi = PS.cemu_patches(ps, [PS.V288_CEMU_HASH])
    rules = PS.cemu_rules(ps, 'Sm4shCloneTool_Clones')
    gd = os.path.join(work, 'graphicPacks', 'Sm4shCloneTool_Clones')
    os.makedirs(gd, exist_ok=True)
    open(os.path.join(gd, 'patches.txt'), 'w').write(text)
    open(os.path.join(gd, 'rules.txt'), 'w').write(rules)
    secs = [(a, a + len(b)) for a, b in vm.items()]
    try:
        group, matches, cw, csize = cemu_parse(text, CEMU_BASE, secs)
        tids, kv = rules_parse(rules)
        parsed = True
    except CemuError as e:
        print('     ' + str(e))
        parsed = False
    check('the Cemu patches.txt (%d lines) and rules.txt parse (Cemuhook format: one group, moduleMatches, '
          '_cave, .int lines with + / ha() / lo() expressions only)' % text.count('\n'), parsed, True)
    if parsed:
        h = PS.cemu_hash(vanilla) if Rpx(vanilla).image_digest() == X.V288_IMAGE else PS.V288_CEMU_HASH
        check('moduleMatches = Cemu\'s checksum of the v288 executable (0x%08X; computed from the file as Cemu\'s '
              'RPLLoader does)' % PS.V288_CEMU_HASH, matches, [h])
        check('rules.txt: the three regions\' title ids, version 6', (tids, kv['version']), (list(PS.TITLE_IDS), '6'))
        check('the Cemu cave\'s size (its last word) covers the cave and its veneers (%d bytes)' % ps.size, csize,
              ps.written[-1] + 4)
        check('no high half is shared by low halves in different 256-byte blocks (the cave works at any 256-aligned '
              'address Cemu gives)', multi, False)
        cwords = {a: w for a, w in cw.items() if not CEMU_BASE <= a < CEMU_BASE + csize}
        cblob = bytearray(ps.size)
        for a, w in cw.items():
            if CEMU_BASE <= a < CEMU_BASE + csize:
                struct.pack_into('>I', cblob, a - CEMU_BASE, w)
        # at a base = LINK (mod 0x10000) the graphic pack and patchset.apply (2.2's placement) give the same image
        written = set(ps.written)
        nwords, ncave = plugin_image(ps, vanilla, PLUGIN_BASE)
        _grp, _m, mw, msize = cemu_parse(text, PLUGIN_BASE, secs)
        same_w = {a: w for a, w in mw.items() if not PLUGIN_BASE <= a < PLUGIN_BASE + msize} == nwords
        mblob = bytearray(ps.size)
        for a, w in mw.items():
            if PLUGIN_BASE <= a < PLUGIN_BASE + msize:
                struct.pack_into('>I', mblob, a - PLUGIN_BASE, w)
        same_c = all(mblob[o:o + 4] == ncave[o:o + 4] for o in written)
        check('the graphic pack evaluated at 0x%08X = patchset.apply\'s image there (every game word, every written '
              'cave word)' % PLUGIN_BASE, (same_w, same_c), (True, True))
        # (2.3) and at the plugin's 0x8xxxxxxx base, but for the hooks (Cemu's are ba, the plugin's FunctionPatcher's):
        # its expressions (an independent relocation) = apply_far's cave and other game words
        hook_lines = {'0x%08X ' % s_['addr'] for s_ in rel}
        ftext = '\n'.join(x for x in text.split('\n') if x[:11] not in hook_lines)
        _grp, _m, fw, fsize = cemu_parse(ftext, FAR_BASE, secs)
        fblob = bytearray(ps.size)
        for a, w in fw.items():
            if FAR_BASE <= a < FAR_BASE + fsize:
                struct.pack_into('>I', fblob, a - FAR_BASE, w)
        check('(2.3) the graphic pack evaluated at 0x%08X but for its %d hook lines = apply_far\'s image there (every '
              'other game word, every written cave word)' % (FAR_BASE, len(hook_lines)),
              ({a: w for a, w in fw.items() if not FAR_BASE <= a < FAR_BASE + fsize} == far['words'],
               all(fblob[o:o + 4] == cave[o:o + 4] for o in written), text.count('\n') - ftext.count('\n')),
              (True, True, len(rel)))
        ovc = Overlay(vanilla, cwords, CEMU_BASE, bytes(cblob), reg)
        emulate('Cemu (0x%08X)' % CEMU_BASE, ovc, patched, vanilla, reg, picks)

    decoder_check(vanilla)
    print('\n%d failed' % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
