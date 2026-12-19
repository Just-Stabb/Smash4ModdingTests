#!/usr/bin/env python3
"""Yuya's new motion slots (exe_chain.py step yuya_motions, Yuya hitboxes phase): his body motion table (kind 0x4A) and
Highway Star's (his tico, weapon kind 0x1AB) grow past their bases' counts, so the Stand-on normals / specials and
Highway Star's paired motions get slots of their own. Prints rpx_patch.py arguments.

  python3 tools/yuya_motion_cave.py --rpx IN.rpx              (the rpx_patch arguments)
  python3 tools/yuya_motion_cave.py --rpx IN.rpx --info       (the slots)
  python3 tools/yuya_motion_cave.py test OUT.rpx IN.rpx       (unicorn: tools/yuya_motion_test.py)

The data: tools/extra_kinds.json's yuya record, "motions_new" (body: one {"anim", "flags"} a slot from 0x253, in
order) and "weapon_motions_new" ({"0x1AB": [{"anim", "flags"}, ...]}: from tico's 121, in order). Not "motions":
kind_expand.py takes those as changes inside the base's count (asserted there, and checked against the base's table by
kind_expand_test.py), so the yuya step (kind_expand_incremental.py) never sees the new slots and its output stays as it
was (39fa2062).

Body (kind 0x4A): his descriptor and motion info are kind_expand.py's copies in its cave (descriptor 0x04BAC370, motion
info 0x04BAC3A8 -> {main table 0x04BAC3C0, 0x253 motions, Rosalina's part list 0x103E8690, 6 parts}). As
sm4shclonetool's motion_exe.build: a new main table (his 0x253 entries, then one {crc32(anim, 0xFFFFFFFF), flags} a new
motion), a new part list with each of its part tables copied and grown (0 for the new motions: no hand / face part
animation), and the motion info's +0 / +4 / +8 rewritten (3 words in place, in kind_expand's cave: no relocation).
0x02EA9008 writes the main table at run time from vl group 1 (6 bytes a motion, count from the motion info), so the
table is in the region below, inside the rollback snapshot's cave range, and fighter_param_vl_yuya.bin's group 1 must
have as many entries (tools/fighter_param_vl.py), as motion.mtable must (tools/mtable.py).
Tico (0x1AB): its motion info is tools/weapon_expand_append.py's copy (0x04C2C008 -> {0x04C2C028, 121 entries}, from
the descriptor at 0x04C2C430 +8, the weapon getter 0x0320D934): a new entries table (the 121, then the new ones), +0 /
+4 rewritten (2 words). Static (nothing writes it).
5 words in place, each asserted (the copy's value, or this cave's own: idempotent); the region asserted free first.
Region (tools/exe_layout.py): yuya_motions 0x04C2E000 - 0x04C34000; 0x04C2D000 - 0x04C2E000 is left for the Stand Rush
World_Stop (world_stop). The text grows to the region's end.
Stages 2 / 3 (--stage, exe steps yuya_motions2 / yuya_motions3: regions yuya_motions2 / yuya_motions3): the previous
stage's tables copied into the stage's region with its records appended ("motions_new2" / "motions_new3"; stage 3 has
no tico record: tico's 150 entries are copied as they are), the same 5 motion-info words rewritten; FLAG_SET: flag bits
a stage ORs into existing entries (stage 3: the move flag 0x4 on AttackS3 0x58 / AttackHi3 0x5C, the borrowed moves).
"""
import argparse
import json
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exe_layout as L  # noqa: E402

KIND, WKIND = 0x4A, 0x1AB
DESC = 0x04BAC370               # kind 0x4A's descriptor (kind_expand.py's copy)
MINFO = 0x04BAC3A8              # ... its motion info
MAIN0, COUNT0 = 0x04BAC3C0, 0x253
PARTS0, NPARTS = 0x103E8690, 6  # Rosalina's part list (the copy keeps her pointer)
WDESC = 0x04C2C430              # 0x1AB's descriptor (weapon_expand_append.py's copy)
WMINFO = 0x04C2C008
WENTS0, WCOUNT0 = 0x04C2C028, 121
LO, HI = L.span('yuya_motions')
FIRST_BODY = 'FitRosettaBodyMainC00StandOnAttack11'
FIRST_TICO = 'FitRosettaTicoMainA00HsWaitItem'


def anim_hash(name):
    return zlib.crc32(name.encode(), 0xFFFFFFFF) & 0xFFFFFFFF


def num(v):
    return int(v, 0) if isinstance(v, str) else int(v)


def record():
    with open(os.path.join(HERE, 'extra_kinds.json')) as f:
        recs = json.load(f)['kinds']
    r = next(x for x in recs if x['name'] == 'yuya')
    assert num(r['kind']) == KIND and num(r['weapons']['tico']) == WKIND
    return r


STAGES = {1: ('yuya_motions', 'motions_new', 'weapon_motions_new'),
          2: ('yuya_motions2', 'motions_new2', 'weapon_motions_new2'),
          3: ('yuya_motions3', 'motions_new3', 'weapon_motions_new3')}
# a stage's flag bits ORed into existing main-table entries (its copy of them): stage 3 (the borrowed moves,
# fighters/yuya/README.md "Borrowed moves"): the root moves the fighter (0x4, docs/kind-expansion.md) on AttackS3 0x58
# (Little Mac's jab 2) and AttackHi3 0x5C (Bayonetta's forward tilt 2), whose sources carry it (their TransN travels)
FLAG_SET = {3: {0x58: 0x4, 0x5C: 0x4}}


def new_motions(stage=1):
    """(body [(anim, flags)], tico [(anim, flags)]) of a stage's records"""
    r = record()
    _reg, bk, tk = STAGES[stage]
    body = [(m['anim'], num(m.get('flags', 0))) for m in r[bk]]
    tico = [(m['anim'], num(m.get('flags', 0))) for m in r[tk]['0x%X' % WKIND]]
    if stage == 1:
        assert body[0][0] == FIRST_BODY and tico[0][0] == FIRST_TICO
    allb = [a for st in range(1, stage + 1) for a, _f in (body if st == stage else new_motions(st)[0])]
    allt = [a for st in range(1, stage + 1) for a, _f in (tico if st == stage else new_motions(st)[1])]
    assert len(set(allb)) == len(allb) and len(set(allt)) == len(allt), 'a name twice across the stages'
    return body, tico


def counts(stage):
    """(body count, tico count) before the stage"""
    n, wn = COUNT0, WCOUNT0
    for st in range(1, stage):
        b, t = new_motions(st)
        n, wn = n + len(b), wn + len(t)
    return n, wn


def layout(nbody, ntico, stage=1):
    """{part: address} in the stage's region (8-aligned)"""
    lo, hi = L.span(STAGES[stage][0])
    c0, w0 = counts(stage)
    at, out = lo, {}
    n = c0 + nbody
    for name, size in (('main', 8 * n), ('plist', 8 * NPARTS)) + tuple(('part%d' % p, 4 * n) for p in range(NPARTS)) + (
            ('tico', 8 * (w0 + ntico)),):
        out[name] = at
        at = (at + size + 7) & ~7
    assert at <= hi, '%s: 0x%X bytes, the region has 0x%X' % (STAGES[stage][0], at - lo, hi - lo)
    out['end'] = at
    return out


def previous(stage):
    """the tables the stage's input holds: (main, count, part list, {part: table}, tico entries, tico count)"""
    if stage == 1:
        return MAIN0, COUNT0, PARTS0, None, WENTS0, WCOUNT0
    b, t = new_motions(stage - 1)
    at = layout(len(b), len(t), stage - 1)
    n, wn = counts(stage)
    return at['main'], n, at['plist'], at, at['tico'], wn


def build(rpx, stage=1):
    """{address: word}; asserts the words it replaces"""
    import kind_expand as K
    img = K.Image(rpx)
    lo, hi = L.span(STAGES[stage][0])
    body, tico = new_motions(stage)
    at = layout(len(body), len(tico), stage)
    main0, count0, parts0, _pat, went0, wcount0 = previous(stage)
    n, wn = count0 + len(body), wcount0 + len(tico)
    assert img.w(DESC) == KIND and img.w(DESC + 4) == MINFO, 'descriptor 0x%08X is not kind 0x4A\'s copy' % DESC
    cur = (img.w(MINFO), img.w(MINFO + 4), img.w(MINFO + 8), img.w(MINFO + 12))
    fresh = cur == (main0, count0, parts0, NPARTS)
    assert fresh or cur == (at['main'], n, at['plist'], NPARTS), \
        'motion info 0x%08X: %s, not the stage\'s input (%s) or its own' % (
            MINFO, [hex(x) for x in cur], 'kind_expand\'s copy' if stage == 1 else 'stage %d\'s' % (stage - 1))
    wcur = (img.w(WMINFO), img.w(WMINFO + 4))
    assert img.w(WDESC + 8) == WMINFO, 'descriptor 0x%08X +8: not 0x1AB\'s motion info' % WDESC
    assert wcur in ((went0, wcount0), (at['tico'], wn)), \
        'tico motion info 0x%08X: {0x%08X, %d}, not the stage\'s input or its own' % ((WMINFO,) + wcur)
    assert fresh == (wcur == (went0, wcount0)), 'body and tico tables: one patched, the other not'
    if fresh:
        end = min(hi, img.text_end())   # past the text's end: free (the text grows over it)
        assert end <= lo or not any(img.blob(lo, end - lo)), 'region 0x%08X-0x%08X not free' % (lo, hi)
    out = {}
    # body: the main table (the input's entries; on a patched input, the cave's own first ones)
    src_main = main0 if fresh else at['main']
    for i in range(count0):
        out[at['main'] + 8 * i] = img.w(src_main + 8 * i)
        out[at['main'] + 8 * i + 4] = img.w(src_main + 8 * i + 4) | FLAG_SET.get(stage, {}).get(i, 0)
    for k, (anim, fl) in enumerate(body):
        assert fl == fl & 0x00FFFF7F, '%s: flags 0x%X (bit 0x80 / the high byte come from vl group 1)' % (anim, fl)
        out[at['main'] + 8 * (count0 + k)] = anim_hash(anim)
        out[at['main'] + 8 * (count0 + k) + 4] = fl
    src_plist = parts0 if fresh else at['plist']
    for p in range(NPARTS):
        tbl, pid = img.w(src_plist + 8 * p), img.w(src_plist + 8 * p + 4)
        if tbl:
            src = tbl
            if fresh:
                tbl = at['part%d' % p]
            assert tbl == at['part%d' % p]
            for i in range(count0):
                out[tbl + 4 * i] = img.w(src + 4 * i)
            for k in range(len(body)):
                out[tbl + 4 * (count0 + k)] = 0
        out[at['plist'] + 8 * p] = tbl
        out[at['plist'] + 8 * p + 4] = pid
    out[MINFO] = at['main']
    out[MINFO + 4] = n
    out[MINFO + 8] = at['plist']
    # tico
    src_w = went0 if fresh else at['tico']
    for i in range(wcount0):
        out[at['tico'] + 8 * i] = img.w(src_w + 8 * i)
        out[at['tico'] + 8 * i + 4] = img.w(src_w + 8 * i + 4)
    for k, (anim, fl) in enumerate(tico):
        out[at['tico'] + 8 * (wcount0 + k)] = anim_hash(anim)
        out[at['tico'] + 8 * (wcount0 + k) + 4] = fl
    out[WMINFO] = at['tico']
    out[WMINFO + 4] = wn
    return out


def main():
    if sys.argv[1:2] == ['test']:
        import yuya_motion_test
        sys.exit(yuya_motion_test.main(sys.argv[2:]))
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--rpx', required=True)
    ap.add_argument('--info', action='store_true')
    ap.add_argument('--stage', type=int, default=1, choices=sorted(STAGES),
                    help='1: step yuya_motions ("motions_new"); 2: step yuya_motions2 ("motions_new2"); 3: step '
                         'yuya_motions3 ("motions_new3", the borrowed moves)')
    a = ap.parse_args()
    out = build(a.rpx, a.stage)
    if a.info:
        body, tico = new_motions(a.stage)
        at = layout(len(body), len(tico), a.stage)
        c0, w0 = counts(a.stage)
        lo, hi = L.span(STAGES[a.stage][0])
        print('kind 0x%X motion info 0x%08X -> {0x%08X, 0x%X, part list 0x%08X}' % (KIND, MINFO, out[MINFO],
                                                                                   out[MINFO + 4], out[MINFO + 8]))
        for k, (anim, fl) in enumerate(body):
            print('  0x%03X %-44s 0x%08X flags 0x%X' % (c0 + k, anim, anim_hash(anim), fl))
        print('weapon 0x%X motion info 0x%08X -> {0x%08X, %d}' % (WKIND, WMINFO, out[WMINFO], out[WMINFO + 4]))
        for k, (anim, fl) in enumerate(tico):
            print('  %3d %-44s 0x%08X flags 0x%X' % (w0 + k, anim, anim_hash(anim), fl))
        print('region 0x%08X - 0x%08X (0x%X bytes used)' % (lo, hi, at['end'] - lo))
        return
    print(' '.join(L.grow_args(L.span(STAGES[a.stage][0])[1]) + ['0x%08X=0x%08X' % kv for kv in sorted(out.items())]))


if __name__ == '__main__':
    main()
