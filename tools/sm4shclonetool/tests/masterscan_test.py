#!/usr/bin/env python3
"""(2.2) The master scan (masterscan.py), the site catalogue (sitecat.py), the Cemu pack reader (cemupack.py) and the
reserved-area layout (areas.py):

  python3 tools/sm4shclonetool/tests/masterscan_test.py WORK VANILLA.rpx PROJECT [MODIFIED.rpx]

PROJECT: a project built with every executable output (run_all's project_outputs: INSTALL_TO_code/cross_f.rpx,
INSTALL_TO_sd/, INSTALL_TO_cemu/). MODIFIED.rpx (or $S4CT_EXAMPLE_MASTER): an executable another tool modified, scanned
against VANILLA (its numbers are printed; repository only).
- the vanilla executable: an empty report;
- the project's outputs, every route: the patched rpx (its marker), vanilla + the SD folder, vanilla + one Aroma
  .patch file, vanilla + the Cemu pack: every one decodes the same expansion (kinds 0x41 + n, next character id 59 + n,
  the stage kinds / cosmetic rows, the weapon kinds used = the registry's), takes the same hooks, finds the registry
  (2.2: in the Aroma file's meta and the Cemu pack's json);
- a synthetic master: vanilla + `b` / `bl` hooks at 5 catalogued sites and one bumped count: those, and only those;
- the catalogue: its lowest b / bl hook is areas.LOWEST_HOOK, the hub is a hole no part writes, every area tiles the
  standard space, Sm4shCloneTool's area is its code space.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
sys.path.insert(0, TOOL)
from sm4shclonetool import _paths  # noqa: F401,E402
from sm4shclonetool import areas as AR  # noqa: E402
from sm4shclonetool import exe as X  # noqa: E402
from sm4shclonetool import masterscan as MS  # noqa: E402
from sm4shclonetool import patchset as PS  # noqa: E402
from sm4shclonetool import sitecat as SC  # noqa: E402
from sm4shclonetool.rpx import Rpx  # noqa: E402

RES, FAILS = [], []


def check(what, got, want=True):
    ok = got == want
    RES.append('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': %r (want %r)' % (got, want)))
    if not ok:
        FAILS.append(what)
    print(RES[-1], flush=True)
    return ok


def decoded(rep):
    x = rep['expansions']
    return {'kinds': (x['kinds']['count'], x['kinds']['next_ui_id'], x['kinds']['capacity']),
            'stages': (x['stages']['kinds'], x['stages']['next_cosmetic']),
            'weapons': (x['weapons']['capacity'], x['weapons'].get('next_kind')),
            'hooks': sorted(e['addr'] for e in rep['sites']['taken'] if e['shape'] in SC.HOOK_SHAPES)}


def run(work, vanilla, project, modified=None):
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    # ---------------------------------------------------------------- the layout and the catalogue
    cat = SC.build(vanilla)
    ab = [c for c in cat if c['shape'] in ('A', 'B')]
    lo, size = AR.HUB
    check('areas: the reserved areas tile 0x%08X-0x%08X, the hub (0x%08X, %d dispatchers) is in Sm4shCloneTool\'s '
          'area and in reach of every hook' % (AR.SPACE[0], AR.SPACE[1], lo, size // AR.DISPATCH_STRIDE),
          AR.check_layout())
    check('areas: Sm4shCloneTool\'s area is its code space (0x%08X, %d KB = exe.MAX_SPACE)' % (
        AR.AREAS[AR.CLONETOOL][1], AR.AREAS[AR.CLONETOOL][2] >> 10),
        (AR.AREAS[AR.CLONETOOL][1], AR.AREAS[AR.CLONETOOL][2]), (X.DEFAULT_BASE, X.MAX_SPACE))
    check('site catalogue: %d words (%d b / bl hooks, the lowest 0x%08X = areas.LOWEST_HOOK); no generator writes the '
          'hub' % (len(cat), len(ab), min(c['addr'] for c in ab)),
          (min(c['addr'] for c in ab), [c['addr'] for c in cat if lo <= c['addr'] < lo + size]), (AR.LOWEST_HOOK, []))
    hdr = AR.dispatch_header(0x03127990, 0x818C0000, False)
    mem = {0x04B81200 - AR.DISPATCH_HEADER + 4 * i: w for i, w in enumerate(hdr)}
    for i in range(AR.DISPATCH_PRE + 1 + AR.DISPATCH_POST + 1 + AR.DISPATCH_PRE + AR.DISPATCH_POST):
        mem.setdefault(0x04B81200 + 4 * i, AR.NOP)
    d = AR.read_dispatch(mem.get, 0x04B81200)
    check('dispatcher header (standard 1) reads back: hook, displaced word, slots', (d['hook'], d['orig'], d['call'],
                                                                                    d['pre'], d['post']),
          (0x03127990, 0x818C0000, False, 4, 4))
    # ---------------------------------------------------------------- vanilla
    rep = MS.scan(vanilla)
    check('vanilla: an empty report (no changed word, no code past the game\'s, no hook taken, no registry)',
          (rep['empty'], rep['changed']['total'], rep['sites']['hooks_taken'], rep['markers']), (True, 0, 0, []))
    text = MS.text(rep)
    check('vanilla: the report says so', 'Nothing: every word is the game\'s' in text, True)
    # ---------------------------------------------------------------- the project's outputs, every route
    import json
    reg = json.load(open(os.path.join(project, 'sm4shclonetool_project.json')))['registry']
    n, ns = len(reg['fighters']), len(reg['stages'])
    want = {'kinds': (0x41 + n, 59 + n, max(0x60, (0x41 + n + 0xF) & ~0xF)),
            'stages': (0x80 + 2 * ns, 0x38 + ns),
            'weapons': (max(0x1C0, (0x185 + X.n_weapons(reg) + 0xF) & ~0xF), 0x185 + X.n_weapons(reg))}
    rpx = os.path.join(project, 'INSTALL_TO_code', 'cross_f.rpx')
    sd = os.path.join(project, 'INSTALL_TO_sd')
    one = os.path.join(sd, 'wiiu', 'sm4shclonetool', '%016X.patch' % PS.TITLE_IDS[0])
    cemu = os.path.join(project, 'INSTALL_TO_cemu')
    got = {}
    for what, master, patches in (('patched rpx', rpx, []), ('vanilla + SD folder', vanilla, [sd]),
                                  ('vanilla + Aroma .patch', vanilla, [one]), ('vanilla + Cemu pack', vanilla, [cemu])):
        r = MS.scan(master, patches)
        g = decoded(r)
        got[what] = g
        regs = [m['registry'] for m in r['markers']]
        check('%s: %d fighter / %d stage clone(s) decoded (kinds 0x%X, next character id %d, stage kinds 0x%X, next '
              'cosmetic 0x%X, weapon kinds used to 0x%X), %d of %d hooks taken, the registry found'
              % (what, n, ns, g['kinds'][0], g['kinds'][1], g['stages'][0], g['stages'][1], g['weapons'][1] or 0,
                 r['sites']['hooks_taken'], r['sites']['hooks_total']),
              ({k: g[k] for k in want}, [[f['name'] for f in x['fighters']] for x in regs][:1]),
              (want, [[f['name'] for f in reg['fighters']]]))
        open(os.path.join(work, what.replace(' ', '_').replace('+', '').replace('.', '') + '.txt'), 'w').write(
            MS.text(r))
    hooks = {k: v['hooks'] for k, v in got.items()}
    check('every route takes the same hook sites (%d)' % len(hooks['patched rpx']),
          len({tuple(v) for v in hooks.values()}), 1)
    # ---------------------------------------------------------------- a synthetic master
    x = Rpx(vanilla)
    picks = [c for c in cat if c['shape'] in ('A', 'B')][:3] + [c for c in cat if c['shape'] == 'C'][:2]
    cave = 0x04B90000
    for i, c in enumerate(picks):
        a = c['addr']
        x.w32(a, 0x48000000 | ((cave + 0x40 * i - a) & 0x3FFFFFC) | (1 if c['shape'] in ('B', 'C') else 0))
    import kind_expand as K
    imm = next(c for c in cat if c['addr'] == K.IMMEDIATES[0][0])        # the count the scan decodes
    x.w32(imm['addr'], (x.r32(imm['addr']) & 0xFFFF0000) | 0x42)
    x.set_text_end(cave + 0x1000)
    for i in range(len(picks)):
        x.w32(cave + 0x40 * i, 0x4E800020)
    syn = os.path.join(work, 'synthetic.rpx')
    x.save(syn)
    r = MS.scan(syn, [], vanilla)
    taken = sorted(e['addr'] for e in r['sites']['taken'])
    check('a synthetic master (5 hooks at catalogued sites, a bumped kind count, code past the game\'s): exactly those '
          'sites, as b / bl into new code; kinds 0x42; no registry; its code block found',
          (taken, sorted({e['how'] for e in r['sites']['taken'] if e['shape'] in SC.HOOK_SHAPES}),
           r['expansions']['kinds']['count'], r['markers'], [a['block'] for a in r['code_areas']]),
          (sorted([c['addr'] for c in picks] + [imm['addr']]), ['b', 'bl'], 0x42, [], [cave]))
    os.unlink(syn)
    # ---------------------------------------------------------------- another tool's executable (repository only)
    modified = modified or os.environ.get('S4CT_EXAMPLE_MASTER')
    if modified and os.path.exists(modified):
        r = MS.scan(modified, [], vanilla)
        k = r['expansions']['kinds']
        open(os.path.join(work, 'modified.txt'), 'w').write(MS.text(r))
        check('a modified executable (another tool\'s): %d changed words, code to 0x%08X, %d of %d hooks taken, kinds '
              '0x%X of capacity 0x%X (next character id %d), stage kinds 0x%X, no registry'
              % (r['changed']['total'], r['text_end'], r['sites']['hooks_taken'], r['sites']['hooks_total'],
                 k['count'], k['capacity'], k['next_ui_id'], r['expansions']['stages']['kinds']),
              (r['markers'], k['count'] <= k['capacity'], len(k.get('names') or []) == k['added'],
               r['changed']['total'] > 0), ([], True, True, True))
    _ = struct


def main():
    work, vanilla, project = sys.argv[1:4]
    run(work, vanilla, project, sys.argv[4] if len(sys.argv) > 4 else None)
    print('\n%d checks, %d failed' % (len(RES), len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
