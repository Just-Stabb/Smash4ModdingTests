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


def new_motions():
    """(body [(anim, flags)], tico [(anim, flags)])"""
    r = record()
    body = [(m['anim'], num(m.get('flags', 0))) for m in r['motions_new']]
    tico = [(m['anim'], num(m.get('flags', 0))) for m in r['weapon_motions_new']['0x%X' % WKIND]]
    assert body[0][0] == FIRST_BODY and tico[0][0] == FIRST_TICO
    assert len({a for a, _f in body}) == len(body) and len({a for a, _f in tico}) == len(tico)
    return body, tico


def layout(nbody, ntico):
    """{part: address} in the region (8-aligned)"""
    at, out = LO, {}
    n = COUNT0 + nbody
    for name, size in (('main', 8 * n), ('plist', 8 * NPARTS)) + tuple(('part%d' % p, 4 * n) for p in range(NPARTS)) + (
            ('tico', 8 * (WCOUNT0 + ntico)),):
        out[name] = at
        at = (at + size + 7) & ~7
    assert at <= HI, 'yuya_motions: 0x%X bytes, the region has 0x%X' % (at - LO, HI - LO)
    out['end'] = at
    return out


def build(rpx):
    """{address: word}; asserts the words it replaces"""
    import kind_expand as K
    img = K.Image(rpx)
    body, tico = new_motions()
    at = layout(len(body), len(tico))
    n, wn = COUNT0 + len(body), WCOUNT0 + len(tico)
    assert img.w(DESC) == KIND and img.w(DESC + 4) == MINFO, 'descriptor 0x%08X is not kind 0x4A\'s copy' % DESC
    cur = (img.w(MINFO), img.w(MINFO + 4), img.w(MINFO + 8), img.w(MINFO + 12))
    fresh = cur == (MAIN0, COUNT0, PARTS0, NPARTS)
    assert fresh or cur == (at['main'], n, at['plist'], NPARTS), \
        'motion info 0x%08X: %s, not kind_expand\'s copy or this cave\'s' % (MINFO, [hex(x) for x in cur])
    wcur = (img.w(WMINFO), img.w(WMINFO + 4))
    assert img.w(WDESC + 8) == WMINFO, 'descriptor 0x%08X +8: not 0x1AB\'s motion info' % WDESC
    assert wcur in ((WENTS0, WCOUNT0), (at['tico'], wn)), \
        'tico motion info 0x%08X: {0x%08X, %d}, not weapon_expand_append\'s copy or this cave\'s' % ((WMINFO,) + wcur)
    assert fresh == (wcur == (WENTS0, WCOUNT0)), 'body and tico tables: one patched, the other not'
    if fresh:
        end = min(HI, img.text_end())   # past the text's end: free (the text grows over it)
        assert end <= LO or not any(img.blob(LO, end - LO)), 'region 0x%08X-0x%08X not free' % (LO, HI)
    out = {}
    # body: the main table (his entries from the original copy: on a patched input, the cave's own first 0x253)
    src_main = MAIN0 if fresh else at['main']
    for i in range(COUNT0):
        out[at['main'] + 8 * i] = img.w(src_main + 8 * i)
        out[at['main'] + 8 * i + 4] = img.w(src_main + 8 * i + 4)
    for k, (anim, fl) in enumerate(body):
        assert fl == fl & 0x00FFFF7F, '%s: flags 0x%X (bit 0x80 / the high byte come from vl group 1)' % (anim, fl)
        out[at['main'] + 8 * (COUNT0 + k)] = anim_hash(anim)
        out[at['main'] + 8 * (COUNT0 + k) + 4] = fl
    src_plist = PARTS0 if fresh else at['plist']
    for p in range(NPARTS):
        tbl, pid = img.w(src_plist + 8 * p), img.w(src_plist + 8 * p + 4)
        if tbl:
            src = tbl
            if fresh:
                tbl = at['part%d' % p]
            assert tbl == at['part%d' % p]
            for i in range(COUNT0):
                out[tbl + 4 * i] = img.w(src + 4 * i)
            for k in range(len(body)):
                out[tbl + 4 * (COUNT0 + k)] = 0
        out[at['plist'] + 8 * p] = tbl
        out[at['plist'] + 8 * p + 4] = pid
    out[MINFO] = at['main']
    out[MINFO + 4] = n
    out[MINFO + 8] = at['plist']
    # tico
    src_w = WENTS0 if fresh else at['tico']
    for i in range(WCOUNT0):
        out[at['tico'] + 8 * i] = img.w(src_w + 8 * i)
        out[at['tico'] + 8 * i + 4] = img.w(src_w + 8 * i + 4)
    for k, (anim, fl) in enumerate(tico):
        out[at['tico'] + 8 * (WCOUNT0 + k)] = anim_hash(anim)
        out[at['tico'] + 8 * (WCOUNT0 + k) + 4] = fl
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
    a = ap.parse_args()
    out = build(a.rpx)
    if a.info:
        body, tico = new_motions()
        at = layout(len(body), len(tico))
        print('kind 0x%X motion info 0x%08X -> {0x%08X, 0x%X, part list 0x%08X}' % (KIND, MINFO, out[MINFO],
                                                                                   out[MINFO + 4], out[MINFO + 8]))
        for k, (anim, fl) in enumerate(body):
            print('  0x%03X %-44s 0x%08X flags 0x%X' % (COUNT0 + k, anim, anim_hash(anim), fl))
        print('weapon 0x%X motion info 0x%08X -> {0x%08X, %d}' % (WKIND, WMINFO, out[WMINFO], out[WMINFO + 4]))
        for k, (anim, fl) in enumerate(tico):
            print('  %3d %-44s 0x%08X flags 0x%X' % (WCOUNT0 + k, anim, anim_hash(anim), fl))
        print('region 0x%08X - 0x%08X (0x%X bytes used)' % (LO, HI, at['end'] - LO))
        return
    print(' '.join(L.grow_args(HI) + ['0x%08X=0x%08X' % kv for kv in sorted(out.items())]))


if __name__ == '__main__':
    main()
