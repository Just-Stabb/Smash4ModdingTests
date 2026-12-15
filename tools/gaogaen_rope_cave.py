#!/usr/bin/env python3
"""Incineroar's rope article (Ultimate's gaogaen_rope, Alolan Whip): weapon kind 0x1AA in the executable, as an
exe_chain.py step (fighters/gaogaen/README.md "v8").

  python3 tools/gaogaen_rope_cave.py --rpx RPX            print rpx_patch.py arguments for RPX
  python3 tools/gaogaen_rope_cave.py test OUT RPX           weapon_expand_append.py's test on OUT (RPX patched: every
                                                            weapon kind, BY_DESIGN failures set apart) and the rope's own

What it adds: the "gaogaen" record's `weapons` in tools/extra_kinds.json (the rope: a copy of Mario's fireball,
kind 0x1AA, max 1, its own singleton with "on_hit" 0 / bits 0x1F, its native per-frame code nopped ("nop2"), its
4 motion slots' animations FitGaogaenRopeAppear / Wait / Bend / End, a static param getter over the fireball's vl
values ("params": the base's getters read Mario's vl slot, empty when he isn't in the match), and Incineroar's own
article list (Bowser's, the rope placed before its first special entry) on his fighter descriptor copy, through
tools/weapon_expand_append.py, into the exe_layout.py region `gaogaen_rope` (0x04C22000 - 0x04C24000). The region
lies inside the base's text (c5f30431's text ends at 0x04C25000), so nothing grows, and inside the rollback snapshot's
cave range (0x04B77E20 to the text's end, cemu/README.md); it holds tables and code only (no word written at run
time).

OLD (what the input executable has) is extra_kinds.json with the gaogaen record's weapons left out, so the step makes
the same words from the same input whatever else the spec gains later (exe_chain.py's reproducibility).
"""
import argparse
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as L  # noqa: E402

SPEC = os.path.join(HERE, 'extra_kinds.json')
FIGHTER = 'gaogaen'
LO, HI = L.span('gaogaen_rope')
RB_CAVE = 0x04B77E20               # cemu/patches/0105: the rollback snapshot's cave range starts here (to the text end)


ROPE_KIND = 0x1AA
LAST_KIND = 0x49                   # the last fighter kind in the executables this step builds on (Giga Mac)


def as_of_rope(d):
    """the spec as this step knows it: fighter kinds past LAST_KIND and weapon kinds appended after the rope (Yuya's
    0x4A and 0x1AB, tools/yuya_cave.py: a later exe_chain.py step) left out, so the step makes the same words whatever
    the spec gains later (kind_expand.py lays the descriptors by the kinds it is given)"""
    d['kinds'] = [r for r in d['kinds'] if int(r['kind'], 0) <= LAST_KIND]
    for r in d['kinds']:
        w = r.get('weapons')
        if w:
            keep = {n: v for n, v in w.items() if int(v['kind'] if isinstance(v, dict) else v, 0) <= ROPE_KIND}
            if keep:
                r['weapons'] = keep
            else:
                r.pop('weapons')
    return d


def new_spec(path):
    """the spec with the rope (as of this step), written to PATH"""
    json.dump(as_of_rope(json.load(open(SPEC))), open(path, 'w'), indent=1)
    return path


def old_spec(path):
    """the spec without the gaogaen record's weapons, written to PATH"""
    d = as_of_rope(json.load(open(SPEC)))
    for r in d['kinds']:
        if r['name'] == FIGHTER:
            r.pop('weapons', None)
    json.dump(d, open(path, 'w'), indent=1)
    return path


def build_args(rpx):
    import kind_expand as K
    import weapon_expand_append as A
    end = K.Image(rpx).text_end()        # read before build (its kind_expand_incremental install changes the answer)
    assert end >= HI, 'the text ends at 0x%08X, before the region\'s end' % end
    with tempfile.TemporaryDirectory() as tmp:
        old = old_spec(os.path.join(tmp, 'kinds_old.json'))
        B, info, new = A.build(rpx, old, new_spec(os.path.join(tmp, 'kinds_new.json')), (LO, HI))
        assert info['end'] <= HI, 'the rope cave ends at 0x%08X, past 0x%08X' % (info['end'], HI)
        # the rest: kind 0x1AA's entries in weapon_expand.py's per-kind tables (0x04BB0000 - 0x04BB8000), its module
        # row, kind_expand.py's gaogaen descriptor +8 (his own list): all in the caves, inside the rollback snapshot
        assert all(RB_CAVE <= a < end for a in B.words), 'a word outside the snapshotted caves'
        return A.args(B, end), info, new


# weapon_expand_test.py lines that fail on any appended layout by design: its "cave within 0x04BB0000 - 0x04BB8000"
# (APPEND), the reserved kinds 0x1A1 - 0x1A3 in the switches / accessors (made by tools/gekkouga_clone_cave.py's own
# cave, not in the spec), and the "its own" part of the motion-info check for every "anims" article (Byleth's, Cementoss's,
# GigaMac's and this rope's: the entries are their own animations by design; checked here instead)
BY_DESIGN = ('FAIL cave within 0x04BB0000-0x04BB8000', 'motion info copy')


def by_design(line):
    if line.startswith(BY_DESIGN[0]):
        return True
    if BY_DESIGN[1] in line and '(want (True, True, True))' in line:
        return True
    if (line.startswith('FAIL switch ') or line.startswith('FAIL accessor ')) and '(want [])' in line:
        bad = line.split(': ', 2)[-1].rsplit(' (want', 1)[0]
        return all(k in ('0x1a1', '0x1a2', '0x1a3') for k in __import__('re').findall(r"\('(0x[0-9a-f]+)'", bad))
    return False


def test(out, rpx):
    import io
    import contextlib
    import struct
    import zlib
    import kind_expand as K
    import weapon_expand_append as A
    buf = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(buf):
        old = old_spec(os.path.join(tmp, 'kinds_old.json'))
        try:
            A.cmd_test(out, rpx, old, new_spec(os.path.join(tmp, 'kinds_new.json')), '0x%08X' % LO, '0x%08X' % HI)
        except SystemExit:
            pass
    lines = buf.getvalue().splitlines()
    fails = [ln for ln in lines if ln.startswith('FAIL') and not by_design(ln)]
    oks = sum(1 for ln in lines if ln.startswith('ok'))
    # the rope's own checks
    spec = next(r for r in json.load(open(SPEC))['kinds'] if r['name'] == FIGHTER)['weapons']['rope']
    nk = K.num(spec['kind'])
    img = K.Image(out)
    _b, info, _n = A.build(rpx, old_spec(os.path.join(tempfile.gettempdir(), 'gaogaen_rope_old.json')),
                           new_spec(os.path.join(tempfile.gettempdir(), 'gaogaen_rope_new.json')), (LO, HI))
    at, rows, d = info['lists'][0x43]
    got = [r[0] & 0x3FFFFFFF for r in rows]
    mine = []
    mine.append(('article list: Bowser\'s breath then the rope (article 1)', got == [0x5F, nk], got))
    mine.append(('his descriptor +8 = the list', img.w(d + 8) == at, '0x%08X' % img.w(d + 8)))
    d1 = info['descriptors'][nk][0]
    mi = img.w(d1 + 8)
    ents, cnt = img.w(mi), img.w(mi + 4)
    want = [zlib.crc32(n.encode(), 0xFFFFFFFF) for n in spec['anims']]
    have = [img.w(ents + 8 * i) for i in range(cnt)]
    mine.append(('motion info: 4 slots, the anims\' pack keys', have == want, ['0x%08X' % h for h in have]))
    mine.append(('every word in the region or the snapshotted caves', all(RB_CAVE <= a < img.text_end()
                                                                          for a in _b.words), ''))
    mine.append(('the region ends in its span', info['end'] <= HI, '0x%08X' % info['end']))
    for name, ok, val in mine:
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': %s' % (val,)))
    for ln in fails:
        print(ln)
    bad = len(fails) + sum(1 for _n, ok, _v in mine if not ok)
    print('gaogaen_rope test: %d weapon_expand_test checks ok, %d by design (README), %d own checks, %d failed' % (
        oks, sum(1 for ln in lines if ln.startswith('FAIL')) - len(fails), len(mine), bad))
    sys.exit(1 if bad else 0)


def main():
    if sys.argv[1:2] == ['test']:
        test(*sys.argv[2:4])
        return
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--info', action='store_true', help='the layout on stderr')
    a = ap.parse_args()
    args, info, new = build_args(a.rpx)
    if a.info:
        sys.stderr.write('gaogaen_rope: kinds %s, 0x%08X - 0x%08X, lists %s\n' % (
            ', '.join('0x%X' % k for k in sorted(new)), info['start'], info['end'],
            {('0x%X' % k): ('0x%08X' % at, ['0x%X' % (e[0] & 0x3FFFFFFF) for e in rows])
             for k, (at, rows, _d) in info['lists'].items()}))
    print(' '.join(args))


if __name__ == '__main__':
    main()
