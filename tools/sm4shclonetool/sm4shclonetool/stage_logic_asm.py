"""(2.10) The stage logic interpreter: a stage's own rules ("when ... do ..."), written by Sm4shEasyStageEditor 1.11's
Logic tab as data in the stage file and run each frame by this one interpreter (stage_gimmicks.py's docstring has the
research; the internals notes, "2.10", the whole design). It sits in the stage gimmicks part at +0x2800 (LOGIC_AT): 2.9
filled the part to +0x26D4, and nothing of 2.6 - 2.9 moved; 2.9's code reaches it through two words (xr_point's
`bnelr` -> `bne lg_point`, the tick's `bne tk_l` after the tornado -> `bne lg_tk`) and four of 2.6 / 2.7's `bl` to the
gimmick start 0x03133E4C (the spring's, the water's, the conveyor / wind's and the hurting shapes') now go through
lg_rs30 / lg_rs27, which keep the gimmick in its element's state (+0x2C, the magic at +0x28) before the start, so a
rule can switch it and set its values.

The program: general points `_tag_LGCnnnn[_text]`, n = 1..N, one after another in one lvd document's general points
(the interpreter walks them as an array: element k at the first + k x 0x10C, no lookups each frame). Each point: x the
instruction (op x 1000 + its variant), y and z its values; the text after the tag a rule's name or a part / link's
name. The first is the header (x 1: the format, y N). Then the declarations (2 a variable y = z, 3 a timer y,
running from z seconds when z > 0), then the rules: 1 RULE (its variant the mode: 0 each time it becomes true, 1
every frame while true, 2 once a match), its conditions (10-18; variant + 500: NOT), its actions (30-36):

  10 time        0: the match time >= y s; 1: every y s
  11 timer       0: timer y reached 0 this frame; 1: timer y running
  12 area        0: a fighter in area y (_tag_AREnnnn); 1: an item; 2: anything
  13 platform    a fighter on platform y (_tag_STPnnnn)
  14 hazard      the 1.8 hazard of code y (kind x 10000 + n: 1 falling, 2 breaking platform, 3 damage shapes taking
                 hits) set off / broken
  15 animation   0: animation y ended; 1: animation y playing (_tag_ANMnnnn)
  16 variable    variable y (0 ==, 1 !=, 2 <, 3 <=, 4 >, 5 >=) z
  17 random      a chance of y percent: the battle's random numbers (0x02AB9AA8(100): RNG instance 0, 0x105759C0)
  18 match       0: sudden death ([0x02FFFF4C() + 0x14] bit 0x00100000, as Mario Maker's course picks its
                 SuddenDeath layouts, 0x0247F248 - 0x0247F25C)
  30 animation   0: start (play on), 1: stop (held), 2: restart from frame 0; animation y (the game's model calls, as
                 2.8's events)
  31 part        0: hide, 1: show (its model, setAllVisible's way), 2: collision off, 3: on (0x0315EDD8), 4: both
                 off, 5: both on; the part / link named in the text
  32 hazard      0: off (0x03133DFC), 1: on (0x03133DAC: Delfino Plaza's water's own pair, 0x02D0A814 - 0x02D0A828);
                 hazard code y (kinds 5 conveyor, 6 wind, 7 hurting damage shapes, 8 spring, 9 water)
  33 hazard value 0: speed / strength |z| (a conveyor's sign its direction), 1: a conveyor's direction (z < 0 left) /
                 the wind's angle z, 2: a hurting shape's damage z (its attack set again: as_set_attack_data), 3: a
                 spring's power z; hazard code y
  34 variable    0: set y = z, 1: add z, 2: a random whole number from 0 to z - 1 (the battle's random numbers)
  35 timer       0: start timer y at z seconds, 1: stop it
  36 trigger     set off the 1.8 trigger code y (g_trig: kinds 1-4)

Safety: the setup (lg_setup, from 2.6's setup hook, the stage clones only) validates the whole program before it runs:
every point's tag and number in order, N <= MAX (128), the grammar (declarations, then rules: a rule, its conditions,
its actions), every instruction known; it resolves every reference (an area, platform, animation, hazard, variable,
timer, part) to its element, and an instruction whose reference is missing is switched off with its whole rule. A
program that fails a structural check doesn't run at all. Each frame (lg_run, from 2.7's tick) is one forward pass
over the N instructions (no jumps: no loops), conditions short-circuited, an area's contacts looked at up to 32. Only
the battle's frame (the stage update's rate, f31) and the battle's random numbers are read: no host time. Its state
lives in the program's own points (+0x28..+0x3F: the magic and status, its reference, its value, its decoded
instruction, its number / second reference, its flags), as 2.7 - 2.9's; nothing in the code space."""

MAX_INSTR = 128              # the program's points, its header included
MAX_VARS = 16
MAX_TIMERS = 8
MAX_CONTACTS = 32
LOGIC_AT = 0x2800            # where the interpreter starts in the stage gimmicks part (2.9's code ends at +0x26D4)
RANDOM = 0x02AB9AA8          # (n) -> the battle RNG (instance 0, 0x105759C0) % n: Hyrule Castle 64's segment pick
SETTINGS = 0x02FFFF4C        # () -> the battle settings (0x10470D30): +0x14 bit 0x00100000 sudden death
SUDDEN_BIT = 0x00100000
ST_OP = 0x34                 # an instruction's decoded x (op x 1000 + variant); the header's: the time last frame
OPS = {0: 'header', 1: 'rule', 2: 'variable', 3: 'timer',
       10: 'time', 11: 'timer?', 12: 'area?', 13: 'platform?', 14: 'hazard?', 15: 'animation?', 16: 'variable?',
       17: 'random?', 18: 'match?',
       30: 'animation', 31: 'part', 32: 'hazard on/off', 33: 'hazard value', 34: 'variable', 35: 'timer',
       36: 'trigger'}
MAX_SUB = {1: 2, 2: 0, 3: 0, 10: 1, 11: 1, 12: 2, 13: 0, 14: 0, 15: 1, 16: 5, 17: 0, 18: 0,
           30: 2, 31: 5, 32: 1, 33: 3, 34: 2, 35: 1, 36: 0}
NOT = 500
# hazard codes the logic reaches (kind x 10000 + number): 1.8's 1-4 and 2.10's
HAZARD_KINDS = {1: ('FAL', 'shapes'), 2: ('BRK', 'shapes'), 3: ('HIT', 'points'), 4: ('ANM', 'points'),
                5: ('CNV', 'shapes'), 6: ('WND', 'shapes'), 7: ('HRT', 'points'), 8: ('SPR', 'shapes'),
                9: ('WTR', 'shapes')}
VALUE_FIELDS = {5: (0, 1), 6: (0, 1), 7: (2,), 8: (3,)}       # hazard value: which variants each kind takes


def _maxsub():
    out = []
    for op, v in sorted(MAX_SUB.items()):
        out.append('cmpwi r5, %d\n        li r3, %d\n        beqlr' % (op, v))
    return '\n        '.join(out)


def _hz_chain():
    out = []
    for k, (tag, lst) in sorted(HAZARD_KINDS.items()):
        out.append('cmpwi r7, %d\n        lis r4, 0x%%(lgk%d_hi)04X\n        ori r4, r4, 0x%%(lgk%d_lo)04X\n'
                   '        li r6, 0x%%(%s)X\n        beq a_find' % (k, k, k, lst))
    return '\n        '.join(out)


SOURCE = '''
lg_point:                               # (2.10) b from xr_point (r3 the general point, r4 the stage, r0 its code):
        lis r12, 0x%(lgc_hi)04X         # the logic's first point _tag_LGC0001: its program validated and set up
        ori r12, r12, 0x%(lgc_lo)04X
        cmplw r0, r12
        bnelr
        lwz r0, 0x%(etag8)X(r3)
        lis r12, 0x3030
        ori r12, r12, 0x3031
        cmplw r0, r12
        bnelr
        b lg_setup

lg_tk:  lis r12, 0x%(lgc_hi)04X         # (2.10) the tick's elements past 2.9's: the logic's first point runs the program
        ori r12, r12, 0x%(lgc_lo)04X    # (r3 the element, r4 the stage, f1 the frame rate)
        cmplw r0, r12
        bne tk_l
        lwz r0, 0x%(etag8)X(r3)
        lis r12, 0x3030
        ori r12, r12, 0x3031
        cmplw r0, r12
        bne tk_l
        bl lg_run
        b tk_l

lg_rs30: stw r30, 0x%(st_obj)X(r31)     # (2.10) the spring's / the water's gimmick kept in its element (r31) for the
        b lg_rs                         # logic, then started as before (0x03133E4C, r3 / r4 untouched)
lg_rs27: stw r27, 0x%(st_obj)X(r31)     # the conveyor / wind's area, the hurting shapes' gimmick
lg_rs:  stwu r1, -0x10(r1)
        mflr r0
        stw r0, 0x14(r1)
        lis r0, 0x%(magic_hi)04X
        ori r0, r0, 0x%(magic_lo)04X
        stw r0, 0x%(st)X(r31)
        bl 0x%(start)08X
        lwz r0, 0x14(r1)
        mtlr r0
        addi r1, r1, 0x10
        blr

lg_digits:                              # (n) -> r3 its four digits ('0001'), as the tags carry them
        li r10, 4
        li r6, 1000
        li r7, 0
ldg:    divwu r8, r3, r6
        mullw r9, r8, r6
        subf r3, r9, r3
        addi r8, r8, 0x30
        slwi r7, r7, 8
        or r7, r7, r8
        li r8, 10
        divwu r6, r6, r8
        addi r10, r10, -1
        cmpwi r10, 0
        bne ldg
        mr r3, r7
        blr

lg_max:                                 # (op) -> r3 its largest variant, or -1 (no such instruction)
        mr r5, r3
        %(maxsub)s
        li r3, -1
        blr

lg_hz:                                  # (stage, code: kind x 10000 + n) -> r3 the hazard's element, or 0
        li r0, 10000
        divwu r7, r4, r0
        mullw r0, r7, r0
        subf r5, r0, r4
        %(hzchain)s
        li r3, 0
        blr

lg_decl:                                # (head, op 2 / 3, number) -> r3 the declaration (valid), or 0
        lwz r6, 0x%(st_set)X(r3)
        li r7, 1
        mr r8, r3
        mulli r10, r4, 1000
lde:    cmpw r7, r6
        bge lde_n
        mulli r0, r7, 0x%(esize)X
        add r9, r8, r0
        addi r7, r7, 1
        lbz r0, 0x%(st_state)X(r9)
        cmpwi r0, 1
        bne lde
        lwz r0, 0x%(st_op)X(r9)
        cmpw r0, r10
        bne lde
        lwz r0, 0x%(st_set)X(r9)
        cmpw r0, r5
        bne lde
        mr r3, r9
        blr
lde_n:  li r3, 0
        blr

lg_setup:                               # (the first point _tag_LGC0001, stage): the program validated before it runs
        stwu r1, -0x80(r1)
        mflr r0
        stw r0, 0x84(r1)
        stmw r20, 0x50(r1)
        mr r31, r3
        mr r30, r4
        li r28, 0                       # which lvd document holds it: its general points (count, array)
ls_rec: mr r3, r30
        bl 0x%(count)08X
        cmplw r28, r3
        bge ls_bad
        mr r3, r30
        mr r4, r28
        bl 0x%(holder)08X
        li r12, 0                       # (r12 / ctr free from here: the far call's veneer may use them)
        mtctr r12
        addi r28, r28, 1
        lwz r3, 8(r3)
        cmpwi r3, 0
        beq ls_rec
        lwz r5, 0x%(points)X(r3)
        lwz r6, 0x%(points4)X(r3)
        cmplw r31, r6
        blt ls_rec
        mulli r5, r5, 0x%(esize)X
        add r29, r6, r5                 # the end of its points
        cmplw r31, r29
        bge ls_rec
        lfs f1, 0x%(ev)X(r31)           # the header: x 1 (the format), y N
        bl g_int
        cmpwi r3, 1
        bne ls_bad
        lfs f1, 0x%(ev4)X(r31)
        bl g_int
        mr r28, r3
        cmpwi r28, 1
        blt ls_bad
        cmpwi r28, %(max_instr)d
        bgt ls_bad
        mulli r0, r28, 0x%(esize)X      # all N in this document
        add r0, r31, r0
        cmplw r0, r29
        bgt ls_bad
        li r27, 0                       # pass 1: each point's tag and number in order, its instruction known, the
        li r26, 0                       # grammar (r26: 0 declarations, 1 a rule's conditions, 2 its actions)
ls_p1:  cmpw r27, r28
        bge ls_p2
        mulli r0, r27, 0x%(esize)X
        add r25, r31, r0
        lwz r0, 0x%(etag)X(r25)
        lis r12, 0x%(taghi)04X
        ori r12, r12, 0x%(taglo)04X
        cmplw r0, r12
        bne ls_bad
        lwz r0, 0x%(etag4)X(r25)
        lis r12, 0x%(lgc_hi)04X
        ori r12, r12, 0x%(lgc_lo)04X
        cmplw r0, r12
        bne ls_bad
        addi r3, r27, 1
        bl lg_digits
        lwz r0, 0x%(etag8)X(r25)
        cmplw r0, r3
        bne ls_bad
        li r0, 0                        # its state from 0
        stw r0, 0x%(st_obj)X(r25)
        stw r0, 0x%(st_t)X(r25)
        stw r0, 0x%(st_op)X(r25)
        stw r0, 0x%(st_set)X(r25)
        stw r0, 0x%(st_flag)X(r25)
        lis r0, 0x%(magic_hi)04X        # valid (status 1) until pass 2 says otherwise
        ori r0, r0, 0x%(magic_lo)04X
        ori r0, r0, 1
        stw r0, 0x%(st)X(r25)
        cmpwi r27, 0
        beq ls_n1
        lfs f1, 0x%(ev4)X(r25)          # y as a whole number (+0x38: a number to look up)
        bl g_int
        stw r3, 0x%(st_set)X(r25)
        lfs f1, 0x%(ev)X(r25)           # x: op x 1000 + its variant (+0x34)
        bl g_int
        stw r3, 0x%(st_op)X(r25)
        cmpwi r3, 0
        blt ls_bad
        li r0, 1000
        divwu r24, r3, r0
        mullw r0, r24, r0
        subf r23, r0, r3
        cmpwi r24, 1
        bne ls_g2
        li r26, 1                       # a rule
        b ls_ok
ls_g2:  cmpwi r24, 3
        bgt ls_g3
        cmpwi r26, 0                    # declarations: before the rules
        bne ls_bad
        b ls_ok
ls_g3:  cmpwi r24, 30
        bge ls_g4
        cmpwi r26, 1                    # conditions: right after their rule (or another condition)
        bne ls_bad
        cmpwi r23, %(not)d
        blt ls_ok
        addi r23, r23, -%(not)d
        b ls_ok
ls_g4:  cmpwi r26, 0                    # actions: in a rule, after its conditions
        beq ls_bad
        li r26, 2
ls_ok:  mr r3, r24
        bl lg_max
        cmpw r23, r3
        bgt ls_bad
ls_n1:  addi r27, r27, 1
        b ls_p1
ls_p2:  stw r28, 0x%(st_set)X(r31)      # N; pass 2: every reference resolved (missing: the instruction and its rule off)
        li r27, 1
        li r22, 0                       # the rule we are in
ls_q:   cmpw r27, r28
        bge ls_out
        mulli r0, r27, 0x%(esize)X
        add r25, r31, r0
        addi r27, r27, 1
        lwz r3, 0x%(st_op)X(r25)
        li r0, 1000
        divwu r24, r3, r0
        mullw r0, r24, r0
        subf r23, r0, r3
        cmpwi r24, 1
        bne ls_r2
        mr r22, r25
        b ls_q
ls_r2:  cmpwi r23, %(not)d
        blt ls_r3
        addi r23, r23, -%(not)d
ls_r3:  mr r3, r25
        mr r4, r30
        mr r5, r31
        mr r6, r24
        mr r7, r23
        bl lg_ref
        cmpwi r3, 0
        bne ls_q
        li r0, 0xFF
        stb r0, 0x%(st_state)X(r25)
        cmpwi r22, 0
        beq ls_q
        li r0, 2                        # its rule: off
        stb r0, 0x%(st_state)X(r22)
        b ls_q
ls_bad: lis r0, 0x%(magic_hi)04X        # not a program the interpreter takes: the logic stays off
        ori r0, r0, 0x%(magic_lo)04X
        ori r0, r0, 0xFF
        stw r0, 0x%(st)X(r31)
ls_out: lmw r20, 0x50(r1)
        lwz r0, 0x84(r1)
        mtlr r0
        addi r1, r1, 0x80
        blr

lg_ref:                                 # (instruction, stage, head, op, variant) -> r3 1 its references found, 0 not
        stwu r1, -0x30(r1)
        mflr r0
        stw r0, 0x34(r1)
        stmw r26, 0x18(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r6
        mr r27, r7
        lwz r26, 0x%(st_set)X(r31)      # y, whole
        cmpwi r28, 2
        bne lf_3
        cmpwi r26, 1                    # a variable: 1 .. 16, its value from z
        blt lf_no
        cmpwi r26, %(max_vars)d
        bgt lf_no
        lwz r0, 0x%(ev8)X(r31)
        stw r0, 0x%(st_t)X(r31)
        b lf_yes
lf_3:   cmpwi r28, 3
        bne lf_10
        cmpwi r26, 1                    # a timer: 1 .. 8, running from z seconds when z > 0
        blt lf_no
        cmpwi r26, %(max_timers)d
        bgt lf_no
        lfs f1, 0x%(ev8)X(r31)
        %(f60)s
        fmuls f1, f1, f0
        stfs f1, 0x%(st_t)X(r31)
        lwz r0, 0x%(st_t)X(r31)
        cmpwi r0, 0
        ble lf_yes
        li r0, 1
        stb r0, 0x%(st_flag)X(r31)
        b lf_yes
lf_10:  cmpwi r28, 10
        bne lf_11
        cmpwi r27, 1                    # every y seconds: y > 0
        bne lf_yes
        lwz r0, 0x%(ev4)X(r31)
        cmpwi r0, 0
        ble lf_no
        b lf_yes
lf_11:  li r4, 3                        # a timer's / a variable's declaration
        cmpwi r28, 11
        beq lf_d
        cmpwi r28, 35
        beq lf_d
        li r4, 2
        cmpwi r28, 16
        beq lf_d
        cmpwi r28, 34
        bne lf_12
lf_d:   mr r3, r29
        mr r5, r26
        bl lg_decl
        b lf_set
lf_12:  mr r3, r30
        mr r5, r26
        cmpwi r28, 12
        bne lf_13
        lis r4, 0x%(are_hi)04X          # area y
        ori r4, r4, 0x%(are_lo)04X
        li r6, 0x%(shapes)X
        bl a_find
        b lf_set
lf_13:  cmpwi r28, 13
        bne lf_15
        lis r4, 0x%(stp_hi)04X          # platform y
        ori r4, r4, 0x%(stp_lo)04X
        li r6, 0x%(points)X
        bl a_find
        b lf_set
lf_15:  cmpwi r28, 15
        beq lf_an
        cmpwi r28, 30
        bne lf_14
lf_an:  lis r4, 0x%(anm_hi)04X          # animation y
        ori r4, r4, 0x%(anm_lo)04X
        li r6, 0x%(points)X
        bl a_find
        b lf_set
lf_14:  li r0, 10000                    # the hazards: its kind
        divwu r12, r26, r0
        cmpwi r28, 14
        bne lf_32
        cmpwi r12, 1                    # set off / broken: 1 .. 3
        blt lf_no
        cmpwi r12, 3
        bgt lf_no
        b lf_hz
lf_32:  cmpwi r28, 32
        bne lf_33
        cmpwi r12, 5                    # on / off: 5 .. 9
        blt lf_no
        cmpwi r12, 9
        bgt lf_no
        b lf_hz
lf_33:  cmpwi r28, 33
        bne lf_36
        cmpwi r12, 5                    # its values: conveyor / wind 0 - 1, hurting shapes 2, spring 3
        blt lf_no
        cmpwi r12, 6
        bgt lf_33b
        cmpwi r27, 1
        bgt lf_no
        b lf_hz
lf_33b: cmpwi r12, 7
        bne lf_33c
        cmpwi r27, 2
        bne lf_no
        b lf_hz
lf_33c: cmpwi r12, 8
        bne lf_no
        cmpwi r27, 3
        bne lf_no
        b lf_hz
lf_36:  cmpwi r28, 36
        bne lf_17
        cmpwi r12, 1                    # a trigger: 1 .. 4, its target there
        blt lf_no
        cmpwi r12, 4
        bgt lf_no
lf_hz:  mr r3, r30
        mr r4, r26
        bl lg_hz
        b lf_set
lf_17:  cmpwi r28, 17
        bne lf_31
        cmpwi r26, 0                    # a chance: 0 .. 100 percent
        blt lf_no
        cmpwi r26, 100
        bgt lf_no
        b lf_yes
lf_31:  cmpwi r28, 31
        bne lf_yes                      # (18: the match's state needs nothing)
        mr r3, r31                      # a part: its model and its link's grounds, by the name after the tag
        bl g_name
        mr. r26, r3
        beq lf_no
        mr r3, r30
        mr r4, r26
        bl 0x%(model)08X
        li r12, 0                       # (r12 / ctr free from here: the far call's veneer may use them)
        mtctr r12
        stw r3, 0x%(st_obj)X(r31)
        li r0, 0
        stw r0, 0x%(st_set)X(r31)
        mr r3, r30
        mr r4, r26
        bl g_link
        cmpwi r3, 0
        beq lf_p
        lwz r0, 0x%(l_grounds)X(r3)
        stw r0, 0x%(st_set)X(r31)
lf_p:   lwz r3, 0x%(st_obj)X(r31)
        lwz r4, 0x%(st_set)X(r31)
        cmpwi r27, 1                    # hide / show: its model
        bgt lf_p2
        cmpwi r3, 0
        beq lf_no
        b lf_yes
lf_p2:  cmpwi r27, 3                    # collision off / on: its grounds
        bgt lf_p4
        cmpwi r4, 0
        beq lf_no
        b lf_yes
lf_p4:  or. r0, r3, r4                  # both: either
        beq lf_no
        b lf_yes
lf_set: stw r3, 0x%(st_obj)X(r31)
        cmpwi r3, 0
        beq lf_no
lf_yes: li r3, 1
        b lf_out
lf_no:  li r3, 0
lf_out: lmw r26, 0x18(r1)
        lwz r0, 0x34(r1)
        mtlr r0
        addi r1, r1, 0x30
        blr

lg_run:                                 # (head, stage, f1 frame rate): the program's one pass this frame
        stwu r1, -0x70(r1)
        mflr r0
        stw r0, 0x74(r1)
        stmw r22, 0x40(r1)
        stfd f31, 0x30(r1)
        mr r31, r3
        mr r30, r4
        fmr f31, f1
        lwz r0, 0x%(st)X(r31)           # validated at the setup (status 1), else off
        lis r12, 0x%(magic_hi)04X
        ori r12, r12, 0x%(magic_lo)04X
        ori r12, r12, 1
        cmplw r0, r12
        bne lr_out
        lfs f0, 0x%(st_t)X(r31)         # the match's time (frames, the stage update's rate: the battle's own)
        stfs f0, 0x%(st_op)X(r31)       # (last frame's)
        fadds f0, f0, f31
        stfs f0, 0x%(st_t)X(r31)
        lwz r28, 0x%(st_set)X(r31)      # N
        li r29, 1
        li r27, 0                       # the rule (0: none yet)
        li r26, 0                       # its level (after its first action: whether it fires)
        li r25, 1                       # decided: its actions run or not
lr_l:   cmpw r29, r28
        bge lr_end
        mulli r0, r29, 0x%(esize)X
        add r24, r31, r0
        addi r29, r29, 1
        lwz r12, 0x%(st_op)X(r24)
        li r0, 1000
        divwu r23, r12, r0
        mullw r0, r23, r0
        subf r22, r0, r12
        cmpwi r23, 1
        bne lr_nr
        mr r3, r27                      # a rule: the last one closed, this one true until a condition says not
        mr r4, r26
        mr r5, r25
        bl lg_close
        mr r27, r24
        li r25, 0
        li r26, 1
        lbz r0, 0x%(st_state)X(r24)
        cmpwi r0, 1
        beq lr_l
        li r26, 0                       # (a rule switched off at the setup: never true)
        b lr_l
lr_nr:  lbz r0, 0x%(st_state)X(r24)
        cmpwi r0, 1
        bne lr_l                        # an instruction switched off at the setup
        cmpwi r23, 3
        bne lr_c
        mr r3, r24
        fmr f1, f31
        bl lg_timer
        b lr_l
lr_c:   cmpwi r23, 10
        blt lr_l                        # a variable: nothing a frame
        cmpwi r23, 30
        bge lr_a
        cmpwi r25, 0
        bne lr_l
        cmpwi r26, 0
        beq lr_l                        # false already: the rest isn't looked at (no random number drawn)
        mr r3, r24
        mr r4, r30
        mr r5, r31
        mr r6, r23
        mr r7, r22
        bl lg_cond
        cmpwi r22, %(not)d
        blt lr_c1
        xori r3, r3, 1
lr_c1:  mr r26, r3
        b lr_l
lr_a:   cmpwi r25, 0
        bne lr_a1
        mr r3, r27                      # its first action: whether the rule fires (its mode)
        mr r4, r26
        bl lg_decide
        mr r26, r3
        li r25, 1
lr_a1:  cmpwi r26, 0
        beq lr_l
        mr r3, r24
        mr r4, r30
        mr r5, r23
        mr r6, r22
        bl lg_act
        b lr_l
lr_end: mr r3, r27
        mr r4, r26
        mr r5, r25
        bl lg_close
lr_out: lfd f31, 0x30(r1)
        lmw r22, 0x40(r1)
        lwz r0, 0x74(r1)
        mtlr r0
        addi r1, r1, 0x70
        blr

lg_close:                               # (rule or 0, level, decided): a rule with no action keeps its level too
        cmpwi r3, 0
        beqlr
        cmpwi r5, 0
        bnelr
lg_decide:                              # (rule, level) -> r3 1: its actions run this frame (its mode: 0 each time it
        lbz r5, 0x%(st_flag)X(r3)       # becomes true, 1 every frame while true, 2 once a match); +0x3C its level
        stb r4, 0x%(st_flag)X(r3)       # last frame, +0x3D fired once
        lwz r6, 0x%(st_op)X(r3)
        li r0, 1000
        divwu r7, r6, r0
        mullw r0, r7, r0
        subf r6, r0, r6
        cmpwi r4, 0
        beq ld_no
        cmpwi r6, 1
        beq ld_yes
        cmpwi r6, 2
        bne ld_edge
        lbz r0, 0x%(st_flag1)X(r3)
        cmpwi r0, 0
        bne ld_no
        li r0, 1
        stb r0, 0x%(st_flag1)X(r3)
        b ld_yes
ld_edge: cmpwi r5, 0
        bne ld_no
ld_yes: li r3, 1
        blr
ld_no:  li r3, 0
        blr

lg_timer:                               # (timer, f1 rate): counted down while running; +0x3D: it reached 0 this frame
        li r0, 0
        stb r0, 0x%(st_flag1)X(r3)
        lbz r0, 0x%(st_flag)X(r3)
        cmpwi r0, 0
        beqlr
        lfs f0, 0x%(st_t)X(r3)
        fsubs f0, f0, f1
        stfs f0, 0x%(st_t)X(r3)
        lwz r0, 0x%(st_t)X(r3)          # (a float above 0 is a word above 0)
        cmpwi r0, 0
        bgtlr
        li r0, 0
        stw r0, 0x%(st_t)X(r3)
        stb r0, 0x%(st_flag)X(r3)
        li r0, 1
        stb r0, 0x%(st_flag1)X(r3)
        blr

lg_cond:                                # (instruction, stage, head, op, variant) -> r3 1 its condition holds now
        stwu r1, -0x50(r1)
        mflr r0
        stw r0, 0x54(r1)
        stmw r26, 0x38(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r6
        cmpwi r7, %(not)d
        blt lc_s
        addi r7, r7, -%(not)d
lc_s:   mr r27, r7
        lwz r26, 0x%(st_obj)X(r31)      # its reference
        cmpwi r28, 10
        bne lc_11
        lfs f1, 0x%(ev4)X(r31)          # time: y seconds = y x 60 frames
        %(f60)s
        fmuls f1, f1, f0
        lfs f2, 0x%(st_t)X(r29)
        cmpwi r27, 0
        bne lc_ev
        fcmpu cr0, f2, f1
        bge lc_yes
        b lc_no
lc_ev:  lfs f3, 0x%(st_op)X(r29)        # every y seconds: this frame went past a multiple of it
        fdivs f2, f2, f1
        fctiwz f2, f2
        stfd f2, 0x10(r1)
        lwz r3, 0x14(r1)
        fdivs f3, f3, f1
        fctiwz f3, f3
        stfd f3, 0x10(r1)
        lwz r4, 0x14(r1)
        cmpw r3, r4
        bne lc_yes
        b lc_no
lc_11:  cmpwi r28, 11
        bne lc_12
        lbz r3, 0x%(st_flag1)X(r26)     # timer: reached 0 this frame / running
        cmpwi r27, 0
        beq lc_b
        lbz r3, 0x%(st_flag)X(r26)
lc_b:   cmpwi r3, 0
        bne lc_yes
        b lc_no
lc_12:  cmpwi r28, 12
        bne lc_13
        lwz r26, 0x%(st_obj)X(r26)      # area: its GconArea's contacts (0x03128B08, Port Town Aero Dive's reader)
        cmpwi r26, 0
        beq lc_no
        mr r3, r26
        bl 0x%(contacts)08X
        cmpwi r3, 0
        ble lc_no
        cmpwi r27, 2
        beq lc_yes                      # anything
        cmpwi r3, %(max_contacts)d
        ble lc_n
        li r3, %(max_contacts)d
lc_n:   mr r29, r3
        li r28, 0
lc_al:  cmpwi r27, 1
        beq lc_it
        mr r3, r26                      # a fighter: its entry (0x03128C0C), -1 not a fighter
        mr r4, r28
        bl 0x%(contact_fighter)08X
        cmpwi r3, -1
        bne lc_yes
        b lc_an
lc_it:  addi r3, r1, 0x10               # an item: the contact's object id of category 4 (0x03128B84)
        mr r4, r26
        mr r5, r28
        bl 0x%(contact_get)08X
        lwz r0, 0x14(r1)
        srwi r0, r0, 28
        cmpwi r0, 4
        beq lc_yes
lc_an:  addi r28, r28, 1
        cmpw r28, r29
        blt lc_al
        b lc_no
lc_13:  cmpwi r28, 13
        bne lc_14
        lbz r0, 0x%(st_flag)X(r26)      # platform: landed on this frame or the last (its grounds' callback)
        lbz r12, 0x%(st_flag1)X(r26)
        or. r0, r0, r12
        bne lc_yes
        b lc_no
lc_14:  cmpwi r28, 14
        bne lc_15
        lwz r0, 0x%(st)X(r26)           # hazard: its state not 0 (landed on / broken) or set off this frame
        srwi r12, r0, 8
        lis r11, 0x%(magic8_hi)04X
        ori r11, r11, 0x%(magic8_lo)04X
        cmplw r12, r11
        bne lc_no
        andi. r0, r0, 0xFF
        bne lc_yes
        lbz r0, 0x%(st_flag)X(r26)
        cmpwi r0, 0
        bne lc_yes
        b lc_no
lc_15:  cmpwi r28, 15
        bne lc_16
        lwz r0, 0x%(st)X(r26)           # animation: ended (3) / playing (2)
        srwi r12, r0, 8
        lis r11, 0x%(magic8_hi)04X
        ori r11, r11, 0x%(magic8_lo)04X
        cmplw r12, r11
        bne lc_no
        andi. r0, r0, 0xFF
        li r12, 3
        cmpwi r27, 0
        beq lc_15b
        li r12, 2
lc_15b: cmpw r0, r12
        beq lc_yes
        b lc_no
lc_16:  cmpwi r28, 16
        bne lc_17
        lfs f1, 0x%(st_t)X(r26)         # variable y against z
        lfs f2, 0x%(ev8)X(r31)
        cmpwi r27, 0
        bne lv1
        fcmpu cr0, f1, f2
        beq lc_yes
        b lc_no
lv1:    cmpwi r27, 1
        bne lv2
        fcmpu cr0, f1, f2
        bne lc_yes
        b lc_no
lv2:    cmpwi r27, 2
        bne lv3
        fcmpu cr0, f1, f2
        blt lc_yes
        b lc_no
lv3:    cmpwi r27, 3
        bne lv4
        fcmpu cr0, f1, f2
        ble lc_yes
        b lc_no
lv4:    cmpwi r27, 4
        bne lv5
        fcmpu cr0, f1, f2
        bgt lc_yes
        b lc_no
lv5:    fcmpu cr0, f1, f2
        bge lc_yes
        b lc_no
lc_17:  cmpwi r28, 17
        bne lc_18
        li r3, 100                      # random: the battle's numbers (0x02AB9AA8: instance 0, mod 100) below y
        %(random)s
        lwz r0, 0x%(st_set)X(r31)
        cmplw r3, r0
        blt lc_yes
        b lc_no
lc_18:  %(settings)s
        lwz r0, 0x14(r3)                # match: sudden death (the battle settings +0x14, bit 0x00100000)
        rlwinm r3, r0, 12, 31, 31
        b lc_b
lc_yes: li r3, 1
        b lc_out
lc_no:  li r3, 0
lc_out: lmw r26, 0x38(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr

lg_act:                                 # (instruction, stage, op, variant): an action
        stwu r1, -0x50(r1)
        mflr r0
        stw r0, 0x54(r1)
        stmw r26, 0x38(r1)
        mr r31, r3
        mr r30, r4
        mr r29, r5
        mr r28, r6
        lwz r27, 0x%(st_obj)X(r31)      # its reference
        cmpwi r29, 31
        beq la_31
        cmpwi r29, 34
        bge la_34
        lwz r0, 0x%(st)X(r27)           # an animation's / a hazard's element: set up (its magic)
        srwi r12, r0, 8
        lis r11, 0x%(magic8_hi)04X
        ori r11, r11, 0x%(magic8_lo)04X
        cmplw r12, r11
        bne la_out
        lwz r26, 0x%(st_obj)X(r27)      # its model / its gimmick
        cmpwi r26, 0
        beq la_out
        cmpwi r29, 30
        bne la_32
        cmpwi r28, 1                    # animation: the game's model calls (2.8's events, Kongo Jungle 64's barrel's)
        bne la_30r
        mr r3, r26                      # stop: held where it is (0x03159060, the model's update skips it)
        bl 0x%(mat_stop)08X
        lwz r0, 0x118(r26)
        oris r0, r0, 0x8000
        stw r0, 0x118(r26)
        li r0, 1
        stb r0, 0x%(st_state)X(r27)
        b la_out
la_30r: cmpwi r28, 2
        bne la_30p
        li r0, 0                        # restart: frame 0 (0x0315871C, 0x031593FC)
        stw r0, 0x%(st_t)X(r27)
        stw r0, 0x10(r1)
        lfs f1, 0x10(r1)
        mr r3, r26
        li r4, 1
        bl 0x%(mat_frame)08X
        lfs f1, 0x10(r1)
        mr r3, r26
        li r4, 1
        bl 0x%(bone_frame)08X
la_30p: mr r3, r26                      # start: played (0x031592B4, bit 31 cleared)
        bl 0x%(mat_play)08X
        lwz r0, 0x118(r26)
        clrlwi r0, r0, 1
        stw r0, 0x118(r26)
        li r0, 2
        stb r0, 0x%(st_state)X(r27)
        b la_out
la_32:  cmpwi r29, 32
        bne la_33
        mr r3, r26                      # hazard on / off: Delfino Plaza's water's pair
        cmpwi r28, 0
        bne la_on
        bl 0x%(gim_off)08X
        b la_out
la_on:  bl 0x%(act)08X
        b la_out
la_33:  lfs f1, 0x%(ev8)X(r31)          # hazard value z
        stfs f1, 0x10(r1)
        cmpwi r28, 3
        bne la_33d
        stfs f1, 0x%(power)X(r26)       # a spring's power (+0xAC)
        b la_out
la_33d: cmpwi r28, 2
        bne la_33m
        mr r3, r27                      # a hurting shape's damage: its attack set again
        mr r4, r30
        mr r5, r26
        bl lg_attack
        b la_out
la_33m: lwz r3, 0xC(r26)                # a conveyor / wind: its module's third area (as 2.7 reaches it: +0x184 its
        lwz r3, 0x28(r3)                # speed, +0x188 its angle)
        lwz r3, 0xE4(r3)
        lwz r12, 0(r3)
        lwz r12, 0x16C(r12)
        mtctr r12
        bctrl
        mr r26, r3
        lwz r29, 0x%(etag4)X(r27)
        lis r12, 0x%(cnv_hi)04X
        ori r12, r12, 0x%(cnv_lo)04X
        lfs f1, 0x10(r1)
        cmpwi r28, 1
        beq la_dir
        fabs f0, f1
        stfs f0, 0x184(r26)
        cmplw r29, r12                  # a conveyor's sign: its direction
        bne la_out
        b la_ang
la_dir: cmplw r29, r12
        bne la_wa
la_ang: lwz r0, 0x10(r1)
        li r12, 0
        stw r12, 0x14(r1)
        cmpwi r0, 0
        bge la_a0
        %(lg_f180)s
        stfs f0, 0x14(r1)
la_a0:  lfs f0, 0x14(r1)
        stfs f0, 0x188(r26)
        b la_out
la_wa:  stfs f1, 0x188(r26)             # the wind's angle (degrees, as 2.7 writes it)
        b la_out
la_31:  cmpwi r28, 2                    # part: its model shown / hidden, its grounds on / off
        beq la_c
        cmpwi r28, 3
        beq la_c
        mr r3, r27
        andi. r4, r28, 1
        bl g_vis
        cmpwi r28, 4
        blt la_out
la_c:   lwz r3, 0x%(st_set)X(r31)
        cmpwi r3, 0
        beq la_out
        andi. r4, r28, 1
        xori r4, r4, 1
        bl 0x%(onoff)08X
        b la_out
la_34:  cmpwi r29, 34
        bne la_35
        lfs f1, 0x%(ev8)X(r31)          # variable: set / add / a random whole number below z
        cmpwi r28, 1
        bne la_34r
        lfs f0, 0x%(st_t)X(r27)
        fadds f1, f0, f1
        b la_34s
la_34r: cmpwi r28, 2
        bne la_34s
        bl g_int
        li r0, 0
        cmpwi r3, 0
        ble la_34i
        %(random)s
        mr r0, r3
la_34i: xoris r0, r0, 0x8000            # (a whole number as a float)
        stw r0, 0x14(r1)
        lis r0, 0x4330
        stw r0, 0x10(r1)
        stw r0, 0x18(r1)
        lis r0, 0x8000
        stw r0, 0x1C(r1)
        lfd f1, 0x10(r1)
        lfd f0, 0x18(r1)
        fsub f1, f1, f0
        frsp f1, f1
la_34s: stfs f1, 0x%(st_t)X(r27)
        b la_out
la_35:  cmpwi r29, 35
        bne la_36
        li r0, 0                        # timer: start at z seconds / stop
        stb r0, 0x%(st_flag1)X(r27)
        stb r0, 0x%(st_flag)X(r27)
        cmpwi r28, 0
        bne la_out
        lfs f1, 0x%(ev8)X(r31)
        %(f60)s
        fmuls f1, f1, f0
        stfs f1, 0x%(st_t)X(r27)
        li r0, 1
        stb r0, 0x%(st_flag)X(r27)
        b la_out
la_36:  cmpwi r29, 36
        bne la_out
        lfs f1, 0x%(ev4)X(r31)          # trigger: 1.8's codes (g_trig)
        mr r3, r30
        bl g_trig
la_out: lmw r26, 0x38(r1)
        lwz r0, 0x54(r1)
        mtlr r0
        addi r1, r1, 0x50
        blr

lg_attack:                              # (hurting shapes' point _tag_HRT, stage, gimmick, f1 the damage): its attack
        stwu r1, -0xD0(r1)              # as 2.7's hurter makes it (StageBase's fill 0x0314C218, the point's angle and
        mflr r0                         # growth, _tag_HRK's base / set / effect) with the new damage, given to its
        stw r0, 0xD4(r1)                # gimmick again (as_set_attack_data 0x031343CC)
        stmw r26, 0xB8(r1)
        mr r31, r3
        mr r30, r4
        mr r27, r5
        stfs f1, 0xB0(r1)
        mr r3, r30
        li r4, 0
        addi r5, r1, 0x20
        bl 0x%(fill)08X
        lfs f0, 0xB0(r1)
        stfs f0, 0x3C(r1)
        lfs f1, 0x%(ev4)X(r31)
        bl g_int
        stw r3, 0x44(r1)
        lfs f1, 0x%(ev8)X(r31)
        bl g_int
        stw r3, 0x48(r1)
        stw r30, 0xA0(r1)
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
        beq lat_s
        lfs f1, 0x%(ev)X(r26)
        bl g_int
        stw r3, 0x50(r1)
        lfs f1, 0x%(ev4)X(r26)
        bl g_int
        stw r3, 0x4C(r1)
        lfs f1, 0x%(ev8)X(r26)
        bl g_int
        stb r3, 0x67(r1)
lat_s:  mr r3, r27
        li r4, 0
        addi r5, r1, 0x24
        bl 0x%(set_attack)08X
        lmw r26, 0xB8(r1)
        lwz r0, 0xD4(r1)
        mtlr r0
        addi r1, r1, 0xD0
        blr
'''.replace('%(maxsub)s', _maxsub()).replace('%(hzchain)s', _hz_chain())


def params(d):
    from .stage_gimmicks import call, word, hi, lo
    from .stage_hazards_asm import fimm
    d.update(lgc_hi=hi(word('_LGC')), lgc_lo=lo(word('_LGC')), st_op=ST_OP, max_instr=MAX_INSTR, max_vars=MAX_VARS,
             max_timers=MAX_TIMERS, max_contacts=MAX_CONTACTS, not_=NOT, points4=d['points'] + 4,
             random=call(RANDOM), settings=call(SETTINGS), lg_f180=fimm('f0', 180.0, 0x14))
    d['not'] = NOT
    for k, (tag, _l) in HAZARD_KINDS.items():
        d['lgk%d_hi' % k], d['lgk%d_lo' % k] = hi(word('_' + tag)), lo(word('_' + tag))
    return d


def point(n, op, sub=0, y=0.0, z=0.0, text=''):
    """(subname, x, y, z) of the program's n-th point (1: the header)"""
    tag = '_tag_LGC%04d' % n + ('_' + text if text else '')
    return tag, float(op * 1000 + sub), float(y), float(z)


def encode(instrs, name='Logic'):
    """[(subname, x, y, z)] of a program: instrs [(op, variant, y, z, text)] after the header (x 1, y N)"""
    out = [('_tag_LGC0001' + ('_' + name if name else ''), 1.0, float(len(instrs) + 1), 0.0)]
    for i, ins in enumerate(instrs):
        op, sub, y, z, text = (tuple(ins) + (0, 0.0, 0.0, ''))[:5]
        out.append(point(i + 2, op, sub, y, z, text))
    return out
