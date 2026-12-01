"""(2.9) The assembly of the stage gimmicks' third half (stage_gimmicks.py's docstring has the research): Hyrule Castle
64's tornado (its own classes: the manager 0x023E9170 / 0x023EA54C / 0x023E7FD8 and the twister 0x023E8C94), animation
events that restart, the item area event. It sits in the same part at +0x2000 (2.8 filled the part's first 0x2000
bytes to 0x1FB0: the part grew to 0x3000 and nothing of 2.6 - 2.8 moved); 2.8's code reaches it through four words
(an_rect's and an_point's last `blr`, an_tk's `bne tk_l` and its `bl t_anim`)."""

SOURCE = '''
xr_rect:                                # (2.9) rectangles past 2.8's: none
        blr

xr_point:                               # (2.9) (general point, stage): the tornado's first values point _tag_TWV0001
        lwz r0, 0x%(etag4)X(r3)
        lis r12, 0x%(twv_hi)04X
        ori r12, r12, 0x%(twv_lo)04X
        cmplw r0, r12
        bne lg_point                    # (2.10) past the tornado: the logic
        lwz r0, 0x%(etag8)X(r3)
        lis r12, 0x3030
        ori r12, r12, 0x3031
        cmplw r0, r12
        bnelr
        b tornado

xr_tk:  lis r12, 0x%(stp_hi)04X         # (2.9) the tick's elements past 2.8's: platform points, the tornado
        ori r12, r12, 0x%(stp_lo)04X
        cmplw r0, r12
        bne xt_tw
        bl t_stp
        b tk_l
xt_tw:  lis r12, 0x%(twv_hi)04X
        ori r12, r12, 0x%(twv_lo)04X
        cmplw r0, r12
        bne lg_tk                       # (2.10) past the tornado: the logic
        bl t_tw
        b tk_l

t_stp:                                  # (element): a platform's landing flag (+0x3C, set by the grounds' callback)
        lbz r0, 0x%(st_flag)X(r3)       # kept a frame in +0x3D, so a reader sees a landing whatever the order
        stb r0, 0x%(st_flag1)X(r3)
        li r0, 0
        stb r0, 0x%(st_flag)X(r3)
        blr

t_tw:                                   # (element, stage, f1 frame rate): Hyrule Castle 64's tornado manager's
        lwz r3, 0x%(st_obj)X(r3)        # update (0x023EA54C, as Hyrule's stage update 0x023EAAD8 calls it after the
        cmpwi r3, 0                     # generic update)
        beqlr
        stwu r1, -0x10(r1)
        mflr r0
        stw r0, 0x14(r1)
        %(tw_update)s
        lwz r0, 0x14(r1)
        mtlr r0
        addi r1, r1, 0x10
        blr

tornado:                                # (point _tag_TWV0001, stage): Hyrule Castle 64's tornado: its params block (as
        stwu r1, -0x60(r1)              # its stdat makes it at stage +0x1144: 0x023E7DFC / 0x023E7DA4) from the
        mflr r0                         # points, then its manager (0x023E9170(0, stage, params, [stage +0xFF0]): its
        stw r0, 0x64(r1)                # path, models dyr_twister_set / stc_twister_p_set / stc_twister_stone_set,
        stmw r24, 0x40(r1)              # its twister 0x023E8C94 (event area 0x1F), its timers)
        mr r31, r3
        mr r30, r4
        li r3, 0x%(tw_size)X
        bl 0x%(new)08X
        mr. r29, r3
        beq tw_out
        li r0, 0
        li r5, 0
tw_z:   stwx r0, r29, r5
        addi r5, r5, 4
        cmpwi r5, 0x%(tw_size)X
        blt tw_z
        addi r28, r29, 0x%(tw_segs)X    # its path: up to 4 segments of 0x18 bytes (vector +0x08 count / +0x0C data)
        stw r28, 0xC(r29)
        addi r27, r29, 0x%(tw_shape)X   # its catch area: 3 points (vector +0x1C count / +0x20 data)
        stw r27, 0x20(r29)
        li r0, 3
        stw r0, 0x1C(r29)
        li r26, 1                       # the values: _tag_TWV0001 .. _TWV0010, x / y / z each, in order: the
tw_v:   mr r3, r30                      # stdat's 22 words (+0x28 ..), then the catch area's 3 points
        lis r4, 0x%(twv_hi)04X
        ori r4, r4, 0x%(twv_lo)04X
        mr r5, r26
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq tw_vn
        addi r25, r26, -1
        mulli r25, r25, 3
        li r24, 0
tw_vj:  slwi r0, r24, 2
        add r12, r3, r0
        lfs f0, 0x%(ev)X(r12)
        add r0, r25, r24
        cmpwi r0, 22
        bge tw_vs
        slwi r0, r0, 2
        add r12, r29, r0
        stfs f0, 0x28(r12)
        b tw_vk
tw_vs:  cmpwi r0, 28
        bge tw_vk
        mr r12, r0
        addi r12, r12, -22
        slwi r12, r12, 2
        stfsx f0, r27, r12
tw_vk:  addi r24, r24, 1
        cmpwi r24, 3
        blt tw_vj
tw_vn:  addi r26, r26, 1
        cmpwi r26, 10
        ble tw_v
        li r26, 1                       # its path: _tag_TWA000k (x0, y0, the segment's own angle) and _tag_TWB000k
        li r25, 0                       # (x1, y1, its last value), k = 1 .. 4
tw_s:   mr r3, r30
        lis r4, 0x%(twa_hi)04X
        ori r4, r4, 0x%(twa_lo)04X
        mr r5, r26
        li r6, 0x%(points)X
        bl a_find
        mr. r24, r3
        beq tw_sn
        mr r3, r30
        lis r4, 0x%(twb_hi)04X
        ori r4, r4, 0x%(twb_lo)04X
        mr r5, r26
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq tw_sn
        mulli r12, r25, 0x18
        add r12, r28, r12
        lfs f0, 0x%(ev)X(r24)
        stfs f0, 0(r12)
        lfs f0, 0x%(ev4)X(r24)
        stfs f0, 4(r12)
        lfs f0, 0x%(ev)X(r3)
        stfs f0, 8(r12)
        lfs f0, 0x%(ev4)X(r3)
        stfs f0, 0xC(r12)
        lfs f0, 0x%(ev8)X(r24)
        stfs f0, 0x10(r12)
        lfs f0, 0x%(ev8)X(r3)
        stfs f0, 0x14(r12)
        addi r25, r25, 1
tw_sn:  addi r26, r26, 1
        cmpwi r26, 4
        ble tw_s
        cmpwi r25, 0
        beq tw_del                      # no path: no tornado
        stw r25, 8(r29)
        li r3, 0
        mr r4, r30
        mr r5, r29
        lwz r6, 0x%(sound)X(r30)        # the stage's sound object (Hyrule's [stage +0xFF0], 0x023E95D8)
        %(tw_new)s
        mr. r28, r3
        beq tw_del
        mr r3, r31
        mr r4, r28
        li r5, 0
        bl g_state                      # its state: the manager (+0x2C), the params block (+0x30)
        stw r29, 0x%(st_t)X(r31)
        b tw_out
tw_del: mr r3, r29
        bl 0x%(delete)08X
tw_out: lmw r24, 0x40(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        blr

teardown:                               # b from 0x02D1A72C (StageBaseCafe's destructor 0x02D1A6E8, before StageBase's
        lwz r11, 0(r31)                 # 0x03141020: r31 the stage, its lvd files still loaded): the tornado's
        addi r11, r11, -0x%(first)X     # manager deleted as Hyrule's destructor does (0x023E80B8: 0x023E7FD8(manager,
        cmplwi r11, %(n)d               # 3): its twister, models, path, camera object), then its params block
        bge td_out
        stwu r1, -0x20(r1)
        mflr r0
        stw r0, 0x24(r1)
        stw r30, 0x18(r1)
        mr r3, r31
        lis r4, 0x%(twv_hi)04X
        ori r4, r4, 0x%(twv_lo)04X
        li r5, 1
        li r6, 0x%(points)X
        bl a_find
        mr. r30, r3
        beq td_end
        lwz r0, 0x%(st)X(r30)
        srwi r0, r0, 8
        lis r12, 0x%(magic8_hi)04X
        ori r12, r12, 0x%(magic8_lo)04X
        cmplw r0, r12
        bne td_end
        lwz r3, 0x%(st_obj)X(r30)
        cmpwi r3, 0
        beq td_p
        li r4, 3
        %(tw_delete)s
td_p:   lwz r3, 0x%(st_t)X(r30)
        bl 0x%(delete)08X
        li r0, 0
        stw r0, 0x%(st)X(r30)
        stw r0, 0x%(st_obj)X(r30)
        stw r0, 0x%(st_t)X(r30)
td_end: lwz r30, 0x18(r1)
        lwz r0, 0x24(r1)
        mtlr r0
        addi r1, r1, 0x20
td_out: mr r3, r31                      # the displaced word
        b 0x%(td_back)08X

fk_a:   lwz r0, 0(r8)                   # b from 0x02E5A044: the fighter's tornado status (0x02E59F40) reads the stage's
        cmplwi r0, 0x%(first)X          # kind to hold the fighter the Hyrule Castle 64 way (0x02E5A054 cmpwi r0, 0x74):
        blt fka_b                       # the stage clones read as Hyrule Castle 64 (0x74)
        cmplwi r0, 0x%(last)X
        bge fka_b
        li r0, 0x74
fka_b:  b 0x%(fka_back)08X

fk_b:   lwz r8, 0(r9)                   # b from 0x02E5A6E0 (its release: status 0x2E on Hyrule Castle 64, 0xD3
        cmplwi r8, 0x%(first)X          # elsewhere: 0x02E5A6EC)
        blt fkb_b
        cmplwi r8, 0x%(last)X
        bge fkb_b
        li r8, 0x74
fkb_b:  b 0x%(fkb_back)08X

fk_c:   lwz r6, 0(r6)                   # b from 0x02E5A86C (0x02E5A878)
        cmplwi r6, 0x%(first)X
        blt fkc_b
        cmplwi r6, 0x%(last)X
        bge fkc_b
        li r6, 0x74
fkc_b:  b 0x%(fkc_back)08X

a_level:                                # (2.9) (element, stage, x the event) -> r3 1 when the event's condition holds
        stwu r1, -0x60(r1)              # now (a fighter / an item touches area y, a fighter on platform y, hazard y
        mflr r0                         # set off, animation y ended), else 0
        stw r0, 0x64(r1)
        stmw r26, 0x48(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        lfs f1, 0x%(ev4)X(r31)          # y: its value
        bl g_int
        mr r5, r3
        mr r3, r30
        cmpwi r29, 2
        beq al_area
        cmpwi r29, 6
        bne al_3
al_area: lis r4, 0x%(are_hi)04X         # 2 / 6: a fighter / an item touches area y (_tag_AREnnnn): who touches it
        ori r4, r4, 0x%(are_lo)04X      # (0x03128B08: the gimmick module's contacts)
        li r6, 0x%(shapes)X
        bl a_find
        cmpwi r3, 0
        beq al_no
        lwz r28, 0x%(st_obj)X(r3)
        cmpwi r28, 0
        beq al_no
        mr r3, r28
        bl 0x%(contacts)08X
        mr. r27, r3
        ble al_no
        li r26, 0
al_a:   cmpwi r29, 6
        beq al_it
        mr r3, r28
        mr r4, r26
        bl 0x%(contact_fighter)08X      # a fighter's entry, or -1 (0x03128C0C)
        cmpwi r3, -1
        bne al_yes
        b al_an
al_it:  addi r3, r1, 0x10               # an item: the contact's object id (0x03128B84: the entry's +4) of category 4
        mr r4, r28                      # (an item's battle object id: id >> 28)
        mr r5, r26
        bl 0x%(contact_get)08X
        lwz r0, 0x14(r1)
        srwi r0, r0, 28
        cmpwi r0, 4
        beq al_yes
al_an:  addi r26, r26, 1
        cmplw r26, r27
        blt al_a
        b al_no
al_3:   cmpwi r29, 3
        bne al_4
        lis r4, 0x%(stp_hi)04X          # 3: a fighter on platform y (_tag_STPnnnn: its grounds' callback, this frame
        ori r4, r4, 0x%(stp_lo)04X      # or the last)
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq al_no
        lbz r0, 0x%(st_flag)X(r3)
        lbz r12, 0x%(st_flag1)X(r3)
        or. r0, r0, r12
        bne al_yes
        b al_no
al_4:   cmpwi r29, 4
        bne al_5
        li r0, 10000                    # 4: the 1.8 hazard of code y (kind x 10000 + number) set off
        divwu r7, r5, r0
        mullw r0, r7, r0
        subf r5, r0, r5
        li r6, 0x%(shapes)X
        lis r4, 0x%(fal_hi)04X
        ori r4, r4, 0x%(fal_lo)04X
        cmpwi r7, 1
        beq al_h
        lis r4, 0x%(brk_hi)04X
        ori r4, r4, 0x%(brk_lo)04X
        cmpwi r7, 2
        beq al_h
        cmpwi r7, 3
        bne al_no
        li r6, 0x%(points)X
        lis r4, 0x%(hit_hi)04X
        ori r4, r4, 0x%(hit_lo)04X
al_h:   bl a_find
        cmpwi r3, 0
        beq al_no
        lwz r0, 0x%(st)X(r3)            # its state: 0 at rest; landed on / broken: not 0
        srwi r12, r0, 8
        lis r11, 0x%(magic8_hi)04X
        ori r11, r11, 0x%(magic8_lo)04X
        cmplw r12, r11
        bne al_no
        andi. r0, r0, 0xFF
        bne al_yes
        lbz r0, 0x%(st_flag)X(r3)       # or set off this frame
        cmpwi r0, 0
        bne al_yes
        b al_no
al_5:   cmpwi r29, 5
        bne al_no
        lis r4, 0x%(anm_hi)04X          # 5: animation y ended
        ori r4, r4, 0x%(anm_lo)04X
        li r6, 0x%(points)X
        bl a_find
        cmpwi r3, 0
        beq al_no
        lbz r0, 0x%(st_state)X(r3)
        cmpwi r0, 3
        beq al_yes
al_no:  li r3, 0
        b al_out
al_yes: li r3, 1
al_out: lmw r26, 0x48(r1)
        lwz r0, 0x64(r1)
        mtlr r0
        addi r1, r1, 0x60
        blr

t_anim2:                                # (2.9) (element, stage, f1 frame rate): 2.8's t_anim with z bit 1 (restarts:
        stwu r1, -0x50(r1)              # started again from frame 0 each time its event comes again: the condition
        mflr r0                         # turning true, a hazard's trigger, every y seconds) and x 6 (an item touches
        stw r0, 0x54(r1)                # area y). +0x3D: the condition the frame before
        stmw r24, 0x30(r1)
        mr r31, r3
        mr r30, r4
        stfs f1, 0x18(r1)
        lwz r29, 0x%(st_obj)X(r31)      # its model
        lfs f1, 0x%(ev8)X(r31)          # z: bit 0 once, bit 1 restarts
        bl g_int
        mr r24, r3
        lbz r28, 0x%(st_state)X(r31)
        cmpwi r28, 1
        beq a2_ev
        andi. r0, r24, 2
        beq a2_play
        cmpwi r28, 2
        blt a2_out
        cmpwi r28, 3
        bgt a2_out
a2_ev:  lbz r0, 0x%(st_flag)X(r31)      # set off by a hazard's trigger (4 x 10000 + its number: g_trig)
        cmpwi r0, 0
        beq a2_e0
        li r0, 0
        stb r0, 0x%(st_flag)X(r31)
        b a2_go
a2_e0:  lfs f1, 0x%(ev)X(r31)           # x: the event
        bl g_int
        mr r27, r3
        cmpwi r27, 1
        bne a2_lv
        lfs f0, 0x%(st_t)X(r31)         # 1: after y seconds (60 frames a second), counted from the match's start,
        lfs f12, 0x18(r1)               # then (restarting) from its last start
        fadds f0, f0, f12
        stfs f0, 0x%(st_t)X(r31)
        lfs f1, 0x%(ev4)X(r31)
        %(f60)s
        fmuls f1, f1, f0
        lfs f0, 0x%(st_t)X(r31)
        fcmpu cr0, f0, f1
        bge a2_go
        b a2_play
a2_lv:  cmpwi r27, 0                    # 0: the match's start (nothing comes again)
        beq a2_play
        mr r3, r31
        mr r4, r30
        mr r5, r27
        bl a_level
        lbz r12, 0x%(st_flag1)X(r31)
        stb r3, 0x%(st_flag1)X(r31)
        cmpwi r3, 0
        beq a2_play
        cmpwi r28, 1
        beq a2_go                       # waiting: its event starts it (as 2.8)
        cmpwi r12, 0
        bne a2_play                     # started already: again only when the event comes again
a2_go:  li r0, 2                        # started: as Kongo Jungle 64's barrel fires (0x023EE8B0 - 0x023EE950)
        stb r0, 0x%(st_state)X(r31)
        li r0, 0
        stw r0, 0x%(st_t)X(r31)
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
        b a2_out
a2_play: lbz r0, 0x%(st_state)X(r31)    # playing once: ended when the game stopped it at its end (2.8's)
        cmpwi r0, 2
        bne a2_out
        andi. r0, r24, 1
        beq a2_out
        lwz r0, 0x118(r29)
        lwz r12, 0x%(skel)X(r29)
        cmpwi r12, 0
        bne a2_p1
        slwi r0, r0, 1
a2_p1:  cmpwi r0, 0
        bge a2_out
        li r0, 3
        stb r0, 0x%(st_state)X(r31)
a2_out: lmw r24, 0x30(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr
'''

# Hyrule Castle 64 (v288; stage_gimmicks.py's docstring has the trace)
TW_NEW = 0x023E9170          # its tornado manager (0, stage, params, sound object): 0x64 bytes
TW_UPDATE = 0x023EA54C       # (manager, f1 frame rate): its states 0 wait, 1 appear, 2 active, 3 leave
TW_DELETE = 0x023E7FD8       # (manager, 3): its destructor (Hyrule's stage destructor 0x023E80B8)
TW_SIZE = 0x140              # the params block: 0xA4 as Hyrule's (0x023E7DFC) + 4 segments + 3 points
TW_SEGS, TW_SHAPE = 0xA4, 0x104
NEW, DELETE = 0x03374578, 0x0337460C
CONTACT_GET = 0x03128B84     # (&out 0x18, GconArea, i): the i-th contact entry (+4 its object's id)
TD_HOOK = 0x02D1A72C         # StageBaseCafe's destructor 0x02D1A6E8: mr r3, r31 (before 0x03141020)
FK = ((0x02E5A044, 'lwz r0, 0(r8)', 'fk_a'), (0x02E5A6E0, 'lwz r8, 0(r9)', 'fk_b'), (0x02E5A86C, 'lwz r6, 0(r6)', 'fk_c'))
HYRULE_KIND = 0x74
TW_VALUES = 22               # the stdat's words (+0x28 ..): stage_gimmicks.TORNADO


def params(d):
    from .stage_gimmicks import call
    d.update(tw_update=call(TW_UPDATE), tw_new=call(TW_NEW), tw_delete=call(TW_DELETE), tw_size=TW_SIZE,
             tw_segs=TW_SEGS, tw_shape=TW_SHAPE, new=NEW, delete=DELETE, contact_get=CONTACT_GET,
             td_back=TD_HOOK + 4, last=d['first'] + d['n'], fka_back=FK[0][0] + 4, fkb_back=FK[1][0] + 4,
             fkc_back=FK[2][0] + 4)
    return d
