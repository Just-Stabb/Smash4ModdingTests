#!/usr/bin/env python3
"""Check that every fighter effect an install's ACMD names resolves in the bank the game loads for it.

  python3 tools/effect_ref_check.py FIGHTER [FIGHTER ...] --install DIR [DIR ...] [--vanilla DIR]

DIR: a data/ root (holding fighter/...), as the user has it: the base install first, then each package in the order
it was installed (a later one's file wins). --vanilla DIR: the fighters' vanilla files (data/ root) under them all.
Every effect.bin of each FIGHTER (fighter/NAME/script/animcmd/body and every weapon/*) is read; each effect command's
id 0x3KKnnnn (a fighter bank: kind KK) is looked up in fighter/<KK's name>/effect/<KK's name>/<name>.010d0000.efc /
.ptcl, the bank the game loads for kind KK: a kind's bank sits under its own name (Mega Lucario's effects are
Lucario's bank 0x31E: fighter/lucario/effect/lucario, not fighter/lucariom).

  ERROR R1 bank-missing    the kind's efc / ptcl is in none of the dirs (e.g. shipped under another fighter's folder)
  ERROR R2 id-past-efc     entry nnnn past the efc's entries
  ERROR R3 set-past-ptcl   the entry's emitter set past the ptcl's sets
  ERROR R4 model-missing   the entry's model folder (effect/<name>/model/<model>/model.nud) in none of the dirs
  WARN  R5 empty-entry     the entry has neither a set nor a model (draws nothing)
  WARN  R6 stray-bank      an efc / ptcl of this kind's bank under a folder the game doesn't load it from
                           (fighter/<other>/effect/<name>: shipped to the wrong path)
Exits 1 on an ERROR. Lucario's Spirit Bomb v1.2 (fighters/lucario/README.md) added it: the effects the balls named
were checked against the bank by hand only.
"""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd  # noqa: E402
import efc as E  # noqa: E402
import ptcl as P  # noqa: E402
from fighter_param import KINDS  # noqa: E402

EFFECT_CMDS = ('External_Graphic', 'Graphic_Effect', 'EFFECT', 'Terminate_Graphic', 'LAST_EFFECT')


class Overlay:
    def __init__(self, dirs):
        self.dirs = dirs

    def find(self, rel):
        for d in reversed(self.dirs):
            p = os.path.join(d, rel)
            if os.path.exists(p):
                return p
        return None

    def glob(self, pattern):
        out = {}
        for d in self.dirs:
            for p in glob.glob(os.path.join(d, pattern), recursive=True):
                out[os.path.relpath(p, d)] = p
        return out


def effect_ids(path):
    """{id: {script hash, ...}} of the effect commands in an ACMD effect.bin"""
    out = {}
    for h, cmds in acmd.ACMDFile.load(path).scripts.items():
        for c in cmds:
            if c.name.startswith(EFFECT_CMDS) and c.params and isinstance(c.params[0], int):
                g = c.params[0]
                if g >> 24 == 3:
                    out.setdefault(g, set()).add(h)
    return out


def check(fighters, dirs, rep):
    ov = Overlay(dirs)
    banks = {}
    used = {}
    for f in fighters:
        for rel, p in sorted(ov.glob('fighter/%s/script/animcmd/**/effect.bin' % f).items()):
            for g, hs in effect_ids(ov.find(rel)).items():
                used.setdefault(g, set()).update((rel, h) for h in hs)
    for g in sorted(used):
        kind, n = (g >> 16) & 0xFF, g & 0xFFFF
        if kind >= len(KINDS):
            rep('ERROR', 'R1 bank-missing', 'effect 0x%07X: no fighter kind 0x%X' % (g, kind))
            continue
        name = KINDS[kind]
        if kind not in banks:
            base = 'fighter/%s/effect/%s/%s.010d0000' % (name, name, name)
            e, p = ov.find(base + '.efc'), ov.find(base + '.ptcl')
            banks[kind] = (E.Efc(open(e, 'rb').read()) if e else None, P.Ptcl(open(p, 'rb').read()) if p else None)
            if not (e and p):
                rep('ERROR', 'R1 bank-missing', '%s: kind 0x%X\'s bank, its %s in none of the dirs' % (
                    base, kind, ' and '.join(x for x, f in (('.efc', e), ('.ptcl', p)) if not f)))
            for rel in sorted(ov.glob('fighter/*/effect/%s/%s.010d0000.*' % (name, name))):
                if not rel.startswith('fighter/%s/' % name):
                    rep('WARN', 'R6 stray-bank', '%s: the game loads kind 0x%X\'s bank from fighter/%s/effect/%s' % (
                        rel, kind, name, name))
        ef, pt = banks[kind]
        where = sorted(used[g])[0]
        at = '%s %08X%s' % (where[0], where[1], ' (+%d)' % (len(used[g]) - 1) if len(used[g]) > 1 else '')
        if ef is None:
            continue
        if n >= len(ef.entries):
            rep('ERROR', 'R2 id-past-efc', 'effect 0x%07X: entry %d past the efc\'s %d (%s)' % (g, n, len(ef.entries),
                                                                                             at))
            continue
        _flags, s, m, _mf, _mc = ef.entries[n]
        if s and pt is not None and s > len(pt.sets):
            rep('ERROR', 'R3 set-past-ptcl', 'effect 0x%07X: set %d past the ptcl\'s %d (%s)' % (g, s, len(pt.sets), at))
        if m:
            mname = ef.models[m - 1] if m <= len(ef.models) else None
            if mname is None or not ov.find('fighter/%s/effect/%s/model/%s/model.nud' % (name, name, mname)):
                rep('ERROR', 'R4 model-missing', 'effect 0x%07X: model %s (%s) not found under fighter/%s/effect/%s/'
                    'model' % (g, m, mname, name, name))
        if not s and not m:
            rep('WARN', 'R5 empty-entry', 'effect 0x%07X: entry %d has no set and no model (%s)' % (g, n, at))
    return len(used)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('fighters', nargs='+')
    ap.add_argument('--install', nargs='+', required=True)
    ap.add_argument('--vanilla')
    a = ap.parse_args()
    dirs = ([a.vanilla] if a.vanilla else []) + a.install
    out = []

    def rep(level, code, msg):
        out.append((level, code, msg))
        print('%-5s %s: %s' % (level, code, msg))
    n = check(a.fighters, dirs, rep)
    errs = sum(1 for lv, _c, _m in out if lv == 'ERROR')
    print('%d effect ids checked, %d ERROR, %d WARN' % (n, errs, len(out) - errs))
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
