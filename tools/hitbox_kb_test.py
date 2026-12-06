#!/usr/bin/env python3
"""Unicorn test of tools/hitbox_kb_cave.py (knockback limits: Hitbox_KB_Limit, the Extra commands' KBMin / KBMax):

  python3 tools/hitbox_kb_test.py PATCHED.rpx BASE.rpx

BASE: the executable it is built on (GigaMac v7's 1adb66a1, or any of the ui12 chain); PATCHED: BASE + the cave
(rpx_patch.py with hitbox_kb_cave.py --rpx BASE). The patched file must hold exactly the words the builder gives (and
nothing else of the text changed around the hooks). Then, with the game's own code around every hook:
- the command tables (the game's CRC search, both script loaders, the handler fetch): the three new commands get their
  indices and sizes; every command of the earlier executable keeps its index, size and handler (each CRC in
  param_labels.json), so an old script (the 47-parameter Extra_Special_Hitbox included) loads as before;
- Hitbox_KB_Limit's handler on fighter-like and article-like AttackModules: a plain hitbox made Extra (acmd_ext's own
  ext_record, neutral extras), a Hitbox_Hold mark moved to HH_EXT, an Extra hitbox kept as it is, ID -1 (slots never
  used left alone), 0, 0 (cleared), bad IDs, no AttackModule, not executing (stepped over), variables (WorkModule
  get_float / get_int, NEG);
- the long forms' handlers: the old handler (hv_extra / hv_extra_ext, a recording stub in its place) called with the
  very same registers, its return value and its stepping kept, two more words stepped, the limits applied;
- acmd_ext's ext_record handing an entry out again: the entry's limits cleared;
- the knockback function (0x02C216D8, run from after its prologue to its result 0x02C21918) against the unpatched
  executable with the same victim / attacker (stub module calls, fake common params): no limit = the game's value
  bit for bit; KBMin raises, KBMax lowers, 0 = no limit, KBMin > KBMax gives KBMax, set knockback (FKB) too, after
  the attacker's multiplier (rage) and the victim's (crouch cancel), the game's 0 .. 2500 hold still last; a copy of
  the hitbox that isn't it, or a stale entry, unchanged.
"""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import acmd_ext_cave as C  # noqa: E402
import hitbox_kb_cave as KB  # noqa: E402
import kind_expand as K  # noqa: E402
import acmd_ext_test  # noqa: E402
from acmd_ext_test import check, r32, w32, run, RET, CRC_TABLE, COUNT, SIZES, HANDLERS, BUF  # noqa: E402
from stage_slot_test import machine  # noqa: E402
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,  # noqa: E402
                               UC_PPC_REG_7, UC_PPC_REG_12, UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_30,
                               UC_PPC_REG_FPR0)

REG = lambda n: UC_PPC_REG_0 + n          # noqa: E731
FPR = lambda n: UC_PPC_REG_FPR0 + n       # noqa: E731
ACC, AM, SLOTS, STATE, FLAG, PARAMS = 0x10370000, 0x10371000, 0x10372000, 0x10373000, 0x10374000, 0x10375000
HI, EXTRAS, STUBS, VALS = 0x10376000, 0x10378000, 0x10379000, 0x10379800
WM, WM_VT, COMMON, DM, VICT, VICT_VT = 0x1037A000, 0x1037A100, 0x1037A200, 0x1037A400, 0x1037A600, 0x1037A700
ACC2, AM2, SLOTS2, LOG = 0x1037B000, 0x1037B100, 0x1037B200, 0x1037C000
COMMON_PTR = 0x102FDC70
NSLOT = 10


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def d2bits(v):
    return struct.unpack('>Q', struct.pack('>d', v))[0]


def bits2d(b):
    return struct.unpack('>d', struct.pack('>Q', b))[0]


def f32(v):
    return struct.unpack('>f', struct.pack('>f', v))[0]


def stub_float(mu, at, val_at):
    """a module call returning the float at val_at in f1"""
    hi = (val_at + 0x8000) >> 16
    for i, w in enumerate((0x3D800000 | hi, 0xC02C0000 | (val_at & 0xFFFF), 0x4E800020)):
        w32(mu, at + 4 * i, w)


def stub_int(mu, at, val_at):
    hi = (val_at + 0x8000) >> 16
    for i, w in enumerate((0x3D800000 | hi, 0x806C0000 | (val_at & 0xFFFF), 0x4E800020)):
        w32(mu, at + 4 * i, w)


def main():
    exe, base = sys.argv[1], sys.argv[2]
    img, bimg = K.Image(exe), K.Image(base)
    words, L, s = KB.build(bimg.w)
    check('the patched file holds the builder\'s words', [hex(a) for a, w in sorted(words.items()) if img.w(a) != w], [])
    check('... and around the knockback hook the game\'s words', [hex(a) for a in range(0x02C21700, 0x02C21940, 4)
                                                                  if a != KB.KB_AT and img.w(a) != bimg.w(a)], [])
    check('... and around ext_record\'s alloc acmd_ext\'s', [hex(a) for a in range(s['alloc'] - 0x40, s['alloc'] + 0x60, 4)
                                                          if a not in words and img.w(a) != bimg.w(a)], [])
    check('KBX past the code', L['kb_hands'] + 12 <= KB.KBX, True)
    check('present() on the patched exe / the base', (KB.present(img.w), KB.present(bimg.w)), (True, False))
    try:
        KB.build(img.w)
        check('building over itself refused', False, True)
    except AssertionError:
        check('building over itself refused', True, True)
    om, pm = machine(base), machine(exe)
    a, _cw, _hooks = C.build()
    check('acmd_ext as acmd_ext_cave.py builds it (ext_record / find_copy / hv_extra)',
          [s[k] for k in ('ext_record', 'find_copy', 'hv_extra', 'hv_extra_ext', 'hv_value')],
          [a.addr(k) for k in ('ext_record', 'find_copy', 'hv_extra', 'hv_extra_ext', 'hv_value')])

    # ---- command tables
    pairs = [(r32(om, CRC_TABLE + 8 * i), r32(om, CRC_TABLE + 8 * i + 4)) for i in range(COUNT)]
    new = {KB.crc(n): KB.KB_INDEX + k for k, n in enumerate(KB.NAMES)}
    check('new CRCs: not game commands', [c for c in new if c in dict(pairs)], [])

    def lookup(mu, crc):
        run(mu, 0x02BEE154, RET, {UC_PPC_REG_3: crc})
        return mu.reg_read(UC_PPC_REG_3)

    def size_of(mu, crc):
        """the words the script loader steps for the command (its CRC)"""
        mu.mem_write(BUF, b'\0' * 0x40)
        w32(mu, BUF, crc)
        run(mu, 0x02BEE2B4, 0x02BEE2D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_29: 0, UC_PPC_REG_30: 1, UC_PPC_REG_4: SIZES})
        return mu.reg_read(UC_PPC_REG_29)

    def fetch(mu, i):
        run(mu, 0x02BEE84C, 0x02BEE854, {UC_PPC_REG_7: i, UC_PPC_REG_29: HANDLERS, UC_PPC_REG_12: 0x55})
        return mu.reg_read(UC_PPC_REG_0)
    check('Hitbox_KB_Limit, Extra_Special_Hitbox_KB, Extra_Extended_Special_Hitbox_KB -> 2800-2802',
          [lookup(pm, c) for c in new], list(new.values()))
    check('... unknown to the base', [lookup(om, c) for c in new], [0xFFFFFFFF] * 3)
    check('unknown CRC -> -1', lookup(pm, 0x12345678), 0xFFFFFFFF)
    labels = json.load(open(os.path.join(HERE, 'Sm4shCommand', 'param_labels.json')))
    known = sorted(int(k, 16) for k in labels if int(k, 16) not in new)
    known_idx = {c: lookup(om, c) for c in known}
    known_idx = {c: i for c, i in known_idx.items() if i != 0xFFFFFFFF}
    moved = [hex(c) for c, i in known_idx.items() if lookup(pm, c) != i]
    check('every command the base knows (%d CRCs) keeps its index' % len(known_idx), moved, [])
    news = sorted(c for c, i in known_idx.items() if i >= COUNT)
    check('... the earlier caves\' commands (%d) keep their sizes and handlers' % len(news),
          [hex(c) for c in news if (size_of(pm, c), fetch(pm, known_idx[c])) != (size_of(om, c), fetch(om, known_idx[c]))],
          [])
    check('... and every vanilla command its size', [hex(c) for c, _i in pairs[::5] if size_of(pm, c) != size_of(om, c)],
          [])
    check('vanilla handlers unchanged', [i for _, i in pairs[::7] if fetch(pm, i) != r32(om, HANDLERS + 4 * i)], [])
    old_x, old_xx = C.crc('Extra_Special_Hitbox'), C.crc('Extra_Extended_Special_Hitbox')
    check('old Extra_Special_Hitbox / _Extended: their index, 48 / 50 words, acmd_ext\'s handlers',
          [(lookup(pm, c), size_of(pm, c), fetch(pm, lookup(pm, c))) for c in (old_x, old_xx)],
          [(C.NEW_BASE, 48, s['hv_extra']), (C.NEW_BASE + 1, 50, s['hv_extra_ext'])])
    check('new commands: sizes 4 / 50 / 52', [size_of(pm, c) for c in new], [4, 50, 52])
    check('new commands: handlers', [fetch(pm, i) for i in new.values()],
          [L['h_kblimit'], L['h_kbx'], L['h_kbx_ext']])
    # a script: Extra_Special_Hitbox (old), Hitbox_KB_Limit, Extra_Special_Hitbox_KB, FRAME, Extra_Extended_.._KB,
    # Hitbox_Hold, Effect_Loop-era commands
    hh = C.crc('Hitbox_Hold')
    script = [old_x, KB.CMD_CRC, KB.crc('Extra_Special_Hitbox_KB'), 0x42ACFE7D,
              KB.crc('Extra_Extended_Special_Hitbox_KB'), hh, old_xx, 0xB738EABD]
    want_idx = [lookup(pm, c) for c in script]
    want_size = [size_of(om, c) if lookup(om, c) != 0xFFFFFFFF else
                 KB.SIZES[KB.NAMES[lookup(pm, c) - KB.KB_INDEX]] for c in script]
    check('the script\'s sizes', want_size, [48, 4, 50, size_of(om, 0x42ACFE7D), 52, 3, 50, size_of(om, 0xB738EABD)])
    for loop, (start, stop, regs) in enumerate([
            (0x02BEE2B4, 0x02BEE2D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_29: 0, UC_PPC_REG_30: len(script),
                                      UC_PPC_REG_4: SIZES}),
            (0x02BEE3B4, 0x02BEE3D8, {UC_PPC_REG_28: BUF, UC_PPC_REG_4: 0, UC_PPC_REG_29: len(script),
                                      UC_PPC_REG_30: SIZES})]):
        pm.mem_write(BUF, b'\0' * 0x1000)
        o, offs = 0, []
        for c, sz in zip(script, want_size):
            w32(pm, BUF + 4 * o, c)
            offs.append(o)
            o += sz
        run(pm, start, stop, regs)
        check('loader %d: a script with old and new commands: indices' % (loop + 1),
              [r32(pm, BUF + 4 * x) for x in offs], want_idx)
        check('loader %d: words stepped' % (loop + 1), pm.reg_read(UC_PPC_REG_29 if loop == 0 else UC_PPC_REG_4),
              sum(want_size))

    # ---- objects: a fighter (10 slots) and an article (4 slots)
    for mu in (pm, om):
        w32(mu, ACC + 0x50, AM)
        w32(mu, AM + 0x3C, NSLOT)
        w32(mu, AM + 0x40, SLOTS)
        w32(mu, ACC2 + 0x50, AM2)
        w32(mu, AM2 + 0x3C, 4)
        w32(mu, AM2 + 0x40, SLOTS2)
        w32(mu, ACC + 0x28, WM)
        w32(mu, ACC2 + 0x28, WM)
        w32(mu, WM, WM_VT)
        stub_float(mu, STUBS, VALS)                 # get_float -> VALS
        stub_int(mu, STUBS + 0x10, VALS + 4)        # get_int -> VALS + 4
        w32(mu, WM_VT + 0x44, STUBS)
        w32(mu, WM_VT + 0x84, STUBS + 0x10)
    slot = lambda i, base=SLOTS: base + 0x84 * i    # noqa: E731

    def put_hitbox(mu, at, angle=361, kbg=100, fkb=0, bkb=40, bone=0, dmg=10.0):
        mu.mem_write(at, b'\0' * 0x84)
        mu.mem_write(at + 0x18, struct.pack('>ff', dmg, 3.0))
        mu.mem_write(at + 0x20, struct.pack('>4i', angle, kbg, fkb, bkb))
        w32(mu, at + 0x3C, bone)
    for i in range(NSLOT):
        for mu in (pm, om):
            if i < 8:
                put_hitbox(mu, slot(i), angle=40 + i)
            else:
                mu.mem_write(slot(i), b'\0' * 0x84)        # 8, 9: never used
    for i in range(4):
        for mu in (pm, om):
            put_hitbox(mu, slot(i, SLOTS2), angle=80 + i)
    tag = lambda at: struct.unpack('>H', pm.mem_read(at + C.TAG_OFF, 2))[0]    # noqa: E731
    kbx = lambda n: (r32(pm, KB.KBX + 16 * n), round(struct.unpack('>f', pm.mem_read(KB.KBX + 16 * n + 4, 4))[0], 3),  # noqa
                     round(struct.unpack('>f', pm.mem_read(KB.KBX + 16 * n + 8, 4))[0], 3))
    hh_ext = s['hh_ext']

    def kb_limit(hid, kmin, kmax, execute=1, acc=ACC):
        w32(pm, STATE + 4, 0x1000)
        w32(pm, STATE + 8, 0xFFFFFFFF)
        pm.mem_write(FLAG + 8, bytes([execute]))
        wmin = kmin if isinstance(kmin, int) else fbits(kmin)
        wmax = kmax if isinstance(kmax, int) else fbits(kmax)
        pm.mem_write(PARAMS, struct.pack('>iII', hid, wmin, wmax))
        for r in range(14, 32):
            pm.reg_write(REG(r), 0x1000 + r)
        run(pm, L['h_kblimit'], RET, {UC_PPC_REG_3: acc, UC_PPC_REG_5: STATE, UC_PPC_REG_6: FLAG,
                                      UC_PPC_REG_7: PARAMS})
        kept = [r for r in range(14, 32) if r != 1 and pm.reg_read(REG(r)) != 0x1000 + r]
        return pm.reg_read(UC_PPC_REG_3), r32(pm, STATE + 4) - 0x1000, kept, bytes(pm.mem_read(PARAMS, 12))

    r = kb_limit(2, 60.0, 0.0)
    check('Hitbox_KB_Limit(2, 60, 0): returns 2, steps 4 words, callee-saved kept, its words untouched',
          r, (2, 16, [], struct.pack('>iII', 2, fbits(60.0), 0)))
    t2 = tag(slot(2))
    n2 = t2 & 0xFF
    check('... plain hitbox 2 made Extra (0xEC00 | n), the others not', (t2 >> 8, [tag(slot(i)) for i in (0, 1, 3)]),
          (0xEC, [0, 0, 0]))
    check('... KBX[n] = {slot 2, 60, 0}', kbx(n2), (slot(2), 60.0, 0.0))
    ent = C.TABLE + C.ENTRY * n2
    check('... its extras entry neutral (slot, check words, x1 multipliers, 0 frames)',
          (r32(pm, ent), struct.unpack('>4i', pm.mem_read(ent + 4, 16)),
           struct.unpack('>ffififf', pm.mem_read(ent + 0x14, 28))),
          (slot(2), (42, 100, 0, 40), (1.0, 1.0, 0, 1.0, 0, 1.0, 0.0)))
    check('... its hitbox data otherwise untouched (only the tag)',
          bytes(pm.mem_read(slot(2), 0x66)) + bytes(pm.mem_read(slot(2) + 0x68, 0x1C)),
          bytes(om.mem_read(slot(2), 0x66)) + bytes(om.mem_read(slot(2) + 0x68, 0x1C)))
    kb_limit(2, 0.0, 90.0)
    check('Hitbox_KB_Limit(2, 0, 90) again: the same entry, {slot, 0, 90}', (tag(slot(2)), kbx(n2)),
          (t2, (slot(2), 0.0, 90.0)))
    kb_limit(2, 0.0, 0.0)
    check('Hitbox_KB_Limit(2, 0, 0): cleared (slot 0), the hitbox stays Extra (neutral)', (tag(slot(2)), kbx(n2)),
          (t2, (0, 0.0, 0.0)))
    kb_limit(2, -5.0, -1.0)
    check('negative values: no limit', kbx(n2)[0], 0)
    kb_limit(0, 0.0, 0.0)
    check('0, 0 on a plain hitbox: nothing (not made Extra)', tag(slot(0)), 0)
    r = kb_limit(1, 50.0, 0.0, execute=0)
    check('not executing: nothing, still stepped', (tag(slot(1)), r[1]), (0, 16))
    kb_limit(10, 50.0, 0.0)
    kb_limit(-2, 50.0, 0.0)
    check('ID 10 (past the slots) / -2: nothing', [tag(slot(i)) for i in range(NSLOT) if i != 2], [0] * 9)
    kb_limit(8, 50.0, 0.0)
    check('a slot never used (size 0): left alone', tag(slot(8)), 0)
    w32(pm, ACC + 0x50, 0)
    kb_limit(0, 50.0, 0.0)
    check('no AttackModule: nothing (no crash)', tag(slot(0)), 0)
    w32(pm, ACC + 0x50, AM)
    # a Hitbox_Hold mark (0xED02) on slot 4: moved to HH_EXT[n]
    pm.mem_write(slot(4) + C.TAG_OFF, struct.pack('>H', 0xED02))
    kb_limit(4, 0.0, 30.0)
    t4 = tag(slot(4))
    check('Hitbox_Hold-marked hitbox (0xED02): made Extra, HH_EXT[n] = {slot 4, 2}, KBX {slot, 0, 30}',
          (t4 >> 8, r32(pm, hh_ext + 8 * (t4 & 0xFF)), r32(pm, hh_ext + 8 * (t4 & 0xFF) + 4), kbx(t4 & 0xFF)),
          (0xEC, slot(4), 2, (slot(4), 0.0, 30.0)))

    # an Extra hitbox (acmd_ext's own ext_record, extras 2.0 ...) in slot 5: its entry kept, limits added
    def ext_record(at_id, acc=ACC):
        pm.mem_write(PARAMS + 0x100, struct.pack('>i', at_id))
        pm.mem_write(EXTRAS, struct.pack('>ffifif', 2.0, 0.0, 0, 0.0, 0, 0.0))
        run(pm, s['ext_record'], RET, {UC_PPC_REG_3: acc, UC_PPC_REG_4: PARAMS + 0x100, UC_PPC_REG_5: EXTRAS})
    ext_record(5)
    t5 = tag(slot(5))
    e5 = bytes(pm.mem_read(C.TABLE + C.ENTRY * (t5 & 0xFF), C.ENTRY))
    kb_limit(5, 25.0, 120.0)
    check('Extra hitbox: the same tag and extras entry (HitstunMul 2.0 kept), KBX {slot, 25, 120}',
          (tag(slot(5)), bytes(pm.mem_read(C.TABLE + C.ENTRY * (t5 & 0xFF), C.ENTRY)) == e5, kbx(t5 & 0xFF)),
          (t5, True, (slot(5), 25.0, 120.0)))
    # ID -1 on the fighter: slots 0-7 (8, 9 never used)
    kb_limit(-1, 10.0, 200.0)
    tags = [tag(slot(i)) for i in range(NSLOT)]
    check('ID -1: every used slot Extra with {slot, 10, 200}, the never used ones left alone',
          ([t >> 8 for t in tags], [kbx(t & 0xFF) for t in tags[:8]]),
          ([0xEC] * 8 + [0, 0], [(slot(i), 10.0, 200.0) for i in range(8)]))
    check('... slot 5 kept its entry', tags[5], t5)
    kb_limit(-1, 0.0, 0.0)
    check('ID -1, 0, 0: every limit cleared', [kbx(t & 0xFF)[0] for t in tags[:8]], [0] * 8)
    # the article: 4 slots
    kb_limit(3, 0.0, 70.0, acc=ACC2)
    ta = tag(slot(3, SLOTS2))
    check('article (4 slots): ID 3 limited', (ta >> 8, kbx(ta & 0xFF)), (0xEC, (slot(3, SLOTS2), 0.0, 70.0)))
    kb_limit(4, 0.0, 70.0, acc=ACC2)
    kb_limit(-1, 5.0, 0.0, acc=ACC2)
    check('article: ID 4 refused; ID -1 its 4 slots', [kbx(tag(slot(i, SLOTS2)) & 0xFF) for i in range(4)],
          [(slot(i, SLOTS2), 5.0, 0.0) for i in range(4)])
    # variables: VAR (float, get_float), a New_Var int (get_int), NEG (field 0: >= 0, so no limit)
    pm.mem_write(VALS, struct.pack('>fi', 33.5, 140))
    kb_limit(6, 0x0F000003, 0x1F000381)
    check('variables: KBMin = a float variable (33.5), KBMax = an int one (140)', kbx(tag(slot(6)) & 0xFF),
          (slot(6), 33.5, 140.0))
    kb_limit(6, 0x0F000003 | 0x00400000, 0x1F000381)
    check('KBMin = the variable |NEG (-33.5): no minimum', kbx(tag(slot(6)) & 0xFF), (slot(6), 0.0, 140.0))
    check('the command\'s words untouched by the variables', bytes(pm.mem_read(PARAMS, 12)),
          struct.pack('>iII', 6, 0x0F000003 | 0x00400000, 0x1F000381))

    # ---- ext_record handing entry n out again: KBX[n] cleared
    n7 = tag(slot(7)) & 0xFF
    kb_limit(7, 0.0, 55.0)
    check('slot 7 limited', kbx(n7), (slot(7), 0.0, 55.0))
    pm.mem_write(slot(7) + C.TAG_OFF, b'\0\0')         # a new hitbox in slot 7 (slot_set: tag cleared): unpinned
    w32(pm, a.addr('next_entry'), n7)
    ext_record(1)
    check('a new Extra hitbox takes entry n: KBX[n] cleared', (tag(slot(1)) & 0xFF, kbx(n7)[0]), (n7, 0))
    # ext_record still works as before otherwise (the alloc words): same entry data as the base's ext_record
    om.mem_write(PARAMS + 0x100, struct.pack('>i', 1))
    om.mem_write(EXTRAS, struct.pack('>ffifif', 2.0, 0.0, 0, 0.0, 0, 0.0))
    w32(om, a.addr('next_entry'), n7)
    run(om, s['ext_record'], RET, {UC_PPC_REG_3: ACC, UC_PPC_REG_4: PARAMS + 0x100, UC_PPC_REG_5: EXTRAS})
    check('... the entry ext_record writes is the base\'s (slot, check words, extras)',
          bytes(pm.mem_read(C.TABLE + C.ENTRY * n7, C.ENTRY)), bytes(om.mem_read(C.TABLE + C.ENTRY * n7, C.ENTRY)))

    # ---- the long forms: hv_extra / hv_extra_ext replaced by a recording stub (r3-r7 to LOG, returns 0x77, steps
    #      the old command's words as the real one does)
    for k, (hname, hv, nparam) in enumerate((('h_kbx', s['hv_extra'], 47), ('h_kbx_ext', s['hv_extra_ext'], 49))):
        saved = bytes(pm.mem_read(hv, 0x40))
        stub = [0x3D800000 | ((LOG + 0x8000) >> 16), 0x398C0000 | (LOG & 0xFFFF)]
        stub += [0x900C0000 | (r << 21) | (4 * (r - 3)) for r in range(3, 8)]      # stw rN, 4(N-3)(r12)
        stub += [0x80050008, 0x2C00FFFF, 0x40820010, 0x81650004,                    # lwz r0,8(r5); cmpwi; bne +16;
                 0x396B0000 | (4 * (nparam + 1)), 0x91650004,                       # lwz r11,4(r5); addi; stw
                 0x38600077, 0x4E800020]                                            # li r3, 0x77; blr
        for i, w in enumerate(stub):
            w32(pm, hv + 4 * i, w)
        ext_record(3)
        t3 = tag(slot(3))
        prm = [3] + [0] * (nparam - 1) + [fbits(15.0), fbits(45.0)]
        pm.mem_write(PARAMS, struct.pack('>%dI' % len(prm), *[x & 0xFFFFFFFF for x in prm]))
        for execute in (1, 0):
            pm.mem_write(KB.KBX + 16 * (t3 & 0xFF), b'\0' * 16)
            w32(pm, STATE + 4, 0x1000)
            w32(pm, STATE + 8, 0xFFFFFFFF)
            pm.mem_write(FLAG + 8, bytes([execute]))
            for r in range(14, 32):
                pm.reg_write(REG(r), 0x1000 + r)
            run(pm, L[hname], RET, {UC_PPC_REG_3: ACC, UC_PPC_REG_4: 0x4444, UC_PPC_REG_5: STATE,
                                    UC_PPC_REG_6: FLAG, UC_PPC_REG_7: PARAMS})
            kept = [r for r in range(14, 32) if r != 1 and pm.reg_read(REG(r)) != 0x1000 + r]
            got = (pm.reg_read(UC_PPC_REG_3), struct.unpack('>5I', pm.mem_read(LOG, 20)),
                   r32(pm, STATE + 4) - 0x1000, kept, kbx(t3 & 0xFF))
            want = (0x77, (ACC, 0x4444, STATE, FLAG, PARAMS), 4 * (nparam + 1) + 8, [],
                    (slot(3), 15.0, 45.0) if execute else (0, 0.0, 0.0))
            check('%s (%d parameters), %s: the old handler called with the same r3-r7, its return value, '
                  '%d + 2 words stepped, %s' % (KB.NAMES[1 + k], nparam + 2, 'executed' if execute else 'skipped',
                                                nparam + 1, 'KBX {slot, 15, 45}' if execute else 'no limits'),
                  got, want)
        pm.mem_write(hv, saved)

    # ---- the knockback function: 0x02C21760 (after the prologue) - 0x02C21918 (its result in f31 / f1)
    #      victim DamageModule DM: +0x68 the victim's module (vtable VICT_VT: +0x11C, +0x114, +0x104 stubs returning
    #      VALS + 0x10 / 0x14 / 0x18, +0x12C a stub returning VALS + 0x1C x f1), +0xD8 - +0xE4 multipliers;
    #      common params [0x102FDC70] COMMON (+0x20: the 2500 hold)
    for mu in (pm, om):
        w32(mu, DM + 0x68, VICT)
        w32(mu, DM + 4, 0x1234)
        w32(mu, VICT, VICT_VT)
        for k, off in enumerate((0x11C, 0x114, 0x104)):
            stub_float(mu, STUBS + 0x20 + 0x10 * k, VALS + 0x10 + 4 * k)
            w32(mu, VICT_VT + off, STUBS + 0x20 + 0x10 * k)
        hi = (VALS + 0x1C + 0x8000) >> 16
        for i, w in enumerate((0x3D800000 | hi, 0xC00C0000 | ((VALS + 0x1C) & 0xFFFF), 0xEC200072, 0x4E800020)):
            w32(mu, STUBS + 0x60 + 4 * i, w)                               # f1 = f0 * f1 (fmuls f1, f0, f1)
        w32(mu, VICT_VT + 0x12C, STUBS + 0x60)
        mu.mem_write(DM + 0xD8, struct.pack('>4f', 1.0, 1.0, 1.0, 1.0))
        w32(mu, COMMON_PTR, COMMON)
        mu.mem_write(COMMON, struct.pack('>9f', 0, 0, 1.0, 18.0, 1.4, 0.01, 18.0, 0.01, 2500.0))

    def knockback(mu, data_at, dmg=10.0, rage=1.0, cc=1.0, metal=0.0, victim=1.0, weight=1.0, data=None):
        mu.mem_write(HI + 0x44, data if data is not None else bytes(pm.mem_read(data_at, 0x68)))
        mu.mem_write(VALS + 0x10, struct.pack('>4f', weight, 1.0, metal, victim))
        mu.mem_write(DM + 0xD8, struct.pack('>4f', 1.0, 1.0, cc, 1.0))
        for n, v in ((1, dmg), (2, dmg), (3, rage), (4, 1.0)):     # f3: the attacker's (rage: vt +0x14C at 0x02C22AB8)
            mu.reg_write(FPR(n), d2bits(v))
        mu.reg_write(FPR(31), d2bits(-7.0))
        run(mu, 0x02C21760, 0x02C21918, {UC_PPC_REG_3: DM, UC_PPC_REG_4: HI + 0x44, UC_PPC_REG_5: 0x5555,
                                         UC_PPC_REG_6: 0x6666})
        return bits2d(mu.reg_read(FPR(31)))

    def both(i, **kw):
        """(the base's knockback for the hitbox in slot i, the patched one's): the base gets the same data with its
        tag cleared (it has no limits)"""
        d = bytearray(pm.mem_read(slot(i), 0x68))
        d[C.TAG_OFF:C.TAG_OFF + 2] = b'\0\0'
        return knockback(om, 0, data=bytes(d), **kw), knockback(pm, slot(i), **kw)
    # slot 0: plain; slot 2: Extra (neutral) with no limits now
    g0 = both(0)
    check('a plain hitbox: the game\'s knockback, bit for bit (%.3f)' % g0[0], g0[1], g0[0])
    check('the base\'s value is the unclamped formula\'s (sanity: > 0, < 2500)', 0 < g0[0] < 2500, True)
    g = both(2)
    check('an Extra hitbox with its limits cleared: the game\'s', g[1], g[0])
    lo_kb = g[0]
    kb_limit(2, lo_kb + 40.0, 0.0)
    g = both(2)
    check('KBMin above the knockback: raised to KBMin (%.3f -> %.3f)' % (g[0], lo_kb + 40), g[1], f32(lo_kb + 40.0))
    kb_limit(2, lo_kb - 10.0, 0.0)
    check('KBMin below it: the game\'s', both(2)[1], lo_kb)
    kb_limit(2, 0.0, lo_kb - 20.0)
    g = both(2)
    check('KBMax below the knockback: capped (%.3f -> %.3f)' % (g[0], lo_kb - 20), g[1], f32(lo_kb - 20.0))
    kb_limit(2, 0.0, lo_kb + 20.0)
    check('KBMax above it: the game\'s', both(2)[1], lo_kb)
    kb_limit(2, 0.0, 0.0)
    check('0, 0: the game\'s', both(2)[1], lo_kb)
    kb_limit(2, 300.0, 100.0)
    check('KBMin 300 > KBMax 100: KBMax', both(2)[1], 100.0)
    kb_limit(2, 0.0, 100.0)
    for name, kw in (('rage 1.15 (the attacker\'s multiplier, f3)', dict(rage=1.15)),
                     ('more damage (30%)', dict(dmg=30.0)), ('a light victim (weight factor 1.3)', dict(weight=1.3)),
                     ('crouch cancel 0.67 (DamageModule +0xE0)', dict(cc=0.67, dmg=60.0)),
                     ('the victim\'s own multiplier (vt +0x12C) 1.5', dict(victim=1.5)),
                     ('Metal Box resistance (vt +0x104) 30', dict(metal=30.0, dmg=40.0))):
        g = both(2, **kw)
        check('cap 100 after %s: min(game %.3f, 100)' % (name, g[0]), g[1], min(g[0], 100.0))
    kb_limit(2, 150.0, 0.0)
    for name, kw in (('crouch cancel', dict(cc=0.67)), ('Metal Box', dict(metal=30.0)), ('rage', dict(rage=1.15))):
        g = both(2, **kw)
        check('KBMin 150 after %s: max(game %.3f, 150)' % (name, g[0]), g[1], max(g[0], 150.0))
    kb_limit(2, 3000.0, 0.0)
    check('KBMin 3000: the game\'s 0 .. 2500 hold still last (2500)', both(2)[1], 2500.0)
    kb_limit(2, 0.0, 5000.0)
    check('KBMax 5000 on a 2500+ hit: 2500 (the game\'s hold)', both(2, dmg=999.0, rage=50.0), (2500.0, 2500.0))
    kb_limit(2, 0.0, 0.0)
    w32(pm, KB.KBX + 16 * n2 + 4, 0x7FC00000)          # NaN KBMin (by hand): no minimum
    w32(pm, KB.KBX + 16 * n2 + 8, 0x7FC00000)
    w32(pm, KB.KBX + 16 * n2, slot(2))
    check('NaN KBMin / KBMax: the game\'s', both(2)[1], lo_kb)
    # set knockback (FKB, data +0x28): the same function, the same clamp
    for mu in (pm, om):
        put_hitbox(mu, slot(6), fkb=80, kbg=50, bkb=20)
    pm.mem_write(slot(6) + C.TAG_OFF, b'\0\0')
    kb_limit(6, 0.0, 0.0)
    g = both(6)
    check('set knockback (FKB 80): the game\'s with no limit (%.3f)' % g[0], g[1], g[0])
    kb_limit(6, 0.0, g[0] / 2)
    g2 = both(6)
    check('set knockback capped at half of it', g2[1], f32(g[0] / 2))
    kb_limit(6, g[0] * 2, 0.0)
    check('set knockback raised to twice it', both(6)[1], f32(g[0] * 2))
    # a copy that isn't the hitbox (FKB differs), a stale KBX (another slot), the entry's slot not this one
    kb_limit(2, 0.0, 10.0)
    d = bytearray(pm.mem_read(slot(2), 0x68))
    d[0x28:0x2C] = struct.pack('>i', 5)
    dd = bytearray(d)
    dd[C.TAG_OFF:C.TAG_OFF + 2] = b'\0\0'
    check('an Extra-tagged copy whose check words differ (FKB): the game\'s',
          knockback(pm, 0, data=bytes(d)), knockback(om, 0, data=bytes(dd)))
    w32(pm, KB.KBX + 16 * n2, slot(9))
    check('KBX naming another slot (stale): the game\'s', both(2)[1], lo_kb)
    w32(pm, KB.KBX + 16 * n2, slot(2))
    check('KBX valid again: capped at 10', both(2)[1], 10.0)
    # the article's hitbox (slot 3 of SLOTS2, limits {slot, 5, 0} then 0, 70 set above: now 5, 0)
    kb_limit(3, 0.0, 12.0, acc=ACC2)
    d = bytearray(pm.mem_read(slot(3, SLOTS2), 0x68))
    dd = bytearray(d)
    dd[C.TAG_OFF:C.TAG_OFF + 2] = b'\0\0'
    ga = knockback(om, 0, data=bytes(dd))
    check('an article\'s hitbox capped at 12 (game %.3f)' % ga, knockback(pm, 0, data=bytes(d)), min(ga, 12.0))
    dbg = struct.unpack('>4I', pm.mem_read(L['kb_dbg'], 16))
    check('debug counters: commands, conversions, raised, capped all counted', [x > 0 for x in dbg], [True] * 4)
    print('kb_dbg: %d commands, %d plain hitboxes made Extra, %d hits raised, %d capped' % dbg)
    print('%d failed' % acmd_ext_test.fails)
    sys.exit(1 if acmd_ext_test.fails else 0)


if __name__ == '__main__':
    main()
