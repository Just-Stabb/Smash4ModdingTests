#!/usr/bin/env python3
"""Yuya Fungami (fighter/yuya, kind 0x4A, base Rosalina; fighters/yuya/README.md): his executable side, as an
exe_chain.py step.

  python3 tools/yuya_cave.py --rpx RPX          print rpx_patch.py arguments for RPX (the chain's line_guard output)
  python3 tools/yuya_cave.py test OUT RPX       the tests of every part on OUT (RPX patched)

What it adds, from the "yuya" record of tools/extra_kinds.json (the same steps as tools/gigamac_exe_build.py 1 - 3 and
10a, on this chain):
1. kind_expand.py / base_effects_cave.py / base_customs_cave.py with the record, run on RPX as on a virtual base
   (tools/kind_expand_incremental.py build; OLD = the spec without the record). Ten kinds no longer fit below
   0x04BAD800 (costume_group_cave.py, sound_alias_cave.py and kirby_copy_pool_cave.py sit in kind_expand's old tail):
   with --spill the allocations from the one that would pass 0x04BAD800 go to the exe_layout.py region kind_spill
   (the vl load / unload cases of the last kinds, the hooks, the six switch tables, the two sound-name tables); the
   nine-kind layout below it is what the old spec makes (the reproduction check: only the three words other caves
   wrote differ). The other fighters' article lists (weapon_expand_append.py's / gaogaen_rope's) are read from RPX's
   descriptor copies (--list). Natively: character id 68's name "Yuya", save record and random entry; base_customs
   maps id 68 to Rosalina's custom moves; base_effects loads Rosalina's effect banks with kind 0x4A.
2. the words other caves wrote into kind_expand's region, at their new places: Greninja's descriptor case
   (gekkouga_clone_cave.py) and kirby_copy_pool_cave.py's hooks on Sephiroth's vl load / unload cases.
3. sound_alias_cave.py's table row for 0x4A (reference/port_sound_ids.json "yuya": se 2043 / vc 6038 / cheer 6112,
   Rosalina's ids, which his copied banks' soundlabeltable rows use).
4. weapon_expand_append.py: his own Luma, weapon kind 0x1AB (a copy of tico 0x9A, article 0, his article list =
   Rosalina's with tico remapped), in the exe_layout.py region yuya_weapons. Steps 1 - 3 run with the record's weapons
   left out (as gigamac_exe_build.py), so kind_expand lays the same words whatever this step adds.
The text grows to yuya_weapons' end (both regions are inside the rollback snapshot's cave range, 0x04B77E20 to the text
end). No hook on shared code beyond what kind_expand / sound_alias already hook; nothing in this step runs per frame.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as L  # noqa: E402

SPEC = os.path.join(HERE, 'extra_kinds.json')
NEW = 'yuya'
SPILL_AT = 0x04BAD800                          # costume_group_cave.py's CAVE: the first cave in kind_expand's old tail
SPILL_LO, SPILL_HI = L.span('kind_spill')
LO, HI = L.span('yuya_weapons')
RB_CAVE = 0x04B77E20                           # the rollback snapshot's cave range starts here (to the text end)
GK_KIND = 0x30                                 # Greninja (gekkouga_clone_cave.py's descriptor case)
MOVED = 3                                      # Greninja's case + kirby_copy_pool's two hooks


def specs(tmp):
    spec = json.load(open(SPEC))
    old = dict(spec, kinds=[r for r in spec['kinds'] if r['name'] != NEW])
    assert len(old['kinds']) == len(spec['kinds']) - 1, 'no "%s" record in %s' % (NEW, SPEC)
    s1 = dict(spec, kinds=[dict((k, v) for k, v in r.items() if not (r['name'] == NEW and k == 'weapons'))
                           for r in spec['kinds']])
    paths = {}
    for name, d in (('old', old), ('step1', s1)):
        paths[name] = os.path.join(tmp, 'kinds_%s.json' % name)
        json.dump(d, open(paths[name], 'w'), indent=1)
    kind = int(next(r for r in spec['kinds'] if r['name'] == NEW)['kind'], 0)
    return paths, kind, old


def desc_of_case(img, case):
    """a kind_expand / gekkouga descriptor case: lis r3, hi / addi r3, r3, lo"""
    import gigamac_exe_build as G
    a, b = img.w(case), img.w(case + 4)
    assert a >> 16 == 0x3C60 and b >> 16 == 0x3863, 'not a descriptor case at 0x%08X' % case
    return ((a & 0xFFFF) << 16) + G.sx(b)


def article_lists(img, old):
    """--list KIND=ADDR for every new kind of OLD with weapons: its descriptor copy's +8 as RPX has it"""
    import gigamac_exe_build as G
    tbl = G.table(img, G.DESC_SWITCH)
    out = []
    for r in old['kinds']:
        if r.get('weapons'):
            k = int(r['kind'], 0)
            d = desc_of_case(img, img.w(tbl + 4 * k))
            assert img.w(d) == k, 'descriptor copy of 0x%X' % k
            out.append('0x%X=0x%08X' % (k, img.w(d + 8)))
    return out


def patch(src, dst, args):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'rpx_patch.py'), src, dst] + args, check=True,
                   stdout=subprocess.DEVNULL)


def words_of(args):
    return [(int(a, 16), int(w, 16)) for a, w in (t.split('=') for t in args if '=' in t and ':' not in t)]


def build(rpx, tmp, log=None):
    """every step on RPX in TMP: (the merged words, {step: words}, the stepwise result's path, info)"""
    import kind_expand as K
    import gigamac_exe_build as G
    log = log or (lambda *_a: None)
    img = K.Image(rpx)
    end = img.text_end()
    assert end <= SPILL_LO, 'the text already ends at 0x%08X, past kind_spill\'s start' % end
    paths, kind, old = specs(tmp)
    grow = L.grow_args(HI)
    steps = {}

    # 1. kind_expand / base_effects / base_customs (kind_expand_incremental, spilled)
    a1 = os.path.join(tmp, 'step1.args')
    lists = article_lists(img, old)
    out = subprocess.run([sys.executable, os.path.join(HERE, 'kind_expand_incremental.py'), 'build', rpx, paths['old'],
                          paths['step1'], a1, '--spill', '0x%08X:0x%08X:0x%08X' % (SPILL_AT, SPILL_LO, SPILL_HI),
                          '--list'] + lists, check=True, capture_output=True, text=True).stdout
    log(out.strip())
    first = out.splitlines()[0]
    assert ', %d differ from the executable' % MOVED in first, 'kind_expand\'s old spec doesn\'t reproduce RPX: ' + first
    steps['kind_expand'] = words_of(open(a1).read().split())
    s1 = os.path.join(tmp, 'step1.rpx')
    patch(rpx, s1, grow + open(a1).read().split())

    # 2. Greninja's descriptor case; kirby_copy_pool's hooks on the moved vl cases
    b, n = K.Image(rpx), K.Image(s1)
    args = []
    old_desc, new_desc = G.table(b, G.DESC_SWITCH), G.table(n, G.DESC_SWITCH)
    gk = b.w(old_desc + 4 * GK_KIND)
    assert not (K.CAVE <= gk < SPILL_AT), 'Greninja\'s case is kind_expand\'s own'
    args.append('0x%08X=0x%08X' % (new_desc + 4 * GK_KIND, gk))
    for k in range(0x41, kind):
        ol, ou = G.vl_cases(b, k)
        nl, nu = G.vl_cases(n, k)
        x = b.w(ol)
        if x >> 26 == 18 and x & 3 == 1 and G.POOL_LO <= G.target(ol, x) < G.POOL_HI:
            args.append('0x%08X=0x%08X' % (nl, G.branch(nl, G.target(ol, x), True)))
        x = b.w(ou)
        if G.POOL_LO <= G.target(ou, x) < G.POOL_HI:
            args.append('0x%08X=0x%08X' % (nu, G.branch(nu, G.target(ou, x), False)))
    assert len(args) == MOVED, args
    log('step 2: descriptor table 0x%08X -> 0x%08X; %d moved words' % (old_desc, new_desc, len(args)))
    steps['moved'] = words_of(args)
    s2 = os.path.join(tmp, 'step2.rpx')
    patch(s1, s2, args)

    # 3. sound alias row
    import sound_alias_cave as SA
    img2 = K.Image(s2)
    words, hooks, labels = SA.build()
    args = ['0x%08X=0x%08X' % (SA.CAVE + 4 * i, x) for i, x in enumerate(words) if img2.w(SA.CAVE + 4 * i) != x]
    args += ['0x%08X=0x%08X' % (at, x) for at, x in sorted(hooks.items()) if img2.w(at) != x]
    row = labels['table'] + 16 * (kind - SA.FIRST_KIND)
    assert args and all(row <= int(x.split('=')[0], 16) < row + 16 for x in args), \
        'sound alias: more than the 0x%X row' % kind
    log('step 3: sound alias row 0x%08X, %d words' % (row, len(args)))
    steps['sound_alias'] = words_of(args)
    s3 = os.path.join(tmp, 'step3.rpx')
    patch(s2, s3, args)

    # 4. his tico (weapon kind 0x1AB) and article list
    import weapon_expand_append as A
    with contextlib.redirect_stdout(io.StringIO()):
        B, info, new = A.build(s3, paths['step1'], SPEC, (LO, HI))
    assert info['end'] <= HI, 'the weapon append ends at 0x%08X, past 0x%08X' % (info['end'], HI)
    args = A.args(B, HI)
    log('step 4: weapon kinds %s, 0x%08X - 0x%08X, %d words' % (
        ', '.join('0x%X' % k for k in sorted(new)), info['start'], info['end'], len(B.words)))
    steps['weapons'] = words_of(args)
    s4 = os.path.join(tmp, 'step4.rpx')
    patch(s3, s4, args)

    merged = {}
    for name in ('kind_expand', 'moved', 'sound_alias', 'weapons'):
        merged.update(steps[name])
    hi_end = max(merged)
    assert hi_end < HI, 'a word past yuya_weapons'
    # (every word from RB_CAVE up is in the rollback snapshot's cave range: RB_CAVE to the text end)
    return merged, steps, s4, dict(kind=kind, lists=lists, weapon_info=info, new=new, end=hi_end, paths=paths)


def build_args(rpx, log=None):
    with tempfile.TemporaryDirectory() as tmp:
        merged, _steps, s4, _info = build(rpx, tmp, log)
        args = L.grow_args(HI) + ['0x%08X=0x%08X' % kv for kv in sorted(merged.items())]
        # the one-call form gives the stepwise result, byte for byte
        one = os.path.join(tmp, 'one.rpx')
        patch(rpx, one, args)
        assert open(one, 'rb').read() == open(s4, 'rb').read(), 'one call differs from the steps'
        return args


def by_design(line, block, expected, alist):
    """a failing line of the part tests that fails on any already-expanded input, or names this step's own words"""
    import re
    if 'unpatched' in line or 'DLC) still -1' in line:
        return True                           # compared with the unpatched game: RPX has nine new kinds already
    if block.startswith('FAIL vl load 0x42'):
        return True                           # Sephiroth's vl cases go through kirby_copy_pool's hooks (RPX's too)
    if 'every generated word is in the patched RPX' in line:
        got = set(int(x, 16) for x in re.findall(r"'(0x[0-9a-f]+)'", line))
        return got <= expected                # the moved words and the article list's +8, written after the build
    if '+8 = its own article list' in line:
        return int(line.split(': ')[-1].split()[0]) == alist
    return False


def report(name, text, expected, alist, check):
    lines = text.splitlines()
    bad, design, block = [], 0, ''
    for ln in lines:
        if (ln.startswith('FAIL ') or ln.startswith('ok   ')) and ln[5:6] not in ('', ' '):
            block = ln                        # a check's first line (its sub-checks are indented after the mark)
        if ln.lstrip().startswith('FAIL') and not ln.startswith('FAILS') and not ln.startswith('FAILED'):
            if by_design(ln, block, expected, alist):
                design += 1
            else:
                bad.append(ln)
    print('  %s: %d ok, %d by design, %d failed' % (name, sum(1 for ln in lines if ln.lstrip().startswith('ok')),
                                                   design, len(bad)))
    for ln in bad:
        print('   ' + ln[:300])
    check('%s: no failure but the by-design ones' % name, not bad)


def test(out, rpx):
    import kind_expand as K
    fails = []

    def check(name, ok, val=''):
        print('%s %s%s' % ('ok  ' if ok else 'FAIL', name, '' if ok else ': %s' % (val,)))
        if not ok:
            fails.append(name)
    spill = '0x%08X:0x%08X:0x%08X' % (SPILL_AT, SPILL_LO, SPILL_HI)
    with tempfile.TemporaryDirectory() as tmp:
        merged, steps, s4, info = build(rpx, tmp, print)
        check('OUT is the stepwise build', open(out, 'rb').read() == open(s4, 'rb').read())
        img = K.Image(out)
        check('every kind_expand word below the spill boundary or in kind_spill',
              all(a < K.CAVE or K.CAVE <= a < SPILL_AT or SPILL_LO <= a < SPILL_HI for a, _w in steps['kind_expand']))
        kept = [a for a in range(SPILL_AT, 0x04BB0000, 4) if K.Image(rpx).w(a) != img.w(a)]
        check('costume_group / sound_alias / kirby_copy_pool words unchanged but the 0x4A alias row',
              all(a in dict(steps['sound_alias']) for a in kept), ['0x%08X' % a for a in kept[:8]])
        check('text grown to yuya_weapons\' end', img.text_end() >= HI, '0x%08X' % img.text_end())
        # the per-part tests, each on its own input / output; RPX is expanded already, so their comparisons with
        # "the unpatched game" fail by design (by_design below), the new kind's own checks are what count
        s1, s4 = os.path.join(tmp, 'step1.rpx'), os.path.join(tmp, 'step4.rpx')
        expected = set(a for a, _w in steps['moved'] + steps['weapons'])
        alist = info['weapon_info']['lists'][info['kind']][0]
        for t, patched in (('kind_expand_test', s4), ('base_effects_test', s1), ('base_customs_test', s1)):
            r = subprocess.run([sys.executable, os.path.join(HERE, 'kind_expand_incremental.py'), 'test', t, patched,
                                rpx, '--spill', spill] + (['--list'] + info['lists'] if t == 'kind_expand_test' else []),
                               capture_output=True, text=True)
            report(t, r.stdout + r.stderr, expected, alist, check)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'sound_alias_cave_test.py'),
                            os.path.join(tmp, 'step3.rpx'), os.path.join(tmp, 'step2.rpx')], capture_output=True, text=True)
        report('sound_alias_cave_test', r.stdout + r.stderr, expected, alist, check)
        s3 = os.path.join(tmp, 'step3.rpx')
        import weapon_expand_append as A
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                A.cmd_test(out, s3, info['paths']['step1'], SPEC, '0x%08X' % LO, '0x%08X' % HI)
            except SystemExit:
                pass
        import gaogaen_rope_cave as GR
        lines = buf.getvalue().splitlines()
        wfails = [ln for ln in lines if ln.startswith('FAIL') and not GR.by_design(ln)]
        print('  weapon_expand_test: %d ok, %d by design, %d failed' % (
            sum(1 for ln in lines if ln.startswith('ok')),
            sum(1 for ln in lines if ln.startswith('FAIL')) - len(wfails), len(wfails)))
        for ln in wfails:
            print('   ' + ln)
        check('weapon_expand_test: no failure but the by-design ones', not wfails)
        # his tico: own kind, article 0 of his list, descriptor +8 = the list
        nk = 0x1AB
        at, rows, d = info['weapon_info']['lists'][info['kind']]
        got = [r[0] & 0x3FFFFFFF for r in rows]
        check('article list: tico remapped to 0x1AB at article 0', got[:1] == [nk], ['0x%X' % g for g in got])
        check('his descriptor +8 = the list', img.w(d + 8) == at, '0x%08X' % img.w(d + 8))
    print('yuya_cave test: %d failed' % len(fails))
    return 1 if fails else 0


def main():
    if sys.argv[1:2] == ['test']:
        sys.exit(test(*sys.argv[2:4]))
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--info', action='store_true', help='each step\'s summary on stderr')
    a = ap.parse_args()
    log = (lambda *m: sys.stderr.write(' '.join(str(x) for x in m) + '\n')) if a.info else None
    print(' '.join(build_args(a.rpx, log)))


if __name__ == '__main__':
    main()
