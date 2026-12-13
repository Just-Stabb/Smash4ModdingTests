// Lucario's auraball (weapon kind 0x53, fighter/lucario/script/msc/auraball/auraball.mscsb): the vanilla script
// (decompiled with tools/mscdec, func_0 - func_61 as they were) with Spirit Bomb's statuses at the end.
// Build: python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/lucario/weapons/auraball.c -o auraball.mscsb
int global0;
int global1;
int global2;
int global3;
int global4;
int global5;
int global6;
int global7;
int global8;
float global9;
float global10;
int global11;
int global12;
int global13;
int global14;
int global15;
int global16;
int global17;
int global18;
int global19;
float global20;
int global21;

void func_0()
{
    global0 = 0;
    global1 = 0;
    global2 = 0;
    global3 = 0;
    global4 = 0xffffffff;
    global5 = 0xffffffff;
    global6 = 0xffffffff;
    global7 = 0x100;
    global8 = 0;
    global9 = global10 = 0;
    global11 = 0;
    global12 = 0;
    global13 = 0;
    global14 = 0;
    global15 = 0;
    global16 = 0;
    global17 = 0;
    global18 = 0;
    global19 = 0;
    global20 = 0;
    global21 = 0;
}

void func_1()
{
    printf("sys_line_system_init");
    callFunc3(func_2);
}

void func_2()
{
    int var0;
    int var1;
    global19 = global18;
    global18 = StatusModule(0x1);
    var0 = StatusModule(0);
    if (var0 != 0xffffffff)
    {
        if (!(StopModule(0x1) || SlowModule(0x3)))
        {
            var1 = sv_get_mem(0x1, 0x4, var0);
            if (var1 != 0)
            {
                (*var1)();
            }
        }
        else
        {
            var1 = sv_get_mem(0x1, 0x5, var0);
            if (var1 != 0)
            {
                (*var1)();
            }
        }
    }
}

void func_3()
{
    printf("sys_line_status_end_init");
    callFunc3(func_4);
}

void func_4()
{
    printf("sys_line_status_end_control");
    global6 = StatusModule(0x9);
    if (global6 >= global7)
    {
        printf("Warning : @g_status_kind_next_(%d) >= @g_status_kind_max_(%d)", global6, global7);
        return;
    }
    func_20();
    func_5(global4);
}

void func_5(int arg0)
{
    int var1;
    if (sys_5(0x5))
    {
        sys_1(0x5);
    }
    func_6();
    if (arg0 >= 0)
    {
        var1 = sv_get_mem(0x1, 0x2, arg0);
        if (var1 != 0)
        {
            (*var1)();
        }
        var1 = sv_get_mem(0x1, 0x6, arg0);
        if (var1 != 0)
        {
            (*var1)();
        }
    }
}

void func_6()
{
    if (sys_5(0x1))
    {
        sys_1(0x1);
    }
    if (sys_5(0x6))
    {
        sys_1(0x6);
    }
}

void func_7()
{
    printf("sys_line_status_shift_init");
    callFunc3(func_8);
}

void func_8()
{
    int var0;
    printf("sys_line_status_shift_control");
    if (global6 != global4 && global6 != 0xffffffff || StatusModule(0x6))
    {
        if (global6 >= global7)
        {
            printf("Warning : @g_status_kind_next_(%d) >= @g_status_kind_max_(%d)", global6, global7);
            return;
        }
        global8 = 0x1;
        global5 = global4;
        global4 = global6;
        if (func_9(global4))
        {
            global4 = StatusModule(0x7);
            func_9(global4);
        }
        func_10(global4);
        var0 = sv_get_mem(0x1, 0x3, global4);
        if (var0 != 0)
        {
            global2 = var0;
        }
        global9 = global10 = 0;
        global16 = 0;
        if (global12 != 0)
        {
            (*global12)();
        }
    }
}

int func_9(int arg0)
{
    int var1;
    int var2;
    printf("sub_pre_status_msc: LINE_STATUS_SHIFT status_now:%d", arg0);
    if (arg0 < 0)
    {
        printf("[Error]sub_pre_status_msc undefined status_now");
        return 0;
    }
    var1 = 0;
    var2 = sv_get_mem(0x1, 0, arg0);
    if (var2 != 0)
    {
        var1 = (*var2)();
    }
    else
    {
        var1 = 0;
    }
    return var1;
}

void func_10(int arg0)
{
    int var1;
    printf("sub_set_status_msc: LINE_STATUS_SHIFT status_now:%d", arg0);
    if (arg0 < 0)
    {
        printf("[Error]sub_set_status_msc undefined status_now");
        return;
    }
    var1 = sv_get_mem(0x1, 0x1, arg0);
    if (var1 != 0)
    {
        sys_0(0x5, var1);
    }
    func_11(arg0);
}

void func_11(int arg0)
{
    int var1;
    if (arg0 < 0)
    {
        return;
    }
    var1 = sv_get_mem(0x1, 0x7, arg0);
    if (var1 != 0)
    {
        sys_0(0x1, var1);
    }
    var1 = sv_get_mem(0x1, 0x8, arg0);
    if (var1 != 0)
    {
        sys_0(0x6, var1);
    }
}

void func_12()
{
    printf("sys_line_status_system_init");
    printf("PLATFORM CAFE");
    callFunc3(func_13);
}

void func_13()
{
    if (StopModule(0x1) == 0)
    {
        if (global8 == 0 && global9 < 1000000.0f)
        {
            if (SlowModule(0x2) == 0x1)
            {
                global9 += SlowModuleF(0);
                global3 = 0x1;
            }
            else
            {
                global9 = global10 + 1.0f;
                global10 = global9;
                global3 = 0;
            }
        }
        else
        {
            global3 = SlowModule(0x2);
        }
    }
    else
    {
        global3 = 0x1;
    }
    if (global14 != 0)
    {
        (*global14)();
    }
    global18 = StatusModule(0x1);
    global20 = MotionModuleF(0x1);
    if (global2 != 0)
    {
        (*global2)();
        global2 = 0;
    }
    if (!global3)
    {
        if (global15 != 0)
        {
            (*global15)();
        }
        if (global16 != 0)
        {
            (*global16)();
        }
    }
    global8 = 0;
}

int func_14(int arg0)
{
    if (arg0 < 0)
    {
        return -arg0;
    }
    return arg0;
}

float func_15(float arg0)
{
    if (arg0 < (float)0)
    {
        return -arg0;
    }
    return arg0;
}

void func_16(float arg0)
{
    if (arg0 < 0)
    {
        return -1.0f;
    }
    else
    {
        return 1.0f;
    }
}

float func_17(float arg0, float arg1, float arg2)
{
    if (arg0 < arg1)
    {
        return arg1;
    }
    else if (arg0 > arg2)
    {
        return arg2;
    }
    return arg0;
}

void func_18(int arg0, int arg1)
{
    if (global11)
    {
        (*global11)(arg0, arg1);
    }
}

void func_19(int arg0, int arg1)
{
    StatusModule(0x3, arg0, arg1);
}

void func_20()
{
    int var0;
    int var1;
    if (global13)
    {
        (*global13)(var0, var1);
    }
}

int func_21(int arg0, int arg1)
{
    BattleObject(0x19, arg0, arg1);
    return 0x1;
}

void func_22(int arg0)
{
    StatusModule(0x2, arg0);
    global19 = global18;
    global18 = arg0;
}

void func_23(int arg0, int arg1)
{
    StatusModule(0x2, arg0, arg1);
    global19 = global18;
    global18 = arg0;
}

void func_24(int arg0, float arg1, int arg2)
{
    int var3;
    var3 = arg0;
    if (global21)
    {
        var3 = (*global21)(arg0);
    }
    MotionModule(0x1, var3, arg1, arg2);
    global20 = arg1;
}

void func_25(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x3, var1);
    global20 = MotionModuleF(0x1);
}

void func_26(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x25, var1);
}

void func_27(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x26, var1);
}

void func_28(int arg0, int arg1, int arg2)
{
    int var3;
    var3 = arg0;
    if (global21)
    {
        var3 = (*global21)(arg0);
    }
    MotionModule(0x26, var3, arg1, arg2);
}

void func_29(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x3, var1, MotionModuleF(0x1));
}

void func_30(int arg0, float arg1, int arg2)
{
    int var3;
    var3 = arg0;
    if (global21)
    {
        var3 = (*global21)(arg0);
    }
    MotionModule(0x2b, var3, arg1, arg2);
    global20 = arg1;
}

void func_31(int arg0, float arg1, int arg2, int arg3)
{
    int var4;
    var4 = arg0;
    if (global21)
    {
        var4 = (*global21)(arg0);
    }
    MotionModule(0x1, var4, arg1, arg2, arg3);
    global20 = arg1;
}

int func_32(int arg0)
{
    if (randi(0, arg0) == 0)
    {
        return 0x1;
    }
    return 0;
}

int func_33(int arg0)
{
    int var1;
    var1 = MotionModule(0x7);
    if (var1 == arg0 || var1 == arg0 + 0x1 || var1 == arg0 + 0x2 || var1 == arg0 + 0x3)
    {
        return 0x1;
    }
    return 0;
}

int func_34(int arg0, int arg1)
{
    if (arg0 == arg1 || arg0 == arg1 + 0x1 || arg0 == arg1 + 0x2 || arg0 == arg1 + 0x3)
    {
        return 0x1;
    }
    return 0;
}

void func_35()
{
    PostureModule(0x271c);
    PostureModule(0x2);
}

int func_36()
{
    if (global18 == 0)
    {
        if (GroundModule(0xd))
        {
            return 0x1;
        }
    }
    return 0;
}

void func_37(int arg0, float arg1, int arg2)
{
    int var3;
    var3 = arg0;
    if (global21)
    {
        var3 = (*global21)(arg0);
    }
    MotionModule(0x38, var3, arg1, arg2);
    global20 = arg1;
}

void func_38()
{
    
}

float func_39()
{
    float var0;
    var0 = KineticModuleF(0x2, 0x1);
    return var0;
}

int func_40(int arg0)
{
    return arg0 + WorkModule(0x6, 0x10000005);
}

void main()
{
    printf("ENTRY This Fighter is driven by msc.");
    func_0();
    global0 = sys_7(0);
    global1 = sys_7(0x1);
    func_43();
    sys_0(0x2, func_3);
    sys_0(0x3, func_7);
    sys_0(0x4, func_12);
    set_main(func_1);
}

void func_42()
{
    global11 = func_19;
    global21 = func_40;
}

void func_43()
{
    global7 = 0x3;
    func_44();
    func_45();
    func_46();
    func_42();
}

void func_44()
{
    sv_set_mem(0x1, 0, 0, func_47);
    sv_set_mem(0x1, 0, 0x1, func_51);
    sv_set_mem(0x1, 0, 0x2, func_55);
}

void func_45()
{
    sv_set_mem(0x1, 0x1, 0, sb_haved_main);      // Spirit Bomb: the mains choose (func_48 / 52 / 59: the vanilla ones)
    sv_set_mem(0x1, 0x1, 0x1, sb_charge_main);
    sv_set_mem(0x1, 0x1, 0x2, sb_shoot_main);
}

void func_46()
{
    sv_set_mem(0x1, 0x2, 0, func_50);
    sv_set_mem(0x1, 0x2, 0x1, func_54);
    sv_set_mem(0x1, 0x2, 0x2, func_61);
}

int func_47()
{
    StatusModule(0x5, 0x2, 0, 0, 0, 0, 0xffffffff, 0xffffffff, 0xffffffff, 0);
    return 0;
}

void func_48()
{
    func_24(0, 0, 1.0f);
    callFunc3(func_49);
}

void func_49()
{
    
}

void func_50()
{
    
}

int func_51()
{
    StatusModule(0x5, 0x2, 0, 0, 0, 0, 0xffffffff, 0xffffffff, 0xffffffff, 0);
    return 0;
}

void func_52()
{
    func_24(0x4, 0, 1.0f);
    callFunc3(func_53);
}

void func_53()
{
    
}

void func_54()
{
    
}

int func_55()
{
    StatusModule(0x5, 0x2, 0, 0x5, 0, 0, 0xffffffff, 0xffffffff, 0xffffffff, 0);
    return 0;
}

void func_56()
{
    WorkModule(0xa, 0x10000004);
    if (WorkModule(0x6, 0x10000004) <= 0)
    {
        BattleObject(0x9);
    }
}

void func_57()
{
    if (GroundModule(0x2722, 0x6))
    {
        BattleObject(0x9);
    }
}

void func_58()
{
    if (MotionModuleF(0x1) >= 1.0f)
    {
        func_56();
        func_57();
    }
}

void func_59()
{
    float var0;
    float var1;
    float var2;
    WorkModule(0x7, WorkModule(0x6, 0x12000003), 0x10000003);
    WorkModule(0x7, WorkModule(0x6, 0x12000003), 0x10000004);
    func_24(0x8, 0, 1.0f);
    var0 = (float)WorkModule(0x6, 0x1000000b) + 0;
    var1 = (float)WorkModule(0x6, 0x10000007) + 0;
    var2 = var1 / var0;
    AttackModule(0x2730, var2);
    if (!StopModule(0x1))
    {
        func_58();
    }
    global16 = func_58;
    callFunc3(func_60);
}

void func_60()
{
    
}

void func_61()
{
    int var0;
    var0 = 0x5;
    EffectModule(0x2d, var0);
}


// =====================================================================================================================
// Spirit Bomb (Lucario's neutral special; fighters/lucario/README.md "Spirit Bomb"; tests: tools/lucario_spiritbomb_test.py)
// The auraball weapon (kind 0x53) as the game makes it: generated in status 0 (in his hand), status 1 while he charges
// (the native code grows it from int 0x10000007 / 0x1000000B, Aura Sphere's own size formula), his ACMD's
// Set_ExAnchored_Article_Action(0, 2) runs the native shot (status 2: speed, size, float 9 = his aura, float 0xB =
// the charge). Spirit Bomb, for Lucario only (sb_mode 1, v1.2: the nearest Lucario, kind 0x1E, whose VAR_30 is 1
// (SLOTn_SHARED_6: lucario.c sets it in his Start main, before his ACMD makes the ball, and every frame of Start /
// Hold / Max / Shoot) or whose status is one of them, wherever he is; asked again in statuses 1 and 2 (sb_retry: a
// stored full charge goes 0 -> 2); a Kirby nearer than him within 20 units: Kirby's copy, vanilla):
//   - in his hand (status 1, sb_phase 0) the charge grows at 1 / SB_SLOW a frame (Lucario's 112-frame charge), no
//     hitbox (VAR_0 = 1: its ACMD's hand block has none); v1.3: his own charge whenever he tells it (his VAR_29 =
//     charge + 1, SLOTn_SHARED_5: lucario.c sb_tell_charge), so the ball's never runs apart from his;
//   - the shot (status 2 main) takes it back into status 1 (sb_phase 1: the native hit method never removes a status
//     0 / 1 auraball, so it multi-hits and latches): its stage from the charge, flying straight ahead (no angle),
//     its own speed / size / hits by stage, scaled by the aura as Aura Sphere is (power: the native per-frame aura
//     x 0.69, kept; size: the shot's own scale; speed: SB_AURA_SPEED);
//   - tracking (vertical only): from SB_TRACK_X(stage) units of X from the release, it turns up / down toward the
//     nearest opponent at SB_TURN(stage) a frame;
//   - a hit that struck a fighter (v1.3: sb_struck, a damage status or hitstun, looked for SB_PEND frames: a hit on an
//     invincible / intangible one, connected with nobody struck, does not) latches it (sb_phase 2): it stops, holds the fighter it hit at its centre (their hitstun kept), lifts
//     SB_LIFT(stage) a hit, SB_HITS(stage) - 1 small hits (Rehit SB_REHIT), then the final hit (sb_phase 3: the ball
//     and its hitbox x SB_FINAL_GROW, 87 degrees, the stage's hitstun), detached, then it bursts (sb_phase 4);
//   - a shield: one small hit, then it vanishes with a small burst (sb_phase 5); v1.3: solid ground, a wall or a
//     ceiling in its way (sb_terrain: the game's line test, Line_Test's MSC variables, passable platforms left out)
//     the same, placed short of it; an absorber takes it; the native wall check, or its SB_LIFE frames, ends it
//     (sb_phase 6).
// Anything else runs the vanilla scripts (sb_mode 0, VAR_0 0). v1.5: Kirby's copy (kind 8) is a Spirit Bomb too when
// his VAR_30 is 1 (fighters/kirby/kirby.c lsbk_*: his Lucario copy's neutral special); without it, vanilla.
// The ACMD (tools/lucario_spiritbomb_build.py): motions 4 and 5 in turn, a phase each (sb_play), each block making
// its whole look after ending the others and Aura Sphere's own (0x31E0012 / 0x31E000F); it reads VAR_0 (what it is doing), VAR_1 (its hitbox radius, |FOLLOW),
// VAR_2 / VAR_3 (small / final damage) and VAR_4 (the stage).
// Sound (XV2's, tools/lucario_spiritbomb_sound.py): its ACMD plays Shot_L (SB_SE_SHOT) at the release, the final hit
// and stops it at the pop / fizzle; here, Shot_Short (SB_SE_HIT) at each small hit and Shot_L stopped when absorbed.
// =====================================================================================================================
#define SB_KIND 0x1e                // Lucario
#define SB_STATUS 0x152             // his SpecialNStart
#define SB_SLOW 1.25f               // the charge: 1 / 1.25 a frame (90 -> 112 frames)
#define SB_LIFE 100                 // frames of flight (XV2 BSA entry 0: 120)
#define SB_REHIT 6                  // frames between the small hits (their hitboxes' Rehit)
#define SB_HOLD_STUN 14.0f          // the latched fighter's hitstun kept at least this (every frame it is held)
#define SB_BALL 1.15f               // the ball over Aura Sphere's own size (the shot's scale, its charge and aura)
#define SB_R0 2.2f                  // hitbox radius at scale 1 (Aura Sphere's)
#define SB_FINAL_GROW 1.6f          // the final hit's growth
#define SB_FINAL_FRAMES 4           // frames the final hitbox is out
#define SB_BURST 24                 // frames the burst plays before it is removed
#define SB_POP 12                   // the shield pop / fizzle
#define SB_SV 139.3f                // Smashville's main platform (XVillage00.lvd COL_00_Floor01: -69.05 .. 70.25)
#define SB_VAR_MODE 0x0f000300      // VAR_0
#define SB_VAR_R 0x0f000301         // VAR_1
#define SB_VAR_DMG 0x0f000302       // VAR_2
#define SB_VAR_FIN 0x0f000303       // VAR_3
#define SB_VAR_LV 0x0f000304        // VAR_4
#define SB_LINE_X0 0x0f0003d0      // v1.3: Line_Test's MSC variables (exe_v46v_line: docs/acmd-extra-commands.md)
#define SB_LINE_Y0 0x0f0003d1
#define SB_LINE_X1 0x0f0003d2
#define SB_LINE_Y1 0x0f0003d3
#define SB_LINE_TEST 0x0f0003d4     // write Space + 2 x Floors (3: world, platforms left out); read 1 met / 0
#define SB_LINE_HX 0x0f0003d6
#define SB_LINE_HY 0x0f0003d7
#define SB_PEND 4                   // v1.3: frames after a connected hit to find the fighter it struck
#define SB_SH_CHARGE 0x5            // v1.3: Lucario's VAR_29 (SLOTn_SHARED_5): his charge + 1 (0: not told)
#define SB_SH_ON 0x6                // v1.2: Lucario's VAR_30 (SLOTn_SHARED_6): 1 while in his neutral special
#define SB_KIRBY 8                  // Kirby: his copy of the move makes this ball too
#define SB_KIRBY_D2 400.0f          //   a Kirby this near (20 units, squared) and nearer than the Lucario: his
#define SB_SE_SHOT 0x230061         // XV2's Shot_L (snd_se_Lucario_Special_N03)
#define SB_SE_HIT 0x230063          // XV2's Shot_Short (snd_se_Lucario_Special_N05)

int sb_mode;        // 0 vanilla (Kirby's copy), 1 Spirit Bomb
int sb_owner;       // Lucario's player slot (0-7), -1 none
int sb_phase;       // 0 in his hand, 1 flying, 2 latched, 3 the final hit, 4 the burst, 5 shield pop, 6 fizzle
int sb_lv;          // the stage, 1-5
int sb_t;           // frames in the phase
int sb_life;        // frames flown
int sb_hits;        // hits landed (latched)
int sb_victim;      // the latched fighter's slot, -1 none
int sb_since;       // frames since the last hit (latched)
int sb_c0;          // the charge when the hand phase began (int 0x10000007)
int sb_ht;          // frames in his hand
int sb_mot;         // v1.2: the motion played last (4 / 5: each phase a real motion change, its script from the top)
float sb_x0;        // the release's X
float sb_vx;        // speed along X (world)
float sb_vy;
int sb_pend;        // v1.3: frames left to find who its connected hit struck
float sb_hx;        // v1.3: where the stage stopped it (sb_terrain)
float sb_hy;
float sb_scale;     // the ball's scale (the shot's x SB_BALL)
float sb_ty;        // where the ball rises to (latched)
float sb_pre;       // its scale before the final hit

// ---- stage tables (1-5) ---------------------------------------------------------------------------------------------
int sb_hits_of(int lv)          // every hit, the final one too: 5 at the lowest stage, more each stage
{
    if (lv >= 5) { return 10; }
    if (lv == 4) { return 8; }
    if (lv == 3) { return 7; }
    if (lv == 2) { return 6; }
    return 5;
}

float sb_speed_of(int lv)       // units a frame at aura 1 (Aura Sphere: 1.0 - 2.5 by charge)
{
    if (lv >= 5) { return 1.8f; }
    if (lv == 4) { return 1.6f; }
    if (lv == 3) { return 1.4f; }
    if (lv == 2) { return 1.2f; }
    return 1.0f;
}

float sb_track_x(int lv)        // X travelled from the release before it curves (-1: never)
{
    if (lv >= 5) { return SB_SV * 0.02f; }
    if (lv == 4) { return SB_SV * 0.15f; }
    if (lv == 3) { return SB_SV * 0.3f; }
    if (lv == 2) { return SB_SV * 0.5f; }
    return -1.0f;
}

float sb_turn(int lv)           // vertical turn: units a frame, a frame
{
    if (lv >= 5) { return 0.2f; }
    if (lv == 4) { return 0.1f; }
    if (lv == 3) { return 0.06f; }
    return 0.03f;
}

float sb_vy_max(int lv)         // its vertical speed at most, x its speed across
{
    if (lv >= 5) { return 1.2f; }
    if (lv == 4) { return 0.85f; }
    if (lv == 3) { return 0.6f; }
    return 0.4f;
}

float sb_lift_of(int lv)        // units each small hit lifts the latched ball (and the fighter held in it)
{
    if (lv >= 5) { return 3.5f; }
    if (lv == 4) { return 2.9f; }
    if (lv == 3) { return 2.5f; }
    if (lv == 2) { return 1.8f; }
    return 1.5f;
}

float sb_small_dmg(int lv)
{
    return 0.9f + 0.1f * (float)lv;
}

float sb_final_dmg(int lv)
{
    return 3.5f + 2.5f * (float)lv + 1.0f * (float)(lv / 5);
}

// ---- helpers ---------------------------------------------------------------------------------------------------------
float sb_abs(float v)
{
    if (v < 0) { return -v; }
    return v;
}

float sb_clamp(float v, float lo, float hi)
{
    if (v < lo) { return lo; }
    if (v > hi) { return hi; }
    return v;
}

int sb_exists(int s)
{
    return WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0;
}

int sb_alive(int s)             // there, not KO'd (Dead 0xB1, Rebirth 0xB2)
{
    float st;
    if (!sb_exists(s)) { return 0; }
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st < 177.0f || st > 178.0f;
}

void sb_var(int id, float v)
{
    WorkModule(0, v, id);
}

// his neutral special: Start 0x152, Hold 0x157, Max 0x158, Shoot 0x159
int sb_in_nspecial(int s)
{
    float st;
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st == 338.0f || st == 343.0f || st == 344.0f || st == 345.0f;
}

float sb_d2(int s)
{
    float dx;
    float dy;
    dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
    dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - PostureModuleF(0x2);
    return dx * dx + dy * dy;
}

// whose it is (v1.2): the nearest Lucario in his neutral special (his VAR_30 1, set before his ACMD makes it, or his
// status one of the move's), wherever it is when it asks: v1 wanted him within 40 units of the ball and in Start
// (0x152) when it was made, and the ball is not at his hand yet then (its place is set after), so the test failed by
// where he stood: the vanilla Aura Sphere. -1 none, or a Kirby nearer than him within 20 (his copy's ball): vanilla.
// v1.5 (kirby_copies_v1, the user: "give Kirby Lucario's spirit bomb copy ability"): a Kirby whose VAR_30 is 1 (his
// Lucario copy's neutral special: fighters/kirby/kirby.c lsbk_*, every frame of Start / Hold / Max / Shoot) is an owner
// as a Lucario is (the nearest of them wins); a Kirby without it (an older kirby.mscsb) still gives the vanilla ball
int sb_find_owner()
{
    int s;
    int best;
    int kirby;
    float bd;
    float kd;
    float d;
    best = 0xffffffff;
    kirby = 0xffffffff;
    bd = 0;
    kd = 0;
    s = 0;
    while (s < 0x8)
    {
        if (sb_exists(s))
        {
            d = sb_d2(s);
            if (WorkModuleF(0, 0x0f0000bd + 0x8 * s) == (float)SB_KIND &&
                (WorkModuleF(0, 0x0f000340 + 0x8 * s + SB_SH_ON) != 0 || sb_in_nspecial(s)) ||
                WorkModuleF(0, 0x0f0000bd + 0x8 * s) == (float)SB_KIRBY &&
                WorkModuleF(0, 0x0f000340 + 0x8 * s + SB_SH_ON) != 0)
            {
                if (best < 0 || d < bd)
                {
                    best = s;
                    bd = d;
                }
            }
            else if (WorkModuleF(0, 0x0f0000bd + 0x8 * s) == (float)SB_KIRBY && (kirby < 0 || d < kd))
            {
                kirby = s;
                kd = d;
            }
        }
        s += 1;
    }
    if (kirby >= 0 && kd < SB_KIRBY_D2 && (best < 0 || kd < bd))
    {
        return 0xffffffff;
    }
    return best;
}

// the nearest opponent (not Lucario, not KO'd), -1 none
int sb_nearest()
{
    int s;
    int best;
    float bd;
    float dx;
    float dy;
    float d;
    best = 0xffffffff;
    bd = 0;
    s = 0;
    while (s < 0x8)
    {
        if (s != sb_owner && sb_alive(s))
        {
            dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
            dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - PostureModuleF(0x2);
            d = dx * dx + dy * dy;
            if (best < 0 || d < bd)
            {
                best = s;
                bd = d;
            }
        }
        s += 1;
    }
    return best;
}

// the next block: motions 4 and 5 (charge v0 / v1, the same blocks by VAR_0 in both scripts) in turn, from frame 0
// (v1.2: every phase a real motion change, so its script runs from the top and makes its effects again: a phase's
// Terminate 1 effects end at the change; v1 played 4 again, and the flight's block had none: an invisible ball).
// Indexes as they are (not func_24's custom-slot offset): Lucario's own slots only pick the vanilla variants
void sb_play(float mode)
{
    sb_var(SB_VAR_MODE, mode);
    AttackModule(0x2719);
    if (sb_mot == 0x4)
    {
        sb_mot = 0x5;
    }
    else
    {
        sb_mot = 0x4;
    }
    MotionModule(0x1, sb_mot, 0, 1.0f);
}

void sb_set_phase(int ph)
{
    sb_phase = ph;
    sb_t = 0;
}

void sb_place(float x, float y)
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    PostureModule(0x3, x, y, PostureModuleF(0x3));
}

void sb_set_scale(float s)
{
    sb_scale = s;
    PostureModule(0x2713, s);
    sb_var(SB_VAR_R, SB_R0 * s);
}

void sb_reset()
{
    sb_mode = 0;
    sb_owner = 0xffffffff;
    sb_phase = 0;
    sb_lv = 1;
    sb_t = 0;
    sb_life = 0;
    sb_hits = 0;
    sb_victim = 0xffffffff;
    sb_pend = 0;
    sb_since = 0;
    sb_c0 = 0;
    sb_ht = 0;
    sb_mot = 0x5;
    sb_vx = 0;
    sb_vy = 0;
    sb_scale = 1.0f;
    sb_var(SB_VAR_MODE, 0);
}

// still vanilla: asked again (its status 1 / 2: his Hold, or the shot of a stored charge), in case it was made before
// he could be found
void sb_retry()
{
    if (sb_mode == 0)
    {
        sb_owner = sb_find_owner();
        if (sb_owner >= 0)
        {
            sb_mode = 0x1;
            sb_var(SB_VAR_MODE, 1.0f);
        }
    }
}

int sb_level_of(int c, int cmax)
{
    float r;
    if (cmax <= 0) { return 1; }
    r = (float)c / (float)cmax;
    if (r >= 1.0f) { return 5; }
    if (r >= 0.75f) { return 4; }
    if (r >= 0.5f) { return 3; }
    if (r >= 0.25f) { return 2; }
    return 1;
}

// ---- status 0: made in his hand --------------------------------------------------------------------------------------
void sb_haved_main()
{
    sb_reset();
    sb_owner = sb_find_owner();
    if (sb_owner >= 0)
    {
        sb_mode = 0x1;
        sb_var(SB_VAR_MODE, 1.0f);
    }
    func_48();
}

// ---- status 1: his charge, then (Spirit Bomb) its whole flight ------------------------------------------------------
void sb_charge_main()
{
    sb_retry();
    if (sb_mode == 0)
    {
        func_52();
        return;
    }
    if (sb_phase == 0)
    {
        sb_c0 = WorkModule(0x6, 0x10000007);
        sb_ht = 0;
        sb_play(1.0f);
        callFunc3(sb_hand_loop);
        return;
    }
    sb_play(2.0f);
    callFunc3(sb_loop);
}

// his hand: the charge at 1 / SB_SLOW a frame (the native code adds its 1 after: the size follows within a frame)
void sb_hand_loop()
{
    int c;
    int cmax;
    float told;
    sb_ht += 1;
    cmax = WorkModule(0x6, 0x1000000b);
    c = sb_c0 + (int)((float)sb_ht / SB_SLOW);
    // v1.3: his own charge when he tells it (his VAR_29 = the charge + 1: lucario.c sb_tell_charge), so the ball's
    // never runs apart from his (a ball made with its own count from 0, or after a landing, a cancel)
    if (sb_owner >= 0)
    {
        told = WorkModuleF(0, 0x0f000340 + 0x8 * sb_owner + SB_SH_CHARGE);
        if (told >= 1.0f)
        {
            c = (int)(told - 1.0f + 0.001f);
        }
    }
    if (c > cmax)
    {
        c = cmax;
    }
    WorkModule(0x7, c, 0x10000007);
}

// ---- status 2: the shot -> back into status 1, flying ------------------------------------------------------------------
void sb_shoot_main()
{
    int c;
    int cmax;
    float aura;
    sb_retry();
    if (sb_mode == 0)
    {
        func_59();
        return;
    }
    cmax = WorkModule(0x6, 0x1000000b);
    c = WorkModule(0x6, 0x10000007);
    sb_lv = sb_level_of(c, cmax);
    WorkModule(0x7, cmax, 0x10000007);                  // no more native growth
    aura = WorkModuleF(0, 0x9);
    sb_vx = sb_speed_of(sb_lv) * (0.85f + 0.15f * aura) * PostureModuleF(0);
    sb_vy = 0;
    sb_x0 = PostureModuleF(0x1);
    sb_set_scale(PostureModuleF(0x7) * SB_BALL);
    sb_var(SB_VAR_DMG, sb_small_dmg(sb_lv));
    sb_var(SB_VAR_FIN, sb_final_dmg(sb_lv));
    sb_var(SB_VAR_LV, (float)sb_lv);
    sb_life = 0;
    sb_hits = 0;
    sb_victim = 0xffffffff;
    sb_pend = 0;
    sb_set_phase(0x1);
    StatusModule(0x3, 0x1, 0);
}

// vertical tracking: once it has gone sb_track_x(stage) along X from the release, its vertical speed turns toward the
// nearest opponent's middle (feet + 8) by at most sb_turn a frame, up to sb_vy_max x its speed across
void sb_track()
{
    int t;
    float want;
    float vmax;
    float turn;
    if (sb_track_x(sb_lv) < 0 || sb_abs(PostureModuleF(0x1) - sb_x0) < sb_track_x(sb_lv))
    {
        return;
    }
    t = sb_nearest();
    if (t < 0)
    {
        return;
    }
    vmax = sb_abs(sb_vx) * sb_vy_max(sb_lv);
    want = sb_clamp((WorkModuleF(0, 0x0f000021 + 0x4 * t) + 8.0f - PostureModuleF(0x2)) * 0.15f, -vmax, vmax);
    turn = sb_turn(sb_lv);
    sb_vy = sb_vy + sb_clamp(want - sb_vy, -turn, turn);
}

// v1.3: struck by a hit: in a damage status (Damage 0x45 - 0x4C: a hit's own) or with hitstun left. An invincible or
// intangible fighter a hitbox touches is neither (no hit taken)
int sb_struck(int s)
{
    float st;
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st >= 69.0f && st <= 76.0f || WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0;
}

// the fighter hit: the nearest one (not Lucario) struck (v1.3) to its centre within its radius + 25
int sb_hit_slot()
{
    int s;
    int best;
    float bd;
    float dx;
    float dy;
    float d;
    float r;
    r = SB_R0 * sb_scale + 25.0f;
    best = 0xffffffff;
    bd = 0;
    s = 0;
    while (s < 0x8)
    {
        if (s != sb_owner && sb_alive(s) && sb_struck(s))
        {
            dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
            dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) + 8.0f - PostureModuleF(0x2);
            d = dx * dx + dy * dy;
            if (d < r * r && (best < 0 || d < bd))
            {
                best = s;
                bd = d;
            }
        }
        s += 1;
    }
    return best;
}

// the latched fighter at its centre (feet 8 under it), in hitstun at least SB_HOLD_STUN
void sb_hold_victim()
{
    int s;
    s = sb_victim;
    if (s < 0 || !sb_alive(s) || !sb_struck(s))
    {
        return;                                         // v1.3: never carries one no hit holds (invincible)
    }
    WorkModule(0, PostureModuleF(0x1), 0x0f000020 + 0x4 * s);
    WorkModule(0, PostureModuleF(0x2) - 8.0f, 0x0f000021 + 0x4 * s);
    if (WorkModuleF(0, 0x0f000058 + 0x8 * s) < SB_HOLD_STUN)
    {
        WorkModule(0, SB_HOLD_STUN, 0x0f000058 + 0x8 * s);
    }
}

// v1.3: the stage between it and its next place (its speed, plus half its radius ahead): the game's own line test
// (Line_Test's MSC variables, exe_v46v_line and later: docs/acmd-extra-commands.md "Line_Test"; world space, the
// passable platforms left out: LINE_TEST = 1 + 2). Met: 1, the point backed off along the way by half its radius
// (sb_hx / sb_hy). An executable without it reads 0: never met (it then passes, as v1.2)
int sb_terrain(float x, float y)
{
    float d;
    float r;
    float ux;
    float uy;
    d = sb_sqrt(sb_vx * sb_vx + sb_vy * sb_vy);
    if (d < 0.001f)
    {
        return 0;
    }
    ux = sb_vx / d;
    uy = sb_vy / d;
    r = SB_R0 * sb_scale * 0.5f;
    WorkModule(0, x, SB_LINE_X0);
    WorkModule(0, y, SB_LINE_Y0);
    WorkModule(0, x + sb_vx + ux * r, SB_LINE_X1);
    WorkModule(0, y + sb_vy + uy * r, SB_LINE_Y1);
    WorkModule(0, 3.0f, SB_LINE_TEST);
    if (WorkModuleF(0, SB_LINE_TEST) == 0)
    {
        return 0;
    }
    sb_hx = WorkModuleF(0, SB_LINE_HX) - ux * r;
    sb_hy = WorkModuleF(0, SB_LINE_HY) - uy * r;
    return 0x1;
}

float sb_sqrt(float v)
{
    float g;
    int k;
    if (v <= 0)
    {
        return 0;
    }
    g = v;
    if (g < 1.0f)
    {
        g = 1.0f;
    }
    k = 0;
    while (k < 20)
    {
        g = 0.5f * (g + v / g);
        k += 1;
    }
    return g;
}

void sb_end(int ph, float mode)
{
    sb_set_phase(ph);
    sb_play(mode);
}

void sb_loop()
{
    float x;
    float y;
    sb_t += 1;
    x = PostureModuleF(0x1);
    y = PostureModuleF(0x2);
    if (sb_phase >= 0x4)
    {
        // the burst / pop / fizzle: no hitbox, its effect plays out, then gone
        sb_place(x, y);
        if ((sb_phase == 0x4 && sb_t >= SB_BURST) || (sb_phase != 0x4 && sb_t >= SB_POP))
        {
            BattleObject(0x9);
        }
        return;
    }
    if (AttackModule(0x2726, 0x10))
    {
        SoundModule(0x2714, SB_SE_SHOT);
        BattleObject(0x9);                              // absorbed
        return;
    }
    if (sb_phase == 0x1)
    {
        sb_life += 1;
        // v1.3: it latches only on a fighter its hit really struck (sb_struck: in a damage status or hitstun, near
        // it); a hit on an invincible / intangible one (connected, nobody struck) does not: it flies on, looking a
        // few frames more (SB_PEND: the victim's status shift can come a frame late)
        if (AttackModule(0x2726, 0x2))
        {
            sb_pend = SB_PEND;
        }
        if (sb_pend > 0)
        {
            sb_pend -= 1;
            sb_victim = sb_hit_slot();
            if (sb_victim >= 0)
            {
                sb_pend = 0;
                SoundModule(0x2710, SB_SE_HIT);
                sb_hits = 0x1;
                sb_since = 0;
                sb_vx = 0;
                sb_vy = 0;
                sb_set_phase(0x2);
                sb_ty = y + sb_lift_of(sb_lv);
                sb_hold_victim();
                sb_place(x, y);
                if (sb_hits_of(sb_lv) - 0x1 <= sb_hits)
                {
                    sb_final();
                }
                return;
            }
        }
        if (AttackModule(0x2726, 0x4))
        {
            sb_end(0x5, 5.0f);                          // a shield: its one small hit, then a small pop
            sb_place(x, y);
            return;
        }
        if (sb_life > SB_LIFE || GroundModule(0x2722, 0x6))
        {
            sb_end(0x6, 6.0f);
            sb_place(x, y);
            return;
        }
        sb_track();
        if (sb_terrain(x, y))
        {
            // v1.3: a wall, the floor or a ceiling (solid ground; platforms passed): it ends there as on a shield,
            // its small pop (VAR_0 5), gone, no final hit
            SoundModule(0x2714, SB_SE_SHOT);
            sb_end(0x5, 5.0f);
            sb_place(sb_hx, sb_hy);
            return;
        }
        sb_place(x + sb_vx, y + sb_vy);
        return;
    }
    if (sb_phase == 0x2)
    {
        sb_since += 1;
        if (AttackModule(0x2726, 0x2))
        {
            SoundModule(0x2710, SB_SE_HIT);
            sb_hits += 1;
            sb_since = 0;
            sb_ty = sb_ty + sb_lift_of(sb_lv);
        }
        // up toward its height in 3 frames a hit
        y = y + sb_clamp(sb_ty - y, -sb_lift_of(sb_lv) / 3.0f - 0.01f, sb_lift_of(sb_lv) / 3.0f + 0.01f);
        sb_place(x, y);
        sb_hold_victim();
        if (sb_hits >= sb_hits_of(sb_lv) - 0x1 || sb_since > SB_REHIT * 2 + 4)
        {
            sb_final();
        }
        return;
    }
    // the final hit: growing to SB_FINAL_GROW in 3 frames (its hitbox with it: VAR_1 |FOLLOW), detached (the fighter
    // is no longer held)
    sb_place(x, y);
    sb_set_scale(sb_pre * (1.0f + (SB_FINAL_GROW - 1.0f) * sb_clamp((float)(sb_t + 1) / 3.0f, 0, 1.0f)));
    if (sb_t >= SB_FINAL_FRAMES)
    {
        sb_end(0x4, 4.0f);
    }
}

void sb_final()
{
    sb_pre = sb_scale;
    sb_set_scale(sb_pre * (1.0f + (SB_FINAL_GROW - 1.0f) / 3.0f));
    sb_set_phase(0x3);
    sb_play(3.0f);
}
