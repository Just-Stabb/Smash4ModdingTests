"""(2.2) Cemu graphic packs as input: a pack folder's rules.txt and its Cemuhook-format patches.txt read and evaluated
into words (the game's words and the code cave's), for the master scan (masterscan.py) and, later, a merge.

What is read (Cemuhook's patches.txt, as Cemu's ParseCemuhookPatchesTxtInternal reads the subset packs use):
  [Group]                       one group a section, each with its own code cave
  moduleMatches = 0x.., 0x..    the executables (Cemu's module checksum, patchset.cemu_hash) it applies to
  codeCaveSize = 0x..           the group's cave size
  name = expression             a symbol (a value up to 8 MB is a cave offset: Cemu adds the cave's address)
  0xADDR = .int / .uint / .word / .long EXPR[, EXPR...]    words (0xADDR up to 8 MB: a cave offset)
  0xADDR = .short / .byte / .float / .string ...            the other data directives
  0xADDR = an instruction       assembled (the instructions vendor/ppcasm knows; symbols substituted)
Expressions: numbers, symbols, + - * / and parentheses, ha() / hi() / lo() (patchset writes only these). Anything else
on a line is reported (the line is skipped), so a scan never fails on a pack it only half understands. Cemu's own
format (patch_*.asm files, which Cemu prefers when present) is listed but not read yet.

Also read: sm4shclonetool_pack.json (2.2; beside rules.txt in this tool's own packs): the registry the pack was built
from.
"""
import json
import os
import re
import struct

from . import _paths  # noqa: F401

CAVE_REL = 8 * 1024 * 1024                  # Cemu's _relocateAddress: an address up to 8 MB is cave-relative


class CemuError(Exception):
    pass


def evaluate(expr, syms):
    """Cemu's ExpressionParser on what packs write: numbers, symbols, + - * / and parentheses, ha() / hi() / lo()"""
    toks = re.findall(r'0[xX][0-9A-Fa-f]+|\d+\.\d*|\d+|[A-Za-z_$][A-Za-z0-9_.$]*|[()+\-*/]|\S', expr)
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
        if re.match(r'\d+\.\d*$', t):
            return float(t)
        if t.isdigit():
            return int(t)
        if re.match(r'[A-Za-z_$]', t):
            if peek() == '(':
                take()
                v = add()
                if take() != ')':
                    raise CemuError('parentheses mismatch: %r' % expr)
                v = int(v) & 0xFFFFFFFF
                f = t.lower()
                if f in ('ha', 'ha16'):
                    return ((v >> 16) + ((v >> 15) & 1)) & 0xFFFF
                if f in ('hi', 'hi16'):
                    return (v >> 16) & 0xFFFF
                if f in ('lo', 'lo16'):
                    return v & 0xFFFF
                raise CemuError('unknown function %s()' % t)
            if t not in syms:
                raise CemuError('unknown symbol %r' % t)
            return syms[t]
        raise CemuError('unexpected %r in %r' % (t, expr))

    def mul():
        v = atom()
        while peek() in ('*', '/'):
            op = take()
            w = atom()
            v = v * w if op == '*' else (v // w if isinstance(v, int) and isinstance(w, int) else v / w)
        return v

    def add():
        v = mul()
        while peek() in ('+', '-'):
            op = take()
            w = mul()
            v = v + w if op == '+' else v - w
        return v
    v = add()
    if peek() is not None:
        raise CemuError('trailing %r in %r' % (peek(), expr))
    return v


def _split(args):
    out, depth, cur = [], 0, ''
    for c in args:
        if c == ',' and depth == 0:
            out.append(cur)
            cur = ''
            continue
        depth += c == '('
        depth -= c == ')'
        cur += c
    if cur.strip():
        out.append(cur)
    return [x.strip() for x in out]


class Group:
    def __init__(self, name):
        self.name = name
        self.matches = []
        self.cave_size = 0
        self.symdefs = []           # (line, name, expression)
        self.entries = []           # (line, address, text)

    def evaluate(self, cave_base, sections=None):
        """({address: word}, [notes]) with this group's cave at cave_base; sections: [(lo, hi)] of the module (a
        non-cave address outside them is reported)"""
        notes = []
        syms = {'_cave': cave_base}
        for n, nm, ex in self.symdefs:
            try:
                v = evaluate(ex, syms)
                syms[nm] = cave_base + v if isinstance(v, int) and 0 <= v <= CAVE_REL else v
            except CemuError as e:
                notes.append('[%s] line %d: symbol %s: %s' % (self.name, n, nm, e))
        mem = {}                    # byte address -> byte

        def put(at, blob):
            for i, b in enumerate(blob):
                mem[at + i] = b
        for n, addr, text in self.entries:
            at = cave_base + addr if addr <= CAVE_REL else addr
            if sections and addr > CAVE_REL and not any(lo <= at < hi for lo, hi in sections):
                notes.append('[%s] line %d: 0x%08X is neither in the cave nor in a section of the module' % (
                    self.name, n, addr))
                continue
            try:
                put(at, _assemble(text, at, syms))
            except (CemuError, ValueError, KeyError, AssertionError) as e:
                notes.append('[%s] line %d: %r not understood (%s): skipped' % (self.name, n, text, e))
        words = {}
        for a in sorted(mem):
            w = a & ~3
            if w in words:
                continue
            words[w] = None
        for w in list(words):
            words[w] = tuple(mem.get(w + i) for i in range(4))
        return words, notes


def _assemble(text, at, syms):
    """the bytes of one patches.txt right-hand side at address at"""
    m = re.match(r'(?i)\.(int|uint|word|long|short|half|byte|float|string)\b\s*(.*)$', text)
    if m:
        d, args = m.group(1).lower(), m.group(2)
        if d == 'string':
            s = re.match(r'"(.*)"\s*$', args)
            if not s:
                raise CemuError('.string needs a "quoted" string')
            return s.group(1).encode('latin1') + b'\0'
        out = b''
        for a in _split(args):
            v = evaluate(a, syms)
            if d == 'float':
                out += struct.pack('>f', float(v))
            elif d in ('short', 'half'):
                out += struct.pack('>H', int(v) & 0xFFFF)
            elif d == 'byte':
                out += struct.pack('>B', int(v) & 0xFF)
            else:
                out += struct.pack('>I', int(v) & 0xFFFFFFFF)
        return out
    # an instruction: symbols replaced by their values, then vendor/ppcasm
    from ppcasm import Asm

    def sub(mo):
        t = mo.group(0)
        if t in syms:
            return '0x%X' % (int(syms[t]) & 0xFFFFFFFF)
        return t
    line = re.sub(r'[A-Za-z_$][A-Za-z0-9_.$]*', lambda mo: sub(mo) if mo.start() > 0 else mo.group(0), text)
    line = re.sub(r'\b(ha|hi|lo)(16)?\(([^()]*)\)', lambda mo: '0x%X' % evaluate(mo.group(0), syms), line)
    a = Asm(at)
    a.asm(line)
    return b''.join(struct.pack('>I', w) for w in a.words())


def parse_patches(text):
    """patches.txt -> ([Group], [notes])"""
    groups, notes, g = [], [], None
    for n, raw in enumerate(text.split('\n'), 1):
        line = raw
        for c in ';#':
            if c in line:
                line = line[:line.index(c)]
        line = line.strip()
        if not line:
            continue
        if line.startswith('['):
            if not line.endswith(']'):
                notes.append('line %d: a bad group line' % n)
                continue
            g = Group(line[1:-1])
            groups.append(g)
            continue
        if g is None:
            notes.append('line %d: outside a group: skipped' % n)
            continue
        m = re.match(r'(?i)moduleMatches\s*=\s*(.*)$', line)
        if m:
            for v in m.group(1).split(','):
                try:
                    g.matches.append(int(v.strip(), 16))
                except ValueError:
                    notes.append('line %d: moduleMatches value %r' % (n, v))
            continue
        m = re.match(r'(?i)codeCaveSize\s*=\s*(.*)$', line)
        if m:
            try:
                g.cave_size = int(evaluate(m.group(1), {}))
            except CemuError as e:
                notes.append('line %d: codeCaveSize: %s' % (n, e))
            continue
        m = re.match(r'0[xX]([0-9A-Fa-f]{1,8})\s*=\s*(.*)$', line)
        if m:
            g.entries.append((n, int(m.group(1), 16), m.group(2).strip()))
            continue
        m = re.match(r'([A-Za-z_$][A-Za-z0-9_.$]*)\s*=\s*(.+)$', line)
        if m:
            g.symdefs.append((n, m.group(1), m.group(2)))
            continue
        m = re.match(r'([A-Za-z_$][A-Za-z0-9_.$]*)\s*:$', line)
        notes.append('line %d: %s: skipped' % (n, 'a label (not read yet)' if m else 'invalid syntax %r' % line))
    return groups, notes


def parse_rules(text):
    """rules.txt [Definition] -> {key: value}"""
    out, sec = {}, None
    for raw in text.split('\n'):
        line = raw.strip()
        if not line or line.startswith(('#', ';')):
            continue
        if line.startswith('['):
            sec = line[1:-1].strip()
            continue
        if sec == 'Definition' and '=' in line:
            k, v = line.split('=', 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def read_pack(folder):
    """{'path', 'rules', 'groups', 'asm_files', 'registry' (sm4shclonetool_pack.json or None), 'notes'}"""
    from .patchset import PACK_JSON
    out = {'path': folder, 'rules': {}, 'groups': [], 'asm_files': [], 'registry': None, 'notes': []}
    rp = os.path.join(folder, 'rules.txt')
    if os.path.exists(rp):
        out['rules'] = parse_rules(open(rp, encoding='utf-8', errors='replace').read())
    else:
        out['notes'].append('no rules.txt: not a graphic pack folder')
    out['asm_files'] = sorted(f for f in os.listdir(folder) if f.lower().startswith('patch_') and
                              f.lower().endswith('.asm'))
    if out['asm_files']:
        out['notes'].append('Cemu-format patch files %s are not read yet (Cemu applies them instead of patches.txt)'
                            % ', '.join(out['asm_files']))
    pp = os.path.join(folder, 'patches.txt')
    if os.path.exists(pp):
        out['groups'], notes = parse_patches(open(pp, encoding='utf-8', errors='replace').read())
        out['notes'] += notes
    jp = os.path.join(folder, PACK_JSON)
    if os.path.exists(jp):
        try:
            out['registry'] = json.load(open(jp))
        except ValueError as e:
            out['notes'].append('%s: not JSON (%s)' % (PACK_JSON, e))
    return out


def find_packs(folder):
    """the graphic pack folders at or under folder (a pack, a graphicPacks folder, or INSTALL_TO_cemu)"""
    out = []
    for root, ds, fs in os.walk(folder):
        ds.sort()
        if 'rules.txt' in fs:
            out.append(root)
            ds[:] = []
    return out
