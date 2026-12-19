#!/usr/bin/env python3
"""TEST ONLY Highway Star (tico.mscsb) variants to split the Training Reset hang (fighters/yuya/README.md "Diag 4 and the
A / B builds"). Diag 3's log (test A): the Stand on / off a few times, then Reset: the game hangs two frames after the
reset's re-entry. Diag 2's: a Reset with the Stand never shown went through, the first Stand-on after it hung. What the
Stand-on adds natively is (1) Highway Star's model drawn (VisibilityModule 1) and (2) the Stand effects (the on / off
flashes 0x34A002A / 2B, the onomatopoeia model 0x34A003D, the aura model 0x34A002D). Each variant leaves out one:

  nomodel  Highway Star never shown (every VisibilityModule(0x2710, 1 / on) made 0); the effects as the release
  nofx     the Stand effects never asked (yy_fx_flash / yy_fx_gion_on / yy_fx_aura empty); his model as the release

If nomodel stops the hang and nofx doesn't, the model's draw (or its state across the reset) is it; the other way
round, the effects.

  python3 tools/yuya_ab_variants.py fighters/yuya/weapons/tico.c OUTDIR          (writes OUTDIR/tico_V.c and .mscsb)
  python3 -I tools/yuya_ab_variants.py --check OUTDIR                             (replays the Stand on / off on each)
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def nomodel(src):
    out, n = re.subn(r'VisibilityModule\(0x2710, (?:0x1|on)\);', 'VisibilityModule(0x2710, 0);', src)
    assert n >= 2 and 'VisibilityModule(0x2710, on);' not in out, n
    return out


def nofx(src):
    out = src
    for head in ('void yy_fx_flash(int id)\n{\n', 'void yy_fx_gion_on()\n{\n', 'void yy_fx_aura()\n{\n'):
        assert out.count(head) == 1, head
        out = out.replace(head, head + '    return;                                 // TEST ONLY (yuya_ab_variants nofx)\n')
    return out


VARIANTS = {'nomodel': nomodel, 'nofx': nofx}


def build(src_path, outdir):
    src = open(src_path).read()
    os.makedirs(outdir, exist_ok=True)
    for name, f in VARIANTS.items():
        c = os.path.join(outdir, 'tico_%s.c' % name)
        open(c, 'w').write(f(src))
        subprocess.check_call([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                               os.path.join(HERE, 'mscinfo.xml'), c, '-o', os.path.join(outdir, 'tico_%s.mscsb' % name)],
                              stdout=subprocess.DEVNULL)
        print('%s: %s' % (name, os.path.join(outdir, 'tico_%s.mscsb' % name)))


def check(outdir):
    sys.path.insert(0, HERE)
    import yuya_msc_test as T
    fails = 0
    for name in VARIANTS:
        L = T.LumaSp(os.path.join(outdir, 'tico_%s.mscsb' % name), os.path.join(outdir, 'tico_%s.c' % name))
        L.run('func_43')
        shown, fx = set(), set()
        for on in [0.0] * 3 + [1.0] * 30 + [0.0] * 30 + [1.0] * 10:
            L.calls = []
            L.slot(1, on=on, motion=0, claim=2.0, scale=1.0)
            L.frame()
            for sid, a in L.calls:
                if sid == 0x39 and a and a[0] == 0x2710 and len(a) > 1:
                    shown.add(a[1])
                if sid == 0x1C and len(a) > 1 and a[0] in (0x3, 0x2712) and a[1] >> 16 == 0x34A:
                    fx.add(a[1])
        want_shown = {0} if name == 'nomodel' else {0, 1}
        want_fx = set() if name == 'nofx' else {0x34A002A, 0x34A002B, 0x34A003D, 0x34A002D}
        ok = shown == want_shown and fx == want_fx
        fails += not ok
        print('%s %s: VisibilityModule values %s, Stand effects asked %s' % (
            'ok  ' if ok else 'FAIL', name, sorted(shown), ', '.join('0x%X' % x for x in sorted(fx)) or 'none'))
    print('%d failed' % fails)
    return fails


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--check' in sys.argv and len(a) == 1:
        sys.exit(1 if check(a[0]) else 0)
    if len(a) != 2:
        sys.exit(__doc__)
    build(a[0], a[1])


if __name__ == '__main__':
    main()
