# Cementoss's cave: the hooks into the game (tools/cementoss_cave.py links them with tools/cementoss_cave.c).
# Symbols from the linker (--defsym): UE_OUT (the acmd_ext cave's user_entry return: f1 to a read), VAR_PREV (what
# hv_var's hvv_zero branched to before: Line_Test's lt_var), MGR_UPDATE (0x02D48510), INIT_BACK (0x02D47B2C),
# PANEL_PREV (the damage panel update's previous target).

        .text
        .globl cem_var_hook
        .globl cem_frame_hook
        .globl cem_init_hook
        .globl cem_panel_hook
        .globl cem_log_hook
        .globl cem_pair_hook

# --- from hv_var's hvv_zero (inside user_entry's frame: r31 WorkModule, r30 index, r29 write, the written float at
#     0x18(r1)); ours 0x3DB - 0x3E8 (v3.1: 0x3E5 the up special HUD word, 0x3E6 a ramp belt; v3.3.1: 0x3E7 the hitbox ids that hit;
#     v3.3.2: 0x3E8 the hit group; v3.3.4: 0x3E9 - 0x3EF the blocks' damage, full size, placement and the balls' sweep;
#     v3.3.5: 0x3F0 - 0x3F7 the platforms (CEM_PLAT, CEM_PDX, CEM_PDY; the rest reserved: read 0)), the rest to the
#     previous chain (the diag caves' 0x3F0 - 0x3FF writes are not in a build with this cave)
cem_var_hook:
        cmplwi 30, 0x3DB
        blt 1f
        cmplwi 30, 0x3F7
        bgt 1f
        mr 3, 31
        mr 4, 30
        mr 5, 29
        lfs 1, 0x18(1)
        bl cem_var
        b UE_OUT
1:      b VAR_PREV

# --- the ground manager's per-frame update (0x02FF4F18: bl 0x02D48510, r3 the manager): ours first
cem_frame_hook:
        stwu 1, -0x20(1)
        mflr 0
        stw 0, 0x24(1)
        stw 3, 0x10(1)
        bl cem_tick
        lwz 3, 0x10(1)
        lwz 0, 0x24(1)
        mtlr 0
        addi 1, 1, 0x20
        b MGR_UPDATE

# --- the ground manager's init (0x02D47B28, its first word stwu r1, -0x40(r1)): the table cleared, the arguments
#     (r3 - r10) kept
cem_init_hook:
        stwu 1, -0x40(1)
        mflr 0
        stw 0, 0x44(1)
        stw 3, 0x10(1)
        stw 4, 0x14(1)
        stw 5, 0x18(1)
        stw 6, 0x1C(1)
        stw 7, 0x20(1)
        stw 8, 0x24(1)
        stw 9, 0x28(1)
        stw 10, 0x2C(1)
        bl cem_reset
        lwz 3, 0x10(1)
        lwz 4, 0x14(1)
        lwz 5, 0x18(1)
        lwz 6, 0x1C(1)
        lwz 7, 0x20(1)
        lwz 8, 0x24(1)
        lwz 9, 0x28(1)
        lwz 10, 0x2C(1)
        lwz 0, 0x44(1)
        mtlr 0
        addi 1, 1, 0x40
        stwu 1, -0x40(1)                # the replaced word
        b INIT_BACK

# --- the damage panel's update (its vtable +0x3C, r3 the panel): the previous update (Greninja's gauge, the trait
#     badge, the game's), then his skill HUD (cem_panel)
cem_panel_hook:
        stwu 1, -0x20(1)
        mflr 0
        stw 0, 0x24(1)
        stw 31, 0x1C(1)
        mr 31, 3
        bl PANEL_PREV
        stw 3, 0x10(1)
        mr 3, 31
        bl cem_panel
        lwz 3, 0x10(1)
        lwz 31, 0x1C(1)
        lwz 0, 0x24(1)
        mtlr 0
        addi 1, 1, 0x20
        blr

# --- v3.3.2 (cem12): the hit log's question (0x02C0F2E4: b 0x02C1118C, r3 the attack entry, r4 the other container,
#     r5 its object id, r6 its type): 1 (already hit: skip) when the entry's object is in a hit group that has hit that
#     object (cem_hg_blocked), else the game's own search with r3 - r6 as they came
cem_log_hook:
        stwu 1, -0x30(1)
        mflr 0
        stw 0, 0x34(1)
        stw 3, 0x10(1)
        stw 4, 0x14(1)
        stw 5, 0x18(1)
        stw 6, 0x1C(1)
        mr 4, 5
        mr 5, 6
        bl cem_hg_blocked
        cmpwi 3, 0
        lwz 0, 0x34(1)
        mtlr 0
        bne 2f
        lwz 3, 0x10(1)
        lwz 4, 0x14(1)
        lwz 5, 0x18(1)
        lwz 6, 0x1C(1)
        addi 1, 1, 0x30
        b LOG_SEARCH
2:      li 3, 1
        addi 1, 1, 0x30
        blr

# --- v3.3.4 (cem14): the battle step's collision pair pass (0x02FF5118: bl 0x02C117F4, r3 the collision manager): the
#     blocks' hits (cem_hitpass: the attack list as the objects' updates filled it this frame) first, then the game's pass
cem_pair_hook:
        stwu 1, -0x20(1)
        mflr 0
        stw 0, 0x24(1)
        stw 3, 0x10(1)
        bl cem_hitpass
        lwz 3, 0x10(1)
        lwz 0, 0x24(1)
        mtlr 0
        addi 1, 1, 0x20
        b PAIR_UPDATE
