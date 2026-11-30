"""(2.6) Stage gimmicks: on the tool's stage clones, the stage file's tagged elements become the game's own hazards
(ladders, springs, water) and spikes / lava / frostbite floors hurt with the attack the file sets. Everything is driven
by the game's own objects and calls, made the way the vanilla stages make them; the cave only reads the file and calls
them.

What the game does (v288, read in its code):

- The stage's lvd files stay loaded: stage +0x1D4 / +0x1D8 a vector of 0x9C-byte records, 0x0314C5B8(stage) their count,
  0x0314C5F0(stage, i) the i-th record's holder, holder +8 its parsed document. A document's general shapes: count
  +0x6C, array +0x70; general points: count +0x74, array +0x78; 0x10C bytes an element (0x0315E060 / 0x0315E088 index
  them), its subname (the tag, `_tag_LDR0001...`) at +0x40, its type at +0xEC (shapes: 1 point, 3 rectangle; points:
  4), its values at +0xF0 (a rectangle's left, right, bottom, top; a point's x, y, z). The game's own lookups compare
  the subname at +0x40 (0x03160DBC the Final Smash points, 0x023F0E90 Peach's Castle 64's points).
- Damage floors: the fighter's ground code (0x02C3895C) calls 0x03142764(stage, type, &attack); types 1-3 (spikes,
  lava, frostbite) call the stage's vtable +0x35C, StageBase's 0x0314C218 answering 0 (no hurt) on every class that
  doesn't override it, a new stage slot's (StageBaseCafe) included; type 4 (hurt) calls +0x364, StageBase's 0x0314C330
  filling a default attack (damage 25.0 at +0x1C, angle 361 at +0x24, growth 100 at +0x28, base 50 at +0x30) and
  answering 1. On a 1 the fighter copies the attack's 0x68 bytes from +4 into its own attack data (0x02C38968): so +0x1C
  is the attack data's damage (+0x18), +0x24 the angle (+0x20), +0x28 the growth (+0x24), +0x2C the set knockback
  (+0x28), +0x30 the base knockback (+0x2C), +0x47 the effect (+0x43). The stages that make these floors hurt override
  +0x35C with the same fill and their own values (My Stage 0x0264AF88, Mario Maker 0x024886B8 from its params).
- Ladders: GconEventLadder (0x02A878D4(0, model name or 0, 0), 0xD8 bytes, a GconArea). Angeland (0x02C91788) and 75m
  (0x0256FD58) make one, set its data with the class's vtable +0x94 (0x02A87E0C: an area {x 0, y 0, width, height, 0,
  0, 0, 0, 0x50000000, -1, 0, 0, 0x50000000}; it centres the area at y + height / 2 and makes it event 0x10), place it
  with 0x02A87C2C(ladder, &(x, y, z), 0, 0) (no model: its bottom is the place, its top the place + height), then
  0x03133DAC and 0x03133E4C(ladder, 0). The fighter climbs it through the gimmick module's event area (0x0313709C).
- Springs: GconEventSpring (0x0312B814(0, 0, 0, 0, 0): Windy Hill 0x02CE86F4 and Flat Zone X 0x0244E0B8 make theirs
  so, without a model). Data with vtable +0x94 = 0x0312BB48 (the same area; event 0xE; 13 x 7 when both are 0), place
  0x0312BACC(spring, &(x, y, z), f1 0.0, 0), its power at +0xAC (2.0 by default; Flat Zone X 3.5, Windy Hill its
  param), 0x03133E4C(spring, 0). The spring sends its power to whoever lands in it (0x0312BC98, event 0x1B).
- Water: a GconArea (0x031280C0(0, 0, 0)) whose data goes through 0x0312893C (the gimmick module's water area,
  0x03136BEC: shape group 0x1B, its params at module +0x1A0, read back by 0x03137064, which the fighter's swim code
  0x027F7388 reads): Delfino Plaza 0x02D06E80 / 0x02D06EDC: {x, y, width, height (the centre and size), short 1 (water
  on), 0.0, 0.0, byte 1}, then the area's vtable +0x8C (0x03128808) and 0x03133E4C(area, 0).
- A new stage slot (StageBaseCafe, StageBaseEnd for Omega) makes none of these: its setup 0x02D1C65C (vtable +0x1C;
  the stage classes call it first and make their gimmicks right after, Angeland 0x02C92238 -> 0x02C922FC) only loads.

The patch, for the tool's stage kinds (0x80 .. 0x80 + 2n - 1) only; vanilla stages run every hooked word as before:

- FLOOR: 0x03142764's `lwz r0, 0x35C(r12)` (0x0314279C, a branch hook; r11 / ctr are written before they are read
  after it, as Aroma's FunctionPatcher needs) -> for a stage clone with a general point `_tag_DMG000k` (k = 1 spikes,
  2 lava, 3 frostbite: x the damage, y the angle, z the knockback growth; and optionally `_tag_DMK000k`: x the base
  knockback, y the set knockback, z the effect) the attack is the generic stage's own one for these floors
  (0x0314C218's fill, which it answers 0 with; every other field the game's) with those values, the answer 1 (back
  into 0x03142764 after its call, 0x031427C0). Without the point, or on any other stage, the class's own answer as
  before (the displaced word, back to 0x031427A0).
- SETUP: the generic setup's epilogue (0x02D1CF64 `lmw r26, 0x240(r1)`, every path's; r30 the stage) -> for a stage
  clone, every general rectangle tagged `_tag_LDR` (ladder: its bottom centre the place, its width and height),
  `_tag_SPR` (spring: its centre the place, its size the area; a general point with the same tag sets the power, x)
  or `_tag_WTR` (water: the rectangle) is made as above, then the displaced word.

Calls below 0x03000000 (the ladder's) are out of a `bl`'s reach from the code space in the file: they go through ctr
(lis / addi / mtctr / bctrl, declared game addresses). No data, no state: the game owns the objects (they are deleted
with the stage, 0x03141020 -> 0x03134BCC).
"""
from . import _paths  # noqa: F401
from ppcasm import Asm  # noqa: E402

FIRST_KIND = 0x80
FLOOR_HOOK = 0x0314279C          # 0x03142764: lwz r0, 0x35C(r12) (the vtable's spikes / lava / frostbite answer)
FLOOR_BACK = 0x031427A0          # mtctr r0 (the class's answer)
FLOOR_DONE = 0x031427C0          # after the call: r3 the answer
SETUP_HOOK = 0x02D1CF64          # StageBaseCafe's setup 0x02D1C65C: lmw r26, 0x240(r1) (its epilogue)
SETUP_BACK = 0x02D1CF68
ORIGINAL = ((FLOOR_HOOK, 'lwz r0, 0x35C(r12)'), (SETUP_HOOK, 'lmw r26, 0x240(r1)'))
FLOOR_ENTRY = 0x03142764         # (stage, type, &attack) -> 1: hurt with it
BASE_FILL = 0x0314C218           # StageBase's +0x35C: the generic attack for these floors (answers 0)
HURT_FILL = 0x0314C330           # StageBase's +0x364: the hurt floor's attack, answers 1
LVD_COUNT = 0x0314C5B8           # (stage) -> its lvd records
LVD_HOLDER = 0x0314C5F0          # (stage, i) -> the i-th record's holder (+8 its document)
SHAPES, POINTS = 0x6C, 0x74      # a document's general shapes / points: count, array (0x10C bytes an element)
E_SIZE, E_TAG, E_TYPE, E_V = 0x10C, 0x40, 0xEC, 0xF0
LADDER = 0x02A878D4              # GconEventLadder (0, model name, 0)
LADDER_PLACE = 0x02A87C2C        # (ladder, &pos, 0, 0)
SPRING = 0x0312B814              # GconEventSpring (0, 0, 0, 0, 0)
SPRING_PLACE = 0x0312BACC        # (spring, &pos, f1, 0)
SPRING_POWER = 0xAC
AREA = 0x031280C0                # GconArea (0, 0, 0)
WATER = 0x0312893C               # (area, &water data, 0)
ACTIVATE = 0x03133DAC
START = 0x03133E4C               # (gimmick, 0)
V_DATA, V_APPLY = 0x94, 0x8C     # a gimmick class's vtable (+0x30): its data, the area's position
SIZE = 0x800                     # the part's room in the code space (about 0x420 bytes)


def word(s):
    return int.from_bytes(s.encode(), 'big')


TAG = word('_tag')
CODES = {'ladder': '_LDR', 'spring': '_SPR', 'water': '_WTR', 'floor': '_DMG', 'floor2': '_DMK'}


def one(addr, text):
    a = Asm(addr)
    a.asm(text)
    return a.words()[0]


def call(addr):
    """a call into the game: bl when it is past 0x03000000 (in reach from the code space), else through ctr"""
    if addr >= 0x03000000:
        return 'bl 0x%08X' % addr
    return 'lis r12, 0x%08X@ha\n        addi r12, r12, 0x%08X@l\n        mtctr r12\n        bctrl' % (addr, addr)


def hi(v):
    return (v >> 16) & 0xFFFF


def lo(v):
    return v & 0xFFFF


def source(n_kinds):
    d = dict(first=FIRST_KIND, n=n_kinds, back=FLOOR_BACK, done=FLOOR_DONE, sback=SETUP_BACK, fill=BASE_FILL,
             count=LVD_COUNT, holder=LVD_HOLDER, shapes=SHAPES, points=POINTS, esize=E_SIZE, etag=E_TAG,
             etype=E_TYPE, ev=E_V, act=ACTIVATE, start=START, vdata=V_DATA, vapply=V_APPLY, power=SPRING_POWER,
             taghi=hi(TAG), taglo=lo(TAG), place_ladder=call(LADDER_PLACE), ladder=call(LADDER), spring=call(SPRING),
             place_spring=call(SPRING_PLACE), area=call(AREA), water=call(WATER),
             ev4=E_V + 4, ev8=E_V + 8, ev12=E_V + 12, etag4=E_TAG + 4, etag8=E_TAG + 8)
    for k, c in CODES.items():
        d[k + '_hi'], d[k + '_lo'] = hi(word(c)), lo(word(c))
    return '''
floor:                                  # b from 0x0314279C: r3 the stage, r4 the type (1-3), r5 the attack, r12 its vtable
        lwz r11, 0(r3)                  # the stage's kind
        addi r11, r11, -0x%(first)X
        cmplwi r11, %(n)d
        blt f_clone
f_game: lwz r0, 0x35C(r12)              # the displaced word: the class's answer
        b 0x%(back)08X
f_clone: stwu r1, -0x60(r1)
        mflr r0
        stw r0, 0x64(r1)
        stmw r24, 0x40(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r12
        stw r31, 0x10(r1)               # an iterator over the stage's lvd general points
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        lis r27, 0x3030                 # '000k', k the type
        ori r27, r27, 0x3030
        add r27, r27, r30
        addi r3, r1, 0x10
        lis r4, 0x%(floor_hi)04X
        ori r4, r4, 0x%(floor_lo)04X
        mr r5, r27
        bl g_next
        cmpwi r3, 0
        beq f_none
        mr r26, r3
        mr r3, r31
        addi r4, r30, -1
        mr r5, r29
        bl 0x%(fill)08X                 # the generic stage's own attack for these floors: every field the game's
        lfs f0, 0x%(ev)X(r26)           # x: the damage
        stfs f0, 0x1C(r29)
        lfs f0, 0x%(ev4)X(r26)         # y: the angle
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x24(r29)
        lfs f0, 0x%(ev8)X(r26)         # z: the knockback growth
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x28(r29)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        addi r3, r1, 0x10
        lis r4, 0x%(floor2_hi)04X
        ori r4, r4, 0x%(floor2_lo)04X
        mr r5, r27
        bl g_next
        cmpwi r3, 0
        beq f_one
        lfs f0, 0x%(ev)X(r3)            # x: the base knockback
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x30(r29)
        lfs f0, 0x%(ev4)X(r3)          # y: the set knockback
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stw r0, 0x2C(r29)
        lfs f0, 0x%(ev8)X(r3)          # z: the effect
        fctiwz f0, f0
        stfd f0, 0x20(r1)
        lwz r0, 0x24(r1)
        stb r0, 0x47(r29)
f_one:  li r3, 1
        lmw r24, 0x40(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        b 0x%(done)08X
f_none: mr r3, r31                      # no settings for this floor: the class's answer, as before
        mr r4, r30
        mr r5, r29
        mr r12, r28
        lmw r24, 0x40(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        b f_game

g_next:                                 # (iterator: stage, list offset, record, element; r4 '_XYZ' or 0 any, r5 'nnnn' or 0 any)
        stwu r1, -0x30(r1)              # -> r3 the next element whose tag matches, or 0
        mflr r0
        stw r0, 0x34(r1)
        stmw r26, 0x18(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
gn_rec: lwz r3, 0(r31)
        bl 0x%(count)08X
        lwz r28, 8(r31)
        cmplw r28, r3
        bge gn_none
        lwz r3, 0(r31)
        mr r4, r28
        bl 0x%(holder)08X
        lwz r3, 8(r3)                   # its document
        cmpwi r3, 0
        beq gn_nrec
        lwz r4, 4(r31)
        add r27, r3, r4                 # the list: count, array
gn_el:  lwz r26, 0xC(r31)
        lwz r0, 0(r27)
        cmplw r26, r0
        bge gn_nrec
        addi r0, r26, 1
        stw r0, 0xC(r31)
        mulli r0, r26, 0x%(esize)X
        lwz r3, 4(r27)
        add r3, r3, r0
        lwz r0, 0x%(etag)X(r3)
        lis r12, 0x%(taghi)04X
        ori r12, r12, 0x%(taglo)04X
        cmplw r0, r12
        bne gn_el
        cmpwi r30, 0
        beq gn_w3
        lwz r0, 0x%(etag4)X(r3)
        cmplw r0, r30
        bne gn_el
gn_w3:  cmpwi r29, 0
        beq gn_out
        lwz r0, 0x%(etag8)X(r3)
        cmplw r0, r29
        bne gn_el
        b gn_out
gn_nrec: addi r28, r28, 1
        stw r28, 8(r31)
        li r0, 0
        stw r0, 0xC(r31)
        b gn_rec
gn_none: li r3, 0
gn_out: lmw r26, 0x18(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

setup:                                  # b from 0x02D1CF64: r30 the stage, r3 the setup's result
        lwz r11, 0(r30)
        addi r11, r11, -0x%(first)X
        cmplwi r11, %(n)d
        bge s_out
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stw r3, 0x20(r1)
        stmw r29, 0x34(r1)
        mr r31, r30
        stw r31, 0x10(r1)               # an iterator over the stage's lvd general shapes
        li r0, 0x%(shapes)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
s_loop: addi r3, r1, 0x10
        li r4, 0
        li r5, 0
        bl g_next
        cmpwi r3, 0
        beq s_done
        mr r30, r3
        lwz r0, 0x%(etype)X(r30)
        cmpwi r0, 3                     # rectangles
        bne s_loop
        lwz r29, 0x%(etag4)X(r30)
        lis r12, 0x%(ladder_hi)04X
        ori r12, r12, 0x%(ladder_lo)04X
        cmplw r29, r12
        bne s_spr
        mr r3, r30
        bl ladder
        b s_loop
s_spr:  lis r12, 0x%(spring_hi)04X
        ori r12, r12, 0x%(spring_lo)04X
        cmplw r29, r12
        bne s_wtr
        mr r3, r30
        mr r4, r31
        bl spring
        b s_loop
s_wtr:  lis r12, 0x%(water_hi)04X
        ori r12, r12, 0x%(water_lo)04X
        cmplw r29, r12
        bne s_loop
        mr r3, r30
        bl water
        b s_loop
s_done: lwz r3, 0x20(r1)
        mr r30, r31
        lmw r29, 0x34(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
s_out:  lmw r26, 0x240(r1)              # the displaced word
        b 0x%(sback)08X

area:                                   # (rectangle element, data): the event area every ladder / spring gets
        lfs f0, 0x%(ev)X(r3)            # the width: right - left
        lfs f12, 0x%(ev4)X(r3)
        fsubs f12, f12, f0
        stfs f12, 8(r4)
        lfs f0, 0x%(ev8)X(r3)          # the height: top - bottom
        lfs f12, 0x%(ev12)X(r3)
        fsubs f12, f12, f0
        stfs f12, 0xC(r4)
        li r0, 0
        stw r0, 0(r4)
        stw r0, 4(r4)
        stw r0, 0x10(r4)
        stw r0, 0x14(r4)
        stw r0, 0x20(r4)
        stw r0, 0x24(r4)
        lis r0, 0x5000
        stw r0, 0x18(r4)
        stw r0, 0x28(r4)
        li r0, -1
        stw r0, 0x1C(r4)
        blr

place:                                  # (rectangle element, &pos, r5 1: its centre, 0: its bottom centre)
        lis r0, 0x3F00                  # 0.5
        stw r0, 0(r4)
        lfs f13, 0(r4)
        lfs f0, 0x%(ev)X(r3)
        lfs f12, 0x%(ev4)X(r3)
        fadds f0, f0, f12
        fmuls f0, f0, f13
        stfs f0, 0(r4)
        lfs f0, 0x%(ev8)X(r3)
        cmpwi r5, 0
        beq p_y
        lfs f12, 0x%(ev12)X(r3)
        fadds f0, f0, f12
        fmuls f0, f0, f13
p_y:    stfs f0, 4(r4)
        li r0, 0
        stw r0, 8(r4)
        blr

ladder:                                 # (rectangle element): GconEventLadder as Angeland / 75m make theirs
        stwu r1, -0x70(r1)
        mflr r0
        stw r0, 0x74(r1)
        stmw r30, 0x68(r1)
        mr r31, r3
        addi r4, r1, 0x10
        bl area
        mr r3, r31
        addi r4, r1, 0x50
        li r5, 0
        bl place
        li r3, 0
        li r4, 0
        li r5, 0
        %(ladder)s
        mr. r30, r3
        beq l_out
        lwz r12, 0x30(r30)              # its data (vtable +0x94, 0x02A87E0C)
        lwz r12, 0x%(vdata)X(r12)
        mtctr r12
        mr r3, r30
        addi r4, r1, 0x10
        bctrl
        mr r3, r30
        addi r4, r1, 0x50
        li r5, 0
        li r6, 0
        %(place_ladder)s
        mr r3, r30
        bl 0x%(act)08X
        mr r3, r30
        li r4, 0
        bl 0x%(start)08X
l_out:  lmw r30, 0x68(r1)
        lwz r0, 0x74(r1)
        mtlr r0
        addi r1, r1, 0x70
        blr

spring:                                 # (rectangle element, stage): GconEventSpring as Flat Zone X / Windy Hill make theirs
        stwu r1, -0x80(r1)
        mflr r0
        stw r0, 0x84(r1)
        stmw r29, 0x74(r1)
        mr r31, r3
        mr r29, r4
        addi r4, r1, 0x10
        bl area
        mr r3, r31
        addi r4, r1, 0x50
        li r5, 1
        bl place
        li r3, 0
        li r4, 0
        li r5, 0
        li r6, 0
        li r7, 0
        %(spring)s
        mr. r30, r3
        beq sp_out
        lwz r12, 0x30(r30)              # its data (vtable +0x94, 0x0312BB48), the size given (r5 1)
        lwz r12, 0x%(vdata)X(r12)
        mtctr r12
        mr r3, r30
        addi r4, r1, 0x10
        li r5, 1
        bctrl
        li r0, 0                        # f1 0.0 (Flat Zone X's)
        stw r0, 0x40(r1)
        lfs f1, 0x40(r1)
        mr r3, r30
        addi r4, r1, 0x50
        li r5, 0
        %(place_spring)s
        stw r29, 0x60(r1)               # its power: a general point with the same tag (x)
        li r0, 0x%(points)X
        stw r0, 0x64(r1)
        li r0, 0
        stw r0, 0x68(r1)
        stw r0, 0x6C(r1)
        addi r3, r1, 0x60
        lwz r4, 0x%(etag4)X(r31)
        lwz r5, 0x%(etag8)X(r31)
        bl g_next
        cmpwi r3, 0
        beq sp_go
        lfs f0, 0x%(ev)X(r3)
        stfs f0, 0x%(power)X(r30)
sp_go:  mr r3, r30
        li r4, 0
        bl 0x%(start)08X
sp_out: lmw r29, 0x74(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        blr

water:                                  # (rectangle element): a GconArea with water data, as Delfino Plaza's
        stwu r1, -0x50(r1)
        mflr r0
        stw r0, 0x54(r1)
        stmw r30, 0x48(r1)
        mr r31, r3
        addi r4, r1, 0x10
        li r5, 1
        bl place                        # its centre: x, y (z 0)
        lfs f0, 0x%(ev)X(r31)           # its size
        lfs f12, 0x%(ev4)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x18(r1)
        lfs f0, 0x%(ev8)X(r31)
        lfs f12, 0x%(ev12)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x1C(r1)
        li r0, 1
        sth r0, 0x20(r1)                # water on
        li r0, 0
        sth r0, 0x22(r1)
        stw r0, 0x24(r1)
        stw r0, 0x28(r1)
        li r0, 1
        stb r0, 0x2C(r1)
        li r0, 0
        stb r0, 0x2D(r1)
        sth r0, 0x2E(r1)
        li r3, 0
        li r4, 0
        li r5, 0
        %(area)s
        mr. r30, r3
        beq w_out
        addi r4, r1, 0x10
        li r5, 0
        %(water)s
        lwz r12, 0x30(r30)              # its position (vtable +0x8C, 0x03128808)
        lwz r12, 0x%(vapply)X(r12)
        mtctr r12
        mr r3, r30
        bctrl
        mr r3, r30
        li r4, 0
        bl 0x%(start)08X
w_out:  lmw r30, 0x48(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr
''' % d


def check(read):
    """the hooked words are the game's"""
    for a, t in ORIGINAL:
        if read(a) != one(a, t):
            raise AssertionError('stage gimmicks: 0x%08X is 0x%08X, expected 0x%08X (%s)' % (a, read(a), one(a, t), t))


def build(read, stages, cave, limit):
    """({address: word}, info) for the registry's stage clones (none: nothing); read(addr) -> the view's word"""
    if not stages:
        return {}, {'labels': {}}
    check(read)
    a = Asm(cave)
    a.asm(source(2 * len(stages)))
    cw = a.words()
    assert cave + 4 * len(cw) <= limit, 'stage gimmicks part full (%d bytes)' % (4 * len(cw))
    words = {cave + 4 * i: w for i, w in enumerate(cw)}
    words[FLOOR_HOOK] = one(FLOOR_HOOK, 'b 0x%08X' % a.labels['floor'])
    words[SETUP_HOOK] = one(SETUP_HOOK, 'b 0x%08X' % a.labels['setup'])
    return words, {'labels': dict(a.labels), 'kinds': (FIRST_KIND, FIRST_KIND + 2 * len(stages))}


def size_for(reg):
    return SIZE if (reg or {}).get('stages') else 0
