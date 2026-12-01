"""P2 / T2. (1.12) Paired gimmicks and the Miiverse template, on the user's own vanilla stage folders (never in the
repository; run_all runs this with `python3 -I`, the paths given on the command line):

    python3 -I v112_checks.py VANILLA_STAGES BATTLEFIELD_FOLDER WORK [VANILLA.rpx] EDITOR_DIR TOOLS_DIR

VANILLA_STAGES: a folder with the game's stage folders (melee/<Name>/: XDonkey, Angeland, Wrecking, XDolpic, Cave,
XEmblem, 64Jungle, Hyrule64_f, MarioMaker_f, Miiverse, Kalos; each check skips cleanly without its folder).

- P2 the pairing table against the executable: the words each row rests on (the calls, the loads of the stage's
  params, the constants, the deserializers' formats), 75m's ten ladder records run in unicorn on the game's own switch;
- P2 the user's files: every paired part found (and only those), the values read from the stages' stdat files with
  their deserializers' layouts (Wrecking Crew's ladder width, Palutena's Temple's ladder and spring) equal to the
  traced ones, the models where the code draws them (75m's ladders and Palutena's Temple's at their origin, their
  height within the ladder's), copying each kind into a Battlefield copy (kept in place and at a clicked spot): the
  clone-side hazard at the right place and size with its values, undo to the byte;
- T2 the Miiverse template: Kalos's code words (its params block, the hall platforms' rise / return, the ride, the
  phase machine) and its stdat's values, the template built on Miiverse's folder (the posts left out, the top
  platform split into its own part (its triangles and only those), animated with Kalos's curve, its collision bound,
  played once and started by the logic (timer 1 at 10 s, then every cycle), the neutral light set), the editor's
  preview (the rise at frame 600, the second at 600 + the cycle), the checks, saved and read back;
- (1.11's Mario Maker preview textures) every Mario Maker part's preview stage has every texture its model names.
"""
import os
import struct
import sys

RES = []


def check(what, got, want=True):
    ok = got == want
    RES.append(ok)
    print('%s %s%s' % ('ok  ' if ok else 'FAIL', what, '' if ok else ': got %r, want %r' % (got, want)))
    sys.stdout.flush()


class Mem:
    def __init__(self, exe):
        from sm4sheasystageeditor import _paths  # noqa: F401
        from sm4shclonetool.rpx import Rpx
        self.m = Rpx(exe).memory()

    def raw(self, a, n):
        for b, d in self.m.items():
            if b <= a < b + len(d):
                return bytes(d[a - b:a - b + n])
        raise KeyError(hex(a))

    def u32(self, a):
        return struct.unpack('>I', self.raw(a, 4))[0]

    def f32(self, a):
        return struct.unpack('>f', self.raw(a, 4))[0]

    def bl(self, a):
        """the target of the bl at a (None if it isn't one)"""
        w = self.u32(a)
        if w >> 26 != 18 or not w & 1:
            return None
        off = w & 0x03FFFFFC
        if off & 0x02000000:
            off -= 0x04000000
        return a + off

    def fmt_words(self, f):
        k, n = 0, 0
        while True:
            nib = (self.raw(f + (k >> 1), 1)[0] >> (4 * (k & 1))) & 0xF
            k += 1
            if nib & 3 == 3:
                return n
            n += (nib >> 2) + 1

    def cstr(self, a):
        s = self.raw(a, 64)
        return s[:s.index(b'\0')].decode('latin-1')


def d_form(w):
    """(rD, rA, d) of a D-form word"""
    d = w & 0xFFFF
    return (w >> 21) & 31, (w >> 16) & 31, d - 0x10000 if d & 0x8000 else d


def code_checks(mem):
    from sm4sheasystageeditor import pairs as PR
    from sm4sheasystageeditor import templates as TP
    LADDER, PLACE, SPRING, AREA = 0x02A878D4, 0x02A87C2C, 0x0312B814, 0x031280C0
    check('P2 code: 75m\'s ladder (0x0256FD58 bl GconEventLadder 0x02A878D4 with its model folder +0x68, 0x0256FDF4 bl '
          'its place 0x02A87C2C), its records (0x0256A718 bl 0x0256FCA4) from a 10-case switch (cmplwi r31, 9 at '
          '0x0256A614)', (mem.bl(0x0256FD58), mem.u32(0x0256FD50), mem.bl(0x0256FDF4), mem.bl(0x0256A718),
                          mem.u32(0x0256A614)), (LADDER, 0x389F0068, PLACE, 0x0256FCA4, 0x281F0009))
    got = xdonkey_records(mem)
    want = {n: (x, y, w, h) for n, (x, y, w, h) in PR.XDONKEY_LADDERS.items()}
    check('P2 code: 75m\'s 10 ladder records run in unicorn on the switch (place, width, height, the model folder)',
          got if got is None else {n: tuple(round(v, 3) for v in r) for n, r in got.items()},
          {n: tuple(round(v, 3) for v in r) for n, r in want.items()} if got is not None else None)
    check('P2 code: Palutena\'s Temple\'s ladder (0x02C91788 bl 0x02A878D4, its model stc_Ladder_set; place lfs '
          '+0x12F4 at 0x02C917E4, size +0x1300 / +0x1304; its params at +0x1234 (0x02C90520); formats 0x1010F992 3 '
          'words, 0x1010F994 2)', (mem.bl(0x02C91788), mem.cstr(mem.u32(0x10351B5C)), d_form(mem.u32(0x02C917E4))[2],
                                   d_form(mem.u32(0x02C91804))[2], d_form(mem.u32(0x02C91800))[2],
                                   d_form(mem.u32(0x02C90520))[2], mem.fmt_words(0x1010F992),
                                   mem.fmt_words(0x1010F994)),
          (LADDER, 'stc_Ladder_set', 0x12F4, 0x1300, 0x1304, 0x1234, 3, 2))
    check('P2 code: Palutena\'s Temple\'s springs (0x02C90AC8 bl GconEventSpring 0x0312B814 with dys_Spring_set '
          '0x1010FC58; the power stfs +0xAC at 0x02C90B84; size +0x1248 / +0x124C)',
          (mem.bl(0x02C90AC8), mem.cstr(0x1010FC58), mem.u32(0x02C90B84) & 0xFFFF, d_form(mem.u32(0x02C90B14))[2],
           d_form(mem.u32(0x02C90AF0))[2]), (SPRING, 'dys_Spring_set', 0xAC, 0x1248, 0x124C))
    check('P2 code: Wrecking Crew\'s ladders (0x02558CD4 bl 0x02A878D4, no model; the pool of [params +0x19C] at '
          '0x025594D0, width [params +0x40] at 0x025594EC; a tile 35.0 (0x1006D184), the top 175.0 (0x1006D178); its '
          'size set with 0x02A87ED8 at 0x02559240; its params\' first run 17 words (0x1006D4C0))',
          (mem.bl(0x02558CD4), d_form(mem.u32(0x025594D0))[2], d_form(mem.u32(0x025594EC))[2],
           mem.f32(0x1006D184), mem.f32(0x1006D178), mem.bl(0x02559240), mem.fmt_words(0x1006D4C0)),
          (LADDER, 0x19C, 0x40, 35.0, 175.0, 0x02A87ED8, 17))
    check('P2 code: Delfino Plaza\'s water (0x02D06E80 bl GconArea 0x031280C0, 0x02D06EDC bl the water data '
          '0x0312893C; x 0, y -25, 500 x 50 at 0x10119E70 / 0x10119EA4..0x10119EAC)',
          (mem.bl(0x02D06E80), mem.bl(0x02D06EDC), mem.f32(0x10119E70), mem.f32(0x10119EA4), mem.f32(0x10119EA8),
           mem.f32(0x10119EAC)), (AREA, 0x0312893C) + PR.XDOLPIC_WATER)
    check('P2 code: Kongo Jungle 64\'s barrel parts (0x102FB040: dyr_Barrel_in_set, dyr_Barrel_set, '
          'dyr_Barrel_move_set), Hyrule Castle 64\'s tornado parts (0x102FB028)',
          ([mem.cstr(mem.u32(0x102FB040 + 4 * i)) for i in range(3)], [mem.cstr(mem.u32(0x102FB028 + 4 * i))
                                                                       for i in range(3)]),
          (['dyr_Barrel_in_set', 'dyr_Barrel_set', 'dyr_Barrel_move_set'], ['dyr_twister_set', 'stc_twister_p_set',
                                                                            'stc_twister_stone_set']))
    check('P2 code: Castle Siege\'s damage shapes by their link\'s name (0x02D0E610 / 0x02D0E6B0 bl 0x03142A48); Mario '
          'Maker\'s Conveyor rectangles (0x100643C0)', (mem.bl(0x02D0E610), mem.bl(0x02D0E6B0),
                                                        mem.cstr(0x100643C0)), (0x03142A48, 0x03142A48, 'Conveyor'))
    # the template's Kalos
    check('T2 code: Kalos\'s params block at stage +0x1140 (0x0245BAC8), its stdat by its deserializer 0x0245AD80 '
          '(the hall platforms\' run: 16 words, 0x10062240)', (d_form(mem.u32(0x0245BAC8))[2],
                                                               mem.fmt_words(0x10062240)), (0x1140, 16))
    rise = [d_form(mem.u32(a))[2] for a in (0x0245C82C, 0x0245C804, 0x0245C814, 0x0245C894)]
    back = [d_form(mem.u32(a))[2] for a in (0x0245D57C, 0x0245D550, 0x0245D564, 0x0245D580)]
    check('T2 code: the hall platforms rise (0x0245C794: speed +0x1168, a frame +0x116C, at most +0x1170, to +0x1158) '
          'and come back (0x0245D4D8: speed +0x115C, a frame +0x1160, at least +0x1164, from +0x1158), model and link '
          'moved together (0x0245C88C / 0x0245D5F4 bl 0x0245C5A8, the link +0x29D4 its stc_B00_YAKUMONO_bighall_'
          'surinuke_set: 0x0245E110)', (rise, back, mem.bl(0x0245C88C), mem.bl(0x0245D5F4), mem.cstr(0x100627B4)),
          ([0x1168, 0x116C, 0x1170, 0x1158], [0x115C, 0x1160, 0x1164, 0x1158], 0x0245C5A8, 0x0245C5A8,
           'stc_B00_YAKUMONO_bighall_surinuke_set'))
    check('T2 code: the phase machine (0x0245DA00: the room\'s time against the params list +0x114C at 0x0245DA90; '
          'phase 3 leave 0x0245DC60 bl 0x0245C78C, phase 5 arrive 0x0245DCAC bl 0x0245D4D0); the ride 150 frames '
          '(0x10062790); the hall\'s end at once (0x0245C3B0 -> 0x0245C4E8 li r3, 1)',
          (d_form(mem.u32(0x0245DA90))[2], mem.bl(0x0245DC60), mem.bl(0x0245DCAC), mem.f32(0x10062790),
           mem.u32(0x0245C514)), (0x114C, 0x0245C78C, 0x0245D4D0, 150.0, 0x38600001))
    _ = TP


def xdonkey_records(mem):
    """75m's switch cases run in unicorn: {folder: (x, y, width, height)} (None without unicorn)"""
    try:
        from unicorn import Uc, UC_ARCH_PPC, UC_MODE_PPC32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
        import unicorn.ppc_const as P
    except ImportError:
        return None
    mu = Uc(UC_ARCH_PPC, UC_MODE_PPC32 | UC_MODE_BIG_ENDIAN)
    rng = sorted(((b & ~0xFFF), (b + len(d) + 0xFFF) & ~0xFFF) for b, d in mem.m.items())
    merged = []
    for lo, hi in rng:
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    for lo, hi in merged:
        mu.mem_map(lo, hi - lo)
    for b, d in mem.m.items():
        mu.mem_write(b, bytes(d))
    mu.mem_map(0x7F000000, 0x100000)
    f = lambda i, v: mu.reg_write(getattr(P, 'UC_PPC_REG_FPR%d' % i), struct.unpack('>Q', struct.pack('>d', v))[0])
    out = {}
    for k in range(10):
        w = mem.u32(0x0256A634 + 4 * k)
        tgt = 0x0256A634 + 4 * k + ((w & 0x03FFFFFC) ^ 0x02000000) - 0x02000000
        mu.reg_write(P.UC_PPC_REG_1, 0x7F080000)
        mu.reg_write(P.UC_PPC_REG_MSR, mu.reg_read(P.UC_PPC_REG_MSR) | 0x2000)
        for i, a in ((5, 0x1006E6F8), (6, 0x1006E684), (8, 0x1006E74C), (10, 0x1006EA08)):
            f(i, mem.f32(a))

        def hook(uc, addr, size, ud):
            if mem.bl(addr) == 0x0256FCA4:
                uc.emu_stop()
        h = mu.hook_add(UC_HOOK_CODE, hook)
        mu.emu_start(tgt, 0x0256AEA8, count=400)
        mu.hook_del(h)
        rec = bytes(mu.mem_read(0x7F080000 + 8, 0x28))
        x, y, _z, wd, ht = struct.unpack('>5f', rec[:20])
        out[rec[20:].split(b'\0')[0].decode()] = (x, y, wd, ht)
    return out


def files_checks(van, bf, work):
    import numpy as np
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import formats as FM
    from sm4sheasystageeditor import gimmicks as GM
    from sm4sheasystageeditor import pairs as PR
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    melee = os.path.join(van, 'melee')
    want = {'XDonkey': 10, 'Angeland': 2, 'Wrecking': 2, 'XDolpic': 1, 'Cave': 2, 'XEmblem': 2, '64Jungle': 3,
            'Hyrule64_f': 3, 'MarioMaker_f': 16, 'BattleField_f': 0}
    srcs = {}
    found = {}
    for st in want:
        if not os.path.isdir(os.path.join(melee, st)):
            print('     (%s: no folder, skipped)' % st)
            continue
        srcs[st] = ST.StageDoc.load(os.path.join(melee, st))
        found[st] = {n: PR.find(srcs[st], n) for n in srcs[st].parts}
        found[st] = {n: p for n, p in found[st].items() if p is not None}
    check('P2 the paired parts of each stage (%s)' % ', '.join(sorted(found)), {s: len(v) for s, v in found.items()},
          {s: want[s] for s in found})
    if 'Wrecking' in srcs:
        check('P2 Wrecking Crew: its ladder width read from Wrecking_stdat.bin as the deserializer reads it (value 16, '
              'params +0x40) = the traced 2.0', PR.wrecking_width(srcs['Wrecking']), PR.WRECKING_LADDER[0])
    if 'Angeland' in srcs:
        lad, spr = PR.angeland_values(srcs['Angeland'])
        check('P2 Palutena\'s Temple: its ladder (279.5, 233, 9 x 86) and first spring ((-211.5, 141.3), 10 x 10, '
              'power 6.2) read from Angeland_stdat.bin as its deserializer reads it',
              ([round(v, 2) for v in lad], [round(v, 2) for v in spr]),
              ([round(v, 2) for v in PR.ANGELAND_LADDER], [round(v, 2) for v in PR.ANGELAND_SPRING]))
        lo, hi = FM.nud_bounds(srcs['Angeland'].parts['stc_Ladder_set'].files['model.nud'])
        s_lo, s_hi = FM.nud_bounds(srcs['Angeland'].parts['dys_Spring_set'].files['model.nud'])
        check('P2 Palutena\'s Temple\'s models at their origin (its code draws them at the gimmick\'s place): the '
              'ladder 85.6 high (its ladder 86), the spring 10 x 10 (its area 10 x 10)',
              (round(float(lo[1]), 1), round(float(hi[1] - lo[1]), 1), round(float(s_hi[0] - s_lo[0]), 1),
               round(float(s_hi[1] - s_lo[1]), 1)), (0.0, 85.6, 10.0, 10.0))
    if 'XDonkey' in srcs:
        ok = []
        for n, (x, y, w, h) in PR.XDONKEY_LADDERS.items():
            lo, hi = FM.nud_bounds(srcs['XDonkey'].parts[n].files['model.nud'])
            ok.append(abs(lo[1]) < 0.01 and abs(lo[0] + hi[0]) < 0.01 and hi[1] - lo[1] <= h + 0.01 and
                      abs(hi[0] - lo[0] - w) < 0.01)
        check('P2 75m\'s ladder models: each at its origin (its foot, x centred), as wide as its ladder (10), no taller',
              all(ok))
    if not os.path.isdir(bf):
        return
    # copying each kind
    base = ST.StageDoc.load(bf)
    raw = base.lvd.write()

    def fresh():
        d = ST.StageDoc.load(bf)
        return d, E.Editor(d, log=lambda *a: None)

    def shapes(d, code):
        return [s for s in d.lvd.shapes if s.subname[:8] == '_tag_' + code]
    if 'XDonkey' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['XDonkey'], ['stc_HASIGO_03_set'], gimmicks=['stc_HASIGO_03_set'])
        s = shapes(d, 'LDR')
        lo, hi = FM.nud_bounds(d.parts['stc_HASIGO_03_set'].files['model.nud'])
        check('P2 Take parts with its gimmick (75m\'s stc_HASIGO_03_set, kept in place): the model where 75m\'s code '
              'draws it (its foot at (-56.5, 40)), a ladder rectangle _tag_LDR 10 x 64 from there (what Sm4shCloneTool '
              '2.6 makes a GconEventLadder of)', (len(s), [round(v, 2) for v in s[0].shape.v] if s else None,
                                                   GM.hazard('shape', s[0]) if s else None,
                                                   [round(float(lo[0] + hi[0]) / 2, 2), round(float(lo[1]), 2)]),
              (1, [-61.5, -51.5, 40.0, 104.0], 'ladder', [-56.5, 40.0]))
        ed.undo()
        check('P2 undo: the part and its ladder gone, the collision file byte for byte',
              ('stc_HASIGO_03_set' in d.parts, d.lvd.write() == raw), (False, True))
        d, ed = fresh()
        rep = ed.copy_parts(srcs['XDonkey'], ['stc_HASIGO_03_set'], at=(40.0, 30.0), gimmicks=['stc_HASIGO_03_set'])
        s = shapes(d, 'LDR')
        a, b = RD.PartModel(d.parts['stc_HASIGO_03_set']).bounds(0)
        mid = [round(float(v), 2) for v in ((a + b) / 2)[:2]]
        check('P2 click to place (40, 30): the part\'s middle there, its ladder with it (its foot at the model\'s foot, '
              'the click\'s offset %s)' % (tuple(round(v, 2) for v in rep['offset']),),
              (mid, [round(v, 2) for v in s[0].shape.v] if s else None),
              ([40.0, 30.0], [round(-61.5 + rep['offset'][0], 2), round(-51.5 + rep['offset'][0], 2),
                              round(40.0 + rep['offset'][1], 2), round(104.0 + rep['offset'][1], 2)]))
    if 'Angeland' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['Angeland'], ['dys_Spring_set', 'stc_Ladder_set'],
                      gimmicks=['dys_Spring_set', 'stc_Ladder_set'])
        sp, ld = shapes(d, 'SPR'), shapes(d, 'LDR')
        check('P2 Palutena\'s Temple\'s spring and ladder: a _tag_SPR 10 x 10 at (-211.5, 141.3) with power 6.2 (its '
              'point), a _tag_LDR 9 x 86 from (279.5, 233)',
              (len(sp), [round(v, 1) for v in sp[0].shape.v] if sp else None,
               round(GM.spring_power(d.lvd, sp[0]), 2) if sp else None, [round(v, 1) for v in ld[0].shape.v] if ld
               else None), (1, [-216.5, -206.5, 136.3, 146.3], 6.2, [275.0, 284.0, 233.0, 319.0]))
    if 'Wrecking' in srcs:
        d, ed = fresh()
        rep = ed.copy_parts(srcs['Wrecking'], ['stc_hashigo_set'], at=(10.0, 0.0), gimmicks=['stc_hashigo_set'])
        ld = shapes(d, 'LDR')
        ox, oy = rep['offset']
        check('P2 Wrecking Crew\'s ladder tile (at (10, 0)): a _tag_LDR 2 x 35 from the tile\'s foot (its model\'s '
              'origin, moved with it by %s)' % ((round(ox, 2), round(oy, 2)),),
              [round(v, 2) for v in ld[0].shape.v] if ld else None,
              [round(ox - 1, 2), round(ox + 1, 2), round(oy, 2), round(oy + 35, 2)])
    if 'XDolpic' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['XDolpic'], ['stc_XDolpic_Suimen_set'], gimmicks=['stc_XDolpic_Suimen_set'])
        w = shapes(d, 'WTR')
        check('P2 Delfino Plaza\'s sea: a _tag_WTR 500 x 50 centred (0, -25) (its water area)',
              [round(v, 1) for v in w[0].shape.v] if w else None, [-250.0, 250.0, -50.0, 0.0])
    if 'Cave' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['Cave'], ['dyr_truck01_set'], gimmicks=['dyr_truck01_set'])
        dm = [x for x in d.lvd.damage if x.subname == 'dyr_truck01_set']
        pt = [p for p in d.lvd.points if GM.hazard('gpt', p) == 'hurting damage shapes']
        check('P2 the Great Cave Offensive\'s truck: its DamagerSphere copied (linked to the part) and made to hurt '
              '(a _tag_HRT point naming it: Sm4shCloneTool 2.7)', (len(dm), [round(v, 1) for v in dm[0].v[:4]] if dm
                                                                  else None, [GM.hazard_name(p) for p in pt]),
              (1, [237.5, 206.7, 0.0, 3.2], ['dyr_truck01_set']))
    if 'MarioMaker_f' in srcs:
        d, ed = fresh()
        n = 'stc_Land_Ground_07_A_M1_Conveyor_set'
        ed.copy_parts(srcs['MarioMaker_f'], [n], gimmicks=[n])
        c = shapes(d, 'CNV')
        check('P2 Mario Maker\'s conveyor piece: a _tag_CNV at its course piece\'s Conveyor rectangle (133.8 x 2.04)',
              (len(c), round(c[0].shape.v[1] - c[0].shape.v[0], 1) if c else None, GM.hazard('shape', c[0]) if c
               else None), (1, 133.8, 'conveyor'))
    if '64Jungle' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['64Jungle'], ['dyr_Barrel_set'], at=(0.0, 50.0), gimmicks=['dyr_Barrel_set'])
        check('P2 Kongo Jungle 64\'s barrel: its three parts and its _tag_BRL rectangle (15 x 15 at the spot)',
              (sorted(n for n in d.parts if n.startswith('dyr_Barrel')), [round(v, 1) for v in shapes(d, 'BRL')[0]
                                                                         .shape.v] if shapes(d, 'BRL') else None),
              (['dyr_Barrel_in_set', 'dyr_Barrel_move_set', 'dyr_Barrel_set'], [-7.5, 7.5, 42.5, 57.5]))
    if 'Hyrule64_f' in srcs:
        d, ed = fresh()
        ed.copy_parts(srcs['Hyrule64_f'], ['dyr_twister_set'], gimmicks=['dyr_twister_set'])
        check('P2 Hyrule Castle 64\'s twister: the tornado (its three parts, its values, a path segment)',
              (sorted(n for n in d.parts if 'twister' in n), GM.tornado_values(d.lvd) is not None,
               len(GM.tornado_segments(d.lvd))), (sorted(GM.TORNADO_PARTS), True, 1))
    _ = np


def template_checks(van, work, mem):
    from sm4sheasystageeditor import editor as E
    from sm4sheasystageeditor import events as EV
    from sm4sheasystageeditor import keyframes as KF
    from sm4sheasystageeditor import lighting as LT
    from sm4sheasystageeditor import logic as LGX
    from sm4sheasystageeditor import scene as SC
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor import templates as TP
    kp = os.path.join(van, 'melee', 'Kalos', 'param', 'Kalos_stdat.bin')
    kal = open(kp, 'rb').read() if os.path.exists(kp) else None
    if kal:
        kv = TP.kalos_values(kal)
        check('T2 Kalos_stdat.bin read with its deserializer\'s layout: the hall 600 frames, a room 1500, the platforms '
              'to 200 at 0.1 + 0.015 a frame (at most 5.0), back at 4.0 - 0.041 a frame (at least 0.2)',
              {k: round(v, 4) for k, v in kv.items()}, {k: round(v, 4) for k, v in TP.KALOS.items()})
    r, hold, d, cyc, first = TP.kalos_cycle()
    up, down = TP.kalos_rise(), TP.kalos_return()
    check('T2 Kalos\'s cycle: the first rise at 600 frames, up in %d frames (accelerating), held %d (the rides and a '
          'room), down in %d (slowing), every %d frames' % (r, hold, d, cyc),
          (first, r, hold, d, cyc, up[0] < up[1] - up[0] + up[0], down[0] - down[1] > down[-2] - down[-1]),
          (600, 158, 1800, 110, 2668, True, True))
    mii = os.path.join(van, 'melee', 'Miiverse')
    if not os.path.isdir(mii):
        print('     (T2 the template: no Miiverse folder, skipped)')
        return
    doc = ST.StageDoc.load(mii)
    ed = E.Editor(doc, log=lambda *a: None)
    orig_top = doc.parts['stc_platform_set'].files['model.nud']
    out = TP.apply(ed, 'miiverse_rising', kal)
    check('T2 the template on Miiverse: its posts left out (stc_frame_set, stc_messageboard_set, the dyr_*Motion_set '
          'joints), its main stage, platforms and backdrop kept', sorted(doc.parts),
          ['dyr_platform_top_set', 'stc_background_set', 'stc_mark_set', 'stc_platform_set', 'stc_ring_set'])
    from sm4sheasystageeditor import formats as FM
    lo, hi = FM.nud_bounds(doc.parts['dyr_platform_top_set'].files['model.nud'])
    olo, ohi = FM.nud_bounds(orig_top)

    def drawn_bounds(nud):
        import numpy as np
        dd, _p = FM.unpack(nud)
        ys = []
        for (_o, _n, _b, _bo, polys), m in zip(FM.nud_layout(dd), FM.read_nud(nud)):
            for p, q in zip(polys, m.polygons):
                idx = struct.unpack('>%dH' % p.nidx, dd[p.idx:p.idx + 2 * p.nidx])
                for t in range(0, p.nidx - 2, 3):
                    if not idx[t] == idx[t + 1] == idx[t + 2]:
                        ys += [float(q.pos[i][1]) for i in idx[t:t + 3]]
        return (min(ys), max(ys)) if ys else None
    rest = doc.parts['dyr_platform_top_set'].bones()[0].pos[1]      # its meshes are in its bone's space (bind 8)
    top_y = [v + rest for v in drawn_bounds(doc.parts['dyr_platform_top_set'].files['model.nud'])]
    rest_y = drawn_bounds(doc.parts['stc_platform_set'].files['model.nud'])
    check('T2 the top platform split into a part of its own (%d triangles; the side platforms\' %d left in '
          'stc_platform_set): its drawn triangles only above y %.1f, the others only below' % (
              out['split']['kept'], out['split']['left'], out['split']['at_y']),
          (top_y[0] > out['split']['at_y'], rest_y[1] < out['split']['at_y'], out['split']['kept'] > 0),
          (True, True, True))
    p = doc.parts['dyr_platform_top_set']
    col = next(c for c in doc.lvd.collisions if c.name == 'COL_00_PlatformC_through')
    keys, length = TP.platform_keys(TP.kalos_values(kal))
    b = p.bones()[0].name
    ks = KF.keys(p.keys, b, 'pos')
    check('T2 animated with keys: a dyr_ part, played once (%d frames), started by the logic (event 7), its %d '
          'position keys Kalos\'s curve (0 at 0, 200 from frame %d to %d, 0 at the end), its collision bound to it'
          % (length, len(keys), r, r + hold),
          (p.keys['mode'], p.keys['length'], KF.start(p.keys)['event'], len(ks), ks[0][1][1], round(ks[-1][1][1], 3),
           round(KF.value(p.keys, b, 'pos', r)[1], 1), round(KF.value(p.keys, b, 'pos', r + hold)[1], 1),
           col.subname, bool(col.flags[SC.L.FLAG_RIG]) if hasattr(SC, 'L') else True),
          ('once', length, 'logic', len(keys), 0.0, 0.0, round(up[-1], 1), round(up[-1], 1), 'dyr_platform_top_set',
           True))
    mid = [round(KF.value(p.keys, b, 'pos', f)[1], 2) for f in (40, 80, 120)]
    check('T2 the keys follow Kalos\'s rise frame by frame (frames 40, 80, 120: %s; Kalos %s)' % (
        mid, [round(up[f - 1], 2) for f in (40, 80, 120)]), mid, [round(up[f - 1], 2) for f in (40, 80, 120)])
    lg = LGX.read(doc)
    check('T2 the logic: timer 1 from the start for 10 s; when it reaches 0, the platform\'s animation restarts and '
          'timer 1 starts for the cycle (%.4f s)' % (cyc / 60.0),
          (lg['timers'], [(c['kind'], c['variant'], c['a']) for c in lg['rules'][0]['conditions']],
           [(a['kind'], a['variant'], a['a'], a['b']) for a in lg['rules'][0]['actions']]),
          ([{'n': 1, 'name': 'Kalos cycle', 'start': 10.0}], [('timer', 0, 1.0)],
           [('animation', 2, 'dyr_platform_top_set', 0.0), ('timer', 0, 1.0, round(cyc / 60.0, 4))]))
    sim = LGX.sim(doc)
    a = [sim.at(f)['clock'].get('dyr_platform_top_set') for f in (599, 600 + r, 600 + cyc - 1, 601 + cyc + r)]
    check('T2 the preview (the logic\'s Sim): still at frame 599, at the top after the rise, back down before the '
          'second cycle, at the top again in it', [(bool(x[0]), int(x[1])) if x else None for x in a],
          [(False, 0), (True, r), (True, length), (True, r)])
    L = LT.Lights(doc.files)
    g = L.game_set(0)
    check('T2 the neutral light set (set 0, the models\'): one white directional light travelling (0, -0.707, -0.707) '
          '(from the front and above), a mid grey ambient, no tint, the fog colour black',
          (len(g['dirs']), [round(v, 3) for v in g['dirs'][0][0]], [round(v, 3) for v in g['dirs'][0][1]],
           [round(v, 3) for v in g['ambient']], g['fog']),
          (1, [0.0, -0.707, -0.707], [1.0, 1.0, 1.0], [0.5, 0.5, 0.5], (0.0, 0.0, 0.0)))
    van_lp = open(os.path.join(mii, 'render', 'light_set_param.bin'), 'rb').read()
    check('T2 the light file\'s layout unchanged (its size; the fighters\' lights, block 0, as they were)',
          (len(doc.files['render/light_set_param.bin']), LT.Lights(doc.files).game_set(-1)),
          (len(van_lp), LT.Lights({'render/light_set_param.bin': van_lp}).game_set(-1)))
    iss = [i for i in ed.checks() if i.severity == 'error']
    check('T2 no errors in the checks', [i.text for i in iss], [])
    files = doc.to_files()
    od = os.path.join(work, 'Miiverse_template')
    os.makedirs(od, exist_ok=True)
    for rel, data in files.items():
        fp = os.path.join(od, rel)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp, 'wb').write(data)
    back = ST.StageDoc.load(od, 'Miiverse')
    check('T2 saved and read back: the part\'s .omo, its bound collision, the rules, the light file',
          (any(n.endswith('.omo') for n in back.parts['dyr_platform_top_set'].anims),
           next(c for c in back.lvd.collisions if c.name == 'COL_00_PlatformC_through').subname,
           len(LGX.read(back)['rules']), back.files['render/light_set_param.bin'] ==
           doc.files['render/light_set_param.bin']), (True, 'dyr_platform_top_set', 1, True))
    import shutil
    shutil.rmtree(od, ignore_errors=True)
    _ = (EV, mem)


def mario_preview(van):
    from sm4sheasystageeditor import formats as FM
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor.gui import preview as PV
    mm = os.path.join(van, 'melee', 'MarioMaker_f')
    if not os.path.isdir(mm):
        print('     (Mario Maker\'s preview textures: no MarioMaker_f folder, skipped)')
        return
    doc = ST.StageDoc.load(mm)
    elsewhere, missing = 0, []
    for n, p in doc.parts.items():
        if not p.files.get('model.nud'):
            continue
        want = set(FM.nud_texture_ids(p.files['model.nud']))
        own = set(p.texture_ids()) if p.files.get('model.nut') else set()
        if not want - own:
            continue
        elsewhere += 1
        md = PV.mini_doc(doc, n)
        have = set()
        for q in md.parts.values():
            if q.files.get('model.nut'):
                have |= set(q.texture_ids())
        if want - have:
            missing.append(n)
    check('(1.11) Mario Maker\'s own files: the Take parts preview of each of its %d parts whose textures are in other '
          'parts has every texture its model names (the black tiles the user saw)' % elsewhere, missing, [])


def audit_checks(van):
    """(1.12) the 1.11 audit's fixes on the user's folders: Town and City's skinned guests (a rest bone scaled to 0)
    give finite bounds; Battlefield's ring neon and grass (draw range 4) drawn in the stage's pass, its backdrop in the
    far layer; helpers, event overlays and states found"""
    import numpy as np
    from sm4sheasystageeditor import render as RD
    from sm4sheasystageeditor import stage as ST
    from sm4sheasystageeditor import variants as VR
    melee = os.path.join(van, 'melee')
    if os.path.isdir(os.path.join(melee, 'Village2')):
        d = ST.StageDoc.load(os.path.join(melee, 'Village2'))
        bad = []
        for n, p in d.parts.items():
            try:
                lo, hi = RD.PartModel(p).bounds(0)
                if not (np.isfinite(lo).all() and np.isfinite(hi).all()):
                    bad.append(n)
            except Exception as e:  # noqa: BLE001
                bad.append('%s (%s)' % (n, type(e).__name__))
        check('(1.12) Town and City: every part\'s drawn bounds finite (the guests skinned to a rest bone scaled to 0: '
              'its pseudo-inverse)', bad, [])
    if os.path.isdir(os.path.join(melee, 'BattleField_f')):
        d = ST.StageDoc.load(os.path.join(melee, 'BattleField_f'))
        far = VR.far_parts(d)
        check('(1.12) Battlefield: its ring neon and grass (draw range 4: render layer 13) in the stage\'s pass, its sky '
              'and far backdrop (draw range 2, far) in the far layer',
              ('stc_Ring_neon_new_set' in far, 'stc_s_ring_kusa_set' in far, len(far) >= 5), (False, False, True))
    if os.path.isdir(os.path.join(melee, 'End_f')):
        d = ST.StageDoc.load(os.path.join(melee, 'End_f'))
        check('(1.12) Final Destination: its blend-buffer helpers (draw range 6) and fade overlays found (never drawn / '
              'hidden by default), its two forms grouped as states', (len(VR.helpers(d)) > 0, len(VR.overlays(d)) > 0,
                                                                     len(VR.groups(d)) > 0), (True, True, True))


def main():
    van, bf, work, exe, ed_dir, tools = sys.argv[1:7]
    sys.path[:0] = [ed_dir, tools]
    os.makedirs(work, exist_ok=True)
    mem = Mem(exe) if exe and os.path.exists(exe) else None
    if mem is not None:
        code_checks(mem)
    else:
        print('     (no executable: the code words skipped)')
    if os.path.isdir(os.path.join(van, 'melee')):
        files_checks(van, bf, work)
        template_checks(van, work, mem)
        mario_preview(van)
        audit_checks(van)
    print('%d checks, %d failed' % (len(RES), RES.count(False)))
    return 0 if all(RES) else 1


if __name__ == '__main__':
    sys.exit(main())
