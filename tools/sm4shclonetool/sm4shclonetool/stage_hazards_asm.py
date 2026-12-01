"""(2.7) The assembly of the stage gimmicks' second half (stage_gimmicks.py's docstring has the research): conveyors,
wind, barrel cannons, damage shapes that hurt / take hits, breaking and falling platforms. Kept apart only for size;
stage_gimmicks.source() puts it after 2.6's code, in the same part."""
import struct


def fbits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]


def fimm(reg, v, off):
    """a float constant into reg through the frame slot off (no data in the code space)"""
    b = fbits(v)
    return ('lis r0, 0x%04X\n        ori r0, r0, 0x%04X\n        stw r0, 0x%X(r1)\n        lfs %s, 0x%X(r1)'
            % (b >> 16, b & 0xFFFF, off, reg, off))


def wimm(v, off, reg='r0'):
    """a word constant (a float's bits) stored at off(r1)"""
    return 'lis %s, 0x%04X\n        ori %s, %s, 0x%04X\n        stw %s, 0x%X(r1)' % (reg, v >> 16, reg, reg, v & 0xFFFF,
                                                                                     reg, off)


SOURCE = '''
hz_rect:                                # (rectangle element, stage): the 2.7 rectangles, by their tag
        lwz r0, 0x%(etag4)X(r3)
        lis r12, 0x%(cnv_hi)04X
        ori r12, r12, 0x%(cnv_lo)04X
        cmplw r0, r12
        bne hr_wnd
        li r5, 4                        # a conveyor: the area kind Mario Maker's / Peach's Castle 64's give theirs
        b third
hr_wnd: lis r12, 0x%(wnd_hi)04X
        ori r12, r12, 0x%(wnd_lo)04X
        cmplw r0, r12
        bne hr_brl
        li r5, 2                        # wind: the kind the game reads as a directional push (and the fighter's wind)
        b third
hr_brl: lis r12, 0x%(brl_hi)04X
        ori r12, r12, 0x%(brl_lo)04X
        cmplw r0, r12
        beq barrel
        lis r12, 0x%(brk_hi)04X
        ori r12, r12, 0x%(brk_lo)04X
        cmplw r0, r12
        beq breaker
        lis r12, 0x%(fal_hi)04X
        ori r12, r12, 0x%(fal_lo)04X
        cmplw r0, r12
        beq faller
        b an_rect                       # (2.8) area sensors

hz_point:                               # (general point, stage): damage shapes that hurt / take hits
        lwz r0, 0x%(etag4)X(r3)
        lis r12, 0x%(hrt_hi)04X
        ori r12, r12, 0x%(hrt_lo)04X
        cmplw r0, r12
        beq hurter
        lis r12, 0x%(hit_hi)04X
        ori r12, r12, 0x%(hit_lo)04X
        cmplw r0, r12
        beq hitter
        b an_point                      # (2.8) animations, platform sensors

g_set:                                  # (element, stage) -> the general point with its 12-character tag, or 0
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stw r4, 0x10(r1)
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        lwz r4, 0x%(etag4)X(r3)
        lwz r5, 0x%(etag8)X(r3)
        addi r3, r1, 0x10
        bl g_next
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

g_val:                                  # (point or 0, index, f1 default) -> f1 its x / y / z, or the default
        cmpwi r3, 0
        beqlr
        slwi r4, r4, 2
        add r3, r3, r4
        lfs f1, 0x%(ev)X(r3)
        blr

g_int:                                  # f1 -> r3 (truncated)
        stwu r1, -0x20(r1)
        fctiwz f0, f1
        stfd f0, 0x10(r1)
        lwz r3, 0x14(r1)
        addi r1, r1, 0x20
        blr

g_name:                                 # (element) -> the name after its tag (`_tag_XXX0001_NAME`: +0x4D), or 0
        lbz r0, 0x%(etag12)X(r3)
        cmpwi r0, 0x5F
        addi r3, r3, 0x%(etag13)X
        beqlr
        li r3, 0
        blr

g_link:                                 # (stage, name) -> its link, or 0 (the link manager's own lookup)
        lwz r3, 0x%(links)X(r3)
        b 0x%(link_find)08X

g_vis:                                  # (model or 0, r4 1 shown / 0 hidden): as the game's setAllVisible 0x03159750
        cmpwi r3, 0
        beqlr
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r31, 0x1C(r1)
        mr r31, r3
        lwz r5, 0x118(r31)
        lis r6, 8
        andc r5, r5, r6
        cmpwi r4, 0
        beq v_flag
        or r5, r5, r6
v_flag: stw r5, 0x118(r31)
        srwi r5, r5, 18
        andi. r5, r5, 3
        cmpwi r5, 3
        bne v_off
        addi r3, r31, 0xDC
        bl 0x%(isvis)08X
        cmpwi r3, 0
        bne v_set
        mr r3, r31
        li r4, 0
        bl 0x%(scene_add)08X
        b v_set
v_off:  addi r3, r31, 0xDC
        bl 0x%(isvis)08X
        cmpwi r3, 0
        beq v_set
        mr r3, r31
        li r4, 0
        bl 0x%(scene_remove)08X
v_set:  lwz r5, 0x118(r31)
        srwi r5, r5, 18
        andi. r5, r5, 3
        li r4, 0
        cmpwi r5, 3
        bne v_sv
        li r4, 1
v_sv:   addi r3, r31, 0xDC
        bl 0x%(setvis)08X
        lwz r31, 0x1C(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

g_part:                                 # (element, stage, r5 1 back / 0 gone): its link's grounds on / off, its model
        stwu r1, -0x20(r1)              # shown / hidden (the part named after its tag)
        mflr r0
        stw r0, 0x24(r1)
        stmw r29, 0x14(r1)
        mr r31, r4
        mr r30, r5
        bl g_name
        mr. r29, r3
        beq pt_out
        mr r3, r31
        mr r4, r29
        bl g_link
        cmpwi r3, 0
        beq pt_m
        lwz r3, 0x%(l_grounds)X(r3)
        cmpwi r3, 0
        beq pt_m
        xori r4, r30, 1                 # 0x0315EDD8's second argument is "off"
        bl 0x%(onoff)08X
pt_m:   mr r3, r31
        mr r4, r29
        bl 0x%(model)08X
        mr r4, r30
        bl g_vis
pt_out: lmw r29, 0x14(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

g_move:                                 # (ground list or 0, f1 dy): every ground of the list moved by (0, dy)
        cmpwi r3, 0
        beqlr
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stmw r29, 0x34(r1)
        stfs f1, 0x20(r1)
        lwz r30, 4(r3)
        lwz r29, 8(r3)
mv_l:   cmplw r30, r29
        bge mv_out
        lwz r31, 0(r30)                 # its handle: +4 / +8 its place, +0x1C its rotation, +0x28 / +0x2C its scale
        lfs f0, 4(r31)
        stfs f0, 0x10(r1)
        lfs f0, 8(r31)
        lfs f12, 0x20(r1)
        fadds f0, f0, f12
        stfs f0, 0x14(r1)
        lfs f1, 0x1C(r31)
        lfs f2, 0x28(r31)
        lfs f3, 0x2C(r31)
        mr r3, r31
        addi r4, r1, 0x10
        %(ground_place)s
        addi r30, r30, 4
        b mv_l
mv_out: lmw r29, 0x34(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

g_life:                                 # (element): its life back to full: x of its settings when > 0 (damage), else
        lwz r4, 0x%(st_set)X(r3)        # y (hits; a breaking platform), else 1 hit
        lis r0, 0x3F80
        cmpwi r4, 0
        beq gl_set
        lwz r5, 0x%(ev)X(r4)
        cmpwi r5, 0
        bgt gl_x
        lwz r5, 0x%(etag4)X(r3)
        lis r12, 0x%(brk_hi)04X
        ori r12, r12, 0x%(brk_lo)04X
        cmplw r5, r12
        bne gl_set
        lwz r5, 0x%(ev4)X(r4)
        cmpwi r5, 0
        ble gl_set
gl_x:   mr r0, r5
gl_set: stw r0, 0x%(st_v)X(r3)
        blr

g_cat:                                  # (dest, a, b): dest = a + b (C strings)
        addi r4, r4, -1
        addi r3, r3, -1
gc_a:   lbzu r0, 1(r4)
        cmpwi r0, 0
        beq gc_b
        stb r0, 1(r3)
        addi r3, r3, 1
        b gc_a
gc_b:   addi r5, r5, -1
gc_c:   lbzu r0, 1(r5)
        stb r0, 1(r3)
        addi r3, r3, 1
        cmpwi r0, 0
        bne gc_c
        blr

third:                                  # (rectangle element, stage, r5 kind): a GconArea with the third area kind's
        stwu r1, -0x80(r1)              # data (0x03128A50 -> 0x03136F24), as Mario Maker / Peach's Castle 64 make
        mflr r0                         # their conveyors: kind 4 a conveyor, 2 wind
        stw r0, 0x84(r1)
        stmw r27, 0x6C(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        bl g_set
        mr r28, r3                      # its settings: x the speed (signed), y (wind) the angle
        li r0, 0
        stw r0, 0x10(r1)                # x, y 0 (the area's place is its centre, below)
        stw r0, 0x14(r1)
        stw r0, 0x2C(r1)
        stw r0, 0x38(r1)
        lfs f0, 0x%(ev)X(r31)           # its size
        lfs f12, 0x%(ev4)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x18(r1)
        lfs f0, 0x%(ev8)X(r31)
        lfs f12, 0x%(ev12)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x1C(r1)
        sth r29, 0x20(r1)               # the kind
        li r0, 0
        sth r0, 0x22(r1)
        mr r3, r31
        addi r4, r1, 0x40
        li r5, 1
        bl place                        # its centre
        lwz r0, 0x40(r1)
        stw r0, 0x24(r1)
        lwz r0, 0x44(r1)
        stw r0, 0x28(r1)
        %(half_f1)s
        mr r3, r28
        li r4, 0
        bl g_val                        # the speed (default 0.5: Peach's Castle 64's)
        stfs f1, 0x48(r1)
        fabs f0, f1
        stfs f0, 0x30(r1)
        li r0, 0                        # 0: 180 degrees (left), else 0 (right) (0x03136F24)
        lwz r12, 0x48(r1)
        cmpwi r12, 0
        blt th_dir
        li r0, 1
th_dir: stb r0, 0x34(r1)
        li r0, 0
        stb r0, 0x35(r1)
        sth r0, 0x36(r1)
        li r3, 0
        li r4, 0
        li r5, 0
        %(area)s
        mr. r27, r3
        beq th_out
        addi r4, r1, 0x10
        li r5, 0
        bl 0x%(area_third)08X
        cmpwi r29, 2
        bne th_go
        li r0, 0                        # wind: its angle (y, degrees; +180 when the strength is negative) into the
        stw r0, 0x4C(r1)                # module's third area (+0x188), which the setter only gives 0 / 180
        lfs f1, 0x4C(r1)
        mr r3, r28
        li r4, 1
        bl g_val
        lwz r12, 0x48(r1)
        cmpwi r12, 0
        bge th_ang
        %(f180)s
        fadds f1, f1, f0
th_ang: stfs f1, 0x4C(r1)
        lwz r3, 0xC(r27)                # the module (as 0x03128A50 reaches it)
        lwz r3, 0x28(r3)
        lwz r3, 0xE4(r3)
        lwz r12, 0(r3)
        lwz r12, 0x16C(r12)
        mtctr r12
        bctrl
        lfs f0, 0x4C(r1)
        stfs f0, 0x188(r3)
th_go:  lwz r12, 0x30(r27)              # its place (vtable +0x8C, 0x03128808)
        lwz r12, 0x%(vapply)X(r12)
        mtctr r12
        mr r3, r27
        bctrl
        mr r3, r27
        li r4, 0
        bl lg_rs27                      # (2.10) kept for the logic, then started
th_out: lmw r27, 0x6C(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        blr

barrel:                                 # (rectangle element, stage): Kongo Jungle 64's barrel cannon (its own class
        stwu r1, -0x1C0(r1)             # 0x023ED76C and data 0x023EE9C4, as its setup 0x023F01BC makes it), its
        mflr r0                         # models the parts NAME_in_set / NAME_set / NAME_move_set
        stw r0, 0x1C4(r1)
        stmw r27, 0x1AC(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r29, r3
        beq bl_out
        %(sfx)s
        addi r3, r1, 0xA0
        mr r4, r29
        addi r5, r1, 0x80
        bl g_cat
        addi r3, r1, 0xE0
        mr r4, r29
        addi r5, r1, 0x88
        bl g_cat
        addi r3, r1, 0x120
        mr r4, r29
        addi r5, r1, 0x90
        bl g_cat
        li r28, 0
bl_m:   mr r3, r30                      # all three models must be there (the class reads them every frame)
        mulli r4, r28, 0x40
        addi r4, r4, 0xA0
        add r4, r4, r1
        slwi r0, r28, 2
        addi r12, r1, 0x70
        stwx r4, r12, r0
        bl 0x%(model)08X
        cmpwi r3, 0
        beq bl_out
        addi r28, r28, 1
        cmpwi r28, 3
        blt bl_m
        mr r3, r31
        mr r4, r30
        bl g_set
        mr r28, r3
        %(bparams)s
        lfs f0, 0x%(ev)X(r31)           # its capture area: the rectangle's size
        lfs f12, 0x%(ev4)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x28(r1)
        lfs f0, 0x%(ev8)X(r31)
        lfs f12, 0x%(ev12)X(r31)
        fsubs f12, f12, f0
        stfs f12, 0x2C(r1)
        %(f80)s
        mr r3, r28
        li r4, 0
        bl g_val                        # x: the launch angle (Kongo Jungle 64's 80)
        stfs f1, 0x50(r1)
        %(f100)s
        mr r3, r28
        li r4, 1
        bl g_val                        # y: the power, the launch's base knockback (Kongo Jungle 64's 100)
        stfs f1, 0x5C(r1)
        %(f240)s
        mr r3, r28
        li r4, 2
        bl g_val                        # z: frames to the auto-fire (Kongo Jungle 64's 239-240), 0: the player's own
        stfs f1, 0x160(r1)
        lwz r12, 0x160(r1)
        cmpwi r12, 0
        bgt bl_t
        %(fmanual)s
bl_t:   stfs f1, 0x3C(r1)
        li r3, 0
        addi r4, r1, 0x70
        lwz r5, 0x%(sound)X(r30)        # the stage's sound object (Kongo Jungle 64's [stage +0xFF0])
        %(barrel_new)s
        mr. r27, r3
        beq bl_out
        addi r4, r1, 0x10
        %(barrel_data)s
        mr r3, r27
        li r4, 0
        bl 0x%(start)08X
bl_out: lmw r27, 0x1AC(r1)
        lwz r0, 0x1C4(r1)
        mtlr r0
        addi r1, r1, 0x1C0
        blr

breaker:                                # (rectangle element, stage): a breaking platform: a gimmick taking hits (as
        stwu r1, -0x80(r1)              # Minecraft World v18's blocks / Luigi's Mansion's pillars: 0x03133A8C(0, 0,
        mflr r0                         # 2, 1) and its hurt spheres along the rectangle); the per-frame part breaks
        stw r0, 0x84(r1)                # and brings back its link and model
        stmw r26, 0x64(r1)
        mr r31, r3
        mr r30, r4
        bl g_set
        mr r28, r3
        li r3, 0
        li r4, 0
        li r5, 2
        li r6, 1
        bl 0x%(gim_new)08X
        mr. r29, r3
        beq bk_out
        lfs f10, 0x%(ev)X(r31)          # left, right, bottom, top
        lfs f11, 0x%(ev4)X(r31)
        lfs f12, 0x%(ev8)X(r31)
        lfs f13, 0x%(ev12)X(r31)
        fsubs f8, f11, f10              # width
        fadds f7, f12, f13
        %(half_f0)s
        fmuls f7, f7, f0                # the centre's y
        stfs f7, 0x48(r1)
        fsubs f9, f13, f12
        fmuls f9, f9, f0                # radius: half the height, 2 at least
        %(two_f6)s
        fcmpu cr0, f9, f6
        bge bk_r
        fmr f9, f6
bk_r:   stfs f9, 0x4C(r1)
        fadds f6, f9, f9
        fdivs f1, f8, f6
        stfs f8, 0x50(r1)
        stfs f10, 0x54(r1)
        bl g_int                        # n = width / diameter + 1, 1 to 8 spheres
        addi r27, r3, 1
        cmpwi r27, 8
        ble bk_n1
        li r27, 8
bk_n1:  cmpwi r27, 1
        bge bk_n2
        li r27, 1
bk_n2:  lis r0, 0x4330
        stw r0, 0x58(r1)
        lis r0, 0x8000
        stw r0, 0x5C(r1)
        lfd f6, 0x58(r1)
        xoris r0, r27, 0x8000
        stw r0, 0x5C(r1)
        lfd f5, 0x58(r1)
        fsub f5, f5, f6
        frsp f5, f5
        lfs f8, 0x50(r1)
        fdivs f8, f8, f5                # step = width / n
        stfs f8, 0x50(r1)
        %(half_f0)s
        fmuls f0, f8, f0
        lfs f10, 0x54(r1)
        fadds f10, f10, f0
        stfs f10, 0x54(r1)              # the first centre's x
        li r26, 0
bk_s:   lfs f0, 0x54(r1)                # a sphere (Minecraft World's shape: +0 x / y / z, +0x18 radius, kind 0)
        stfs f0, 0x10(r1)
        lfs f0, 0x48(r1)
        stfs f0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        stw r0, 0x20(r1)
        stw r0, 0x24(r1)
        lfs f0, 0x4C(r1)
        stfs f0, 0x28(r1)
        stw r0, 0x2C(r1)
        stw r0, 0x30(r1)
        stw r0, 0x34(r1)
        mr r3, r29
        li r4, 0
        addi r5, r1, 0x10
        li r6, 0
        bl 0x%(gim_shape)08X
        lfs f0, 0x54(r1)
        lfs f12, 0x50(r1)
        fadds f0, f0, f12
        stfs f0, 0x54(r1)
        addi r26, r26, 1
        cmpw r26, r27
        blt bk_s
        mr r3, r29
        li r4, 0
        bl 0x%(start)08X
        mr r3, r31
        mr r4, r29
        mr r5, r28
        bl g_state
bk_out: lmw r26, 0x64(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        blr

g_state:                                # (element, object, settings): its state: the object, settings, flag 0, life
        stw r4, 0x%(st_obj)X(r3)        # full, the magic with state 0
        stw r5, 0x%(st_set)X(r3)
        li r0, 0
        stw r0, 0x%(st_t)X(r3)
        stb r0, 0x%(st_flag)X(r3)
        stb r0, 0x%(st_flag1)X(r3)
        lis r0, 0x%(magic_hi)04X
        ori r0, r0, 0x%(magic_lo)04X
        stw r0, 0x%(st)X(r3)
        b g_life

hitter:                                 # (general point, stage): a damage shape that takes hits (Luigi's Mansion's
        stwu r1, -0x30(r1)              # pillars 0x02D19788: 0x03133A8C(0, 0, 2, 1), the link's damage shapes
        mflr r0                         # 0x03134014, 0x03133E4C): its life, what happens at 0 per frame
        stw r0, 0x34(r1)
        stmw r28, 0x20(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r29, r3
        beq ht_out
        mr r3, r30
        mr r4, r29
        bl g_link
        cmpwi r3, 0
        beq ht_out
        lwz r28, 0x%(l_dmgee)X(r3)      # its damage shapes (0x03142A48's list)
        cmpwi r28, 0
        beq ht_out
        li r3, 0
        li r4, 0
        li r5, 2
        li r6, 1
        bl 0x%(gim_new)08X
        mr. r29, r3
        beq ht_out
        li r4, 0
        mr r5, r28
        bl 0x%(gim_shapes)08X
        mr r3, r29
        li r4, 0
        bl 0x%(start)08X
        mr r3, r31
        mr r4, r29
        mr r5, r31                      # its settings: itself (x life, y frames to come back, z a trigger)
        bl g_state
ht_out: lmw r28, 0x20(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

hurter:                                 # (general point, stage): damage shapes that hurt: the link's attacking
        stwu r1, -0xD0(r1)              # gimmick as StageBase makes it (0x03141D60: 0x03129A90(0, name), then its
        mflr r0                         # +0x37C = 0x0314C454: as_set_attack_data 0x031343CC, 0x03134328, start) with
        stw r0, 0xD4(r1)                # the point's attack (StageBase's own fill 0x0314C218, as the floors)
        stmw r26, 0xB8(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r29, r3
        beq hu_out
        mr r3, r30
        mr r4, r29
        bl g_link
        cmpwi r3, 0
        beq hu_out
        lwz r28, 0x%(l_dmger)X(r3)      # its attacking shapes
        cmpwi r28, 0
        beq hu_out
        li r3, 0
        mr r4, r29
        bl 0x%(link_gimmick)08X
        mr. r27, r3
        beq hu_out
        mr r3, r30
        li r4, 0
        addi r5, r1, 0x20
        bl 0x%(fill)08X                 # the generic attack, then the point's values (as the floors')
        lfs f0, 0x%(ev)X(r31)           # x: the damage
        stfs f0, 0x3C(r1)
        lfs f1, 0x%(ev4)X(r31)          # y: the angle
        bl g_int
        stw r3, 0x44(r1)
        lfs f1, 0x%(ev8)X(r31)          # z: the knockback growth
        bl g_int
        stw r3, 0x48(r1)
        stw r30, 0xA0(r1)               # `_tag_HRK` + its number: x base, y set knockback, z effect
        li r0, 0x%(points)X
        stw r0, 0xA4(r1)
        li r0, 0
        stw r0, 0xA8(r1)
        stw r0, 0xAC(r1)
        addi r3, r1, 0xA0
        lis r4, 0x%(hrk_hi)04X
        ori r4, r4, 0x%(hrk_lo)04X
        lwz r5, 0x%(etag8)X(r31)
        bl g_next
        mr. r26, r3
        beq hu_set
        lfs f1, 0x%(ev)X(r26)
        bl g_int
        stw r3, 0x50(r1)
        lfs f1, 0x%(ev4)X(r26)
        bl g_int
        stw r3, 0x4C(r1)
        lfs f1, 0x%(ev8)X(r26)
        bl g_int
        stb r3, 0x67(r1)
hu_set: mr r3, r27
        li r4, 0
        addi r5, r1, 0x24
        bl 0x%(set_attack)08X
        mr r3, r27
        mr r4, r28
        li r5, 0
        li r6, 0
        bl 0x%(attack_shapes)08X
        mr r3, r27
        li r4, 0
        bl lg_rs27                      # (2.10) kept for the logic, then started
hu_out: lmw r26, 0xB8(r1)
        lwz r0, 0xD4(r1)
        mtlr r0
        addi r1, r1, 0xD0
        blr

faller:                                 # (rectangle element, stage): a falling platform: its link's grounds tell it
        stwu r1, -0x30(r1)              # who lands on them as Mario Maker's donut blocks' ground does (the ground's
        mflr r0                         # callback +0x48 / user +0x4C / on +0x44: 0x0248ADB4 - 0x0248ADD4, the event
        stw r0, 0x34(r1)                # 0 = landed, 0x0248AC34); the per-frame part makes it fall and come back
        stmw r28, 0x20(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r29, r3
        beq fl_out
        mr r3, r30
        mr r4, r29
        bl g_link
        cmpwi r3, 0
        beq fl_out
        lwz r28, 0x%(l_grounds)X(r3)
        cmpwi r28, 0
        beq fl_out
        bl fl_cbp                       # r3 = the callback (position independent)
        lwz r4, 4(r28)
        lwz r5, 8(r28)
        li r6, 1
fl_g:   cmplw r4, r5
        bge fl_st
        lwz r7, 0(r4)
        stw r3, 0x48(r7)
        stw r31, 0x4C(r7)
        stb r6, 0x44(r7)
        addi r4, r4, 4
        b fl_g
fl_st:  mr r3, r31
        mr r4, r30
        bl g_set
        mr r5, r3
        mr r3, r31
        mr r4, r28
        bl g_state
fl_out: lmw r28, 0x20(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr
fl_cbp: mflr r0
        bl fl_cbq
fl_cb:  lbz r0, 0(r3)                   # the ground's callback (event, user): someone landed (event 0) -> its flag
        cmpwi r0, 0
        bnelr
        li r0, 1
        stb r0, 0x%(st_flag)X(r4)
        blr
fl_cbq: mflr r3
        mtlr r0
        blr

g_trig:                                 # (stage, f1 code: kind x 10000 + number; 1 falling platform, 2 breaking
        stwu r1, -0x40(r1)              # platform, 3 damage shape that takes hits): that hazard's flag set
        mflr r0
        stw r0, 0x44(r1)
        stmw r27, 0x2C(r1)
        mr r31, r3
        bl g_int
        li r0, 10000
        divwu r30, r3, r0
        mullw r0, r30, r0
        subf r29, r0, r3
        li r28, 0
        li r6, 1000
        li r7, 4
tg_d:   divwu r4, r29, r6               # its number's four digits: '0001'
        mullw r5, r4, r6
        subf r29, r5, r29
        addi r4, r4, 0x30
        slwi r28, r28, 8
        or r28, r28, r4
        li r5, 10
        divwu r6, r6, r5
        addi r7, r7, -1
        cmpwi r7, 0
        bne tg_d
        stw r31, 0x10(r1)
        li r0, 0x%(shapes)X
        stw r0, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        lis r4, 0x%(fal_hi)04X
        ori r4, r4, 0x%(fal_lo)04X
        cmpwi r30, 1
        beq tg_f
        lis r4, 0x%(brk_hi)04X
        ori r4, r4, 0x%(brk_lo)04X
        cmpwi r30, 2
        beq tg_f
        cmpwi r30, 3
        bne tg_an                       # (2.8) 4: an animation
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        lis r4, 0x%(hit_hi)04X
        ori r4, r4, 0x%(hit_lo)04X
tg_f:   mr r5, r28
        addi r3, r1, 0x10
        bl g_next
        cmpwi r3, 0
        beq tg_out
        li r0, 2                        # (2.8) 2: set off (a falling platform drops at once; the others test non-0)
        stb r0, 0x%(st_flag)X(r3)
tg_out: lmw r27, 0x2C(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

tick:                                   # b from 0x02D1D0E8 (StageBaseCafe's update, its epilogue: r30 the stage, r31
        lwz r11, 0(r30)                 # the result, f31 the frame rate): breaking / falling platforms, damage shapes
        addi r11, r11, -0x%(first)X     # taking hits, each frame
        cmplwi r11, %(n)d
        bge tk_out
        stwu r1, -0x40(r1)
        mflr r0
        stw r0, 0x44(r1)
        stmw r29, 0x34(r1)
        mr r31, r30
        stfs f31, 0x20(r1)
        li r29, 0x%(shapes)X
tk_lst: stw r31, 0x10(r1)
        stw r29, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
tk_l:   addi r3, r1, 0x10
        li r4, 0
        li r5, 0
        bl g_next
        mr. r30, r3
        beq tk_nl
        lwz r0, 0x%(st)X(r30)
        srwi r0, r0, 8
        lis r12, 0x%(magic8_hi)04X
        ori r12, r12, 0x%(magic8_lo)04X
        cmplw r0, r12
        bne tk_l
        lwz r0, 0x%(etag4)X(r30)
        mr r3, r30
        mr r4, r31
        lfs f1, 0x20(r1)
        lis r12, 0x%(fal_hi)04X
        ori r12, r12, 0x%(fal_lo)04X
        cmplw r0, r12
        bne tk_b
        bl t_fal
        b tk_l
tk_b:   lis r12, 0x%(brk_hi)04X           # (only the kinds that set the magic)
        ori r12, r12, 0x%(brk_lo)04X
        cmplw r0, r12
        beq tk_bk
        lis r12, 0x%(hit_hi)04X
        ori r12, r12, 0x%(hit_lo)04X
        cmplw r0, r12
        bne an_tk                       # (2.8) animations
tk_bk:  bl t_brk
        b tk_l
tk_nl:  cmpwi r29, 0x%(points)X
        li r29, 0x%(points)X
        bne tk_lst
        mr r30, r31
        lmw r29, 0x34(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
tk_out: mr r3, r31                      # the displaced word
        b 0x%(uback)08X

t_brk:                                  # (element, stage, f1 frame rate): a breaking platform / a damage shape taking
        stwu r1, -0x40(r1)              # hits: its life off by the damage its gimmick took this frame (0x0313408C) or
        mflr r0                         # by one a hit; at 0 its gimmick off (0x03133DFC), its part gone (or its
        stw r0, 0x44(r1)                # trigger), back after its frames (0x03133DAC, 0x03133E4C)
        stmw r26, 0x28(r1)
        mr r31, r3
        mr r30, r4
        stfs f1, 0x10(r1)
        lwz r29, 0x%(st_obj)X(r31)
        lwz r28, 0x%(st_set)X(r31)
        li r27, 0                       # a damage shape's trigger code (z > 0), else 0
        li r26, 2                       # the frames-to-come-back's index: z, a damage shape's y
        lwz r0, 0x%(etag4)X(r31)
        lis r12, 0x%(hit_hi)04X
        ori r12, r12, 0x%(hit_lo)04X
        cmplw r0, r12
        bne tb_k
        li r26, 1
        cmpwi r28, 0
        beq tb_k
        lwz r27, 0x%(ev8)X(r28)
        cmpwi r27, 0
        bgt tb_k
        li r27, 0
tb_k:   lbz r0, 0x%(st_state)X(r31)
        cmpwi r0, 1
        beq tb_back
        cmpwi r0, 0
        bne tb_out
        lbz r0, 0x%(st_flag)X(r31)      # triggered
        cmpwi r0, 0
        bne tb_brk
        mr r3, r29
        li r4, 0
        bl 0x%(gim_damage)08X
        li r0, 0
        stw r0, 0x14(r1)
        lfs f0, 0x14(r1)
        fcmpu cr0, f1, f0
        ble tb_out
        lfs f12, 0x%(st_v)X(r31)
        cmpwi r28, 0
        beq tb_hit
        lwz r0, 0x%(ev)X(r28)
        cmpwi r0, 0
        ble tb_hit
        fsubs f12, f12, f1              # damage mode
        b tb_left
tb_hit: lis r0, 0x3F80                  # hits mode
        stw r0, 0x14(r1)
        lfs f0, 0x14(r1)
        fsubs f12, f12, f0
tb_left: stfs f12, 0x%(st_v)X(r31)
        li r0, 0
        stw r0, 0x14(r1)
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        bgt tb_out
tb_brk: li r0, 0
        stb r0, 0x%(st_flag)X(r31)
        mr r3, r29
        bl 0x%(gim_off)08X
        cmpwi r27, 0
        beq tb_part
        stw r27, 0x18(r1)
        lfs f1, 0x18(r1)
        mr r3, r30
        bl g_trig
        b tb_ret
tb_part: mr r3, r31
        mr r4, r30
        li r5, 0
        bl g_part
tb_ret: li r0, 0
        stw r0, 0x18(r1)
        lfs f1, 0x18(r1)
        mr r3, r28
        mr r4, r26
        bl g_val
        stfs f1, 0x%(st_t)X(r31)
        lwz r12, 0x%(st_t)X(r31)
        li r0, 2                        # 2: gone for good
        cmpwi r12, 0
        ble tb_st
        li r0, 1
tb_st:  stb r0, 0x%(st_state)X(r31)
        b tb_out
tb_back: lfs f12, 0x%(st_t)X(r31)
        lfs f0, 0x10(r1)
        fsubs f12, f12, f0
        stfs f12, 0x%(st_t)X(r31)
        li r0, 0
        stw r0, 0x14(r1)
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        bgt tb_out
        cmpwi r27, 0
        bne tb_on
        mr r3, r31
        mr r4, r30
        li r5, 1
        bl g_part
tb_on:  mr r3, r29
        bl 0x%(act)08X
        mr r3, r29
        li r4, 0
        bl 0x%(start)08X
        mr r3, r31
        bl g_life
        li r0, 0
        stb r0, 0x%(st_state)X(r31)
        stb r0, 0x%(st_flag)X(r31)
tb_out: lmw r26, 0x28(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr

t_fal:                                  # (element, stage, f1 frame rate): (2.8) a falling platform as Mario Maker's
        stwu r1, -0x70(r1)              # donut block's update 0x0248B000 does it, with the donut's own values
        mflr r0                         # (MarioMaker_f_stdat.bin, stage +0x1140: stage_gimmicks.DONUT): stood on,
        stw r0, 0x74(r1)                # it counts its delay (x, 60) and shakes; then a pause (shake x 0.5) and it
        stmw r27, 0x5C(r1)              # falls: a t^2 / 2 to its top speed (z, 1.0), then the top speed a frame;
        mr r31, r3                      # gone at y -200 (0x1006451C), back after y frames. The rectangle's values,
        mr r30, r4                      # read at the setup, then hold its rest: the first ground's y (+0xF0), the
        stfs f1, 0x10(r1)               # model's place (+0xF4..). +0x30: time stood / pause / fall time / return,
        lwz r29, 0x%(st_obj)X(r31)      # +0x34 shake left, +0x3C stood since the last frame (2: set off), +0x3D
        lwz r28, 0x%(st_set)X(r31)      # stood the frame before, +0x3E its rest read
        bl g_name
        mr r4, r3
        mr r3, r30
        bl 0x%(model)08X
        mr r27, r3                      # its model, or 0
        li r0, 0
        stw r0, 0x14(r1)                # 0.0 at 0x14
        stw r0, 0x24(r1)                # how far it fell (0x24)
        lbz r0, 0x3E(r31)
        cmpwi r0, 0
        bne tf_go
        li r0, 1
        stb r0, 0x3E(r31)
        li r0, 0
        stw r0, 0x%(st_v)X(r31)
        lwz r3, 4(r29)                  # its rest: its first ground's y, its model's place (0x031592A4's +0xD0..)
        lwz r4, 8(r29)
        cmplw r3, r4
        bge tf_r1
        lwz r3, 0(r3)
        lwz r0, 8(r3)
        stw r0, 0x%(ev)X(r31)
tf_r1:  cmpwi r27, 0
        beq tf_go
        lwz r0, 0xD0(r27)
        stw r0, 0x%(ev4)X(r31)
        lwz r0, 0xD4(r27)
        stw r0, 0x%(ev8)X(r31)
        lwz r0, 0xD8(r27)
        stw r0, 0x%(ev12)X(r31)
tf_go:  lbz r0, 0x%(st_state)X(r31)
        cmpwi r0, 0
        beq tf_wait
        cmpwi r0, 1
        beq tf_pause
        cmpwi r0, 2
        beq tf_fall
        cmpwi r0, 3
        beq tf_gone
        b tf_out
tf_wait: lbz r5, 0x%(st_flag)X(r31)     # stood on since the last frame (its grounds' callback; 2: set off)
        lbz r6, 0x%(st_flag1)X(r31)
        li r0, 0
        stb r0, 0x%(st_flag)X(r31)      # cleared each frame, as the donut's +0x38 (0x0248B5A4)
        stb r5, 0x%(st_flag1)X(r31)
        cmpwi r5, 0
        beq tf_shk
        cmpwi r5, 2
        beq tf_drop
        cmpwi r6, 0                     # a fresh landing: it shakes (0x0248B118)
        bne tf_w1
        %(dshake_f0)s
        stfs f0, 0x%(st_v)X(r31)
tf_w1:  lfs f0, 0x%(st_t)X(r31)         # its delay, counted while it is stood on (0x0248B0B8)
        lfs f12, 0x10(r1)
        fadds f0, f0, f12
        stfs f0, 0x%(st_t)X(r31)
        stfs f0, 0x18(r1)
        %(ddelay_f1)s
        mr r3, r28
        li r4, 0
        bl g_val                        # x: the delay (the donut's 60)
        lfs f0, 0x18(r1)
        fcmpu cr0, f0, f1
        blt tf_shk
tf_drop: li r0, 1                       # its end: shaking again, a pause of the shake x 0.5 (0x0248B0CC)
        stb r0, 0x%(st_state)X(r31)
        %(dshake_f0)s
        stfs f0, 0x%(st_v)X(r31)
        %(dpause_f0)s
        stfs f0, 0x%(st_t)X(r31)
        b tf_shk
tf_pause: lfs f12, 0x%(st_t)X(r31)      # the pause (0x0248B14C)
        lfs f0, 0x10(r1)
        fsubs f12, f12, f0
        stfs f12, 0x%(st_t)X(r31)
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        bgt tf_shk
        li r0, 2
        stb r0, 0x%(st_state)X(r31)
        li r0, 0
        stw r0, 0x%(st_t)X(r31)
        b tf_shk
tf_fall: lfs f12, 0x%(st_t)X(r31)       # falling (0x0248B1D4): t += rate; a t^2 / 2 while t < top / a, then
        lfs f0, 0x10(r1)                # a T^2 / 2 + (t - T) top
        fadds f12, f12, f0
        stfs f12, 0x%(st_t)X(r31)
        %(dtop_f1)s
        mr r3, r28
        li r4, 2
        bl g_val                        # z: its top speed (the donut's 1.0)
        %(daccel_f13)s
        fdivs f2, f1, f13
        lfs f12, 0x%(st_t)X(r31)
        fcmpu cr0, f12, f2
        bgt tf_f2
        fmuls f3, f13, f12
        fmuls f3, f3, f12
        b tf_f3
tf_f2:  fmuls f3, f13, f2
        fmuls f3, f3, f2
        fsubs f4, f12, f2
        fmuls f4, f4, f1
        fadds f3, f3, f4
        fadds f3, f3, f4
tf_f3:  %(half_f4)s
        fmuls f3, f3, f4
        stfs f3, 0x24(r1)               # how far it fell
        lfs f13, 0x%(ev)X(r31)
        fsubs f13, f13, f3              # where its first ground goes
        stfs f13, 0x1C(r1)
        lwz r3, 4(r29)
        lwz r4, 8(r29)
        cmplw r3, r4
        bge tf_f4
        lwz r3, 0(r3)
        lfs f0, 8(r3)
        fsubs f1, f13, f0
        mr r3, r29
        bl g_move
tf_f4:  lfs f13, 0x1C(r1)
        %(fm200)s
        fcmpu cr0, f13, f0
        bgt tf_shk
        mr r3, r29                      # gone: grounds off, model hidden and back at its place
        li r4, 1
        bl 0x%(onoff)08X
        mr r3, r27
        li r4, 0
        bl g_vis
        cmpwi r27, 0
        beq tf_o1
        lfs f1, 0x%(ev4)X(r31)
        lfs f2, 0x%(ev8)X(r31)
        lfs f3, 0x%(ev12)X(r31)
        mr r3, r27
        bl 0x%(model_pos)08X
tf_o1:  %(f300)s
        mr r3, r28
        li r4, 1
        bl g_val                        # y: frames to come back, 0 never
        stfs f1, 0x%(st_t)X(r31)
        lwz r12, 0x%(st_t)X(r31)
        li r0, 4
        cmpwi r12, 0
        ble tf_o2
        li r0, 3
tf_o2:  stb r0, 0x%(st_state)X(r31)
        b tf_out
tf_gone: lfs f12, 0x%(st_t)X(r31)
        lfs f0, 0x10(r1)
        fsubs f12, f12, f0
        stfs f12, 0x%(st_t)X(r31)
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        bgt tf_out
        lwz r3, 4(r29)                  # back at its rest, grounds on, model shown
        lwz r4, 8(r29)
        cmplw r3, r4
        bge tf_g1
        lwz r3, 0(r3)
        lfs f0, 8(r3)
        lfs f1, 0x%(ev)X(r31)
        fsubs f1, f1, f0
        mr r3, r29
        bl g_move
tf_g1:  mr r3, r29
        li r4, 0
        bl 0x%(onoff)08X
        mr r3, r27
        li r4, 1
        bl g_vis
        li r0, 0
        stb r0, 0x%(st_state)X(r31)
        stb r0, 0x%(st_flag)X(r31)
        stb r0, 0x%(st_flag1)X(r31)
        stw r0, 0x%(st_t)X(r31)
        stw r0, 0x%(st_v)X(r31)
        b tf_out
tf_shk: cmpwi r27, 0                    # the model: at its place less the fall, shaken in x (0x0248B404: while
        beq tf_out                      # the shake lasts, sin(2 pi fmod(shake - left, period) / period) x
        lfs f1, 0x%(ev4)X(r31)          # amplitude / 2)
        stfs f1, 0x18(r1)
        lfs f12, 0x%(st_v)X(r31)
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        ble tf_s9
        lfs f0, 0x10(r1)
        fsubs f12, f12, f0
        lfs f0, 0x14(r1)
        fcmpu cr0, f12, f0
        bgt tf_s1
        fmr f12, f0
tf_s1:  stfs f12, 0x%(st_v)X(r31)
        ble tf_s9
        %(dshake_f1)s
        fsubs f1, f1, f12               # its time shaking
        %(dperiod_f2)s
        bl 0x%(fmod)08X
        %(dphase_f0)s
        fmuls f1, f1, f0
        bl 0x%(sin)08X
        %(damp_f0)s
        fmuls f1, f1, f0
        lfs f0, 0x18(r1)
        fadds f1, f0, f1
        stfs f1, 0x18(r1)
tf_s9:  lfs f1, 0x18(r1)
        lfs f2, 0x%(ev8)X(r31)
        lfs f0, 0x24(r1)
        fsubs f2, f2, f0
        lfs f3, 0x%(ev12)X(r31)
        mr r3, r27
        bl 0x%(model_pos)08X
tf_out: lmw r27, 0x5C(r1)
        lwz r0, 0x74(r1)
        mtlr r0
        addi r1, r1, 0x70
        blr
'''


def params(d):
    """the immediates the source uses (d: the shared substitutions); returns d updated"""
    d.update(half_f1=fimm('f1', 0.5, 0x4C), half_f0=fimm('f0', 0.5, 0x58), half_f0b=fimm('f0', 0.5, 0x20), f180=fimm('f0', 180.0, 0x50),
             two_f6=fimm('f6', 2.0, 0x5C), f80=fimm('f1', 80.0, 0x160), f100=fimm('f1', 100.0, 0x160),
             f240=fimm('f1', 240.0, 0x160), fmanual=fimm('f1', 36000.0, 0x164),
             f30=fimm('f1', 30.0, 0x18), accel_f12=fimm('f12', 0.1, 0x18), f3=fimm('f1', 3.0, 0x1C),
             fm200=fimm('f0', -200.0, 0x20), f400=fimm('f0', 400.0, 0x20), f300=fimm('f1', 300.0, 0x18))
    # (2.8) Mario Maker's donut block's own values (stage_gimmicks.DONUT: MarioMaker_f_stdat.bin, read in the game's code)
    import math
    from .stage_gimmicks import DONUT as DN
    d.update(ddelay_f1=fimm('f1', DN['delay'], 0x20), dshake_f0=fimm('f0', DN['shake'], 0x20),
             dshake_f1=fimm('f1', DN['shake'], 0x20), dpause_f0=fimm('f0', DN['shake'] * 0.5, 0x20),
             dtop_f1=fimm('f1', DN['topspeed'], 0x20), daccel_f13=fimm('f13', DN['accel'], 0x20),
             half_f4=fimm('f4', 0.5, 0x20), dperiod_f2=fimm('f2', DN['period'], 0x20),
             dphase_f0=fimm('f0', 2.0 * math.pi / DN['period'], 0x20), damp_f0=fimm('f0', DN['amplitude'] * 0.5, 0x20),
             fmod=0x04ADE768, sin=0x033724E0)
    # the barrel's suffixes and Kongo Jungle 64's data (0x5C bytes at r1 + 0x10 -> barrel +0xA0..+0xFB)
    sfx = []
    for off, ws in ((0x80, (0x5F696E5F, 0x73657400)), (0x88, (0x5F736574, 0)), (0x90, (0x5F6D6F76, 0x655F7365,
                                                                                         0x74000000))):
        for i, w in enumerate(ws):
            sfx.append(wimm(w, off + 4 * i))
    d['sfx'] = '\n        '.join(sfx)
    bp = []
    vals = {0x00: fbits(5.0), 0x04: fbits(0.075), 0x08: fbits(0.025), 0x0C: fbits(0.25), 0x10: 0, 0x14: 0x000A0000,
            0x20: 0, 0x24: 0, 0x28: 0, 0x30: 0, 0x34: 0, 0x38: 0, 0x3C: fbits(4.0), 0x44: fbits(100.0), 0x48: 0,
            0x50: 0, 0x54: fbits(1.5), 0x58: fbits(1.0)}
    for k, v in sorted(vals.items()):
        bp.append(wimm(v, 0x10 + k))
    d['bparams'] = '\n        '.join(bp)
    return d
