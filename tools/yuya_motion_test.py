#!/usr/bin/env python3
"""Tests tools/yuya_motion_cave.py (exe_chain.py step yuya_motions: Yuya's body motion table and Highway Star's grown)
in the patched RPX against the executable it was built on (unicorn for the game's own code).

  python3 tools/yuya_motion_test.py OUT.rpx IN.rpx [BODY_MTABLE TICO_MTABLE VL_YUYA.bin] [--stage 2]
  python3 tools/yuya_motion_cave.py test OUT.rpx IN.rpx ...

--stage 2 tests step yuya_motions2 (region yuya_motions2, "motions_new2": 0x265 -> 0x267 and 148 -> 150, stage 1's
entries the "as before" ones); --stage 3 step yuya_motions3 (0x267 -> 0x26A, tico 150 as it was; the move flag 0x4 on
0x58 / 0x5C: FLAG_SET, kept by the run-time build); the counts below are stage 1's.

- the words: OUT differs from IN only in the region yuya_motions, kind 0x4A's motion info +0 / +4 / +8 and tico
  0x1AB's +0 / +4; the region was free in IN; the text grows to the region's end; the cave on its own output gives the
  same words (idempotent);
- the fighter descriptor getter 0x02E4313C for every kind 0 - 0x60: the same descriptor and motion info on both but for
  0x4A; 0x4A's: 0x265 motions, his 0x253 entries and part-table words as before, the new ones the records' hashes /
  flags, 0 in every part table;
- the weapon descriptor getter 0x0320D934 for every weapon kind 0 - 0x1BF: the same but for 0x1AB; 0x1AB's: 148, the
  121 as before, then the new;
- 0x02EA9008 (the run-time table build, the game's code) on kind 0x4A with a vl group 1 of 0x265 entries: it walks all
  0x265 (byte 1 -> entry +4 of the last new motion too), the descriptor's +0x1C = the new table;
- with the data files: motion.mtable's count is the table's (body 0x265, tico 148) and its new names are the slots'
  scripts; fighter_param_vl_yuya.bin's group 1 has 0x265 entries.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kind_expand as K  # noqa: E402
import yuya_motion_cave as C  # noqa: E402
from stage_slot_test import machine, call  # noqa: E402

FDESC, WDESC_GETTER, BUILD = 0x02E4313C, 0x0320D934, 0x02EA9008
fails = 0


def check(what, ok, detail=''):
    global fails
    print('%s  %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ' (%s)' % detail))
    if not ok:
        fails += 1


def rd(mu, a, n):
    return bytes(mu.mem_read(a, n))


def w(mu, a):
    return struct.unpack('>I', rd(mu, a, 4))[0]


def fighter_info(mu, kind):
    try:
        return _fighter_info(mu, kind)
    except Exception as e:  # noqa: BLE001  (an unused kind's default descriptor: compared as the error)
        return 'error', repr(e)


def _fighter_info(mu, kind):
    d = call(mu, FDESC, 0, kind)
    if not d:
        return d, None
    mi = w(mu, d + 4)
    main, cnt, pl, pn = struct.unpack('>4I', rd(mu, mi, 16))
    parts = []
    for p in range(min(pn, 16)):
        t, pid = struct.unpack('>II', rd(mu, pl + 8 * p, 8))
        parts.append((pid, rd(mu, t, 4 * cnt) if t else b''))
    return d, (cnt, rd(mu, main, 8 * cnt), parts)


def weapon_info(mu, kind):
    d = call(mu, WDESC_GETTER, 0, kind)
    if not d:
        return d, None
    mi = w(mu, d + 8)
    if not mi:
        return d, (0, b'')
    ents, cnt = struct.unpack('>II', rd(mu, mi, 8))
    return d, (cnt, rd(mu, ents, 8 * cnt) if ents and cnt else b'')


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    stage = 1
    if '--stage' in argv:
        i = argv.index('--stage')
        stage = int(argv[i + 1])
        del argv[i:i + 2]
    patched, base = argv[0], argv[1]
    data = argv[2:5]
    P, B = K.Image(patched), K.Image(base)
    body, tico = C.new_motions(stage)
    c0, w0 = C.counts(stage)
    LO, HI = C.L.span(C.STAGES[stage][0])
    n, wn = c0 + len(body), w0 + len(tico)
    diffs = []
    bmem = dict(B.mem)
    for pb, pd in P.mem:
        bd = bmem.get(pb, b'')
        for i in range(0, len(pd), 4):
            if pd[i:i + 4] != (bd[i:i + 4] or b'\0\0\0\0'):   # past the input's text end: zero
                diffs.append(pb + i)
    inplace = {C.MINFO, C.MINFO + 4, C.MINFO + 8, C.WMINFO, C.WMINFO + 4}
    outside = [a for a in diffs if not (LO <= a < HI or a in inplace)]
    check('the words: only the region 0x%08X-0x%08X and the 5 motion-info words changed (%d words)' % (
        LO, HI, len(diffs)), not outside, str([hex(a) for a in outside[:8]]))
    # (a stage with no new tico entry, stage 3, leaves his count word as it was)
    must = inplace - (set() if tico else {C.WMINFO + 4})
    check('the in-place words all changed', must <= set(diffs), str(sorted(must - set(diffs))))
    check('the text grows to the region\'s end (0x%08X)' % HI, P.text_end() >= HI, '0x%08X' % P.text_end())
    end = min(HI, B.text_end())
    check('the region was free in the input', end <= LO or not any(B.blob(LO, end - LO)))
    again = C.build(patched, stage)
    check('the cave on its own output: the same words (idempotent)', all(P.w(a) == v for a, v in again.items()))

    mu, mb = machine(patched), machine(base)
    same, bad = 0, []
    for k in range(0x61):
        if k == C.KIND:
            continue
        if fighter_info(mu, k) != fighter_info(mb, k):
            bad.append(hex(k))
        else:
            same += 1
    check('fighter getter: every other kind 0 - 0x60 the same descriptor and motion info (%d kinds)' % same, not bad,
          str(bad[:10]))
    dp, (cnt, tbl, parts) = fighter_info(mu, C.KIND)
    db, (cnt0, tbl0, parts0) = fighter_info(mb, C.KIND)
    check('0x4A: the same descriptor 0x%08X, 0x%X motions (was 0x%X)' % (dp, cnt, cnt0),
          dp == db == C.DESC and cnt == n and cnt0 == c0)
    fset = C.FLAG_SET.get(stage, {})
    tbl0x = bytearray(tbl0)
    for i, fl in fset.items():
        tbl0x[8 * i + 4:8 * i + 8] = struct.pack('>I', struct.unpack('>I', tbl0[8 * i + 4:8 * i + 8])[0] | fl)
    check('0x4A: his 0x%X entries unchanged%s' % (c0, ', but the stage\'s flags (%s)' % ', '.join(
        '0x%X |= 0x%X' % kv for kv in sorted(fset.items())) if fset else ''), tbl[:8 * c0] == bytes(tbl0x))
    if fset:
        check('0x4A: the stage\'s flags were not there before (%s)' % sorted(hex(i) for i in fset),
              all(not (struct.unpack('>I', tbl0[8 * i + 4:8 * i + 8])[0] & fl) for i, fl in fset.items()))
    want = b''.join(struct.pack('>II', C.anim_hash(a), f) for a, f in body)
    check('0x4A: entries 0x%X - 0x%X = the records\' {hash, flags} (%s ... %s)' % (c0, n - 1, body[0][0],
                                                                                 body[-1][0]), tbl[8 * c0:] == want)
    check('0x4A: the same part ids, each part table\'s 0x%X words unchanged, 0 for the new' % c0,
          [p for p, _t in parts] == [p for p, _t in parts0] and
          all((t[:4 * c0] == t0 and not any(t[4 * c0:])) if t0 else not t
              for (_p, t), (_p0, t0) in zip(parts, parts0)))
    same, bad = 0, []
    for k in range(0x1C0):
        if k == C.WKIND:
            continue
        if weapon_info(mu, k) != weapon_info(mb, k):
            bad.append(hex(k))
        else:
            same += 1
    check('weapon getter: every other weapon kind 0 - 0x1BF the same (%d kinds)' % same, not bad, str(bad[:10]))
    dp, (wc, wt) = weapon_info(mu, C.WKIND)
    db, (wc0, wt0) = weapon_info(mb, C.WKIND)
    check('0x1AB: the same descriptor 0x%08X, %d motions (was %d)' % (dp, wc, wc0),
          dp == db == C.WDESC and wc == wn and wc0 == w0)
    check('0x1AB: its %d entries unchanged' % w0, wt[:8 * w0] == wt0)
    want = b''.join(struct.pack('>II', C.anim_hash(a), f) for a, f in tico)
    check('0x1AB: entries %d - %d = the records\' {hash, flags}' % (w0, wn - 1), wt[8 * w0:] == want)

    # the run-time build on a fake manager: [mgr + 0x25B0 + 4 * kind] -> vl set, +0xC -> group 1
    mgr, vs, grp, sp = 0x7F001000, 0x7F004000, 0x7F005000, 0x7F00F000
    mu.mem_write(mgr, b'\0' * 0x3000)
    mu.mem_write(mgr + 0x25B0 + 4 * C.KIND, struct.pack('>I', vs))
    mu.mem_write(vs + 0xC, struct.pack('>I', grp))
    mu.mem_write(grp, b''.join(bytes([i & 1, (i * 7 + 3) & 0xFF, 0, 0, 0, 0]) for i in range(n)))
    mu.mem_write(C.DESC + 0x1C, b'\0' * 4)
    from unicorn.ppc_const import UC_PPC_REG_5
    mu.reg_write(UC_PPC_REG_5, C.KIND)
    try:
        call(mu, BUILD, mgr, C.DESC)
        ran = True
    except Exception as e:  # noqa: BLE001
        ran = repr(e)
    t = w(mu, C.DESC + 0x1C)
    got = [rd(mu, t + 8 * i + 4, 1)[0] for i in range(n)] if ran is True else []
    lp = [bool(rd(mu, t + 8 * i + 7, 1)[0] & 0x80) for i in range(n)] if ran is True else []
    check('0x02EA9008(kind 0x4A): descriptor +0x1C = the new table, vl group 1 byte 1 in every one of the 0x%X entries, '
          'byte 0 -> 0x80' % n, ran is True and t == LO and got == [(i * 7 + 3) & 0xFF for i in range(n)] and
          lp == [bool(i & 1) for i in range(n)], str(ran))
    if fset and ran is True:
        kept = [(hex(i), rd(mu, t + 8 * i + 7, 1)[0] & fl) for i, fl in sorted(fset.items())]
        check('0x02EA9008: the stage\'s flags kept in the run-time table (%s)' % kept,
              all(v == fl for (_i, v), fl in zip(kept, [fl for _i, fl in sorted(fset.items())])))
    if data:
        import mtable
        import fighter_param_vl as V
        bm, tm, vl = data
        for path, cntw, recs in ((bm, n, body), (tm, wn, tico)):
            hs = mtable.read(path)
            check('%s: %d entries (the table\'s)' % (path, cntw), len(hs) == cntw, 'got %d' % len(hs))
        vf = V.load(vl, 'rosetta')
        cnt1 = len(vf.members[0].entries)
        check('%s: vl group 1 has 0x%X entries' % (vl, n), cnt1 == n, 'got 0x%X' % cnt1)
    print('\n%d failure(s)' % fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
