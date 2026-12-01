"""(2.8) The assembly of the stage animations' events (stage_gimmicks.py's docstring has the research): a stage part's
animation that plays once, or waits for an event (after a time, a fighter touching an area or landing on a platform, a
1.8 hazard set off, another animation's end), with the game's own model calls (Kongo Jungle 64's barrel's one-shot
model: 0x023EEA78 - 0x023EEABC at its set-up, 0x023EE8B0 - 0x023EE950 when it fires). Appended after 2.7's code in the
same part; 2.7's code reaches it through four words (hz_rect's and hz_point's last `blr`, the tick's and g_trig's last
`bne`), so nothing of 2.6 / 2.7 moves."""

SOURCE = '''
an_rect:                                # (2.8) (rectangle element, stage): an area telling who touches it
        lwz r0, 0x%(etag4)X(r3)
        lis r12, 0x%(are_hi)04X
        ori r12, r12, 0x%(are_lo)04X
        cmplw r0, r12
        beq sensor
        b xr_rect                       # (2.9) past 2.8's

an_point:                               # (2.8) (general point, stage): animations, platforms telling who lands
        lwz r0, 0x%(etag4)X(r3)
        lis r12, 0x%(anm_hi)04X
        ori r12, r12, 0x%(anm_lo)04X
        cmplw r0, r12
        beq anim
        lis r12, 0x%(stp_hi)04X
        ori r12, r12, 0x%(stp_lo)04X
        cmplw r0, r12
        beq stepper
        b xr_point                      # (2.9) past 2.8's: the tornado

sensor:                                 # (rectangle element, stage): Port Town Aero Dive's machines' area (0x02560BE4:
        stwu r1, -0x50(r1)              # a GconArea with water data that is off: short 0 (0x02560C18), the rest 0;
        mflr r0                         # 0x0312893C), who touches it then read with 0x03128B08 / 0x03128C0C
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
        li r0, 0
        sth r0, 0x20(r1)                # water off
        sth r0, 0x22(r1)
        stw r0, 0x24(r1)
        stw r0, 0x28(r1)
        stw r0, 0x2C(r1)
        li r3, 0
        li r4, 0
        li r5, 0
        %(area)s
        mr. r30, r3
        beq se_out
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
        mr r3, r31
        mr r4, r30
        li r5, 0
        bl g_state                      # its state: the area (+0x2C)
se_out: lmw r30, 0x48(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr

stepper:                                # (general point, stage): the link's grounds tell it who lands on them, as a
        stwu r1, -0x20(r1)              # falling platform's do (the donut block's callback, fl_cb: its flag +0x3C)
        mflr r0
        stw r0, 0x24(r1)
        stmw r30, 0x18(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r4, r3
        beq st_out
        mr r3, r30
        bl g_link
        cmpwi r3, 0
        beq st_out
        lwz r30, 0x%(l_grounds)X(r3)
        cmpwi r30, 0
        beq st_out
        bl fl_cbp                       # r3 = the callback (position independent)
        lwz r4, 4(r30)
        lwz r5, 8(r30)
        li r6, 1
st_g:   cmplw r4, r5
        bge st_st
        lwz r7, 0(r4)
        stw r3, 0x48(r7)
        stw r31, 0x4C(r7)
        stb r6, 0x44(r7)
        addi r4, r4, 4
        b st_g
st_st:  mr r3, r31
        mr r4, r30
        li r5, 0
        bl g_state
st_out: lmw r30, 0x18(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
        blr

anim:                                   # (general point `_tag_ANMnnnn_FOLDER`, stage): x the event (0 the match's
        stwu r1, -0x30(r1)              # start, 1 after y seconds, 2 a fighter touches area y, 3 a fighter lands on
        mflr r0                         # platform y, 4 the 1.8 hazard of code y set off, 5 animation y ended), z 1:
        stw r0, 0x34(r1)                # once. The model's calls are Kongo Jungle 64's barrel's (0x023EEA78..)
        stmw r29, 0x24(r1)
        mr r31, r3
        mr r30, r4
        bl g_name
        mr. r4, r3
        beq an_out
        mr r3, r30
        bl 0x%(model)08X
        mr. r29, r3
        beq an_out
        mr r3, r31
        mr r4, r29
        mr r5, r31
        bl g_state                      # its state: the model (+0x2C), its settings itself
        lfs f1, 0x%(ev8)X(r31)          # z: once
        bl g_int
        andi. r0, r3, 1
        beq an_ev
        mr r3, r29
        li r4, 0
        bl 0x%(mat_end)08X              # its materials stop at their end (0x031593D8, index 0)
        mr r3, r29
        bl 0x%(bone_end)08X             # its bones stop at their end (0x0315949C)
        mr r3, r29
        bl 0x%(mat_loop_off)08X         # its materials' loop off (0x03159364)
        mr r3, r29
        bl 0x%(bone_loop_off)08X        # its bones' loop off (0x03159458)
an_ev:  lfs f1, 0x%(ev)X(r31)           # x: the event
        bl g_int
        li r0, 2                        # 0: playing from the match's start, as every part does
        cmpwi r3, 0
        beq an_st
        mr r3, r29
        bl 0x%(mat_stop)08X             # waiting: its materials stopped (0x03159060)
        lwz r0, 0x118(r29)
        oris r0, r0, 0x8000             # and its bones (the model's update 0x03158E24 skips it)
        stw r0, 0x118(r29)
        li r0, 1
an_st:  stb r0, 0x%(st_state)X(r31)
an_out: lmw r29, 0x24(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

a_find:                                 # (stage, '_XYZ', number, list offset) -> the element `_tag_XYZnnnn...`, or 0
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stw r3, 0x10(r1)
        stw r6, 0x14(r1)
        li r0, 0
        stw r0, 0x18(r1)
        stw r0, 0x1C(r1)
        li r10, 4                       # the number's four digits ('0001')
        li r6, 1000
        li r7, 0
af_d:   divwu r8, r5, r6
        mullw r9, r8, r6
        subf r5, r9, r5
        addi r8, r8, 0x30
        slwi r7, r7, 8
        or r7, r7, r8
        li r8, 10
        divwu r6, r6, r8
        addi r10, r10, -1
        cmpwi r10, 0
        bne af_d
        mr r5, r7
        addi r3, r1, 0x10
        bl g_next
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

an_tk:  lis r12, 0x%(anm_hi)04X         # (2.8) the tick's elements: an animation
        ori r12, r12, 0x%(anm_lo)04X
        cmplw r0, r12
        bne xr_tk                       # (2.9) past 2.8's: platform points, the tornado
        bl t_anim2                      # (2.9) 2.8's t_anim with restarts and the item area event
        b tk_l

tg_an:  cmpwi r30, 4                    # (2.8) g_trig's kind 4: an animation (_tag_ANM, a general point): its flag
        bne tg_out
        li r0, 0x%(points)X
        stw r0, 0x14(r1)
        lis r4, 0x%(anm_hi)04X
        ori r4, r4, 0x%(anm_lo)04X
        b tg_f

t_anim:                                 # (element, stage, f1 frame rate): an animation waiting for its event, or
        stwu r1, -0x40(r1)              # playing once (ended when the game stops it at its end)
        mflr r0
        stw r0, 0x44(r1)
        stmw r26, 0x28(r1)
        mr r31, r3
        mr r30, r4
        lwz r29, 0x%(st_obj)X(r31)      # its model
        lbz r0, 0x%(st_state)X(r31)
        cmpwi r0, 2
        beq ta_play
        cmpwi r0, 1
        bne ta_out
        lbz r0, 0x%(st_flag)X(r31)      # set off by a hazard's trigger (4 x 10000 + its number: g_trig)
        cmpwi r0, 0
        bne ta_go
        lfs f0, 0x%(st_t)X(r31)         # how long it has waited
        fadds f0, f0, f1
        stfs f0, 0x%(st_t)X(r31)
        lfs f1, 0x%(ev)X(r31)           # x: the event
        bl g_int
        mr r28, r3
        lfs f1, 0x%(ev4)X(r31)          # y: its value
        cmpwi r28, 1
        bne ta_2
        %(f60)s
        fmuls f1, f1, f0                # 1: after y seconds (60 frames a second)
        lfs f0, 0x%(st_t)X(r31)
        fcmpu cr0, f0, f1
        bge ta_go
        b ta_out
ta_2:   bl g_int
        mr r5, r3                       # the area's / platform's / animation's number, or the hazard's code
        mr r3, r30
        cmpwi r28, 2
        bne ta_3
        lis r4, 0x%(are_hi)04X          # 2: a fighter touches area y (_tag_AREnnnn)
        ori r4, r4, 0x%(are_lo)04X
        li r6, 0x%(shapes)X
        bl a_find
        cmpwi r3, 0
        beq ta_out
        lwz r28, 0x%(st_obj)X(r3)       # its area: who touches it (Port Town Aero Dive's machines' 0x02560914)
        cmpwi r28, 0
        beq ta_out
        mr r3, r28
        bl 0x%(contacts)08X
        mr. r27, r3
        ble ta_out
        li r26, 0
ta_a:   mr r3, r28
        mr r4, r26
        bl 0x%(contact_fighter)08X      # a fighter's entry, or -1
        cmpwi r3, -1
        bne ta_go
        addi r26, r26, 1
        cmplw r26, r27
        blt ta_a
        b ta_out
ta_3:   cmpwi r28, 3
        bne ta_4
        lis r4, 0x%(stp_hi)04X          # 3: a fighter lands on platform y (_tag_STPnnnn: its grounds' callback)
        ori r4, r4, 0x%(stp_lo)04X
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq ta_out
        lbz r0, 0x%(st_flag)X(r3)
        cmpwi r0, 0
        bne ta_go
        b ta_out
ta_4:   cmpwi r28, 4
        bne ta_5
        li r0, 10000                    # 4: the 1.8 hazard of code y (kind x 10000 + number) set off
        divwu r7, r5, r0
        mullw r0, r7, r0
        subf r5, r0, r5
        li r6, 0x%(shapes)X
        lis r4, 0x%(fal_hi)04X
        ori r4, r4, 0x%(fal_lo)04X
        cmpwi r7, 1
        beq ta_h
        lis r4, 0x%(brk_hi)04X
        ori r4, r4, 0x%(brk_lo)04X
        cmpwi r7, 2
        beq ta_h
        cmpwi r7, 3
        bne ta_out
        li r6, 0x%(points)X
        lis r4, 0x%(hit_hi)04X
        ori r4, r4, 0x%(hit_lo)04X
ta_h:   bl a_find
        cmpwi r3, 0
        beq ta_out
        lwz r0, 0x%(st)X(r3)            # its state: 0 at rest; landed on / broken: not 0
        srwi r12, r0, 8
        lis r11, 0x%(magic8_hi)04X
        ori r11, r11, 0x%(magic8_lo)04X
        cmplw r12, r11
        bne ta_out
        andi. r0, r0, 0xFF
        bne ta_go
        lbz r0, 0x%(st_flag)X(r3)       # or set off this frame
        cmpwi r0, 0
        bne ta_go
        b ta_out
ta_5:   cmpwi r28, 5
        bne ta_out
        lis r4, 0x%(anm_hi)04X          # 5: animation y ended
        ori r4, r4, 0x%(anm_lo)04X
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq ta_out
        lbz r0, 0x%(st_state)X(r3)
        cmpwi r0, 3
        bne ta_out
ta_go:  li r0, 2                        # started: as Kongo Jungle 64's barrel fires (0x023EE8B0 - 0x023EE950)
        stb r0, 0x%(st_state)X(r31)
        li r0, 0
        stw r0, 0x10(r1)
        lfs f1, 0x10(r1)
        mr r3, r29
        li r4, 1
        bl 0x%(mat_frame)08X            # its materials from frame 0 (0x0315871C)
        lfs f1, 0x10(r1)
        mr r3, r29
        li r4, 1
        bl 0x%(bone_frame)08X           # its bones from frame 0, posed (0x031593FC)
        mr r3, r29
        bl 0x%(mat_play)08X             # its materials played (0x031592B4)
        lwz r0, 0x118(r29)
        clrlwi r0, r0, 1                # its bones played
        stw r0, 0x118(r29)
        b ta_out
ta_play: lfs f1, 0x%(ev8)X(r31)         # playing once: ended when the game stopped it at its end (the model's
        bl g_int                        # update 0x03158E24: +0x118 bit 0x80000000; a model without bones: its
        andi. r0, r3, 1                 # materials', 0x40000000, 0x031591B0)
        beq ta_out
        lwz r0, 0x118(r29)
        lwz r12, 0x%(skel)X(r29)
        cmpwi r12, 0
        bne ta_p1
        slwi r0, r0, 1
ta_p1:  cmpwi r0, 0
        bge ta_out
        li r0, 3
        stb r0, 0x%(st_state)X(r31)
ta_out: lmw r26, 0x28(r1)
        lwz r0, 0x44(r1)
        mtlr r0
        addi r1, r1, 0x40
        blr
'''

# the game's model calls (v288; stage_gimmicks.py's docstring)
MAT_END = 0x031593D8             # (model, index): its material animation stops at its end (+0x118 0x08000000, +0x110)
BONE_END = 0x0315949C            # (model): its bone animation stops at its end (+0x118 0x04000000)
MAT_LOOP_OFF = 0x03159364        # (model): its materials' loop off (+0xFD 0)
BONE_LOOP_OFF = 0x03159458       # (model): its bones' loop off (player +0x36, model +0xFC 0)
MAT_STOP = 0x03159060            # (model): its materials stopped (+0x118 0x40000000, speed 0)
MAT_FRAME = 0x0315871C           # (model, 1, f1): its materials' frame
BONE_FRAME = 0x031593FC          # (model, 1, f1): its bones' frame, posed
MAT_PLAY = 0x031592B4            # (model): its materials played (0x40000000 cleared)
CONTACTS = 0x03128B08            # (GconArea) -> the objects touching its area (module +0x1FC)
CONTACT_FIGHTER = 0x03128C0C     # (GconArea, i) -> the i-th one's fighter entry, or -1
M_SKEL = 0xF4


def params(d):
    from .stage_hazards_asm import fimm
    d.update(mat_end=MAT_END, bone_end=BONE_END, mat_loop_off=MAT_LOOP_OFF, bone_loop_off=BONE_LOOP_OFF,
             mat_stop=MAT_STOP, mat_frame=MAT_FRAME, bone_frame=BONE_FRAME, mat_play=MAT_PLAY, contacts=CONTACTS,
             contact_fighter=CONTACT_FIGHTER, skel=M_SKEL, f60=fimm('f0', 60.0, 0x10))
    return d
