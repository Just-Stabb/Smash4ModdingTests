"""(2.12) A stage clone's forms on a schedule: the lvd record (camera range, blast zone, collisions) switched on the
frames Sm4shEasyStageEditor 1.16's bake gives, with the game's own calls, so a clone of a transforming stage (Castle
Siege, Mushroom Kingdom U, Pokemon Stadium 2 ...) changes its play area with its baked parts.

What the game does (v288, read in its code and run in the editor's emulator):
- A stage clone runs the generic stage (StageBaseCafe, constructor 0x02D1A660, update 0x02D1CF9C). Its set-up loads
  every `*NN.lvd` of the folder as a record (stage +0x1D0) and leaves **every record's collisions on** (on a clone of
  Castle Siege: the three rooms' 11 grounds at once) with record 0's camera range and blast zone.
- The transforming stages' classes switch a form through their base class: 0x0314AF98(stage, n) the blast zone
  (+0xE8..+0xF4) and the camera range (+0xF8..+0x104) from record n, 0x0314BC84(stage, n) only record n's collisions on
  (0x0314B9D4(stage, 1 << n) through the ground manager [0x102F7DB4]), 0x0314B054(stage, n) the area index (+0x10D0).
  Castle Siege's swap 0x02D0B980 calls the three in that order; they are StageBase's, so they work on the generic
  stage as well (checked in the emulator on a clone's folder: record n's camera, blast zone and grounds alone).
- Those calls only change the stage's own fields. The camera manager ([0x10352470], vtable 0x1011E1C8) keeps its own
  copies of the camera range and the blast zone, and the out-of-bounds checks read its getter (+0x10C); every vanilla
  swap then calls 0x03141FCC(stage) (Castle Siege 0x02D0BA7C, Mushroom Kingdom U 0x02CB39E4, the generic set-up
  0x02D1C7EC ...), which hands the stage's camera range (scaled, +0x128) and blast zone to the camera manager (its
  +0xAC, +0xCC, +0xBC, +0xEC, +0x104). The part calls it after the three as well (without it the camera manager
  would keep record 0's camera range and blast zone: seen in the emulator).

The part (only in a registry with a stage whose stage file has a schedule: `size_for`):
- hook U 0x02D1CFD4 (the generic update's `fmr f31, f1` at its prologue's end: r3 the stage, f1 the frame rate, the
  caller's LR saved, r29 the frame pointer): `bl fm_tick`, which does `fmr f31, f1` last. For a stage kind with a schedule, its clock (a float) advances by the frame rate (the models'
  animations advance the same way, in the base update the same function calls: the baked parts and the schedule stay
  together), wraps at the cycle's length, and when the scheduled record differs from the live one the three calls
  switch to it and 0x03141FCC pushes its boxes to the camera manager (at the first frame too: record 0 alone, the
  clone's other records' collisions off). r3, f1 and the
  non-volatile registers are kept.
- hook C 0x02D1A6B8 (the generic constructor's `li r12, 0`, r31 the stage): `bl fm_reset`: every row's clock back to 0
  and its live record to -1 (a new match), then r12 = 0 as the game's word.

Table: rows (stage kind, the cycle's frames (float), first entry, count; -1 ends; both forms' kinds), entries (frame
(float), record), the state (clock, live record) per row. The stage file: general points `_tag_FRS0000` (x the cycle's
frames, y the count) and `_tag_FRSnnnn` (x the frame, y the record), in its collision file (`attach` reads them).
"""
import struct

from . import _paths  # noqa: F401
from ppcasm import Asm  # noqa: E402

SIZE = 0x1000
SITE_U, WORD_U = 0x02D1CFD4, 0xFFE00890          # fmr f31, f1 (StageBaseCafe's update, its prologue's end)
SITE_C, WORD_C = 0x02D1A6B8, 0x39800000          # li r12, 0 (StageBaseCafe's constructor)
SITES = ((SITE_U, WORD_U), (SITE_C, WORD_C))
CAMERA_BLAST, COLLISIONS, AREA = 0x0314AF98, 0x0314BC84, 0x0314B054
PUSH = 0x03141FCC                                # the stage's camera range and blast zone to the camera manager
FIRST_KIND = 0x80
TAG = 'FRS'
MAX_ENTRIES = 256


class FormsError(Exception):
    pass


def f2w(v):
    return struct.unpack('>I', struct.pack('>f', float(v)))[0]


def schedule_of_lvd(raw):
    """{'cycle': frames, 'entries': [(frame, record)]} of an lvd file's schedule points, or None"""
    import lvd as L
    lv = L.LVD()
    lv.read(raw)
    pts = {}
    for e in getattr(lv, 'points', []) or []:
        sub = e.subname or ''
        if sub.startswith('_tag_' + TAG) and len(sub) >= 12 and sub[8:12].isdigit():
            pts[int(sub[8:12])] = e
    head = pts.get(0)
    if head is None:
        return None
    cycle = int(round(float(head.x)))
    n = int(round(float(head.y)))
    ents = []
    for k in range(1, n + 1):
        e = pts.get(k)
        if e is None:
            raise FormsError('schedule entry %d of %d is missing' % (k, n))
        ents.append((int(round(float(e.x))), int(round(float(e.y)))))
    if cycle < 2 or not ents:
        return None
    if len(ents) > MAX_ENTRIES:
        raise FormsError('%d schedule entries: at most %d' % (len(ents), MAX_ENTRIES))
    if any(not 0 <= f < cycle for f, _r in ents) or any(not 0 <= r < 64 for _f, r in ents):
        raise FormsError('a schedule entry outside the cycle (0 - %d) or a record outside 0 - 63' % (cycle - 1))
    ents.sort()
    if ents[0][0] != 0:
        ents.insert(0, (0, 0))
    return {'cycle': cycle, 'entries': ents}


def points(cycle, entries):
    """the schedule's general points (vendor lvd.GeneralPoint), as Sm4shEasyStageEditor 1.16 writes them"""
    import lvd as L
    out = []
    for n, (x, y) in enumerate([(cycle, len(entries))] + list(entries)):
        p = L.GeneralPoint('', '', L.MAGIC_1)
        sub = '_tag_%s%04d' % (TAG, n)
        p.name, p.subname = 'GeneralPoint3D_%s' % sub, sub
        v = 0
        for ch in TAG:
            v = v << 5 | (ord(ch) - 64)
        p.id, p.type = (v << 14) + n, 4
        p.x, p.y, p.z, p.pad = float(x), float(y), 0.0, bytes(16)
        p.start = [float(x), float(y), 0.0]
        out.append(p)
    return out


def attach(reg, pkg_data, log=print):
    """each stage record of the registry gets its stage file's schedule ('forms'; none: the key is left out, so a project
    without one builds as 2.11 did), from the package's stage/melee|end/<name>/ lvd files (param/ first)"""
    import os
    for s in (reg or {}).get('stages', []):
        s.pop('forms', None)
        for form in ('melee', 'end'):
            top = os.path.join(pkg_data, 'stage', form, s['name'])
            if not os.path.isdir(top):
                continue
            files = []
            for root, ds, fs in os.walk(top):
                ds.sort()
                files += [os.path.join(root, f) for f in sorted(fs) if f.lower().endswith('.lvd')]
            files.sort(key=lambda p: (os.path.basename(os.path.dirname(p)) != 'param', p))
            for path in files:
                try:
                    sc = schedule_of_lvd(open(path, 'rb').read())
                except FormsError as e:
                    raise FormsError('%s: %s' % (s['name'], e))
                except Exception:   # noqa: BLE001
                    continue
                if sc:
                    s['forms'] = sc
                    log('stage %s: a form schedule (%d frames, %d switches: records %s)' % (
                        s['name'], sc['cycle'], len(sc['entries']), ', '.join(str(r) for _f, r in sc['entries'])))
                    break
            if s.get('forms'):
                break
    return reg


def size_for(reg):
    return SIZE if any(s.get('forms') for s in (reg or {}).get('stages', [])) else 0


def one(addr, text):
    a = Asm(addr)
    a.asm(text)
    return a.words()[0]


def check(read):
    for a, w in SITES:
        if read(a) != w:
            raise AssertionError('stage forms: 0x%08X is 0x%08X, expected 0x%08X' % (a, read(a), w))


def rows(stages):
    out = []
    for i, s in enumerate(stages):
        sc = s.get('forms')
        if not sc:
            continue
        kind = s.get('kind', FIRST_KIND + 2 * i)
        out.append((kind, sc))
        out.append((kind + 1, sc))
    return out


SOURCE = '''
fm_reset:                               # bl from 0x02D1A6B8 (the generic constructor): every row's clock 0, live -1
        lis r11, fm_rows@ha
        addi r11, r11, fm_rows@l
fr_l:   lwz r12, 0(r11)
        cmpwi r12, -1
        beq fr_out
        li r12, 0
        stw r12, 16(r11)
        li r12, -1
        stw r12, 20(r11)
        addi r11, r11, 24
        b fr_l
fr_out: li r12, 0
        blr

fm_tick:                                # bl from 0x02D1CFD4 (the generic update's fmr f31, f1): r3 the stage, f1 the rate
        stwu r1, -0x50(r1)
        mflr r12
        stw r12, 0x54(r1)
        stw r0, 0x08(r1)
        stw r3, 0x0C(r1)
        stfd f1, 0x18(r1)
        stmw r27, 0x30(r1)
        mr r31, r3
        lwz r12, 0(r31)                 # the stage's kind
        lis r30, fm_rows@ha
        addi r30, r30, fm_rows@l
ft_row: lwz r0, 0(r30)
        cmpwi r0, -1
        beq ft_out
        cmpw r0, r12
        beq ft_go
        addi r30, r30, 24
        b ft_row
ft_go:  lfs f0, 16(r30)                 # the clock: its record now (before advancing: the frame shown)
        lfs f2, 4(r30)                  # the cycle
        lwz r29, 8(r30)                 # the first entry (index)
        lwz r28, 12(r30)                # the entries
        lis r27, fm_ents@ha
        addi r27, r27, fm_ents@l
        slwi r29, r29, 3
        add r27, r27, r29               # r27 -> the row's first entry
        li r29, 0                       # the record of the last entry at or before the clock
        mtctr r28
ft_ent: lfs f3, 0(r27)
        fcmpu cr0, f3, f0
        bgt ft_done
        lwz r29, 4(r27)
        addi r27, r27, 8
        bdnz ft_ent
ft_done:
        lwz r0, 20(r30)
        cmpw r0, r29
        beq ft_adv
        stw r29, 20(r30)
        mr r3, r31
        mr r4, r29
        bl 0x%(cb)08X
        mr r3, r31
        mr r4, r29
        bl 0x%(col)08X
        mr r3, r31
        mr r4, r29
        bl 0x%(area)08X
        mr r3, r31
        bl 0x%(push)08X                 # the new boxes to the camera manager, as the vanilla swaps do
ft_adv: lfd f1, 0x18(r1)
        lfs f0, 16(r30)
        fadds f0, f0, f1
        lfs f2, 4(r30)
        fcmpu cr0, f0, f2
        blt ft_st
        fsubs f0, f0, f2
ft_st:  stfs f0, 16(r30)
ft_out: lmw r27, 0x30(r1)
        lfd f1, 0x18(r1)
        lwz r3, 0x0C(r1)
        lwz r0, 0x08(r1)
        lwz r12, 0x54(r1)
        mtlr r12
        addi r1, r1, 0x50
        fmr f31, f1                     # the game's word
        blr
'''


def data(table):
    """rows (kind, cycle float, first entry, count, clock float, live record: 24 bytes; -1 ends) and entries (frame
    float, record)"""
    rws, ents = [], []
    for kind, sc in table:
        rws += [kind, f2w(sc['cycle']), len(ents) // 2, len(sc['entries']), 0, 0xFFFFFFFF]
        for f, r in sc['entries']:
            ents += [f2w(f), r]
    rws += [0xFFFFFFFF] * 6
    return rws, ents


def assemble(table, cave):
    rws, ents = data(table)
    a = Asm(cave)
    src = SOURCE % {'cb': CAMERA_BLAST, 'col': COLLISIONS, 'area': AREA, 'push': PUSH}
    src += '\n    fm_rows:\n' + '\n'.join('        .word 0x%X' % (w & 0xFFFFFFFF) for w in rws)
    src += '\n    fm_ents:\n' + '\n'.join('        .word 0x%X' % (w & 0xFFFFFFFF) for w in ents)
    a.asm(src)
    return a


def build(read, stages, cave, limit):
    """({address: word}, info) for the registry's stage clones with a schedule (none: nothing)"""
    table = rows(stages or [])
    if not table:
        return {}, {'labels': {}}
    check(read)
    a = assemble(table, cave)
    cw = a.words()
    assert cave + 4 * len(cw) <= limit, 'stage forms part full (%d bytes)' % (4 * len(cw))
    words = {cave + 4 * i: w for i, w in enumerate(cw)}
    L = a.labels
    words[SITE_U] = one(SITE_U, 'bl 0x%08X' % L['fm_tick'])
    words[SITE_C] = one(SITE_C, 'bl 0x%08X' % L['fm_reset'])
    return words, {'labels': dict(L), 'stages': [(k, sc['cycle'], len(sc['entries'])) for k, sc in table]}
