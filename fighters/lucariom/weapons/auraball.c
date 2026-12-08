// Mega Lucario's auraball (weapon kind 0x158, fighter/lucariom/script/msc/auraball/auraball.mscsb, the same vanilla
// script as Lucario's: decompiled with tools/mscdec, func_0 - func_61 as they were) with Super Spirit Bomb at the end.
// Build: python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/lucariom/weapons/auraball.c -o auraball.mscsb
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
    sv_set_mem(0x1, 0x1, 0, ssb_haved_main);     // Super Spirit Bomb: the mains choose (func_48 / 52 / 59: the vanilla ones)
    sv_set_mem(0x1, 0x1, 0x1, ssb_charge_main);
    sv_set_mem(0x1, 0x1, 0x2, ssb_shoot_main);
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
// Super Spirit Bomb (Mega Lucario's neutral special; fighters/lucariom/README.md; tests:
// tools/lucario_spiritbomb_test.py). Mega Lucario's auraball (weapon kind 0x158, its own native class, the same as
// Lucario's: a status 0 / 1 auraball is never removed by a hit). v1.2: his MSC (lucariom.c ssb_frame) generates it at
// his move's frame 75 and shoots it the next frame (v1.3: ArticleModule(0x2719), the game's release of the article
// held (anchored) at his hand, ACMD Set_ExAnchored_Article_Action's op: v1.2's 0x2713 only asked for a status, so the
// game kept the bomb at his hand and removed it with him at the move's end, never thrown; v1: his ACMD at motion
// frames 75 / 76, never reached when the motion played was the 14-frame vanilla one); this script takes it straight
// back into status 1 for the whole move. Whose it is (sb_mode 1): the nearest Mega Lucario (kind 0x3D) whose VAR_30 is 1 (in
// the move; SLOTn_SHARED_6) or whose status is 0x152, wherever it is; asked again in statuses 1 / 2 (ssb_retry):
//   0 forming: over his hands (XV2's spawn point: 7.5 m up, 1.5 m ahead), growing from 0.1 to full size, no hitbox,
//     until his move's frame SSB_THROW (his VAR_29, SLOTn_SHARED_5: his MSC's count, not his motion frame); it
//     fizzles if he leaves the move first (VAR_30 0);
//   1 flying: aimed at the nearest opponent in any direction, SSB_SPEED a frame, homing: each frame its velocity turns
//     toward that opponent (re-picked once KO'd), the change of velocity at most its own speed (60 degrees a frame,
//     ssb_steer); through walls,
//     floors and platforms (its place is set, no ground check); kept SSB_EDGE inside the blast zone (never removed
//     there); SSB_LIFE frames at most, then it explodes where it is;
//   2 contact (the first hit or shield): stopped there; a small hit every SSB_EVERY frames (SSB_HITS in all, the
//     first the contact), each one pulling the fighters it has hit toward its centre (ssb_pull: a bigger share each
//     hit), their hitstun / shieldstun kept so they stay in it; v1.3: only fighters its hit really struck (ssb_struck:
//     a damage status or hitstun) or a shield it met: an invincible / intangible one at the contact is never pulled;
//   3 the explosion (84 degrees: XV2's BDM 3 knockback), then 4 its burst; removed.
// Its removal (whatever the reason) tells Mega Lucario (his VAR_31 through SLOTn_SHARED_7): his 600-frame cooldown
// starts then (lucariom.c ssb_*). Anything else (sb_mode 0) runs the vanilla scripts.
// ACMD (tools/lucario_spiritbomb_build.py): motions 4 and 5 in turn, a phase each (ssb_play: a real motion change, so
// the block runs from the top and makes its whole look; v1 replayed 4, and Terminate 1 effects end at that change),
// VAR_0 what it does (7 forming, 8 flying (its first small hit), 12 each
// later small hit, 9 the explosion, 10 the burst, 11 the fizzle), VAR_1 its hitbox radius (the scripts' own Size:
// read by the tests and previews).
// Sound (XV2's, tools/lucario_spiritbomb_sound.py): its ACMD plays Born (forming), Fire (from the throw), Act (each
// later small hit) and End (the explosion, Fire and Born stopped there and at the fizzle); here, Act at the contact
// (ssb_contact) and Fire / Born stopped at its removal (ssb_remove).
// =====================================================================================================================
#define SSB_KIND 0x3d               // Mega Lucario
#define SSB_STATUS 0x152            // his SpecialNStart
#define SSB_SE_ACT 0x8670008        // XV2's Act (snd_se_LucarioM_Special_N05)
#define SSB_SE_BORN 0x8670009       // XV2's Born (Special_N06)
#define SSB_SE_FIRE 0x867000a       // XV2's Fire (Special_N07)
#define SSB_FORM_AT 76              // his move's frame when it is shot into this script (made at 75: lucariom.c)
#define SSB_THROW 179               // his move's frame of the throw (XV2 358 x 0.5)
#define SSB_UP 37.8f                // over his feet: XV2's spawn point 7.5 m up (BAC entry 0 Projectile, x 5.04)
#define SSB_FWD 7.56f               //   and 1.5 m ahead
#define SSB_R 32.76f                // its radius: XV2 BSA entry 0 / 1 hitbox 6.5 m x 5.04
#define SSB_BLAST_R 35.28f          // the explosion: BSA entry 10, 7 m x 5.04
#define SSB_SPEED 1.25f             // units a frame (Spirit Bomb's stages: 1.0 - 1.8)
#define SSB_LIFE 320                // frames of flight at most (XV2 BSA entry 0's life)
#define SSB_EDGE 12.0f              // kept this far inside the blast zone
#define SSB_HITS 8                  // small hits (the contact's included)
#define SSB_EVERY 10                // frames between them
#define SSB_STUN 18.0f              // a fighter it has hit keeps at least this much hitstun while it is in it
#define SSB_SHIELD_PUSH 1014.0f     // a shielding one: 14 frames of shieldstun kept (PUSH >= 1000)
#define SSB_BLAST_FRAMES 4
#define SSB_BURST 40
#define SSB_FIZZLE 16
#define SSB_VAR_MODE 0x0f000300     // VAR_0
#define SSB_VAR_R 0x0f000301        // VAR_1
#define SSB_SH_FRAME 0x5            // v1.2: his VAR_29 (SLOTn_SHARED_5): the move's frame (lucariom.c ssb_n)
#define SSB_SH_ON 0x6               // v1.2: his VAR_30 (SLOTn_SHARED_6): 1 while he is in the move

int sb_mode;
int sb_owner;
int ssb_phase;      // 0 forming, 1 flying, 2 contact, 3 explosion, 4 burst, 5 fizzle
int ssb_t;          // frames in the phase
int ssb_life;       // frames flown
int ssb_hits;       // small hits so far
int ssb_mask;       // the player slots it has hit (bit 1 << slot)
int ssb_target;     // the slot it homes in on, -1 none
int ssb_sent;       // its removal told to Mega Lucario
int ssb_mot;        // v1.2: the motion played last (4 / 5: each phase a real motion change, its script from the top)
float ssb_vx;
float ssb_vy;

float ssb_abs(float v)
{
    if (v < 0) { return -v; }
    return v;
}

float ssb_clamp(float v, float lo, float hi)
{
    if (v < lo) { return lo; }
    if (v > hi) { return hi; }
    return v;
}

float ssb_sqrt(float v)
{
    float g;
    int i;
    if (v <= 0) { return 0; }
    g = v;
    if (g > 1.0f) { g = v * 0.25f + 1.0f; }
    if (g < 1.0f) { g = 1.0f; }
    i = 0;
    while (i < 0x14)
    {
        g = (g + v / g) * 0.5f;
        i += 1;
    }
    return g;
}

int ssb_bit(int s)
{
    int b;
    int i;
    b = 0x1;
    i = 0;
    while (i < s)
    {
        b = b * 0x2;
        i += 1;
    }
    return b;
}

int ssb_exists(int s)
{
    return WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0;
}

int ssb_alive(int s)
{
    float st;
    if (s < 0 || s >= 0x8 || !ssb_exists(s)) { return 0; }
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st < 177.0f || st > 178.0f;
}

int ssb_shielding(int s)
{
    float st;
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st >= 27.0f && st <= 30.0f;              // GuardOn / Guard / GuardOff / GuardDamage (0x1B - 0x1E)
}

void ssb_var(int id, float v)
{
    WorkModule(0, v, id);
}

// his VAR_30 / VAR_29 (SLOTn_SHARED_k of his slot)
float ssb_shared(int s, int k)
{
    return WorkModuleF(0, 0x0f000340 + 0x8 * s + k);
}

// v1.2: the Mega Lucario in his Super Spirit Bomb (his VAR_30 1, or his status the move's) nearest to it, wherever it
// is when it asks (no distance limit: v1's 80 units from where it was made failed when it was not placed yet)
int ssb_find_owner()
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
        if (ssb_exists(s) && WorkModuleF(0, 0x0f0000bd + 0x8 * s) == (float)SSB_KIND &&
            (ssb_shared(s, SSB_SH_ON) != 0 || WorkModuleF(0, 0x0f0000ba + 0x8 * s) == (float)SSB_STATUS))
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

int ssb_nearest()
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
        if (s != sb_owner && ssb_alive(s))
        {
            dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
            dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) + 8.0f - PostureModuleF(0x2);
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

// v1.2: motions 4 and 5 in turn (the same blocks in both scripts): every phase a real motion change, so its script
// runs from the top (the block's effects made again: a phase's Terminate 1 effects end at the change)
void ssb_play(float mode)
{
    ssb_var(SSB_VAR_MODE, mode);
    AttackModule(0x2719);
    if (ssb_mot == 0x4)
    {
        ssb_mot = 0x5;
    }
    else
    {
        ssb_mot = 0x4;
    }
    MotionModule(0x1, ssb_mot, 0, 1.0f);
}

void ssb_set_phase(int ph)
{
    ssb_phase = ph;
    ssb_t = 0;
}

// its place, kept SSB_EDGE inside the blast zone (StageData 0 - 3: left, right, top, bottom); no ground check
void ssb_place(float x, float y)
{
    float l;
    float r;
    float t;
    float b;
    l = StageData(0);
    r = StageData(0x1);
    t = StageData(0x2);
    b = StageData(0x3);
    if (r - l > SSB_EDGE * 2.0f)
    {
        x = ssb_clamp(x, l + SSB_EDGE, r - SSB_EDGE);
    }
    if (t - b > SSB_EDGE * 2.0f)
    {
        y = ssb_clamp(y, b + SSB_EDGE, t - SSB_EDGE);
    }
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    PostureModule(0x3, x, y, PostureModuleF(0x3));
    GroundModule(0x2715);
}

void ssb_scale(float s)
{
    PostureModule(0x2713, s);
}

// gone: Mega Lucario told once (his cooldown starts), then removed
void ssb_remove()
{
    if (ssb_sent == 0 && sb_owner >= 0)
    {
        ssb_sent = 0x1;
        WorkModule(0, 1.0f, 0x0f000340 + 0x8 * sb_owner + 0x7);
    }
    SoundModule(0x2714, SSB_SE_FIRE);
    SoundModule(0x2714, SSB_SE_BORN);
    BattleObject(0x9);
}

void ssb_reset()
{
    sb_mode = 0;
    sb_owner = 0xffffffff;
    ssb_phase = 0;
    ssb_t = 0;
    ssb_life = 0;
    ssb_hits = 0;
    ssb_mask = 0;
    ssb_target = 0xffffffff;
    ssb_sent = 0;
    ssb_mot = 0x5;
    ssb_vx = 0;
    ssb_vy = 0;
    ssb_var(SSB_VAR_MODE, 0);
}

// still vanilla: asked again (its status 1 / 2), in case it was made before he could be found
void ssb_retry()
{
    if (sb_mode == 0)
    {
        sb_owner = ssb_find_owner();
        if (sb_owner >= 0)
        {
            sb_mode = 0x1;
        }
    }
}

void ssb_haved_main()
{
    ssb_reset();
    sb_owner = ssb_find_owner();
    if (sb_owner >= 0)
    {
        sb_mode = 0x1;
    }
    func_48();
}

void ssb_charge_main()
{
    ssb_retry();
    if (sb_mode == 0)
    {
        func_52();
        return;
    }
    if (ssb_phase == 0)
    {
        ssb_play(7.0f);
    }
    else
    {
        ssb_play(8.0f);
    }
    ssb_var(SSB_VAR_R, SSB_R);
    callFunc3(ssb_loop);
}

void ssb_shoot_main()
{
    ssb_retry();
    if (sb_mode == 0)
    {
        func_59();
        return;
    }
    ssb_set_phase(0);
    ssb_scale(0.1f);
    WorkModule(0x7, WorkModule(0x6, 0x1000000b), 0x10000007);     // no native growth (int 7 < int 0xB grows it)
    StatusModule(0x3, 0x1, 0);
}

// the owner's frame in the move (v1.2: his VAR_29, counted by his MSC: the motion's own frame stops when a shorter
// motion ends), -1 when he left the move (his VAR_30 0)
float ssb_owner_frame()
{
    if (!ssb_exists(sb_owner) || ssb_shared(sb_owner, SSB_SH_ON) == 0)
    {
        return -1.0f;
    }
    return ssb_shared(sb_owner, SSB_SH_FRAME);
}

// the throw: toward the nearest opponent's middle, any direction (ahead of him when there is none)
void ssb_launch()
{
    float dx;
    float dy;
    float d;
    ssb_target = ssb_nearest();
    dx = PostureModuleF(0);
    dy = 0;
    if (ssb_target >= 0)
    {
        dx = WorkModuleF(0, 0x0f000020 + 0x4 * ssb_target) - PostureModuleF(0x1);
        dy = WorkModuleF(0, 0x0f000021 + 0x4 * ssb_target) + 8.0f - PostureModuleF(0x2);
    }
    d = ssb_sqrt(dx * dx + dy * dy);
    if (d < 0.01f)
    {
        dx = 1.0f;
        dy = 0;
        d = 1.0f;
    }
    ssb_vx = dx / d * SSB_SPEED;
    ssb_vy = dy / d * SSB_SPEED;
    ssb_scale(1.0f);
    ssb_set_phase(0x1);
    ssb_play(8.0f);
}

// homing: each frame its velocity turns toward the target (re-picked once KO'd), its speed kept, by at most the turn
// whose change of velocity equals its speed (|dv| = 2 x speed x sin(turn / 2) <= speed: 60 degrees a frame)
void ssb_steer()
{
    float dx;
    float dy;
    float d;
    float ux;
    float uy;
    float c;
    float cr;
    if (!ssb_alive(ssb_target))
    {
        ssb_target = ssb_nearest();
    }
    if (ssb_target < 0)
    {
        return;
    }
    dx = WorkModuleF(0, 0x0f000020 + 0x4 * ssb_target) - PostureModuleF(0x1);
    dy = WorkModuleF(0, 0x0f000021 + 0x4 * ssb_target) + 8.0f - PostureModuleF(0x2);
    d = ssb_sqrt(dx * dx + dy * dy);
    if (d < 0.01f)
    {
        return;
    }
    dx = dx / d;
    dy = dy / d;
    ux = ssb_vx / SSB_SPEED;
    uy = ssb_vy / SSB_SPEED;
    c = ux * dx + uy * dy;                      // cos of the turn wanted
    if (c >= 0.5f)
    {
        ssb_vx = dx * SSB_SPEED;                // within 60 degrees: straight at it
        ssb_vy = dy * SSB_SPEED;
        return;
    }
    cr = ux * dy - uy * dx;                     // which way round (+ anticlockwise)
    if (cr >= 0)
    {
        ssb_vx = (ux * 0.5f - uy * 0.8660254f) * SSB_SPEED;
        ssb_vy = (ux * 0.8660254f + uy * 0.5f) * SSB_SPEED;
    }
    else
    {
        ssb_vx = (ux * 0.5f + uy * 0.8660254f) * SSB_SPEED;
        ssb_vy = (-ux * 0.8660254f + uy * 0.5f) * SSB_SPEED;
    }
}

// v1.3: struck by a hit: in a damage status (0x45 - 0x4C) or with hitstun left; an invincible / intangible fighter
// its hitbox touches is neither
int ssb_struck(int s)
{
    float st;
    st = WorkModuleF(0, 0x0f0000ba + 0x8 * s);
    return st >= 69.0f && st <= 76.0f || WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0;
}

// the fighters it has hit (struck: v1.3, or shielding while it hit a shield, within its radius + 12): marked
void ssb_mark()
{
    int s;
    float dx;
    float dy;
    float r;
    r = SSB_R + 12.0f;
    s = 0;
    while (s < 0x8)
    {
        if (s != sb_owner && ssb_alive(s))
        {
            dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
            dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) + 8.0f - PostureModuleF(0x2);
            if (dx * dx + dy * dy < r * r && (ssb_struck(s) || ssb_shielding(s) && AttackModule(0x2726, 0x4)) &&
                (ssb_mask / ssb_bit(s)) % 0x2 == 0)
            {
                ssb_mask = ssb_mask + ssb_bit(s);
            }
        }
        s += 1;
    }
}

// the pull of small hit k (1 - SSB_HITS): each fighter it has hit (not shielding) moved that share of the way to its
// centre (its middle, feet 8 under): 0.2, 0.3, ... 0.9
float ssb_pull_of(int k)
{
    float p;
    p = 0.1f + 0.1f * (float)k;
    if (p > 0.9f) { p = 0.9f; }
    return p;
}

void ssb_pull(int k)
{
    int s;
    float p;
    float x;
    float y;
    p = ssb_pull_of(k);
    s = 0;
    while (s < 0x8)
    {
        if ((ssb_mask / ssb_bit(s)) % 0x2 == 0x1 && ssb_alive(s) && !ssb_shielding(s) && ssb_struck(s))
        {
            x = WorkModuleF(0, 0x0f000020 + 0x4 * s);       // v1.3: only one a hit still holds (not invincible)
            y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
            WorkModule(0, x + (PostureModuleF(0x1) - x) * p, 0x0f000020 + 0x4 * s);
            WorkModule(0, y + (PostureModuleF(0x2) - 8.0f - y) * p, 0x0f000021 + 0x4 * s);
        }
        s += 1;
    }
}

// every frame of the contact: the fighters it has hit stay in their hitstun / shieldstun
void ssb_keep()
{
    int s;
    s = 0;
    while (s < 0x8)
    {
        if ((ssb_mask / ssb_bit(s)) % 0x2 == 0x1 && ssb_alive(s))
        {
            if (ssb_shielding(s))
            {
                WorkModule(0, SSB_SHIELD_PUSH, 0x0f0000bf + 0x8 * s);
            }
            else if (WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0 && WorkModuleF(0, 0x0f000058 + 0x8 * s) < SSB_STUN)
            {
                WorkModule(0, SSB_STUN, 0x0f000058 + 0x8 * s);
            }
        }
        s += 1;
    }
}

void ssb_contact()
{
    SoundModule(0x2710, SSB_SE_ACT);
    ssb_set_phase(0x2);
    ssb_hits = 0x1;
    ssb_mark();
    ssb_pull(0x1);
    ssb_keep();
}

void ssb_loop()
{
    float x;
    float y;
    float f;
    ssb_t += 1;
    x = PostureModuleF(0x1);
    y = PostureModuleF(0x2);
    if (ssb_phase == 0)
    {
        f = ssb_owner_frame();
        if (f < 0)
        {
            ssb_set_phase(0x5);
            ssb_play(11.0f);
            return;
        }
        ssb_place(WorkModuleF(0, 0x0f000020 + 0x4 * sb_owner) + SSB_FWD * WorkModuleF(0, 0x0f000023 + 0x4 * sb_owner),
                  WorkModuleF(0, 0x0f000021 + 0x4 * sb_owner) + SSB_UP);
        ssb_scale(0.1f + 0.9f * ssb_clamp((f - (float)SSB_FORM_AT) / (float)(SSB_THROW - SSB_FORM_AT), 0, 1.0f));
        if (f >= (float)SSB_THROW)
        {
            ssb_launch();
        }
        return;
    }
    if (ssb_phase == 0x1)
    {
        ssb_life += 1;
        if (AttackModule(0x2726, 0x6))
        {
            ssb_place(x, y);
            ssb_contact();
            return;
        }
        if (ssb_life >= SSB_LIFE)
        {
            ssb_place(x, y);
            ssb_set_phase(0x3);
            ssb_var(SSB_VAR_R, SSB_BLAST_R);
            ssb_play(9.0f);
            return;
        }
        ssb_steer();
        ssb_place(x + ssb_vx, y + ssb_vy);
        return;
    }
    ssb_place(x, y);
    if (ssb_phase == 0x2)
    {
        ssb_mark();
        if (ssb_t % SSB_EVERY == 0)
        {
            if (ssb_hits >= SSB_HITS)
            {
                ssb_set_phase(0x3);
                ssb_var(SSB_VAR_R, SSB_BLAST_R);
                ssb_play(9.0f);
                return;
            }
            ssb_hits += 1;
            ssb_play(12.0f);
            ssb_pull(ssb_hits);
        }
        ssb_keep();
        return;
    }
    if (ssb_phase == 0x3)
    {
        if (ssb_t >= SSB_BLAST_FRAMES)
        {
            ssb_set_phase(0x4);
            ssb_play(10.0f);
        }
        return;
    }
    if ((ssb_phase == 0x4 && ssb_t >= SSB_BURST) || (ssb_phase == 0x5 && ssb_t >= SSB_FIZZLE))
    {
        ssb_remove();
    }
}
