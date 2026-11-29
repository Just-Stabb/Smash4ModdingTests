"""(2.4) The game's own relocations: what a console's loader changes in cross_f.rpx when it puts the game's code (and
its data) somewhere else than the addresses the file is linked for, and which of the tool's words depend on it.

The game's cross_f.rpx is linked (pre-relocated) for code at 0x02000000 and data at 0x10000000, where Cemu loads it.
A Wii U loads the code elsewhere (seen: 0x0C000000, the top 64 MB of the application's code area) and applies the
file's relocation sections (.rela.text / .rela.rodata / .rela.data) for the move: every word one of them names gets
its target + the move of the target's section group (the code: .syscall / .text; the data: .rodata / .data /
.module_id / .bss, all named relative to the .syscall or the .rodata section symbol). Kinds: R_PPC_ADDR32 (1),
ADDR16_LO (4), ADDR16_HI (5), ADDR16_HA (6), REL24 (10: within the code, unchanged; to an import, the loader's own).

The tool's own words with an absolute game address in them are found two ways:
- the copies (a table, a descriptor, a vtable, a function's code the generators copy from the game): a shadow run of
  the generators on a view of the game whose relocated words are moved as if the code were at +SHADOW_DT and the data
  at +SHADOW_DD (the sections are also mapped at those addresses, so a moved pointer still reads what it points at),
  in a child process whose generator modules run without their assert statements (they check the game's words
  against the originals, which the move changes; an assert's own expression is still evaluated). Every word that
  comes out different is a copy of (or computed from) a relocated word of the game, and how it changed says how:
    word + SHADOW_DT / + SHADOW_DD                              ADDR32 of the code / the data
    low half + 0x500 (+1) / + 0x100 (+1), high half the same    HA16 / HI16 of the code / the data
    low half + 0x2000 / + 0x4000, high half the same            LO16 of the code / the data
  anything else (a word the shadow run writes but the base run doesn't, a branch that changes, ...) is an error: the
  generators took another path, and nothing is classified;
- the addresses the generators make themselves (a constant of their own, a branch target they turn into a table
  entry or an absolute jump): declared where they are made (ppcasm: `NUMBER@ha / @h / @l` immediates and `.addr`
  words, ppcasm.game_word for the tables built as bytes), collected by exe.generate (its 'game_refs').
patchset.py puts both, with the veneers' targets, into the patch (format 3).
"""
import json
import os
import struct
import subprocess
import sys

from . import _paths  # noqa: F401
from .rpx import Rpx

R_ADDR32, R_LO16, R_HI16, R_HA16, R_REL24 = 1, 4, 5, 6, 10
RTYPES = {R_ADDR32: 'addr32', R_LO16: 'lo16', R_HI16: 'hi16', R_HA16: 'ha16'}
CODE, DATA = 1, 2                         # the section groups (the patch file's numbers)
GROUP_NAMES = {CODE: 'code', DATA: 'data'}
# the shadow run's move (the code alias stays below 0x10000000 and clear of the code space, the data alias clear of
# the data and its .bss; low halves that are not multiples of 0x10000, so the low halves show too)
SHADOW_DT, SHADOW_DD = 0x05002000, 0x01004000


class GameRelocError(Exception):
    pass


def ha(v):
    return ((v + 0x8000) >> 16) & 0xFFFF


def field(t, target):
    """the value a relocation of type t puts in its field (the whole word for ADDR32, the low half for the others)"""
    target &= 0xFFFFFFFF
    if t == R_ADDR32:
        return target
    if t == R_LO16:
        return target & 0xFFFF
    if t == R_HI16:
        return target >> 16
    if t == R_HA16:
        return ha(target)
    raise ValueError(t)


def apply(w, t, target):
    """word w with the field of relocation type t set for target (16-bit kinds: the low half, as the game's are)"""
    if t == R_ADDR32:
        return target & 0xFFFFFFFF
    return (w & 0xFFFF0000) | field(t, target)


class GameRelocs:
    """the relocations of an RPX's loaded sections: by_word {word address: (type, group, target)} (group CODE / DATA,
    None for an import or an undefined symbol), and the groups' address ranges (code: the executable sections below
    0x10000000; data: the rest below 0xC0000000, .bss included). strict: a word two relocations name is an error (the
    game's file has none; the tool's patched rpx parks the relocations of the words it replaces on two words of its
    marker block, which nothing reads)"""

    def __init__(self, x, strict=True):
        self.x = x
        self.shared = set()               # (not strict) words two relocations name (the tool's parked ones)
        symi = next(i for i, s in enumerate(x.secs) if s[1] == 2)
        symtab = bytes(x.data(symi))
        syms = [struct.unpack_from('>IIIBBH', symtab, 16 * i) for i in range(len(symtab) // 16)]
        self.ranges = {CODE: [None, None], DATA: [None, None]}
        self.sym = {}                     # group -> (symbol index, its value): the section symbols the game uses
        for i, s in enumerate(x.secs):
            g = self._sec_group(i)
            if g:
                lo, hi = s[3], s[3] + (s[5] if s[1] == 8 else len(x.data(i)))
                r = self.ranges[g]
                r[0] = lo if r[0] is None else min(r[0], lo)
                r[1] = hi if r[1] is None else max(r[1], hi)
        self.by_word = {}
        self.counts = {}
        for ri in x.reloc_sections():
            tsec = x.secs[ri][7]
            if not x.secs[tsec][3] or x.secs[tsec][3] >= 0xC0000000:
                continue                  # .rela.fexports (the loader's export table)
            d = bytes(x.data(ri))
            for o in range(0, len(d), 12):
                off, info, add = struct.unpack_from('>IIi', d, o)
                si, t = info >> 8, info & 0xFF
                s = syms[si]
                g = self._sec_group(s[5])
                tgt = (s[1] + add) & 0xFFFFFFFF
                if g and s[3] & 0xF == 3 and s[1] == x.secs[s[5]][3]:
                    self.sym.setdefault(g, (si, s[1]))
                a = off & ~3
                if a in self.by_word:
                    if strict:
                        raise GameRelocError('two relocations at 0x%08X' % a)
                    self.shared.add(a)    # a patched rpx's moved relocations (exe.DUMMY_OFF: never read): the last
                if t in (R_LO16, R_HI16, R_HA16) and off & 3 != 2:
                    raise GameRelocError('a 16-bit relocation at 0x%08X is not on a word\'s low half' % off)
                self.by_word[a] = (t, g, tgt)
                self.counts[(t, g)] = self.counts.get((t, g), 0) + 1
        self.ranges = {g: tuple(r) for g, r in self.ranges.items()}

    def _sec_group(self, i):
        if i <= 0 or i >= len(self.x.secs):
            return None
        s = self.x.secs[i]
        if s[1] not in (1, 8) or not s[3] or s[3] >= 0xC0000000 or not s[5]:
            return None
        return CODE if s[3] < 0x10000000 and s[2] & 4 else DATA if s[3] >= 0x10000000 else None

    def group_of(self, a):
        """CODE / DATA when a is in that group's sections (by address), else None"""
        for g, (lo, hi) in self.ranges.items():
            if lo <= a < hi:
                return g
        return None

    def at(self, a):
        """(type, group, target) of the relocation at the word a, or None"""
        return self.by_word.get(a & ~3)

    def check_prelinked(self):
        """the file's words are its relocations' values at the link addresses (as Nintendo's file is): [mismatches]"""
        bad = []
        for a, (t, g, tgt) in self.by_word.items():
            if g is None or t == R_REL24:
                continue
            try:
                w = self.x.r32(a)
            except KeyError:
                continue                  # .bss
            if apply(w, t, tgt) != w:
                bad.append(a)
        return bad


def relocated_word(w, rel, deltas):
    """w as the loader leaves it with the groups moved by deltas {group: delta}; rel = (type, group, target) or None"""
    if not rel:
        return w
    t, g, tgt = rel
    if g is None or t == R_REL24 or not deltas.get(g):
        return w
    return apply(w, t, tgt + deltas[g])


def relocated_memory(x, deltas, gr=None):
    """the loaded image of RPX x as a console's loader leaves it with the groups moved by deltas {CODE: d, DATA: d}:
    {section address + delta: bytes}, every code / data relocation applied (imports and REL24 as in the file)"""
    gr = gr or GameRelocs(x)
    out = {}
    for i in x.loadable():
        s = x.secs[i]
        g = gr._sec_group(i)
        if not g:
            continue
        dat = bytearray(x.data(i))
        base = s[3]
        for o in range(0, len(dat) & ~3, 4):
            rel = gr.by_word.get(base + o)
            if rel:
                w = struct.unpack_from('>I', dat, o)[0]
                struct.pack_into('>I', dat, o, relocated_word(w, rel, deltas))
        out[(base + deltas.get(g, 0)) & 0xFFFFFFFF] = bytes(dat)
    return out


def perturb(x, gr, dt, dd):
    """move every code / data relocation's target of RPX x in place (the sections stay where they are); returns the
    number of words changed"""
    n = 0
    deltas = {CODE: dt, DATA: dd}
    for a, rel in gr.by_word.items():
        if rel[1] is None or rel[0] == R_REL24 or not deltas[rel[1]]:
            continue
        try:
            w = x.r32(a)
        except KeyError:
            continue
        v = relocated_word(w, rel, deltas)
        if v != w:
            x.w32(a, v)
            n += 1
    return n


# ---------------------------------------------------------------- the shadow run
_CHILD = r'''
import ast, importlib.machinery as IM, json, sys
sys.dont_write_bytecode = True
ROOT = %(root)r
sys.path.insert(0, ROOT)


class _NoAssert(ast.NodeTransformer):
    def visit_Assert(self, node):        # the check goes, its expression stays (it may do the work)
        return ast.copy_location(ast.Expr(node.test), node)


class _Loader(IM.SourceFileLoader):
    def get_code(self, fullname):
        path = self.get_filename(fullname)
        tree = _NoAssert().visit(ast.parse(self.get_data(path), path))
        return compile(ast.fix_missing_locations(tree), path, 'exec', dont_inherit=True)


class _Finder(IM.PathFinder):
    @classmethod
    def find_spec(cls, name, path=None, target=None):
        spec = IM.PathFinder.find_spec(name, path, target)
        if spec is not None and spec.origin and spec.origin.endswith('.py') and spec.origin.startswith(ROOT):
            spec.loader = _Loader(spec.name, spec.origin)
        return spec


sys.meta_path.insert(0, _Finder)
from sm4shclonetool import _paths  # noqa
import rpx_patch
from sm4shclonetool import rpx as RX, exe as X
view, dt, dd = %(view)r, %(dt)d, %(dd)d


def alias(secs):
    add = []
    for s in secs:
        if s[1] == 1 and s[3] and s[5] and s[3] < 0xC0000000:
            n = list(s)
            n[3] = s[3] + (dt if s[3] < 0x10000000 else dd)
            add.append(n)
    return secs + add


_load = rpx_patch.load


def load(path):
    d, so, se, secs = _load(path)
    return d, so, se, (alias(secs) if path == view else secs)


rpx_patch.load = load
_init = RX.Rpx.__init__


def init(self, path=None, data=None):
    _init(self, path, data)
    if path == view:
        self.secs = alias(self.secs)


RX.Rpx.__init__ = init
reg = json.load(open(%(reg)r))
g = X.generate(view, %(base)d, reg)
json.dump({'%%X' %% a: w for a, w in g['words'].items()}, open(%(out)r, 'w'))
'''


class Shadow:
    """the shadow run, started in a child process (start), its words collected (result)"""

    def __init__(self, vanilla_view, reg, base, work):
        self.dir = os.path.join(work, '.ce_shadow_%d' % os.getpid())
        os.makedirs(self.dir, exist_ok=True)
        x = Rpx(vanilla_view)
        self.gr = GameRelocs(x)
        self.moved = perturb(x, self.gr, SHADOW_DT, SHADOW_DD)
        self.view = os.path.join(self.dir, 'view.rpx')
        x.save(self.view)
        regp = os.path.join(self.dir, 'reg.json')
        json.dump(reg, open(regp, 'w'))
        self.out = os.path.join(self.dir, 'words.json')
        code = _CHILD % dict(root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), view=self.view,
                             dt=SHADOW_DT, dd=SHADOW_DD, reg=regp, base=base, out=self.out)
        self.proc = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def result(self):
        out, _err = self.proc.communicate()
        try:
            if self.proc.returncode:
                raise GameRelocError('the shadow run of the generators failed:\n' +
                                     out.decode('utf-8', 'replace')[-2000:])
            return {int(a, 16): w for a, w in json.load(open(self.out)).items()}
        finally:
            for f in os.listdir(self.dir):
                os.unlink(os.path.join(self.dir, f))
            os.rmdir(self.dir)


def classify_shadow(words, shadow, gr=None):
    """{address: (kind, group)} of the words the shadow run changed (kind 'addr32', 'ha16' (HA16 or HI16: the pairing
    with the low halves tells), 'lo16'); GameRelocError for anything else. gr (GameRelocs): a word the shadow run
    wrote at its group's moved address (a game word found through a pointer of the game, e.g. a vanilla fighter's
    motion info in .data) is the word at the link address"""
    if gr is not None and set(words) != set(shadow):
        moved = {}
        for a, w in shadow.items():
            if a in words:
                moved[a] = w
                continue
            for g, d in ((CODE, SHADOW_DT), (DATA, SHADOW_DD)):
                lo, hi = gr.ranges[g]
                if lo + d <= a < hi + d and (a - d) in words:
                    if (a - d) in shadow:
                        raise GameRelocError('the shadow run wrote 0x%08X both at its address and moved' % (a - d))
                    moved[a - d] = w
                    break
            else:
                moved[a] = w
        shadow = moved
    if set(words) != set(shadow):
        extra = sorted(set(words) ^ set(shadow))
        raise GameRelocError('the generators wrote other words with the game moved (%d, e.g. 0x%08X): their game '
                             'addresses can\'t be told' % (len(extra), extra[0]))
    out, bad = {}, []
    for a, w0 in words.items():
        w1 = shadow[a]
        if w0 == w1:
            continue
        d = (w1 - w0) & 0xFFFFFFFF
        dlo = ((w1 & 0xFFFF) - (w0 & 0xFFFF)) & 0xFFFF
        same_hi = w0 >> 16 == w1 >> 16
        if d == SHADOW_DT:
            out[a] = ('addr32', CODE)
        elif d == SHADOW_DD:
            out[a] = ('addr32', DATA)
        elif same_hi and dlo in (SHADOW_DT >> 16, (SHADOW_DT >> 16) + 1) and w0 >> 26 != 18:
            out[a] = ('ha16', CODE)
        elif same_hi and dlo in (SHADOW_DD >> 16, (SHADOW_DD >> 16) + 1) and w0 >> 26 != 18:
            out[a] = ('ha16', DATA)
        elif same_hi and dlo == SHADOW_DT & 0xFFFF and w0 >> 26 != 18:
            out[a] = ('lo16', CODE)
        elif same_hi and dlo == SHADOW_DD & 0xFFFF and w0 >> 26 != 18:
            out[a] = ('lo16', DATA)
        else:
            bad.append('0x%08X: 0x%08X / 0x%08X' % (a, w0, w1))
    if bad:
        raise GameRelocError('%d word(s) change with the game moved, but not as a relocation (%s): their game '
                             'addresses can\'t be told' % (len(bad), '; '.join(bad[:4])))
    return out
