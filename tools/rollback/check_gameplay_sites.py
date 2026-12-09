#!/usr/bin/env python3
"""Check the code the gameplay checksum (Cemu patches 0004 / 0005) and 0005's load hold rely on, in cross_f.rpx files.

    check_gameplay_sites.py cross_f.rpx [more.rpx ...]

0004 adds no hook: it reads the game's objects through pointers and offsets read in the vanilla v288 executable
(cemu/README.md "Gameplay checksum (0004)"). Each site below is one instruction whose immediate is such an offset, a
stride or a global; the check disassembles it in each file and compares the text. 0005 adds the FighterManager's
entries and the load hold's two hook sites with the code around them (cemu/README.md "Match-end freeze and match records
(0005)"); the match clock (.bss 0x104881F0) has no instruction that addresses it, so it isn't checked here. 0006 adds the
game-set byte (the E line) and the re-make gate's and the victory trace's hook sites with the code around them (cemu/README.md
"Match end and the re-make hold (0006)"). 0007 (rollback) adds the main loop's scene-step call and return (the re-run calls
the step the same way and hooks its return), the main loop's words a re-run frame gets from its first run, the effect manager's
request (hooked: de-duplicated in re-runs), its kill facade and the root heap's creator (cemu/README.md "Rollback harness
(0007)"); 0008 adds the main loop's draw side and what it runs (a re-run now runs whole passes); 0009 the render thread's loop
(its handover is two OS events, which the snapshot leaves out); 0010 where the effect heap is found (now in the snapshot) and the
effect manager's lists whose nodes come from the game's small-object allocator (why the manager can't be left out alone); 0011 the game's GX2RSetAttributeBuffer call and the pass counter's getter; 0013 the animation heap's set-up; 0014 the draw-side code run 7's second rollback crashed in; 0015 the match clock's writer; 0016 the step's store to its source; 0017 the sound handle code; 0018 the sound starts' voice makers, the present and vsync
wait re-run passes skip, and run 11's crash site; 0019 NU's command manager handshake run 12 deadlocked in; 0020 the model render data's teardown and release loops; 0021 the model destructors' releases; 0022 the other sound start paths and the effect library's deferred free; 0023 the scene render's draw and run 16's freeze site; 0024 the draw side's
wait for it; 0027 the sound thread's voice-list walk; 0028 the effect kill; 0029 the draw side's list walk run 22 crashed in; 0030 the scene render's kick; 0035 the render loop's return from its start event; 0036 the sound engine's command allocator; 0046 the render data's constructor and its four stores into [model + 0x6E4]; 0048 NU's scene manager, the hide's instance list and the scenes' remove; 0039 the draw side's wait and its return; 0142 the model destructors' vtable loads (with the release's slot and where a skipped one goes on), NU's graphics allocator's free and allocation (and the ActorObject's delete that frees through it), a bone-bound part's matrix block handed to the GPU and the matrix palette's update's end; 0144 NU's command manager's update node's retire and constructor, the hand-over's retire walk and the CommandInitialState's empty retire; 0145 the players' control byte (FighterManager +0xA7): its store in start_battle and a fighter's read; 0146 the effect manager's end marker (16 words of 0xCAFEBEEF at its arena's pointer after the frame's effect lists) and the calls around it; 0147 the results screen's "confirms here" read (PLAYERINFO +0x54 bit 31) in the panel builder and the code around it, and the one other reader of that bit; 0148 the match copy's three hook sites (the match set-up's entry 0x02176C04, its SETTINGS step 0x02176C60, the stage step 0x03014E68), the getters of MENUSAVE / MODE / SETTINGS and the fields the copy writes (the stage kinds' limit 0x03014720 differs between the exes by design and is read at run time). Exit 0 when every site matches in every file. Needs capstone.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rpx_patch  # noqa: E402

# (address, expected disassembly, what it shows)
SITES = [
    (0x02BF20AC, "lwz r10, 0x184c(r12)", "object holder [0x1035184C] (with lis r12, 0x1035 at 0x02BF2070)"),
    (0x02BF20B0, "lwz r5, 0(r10)", "holder +0: the fighter manager"),
    (0x02BF20C0, "lwz r5, 4(r11)", "holder +4: the weapon manager"),
    (0x02BF20F0, "lwz r5, 0x10(r12)", "holder +0x10: the item manager"),
    (0x02BF4A88, "lwz r0, 8(r5)", "manager +8: capacity"),
    (0x02BF4A98, "mulli r11, r10, 0x76b0", "fighter entry stride"),
    (0x02BF4A9C, "lwz r12, 0(r5)", "manager +0: entries"),
    (0x02BF4B34, "mulli r11, r10, 0x1e20", "weapon entry stride"),
    (0x02BF4BD0, "mulli r11, r10, 0x34d8", "category 2 entry stride"),
    (0x02BF4C6C, "mulli r11, r10, 0x170", "category 3 entry stride"),
    (0x02BF4D08, "mulli r11, r10, 0x3b88", "item entry stride"),
    (0x02BEF620, "lbz r12, 0x1e(r12)", "entry +0x1E: live (>= 4)"),
    (0x02BEF638, "lwz r3, 0xc(r12)", "entry +0xC: the module accessor"),
    (0x030B2AC8, "lwz r3, 0x18(r12)", "accessor +0x18: PostureModule (MSC wrapper 0x14)"),
    (0x030B2BA8, "lwz r3, 0x20(r12)", "accessor +0x20: StatusModule (MSC wrapper 0x18)"),
    (0x030B2B38, "lwz r3, 0x28(r12)", "accessor +0x28: WorkModule (MSC wrapper 0x16)"),
    (0x030B29E8, "lwz r3, 0x34(r12)", "accessor +0x34: KineticModule (MSC wrapper 0x10)"),
    (0x030B2A58, "lwz r3, 0x44(r12)", "accessor +0x44: MotionModule (MSC wrapper 0x12)"),
    (0x030B2FD4, "lwz r3, 0x54(r12)", "accessor +0x54: DamageModule (MSC wrapper 0x25)"),
    (0x02E56354, "addi r3, r3, 0x10", "fighter PostureModule: position +0x10"),
    (0x02E56364, "lfs f1, 0x60(r3)", "fighter PostureModule: facing +0x60"),
    (0x0200B02C, "addi r3, r3, 0x10", "base PostureModule: position +0x10"),
    (0x0200B03C, "lfs f1, 0x60(r3)", "base PostureModule: facing +0x60"),
    (0x02E885AC, "lwz r3, 0x48(r3)", "fighter StatusModule: status kind +0x48"),
    (0x0200DCA4, "lwz r3, 0x48(r3)", "base StatusModule: status kind +0x48"),
    (0x02C64C08, "lwz r3, 0x38(r3)", "MotionModule: motion kind +0x38"),
    (0x02C64C28, "lfs f1, 0x3c(r3)", "MotionModule: frame +0x3C"),
    (0x02C4FEA8, "addi r10, r3, 0x18", "KineticModule: energies at +0x18"),
    (0x02C4FEAC, "slwi r0, r4, 4", "KineticModule: 0x10 an energy"),
    (0x02C5090C, "lwz r12, 0xc(r3)", "KineticModule: energy count +0xC"),
    (0x02C50934, "lbz r0, 0x18(r12)", "energy: enabled +0x18"),
    (0x02C50940, "lfs f11, 0(r12)", "energy: speed x +0"),
    (0x02C50944, "lfs f12, 4(r12)", "energy: speed y +4"),
    (0x02C23D44, "lwz r0, 0x7c(r10)", "DamageModuleF(0) -> vt +0x7C"),
    (0x02C22ECC, "mulli r12, r4, 0xe4", "DamageModule: 0xE4 a damage record"),
    (0x02C22ED0, "lwz r0, 0xc(r3)", "DamageModule: the records at [+0xC]"),
    (0x02F1DBE8, "lwz r0, 8(r3)", "fighter WorkModule get_float: tables at [+8]"),
    (0x02F1DBF4, "lwz r0, 4(r12)", "WorkModule table: values at [+4]"),
    (0x02D54444, "lwz r7, 0x10(r31)", "ground pool cursor +0x10"),
    (0x02D54448, "lwz r0, 0xc(r31)", "ground pool capacity +0xC"),
    (0x02D54464, "lwz r11, 0x14(r31)", "ground pool +0x14"),
    (0x02D54474, "mulli r9, r12, 0x88", "0x88 a ground"),
    (0x02D5447C, "lhz r9, 0x70(r8)", "ground free when +0x70 == 0xFFFF"),
    (0x02D545D0, "lwz r0, 0x40(r31)", "vertex pool capacity +0x40"),
    (0x02D545EC, "lwz r11, 0x48(r31)", "vertex pool +0x48"),
    (0x02D545FC, "mulli r9, r12, 0x38", "0x38 a vertex"),
    (0x02D54604, "lhz r9, 0x30(r8)", "vertex free when +0x30 == 0xFFFF"),
    (0x02D49E80, "lwz r0, 0x78(r31)", "handle pool capacity +0x78"),
    (0x02D49E9C, "lwz r11, 0x80(r31)", "handle pool +0x80"),
    (0x02D49EAC, "mulli r9, r12, 0x170", "0x170 a handle"),
    (0x02D49EB4, "lhz r9, 0x160(r8)", "handle free when +0x160 == 0xFFFF"),
    (0x02FFFB64, "lis r31, 0x1047", "the battle singleton 0x10470D00 (0x02FFFB4C returns it)"),
    (0x02FFFB6C, "addi r31, r31, 0xd00", "the battle singleton 0x10470D00"),
    (0x02FFFF34, "mr r3, r31", "0x02FFFB4C returns it"),
    (0x02FFA104, "lfs f1, 0x1c(r3)", "the game speed: singleton +0x1C (the stage update's rate)"),
    (0x02FF4EDC, "bl 0x3164b80", "the battle step updates the stage (0x03164B80)"),
    (0x03164E24, "lwz r6, 0x2c(r11)", "the stage update: stage vt +0x2C (vtable at stage +0x111C)"),
    # 0005: the match records (G fields fm / e<i>)
    (0x02FCED34, "lwz r8, 0x18(r11)", "FighterManager +0x18: the entry count (the victory controller's loop)"),
    (0x02FCED48, "lwz r0, 0x24(r10)", "FighterManager +0x24 + 4 x i: FighterEntry i"),
    # 0005: the load hold (the match-end freeze); the two hook sites and what they rely on
    (0x02FCEF68, "bl 0x28fa85c", "victory controller sub-state 3: are the player's new portraits ready?"),
    (0x02FCEF94, "li r11, 4", "... then sub-state 4 (0x02FCE1B8 then re-makes the fighter)"),
    (0x028FA890, "bl 0x266348c", "ready = panel A's ready byte ..."),
    (0x028FA8A8, "bl 0x266fcb8", "... and panel B's"),
    (0x026634AC, "lbz r3, 0x2ff4(r12)", "panel A: ready byte slot x 0x30C0 + 0x2FF4"),
    (0x0266FCD8, "lbz r3, 0x3240(r12)", "panel B: ready byte slot x 0x3240 + 0x3240"),
    (0x026610C8, "or. r31, r4, r4", "panel A slot update: r31 = the slot"),
    (0x026610CC, "mr r30, r3", "panel A slot update: r30 = the panel"),
    (0x02661110, "bl 0x266100c", "panel A: are the slot's 3 textures loaded? (the poll)"),
    (0x02661114, "cmpwi r3, 0", "panel A: HOOK SITE (0005 load hold A)"),
    (0x02661168, "li r12, 5", "panel A: textures swapped in, ready 5 updates later"),
    (0x0266DBC4, "or. r31, r4, r4", "panel B slot update: r31 = the slot"),
    (0x0266DBC8, "mr r30, r3", "panel B slot update: r30 = the panel"),
    (0x0266DC0C, "bl 0x266db08", "panel B: are the slot's 3 textures loaded? (the poll)"),
    (0x0266DC10, "cmpwi r3, 0", "panel B: HOOK SITE (0005 load hold B)"),
    (0x0266DC60, "li r0, 5", "panel B: textures swapped in, ready 5 updates later"),
    (0x0266104C, "bl 0x2900d84", "panel A's poll asks the UI texture manager (0x02900D84)"),
    (0x0266DB48, "bl 0x2900d84", "panel B's poll asks the UI texture manager (0x02900D84)"),
    # 0006: the match's end (the E line) and the re-make gate / victory trace
    (0x02E4FC60, "stb r0, 0xa8(r3)", "0x02E4FC4C (game set): FighterManager +0xA8 = 1"),
    (0x02E4FC70, "stb r11, 0xdac(r12)", "... and each entry's +0xDAC / +0xDAD cleared"),
    (0x02E4FBF8, "stb r10, 0xa8(r3)", "0x02E4FBE0 (the match's start) clears +0xA8"),
    (0x02DDC06C, "lbz r9, 0xa8(r9)", "a fighter's code reads the game-set byte"),
    (0x02FCE280, "lwzx r11, r25, r29", "re-make step 0x02FCE1B4: r11 = the player's state (+0xA0 + 4 x player)"),
    (0x02FCE284, "cmpwi r11, 3", "re-make step: HOOK SITE (0006 re-make gate)"),
    (0x02FCE2AC, "bl 0x2a4b6b4", "state 3 / sub-state 4: the sync manager's wait for the player's id"),
    (0x02FCE2BC, "stwx r24, r25, r29", "... then state 4"),
    (0x02FCE2C8, "cmpwi r11, 4", "state 4: re-make (r11 not read after this compare)"),
    (0x02FCE2D4, "bl 0x2e45c04", "state 4: the fighter is re-made (0x02E45C04)"),
    (0x02FCE458, "stwx r20, r25, r29", "after the re-make: state 0"),
    (0x02FCE644, "bl 0x2fce1b4", "the victory controller's update runs the re-make step"),
    (0x02FCED64, "lwzx r4, r31, r22", "sync task 0x02FCECB8: r4 = the player's state"),
    (0x02FCED68, "cmpwi r4, 2", "sync task: HOOK SITE (0006 victory trace)"),
    (0x02FCED74, "bl 0x2e46594", "state 2: wait for the FighterEntry (+0x14F5)"),
    (0x02FCEE1C, "lbzx r0, r16, r18", "state 3: the sub-state (+0xC0 + player)"),
    # 0007: rollback. The re-run calls the scene step the way the main loop does, returning to its own return address
    (0x033FA7D4, "lwz r11, 0x160(r31)", "main loop: the framework's vtable at +0x160 (the scene-step hook)"),
    (0x033FA7D8, "lwz r12, 0x14(r11)", "... vt +0x14: the scene step"),
    (0x033FA7DC, "mtctr r12", "..."),
    (0x033FA7E0, "mr r3, r31", "... r3 = the framework"),
    (0x033FA7E4, "bctrl", "... the call"),
    (0x033FA7E8, "cmpwi r18, 1", "its return: HOOK SITE (0007 the re-run's end)"),
    # 0007: the main loop's words a re-run frame gets from its first run (not restored)
    (0x033FA754, "stw r4, -0x4570(r28)", "the frame time (us) at 0x1042BA90"),
    (0x033FAA7C, "stw r5, -0x456c(r27)", "the pass count at 0x1042BA94, once a pass"),
    (0x033F3B70, "stw r11, -0x4644(r12)", "the frame pacer: steps run in this pass, 0x1042B9BC"),
    (0x033F3990, "stw r5, -0x4644(r6)", "the pacer's update resets it each pass"),
    (0x033F3988, "stb r5, -0x4636(r9)", "... and the catching-up flag 0x1042B9CA"),
    # 0007: effects. The manager's request (de-duplicated in re-runs) and kill
    (0x032F00A0, "stwu r1, -0x48(r1)", "the effect manager's request (mgr, r4-r10, two stack words) -> handle: HOOK SITE (0007)"),
    (0x032F00E8, "bl 0x4b80698", "... locks the manager's mutex"),
    (0x032F01CC, "lwz r7, 0xb4(r28)", "... the handle serial +0xB4"),
    (0x032F01DC, "stw r27, 0xb4(r28)", "... serial + 1"),
    (0x032F01E0, "rlwimi r27, r8, 0x18, 0, 7", "... handle = (pool index << 24) | serial"),
    (0x032F0174, "li r3, 0", "... its refusals return 0: HOOK SITE (0007)"),
    (0x032F0250, "mr r3, r30", "... its return with the handle: HOOK SITE (0007)"),
    (0x0334C614, "bl 0x32f00a0", "facade 0x0334C5C0 calls it"),
    (0x0334C688, "bl 0x32f00a0", "facade 0x0334C634 calls it"),
    (0x0334C6A8, "mr r0, r3", "facade kill(handle, flag) (0007 kills a misprediction's effects with it)"),
    (0x0334C6B0, "lis r3, 0x1035", "... the effect manager [0x10353CA4]"),
    (0x0334C6B4, "lwz r3, 0x3ca4(r3)", "..."),
    (0x0334C6BC, "b 0x32f0268", "... the manager's kill"),
    # 0007: the root heap's creator (the snapshot's main region, found by its caller)
    (0x03374514, "bl 0x4b7fd88", "MEM_ARENA_2's set-up creates the root heap (MEMCreateExpHeapEx; returns to 0x03374518)"),
    # 0008: what runs between two steps, which a re-run now runs too (whole passes): the main loop's draw side and what it does
    (0x033FA794, "lwz r9, 0x160(r31)", "main loop: the framework's vtable, before the step"),
    (0x033FA798, "lwz r10, 0x2c(r9)", "... vt +0x2C: the draw side (0x023A8150)"),
    (0x033FA7A4, "bctrl", "... the call, once a pass"),
    (0x023A816C, "bl 0x2a68694", "the draw side: the managers' draws, then the scene's"),
    (0x02A686F8, "bl 0x33b9c98", "... the scene's draw (scene vt +0x84; the battle scene's 0x02FF53FC)"),
    (0x02FF5460, "bl 0x2bf3c68", "the battle scene's draw: the object world's draw phase (object vt +0x214)"),
    (0x02FF54A0, "bl 0x2d88b28", "... the effects' per-frame update (0x02D88xxx -> the effect manager's 0x032EFAE4)"),
    (0x02FF54A4, "bl 0x2d88c18", "..."),
    (0x023A7DDC, "bl 0x33f3bc4", "the scene step reads the frame pacer's catching-up flag (another path when set)"),
    # 0009: core0_scene_render's loop (entry 0x0330218C, its object's events): wait for a frame, say it's taken, render it
    (0x03302244, "addi r4, r4, 0x218c", "the render thread's entry 0x0330218C (OSCreateThread in 0x03302208)"),
    (0x033021A8, "addi r3, r31, 0x2618", "... the event it waits on for a frame (object +0x2618)"),
    (0x033021B0, "bl 0x4b80950", "... waits"),
    (0x033021B4, "addi r3, r31, 0x263c", "... the event it signals when it takes one (object +0x263C)"),
    (0x033021B8, "bl 0x4b80a90", "... signals"),
    (0x033021CC, "bl 0x3333a48", "... renders the frame (on [0x10423DCC])"),
    # 0010: the effect heap is in the snapshot, found from the effect manager's +0 / +4; why the manager can't be left out alone
    (0x032EF810, "lwz r4, 0(r29)", "the effect manager's set-up 0x032EF7D4: the effect heap's start, manager +0"),
    (0x032EF818, "lwz r5, 4(r29)", "... its size, manager +4"),
    (0x032EF824, "bl 0x4a49aa0", "... NU's heap code makes the heap (the logged creator 0x04A49AC4)"),
    (0x032EE30C, "addi r3, r31, 0x44", "the manager's per-frame release 0x032EE2E0: its resource lists at +0x44"),
    (0x032EE310, "bl 0x32f3090", "... moves entries between them"),
    (0x032F337C, "bl 0x32f4190", "... and sorts the list at +0x44 +0x28 (std::list::sort: loops while its count is non-zero; run 3's spin)"),
    (0x032F3F04, "bl 0x3376098", "the lists' 12-byte nodes come from the game's small-object allocator ..."),
    (0x033760AC, "addi r3, r3, 0x5a54", "... at 0x10575A54 (.data, in the snapshot)"),
    # 0011: the game's only GX2RSetAttributeBuffer call (run 4's log.txt: offsets past the buffer in re-runs); a state cache at +0x194
    (0x036F3DA8, "bl 0x4b7b938", "NU's attribute-buffer setter 0x036F3CE4: GX2RSetAttributeBuffer (the import's REL24 call)"),
    (0x036F3D0C, "addi r22, r27, 0x194", "... the buffers / offsets set last (+0x194): skipped when unchanged"),
    # 0011: the main loop's pass counter, the excluded loop word 0x1042BA94: read only by the replay input recorder (0x02A48B58)
    (0x033FB610, "lwz r3, -0x456c(r3)", "the pass counter's getter 0x033FB60C (0x1042BA94, left out: host-timed)"),
    # 0013: the animation heap (region anim): its block from MEM_ARENA_2's bump allocator, the start kept at [0x1042428C]
    (0x0332630C, "lis r31, 0x1042", "the animation heap's set-up 0x033262FC: [0x1042428C] ..."),
    (0x03326314, "bl 0x33746fc", "... the block from MEM_ARENA_2's bump allocator (its size from the call at 0x03326310, decoded at run time)"),
    (0x03326318, "stw r3, 0x428c(r31)", "... its start at 0x1042428C"),
    (0x03326328, "bl 0x36c94c4", "... the heap made over it (its allocator at [0x1057DBD8])"),
    (0x03326394, "li r4, 0x340", "a model instance's motion object (0x0332637C): 0x340 bytes from that heap"),
    # 0014: run 7's second-rollback crash on the draw side: a list walk over children at +0x94 (next at +0x24, vtable at +0x18)
    (0x032CD62C, "lwz r29, 0x94(r31)", "0x032CCFFC's walk over its children (+0x94, next +0x24) ..."),
    (0x032CD63C, "lwz r0, 0x8c(r8)", "... calling each one's vtable +0x8C (vtable at +0x18) with (child, owner + 0x44)"),
    (0x03092828, "lwz r12, 0x5bc(r27)", "... the child's +0x8C for vtable 0x1015547C (0x03092728): its +0x5BC, null in run 7 ..."),
    (0x0309282C, "lwz r8, 0x1c(r12)", "... read at +0x1C: the access violation at guest 0x0000001C"),
    # 0015: the match clock's writer (run 8's traced pass): 0x02FD3454 copies its object's +0x314 into [[obj+0x14]+0x12688+0x150]
    (0x02FD3478, "lwz r11, 0x14(r26)", "0x02FD3454 (called at 0x02FD4A5C): [obj + 0x14] ..."),
    (0x02FD347C, "addi r31, r31, 0x2688", "... + 0x12688 ..."),
    (0x02FD3480, "lwz r0, 0x314(r26)", "... the value: obj + 0x314 ..."),
    (0x02FD348C, "stw r0, 0x150(r12)", "... stored at + 0x150: the match clock 0x104881F0"),
    (0x02FD4A5C, "bl 0x2fd3454", "its caller"),
    (0x02FD7CC4, "stw r4, 0x314(r3)", "the only direct store to +0x314: a setter in vtable 0x1014C730 (slot +0xD8)"),
    # 0016: run 9's chain: the step's store to the clock object's +0x314 (0x12B60A94 in run 9), through a pointer
    (0x02FCF638, "lwz r9, 0(r11)", "the value stored into the clock object's +0x314 in the step ..."),
    (0x02FCF640, "stw r9, 0(r8)", "... at 0x02FCF640 (r8 = obj + 0x314)"),
    # 0017: sound handles { +0 object, +4 generation, +8 magic 0x00876500, +0xC flag }; the object's refcount at +0x18
    (0x036733C0, "mflr r0", "a handle's release 0x036733C0: HOOK SITE (0017) ..."),
    (0x036733D4, "lwz r12, 0(r31)", "... its object ..."),
    (0x036733EC, "bl 0x3678c08", "... the generation check ([0x10446614]) ..."),
    (0x03673400, "bl 0x3674668", "... the object's refcount down (+0x18)"),
    (0x03673424, "mflr r0", "a handle's attach 0x03673424: HOOK SITE (0017) ..."),
    (0x03673488, "bl 0x36733c0", "... releases the old object ..."),
    (0x03673494, "bl 0x3674660", "... and takes a reference on the new one"),
    (0x03673234, "mflr r0", "a handle's check 0x03673234: HOOK SITE (0017) ..."),
    (0x03673298, "lwz r11, 0x2c(r3)", "... the object's vtable +0x2C, slot +0x24"),
    (0x03678DC0, "lwz r0, 0x6c(r12)", "run 10's crash: 0x03678D80 calls the handle's object's slot +0x6C"),
    (0x03674664, "b 0x369945c", "the refcount: an atomic increment ..."),
    (0x0367466C, "b 0x3699478", "... and decrement"),
    # 0018: the SoundModule's two start paths: release the handle, make a voice (a NUS command), attach the handle to it
    (0x033F191C, "bl 0x3673854", "the SoundModule's start 0x03673854 ..."),
    (0x033F1948, "bl 0x3673974", "... and its other start"),
    (0x03673934, "bl 0x36768f0", "start 0x03673854's voice maker: HOOK SITE (0018; r3 player, r4 the sound, r5 out, r28 the handle) ..."),
    (0x03673950, "bl 0x3673424", "... then the handle's attach"),
    (0x03673A54, "bl 0x3676fa0", "start 0x03673974's voice maker: HOOK SITE (0018) ..."),
    (0x03673A70, "bl 0x3673424", "... then the handle's attach"),
    # 0018: the present and the vsync wait a re-run pass skips (Cemu's GX2SwapScanBuffers / GX2WaitForVsync), and run 11's crash
    (0x036F4E9C, "bl 0x4b7bd70", "NU's present 0x036F4E88 calls GX2SwapScanBuffers"),
    (0x036F5044, "bl 0x4b7bdd0", "NU's frame wait 0x036F5008 calls GX2WaitForVsync"),
    (0x0341F154, "bl 0x34786d4", "run 11's crash: the model teardown 0x0341EE14 runs 0x034786D4 on [model + 0x6E4] ..."),
    (0x0347870C, "lwz r0, 0x14(r5)", "... which calls each render object's vtable slot +0x14 (lr 0x03478718)"),
    # 0019: run 12's deadlock: NU's command manager handshake { +0 cond, +0x1C mutex, +0x48 a 64-bit state } at manager + 0x120
    (0x036D5130, "bl 0x4b802f8", "the handshake wait 0x036D50D8 reads the state (+0x48) ..."),
    (0x036D5128, "bl 0x4b80a88", "... and waits on the cond (+0) until it equals the wanted value"),
    (0x036ECDF4, "bl 0x36d50d8", "the logic thread's draw side waits for the manager to be idle (state 0) ..."),
    (0x036ED4D4, "bl 0x36d50d8", "... NU::CommandManager waits for work (state 1)"),
    # 0020: the model render data's teardown (HOOK SITE 0x0341F154 above: held while a rollback can reach it) and its release loops
    (0x03478708, "lwz r5, 0(r3)", "0x034786D4's first release loop: an entry's vtable (HOOK SITE 0020: dead entries skipped) ..."),
    (0x03478718, "stwx r31, r28, r30", "... the entry cleared after its release"),
    (0x03478788, "lwz r9, 0(r3)", "the second loop (+0xC): HOOK SITE (0020) ..."),
    (0x03478798, "stw r31, 0xc(r26)", "... cleared"),
    (0x034787C4, "lwz r11, 0(r3)", "the third loop (+0x10): HOOK SITE (0020) ..."),
    (0x034787D4, "stw r31, 0x10(r26)", "... cleared"),
    (0x034787FC, "bl 0x337460c", "the render data deletes itself (flags & 1)"),
    # 0021: the model destructors' releases through a vtable (HOOK SITES: held while a rollback can reach them); run 14 crashed at
    # 0x0341F174 ([model + 0x790]) once 0020 held the call at 0x0341F154
    (0x0341EF94, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F018, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F090, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F128, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F174, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F194, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F1B4, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F3CC, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341DEF8, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x03429870, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x03429890, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x034298B0, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x034298D0, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x03429D9C, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0342E380, "bctrl", "a model destructor's release through a vtable: HOOK SITE (0021)"),
    (0x0341F318, "bl 0x341ee14", "the model base destructor 0x0341F2EC calls the teardown 0x0341EE14"),
    (0x032F2334, "bl 0x4b7b380", "NU::CommandManager calls a display list (run 14's bad calls, lr 0x032F2338)"),
    # 0022: the SoundModule's seven other start paths (called through function pointers): their voice makers' calls (HOOK SITES)
    # and the attaches after them
    (0x03673B80, "bl 0x36771d8", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673B9C, "bl 0x3673424", "... then the handle's attach"),
    (0x03673C68, "bl 0x36777dc", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673C84, "bl 0x3673424", "... then the handle's attach"),
    (0x03673D4C, "bl 0x36779bc", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673D68, "bl 0x3673424", "... then the handle's attach"),
    (0x03673E80, "bl 0x3677c24", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673E94, "bl 0x3673424", "... then the handle's attach"),
    (0x03673F20, "bl 0x3678bb4", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673F2C, "bl 0x3673424", "... then the handle's attach"),
    (0x03673FBC, "bl 0x3677aec", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x03673FD8, "bl 0x3673424", "... then the handle's attach"),
    (0x03674088, "bl 0x3678640", "a sound start's voice maker: HOOK SITE (0022) ..."),
    (0x036740A4, "bl 0x3673424", "... then the handle's attach"),
    # 0022: the effect library's deferred free (HOOK SITE: held while a rollback can reach it); run 15 froze in it
    (0x04A58CFC, "lwz r7, 0x1c(r5)", "0x04A58C8C frees the list of three frames back: the allocator [0x1045581C]'s slot +0x1C ..."),
    (0x04A58D04, "bctrl", "... called here: HOOK SITE (0022)"),
    (0x04A58B2C, "stwx r3, r8, r0", "the deferred free's append: list [0x10CD00E8 + 4i] at count [0x10CD00F4 + 4i] (no bound check)"),
    # 0023: the scene render thread's draw (HOOK SITE: skipped in re-run passes) and the draw side's wait for it; run 16's freeze
    (0x033021CC, "bl 0x3333a48", "core0_scene_render's loop draws the scene: HOOK SITE (0023) ..."),
    (0x033021D4, "bl 0x4b80950", "... signals its done event (+0x2618) ..."),
    (0x033021DC, "bl 0x4b80a90", "... and waits for the next (+0x263C)"),
    (0x033026EC, "bl 0x33026d8", "the draw side waits for the scene render's done event (run 16: 14.4 ms a rollback, lr 0x033026F0): HOOK SITE (0024) ..."),
    (0x033026D8, "addi r3, r3, 0x2618", "... 0x033026D8: OSWaitEvent(+0x2618)"),
    (0x032F2010, "bctrl", "run 16's freeze: the effect allocator 0x032F1FE0 calls its heap's slot +0x1C (lr 0x032F2014)"),
    (0x04A58AF0, "lwz r9, 0x14(r10)", "the effect library's allocation 0x04A58AE0: [0x1045581C]'s slot +0x14"),
    # 0027: run 20's dead audio: nus::DeviceUpdateThread's voice-list walk (17 lists, [0x10573784 + 4i]), spinning on a broken list
    (0x03675910, "bl 0x367459c", "the sound thread's voice-list walk: a list's first voice ..."),
    (0x03675920, "bl 0x3674594", "... the next one ..."),
    (0x036759D4, "bl 0x3674538", "... a finished voice unlinked ..."),
    (0x036759E0, "bl 0x36741a4", "... and given back to its pool"),
    # 0028: an effect killed at once, as the game does it: the manager's kill finds the slot and calls 0x0334F308 ...
    (0x032F02AC, "cmplwi r0, 0x64", "the effect manager's kill: 100 slots ..."),
    (0x032F02B4, "mulli r0, r0, 0x1c0", "... of 0x1C0 bytes (at mgr + 0x1540, the modpack's + 0x4040: 0028 reads the lwzu at 0x032F02BC) ..."),
    (0x032F02C0, "cmplw r0, r28", "... the slot holds the handle ..."),
    (0x032F02DC, "bl 0x334f308", "... and kills it (r4 0: fading; 0028 calls it with r4 1: at once)"),
    (0x0334F3BC, "lwz r3, -0x6f8c(r31)", "0x0334F308 with r4 != 0: the effect library's system [0x10429074] ..."),
    (0x0334F3C0, "bl 0x4a55714", "... kills the emitter set at once"),
    # 0029: run 22's crash: the draw side's walk of the list at 0x10573F08 (0x03306830, called at 0x033026F4)
    (0x033026F4, "bl 0x3306830", "the draw side walks the list at 0x10573F08 ..."),
    (0x033068C0, "bl 0x3352e70", "... calling 0x03352E70 on each node's object (+8): run 22's crash, a node a kill had added"),
    # 0030: the main loop kicks the scene render (HOOK SITE 0x03302E88) before each step: draw / present skips follow that pass
    (0x03302E88, "addi r3, r3, 0x263c", "the scene render's kick 0x03302E88: OSSignalEvent(+0x263C) ... HOOK SITE (0030)"),
    # 0035: the render loop's return from its start event (HOOK SITES): counts the iterations the kicks start
    (0x033021B8, "bl 0x4b80a90", "the render loop's first wait on its start event (OSWaitEvent(+0x263C)) (0035)"),
    (0x033021BC, "lbz r0, 0x2660(r31)", "... returns here: HOOK SITE (0035)"),
    (0x033021DC, "bl 0x4b80a90", "the render loop's wait on its start event in the loop (0035)"),
    (0x033021E0, "lbz r0, 0x2660(r31)", "... returns here: HOOK SITE (0035)"),
    # 0036: the sound engine's command allocator (95 callers in the engine) and the render thread's blocking wait
    (0x03674C00, "mflr r0", "the sound engine's command allocator 0x03674C00: HOOK SITE (0036)"),
    (0x03677B34, "bl 0x3674c00", "... called by a voice creator (0 back: the error path)"),
    (0x04AE1C14, "bl 0x4b80ab8", "the render thread's blocking wait (lr 0x04AE1C18 in run 29: NU's semaphore wait)"),
    # 0039: the draw side's wait for the render and its return (both hooked, timed)
    (0x033026EC, "bl 0x33026d8", "the draw side's wait for the scene render (OSWaitEvent(+0x2618)): HOOK SITE (0024, 0039)"),
    (0x033026F0, "bl 0x3353578", "... its return: HOOK SITE (0039)"),
    (0x033FA7BC, "bl 0x3302e88", "... from the main loop, before the scene step (0x033FA7D4)"),
    # 0046: a model's render data (0x68 bytes, constructor 0x034785F4) stored into [model + 0x6E4] (HOOK SITES: recorded, so a
    # restore that forgets it tears it down first), and the teardown's model register
    (0x034785F4, "mflr r0", "the render data's constructor 0x034785F4 (0x68 bytes, NU model instances per LOD at +0x0 / +0xC / +0x10)"),
    (0x0341DF98, "bl 0x34785f4", "... made for a model ..."),
    (0x0341DF9C, "stw r3, 0x6e4(r29)", "... and stored: HOOK SITE (0046)"),
    (0x03421AB0, "bl 0x34785f4", "... made for a model ..."),
    (0x03421AB8, "stw r12, 0x6e4(r28)", "... and stored: HOOK SITE (0046)"),
    (0x03478C98, "bnel 0x34785f4", "... made by the copy 0x03478C68 ..."),
    (0x034222D4, "bl 0x3478c68", "... called here ..."),
    (0x034222DC, "stw r29, 0x6e4(r30)", "... and stored: HOOK SITE (0046)"),
    (0x0342E420, "bl 0x34785f4", "... made for a model ..."),
    (0x0342E424, "stw r3, 0x6e4(r29)", "... and stored: HOOK SITE (0046)"),
    (0x0341EE20, "mr r31, r3", "the model teardown 0x0341EE14 keeps the model in r31 (0046: the held releases' model)"),
    (0x0341F144, "lwz r3, 0x6e4(r31)", "... its render data, torn down at 0x0341F154 (0020)"),
    # 0048: NU's scene manager and the hide that takes a render data's instances out of its scenes (called before 0046's teardowns)
    (0x03479428, "lwz r3, 0x3dd4(r28)", "the hide's list 0x034793F4: the scene manager [0x10423DD4] (with lis r28, 0x1042 at 0x03479410)"),
    (0x0347942C, "bl 0x33412a0", "... its op 2 request for the LOD's instance +0x0"),
    (0x03479444, "lwz r10, 4(r30)", "... +0x4's object, whose first word is an instance"),
    (0x03479470, "lwz r4, 4(r12)", "... +0x8's object, whose second word is an instance"),
    (0x03479478, "lwz r4, 0xc(r30)", "... the instance +0xC"),
    (0x0347948C, "lwz r4, 0x10(r30)", "... the instance +0x10 (LOD stride 0x14 at 0x034794A4)"),
    (0x03424984, "bl 0x34793f4", "the model's hide 0x03424954 calls it ..."),
    (0x03424988, "lwz r4, 0x6f0(r31)", "... and takes the model's own instance +0x6F0 out too"),
    (0x03340BC0, "addi r27, r28, 0x4c", "the requests' flush 0x03340B7C: the request lists at manager +0x4C"),
    (0x03340C0C, "addi r22, r28, 4", "... the scenes at manager +4 (one per list)"),
    (0x03340CE0, "bl 0x334095c", "... op 2: if the scene holds the instance (0x0334095C) ..."),
    (0x03340CF4, "lwz r0, 0x64(r10)", "... the scene's vt +0x64 takes it out (0048 calls it)"),
    (0x0334095C, "mflr r0", "the holds-it test 0x0334095C (scene, instance)"),
    (0x03340988, "lwz r0, 0x74(r12)", "... walks the scene: vt +0x74 the first instance ..."),
    (0x033409C8, "lwz r12, 0x7c(r11)", "... vt +0x7C the next (0048's census walks it the same way)"),
    # 0142: the model destructors' vtable loads (HOOK SITES: the object, its vtable and the slot checked; a bad one skipped to +0x10)
    (0x0341EF88, "lwz r10, 0(r3)", "the model teardown 0x0341EE14's arrays at +0x750 .. +0x75C: HOOK SITE (0142)"),
    (0x0341EF8C, "lwz r0, 0x14(r10)", "... the release's slot"),
    (0x0341EF98, "lwz r12, 0x76c(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F00C, "lwz r5, 0(r3)", "... its arrays at +0x760 / +0x764: HOOK SITE (0142)"),
    (0x0341F010, "lwz r0, 0x14(r5)", "... the release's slot"),
    (0x0341F01C, "lwz r7, 0x76c(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F084, "lwz r10, 0(r3)", "... its arrays at +0x774 / +0x778: HOOK SITE (0142)"),
    (0x0341F088, "lwz r11, 0x14(r10)", "... the release's slot"),
    (0x0341F094, "lwz r12, 0x77c(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F11C, "lwz r6, 0(r3)", "... its +0x7A8 (slot +0x1C): HOOK SITE (0142)"),
    (0x0341F120, "lwz r7, 0x1c(r6)", "... the release's slot"),
    (0x0341F12C, "stw r30, 0x7a8(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F168, "lwz r8, 0(r3)", "... its +0x790 (NU::ShaderParameterBufferBinder): HOOK SITE (0142)"),
    (0x0341F16C, "lwz r0, 0x14(r8)", "... the release's slot"),
    (0x0341F178, "stw r30, 0x790(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F188, "lwz r10, 0(r3)", "... its +0x2A0 (NU::ShaderParameterBuffer; run 85's crash read its vtable): HOOK SITE (0142)"),
    (0x0341F18C, "lwz r11, 0x14(r10)", "... the release's slot"),
    (0x0341F198, "stw r30, 0x2a0(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F1A8, "lwz r12, 0(r3)", "... its +0x748: HOOK SITE (0142)"),
    (0x0341F1AC, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x0341F1B8, "stw r30, 0x748(r31)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341F3C0, "lwz r8, 0(r3)", "the model base destructor 0x0341F2EC's +0x2A0 (model r30): HOOK SITE (0142)"),
    (0x0341F3C4, "lwz r9, 0x14(r8)", "... the release's slot"),
    (0x0341F3D0, "stw r29, 0x2a0(r30)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0341DEEC, "lwz r12, 0(r3)", "a model destructor 0x0341DE7C's +0x10880 (x4): HOOK SITE (0142)"),
    (0x0341DEF0, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x0341DEFC, "stw r24, 0(r25)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x03429864, "lwz r11, 0(r3)", "a model destructor 0x03429824's +0x860: HOOK SITE (0142)"),
    (0x03429868, "lwz r11, 0x14(r11)", "... the release's slot"),
    (0x03429874, "stw r29, 0x860(r30)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x03429884, "lwz r12, 0(r3)", "... its +0x864: HOOK SITE (0142)"),
    (0x03429888, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x03429894, "stw r29, 0x864(r30)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x034298A4, "lwz r9, 0(r3)", "... its +0x86C: HOOK SITE (0142)"),
    (0x034298A8, "lwz r10, 0x14(r9)", "... the release's slot"),
    (0x034298B4, "stw r29, 0x86c(r30)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x034298C4, "lwz r12, 0(r3)", "... its +0x868: HOOK SITE (0142)"),
    (0x034298C8, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x034298D4, "stw r29, 0x868(r30)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x03429D90, "lwz r12, 0(r3)", "a model destructor 0x03429D44's +0x860 .. +0x868: HOOK SITE (0142)"),
    (0x03429D94, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x03429DA0, "stwx r25, r27, r24", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    (0x0342E374, "lwz r12, 0(r3)", "a model destructor 0x0342E328's +0x14880 (x4): HOOK SITE (0142)"),
    (0x0342E378, "lwz r0, 0x14(r12)", "... the release's slot"),
    (0x0342E384, "stw r25, 0x4000(r27)", "... where a skipped release goes on (the store that zeroes the member, or the loop's count)"),
    # 0142: NU's graphics allocator (NU::ThreadSafeTLSFHeapAllocator, vtable 0x1020012C) and the ActorObject's delete that frees through it
    (0x036D3D5C, "mflr r0", "its free (vt +0x24): HOOK SITE (0142's quarantine)"),
    (0x036D3D98, "addi r3, r31, 0x44", "... the TLSF at +0x44 ({start, size})"),
    (0x036D3DB4, "bl 0x36d4800", "... the TLSF's free (the block's header: the 0x40 bytes before it)"),
    (0x036D3D58, "blr", "its allocation's (vt +0x1C) return: HOOK SITE (0142)"),
    (0x0370E178, "lwz r30, 0x48(r3)", "NU::ActorObject's delete 0x0370E164: its allocator +0x48 ..."),
    (0x0370E19C, "lwz r0, 0x24(r12)", "... frees through its vt +0x24"),
    # 0142: the faces on the GPU (measured): a bone-bound part's matrix block handed to the GPU, a matrix palette's update's end
    (0x036DAB84, "lwz r7, 0(r24)", "the part's draw 0x036DA9C8 after the swap (r23 the block, r26 the actor): HOOK SITE (0142)"),
    (0x036EA6D8, "li r3, 0", "MatrixPalette's update 0x036EA5C4's end (r30 the palette): HOOK SITE (0142)"),
    # 0144: NU's command manager's update nodes (NU::CommandUpdateConstantBuffer, vtable 0x102016B8): the retire (vt +0x24) and the
    # constructor (HOOK SITES: the retire counter), the hand-over's retire walk over +0x54 (0x036ECD78, called at 0x036ED0D8), the
    # CommandInitialState's retire (vt 0x1020811C +0x24: nothing); the face hook (0142's site) reads the block at r21 (the mapping)
    (0x036DF964, "mflr r0", "the update node's retire (lwz r3, 0xC(r3); the buffer's vt +0x54 after it): HOOK SITE (0144)"),
    (0x036DF998, "mflr r0", "the update node's constructor (node r3, buffer r4): HOOK SITE (0144)"),
    (0x036ECD90, "lwz r12, 4(r31)", "the hand-over's retire walk 0x036ECD78: the node's vtable ..."),
    (0x036ECD94, "lwz r0, 0x24(r12)", "... its retire (vt +0x24) ..."),
    (0x036ECD98, "mtctr r0", "..."),
    (0x036ECD9C, "mr r3, r31", "..."),
    (0x036ECDA0, "bctrl", "... called (the next node at node +8) (0144)"),
    (0x03718884, "li r3, 0", "NU::CommandInitialState's retire: li r3, 0 ..."),
    (0x03718888, "blr", "... blr: nothing to retire (0144's put-back keeps the list's head)"),
    # 0145: the players' control (no hook: the probe reads FighterManager [0x102F7024] +0xA7 at each boundary, the control frame's check):
    # FighterManager::start_battle 0x02E4FBDC sets it (frame 221 in every run 87 / 88 session), a fighter's input code reads it
    (0x02E4FC04, "stb r9, 0xa7(r3)", "start_battle 0x02E4FBDC: FighterManager +0xA7 = 1, the players' control (0145)"),
    (0x0274FEFC, "lwz r11, 0x7024(r11)", "a fighter's input code (0x0274FE18): the FighterManager [0x102F7024] ..."),
    (0x0274FF04, "lbz r0, 0xa7(r11)", "... its +0xA7 (input only once set; +0xA8 clear) (0145)"),
    # 0146: the effect manager's per-frame function 0x032EFD04: the frame's effect lists (0x032EF034), then its end marker, 16 words of
    # 0xCAFEBEEF at the arena's pointer (0x032F3CEC's), not advanced (0x032F3D24 with 0), invalidated for the GPU (run 89's crash: in a
    # re-run pass built in the scratch buffer the pointer runs short and the marker lands in a pending list)
    (0x032EFDF4, "bl 0x32ef034", "the per-frame function 0x032EFD04: the frame's effect lists built ..."),
    (0x032EFDFC, "bl 0x32f3cec", "... the arena's pointer (r28 + 0x44) ..."),
    (0x032EFE00, "li r0, 0x10", "... the end marker's loop: HOOK SITE (0146) ..."),
    (0x032EFE04, "lis r9, -0x3501", "... 0xCAFF0000 ..."),
    (0x032EFE08, "addi r10, r3, -4", "..."),
    (0x032EFE0C, "mtctr r0", "... 16 words ..."),
    (0x032EFE10, "addi r9, r9, -0x4111", "... 0xCAFEBEEF ..."),
    (0x032EFE14, "stwu r9, 4(r10)", "..."),
    (0x032EFE18, "bdnz 0x32efe14", "... (0146's HLE goes on at 0x032EFE1C)"),
    (0x032EFE1C, "addi r3, r28, 0x44", "... r3 reloaded: r0, r9, r10 and ctr not read again ..."),
    (0x032EFE24, "bl 0x32f3d24", "... the pointer not advanced (r4 = 0) ..."),
    (0x032EFE3C, "bl 0x4b7b710", "... GX2Invalidate(0x40, the marker, 0x40) (0146)"),
    # 0147: the results screen's panel builder 0x02180C54 (its slot loop: r17 the PLAYERINFO entry, r22 the panel + 0x14, r10 the panel,
    # r30 the results scene): a human's "confirms here" = PLAYERINFO +0x54 bit 31, its pad +9 only then (and results +0x150 clear)
    (0x02181040, "mr r17, r18", "the slot loop's PLAYERINFO entry (r17) ..."),
    (0x02181054, "lbz r9, 2(r17)", "... its kind (+2: 0 human, 1 CPU, 2 none) ..."),
    (0x02181174, "li r12, 1", "... a CPU confirms ..."),
    (0x02181178, "bne 0x2181184", "... a human:"),
    (0x0218117C, "lwz r12, 0x54(r17)", "the human's +0x54: HOOK SITE (0147, the other side's bit cleared first; r12 = the word) ..."),
    (0x02181180, "srwi r12, r12, 0x1f", "... bit 31 (the HLE goes on here) ..."),
    (0x02181188, "stb r12, 0x18(r22)", "... panel +0x2C ..."),
    (0x02181190, "lbz r12, 0x150(r30)", "... results +0x150 ..."),
    (0x0218119C, "lbz r12, 9(r17)", "... the pad index +9 ..."),
    (0x021811AC, "stw r12, 0x344(r10)", "... panel +0x344: the pad it waits for (-1: none) (0147)"),
    # 0147: the one other reader of the 8 slots' bit 31: Tournament mode's popups only (0x02858B58, 0x0285A13C call it)
    (0x02FFD750, "lwz r0, 0x54(r12)", "0x02FFD734 (the humans that confirm, counted): +0x54 ..."),
    (0x02FFD754, "rlwinm. r0, r0, 0, 0, 0", "... bit 31 (0147: called from Tournament mode's popups only)"),
    # 0148: the match copy (F2): its three hook sites and the code around them, the structures' getters and the fields it writes
    (0x02176C04, "mflr r0", "the match set-up's entry (MeleeLocalSequenceScene, the CSS confirmed): HOOK SITE (0148, the guest's hold and copy into D / MODE)"),
    (0x02176C08, "stw r0, 4(r1)", "..."),
    (0x02176C0C, "stwu r1, -0x38(r1)", "..."),
    (0x02176C14, "bl 0x30144e4", "... the rule object"),
    (0x02176C1C, "bl 0x301347c", "... the rules from MODE +0x00 - +0x1A and D +0x458"),
    (0x02176C5C, "bl 0x3013858", "... SETTINGS built"),
    (0x02176C60, "bl 0x30133fc", "... HOOK SITE (0148: the host sends its set-up; the guest's SETTINGS switches)"),
    (0x02176C64, "li r3, 0", "..."),
    (0x02176C68, "bl 0x3014d3c", "... PLAYERINFO from D (after the hooks)"),
    (0x03014E60, "bl 0x300266c", "0x03014E28 (state 4's stage): MENUSAVE"),
    (0x03014E64, "bl 0x2868080", "... D"),
    (0x03014E68, "addi r3, r3, 0x470", "... D +0x470, the stage pick: HOOK SITE (0148: the host sends it, the guest writes the host's)"),
    (0x03014E6C, "bl 0x301480c", "... the stage from it"),
    (0x03014824, "lbz r6, 8(r31)", "0x0301480C: the pick's form at +8"),
    (0x0300268C, "lis r28, 2", "MENUSAVE (D offline) = 0x10470D00 + 0x1B0CC"),
    (0x03002694, "addi r28, r28, -0x4f34", "..."),
    (0x03002A54, "add r3, r31, r28", "..."),
    (0x03001774, "addi r28, r28, 0x27ec", "MODE = 0x10470D00 + 0x127EC + 0x4D54"),
    (0x03001AF8, "addi r12, r28, 0x4d54", "..."),
    (0x03000334, "addi r3, r31, 0x30", "SETTINGS = 0x10470D00 + 0x30"),
    (0x02FFB46C, "addi r3, r3, 0xb58", "MODE +0xB58: the slots' pad entries"),
    (0x0301496C, "mulli r12, r27, 0xc", "0x0301491C: a pad entry 0xC bytes"),
    (0x030149A0, "slwi r12, r27, 7", "... D + slot x 0x80"),
    (0x030149E8, "lbz r12, 0(r25)", "... the pad entry's byte 0"),
    (0x030149F0, "stw r12, 0x9c(r29)", "... PSEL +0x9C (-> PLAYERINFO +9)"),
    (0x030149D4, "addi r4, r26, 0x458", "... D's rules into PSEL +0x74"),
    (0x03014A18, "lhz r12, 0x448(r12)", "... D +0x448 + slot x 2"),
    (0x030134D0, "li r5, 0xa", "0x0301347C: MODE +0x00, 10 bytes"),
    (0x030134E8, "li r5, 8", "... MODE +0x0A, 8 bytes"),
    (0x03013500, "li r5, 9", "... MODE +0x12, 9 bytes"),
    (0x03013530, "lbz r11, 0x45b(r3)", "... D +0x45B, the rule type"),
    (0x028E210C, "lbz r31, 1(r31)", "SEL +1, the name index (0x028E20C0)"),
    (0x02FFC8E4, "cmpwi r4, 0", "0x02FFC8E4: name index 0 = no name"),
    (0x02FFC908, "li r3, 0", "..."),
]


def disasm(d, secs, addr, cache):
    from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
    word = rpx_patch.read_u32(d, secs, addr, cache)
    md = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    ins = list(md.disasm(word.to_bytes(4, "big"), addr))
    if not ins:
        return word, "?"
    return word, ("%s %s" % (ins[0].mnemonic, ins[0].op_str)).strip()


def check(path, out=sys.stdout):
    d, _shoff, _shentsize, secs = rpx_patch.load(path)
    cache = {}
    bad = 0
    for addr, want, what in SITES:
        word, got = disasm(d, secs, addr, cache)
        ok = " ".join(got.split()) == want
        bad += not ok
        print("  %s 0x%08X %08X %-26s %s" % ("ok " if ok else "BAD", addr, word, got, what if ok else "(expected %s: %s)" % (want, what)), file=out)
    return bad


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    total = 0
    for p in argv:
        print(p)
        bad = check(p)
        print("  %d of %d sites differ" % (bad, len(SITES)))
        total += bad
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
