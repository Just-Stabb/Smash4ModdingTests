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
int global22;
int global23;
int global24;
int global25;
int global26;
int global27;
int global28;
int global29;
int global30;
int global31;
float global32;
int global33;
int global34;
int global35;
int global36;
int global37;
int global38;
int global39;
int global40;
int global41;
int global42;
int global43;
int global44;
int global45;
int global46;
int global47;
float global48;
int global49;
float global50;
int global51;
int global52;
int global53;
int global54;
int global55;
int global56;
int global57;
int global58;
int global59;
int global60;
int global61;
int global62;
int global63;
int global64;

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
    printf("sys_line_status_end_init");
    callFunc3(func_2);
}

void func_2()
{
    printf("sys_line_status_end_control");
    global6 = StatusModule(0x9);
    if (global6 >= global7)
    {
        printf("Warning : @g_status_kind_next_(%d) >= @g_status_kind_max_(%d)", global6, global7);
        return;
    }
    func_18();
    func_3(global4);
}

void func_3(int arg0)
{
    int var1;
    if (sys_5(0x5))
    {
        sys_1(0x5);
    }
    func_4();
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

void func_4()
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

void func_5()
{
    printf("sys_line_status_shift_init");
    callFunc3(func_6);
}

void func_6()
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
        gm_ar_shift(); // the air run ends before a status outside it (v5)
        if (func_7(global4))
        {
            global4 = StatusModule(0x7);
            func_7(global4);
        }
        func_8(global4);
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

int func_7(int arg0)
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

void func_8(int arg0)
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
    func_9(arg0);
}

void func_9(int arg0)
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

void func_10()
{
    printf("sys_line_status_system_init");
    printf("PLATFORM CAFE");
    callFunc3(func_11);
}

void func_11()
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

int func_12(int arg0)
{
    if (arg0 < 0)
    {
        return -arg0;
    }
    return arg0;
}

float func_13(float arg0)
{
    if (arg0 < (float)0)
    {
        return -arg0;
    }
    return arg0;
}

void func_14(float arg0)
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

float func_15(float arg0, float arg1, float arg2)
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

// v25, the held down special's window (from his actionable frame to the stand's pull): the user: "make it so Giga Mac
// cannot grab opponents until after the pull starts for the hold version" and "don't allow Giga Mac to shield until
// after the pull starts for the hold version". While a held down special's stand is out (his VAR_25 2, VAR_0 =
// gm_pl_t > 0: README "GigaMac v23") and has reported itself found (VAR_28 3; it clears it when it goes) before its
// pull's first frame (VAR_0 under gm_pl_hit(2), gm_pl_hold_hit(): v28.2 39, v25 - v28.1 58):
// - his regular grabs (Catch 0x35, CatchDash 0x37, CatchTurn 0x39: the standing, dash, pivot and shield grabs; every
//   route into them is a status change through func_16) do nothing: the grab input is dropped, the status stays (in a
//   shield the shield stays up);
// - no shield (GuardOn 0x1B): func_49, the shield check of every ground status (Wait, walk, dash, run, landing, ...),
//   doesn't take it and his other options are checked as with no shield button; held through the window (func_50:
//   the button held, not pressed), the shield comes up on the first frame it is allowed;
// - spot dodge, rolls (0x1F / 0x20 / 0x21), the air dodge (0x22) and the side special (a command grab, 0x153) stay
//   usable (the user's choice): gm_hold_block_escape() / gm_hold_block_airdodge() / gm_hold_block_ss() 1 would block
//   them too.
// The stand gone (KO'd, removed early, never found) ends the window; the tap never blocks
int gm_hold_block_escape() { return 0; }
int gm_hold_block_airdodge() { return 0; }
int gm_hold_block_ss() { return 0; }
int gm_hold_blocked(int st)
{
    int on;
    on = st == 0x35 || st == 0x37 || st == 0x39 || st == 0x1b;
    if (gm_hold_block_escape() && st >= 0x1f && st <= 0x21)
    {
        on = 0x1;
    }
    if (gm_hold_block_airdodge() && st == 0x22)
    {
        on = 0x1;
    }
    if (gm_hold_block_ss() && st == 0x153)
    {
        on = 0x1;
    }
    if (!on)
    {
        return 0;
    }
    if (WorkModuleF(0, 0x0f000319) < 1.5f || WorkModuleF(0, 0x0f000300) < 0.5f || WorkModuleF(0, 0x0f00031c) < 2.5f)
    {
        return 0;
    }
    return WorkModuleF(0, 0x0f000300) < (float)gm_pl_hold_hit() - 0.5f;
}

void func_16(int arg0, int arg1)
{
    if (gm_hold_blocked(arg0))  // v25: the held down special's window
    {
        return;
    }
    if (gm_uh_blocked(arg0))    // v27: the up special once per airtime
    {
        return;
    }
    if (global11)
    {
        (*global11)(arg0, arg1);
    }
}

void func_17(int arg0, int arg1)
{
    StatusModule(0x3, arg0, arg1);
}

void func_18()
{
    int var0;
    int var1;
    if (global13)
    {
        (*global13)(var0, var1);
    }
}

int func_19(int arg0, int arg1)
{
    BattleObject(0x19, arg0, arg1);
    return 0x1;
}

void func_20(int arg0)
{
    StatusModule(0x2, arg0);
    global19 = global18;
    global18 = arg0;
}

void func_21(int arg0, int arg1)
{
    StatusModule(0x2, arg0, arg1);
    global19 = global18;
    global18 = arg0;
}

void func_22(int arg0, float arg1, int arg2)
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

void func_23(int arg0)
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

void func_24(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x25, var1);
}

void func_25(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x26, var1);
}

void func_26(int arg0, int arg1, int arg2)
{
    int var3;
    var3 = arg0;
    if (global21)
    {
        var3 = (*global21)(arg0);
    }
    MotionModule(0x26, var3, arg1, arg2);
}

void func_27(int arg0)
{
    int var1;
    var1 = arg0;
    if (global21)
    {
        var1 = (*global21)(arg0);
    }
    MotionModule(0x3, var1, MotionModuleF(0x1));
}

void func_28(int arg0, float arg1, int arg2)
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

void func_29(int arg0, float arg1, int arg2, int arg3)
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

int func_30(int arg0)
{
    if (randi(0, arg0) == 0)
    {
        return 0x1;
    }
    return 0;
}

int func_31(int arg0)
{
    int var1;
    var1 = MotionModule(0x7);
    if (var1 == arg0 || var1 == arg0 + 0x1 || var1 == arg0 + 0x2 || var1 == arg0 + 0x3)
    {
        return 0x1;
    }
    return 0;
}

int func_32(int arg0, int arg1)
{
    if (arg0 == arg1 || arg0 == arg1 + 0x1 || arg0 == arg1 + 0x2 || arg0 == arg1 + 0x3)
    {
        return 0x1;
    }
    return 0;
}

void func_33()
{
    PostureModule(0x271c);
    PostureModule(0x2);
}

int func_34()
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

void func_35(int arg0, float arg1, int arg2)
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

void func_36()
{
    printf("sys_line_waza_customize_init");
    callFunc3(func_37);
}

void func_37()
{
    printf("sys_line_waza_customize_control");
    if (global22)
    {
        (*global22)();
    }
}

void func_38()
{
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000001);
    WorkModule(0x19, 0x1f000002);
    WorkModule(0x19, 0x1f000003);
    WorkModule(0x19, 0x1f000004);
    WorkModule(0x19, 0x1f000005);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x19, 0x1f000007);
}

int func_39()
{
    if (func_43())
    {
        return 0x1;
    }
    if (func_44())
    {
        return 0x1;
    }
    if (func_46())
    {
        return 0x1;
    }
    if (func_47())
    {
        return 0x1;
    }
    if (func_48())
    {
        return 0x1;
    }
    if (func_49())
    {
        return 0x1;
    }
    if (func_51())
    {
        return 0x1;
    }
    if (func_52())
    {
        return 0x1;
    }
    return 0;
}

void func_40()
{
    WorkModule(0x19, 0x1f000008);
    WorkModule(0x19, 0x1f00000a);
    WorkModule(0x19, 0x1f00000b);
    WorkModule(0x19, 0x1f00000c);
    WorkModule(0x19, 0x1f00000d);
    WorkModule(0x19, 0x1f00000e);
    WorkModule(0x19, 0x1f00000f);
    WorkModule(0x19, 0x1f000010);
    WorkModule(0x19, 0x1f000011);
}

int func_41()
{
    if (func_55())
    {
        return 0x1;
    }
    if (WorkModule(0x10, 0x2000000b))
    {
        func_16(0xd8, 0);
        return 0x1;
    }
    if (func_56())
    {
        return 0x1;
    }
    if (func_567())
    {
        return 0x1;
    }
    if (func_58())
    {
        return 0x1;
    }
    if (func_59())
    {
        return 0x1;
    }
    if (func_61())
    {
        return 0x1;
    }
    if (func_62())
    {
        return 0x1;
    }
    if (func_63())
    {
        return 0x1;
    }
    if (func_65())
    {
        return 0x1;
    }
    if (func_66())
    {
        return 0x1;
    }
    if (func_67())
    {
        return 0x1;
    }
    return 0;
}

int func_42()
{
    if (WorkModule(0x10, 0x2000001b))
    {
        StatusModule(0x2711, 0x57);
        return 0x1;
    }
    return 0;
}

int func_43()
{
    if (func_71(global23))
    {
        return 0x1;
    }
    if (global18 != 0)
    {
        return 0;
    }
    if (func_60())
    {
        return 0x1;
    }
    if (global24 & 0x2000)
    {
        if (WorkModule(0x15, 0x1e000063))
        {
            if (func_72(global25))
            {
                func_16(0x153, 0x1);
                return 0x1;
            }
        }
    }
    if (global24 & 0x4000)
    {
        if (WorkModule(0x15, 0x1e000064))
        {
            if (func_72(global26))
            {
                func_16(0x154, 0x1);
                return 0x1;
            }
        }
    }
    if (global24 & 0x8000)
    {
        if (WorkModule(0x15, 0x1e000065))
        {
            if (func_72(global27))
            {
                if (gm_dl_ok()) // v23: not on the ground while the stand is out
                {
                    func_16(0x155, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (global24 & 0x1000)
    {
        if (WorkModule(0x15, 0x1e000094))
        {
            if (global1 == 0x38)
            {
                if (BattleObject(0x61))
                {
                    func_16(0x156, 0x1);
                    return 0x1;
                }
                else if (WorkModule(0x10, 0x20000006) && WorkModule(0x10, 0x20000008))
                {
                    func_16(0x164, 0x1);
                    return 0x1;
                }
            }
            else if (BattleObject(0x61))
            {
                func_16(0x156, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e000062))
        {
            if (func_72(global28))
            {
                func_16(0x152, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_44()
{
    return func_45();
}

int func_45()
{
    if (global18 != 0)
    {
        return 0;
    }
    if ((global24 & 0x20000000) != 0 && WorkModule(0x15, 0x1e000076) == 0x1 && ItemModule(0x4) == 0x1 && ItemModule(0x5, 0x800000) == 0)
    {
        func_16(0x8c, 0);
        return 0x1;
    }
    if ((global29 & 0x1bf) != 0 && WorkModule(0x15, 0x1e000074) == 0x1)
    {
        if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
            return 0x1;
        }
    }
    return 0;
}

int func_46()
{
    if (global18 != 0)
    {
        return 0;
    }
    if (global24 & 0x20000000)
    {
        if (WorkModule(0x15, 0x1e00006d))
        {
            func_16(0x35, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_47()
{
    if (func_71(global30))
    {
        return 0x1;
    }
    if (global18 != 0)
    {
        return 0;
    }
    if (global24 & 0x1)
    {
        if (ItemModule(0x11) == 0x6f)
        {
            func_16(0x10d, 0x1);
            return 0x1;
        }
    }
    if ((global24 & 0x10) != 0)
    {
        if (WorkModule(0x15, 0x1e00007b) == 0x1 && ItemModule(0x5, 0x4) == 0x1)
        {
            func_16(0x94, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000082) == 0x1 && ItemModule(0x5, 0x2) == 0x1)
        {
            func_16(0x98, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000059))
        {
            func_16(0x2b, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x20)
    {
        if (WorkModule(0x15, 0x1e00005c))
        {
            func_16(0x31, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x40)
    {
        if (WorkModule(0x15, 0x1e00005f))
        {
            func_16(0x2e, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x4)
    {
        if (WorkModule(0x15, 0x1e000056))
        {
            func_16(0x29, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x1)
    {
        if (WorkModule(0x15, 0x1e000072))
        {
            if (0 < ItemModule(0))
            {
                if (ItemModule(0x22))
                {
                    func_16(0x8a, 0x1);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e000073))
        {
            if (0 < ItemModule(0x1))
            {
                if (ItemModule(0x4) == 0)
                {
                    func_16(0x8b, 0x1);
                    return 0x1;
                }
            }
        }
    }
    else if (BattleObject(0x86, 0x1))
    {
        if (WorkModule(0x15, 0x1e000072))
        {
            if (0 < ItemModule(0))
            {
                if (ItemModule(0x22))
                {
                    func_16(0x8a, 0);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e000073))
        {
            if (0 < ItemModule(0x1))
            {
                if (ItemModule(0x4) == 0)
                {
                    func_16(0x8b, 0);
                    return 0x1;
                }
            }
        }
    }
    if ((global24 & 0x2) != 0 && WorkModule(0x15, 0x1e00007d) == 0x1 && ItemModule(0x5, 0x4) == 0x1)
    {
        func_16(0x93, 0x1);
        return 0x1;
    }
    if (global24 & 0x8)
    {
        if (WorkModule(0x15, 0x1e000057))
        {
            func_16(0x2a, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x2)
    {
        if (WorkModule(0x15, 0x1e000081) == 0x1 && ItemModule(0x5, 0x2) == 0x1)
        {
            func_16(0x98, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000055))
        {
            func_16(0x28, 0x1);
            return 0x1;
        }
    }
    if ((global24 & 0x1) != 0)
    {
        if (WorkModule(0x15, 0x1e00007e) == 0x1 && ItemModule(0x5, 0x4) == 0x1)
        {
            func_16(0x92, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000080) == 0x1 && ItemModule(0x5, 0x2) == 0x1)
        {
            func_16(0x98, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000053))
        {
            if (WorkModule(0x6, 0x13000106) == 0x3)
            {
                func_16(0x26, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e000052))
        {
            func_16(0x25, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_48()
{
    if (global18 != 0)
    {
        return 0;
    }
    if (global24 & 0x1000000)
    {
        if (WorkModule(0x15, 0x1e000026))
        {
            func_16(0x1f, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x2000000)
    {
        if (WorkModule(0x15, 0x1e000027))
        {
            func_16(0x20, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x4000000)
    {
        if (WorkModule(0x15, 0x1e000028))
        {
            func_16(0x21, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_49()
{
    if (global18 != 0)
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000029))
    {
        if (func_50() && !gm_hold_blocked(0x1b))   // v25: no shield in the held down special's window
        {
            func_16(0x1b, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_50()
{
    if (ControlModule(0x2712, 0x3))
    {
        return 0x1;
    }
    return 0;
}

int func_51()
{
    int var0;
    int var1;
    if (global18 != 0)
    {
        return 0;
    }
    if (global24 & 0x200000)
    {
        if (WorkModule(0x15, 0x1e00002c))
        {
            func_16(0xa, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x100000)
    {
        if (WorkModule(0x15, 0x1e00002b))
        {
            if (ControlModule(0x271c))
            {
                var0 = ControlModule(0x14, 0, 0x14);
                var1 = ControlModule(0x15);
                WorkModule(0x7, var1 - var0, 0x1000007b);
                func_16(0xa, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_52(int arg0)
{
    if (global18 != 0)
    {
        return 0;
    }
    if (global31 & 0x2)
    {
        if (WorkModule(0x15, 0x1e000039) && BattleObject(0x80) == 0x1)
        {
            func_16(0x14d, 0);
            return 0x1;
        }
    }
    if (global31 & 0x4)
    {
        if (WorkModule(0x15, 0x1e00003b) && BattleObject(0x80) == 0x1)
        {
            func_16(0x14d, 0);
            return 0x1;
        }
    }
    if (global31 & 0x1)
    {
        if (WorkModule(0x15, 0x1e00003a) && BattleObject(0x80) == 0x1)
        {
            func_16(0x14d, 0);
            return 0x1;
        }
    }
    if (global24 & 0x80000)
    {
        if (WorkModule(0x15, 0x1e000031))
        {
            func_16(0x7, 0x1);
            return 0x1;
        }
    }
    if (global24 & 0x20000)
    {
        if (WorkModule(0x15, 0x1e00002d))
        {
            func_16(0x3, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e000034))
    {
        if (func_53())
        {
            if (arg0 == 0)
            {
                func_16(0x11, 0x1);
            }
            else
            {
                func_16(0x12, 0x1);
            }
            return 0x1;
        }
    }
    if (global24 & 0x40000)
    {
        if (WorkModule(0x15, 0x1e00002f))
        {
            func_16(0x6, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e00003c))
    {
        if (func_54())
        {
            func_16(0x1, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_53()
{
    if (global32 <= WorkModuleF(0, 0x200001a))
    {
        return 0x1;
    }
    return 0;
}

int func_54()
{
    if (func_88() >= WorkModuleF(0, 0x2000001))
    {
        if (global32 > WorkModuleF(0, 0x200001a))
        {
            return 0x1;
        }
    }
    return 0;
}

int func_55()
{
    if (global18 != 0)
    {
        return 0;
    }
    if (func_71(global33))
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00001c))
    {
        if (WorkModule(0x6, 0x1000000d) < WorkModule(0x6, 0x13000029))
        {
            func_16(0x17, 0);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e00001b))
    {
        func_16(0x16, 0);
        return 0x1;
    }
    return 0;
}

int func_56()
{
    if (func_71(global34))
    {
        return 0;
    }
    if (global18 == 0x2 && GroundModule(0x2725) && global32 > WorkModuleF(0, 0x200006c) && WorkModule(0x15, 0x1e00001f) && GroundModule(0x2724) && WorkModule(0x6, 0x10000003) == 0)
    {
        WorkModule(0x2710, 0x2100000b);
        func_16(0x72, 0x1);
        return 0x1;
    }
    else if (WorkModule(0x10, 0x2100000b) == 0x1)
    {
        printf("DELETE_CHANGE_STATUS_REQUEST !!!!!!!");
        WorkModule(0x2711, 0x2100000b);
        StatusModule(0xc);
    }
    return 0;
}

int func_57()
{
    if (global18 == 0x2 && WorkModule(0x15, 0x1e00001f) && GroundModule(0x2724) && GroundModule(0x2725))
    {
        func_16(0x72, 0);
        return 0x1;
    }
    return 0;
}

int func_58()
{
    if (func_71(global35))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if (func_60())
    {
        return 0x1;
    }
    if (global24 & 0x4000)
    {
        if (WorkModule(0x15, 0x1e000064))
        {
            if (func_72(global26))
            {
                func_16(0x154, 0x1);
                return 0x1;
            }
        }
    }
    if (global24 & 0x8000)
    {
        if (WorkModule(0x15, 0x1e000065))
        {
            if (func_72(global27))
            {
                if (gm_dl_ok()) // v23: not on the ground while the stand is out
                {
                    func_16(0x155, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (global24 & 0x2000)
    {
        if (WorkModule(0x15, 0x1e000063))
        {
            if (func_72(global25))
            {
                func_16(0x153, 0x1);
                return 0x1;
            }
        }
    }
    if (global24 & 0x1000)
    {
        if (WorkModule(0x15, 0x1e000094))
        {
            if (global1 == 0x38)
            {
                if (BattleObject(0x61))
                {
                    func_16(0x156, 0x1);
                    return 0x1;
                }
                else if (WorkModule(0x10, 0x20000006) && WorkModule(0x10, 0x20000008))
                {
                    func_16(0x164, 0x1);
                    return 0x1;
                }
            }
            else if (BattleObject(0x61))
            {
                func_16(0x156, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e000062))
        {
            if (func_72(global28))
            {
                func_16(0x152, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_59()
{
    if (func_71(global36))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if ((global24 & 0x20000000) != 0 && WorkModule(0x15, 0x1e000076) == 0x1 && ItemModule(0x4) == 0x1 && ItemModule(0x5, 0x800000) == 0)
    {
        func_16(0x8c, 0);
        return 0x1;
    }
    if ((global29 & 0x1fe00) != 0 && WorkModule(0x15, 0x1e000074) == 0x1)
    {
        if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
            return 0x1;
        }
    }
    return 0;
}

int func_60()
{
    if (WorkModule(0x10, 0x20000074) == 0)
    {
        return 0;
    }
    if (func_71(global37))
    {
        return 0x1;
    }
    return 0;
}

int func_61()
{
    int var0;
    if (global18 != 0x2)
    {
        return 0;
    }
    if (global38 & 0x1)
    {
        if (WorkModule(0x15, 0x1e000051))
        {
            if (WorkModule(0x6, 0x1300011f) != 0)
            {
                if (ControlModule(0x2712, 0x3))
                {
                    var0 = LinkModule(0x2, 0x3);
                    if (!var0)
                    {
                        func_16(0xf1, 0x1);
                        return 0x1;
                    }
                }
            }
        }
    }
    return 0;
}

int func_62()
{
    if (func_71(global39))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if (global24 & 0x400000)
    {
        if (WorkModule(0x15, 0x1e00003d))
        {
            func_16(0x22, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_63()
{
    if (func_71(global40))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if ((global24 & 0x1) != 0)
    {
        if (WorkModule(0x15, 0x1e00008a) == 0x1 && func_64() == 0x1)
        {
            func_16(0xa1, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000061))
        {
            func_16(0x34, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_64()
{
    if ((global29 & 0x600) != 0)
    {
        if (ItemModule(0x4) == 0x1)
        {
            if (ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x5, 0x4) == 0)
            {
                return 0x1;
            }
        }
    }
    return 0;
}

int func_65()
{
    if (func_71(global41))
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        if (global24 & 0x100000 && WorkModule(0x15, 0x1e000040) && ControlModule(0x271c) && WorkModule(0x6, 0x10000007) == 0 && func_83() >= WorkModuleF(0, 0x20000b6) && BattleObject(0x18))
        {
            func_16(0xb3, 0x1);
            return 0x1;
        }
        if (global38 & 0x10 && WorkModule(0x15, 0x1e000041) && WorkModule(0x6, 0x10000007) == 0 && func_83() >= WorkModuleF(0, 0x20000b6) && BattleObject(0x18))
        {
            func_16(0xb3, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000042) && BattleObject(0x18, 0x1))
        {
            func_16(0xb3, 0);
            return 0x1;
        }
    }
    return 0;
}

int func_66()
{
    if (func_71(global42))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if (WorkModule(0x6, 0x1300011e) == 0x1)
    {
        if (func_97() != 0)
        {
            func_16(0x6c, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x6, 0x1300011d) == 0x1)
    {
        if (func_98() != 0)
        {
            func_16(0x6b, 0x1);
            return 0x1;
        }
    }
    return 0;
}

int func_67()
{
    if (func_71(global43))
    {
        return 0x1;
    }
    if (global18 != 0x2)
    {
        return 0;
    }
    if (WorkModule(0x6, 0x1300010c) == 0x1)
    {
        if (global24 & 0x100000)
        {
            if (WorkModule(0x15, 0x1e00003e))
            {
                if (WorkModule(0x6, 0x10000001) < WorkModule(0x6, 0x10000002))
                {
                    if (ControlModule(0x271c))
                    {
                        func_16(0xc, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if (global24 & 0x200000)
        {
            if (WorkModule(0x15, 0x1e00003f))
            {
                if (WorkModule(0x6, 0x10000001) < WorkModule(0x6, 0x10000002))
                {
                    func_16(0xc, 0x1);
                    return 0x1;
                }
            }
        }
    }
    else
    {
        if (global24 & 0x200000)
        {
            if (WorkModule(0x15, 0x1e000044))
            {
                if (WorkModule(0x6, 0x10000001) == 0x1)
                {
                    func_16(0xd, 0x1);
                    return 0x1;
                }
            }
        }
        if (global24 & 0x100000)
        {
            if (WorkModule(0x15, 0x1e000043))
            {
                if (WorkModule(0x6, 0x10000001) == 0x1)
                {
                    if (ControlModule(0x271c))
                    {
                        func_16(0xd, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000045) && func_68() && WorkModule(0x6, 0x10000001) < WorkModule(0x6, 0x10000002))
        {
            func_16(0xd, 0x1);
            return 0x1;
        }
    }
    if (func_71(global44))
    {
        return 0x1;
    }
    return 0;
}

int func_68()
{
    int var0;
    var0 = WorkModule(0x6, 0x1300010c);
    if (var0 == 0x2)
    {
        if (WorkModule(0x6, 0x10000001) >= 0x2 && (ControlModule(0x2712, 0x2) || global32 >= WorkModuleF(0, 0x200001f) && ControlModule(0x271c)))
        {
            if (global4 != 0xd && global4 != 0xa4 || WorkModule(0x10, 0x2100000e) == 0x1)
            {
                if (global5 == 0xb3 && KineticModuleF(0x1, 0x1) > 0)
                {
                    return 0;
                }
                return 0x1;
            }
        }
    }
    else if (var0 == 0x3)
    {
        if (WorkModule(0x6, 0x10000001) >= 0x2 && (global24 & 0x200000 || global32 >= WorkModuleF(0, 0x200001f) && ControlModule(0x271c)))
        {
            if (global4 != 0xd && global4 != 0xa4 || WorkModule(0x10, 0x2100000e) == 0x1)
            {
                if (global5 == 0xb3 && KineticModuleF(0x1, 0x1) > 0)
                {
                    return 0;
                }
                return 0x1;
            }
        }
    }
    return 0;
}

void func_69()
{
    if (global18 == 0x2)
    {
        if (global31 & 0x20000)
        {
            PostureModule(0x2710);
        }
    }
}

void func_70()
{
    func_69();
}

int func_71(int arg0)
{
    if (arg0)
    {
        return (*arg0)();
    }
    return 0;
}

int func_72(int arg0)
{
    if (arg0)
    {
        return (*arg0)();
    }
    return 0x1;
}

void func_73()
{
    printf("sys_line_system_init");
    callFunc3(func_74);
}

void func_74()
{
    int var0;
    int var1;
    global19 = global18;
    global18 = StatusModule(0x1);
    func_77();
    global38 = ControlModule(0x9);
    global24 = ControlModule(0xa, 0);
    global31 = ControlModule(0xa, 0x1);
    global29 = ControlModule(0xa, 0x2);
    global45 = ControlModule(0xa, 0x3);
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

void func_75()
{
    ControlModule(0x2719);
    global46 = 0xfe;
}

void func_76()
{
    ControlModule(0x271a);
    global47 = 0xfe;
}

void func_77()
{
    global48 = ControlModuleF(0);
    global32 = ControlModuleF(0x1);
    global46 = ControlModule(0x2);
    global47 = ControlModule(0x3);
    global49 = ControlModule(0);
}

void func_78(int arg0)
{
    if (ControlModule(0xc))
    {
        ControlModule(0xb);
        global38 = ControlModule(0x9);
        global24 = ControlModule(0xa, 0);
        global31 = ControlModule(0xa, 0x1);
        global29 = ControlModule(0xa, 0x2);
        global45 = ControlModule(0xa, 0x3);
    }
    gm_ar_apply(); // the air run's ramp after the status's kinetic reset (v5)
    if (arg0)
    {
        callFunc3(arg0);
    }
}

void func_79(int arg0, int arg1)
{
    int var2;
    global50 = 0;
    global15 = 0;
    var2 = StatusModule(0xd);
    if (var2 == 0xd0 || var2 == 0xd2 || var2 == 0xfe)
    {
        return;
    }
    if (WorkModule(0x10, 0x2000004d))
    {
        if (func_108(arg0) == 0x1)
        {
            if (global18 == 0)
            {
                arg0 = 0x83;
            }
            else if (global18 == 0x2 || global18 == 0x1)
            {
                arg0 = 0x10;
            }
        }
    }
    StatusModule(0x3, arg0, arg1);
}

void func_80()
{
    global50 = 0;
    global15 = 0;
}

void func_81()
{
    float var0;
    if (WorkModule(0x10, 0x21000001))
    {
        if (global50 <= 2.0f)
        {
            if (FighterUtil(0x23, global6) || global6 == 0x152 || global6 == 0x153 || global6 == 0x154 || global6 == 0x155)
            {
                var0 = -WorkModuleF(0, 0x3000019);
                KineticModule(0x11, 0x1, var0);
                WorkModule(0x2711, 0x21000001);
            }
        }
    }
}

void func_82()
{
    if (!global3)
    {
        if (WorkModule(0x10, 0x21000001))
        {
            if (global50 < 1000000.0f)
            {
                global50 += 1.0f;
            }
        }
    }
    if (global8 || ControlModule(0x13))
    {
        global38 = ControlModule(0x9);
        global24 = ControlModule(0xa, 0);
        global31 = ControlModule(0xa, 0x1);
        global29 = ControlModule(0xa, 0x2);
        global45 = ControlModule(0xa, 0x3);
    }
    gm_ar_update(); // the air run's counter / ramp (v5)
    gm_cr_update(); // Crash Run while he runs faster than his walk (v18)
    gm_bomb_update(); // the step explosion's charge (v8)
    gm_solid_update(); // solid while walking (v15)
    gm_jab_step(); // v28.4: the jab's step forward in its startup
    gm_ss_quake_update(); // the side special throw's long quake (v16)
    rolloff_hold_update(); // roll-off: the air speed cap off while the stick holds the way he moves (universal mechanics)
    gm_pl_update(); // v23: the down special's stand (its hold / tap, its pull, the lockout)
    gm_uh_update(); // v27: the up special's use back (on the ground, hit, at the ledge, KO'd)
}

float func_83()
{
    float var0;
    int var1;
    float var2;
    var0 = WorkModuleF(0, 0x300015f);
    var1 = WorkModule(0x6, 0x10000006);
    if (var1 > 0)
    {
        var2 = KineticModuleF(0x1, 0x1);
        var0 += var2 * WorkModuleF(0, 0x2000024);
        var0 *= MathF(0x2, WorkModuleF(0, 0x20000b5), var1 + 0x1);
    }
    return var0;
}

float func_84()
{
    return func_13(global48);
}

float func_85()
{
    return func_13(global32);
}

float func_86()
{
    return func_13(ControlModuleF(0x2));
}

float func_87()
{
    return func_13(ControlModuleF(0x3));
}

float func_88()
{
    float var0;
    float var1;
    var0 = PostureModuleF(0);
    var1 = global48 * var0;
    return var1;
}

float func_89()
{
    float var0;
    float var1;
    var0 = PostureModuleF(0);
    var1 = global48 * -var0;
    return var1;
}

float func_90()
{
    return KineticModuleF(0x2, 0x1);
}

float func_91()
{
    return KineticModuleF(0x1, 0x1);
}

float func_92()
{
    return KineticModuleF(0x4);
}

float func_93()
{
    return KineticModuleF(0x5);
}

void func_94()
{
    func_20(0x2);
    GroundModule(0x2710, 0x5);
}

int func_95()
{
    if (StopModule(0) == 0x1 || WorkModule(0x6, 0x11000003) > 0)
    {
        return 0x1;
    }
    return 0;
}

int func_96()
{
    int var0;
    var0 = 0;
    if (ControlModuleF(0x5, var0) <= 0)
    {
        return 0x1;
    }
    return 0;
}

int func_97()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    var0 = (float)0xffffffff;
    var1 = (float)0x1;
    var2 = 0;
    var3 = 0;
    if (GroundModule(0x2722, 0x2) != 0)
    {
        if (GroundModule(0xf, 0x2) == 0)
        {
            return 0;
        }
        var2 = var1;
    }
    else if (GroundModule(0x2722, 0x4) != 0)
    {
        if (GroundModule(0xf, 0x4) == 0)
        {
            return 0;
        }
        var2 = var0;
    }
    if (var2 != 0)
    {
        if (WorkModule(0x6, 0x1000000b) <= 0)
        {
            var4 = WorkModuleF(0, 0x20000af);
            if (var2 == var1 && global48 <= -var4 || var2 == var0 && global48 >= var4)
            {
                var5 = KineticModuleF(0x1, 0x1);
                if (var5 > 0)
                {
                    return 0;
                }
                var6 = (float)0;
                var7 = (float)0;
                if (var2 == var1)
                {
                    var6 = GroundModuleF(0x5, 0x2);
                    var7 = GroundModuleF(0x6, 0x2);
                }
                else
                {
                    var6 = GroundModuleF(0x5, 0x4);
                    var7 = GroundModuleF(0x6, 0x4);
                }
                var8 = MathF(0x1, var6, var7);
                var9 = var8 * -var2 * (float)0xb4 / M_PI + 90.0f;
                var10 = WorkModuleF(0, 0x20000b8);
                var11 = WorkModuleF(0, 0x20000b9);
                if (var9 < var10 && var9 > var11)
                {
                    return 0x1;
                }
            }
        }
    }
    return 0;
}

int func_98()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    if (!WorkModule(0x10, 0x2000006c))
    {
        var0 = (float)0xffffffff;
        var1 = (float)0x1;
        var2 = 0;
        if (GroundModule(0x2722, 0x2) != 0)
        {
            if (GroundModule(0xf, 0x2) == 0)
            {
                return 0;
            }
            var2 = var1;
        }
        else if (GroundModule(0x2722, 0x4) != 0)
        {
            if (GroundModule(0xf, 0x4) == 0)
            {
                return 0;
            }
            var2 = var0;
        }
        if (var2 != 0)
        {
            if (var2 != WorkModuleF(0, 0x2) || WorkModule(0x6, 0x10000005) <= 0)
            {
                var3 = WorkModuleF(0, 0x3000073);
                var4 = KineticModuleF(0, 0x1);
                if (func_13(var4) >= var3)
                {
                    var5 = WorkModuleF(0, 0x20000af);
                    var6 = WorkModuleF(0, 0x200001f);
                    if (var2 == var1 && (global48 >= var5 || global24 & 0x8000000) || var2 == var0 && (global48 <= -var5 || global24 & 0x10000000))
                    {
                        return 0x1;
                    }
                }
            }
        }
    }
    return 0;
}

int func_99()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (GroundModule(0x2724) && GroundModule(0x2725) && WorkModule(0x6, 0x10000003) == 0)
    {
        var0 = GroundModuleF(0x7);
        var1 = GroundModuleF(0x1);
        var2 = PostureModuleF(0x1);
        var3 = func_14(var1 - var2);
        if (var0 != var3)
        {
            return 0x1;
        }
        else
        {
            return 0;
        }
    }
    return 0;
}

void func_100(int arg0)
{
    if (arg0 != 0)
    {
        WorkModule(0x19, 0x1f000009);
    }
    else
    {
        WorkModule(0x1a, 0x1f000009);
    }
    GroundModule(0x2711, arg0);
}

void func_101()
{
    KineticModule(0, 0x6);
    func_20(0);
    GroundModule(0x2710, 0x1);
}

void func_102()
{
    KineticModule(0, 0);
    func_20(0x2);
    GroundModule(0x2710, 0x5);
}

void func_103()
{
    if (!WorkModule(0x10, 0x20000004))
    {
        ItemModule(0x6, 0, 0, 0xffffffff, 0x1);
        if (ItemModule(0x3))
        {
            WorkModule(0x2710, 0x20000004);
            ControlModule(0x271b);
            ControlModule(0x271f);
            global24 = 0;
            global31 = 0;
            global29 = 0;
            global45 = 0;
            global38 = 0;
        }
    }
}

void func_104()
{
    if ((global29 & 0x100000) != 0)
    {
        func_103();
    }
    else if (BattleObject(0x86, 0x1))
    {
        func_103();
    }
}

void func_105()
{
    if (ItemModule(0x4) == 0x1 && (global29 & 0x20000) != 0 && ItemModule(0x5, 0x800000) == 0)
    {
        ItemModule(0x7, 0, 0, WorkModuleF(0, 0x300003d));
        BattleObject(0x1c, 0x10);
        ControlModule(0x271b);
        ControlModule(0x271f);
        global24 = 0;
        global31 = 0;
        global29 = 0;
        global45 = 0;
        WorkModule(0x2710, 0x20000004);
    }
}

void func_106()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        func_20(0);
        GroundModule(0x2710, 0x1);
        if (func_32(MotionModule(0x7), WorkModule(0x6, 0x11000003)) == 0x1)
        {
            func_23(WorkModule(0x6, 0x11000002));
        }
        else
        {
            func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
        }
        WorkModule(0x2711, 0x2100000d);
        WorkModule(0x7, 0x2, 0x11000004);
        WorkModule(0x16, 0x1e000000);
        WorkModule(0x17, 0x1e000002);
    }
    else
    {
        KineticModule(0, 0);
        func_20(0x2);
        GroundModule(0x2710, 0x5);
        if (func_32(MotionModule(0x7), WorkModule(0x6, 0x11000002)) == 0x1)
        {
            func_23(WorkModule(0x6, 0x11000003));
        }
        else
        {
            func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
        }
        WorkModule(0x2711, 0x2100000d);
        WorkModule(0x7, 0, 0x11000004);
        WorkModule(0x17, 0x1e000000);
        WorkModule(0x16, 0x1e000002);
    }
}

int func_107(int arg0)
{
    int var1;
    var1 = gm_ar_motion(arg0); // the air run's specials: ground motions (v5)
    if (global51 != 0xffffffff)
    {
        if (var1 >= global51 && var1 < global52)
        {
            var1 += WorkModule(0x6, 0x10000048);
        }
        else if (var1 >= global52 && var1 < global53)
        {
            var1 += 0; // v14: the side special is always the default slots (Little Mac's custom 2 written there)
        }
        else if (var1 >= global53 && var1 < global54)
        {
            var1 += WorkModule(0x6, 0x1000004a);
        }
        else if (var1 >= global54 && var1 < global55)
        {
            var1 += WorkModule(0x6, 0x1000004b);
        }
    }
    return var1;
}

int func_108(int arg0)
{
    if (arg0 >= 0x25 && arg0 <= 0x2a || arg0 == 0x2b || arg0 == 0x2e || arg0 == 0x31 || FighterUtil(0x23, arg0) || arg0 == 0x35 || arg0 == 0x37 || arg0 == 0x75 || arg0 == 0x81 || arg0 == 0x87 || arg0 == 0x8c || arg0 == 0x8d || arg0 == 0x91 || arg0 == 0x92 || arg0 == 0x93 || arg0 == 0x94 || arg0 == 0x97 || arg0 >= 0x98 && arg0 <= 0xa2 || arg0 >= 0x152 && arg0 <= 0x156)
    {
        return 0x1;
    }
    return 0;
}

int func_109()
{
    int var0;
    var0 = ItemModule(0x11);
    return WorkModule(0x2712, 0x2000000b) == 0 && WorkModule(0x2712, 0x20000032) == 0 && var0 != 0;
}

void func_110()
{
    BattleObject(0x78);
}

void func_111()
{
    if (global6 == 0xe)
    {
        WorkModule(0x2710, 0x2000005f);
    }
}

void func_112()
{
    sv_set_mem(0x1, 0, 0xbf, func_1670);
    sv_set_mem(0x1, 0x1, 0xbf, func_1671);
    sv_set_mem(0x1, 0x2, 0xbf, func_1673);
    sv_set_mem(0x1, 0, 0xc0, func_1674);
    sv_set_mem(0x1, 0x1, 0xc0, func_1676);
    sv_set_mem(0x1, 0x2, 0xc0, func_1678);
    sv_set_mem(0x1, 0, 0xc1, func_1679);
    sv_set_mem(0x1, 0x1, 0xc1, func_1680);
    sv_set_mem(0x1, 0x2, 0xc1, func_1682);
    sv_set_mem(0x1, 0, 0xc2, func_1765);
    sv_set_mem(0x1, 0x1, 0xc2, func_1767);
    sv_set_mem(0x1, 0x2, 0xc2, func_1769);
    sv_set_mem(0x1, 0, 0xc3, func_1776);
    sv_set_mem(0x1, 0x1, 0xc3, func_1777);
    sv_set_mem(0x1, 0x2, 0xc3, func_1779);
    sv_set_mem(0x1, 0, 0xc4, func_1788);
    sv_set_mem(0x1, 0x1, 0xc4, func_1789);
    sv_set_mem(0x1, 0x2, 0xc4, func_1791);
    sv_set_mem(0x1, 0, 0xf6, func_1963);
    sv_set_mem(0x1, 0x1, 0xf6, func_1964);
    sv_set_mem(0x1, 0x2, 0xf6, func_1967);
    sv_set_mem(0x1, 0, 0xfa, func_1831);
    sv_set_mem(0x1, 0x1, 0xfa, func_1832);
    sv_set_mem(0x1, 0x2, 0xfa, func_1834);
    sv_set_mem(0x1, 0, 0xcc, func_1837);
    sv_set_mem(0x1, 0x1, 0xcc, func_1838);
    sv_set_mem(0x1, 0x2, 0xcc, func_1840);
    sv_set_mem(0x1, 0, 0xcd, func_1843);
    sv_set_mem(0x1, 0x1, 0xcd, func_1844);
    sv_set_mem(0x1, 0x2, 0xcd, func_1846);
    sv_set_mem(0x1, 0, 0x1a, func_481);
    sv_set_mem(0x1, 0x1, 0x1a, func_520);
    sv_set_mem(0x1, 0x2, 0x1a, func_540);
    sv_set_mem(0x1, 0, 0x102, func_1983);
    sv_set_mem(0x1, 0x1, 0x102, func_1984);
    sv_set_mem(0x1, 0x2, 0x102, func_1986);
    sv_set_mem(0x1, 0, 0x103, func_1987);
    sv_set_mem(0x1, 0x1, 0x103, func_1988);
    sv_set_mem(0x1, 0x2, 0x103, func_1990);
    sv_set_mem(0x1, 0, 0x11b, func_2195);
    sv_set_mem(0x1, 0x1, 0x11b, func_2196);
    sv_set_mem(0x1, 0x2, 0x11b, func_2198);
    sv_set_mem(0x1, 0, 0xce, func_1849);
    sv_set_mem(0x1, 0x1, 0xce, func_1850);
    sv_set_mem(0x1, 0x2, 0xce, func_1852);
    sv_set_mem(0x1, 0, 0xcf, func_1855);
    sv_set_mem(0x1, 0x1, 0xcf, func_1856);
    sv_set_mem(0x1, 0x2, 0xcf, func_1858);
    sv_set_mem(0x1, 0, 0x141, func_1861);
    sv_set_mem(0x1, 0x1, 0x141, func_1862);
    sv_set_mem(0x1, 0x2, 0x141, func_1864);
    sv_set_mem(0x1, 0, 0x11f, func_2201);
    sv_set_mem(0x1, 0x1, 0x11f, func_2202);
    sv_set_mem(0x1, 0x2, 0x11f, func_2204);
    sv_set_mem(0x1, 0, 0x120, func_2205);
    sv_set_mem(0x1, 0x1, 0x120, func_2206);
    sv_set_mem(0x1, 0x2, 0x120, func_2208);
    sv_set_mem(0x1, 0, 0x121, func_2209);
    sv_set_mem(0x1, 0x1, 0x121, func_2210);
    sv_set_mem(0x1, 0x2, 0x121, func_2212);
    sv_set_mem(0x1, 0, 0x126, func_2221);
    sv_set_mem(0x1, 0x1, 0x126, func_2222);
    sv_set_mem(0x1, 0x2, 0x126, func_2224);
    sv_set_mem(0x1, 0, 0x127, func_2225);
    sv_set_mem(0x1, 0x1, 0x127, func_2226);
    sv_set_mem(0x1, 0x2, 0x127, func_2228);
}

void func_113()
{
    sv_set_mem(0x1, 0, 0, func_670);
    sv_set_mem(0x1, 0, 0x1, func_697);
    sv_set_mem(0x1, 0, 0x2, func_699);
    sv_set_mem(0x1, 0, 0xa, func_469);
    sv_set_mem(0x1, 0, 0xb, func_472);
    sv_set_mem(0x1, 0, 0xc, func_474);
    sv_set_mem(0x1, 0, 0xd, func_475);
    sv_set_mem(0x1, 0, 0xe, func_476);
    sv_set_mem(0x1, 0, 0xf, func_477);
    sv_set_mem(0x1, 0, 0x10, func_977);
    sv_set_mem(0x1, 0, 0x16, func_478);
    sv_set_mem(0x1, 0, 0x17, func_479);
    sv_set_mem(0x1, 0, 0x18, func_480);
    sv_set_mem(0x1, 0, 0x19, func_978);
    sv_set_mem(0x1, 0, 0x3, func_700);
    sv_set_mem(0x1, 0, 0x4, func_701);
    sv_set_mem(0x1, 0, 0x5, func_702);
    sv_set_mem(0x1, 0, 0x6, func_705);
    sv_set_mem(0x1, 0, 0x7, func_706);
    sv_set_mem(0x1, 0, 0x8, func_707);
    sv_set_mem(0x1, 0, 0x9, func_708);
    sv_set_mem(0x1, 0, 0x11, func_593);
    sv_set_mem(0x1, 0, 0x12, func_594);
    sv_set_mem(0x1, 0, 0x13, func_595);
    sv_set_mem(0x1, 0, 0x14, func_596);
    sv_set_mem(0x1, 0, 0x15, func_597);
    sv_set_mem(0x1, 0, 0x1b, func_388);
    sv_set_mem(0x1, 0, 0x1c, func_389);
    sv_set_mem(0x1, 0, 0x1d, func_390);
    sv_set_mem(0x1, 0, 0x1e, func_391);
    sv_set_mem(0x1, 0, 0x1f, func_361);
    sv_set_mem(0x1, 0, 0x20, func_362);
    sv_set_mem(0x1, 0, 0x21, func_363);
    sv_set_mem(0x1, 0, 0x22, func_365);
    sv_set_mem(0x1, 0, 0x23, func_349);
    sv_set_mem(0x1, 0, 0x24, func_353);
    sv_set_mem(0x1, 0, 0x59, func_392);
    sv_set_mem(0x1, 0, 0x5a, func_393);
    sv_set_mem(0x1, 0, 0x5b, func_394);
    sv_set_mem(0x1, 0, 0x5c, func_395);
    sv_set_mem(0x1, 0, 0x5d, func_396);
    sv_set_mem(0x1, 0, 0x5e, func_397);
    sv_set_mem(0x1, 0, 0x5f, func_841);
    sv_set_mem(0x1, 0, 0x60, func_846);
    sv_set_mem(0x1, 0, 0x61, func_850);
    sv_set_mem(0x1, 0, 0x62, func_854);
    sv_set_mem(0x1, 0, 0x63, func_833);
    sv_set_mem(0x1, 0, 0x64, func_1697);
    sv_set_mem(0x1, 0, 0x65, func_1701);
    sv_set_mem(0x1, 0, 0x66, func_1705);
    sv_set_mem(0x1, 0, 0x67, func_1710);
    sv_set_mem(0x1, 0, 0x68, func_1715);
    sv_set_mem(0x1, 0, 0x71, func_671);
    sv_set_mem(0x1, 0, 0x69, func_633);
    sv_set_mem(0x1, 0, 0x6a, func_634);
    sv_set_mem(0x1, 0, 0x6b, func_643);
    sv_set_mem(0x1, 0, 0x6c, func_648);
    sv_set_mem(0x1, 0, 0x6d, func_653);
    sv_set_mem(0x1, 0, 0x6e, func_658);
    sv_set_mem(0x1, 0, 0x6f, func_662);
    sv_set_mem(0x1, 0, 0x70, func_666);
    sv_set_mem(0x1, 0, 0x72, func_147);
    sv_set_mem(0x1, 0, 0x73, func_148);
    sv_set_mem(0x1, 0, 0x74, func_149);
    sv_set_mem(0x1, 0, 0x75, func_150);
    sv_set_mem(0x1, 0, 0x76, func_151);
    sv_set_mem(0x1, 0, 0x77, func_152);
    sv_set_mem(0x1, 0, 0x78, func_153);
    sv_set_mem(0x1, 0, 0x79, func_154);
    sv_set_mem(0x1, 0, 0x7a, func_155);
    sv_set_mem(0x1, 0, 0x108, func_156);
    sv_set_mem(0x1, 0, 0x7b, func_1019);
    sv_set_mem(0x1, 0, 0x7c, func_1019);
    sv_set_mem(0x1, 0, 0x7d, func_157);
    sv_set_mem(0x1, 0, 0x7e, func_482);
    sv_set_mem(0x1, 0, 0x7f, func_483);
    sv_set_mem(0x1, 0, 0x80, func_484);
    sv_set_mem(0x1, 0, 0x81, func_485);
    sv_set_mem(0x1, 0, 0x82, func_486);
    sv_set_mem(0x1, 0, 0x83, func_1930);
    sv_set_mem(0x1, 0, 0x84, func_1934);
    sv_set_mem(0x1, 0, 0x85, func_1938);
    sv_set_mem(0x1, 0, 0x86, func_1943);
    sv_set_mem(0x1, 0, 0x87, func_1947);
    sv_set_mem(0x1, 0, 0x88, func_1951);
    sv_set_mem(0x1, 0, 0x89, func_1955);
    sv_set_mem(0x1, 0, 0x25, func_244);
    sv_set_mem(0x1, 0, 0x26, func_335);
    sv_set_mem(0x1, 0, 0x27, func_245);
    sv_set_mem(0x1, 0, 0x28, func_246);
    sv_set_mem(0x1, 0, 0x29, func_247);
    sv_set_mem(0x1, 0, 0x2a, func_248);
    sv_set_mem(0x1, 0, 0x2b, func_249);
    sv_set_mem(0x1, 0, 0x2c, func_250);
    sv_set_mem(0x1, 0, 0x2d, func_252);
    sv_set_mem(0x1, 0, 0x31, func_253);
    sv_set_mem(0x1, 0, 0x32, func_254);
    sv_set_mem(0x1, 0, 0x33, func_256);
    sv_set_mem(0x1, 0, 0x2e, func_257);
    sv_set_mem(0x1, 0, 0x2f, func_258);
    sv_set_mem(0x1, 0, 0x30, func_260);
    sv_set_mem(0x1, 0, 0x34, func_261);
    sv_set_mem(0x1, 0, 0x35, func_1032);
    sv_set_mem(0x1, 0, 0x36, func_1037);
    sv_set_mem(0x1, 0, 0x37, func_1044);
    sv_set_mem(0x1, 0, 0x38, func_1050);
    sv_set_mem(0x1, 0, 0x39, func_1054);
    sv_set_mem(0x1, 0, 0x3a, func_1059);
    sv_set_mem(0x1, 0, 0x3b, func_1066);
    sv_set_mem(0x1, 0, 0x3c, func_1071);
    sv_set_mem(0x1, 0, 0x3d, func_1076);
    sv_set_mem(0x1, 0, 0x3e, func_1080);
    sv_set_mem(0x1, 0, 0x3f, func_1087);
    sv_set_mem(0x1, 0, 0x40, func_1099);
    sv_set_mem(0x1, 0, 0x41, func_1110);
    sv_set_mem(0x1, 0, 0x42, func_1119);
    sv_set_mem(0x1, 0, 0x43, func_1124);
    sv_set_mem(0x1, 0, 0x44, func_1128);
    sv_set_mem(0x1, 0, 0x45, func_783);
    sv_set_mem(0x1, 0, 0x46, func_788);
    sv_set_mem(0x1, 0, 0x47, func_793);
    sv_set_mem(0x1, 0, 0x48, func_794);
    sv_set_mem(0x1, 0, 0x49, func_900);
    sv_set_mem(0x1, 0, 0x4a, func_908);
    sv_set_mem(0x1, 0, 0x4b, func_913);
    sv_set_mem(0x1, 0, 0x4c, func_795);
    sv_set_mem(0x1, 0, 0x4d, func_920);
    sv_set_mem(0x1, 0, 0x4e, func_924);
    sv_set_mem(0x1, 0, 0x4f, func_928);
    sv_set_mem(0x1, 0, 0x50, func_932);
    sv_set_mem(0x1, 0, 0x51, func_936);
    sv_set_mem(0x1, 0, 0x52, func_973);
    sv_set_mem(0x1, 0, 0x53, func_969);
    sv_set_mem(0x1, 0, 0x54, func_940);
    sv_set_mem(0x1, 0, 0x55, func_944);
    sv_set_mem(0x1, 0, 0x56, func_948);
    sv_set_mem(0x1, 0, 0x57, func_952);
    sv_set_mem(0x1, 0, 0x58, func_956);
    sv_set_mem(0x1, 0, 0xb3, func_1143);
    sv_set_mem(0x1, 0, 0xb4, func_1151);
    sv_set_mem(0x1, 0, 0xb5, func_1156);
    sv_set_mem(0x1, 0, 0xb6, func_1160);
    sv_set_mem(0x1, 0, 0xb7, func_1165);
    sv_set_mem(0x1, 0, 0x8a, func_1172);
    sv_set_mem(0x1, 0, 0x8b, func_1193);
    sv_set_mem(0x1, 0, 0x8c, func_1177);
    sv_set_mem(0x1, 0, 0x8d, func_1188);
    sv_set_mem(0x1, 0, 0x8e, func_1207);
    sv_set_mem(0x1, 0, 0x8f, func_1198);
    sv_set_mem(0x1, 0, 0x90, func_1202);
    sv_set_mem(0x1, 0, 0x91, func_1212);
    sv_set_mem(0x1, 0, 0x92, func_1726);
    sv_set_mem(0x1, 0, 0x93, func_1733);
    sv_set_mem(0x1, 0, 0x94, func_1739);
    sv_set_mem(0x1, 0, 0x96, func_1745);
    sv_set_mem(0x1, 0, 0x95, func_1751);
    sv_set_mem(0x1, 0, 0x97, func_1756);
    sv_set_mem(0x1, 0, 0x98, func_1326);
    sv_set_mem(0x1, 0, 0x99, func_1330);
    sv_set_mem(0x1, 0, 0x9a, func_1334);
    sv_set_mem(0x1, 0, 0x9b, func_1338);
    sv_set_mem(0x1, 0, 0x9c, func_1342);
    sv_set_mem(0x1, 0, 0x9d, func_1346);
    sv_set_mem(0x1, 0, 0x9e, func_1350);
    sv_set_mem(0x1, 0, 0x9f, func_1360);
    sv_set_mem(0x1, 0, 0xa0, func_1365);
    sv_set_mem(0x1, 0, 0xa1, func_1354);
    sv_set_mem(0x1, 0, 0xa2, func_1369);
    sv_set_mem(0x1, 0, 0xa3, func_568);
    sv_set_mem(0x1, 0, 0xa4, func_572);
    sv_set_mem(0x1, 0, 0xa5, func_577);
    sv_set_mem(0x1, 0, 0xa6, func_1216);
    sv_set_mem(0x1, 0, 0xc5, func_822);
    sv_set_mem(0x1, 0, 0xc6, func_828);
    sv_set_mem(0x1, 0, 0xd0, func_1220);
    sv_set_mem(0x1, 0, 0xd1, func_1224);
    sv_set_mem(0x1, 0, 0xd2, func_1228);
    sv_set_mem(0x1, 0, 0xd3, func_1251);
    sv_set_mem(0x1, 0, 0xd4, func_1255);
    sv_set_mem(0x1, 0, 0xd5, func_1259);
    sv_set_mem(0x1, 0, 0xd6, func_1264);
    sv_set_mem(0x1, 0, 0xd7, func_1268);
    sv_set_mem(0x1, 0, 0xd8, func_1272);
    sv_set_mem(0x1, 0, 0xd9, func_1276);
    sv_set_mem(0x1, 0, 0xda, func_1010);
    sv_set_mem(0x1, 0, 0xdb, func_837);
    sv_set_mem(0x1, 0, 0xdd, func_1285);
    sv_set_mem(0x1, 0, 0xde, func_1289);
    sv_set_mem(0x1, 0, 0xb1, func_211);
    sv_set_mem(0x1, 0, 0xb2, func_227);
    sv_set_mem(0x1, 0, 0x14c, func_212);
    sv_set_mem(0x1, 0, 0x14f, func_2157);
    sv_set_mem(0x1, 0, 0xb8, func_1583);
    sv_set_mem(0x1, 0, 0xb9, func_1594);
    sv_set_mem(0x1, 0, 0xba, func_1605);
    sv_set_mem(0x1, 0, 0xbb, func_1616);
    sv_set_mem(0x1, 0, 0xbc, func_1627);
    sv_set_mem(0x1, 0, 0xe9, func_1638);
    sv_set_mem(0x1, 0, 0xea, func_1643);
    sv_set_mem(0x1, 0, 0xeb, func_1648);
    sv_set_mem(0x1, 0, 0xbd, func_1653);
    sv_set_mem(0x1, 0, 0xbe, func_1659);
    sv_set_mem(0x1, 0, 0x109, func_1666);
    sv_set_mem(0x1, 0, 0xdf, func_1867);
    sv_set_mem(0x1, 0, 0xe3, func_1871);
    sv_set_mem(0x1, 0, 0xe2, func_1875);
    sv_set_mem(0x1, 0, 0xe5, func_1879);
    sv_set_mem(0x1, 0, 0xe4, func_1883);
    sv_set_mem(0x1, 0, 0xe0, func_1887);
    sv_set_mem(0x1, 0, 0xc7, func_1809);
    sv_set_mem(0x1, 0, 0xc8, func_1801);
    sv_set_mem(0x1, 0, 0xc9, func_1816);
    sv_set_mem(0x1, 0, 0xca, func_1824);
    sv_set_mem(0x1, 0, 0xcb, func_1827);
    sv_set_mem(0x1, 0, 0x14d, func_686);
    sv_set_mem(0x1, 0, 0x14e, func_692);
    sv_set_mem(0x1, 0, 0xe6, func_1898);
    sv_set_mem(0x1, 0, 0xe7, func_1891);
    sv_set_mem(0x1, 0, 0xe8, func_1895);
    sv_set_mem(0x1, 0, 0xec, func_1901);
    sv_set_mem(0x1, 0, 0xed, func_1908);
    sv_set_mem(0x1, 0, 0xef, func_1916);
    sv_set_mem(0x1, 0, 0xf0, func_1920);
    sv_set_mem(0x1, 0, 0xee, func_1912);
    sv_set_mem(0x1, 0, 0xf1, func_123);
    sv_set_mem(0x1, 0, 0xf2, func_128);
    sv_set_mem(0x1, 0, 0xf3, func_132);
    sv_set_mem(0x1, 0, 0xf4, func_138);
    sv_set_mem(0x1, 0, 0xf5, func_142);
    sv_set_mem(0x1, 0, 0xf7, func_1968);
    sv_set_mem(0x1, 0, 0xf8, func_1233);
    sv_set_mem(0x1, 0, 0x10e, func_1237);
    sv_set_mem(0x1, 0, 0xf9, func_1293);
    sv_set_mem(0x1, 0, 0xfe, func_1507);
    sv_set_mem(0x1, 0, 0xfb, func_1513);
    sv_set_mem(0x1, 0, 0xfc, func_1518);
    sv_set_mem(0x1, 0, 0xfd, func_1523);
    sv_set_mem(0x1, 0, 0xff, func_1977);
    sv_set_mem(0x1, 0, 0x100, func_1297);
    sv_set_mem(0x1, 0, 0x114, func_1301);
    sv_set_mem(0x1, 0, 0x101, func_1972);
    sv_set_mem(0x1, 0, 0x10a, func_1305);
    sv_set_mem(0x1, 0, 0x10b, func_1309);
    sv_set_mem(0x1, 0, 0x10c, func_1313);
    sv_set_mem(0x1, 0, 0x10d, func_1319);
    if (!sys_7(0xd))
    {
        sv_set_mem(0x1, 0, 0x14b, func_1959);
    }
    sv_set_mem(0x1, 0, 0xa7, func_2104);
    sv_set_mem(0x1, 0, 0xa8, func_2108);
    sv_set_mem(0x1, 0, 0xa9, func_2112);
    sv_set_mem(0x1, 0, 0xaa, func_2116);
    sv_set_mem(0x1, 0, 0xab, func_2120);
    sv_set_mem(0x1, 0, 0xac, func_2124);
    sv_set_mem(0x1, 0, 0xad, func_2128);
    sv_set_mem(0x1, 0, 0xae, func_2132);
    sv_set_mem(0x1, 0, 0xaf, func_2137);
    sv_set_mem(0x1, 0, 0xb0, func_2142);
    sv_set_mem(0x1, 0, 0x104, func_1991);
    sv_set_mem(0x1, 0, 0x105, func_1996);
    sv_set_mem(0x1, 0, 0x106, func_2001);
    sv_set_mem(0x1, 0, 0x107, func_2006);
    sv_set_mem(0x1, 0, 0x10f, func_2010);
    sv_set_mem(0x1, 0, 0x128, func_2173);
    sv_set_mem(0x1, 0, 0x129, func_2180);
    sv_set_mem(0x1, 0, 0x12a, func_2186);
    sv_set_mem(0x1, 0, 0x12b, func_2173);
    sv_set_mem(0x1, 0, 0x12c, func_2180);
    sv_set_mem(0x1, 0, 0x12d, func_2186);
    sv_set_mem(0x1, 0, 0x12e, func_2173);
    sv_set_mem(0x1, 0, 0x12f, func_2180);
    sv_set_mem(0x1, 0, 0x130, func_2186);
    sv_set_mem(0x1, 0, 0x131, func_2173);
    sv_set_mem(0x1, 0, 0x132, func_2192);
    sv_set_mem(0x1, 0, 0x133, func_2193);
    sv_set_mem(0x1, 0, 0x134, func_2173);
    sv_set_mem(0x1, 0, 0x135, func_2180);
    sv_set_mem(0x1, 0, 0x136, func_2186);
    sv_set_mem(0x1, 0, 0x124, func_2213);
    sv_set_mem(0x1, 0, 0x125, func_2217);
    sv_set_mem(0x1, 0, 0x122, func_2190);
    sv_set_mem(0x1, 0, 0x137, func_2150);
    sv_set_mem(0x1, 0, 0x138, func_2153);
    sv_set_mem(0x1, 0, 0x139, func_2230);
    sv_set_mem(0x1, 0, 0x13a, func_793);
    sv_set_mem(0x1, 0, 0x13d, func_788);
    sv_set_mem(0x1, 0, 0x13b, func_2191);
    sv_set_mem(0x1, 0, 0x13c, func_2174);
    sv_set_mem(0x1, 0, 0x13e, func_2175);
    sv_set_mem(0x1, 0, 0x13f, func_2180);
    sv_set_mem(0x1, 0, 0x140, func_2186);
    sv_set_mem(0x1, 0, 0x147, func_2235);
    sv_set_mem(0x1, 0, 0x110, func_2015);
    sv_set_mem(0x1, 0, 0x111, func_2020);
    sv_set_mem(0x1, 0, 0x112, func_2024);
    sv_set_mem(0x1, 0, 0x113, func_2028);
    sv_set_mem(0x1, 0, 0x118, func_2044);
    sv_set_mem(0x1, 0, 0x119, func_2049);
    sv_set_mem(0x1, 0, 0x11a, func_2053);
    sv_set_mem(0x1, 0, 0x115, func_2032);
    sv_set_mem(0x1, 0, 0x116, func_2036);
    sv_set_mem(0x1, 0, 0x117, func_2040);
    sv_set_mem(0x1, 0, 0x11c, func_2057);
    sv_set_mem(0x1, 0, 0x11d, func_2062);
    sv_set_mem(0x1, 0, 0x11e, func_2066);
    sv_set_mem(0x1, 0, 0x142, func_2070);
    sv_set_mem(0x1, 0, 0x143, func_2075);
    sv_set_mem(0x1, 0, 0x144, func_2079);
    sv_set_mem(0x1, 0, 0x145, func_2083);
    sv_set_mem(0x1, 0, 0x146, func_2087);
    sv_set_mem(0x1, 0, 0x148, func_2091);
    sv_set_mem(0x1, 0, 0x149, func_2096);
    sv_set_mem(0x1, 0, 0x14a, func_2100);
}

void func_114()
{
    sv_set_mem(0x1, 0x1, 0, func_672);
    sv_set_mem(0x1, 0x1, 0x1, func_709);
    sv_set_mem(0x1, 0x1, 0x2, func_711);
    sv_set_mem(0x1, 0x1, 0xa, func_487);
    sv_set_mem(0x1, 0x1, 0xb, func_492);
    sv_set_mem(0x1, 0x1, 0xc, func_495);
    sv_set_mem(0x1, 0x1, 0xd, func_498);
    sv_set_mem(0x1, 0x1, 0xe, func_501);
    sv_set_mem(0x1, 0x1, 0xf, func_504);
    sv_set_mem(0x1, 0x1, 0x10, func_979);
    sv_set_mem(0x1, 0x1, 0x16, func_507);
    sv_set_mem(0x1, 0x1, 0x17, func_513);
    sv_set_mem(0x1, 0x1, 0x18, func_517);
    sv_set_mem(0x1, 0x1, 0x19, func_981);
    sv_set_mem(0x1, 0x1, 0x3, func_713);
    sv_set_mem(0x1, 0x1, 0x4, func_716);
    sv_set_mem(0x1, 0x1, 0x5, func_720);
    sv_set_mem(0x1, 0x1, 0x6, func_723);
    sv_set_mem(0x1, 0x1, 0x7, func_725);
    sv_set_mem(0x1, 0x1, 0x8, func_727);
    sv_set_mem(0x1, 0x1, 0x9, func_731);
    sv_set_mem(0x1, 0x1, 0x11, func_598);
    sv_set_mem(0x1, 0x1, 0x12, func_601);
    sv_set_mem(0x1, 0x1, 0x13, func_605);
    sv_set_mem(0x1, 0x1, 0x14, func_607);
    sv_set_mem(0x1, 0x1, 0x15, func_609);
    sv_set_mem(0x1, 0x1, 0x1b, func_399);
    sv_set_mem(0x1, 0x1, 0x1c, func_405);
    sv_set_mem(0x1, 0x1, 0x1d, func_409);
    sv_set_mem(0x1, 0x1, 0x1e, func_412);
    sv_set_mem(0x1, 0x1, 0x1f, func_366);
    sv_set_mem(0x1, 0x1, 0x20, func_369);
    sv_set_mem(0x1, 0x1, 0x21, func_371);
    sv_set_mem(0x1, 0x1, 0x22, func_375);
    sv_set_mem(0x1, 0x1, 0x23, func_350);
    sv_set_mem(0x1, 0x1, 0x24, func_354);
    sv_set_mem(0x1, 0x1, 0x59, func_416);
    sv_set_mem(0x1, 0x1, 0x5a, func_418);
    sv_set_mem(0x1, 0x1, 0x5b, func_420);
    sv_set_mem(0x1, 0x1, 0x5c, func_422);
    sv_set_mem(0x1, 0x1, 0x5d, func_425);
    sv_set_mem(0x1, 0x1, 0x5e, func_427);
    sv_set_mem(0x1, 0x1, 0x5f, func_842);
    sv_set_mem(0x1, 0x1, 0x60, func_847);
    sv_set_mem(0x1, 0x1, 0x61, func_851);
    sv_set_mem(0x1, 0x1, 0x62, func_855);
    sv_set_mem(0x1, 0x1, 0x63, func_834);
    sv_set_mem(0x1, 0x1, 0x64, func_1698);
    sv_set_mem(0x1, 0x1, 0x65, func_1702);
    sv_set_mem(0x1, 0x1, 0x66, func_1706);
    sv_set_mem(0x1, 0x1, 0x67, func_1711);
    sv_set_mem(0x1, 0x1, 0x68, func_1716);
    sv_set_mem(0x1, 0x1, 0x71, func_674);
    sv_set_mem(0x1, 0x1, 0x69, func_635);
    sv_set_mem(0x1, 0x1, 0x6a, func_637);
    sv_set_mem(0x1, 0x1, 0x6b, func_644);
    sv_set_mem(0x1, 0x1, 0x6c, func_649);
    sv_set_mem(0x1, 0x1, 0x6d, func_654);
    sv_set_mem(0x1, 0x1, 0x6e, func_659);
    sv_set_mem(0x1, 0x1, 0x6f, func_663);
    sv_set_mem(0x1, 0x1, 0x70, func_667);
    sv_set_mem(0x1, 0x1, 0x72, func_158);
    sv_set_mem(0x1, 0x1, 0x73, func_161);
    sv_set_mem(0x1, 0x1, 0x74, func_165);
    sv_set_mem(0x1, 0x1, 0x75, func_167);
    sv_set_mem(0x1, 0x1, 0x76, func_169);
    sv_set_mem(0x1, 0x1, 0x77, func_171);
    sv_set_mem(0x1, 0x1, 0x78, func_173);
    sv_set_mem(0x1, 0x1, 0x79, func_175);
    sv_set_mem(0x1, 0x1, 0x7a, func_177);
    sv_set_mem(0x1, 0x1, 0x108, func_180);
    sv_set_mem(0x1, 0x1, 0x7b, func_1022);
    sv_set_mem(0x1, 0x1, 0x7c, func_1023);
    sv_set_mem(0x1, 0x1, 0x7d, func_183);
    sv_set_mem(0x1, 0x1, 0x7e, func_521);
    sv_set_mem(0x1, 0x1, 0x7f, func_523);
    sv_set_mem(0x1, 0x1, 0x80, func_525);
    sv_set_mem(0x1, 0x1, 0x81, func_527);
    sv_set_mem(0x1, 0x1, 0x82, func_529);
    sv_set_mem(0x1, 0x1, 0x83, func_1931);
    sv_set_mem(0x1, 0x1, 0x84, func_1935);
    sv_set_mem(0x1, 0x1, 0x85, func_1939);
    sv_set_mem(0x1, 0x1, 0x86, func_1944);
    sv_set_mem(0x1, 0x1, 0x87, func_1948);
    sv_set_mem(0x1, 0x1, 0x88, func_1952);
    sv_set_mem(0x1, 0x1, 0x89, func_1956);
    sv_set_mem(0x1, 0x1, 0x25, func_263);
    sv_set_mem(0x1, 0x1, 0x26, func_336);
    sv_set_mem(0x1, 0x1, 0x27, func_272);
    sv_set_mem(0x1, 0x1, 0x28, func_275);
    sv_set_mem(0x1, 0x1, 0x29, func_278);
    sv_set_mem(0x1, 0x1, 0x2a, func_281);
    sv_set_mem(0x1, 0x1, 0x2b, func_286);
    sv_set_mem(0x1, 0x1, 0x2c, func_288);
    sv_set_mem(0x1, 0x1, 0x2d, func_290);
    sv_set_mem(0x1, 0x1, 0x31, func_295);
    sv_set_mem(0x1, 0x1, 0x32, func_298);
    sv_set_mem(0x1, 0x1, 0x33, func_301);
    sv_set_mem(0x1, 0x1, 0x2e, func_303);
    sv_set_mem(0x1, 0x1, 0x2f, func_305);
    sv_set_mem(0x1, 0x1, 0x30, func_307);
    sv_set_mem(0x1, 0x1, 0x34, func_315);
    sv_set_mem(0x1, 0x1, 0x35, func_1034);
    sv_set_mem(0x1, 0x1, 0x36, func_1039);
    sv_set_mem(0x1, 0x1, 0x37, func_1046);
    sv_set_mem(0x1, 0x1, 0x38, func_1051);
    sv_set_mem(0x1, 0x1, 0x39, func_1056);
    sv_set_mem(0x1, 0x1, 0x3a, func_1061);
    sv_set_mem(0x1, 0x1, 0x3b, func_1067);
    sv_set_mem(0x1, 0x1, 0x3c, func_1073);
    sv_set_mem(0x1, 0x1, 0x3d, func_1077);
    sv_set_mem(0x1, 0x1, 0x3e, func_1082);
    sv_set_mem(0x1, 0x1, 0x3f, func_1091);
    sv_set_mem(0x1, 0x1, 0x40, func_1101);
    sv_set_mem(0x1, 0x1, 0x41, func_1112);
    sv_set_mem(0x1, 0x1, 0x42, func_1121);
    sv_set_mem(0x1, 0x1, 0x43, func_1125);
    sv_set_mem(0x1, 0x1, 0x44, func_1130);
    sv_set_mem(0x1, 0x1, 0x45, func_784);
    sv_set_mem(0x1, 0x1, 0x46, func_789);
    sv_set_mem(0x1, 0x1, 0x47, func_798);
    sv_set_mem(0x1, 0x1, 0x48, func_813);
    sv_set_mem(0x1, 0x1, 0x49, func_901);
    sv_set_mem(0x1, 0x1, 0x4a, func_910);
    sv_set_mem(0x1, 0x1, 0x4b, func_915);
    sv_set_mem(0x1, 0x1, 0x4c, func_815);
    sv_set_mem(0x1, 0x1, 0x4d, func_921);
    sv_set_mem(0x1, 0x1, 0x4e, func_925);
    sv_set_mem(0x1, 0x1, 0x4f, func_929);
    sv_set_mem(0x1, 0x1, 0x50, func_933);
    sv_set_mem(0x1, 0x1, 0x51, func_937);
    sv_set_mem(0x1, 0x1, 0x52, func_974);
    sv_set_mem(0x1, 0x1, 0x53, func_970);
    sv_set_mem(0x1, 0x1, 0x54, func_941);
    sv_set_mem(0x1, 0x1, 0x55, func_945);
    sv_set_mem(0x1, 0x1, 0x56, func_949);
    sv_set_mem(0x1, 0x1, 0x57, func_953);
    sv_set_mem(0x1, 0x1, 0x58, func_957);
    sv_set_mem(0x1, 0x1, 0xb3, func_1145);
    sv_set_mem(0x1, 0x1, 0xb4, func_1152);
    sv_set_mem(0x1, 0x1, 0xb5, func_1157);
    sv_set_mem(0x1, 0x1, 0xb6, func_1161);
    sv_set_mem(0x1, 0x1, 0xb7, func_1167);
    sv_set_mem(0x1, 0x1, 0x8a, func_1173);
    sv_set_mem(0x1, 0x1, 0x8b, func_1194);
    sv_set_mem(0x1, 0x1, 0x8c, func_1182);
    sv_set_mem(0x1, 0x1, 0x8d, func_1189);
    sv_set_mem(0x1, 0x1, 0x8e, func_1208);
    sv_set_mem(0x1, 0x1, 0x8f, func_1199);
    sv_set_mem(0x1, 0x1, 0x90, func_1204);
    sv_set_mem(0x1, 0x1, 0x91, func_1213);
    sv_set_mem(0x1, 0x1, 0x92, func_1729);
    sv_set_mem(0x1, 0x1, 0x93, func_1735);
    sv_set_mem(0x1, 0x1, 0x94, func_1741);
    sv_set_mem(0x1, 0x1, 0x96, func_1747);
    sv_set_mem(0x1, 0x1, 0x95, func_1752);
    sv_set_mem(0x1, 0x1, 0x97, func_1758);
    sv_set_mem(0x1, 0x1, 0x98, func_1327);
    sv_set_mem(0x1, 0x1, 0x99, func_1331);
    sv_set_mem(0x1, 0x1, 0x9a, func_1335);
    sv_set_mem(0x1, 0x1, 0x9b, func_1339);
    sv_set_mem(0x1, 0x1, 0x9c, func_1343);
    sv_set_mem(0x1, 0x1, 0x9d, func_1347);
    sv_set_mem(0x1, 0x1, 0x9e, func_1351);
    sv_set_mem(0x1, 0x1, 0x9f, func_1361);
    sv_set_mem(0x1, 0x1, 0xa0, func_1366);
    sv_set_mem(0x1, 0x1, 0xa1, func_1357);
    sv_set_mem(0x1, 0x1, 0xa2, func_1370);
    sv_set_mem(0x1, 0x1, 0xa3, func_569);
    sv_set_mem(0x1, 0x1, 0xa4, func_573);
    sv_set_mem(0x1, 0x1, 0xa5, func_578);
    sv_set_mem(0x1, 0x1, 0xa6, func_1217);
    sv_set_mem(0x1, 0x1, 0xc5, func_823);
    sv_set_mem(0x1, 0x1, 0xc6, func_829);
    sv_set_mem(0x1, 0x1, 0xd0, func_1221);
    sv_set_mem(0x1, 0x1, 0xd1, func_1225);
    sv_set_mem(0x1, 0x1, 0xd2, func_1229);
    sv_set_mem(0x1, 0x1, 0xd3, func_1252);
    sv_set_mem(0x1, 0x1, 0xd4, func_1256);
    sv_set_mem(0x1, 0x1, 0xd5, func_1260);
    sv_set_mem(0x1, 0x1, 0xd6, func_1265);
    sv_set_mem(0x1, 0x1, 0xd7, func_1269);
    sv_set_mem(0x1, 0x1, 0xd8, func_1273);
    sv_set_mem(0x1, 0x1, 0xd9, func_1277);
    sv_set_mem(0x1, 0x1, 0xda, func_1012);
    sv_set_mem(0x1, 0x1, 0xdb, func_838);
    sv_set_mem(0x1, 0x1, 0xdd, func_1286);
    sv_set_mem(0x1, 0x1, 0xde, func_1290);
    sv_set_mem(0x1, 0x1, 0xb1, func_213);
    sv_set_mem(0x1, 0x1, 0xb2, func_228);
    sv_set_mem(0x1, 0x1, 0x14c, func_216);
    sv_set_mem(0x1, 0x1, 0x14f, func_2158);
    sv_set_mem(0x1, 0x1, 0xb8, func_1584);
    sv_set_mem(0x1, 0x1, 0xb9, func_1595);
    sv_set_mem(0x1, 0x1, 0xba, func_1606);
    sv_set_mem(0x1, 0x1, 0xbb, func_1617);
    sv_set_mem(0x1, 0x1, 0xbc, func_1628);
    sv_set_mem(0x1, 0x1, 0xe9, func_1639);
    sv_set_mem(0x1, 0x1, 0xea, func_1644);
    sv_set_mem(0x1, 0x1, 0xeb, func_1649);
    sv_set_mem(0x1, 0x1, 0xbd, func_1654);
    sv_set_mem(0x1, 0x1, 0xbe, func_1660);
    sv_set_mem(0x1, 0x1, 0x109, func_1667);
    sv_set_mem(0x1, 0x1, 0xdf, func_1868);
    sv_set_mem(0x1, 0x1, 0xe3, func_1872);
    sv_set_mem(0x1, 0x1, 0xe2, func_1876);
    sv_set_mem(0x1, 0x1, 0xe5, func_1880);
    sv_set_mem(0x1, 0x1, 0xe4, func_1884);
    sv_set_mem(0x1, 0x1, 0xe0, func_1888);
    sv_set_mem(0x1, 0x1, 0xc7, func_1810);
    sv_set_mem(0x1, 0x1, 0xc8, func_1802);
    sv_set_mem(0x1, 0x1, 0xc9, func_1817);
    sv_set_mem(0x1, 0x1, 0xca, func_1825);
    sv_set_mem(0x1, 0x1, 0xcb, func_1828);
    sv_set_mem(0x1, 0x1, 0x14d, func_687);
    sv_set_mem(0x1, 0x1, 0x14e, func_693);
    sv_set_mem(0x1, 0x1, 0xe6, func_1899);
    sv_set_mem(0x1, 0x1, 0xe7, func_1892);
    sv_set_mem(0x1, 0x1, 0xe8, func_1896);
    sv_set_mem(0x1, 0x1, 0xec, func_1902);
    sv_set_mem(0x1, 0x1, 0xed, func_1909);
    sv_set_mem(0x1, 0x1, 0xef, func_1917);
    sv_set_mem(0x1, 0x1, 0xf0, func_1921);
    sv_set_mem(0x1, 0x1, 0xee, func_1913);
    sv_set_mem(0x1, 0x1, 0xf1, func_125);
    sv_set_mem(0x1, 0x1, 0xf2, func_129);
    sv_set_mem(0x1, 0x1, 0xf3, func_134);
    sv_set_mem(0x1, 0x1, 0xf4, func_139);
    sv_set_mem(0x1, 0x1, 0xf5, func_144);
    sv_set_mem(0x1, 0x1, 0xf7, func_1969);
    sv_set_mem(0x1, 0x1, 0xf8, func_1234);
    sv_set_mem(0x1, 0x1, 0x10e, func_1238);
    sv_set_mem(0x1, 0x1, 0xf9, func_1294);
    sv_set_mem(0x1, 0x1, 0xfe, func_1508);
    sv_set_mem(0x1, 0x1, 0xfb, func_1514);
    sv_set_mem(0x1, 0x1, 0xfc, func_1519);
    sv_set_mem(0x1, 0x1, 0xfd, func_1524);
    sv_set_mem(0x1, 0x1, 0xff, func_1979);
    sv_set_mem(0x1, 0x1, 0x100, func_1298);
    sv_set_mem(0x1, 0x1, 0x114, func_1302);
    sv_set_mem(0x1, 0x1, 0x101, func_1973);
    sv_set_mem(0x1, 0x1, 0x10a, func_1306);
    sv_set_mem(0x1, 0x1, 0x10b, func_1310);
    sv_set_mem(0x1, 0x1, 0x10c, func_1314);
    sv_set_mem(0x1, 0x1, 0x10d, func_1320);
    if (!sys_7(0xd))
    {
        sv_set_mem(0x1, 0x1, 0x14b, func_1960);
    }
    sv_set_mem(0x1, 0x1, 0xa7, func_2105);
    sv_set_mem(0x1, 0x1, 0xa8, func_2109);
    sv_set_mem(0x1, 0x1, 0xa9, func_2113);
    sv_set_mem(0x1, 0x1, 0xaa, func_2117);
    sv_set_mem(0x1, 0x1, 0xab, func_2121);
    sv_set_mem(0x1, 0x1, 0xac, func_2125);
    sv_set_mem(0x1, 0x1, 0xad, func_2129);
    sv_set_mem(0x1, 0x1, 0xae, func_2133);
    sv_set_mem(0x1, 0x1, 0xaf, func_2138);
    sv_set_mem(0x1, 0x1, 0xb0, func_2143);
    sv_set_mem(0x1, 0x1, 0x104, func_1992);
    sv_set_mem(0x1, 0x1, 0x105, func_1997);
    sv_set_mem(0x1, 0x1, 0x106, func_2002);
    sv_set_mem(0x1, 0x1, 0x107, func_2007);
    sv_set_mem(0x1, 0x1, 0x10f, func_2011);
    sv_set_mem(0x1, 0x1, 0x128, func_2176);
    sv_set_mem(0x1, 0x1, 0x129, func_2181);
    sv_set_mem(0x1, 0x1, 0x12a, func_2187);
    sv_set_mem(0x1, 0x1, 0x12b, func_2176);
    sv_set_mem(0x1, 0x1, 0x12c, func_2181);
    sv_set_mem(0x1, 0x1, 0x12d, func_2187);
    sv_set_mem(0x1, 0x1, 0x12e, func_2176);
    sv_set_mem(0x1, 0x1, 0x12f, func_2181);
    sv_set_mem(0x1, 0x1, 0x130, func_2187);
    sv_set_mem(0x1, 0x1, 0x131, func_2176);
    sv_set_mem(0x1, 0x1, 0x132, func_2181);
    sv_set_mem(0x1, 0x1, 0x133, func_2187);
    sv_set_mem(0x1, 0x1, 0x134, func_2176);
    sv_set_mem(0x1, 0x1, 0x135, func_2181);
    sv_set_mem(0x1, 0x1, 0x136, func_2187);
    sv_set_mem(0x1, 0x1, 0x124, func_2214);
    sv_set_mem(0x1, 0x1, 0x125, func_2218);
    sv_set_mem(0x1, 0x1, 0x137, func_2151);
    sv_set_mem(0x1, 0x1, 0x138, func_2154);
    sv_set_mem(0x1, 0x1, 0x139, func_2231);
    sv_set_mem(0x1, 0x1, 0x13a, func_798);
    sv_set_mem(0x1, 0x1, 0x13d, func_789);
    sv_set_mem(0x1, 0x1, 0x13b, func_2181);
    sv_set_mem(0x1, 0x1, 0x13c, func_2176);
    sv_set_mem(0x1, 0x1, 0x13e, func_2177);
    sv_set_mem(0x1, 0x1, 0x13f, func_2182);
    sv_set_mem(0x1, 0x1, 0x140, func_2187);
    sv_set_mem(0x1, 0x1, 0x147, func_2236);
    sv_set_mem(0x1, 0x1, 0x110, func_2016);
    sv_set_mem(0x1, 0x1, 0x111, func_2021);
    sv_set_mem(0x1, 0x1, 0x112, func_2025);
    sv_set_mem(0x1, 0x1, 0x113, func_2029);
    sv_set_mem(0x1, 0x1, 0x118, func_2045);
    sv_set_mem(0x1, 0x1, 0x119, func_2050);
    sv_set_mem(0x1, 0x1, 0x11a, func_2054);
    sv_set_mem(0x1, 0x1, 0x115, func_2033);
    sv_set_mem(0x1, 0x1, 0x116, func_2037);
    sv_set_mem(0x1, 0x1, 0x117, func_2041);
    sv_set_mem(0x1, 0x1, 0x11c, func_2058);
    sv_set_mem(0x1, 0x1, 0x11d, func_2063);
    sv_set_mem(0x1, 0x1, 0x11e, func_2067);
    sv_set_mem(0x1, 0x1, 0x142, func_2071);
    sv_set_mem(0x1, 0x1, 0x143, func_2076);
    sv_set_mem(0x1, 0x1, 0x144, func_2080);
    sv_set_mem(0x1, 0x1, 0x145, func_2084);
    sv_set_mem(0x1, 0x1, 0x146, func_2088);
    sv_set_mem(0x1, 0x1, 0x148, func_2092);
    sv_set_mem(0x1, 0x1, 0x149, func_2097);
    sv_set_mem(0x1, 0x1, 0x14a, func_2101);
}

void func_115()
{
    sv_set_mem(0x1, 0x2, 0, func_679);
    sv_set_mem(0x1, 0x2, 0x1, func_733);
    sv_set_mem(0x1, 0x2, 0x2, func_734);
    sv_set_mem(0x1, 0x2, 0xa, func_531);
    sv_set_mem(0x1, 0x2, 0xb, func_532);
    sv_set_mem(0x1, 0x2, 0xc, func_533);
    sv_set_mem(0x1, 0x2, 0xd, func_534);
    sv_set_mem(0x1, 0x2, 0xe, func_535);
    sv_set_mem(0x1, 0x2, 0xf, func_536);
    sv_set_mem(0x1, 0x2, 0x10, func_988);
    sv_set_mem(0x1, 0x2, 0x16, func_537);
    sv_set_mem(0x1, 0x2, 0x17, func_538);
    sv_set_mem(0x1, 0x2, 0x18, func_539);
    sv_set_mem(0x1, 0x2, 0x19, func_989);
    sv_set_mem(0x1, 0x2, 0x3, func_735);
    sv_set_mem(0x1, 0x2, 0x4, func_736);
    sv_set_mem(0x1, 0x2, 0x5, func_737);
    sv_set_mem(0x1, 0x2, 0x6, func_738);
    sv_set_mem(0x1, 0x2, 0x7, func_739);
    sv_set_mem(0x1, 0x2, 0x8, func_740);
    sv_set_mem(0x1, 0x2, 0x9, func_741);
    sv_set_mem(0x1, 0x2, 0x11, func_611);
    sv_set_mem(0x1, 0x2, 0x12, func_612);
    sv_set_mem(0x1, 0x2, 0x13, func_613);
    sv_set_mem(0x1, 0x2, 0x14, func_614);
    sv_set_mem(0x1, 0x2, 0x15, func_615);
    sv_set_mem(0x1, 0x2, 0x1b, func_429);
    sv_set_mem(0x1, 0x2, 0x1c, func_430);
    sv_set_mem(0x1, 0x2, 0x1d, func_431);
    sv_set_mem(0x1, 0x2, 0x1e, func_432);
    sv_set_mem(0x1, 0x2, 0x1f, func_380);
    sv_set_mem(0x1, 0x2, 0x20, func_381);
    sv_set_mem(0x1, 0x2, 0x21, func_382);
    sv_set_mem(0x1, 0x2, 0x22, func_384);
    sv_set_mem(0x1, 0x2, 0x23, func_352);
    sv_set_mem(0x1, 0x2, 0x24, func_356);
    sv_set_mem(0x1, 0x2, 0x59, func_433);
    sv_set_mem(0x1, 0x2, 0x5a, func_434);
    sv_set_mem(0x1, 0x2, 0x5b, func_435);
    sv_set_mem(0x1, 0x2, 0x5c, func_436);
    sv_set_mem(0x1, 0x2, 0x5d, func_437);
    sv_set_mem(0x1, 0x2, 0x5e, func_438);
    sv_set_mem(0x1, 0x2, 0x5f, func_844);
    sv_set_mem(0x1, 0x2, 0x60, func_849);
    sv_set_mem(0x1, 0x2, 0x61, func_853);
    sv_set_mem(0x1, 0x2, 0x62, func_857);
    sv_set_mem(0x1, 0x2, 0x63, func_836);
    sv_set_mem(0x1, 0x2, 0x64, func_1700);
    sv_set_mem(0x1, 0x2, 0x65, func_1704);
    sv_set_mem(0x1, 0x2, 0x66, func_1709);
    sv_set_mem(0x1, 0x2, 0x67, func_1714);
    sv_set_mem(0x1, 0x2, 0x68, func_1718);
    sv_set_mem(0x1, 0x2, 0x71, func_680);
    sv_set_mem(0x1, 0x2, 0x69, func_639);
    sv_set_mem(0x1, 0x2, 0x6a, func_640);
    sv_set_mem(0x1, 0x2, 0x6b, func_646);
    sv_set_mem(0x1, 0x2, 0x6c, func_652);
    sv_set_mem(0x1, 0x2, 0x6d, func_657);
    sv_set_mem(0x1, 0x2, 0x6e, func_661);
    sv_set_mem(0x1, 0x2, 0x6f, func_665);
    sv_set_mem(0x1, 0x2, 0x70, func_669);
    sv_set_mem(0x1, 0x2, 0x72, func_185);
    sv_set_mem(0x1, 0x2, 0x73, func_186);
    sv_set_mem(0x1, 0x2, 0x74, func_187);
    sv_set_mem(0x1, 0x2, 0x75, func_188);
    sv_set_mem(0x1, 0x2, 0x76, func_189);
    sv_set_mem(0x1, 0x2, 0x77, func_190);
    sv_set_mem(0x1, 0x2, 0x78, func_191);
    sv_set_mem(0x1, 0x2, 0x79, func_192);
    sv_set_mem(0x1, 0x2, 0x7a, func_193);
    sv_set_mem(0x1, 0x2, 0x108, func_194);
    sv_set_mem(0x1, 0x2, 0x7b, func_1026);
    sv_set_mem(0x1, 0x2, 0x7c, func_1026);
    sv_set_mem(0x1, 0x2, 0x7d, func_195);
    sv_set_mem(0x1, 0x2, 0x7e, func_541);
    sv_set_mem(0x1, 0x2, 0x7f, func_542);
    sv_set_mem(0x1, 0x2, 0x80, func_543);
    sv_set_mem(0x1, 0x2, 0x81, func_544);
    sv_set_mem(0x1, 0x2, 0x82, func_545);
    sv_set_mem(0x1, 0x2, 0x83, func_1933);
    sv_set_mem(0x1, 0x2, 0x84, func_1937);
    sv_set_mem(0x1, 0x2, 0x85, func_1942);
    sv_set_mem(0x1, 0x2, 0x86, func_1946);
    sv_set_mem(0x1, 0x2, 0x87, func_1950);
    sv_set_mem(0x1, 0x2, 0x88, func_1954);
    sv_set_mem(0x1, 0x2, 0x89, func_1958);
    sv_set_mem(0x1, 0x2, 0x25, func_320);
    sv_set_mem(0x1, 0x2, 0x26, func_339);
    sv_set_mem(0x1, 0x2, 0x27, func_321);
    sv_set_mem(0x1, 0x2, 0x28, func_322);
    sv_set_mem(0x1, 0x2, 0x29, func_323);
    sv_set_mem(0x1, 0x2, 0x2a, func_324);
    sv_set_mem(0x1, 0x2, 0x2b, func_325);
    sv_set_mem(0x1, 0x2, 0x2c, func_326);
    sv_set_mem(0x1, 0x2, 0x2d, func_327);
    sv_set_mem(0x1, 0x2, 0x31, func_328);
    sv_set_mem(0x1, 0x2, 0x32, func_329);
    sv_set_mem(0x1, 0x2, 0x33, func_330);
    sv_set_mem(0x1, 0x2, 0x2e, func_331);
    sv_set_mem(0x1, 0x2, 0x2f, func_332);
    sv_set_mem(0x1, 0x2, 0x30, func_333);
    sv_set_mem(0x1, 0x2, 0x34, func_334);
    sv_set_mem(0x1, 0x2, 0x35, func_1036);
    sv_set_mem(0x1, 0x2, 0x36, func_1043);
    sv_set_mem(0x1, 0x2, 0x37, func_1049);
    sv_set_mem(0x1, 0x2, 0x38, func_1053);
    sv_set_mem(0x1, 0x2, 0x39, func_1058);
    sv_set_mem(0x1, 0x2, 0x3a, func_1065);
    sv_set_mem(0x1, 0x2, 0x3b, func_1070);
    sv_set_mem(0x1, 0x2, 0x3c, func_1075);
    sv_set_mem(0x1, 0x2, 0x3d, func_1079);
    sv_set_mem(0x1, 0x2, 0x3e, func_1086);
    sv_set_mem(0x1, 0x2, 0x3f, func_1098);
    sv_set_mem(0x1, 0x2, 0x40, func_1109);
    sv_set_mem(0x1, 0x2, 0x41, func_1118);
    sv_set_mem(0x1, 0x2, 0x42, func_1123);
    sv_set_mem(0x1, 0x2, 0x43, func_1127);
    sv_set_mem(0x1, 0x2, 0x44, func_1134);
    sv_set_mem(0x1, 0x2, 0x45, func_787);
    sv_set_mem(0x1, 0x2, 0x46, func_792);
    sv_set_mem(0x1, 0x2, 0x47, func_818);
    sv_set_mem(0x1, 0x2, 0x48, func_819);
    sv_set_mem(0x1, 0x2, 0x49, func_903);
    sv_set_mem(0x1, 0x2, 0x4a, func_912);
    sv_set_mem(0x1, 0x2, 0x4b, func_917);
    sv_set_mem(0x1, 0x2, 0x4c, func_821);
    sv_set_mem(0x1, 0x2, 0x4d, func_923);
    sv_set_mem(0x1, 0x2, 0x4e, func_927);
    sv_set_mem(0x1, 0x2, 0x4f, func_931);
    sv_set_mem(0x1, 0x2, 0x50, func_935);
    sv_set_mem(0x1, 0x2, 0x51, func_939);
    sv_set_mem(0x1, 0x2, 0x52, func_976);
    sv_set_mem(0x1, 0x2, 0x53, func_972);
    sv_set_mem(0x1, 0x2, 0x54, func_943);
    sv_set_mem(0x1, 0x2, 0x55, func_947);
    sv_set_mem(0x1, 0x2, 0x56, func_951);
    sv_set_mem(0x1, 0x2, 0x57, func_955);
    sv_set_mem(0x1, 0x2, 0x58, func_959);
    sv_set_mem(0x1, 0x2, 0xb3, func_1147);
    sv_set_mem(0x1, 0x2, 0xb4, func_1154);
    sv_set_mem(0x1, 0x2, 0xb5, func_1159);
    sv_set_mem(0x1, 0x2, 0xb6, func_1163);
    sv_set_mem(0x1, 0x2, 0xb7, func_1169);
    sv_set_mem(0x1, 0x2, 0x8a, func_1175);
    sv_set_mem(0x1, 0x2, 0x8b, func_1196);
    sv_set_mem(0x1, 0x2, 0x8c, func_1187);
    sv_set_mem(0x1, 0x2, 0x8d, func_1192);
    sv_set_mem(0x1, 0x2, 0x8e, func_1210);
    sv_set_mem(0x1, 0x2, 0x8f, func_1201);
    sv_set_mem(0x1, 0x2, 0x90, func_1206);
    sv_set_mem(0x1, 0x2, 0x91, func_1215);
    sv_set_mem(0x1, 0x2, 0x92, func_1732);
    sv_set_mem(0x1, 0x2, 0x93, func_1737);
    sv_set_mem(0x1, 0x2, 0x94, func_1744);
    sv_set_mem(0x1, 0x2, 0x96, func_1750);
    sv_set_mem(0x1, 0x2, 0x95, func_1755);
    sv_set_mem(0x1, 0x2, 0x97, func_1760);
    sv_set_mem(0x1, 0x2, 0x98, func_1329);
    sv_set_mem(0x1, 0x2, 0x99, func_1333);
    sv_set_mem(0x1, 0x2, 0x9a, func_1337);
    sv_set_mem(0x1, 0x2, 0x9b, func_1341);
    sv_set_mem(0x1, 0x2, 0x9c, func_1345);
    sv_set_mem(0x1, 0x2, 0x9d, func_1349);
    sv_set_mem(0x1, 0x2, 0x9e, func_1353);
    sv_set_mem(0x1, 0x2, 0x9f, func_1364);
    sv_set_mem(0x1, 0x2, 0xa0, func_1368);
    sv_set_mem(0x1, 0x2, 0xa1, func_1359);
    sv_set_mem(0x1, 0x2, 0xa2, func_1372);
    sv_set_mem(0x1, 0x2, 0xa3, func_571);
    sv_set_mem(0x1, 0x2, 0xa4, func_576);
    sv_set_mem(0x1, 0x2, 0xa5, func_580);
    sv_set_mem(0x1, 0x2, 0xa6, func_1219);
    sv_set_mem(0x1, 0x2, 0xc5, func_827);
    sv_set_mem(0x1, 0x2, 0xc6, func_832);
    sv_set_mem(0x1, 0x2, 0xd0, func_1223);
    sv_set_mem(0x1, 0x2, 0xd1, func_1227);
    sv_set_mem(0x1, 0x2, 0xd2, func_1232);
    sv_set_mem(0x1, 0x2, 0xd3, func_1254);
    sv_set_mem(0x1, 0x2, 0xd4, func_1258);
    sv_set_mem(0x1, 0x2, 0xd5, func_1263);
    sv_set_mem(0x1, 0x2, 0xd6, func_1267);
    sv_set_mem(0x1, 0x2, 0xd7, func_1271);
    sv_set_mem(0x1, 0x2, 0xd8, func_1275);
    sv_set_mem(0x1, 0x2, 0xd9, func_1280);
    sv_set_mem(0x1, 0x2, 0xdb, func_840);
    sv_set_mem(0x1, 0x2, 0xdd, func_1288);
    sv_set_mem(0x1, 0x2, 0xde, func_1292);
    sv_set_mem(0x1, 0x2, 0xb1, func_218);
    sv_set_mem(0x1, 0x2, 0xb2, func_233);
    sv_set_mem(0x1, 0x2, 0x14c, func_219);
    sv_set_mem(0x1, 0x2, 0x14f, func_2160);
    sv_set_mem(0x1, 0x2, 0xb8, func_1586);
    sv_set_mem(0x1, 0x2, 0xb9, func_1597);
    sv_set_mem(0x1, 0x2, 0xba, func_1608);
    sv_set_mem(0x1, 0x2, 0xbb, func_1619);
    sv_set_mem(0x1, 0x2, 0xbc, func_1630);
    sv_set_mem(0x1, 0x2, 0xe9, func_1642);
    sv_set_mem(0x1, 0x2, 0xea, func_1647);
    sv_set_mem(0x1, 0x2, 0xeb, func_1652);
    sv_set_mem(0x1, 0x2, 0xbd, func_1656);
    sv_set_mem(0x1, 0x2, 0xbe, func_1662);
    sv_set_mem(0x1, 0x2, 0x109, func_1669);
    sv_set_mem(0x1, 0x2, 0xdf, func_1870);
    sv_set_mem(0x1, 0x2, 0xe3, func_1874);
    sv_set_mem(0x1, 0x2, 0xe2, func_1878);
    sv_set_mem(0x1, 0x2, 0xe5, func_1882);
    sv_set_mem(0x1, 0x2, 0xe4, func_1886);
    sv_set_mem(0x1, 0x2, 0xe0, func_1890);
    sv_set_mem(0x1, 0x2, 0xc7, func_1812);
    sv_set_mem(0x1, 0x2, 0xc8, func_1804);
    sv_set_mem(0x1, 0x2, 0xc9, func_1820);
    sv_set_mem(0x1, 0x2, 0xca, func_1826);
    sv_set_mem(0x1, 0x2, 0xcb, func_1830);
    sv_set_mem(0x1, 0x2, 0x14d, func_691);
    sv_set_mem(0x1, 0x2, 0x14e, func_691);
    sv_set_mem(0x1, 0x2, 0xec, func_1904);
    sv_set_mem(0x1, 0x2, 0xed, func_1911);
    sv_set_mem(0x1, 0x2, 0xef, func_1919);
    sv_set_mem(0x1, 0x2, 0xf0, func_1923);
    sv_set_mem(0x1, 0x2, 0xee, func_1915);
    sv_set_mem(0x1, 0x2, 0xf1, func_127);
    sv_set_mem(0x1, 0x2, 0xf2, func_131);
    sv_set_mem(0x1, 0x2, 0xf3, func_137);
    sv_set_mem(0x1, 0x2, 0xf4, func_141);
    sv_set_mem(0x1, 0x2, 0xf5, func_146);
    sv_set_mem(0x1, 0x2, 0xf7, func_1971);
    sv_set_mem(0x1, 0x2, 0xf8, func_1236);
    sv_set_mem(0x1, 0x2, 0x10e, func_1240);
    sv_set_mem(0x1, 0x2, 0xf9, func_1296);
    sv_set_mem(0x1, 0x2, 0xfe, func_1512);
    sv_set_mem(0x1, 0x2, 0xfb, func_1517);
    sv_set_mem(0x1, 0x2, 0xfc, func_1522);
    sv_set_mem(0x1, 0x2, 0xfd, func_1526);
    sv_set_mem(0x1, 0x2, 0xff, func_1981);
    sv_set_mem(0x1, 0x2, 0x100, func_1300);
    sv_set_mem(0x1, 0x2, 0x114, func_1304);
    sv_set_mem(0x1, 0x2, 0x101, func_1976);
    sv_set_mem(0x1, 0x2, 0x10a, func_1308);
    sv_set_mem(0x1, 0x2, 0x10b, func_1312);
    sv_set_mem(0x1, 0x2, 0x10c, func_1316);
    sv_set_mem(0x1, 0x2, 0x10d, func_1323);
    if (!sys_7(0xd))
    {
        sv_set_mem(0x1, 0x2, 0x14b, func_1962);
    }
    sv_set_mem(0x1, 0x2, 0xa7, func_2107);
    sv_set_mem(0x1, 0x2, 0xa8, func_2111);
    sv_set_mem(0x1, 0x2, 0xa9, func_2115);
    sv_set_mem(0x1, 0x2, 0xaa, func_2119);
    sv_set_mem(0x1, 0x2, 0xab, func_2123);
    sv_set_mem(0x1, 0x2, 0xac, func_2127);
    sv_set_mem(0x1, 0x2, 0xad, func_2131);
    sv_set_mem(0x1, 0x2, 0xae, func_2135);
    sv_set_mem(0x1, 0x2, 0xaf, func_2140);
    sv_set_mem(0x1, 0x2, 0xb0, func_2145);
    sv_set_mem(0x1, 0x2, 0x104, func_1995);
    sv_set_mem(0x1, 0x2, 0x105, func_2000);
    sv_set_mem(0x1, 0x2, 0x106, func_2004);
    sv_set_mem(0x1, 0x2, 0x107, func_2009);
    sv_set_mem(0x1, 0x2, 0x10f, func_2013);
    sv_set_mem(0x1, 0x2, 0x128, func_2179);
    sv_set_mem(0x1, 0x2, 0x129, func_2184);
    sv_set_mem(0x1, 0x2, 0x12a, func_2189);
    sv_set_mem(0x1, 0x2, 0x12b, func_2179);
    sv_set_mem(0x1, 0x2, 0x12c, func_2184);
    sv_set_mem(0x1, 0x2, 0x12d, func_2189);
    sv_set_mem(0x1, 0x2, 0x12e, func_2179);
    sv_set_mem(0x1, 0x2, 0x12f, func_2184);
    sv_set_mem(0x1, 0x2, 0x130, func_2189);
    sv_set_mem(0x1, 0x2, 0x131, func_2179);
    sv_set_mem(0x1, 0x2, 0x132, func_2184);
    sv_set_mem(0x1, 0x2, 0x133, func_2189);
    sv_set_mem(0x1, 0x2, 0x134, func_2179);
    sv_set_mem(0x1, 0x2, 0x135, func_2184);
    sv_set_mem(0x1, 0x2, 0x136, func_2189);
    sv_set_mem(0x1, 0x2, 0x124, func_2216);
    sv_set_mem(0x1, 0x2, 0x125, func_2220);
    sv_set_mem(0x1, 0x2, 0x137, func_2152);
    sv_set_mem(0x1, 0x2, 0x138, func_2156);
    sv_set_mem(0x1, 0x2, 0x139, func_2233);
    sv_set_mem(0x1, 0x2, 0x13a, func_818);
    sv_set_mem(0x1, 0x2, 0x13d, func_792);
    sv_set_mem(0x1, 0x2, 0x13b, func_2184);
    sv_set_mem(0x1, 0x2, 0x13c, func_2179);
    sv_set_mem(0x1, 0x2, 0x13e, func_2179);
    sv_set_mem(0x1, 0x2, 0x13f, func_2185);
    sv_set_mem(0x1, 0x2, 0x140, func_2189);
    sv_set_mem(0x1, 0x2, 0x147, func_2238);
    sv_set_mem(0x1, 0x2, 0x110, func_2018);
    sv_set_mem(0x1, 0x2, 0x111, func_2023);
    sv_set_mem(0x1, 0x2, 0x112, func_2027);
    sv_set_mem(0x1, 0x2, 0x113, func_2031);
    sv_set_mem(0x1, 0x2, 0x118, func_2047);
    sv_set_mem(0x1, 0x2, 0x119, func_2052);
    sv_set_mem(0x1, 0x2, 0x11a, func_2056);
    sv_set_mem(0x1, 0x2, 0x115, func_2035);
    sv_set_mem(0x1, 0x2, 0x116, func_2039);
    sv_set_mem(0x1, 0x2, 0x117, func_2043);
    sv_set_mem(0x1, 0x2, 0x11c, func_2060);
    sv_set_mem(0x1, 0x2, 0x11d, func_2065);
    sv_set_mem(0x1, 0x2, 0x11e, func_2069);
    sv_set_mem(0x1, 0x2, 0x142, func_2073);
    sv_set_mem(0x1, 0x2, 0x143, func_2078);
    sv_set_mem(0x1, 0x2, 0x144, func_2082);
    sv_set_mem(0x1, 0x2, 0x145, func_2086);
    sv_set_mem(0x1, 0x2, 0x146, func_2090);
    sv_set_mem(0x1, 0x2, 0x148, func_2094);
    sv_set_mem(0x1, 0x2, 0x149, func_2099);
    sv_set_mem(0x1, 0x2, 0x14a, func_2103);
}

void func_116()
{
    sv_set_mem(0x1, 0x3, 0xd, func_585);
    sv_set_mem(0x1, 0x3, 0x1f, func_385);
    sv_set_mem(0x1, 0x3, 0x20, func_385);
    sv_set_mem(0x1, 0x3, 0x21, func_385);
    sv_set_mem(0x1, 0x3, 0x22, func_385);
    sv_set_mem(0x1, 0x3, 0x1b, func_447);
    sv_set_mem(0x1, 0x3, 0x1c, func_439);
    sv_set_mem(0x1, 0x3, 0x1e, func_459);
    sv_set_mem(0x1, 0x3, 0x59, func_468);
    sv_set_mem(0x1, 0x3, 0x6c, func_1721);
    sv_set_mem(0x1, 0x3, 0x6d, func_1721);
    sv_set_mem(0x1, 0x3, 0x6e, func_1721);
    sv_set_mem(0x1, 0x3, 0x6f, func_1721);
    sv_set_mem(0x1, 0x3, 0x70, func_1721);
    sv_set_mem(0x1, 0x3, 0x2b, func_344);
    sv_set_mem(0x1, 0x3, 0x2c, func_344);
    sv_set_mem(0x1, 0x3, 0x2d, func_344);
    sv_set_mem(0x1, 0x3, 0x31, func_344);
    sv_set_mem(0x1, 0x3, 0x32, func_344);
    sv_set_mem(0x1, 0x3, 0x33, func_344);
    sv_set_mem(0x1, 0x3, 0x2e, func_344);
    sv_set_mem(0x1, 0x3, 0x2f, func_344);
    sv_set_mem(0x1, 0x3, 0x30, func_344);
    sv_set_mem(0x1, 0x3, 0x72, func_203);
    sv_set_mem(0x1, 0x3, 0x73, func_196);
    sv_set_mem(0x1, 0x3, 0x74, func_196);
    sv_set_mem(0x1, 0x3, 0x75, func_196);
    sv_set_mem(0x1, 0x3, 0x76, func_196);
    sv_set_mem(0x1, 0x3, 0x77, func_196);
    sv_set_mem(0x1, 0x3, 0x78, func_196);
    sv_set_mem(0x1, 0x3, 0x79, func_196);
    sv_set_mem(0x1, 0x3, 0x7a, func_196);
    sv_set_mem(0x1, 0x3, 0x108, func_207);
    sv_set_mem(0x1, 0x3, 0x7b, func_1027);
    sv_set_mem(0x1, 0x3, 0x7c, func_1027);
    sv_set_mem(0x1, 0x3, 0x45, func_858);
    sv_set_mem(0x1, 0x3, 0x46, func_858);
    sv_set_mem(0x1, 0x3, 0x47, func_858);
    sv_set_mem(0x1, 0x3, 0x48, func_858);
    sv_set_mem(0x1, 0x3, 0x49, func_906);
    sv_set_mem(0x1, 0x3, 0x4a, func_909);
    sv_set_mem(0x1, 0x3, 0x4b, func_914);
    sv_set_mem(0x1, 0x3, 0x4c, func_894);
    sv_set_mem(0x1, 0x3, 0x4d, func_968);
    sv_set_mem(0x1, 0x3, 0x4e, func_990);
    sv_set_mem(0x1, 0x3, 0x4f, func_968);
    sv_set_mem(0x1, 0x3, 0x57, func_991);
    sv_set_mem(0x1, 0x3, 0x57, func_991);
    sv_set_mem(0x1, 0x3, 0x58, func_994);
    sv_set_mem(0x1, 0x3, 0xb1, func_220);
    sv_set_mem(0x1, 0x3, 0x10, func_581);
    sv_set_mem(0x1, 0x3, 0x19, func_586);
    sv_set_mem(0x1, 0x3, 0x5d, func_858);
    sv_set_mem(0x1, 0x3, 0x60, func_858);
    sv_set_mem(0x1, 0x3, 0x61, func_858);
    sv_set_mem(0x1, 0x3, 0x63, func_858);
    sv_set_mem(0x1, 0x3, 0xa, func_584);
    sv_set_mem(0x1, 0x3, 0xe, func_581);
    sv_set_mem(0x1, 0x3, 0xf, func_581);
    sv_set_mem(0x1, 0x3, 0x16, func_586);
    sv_set_mem(0x1, 0x3, 0x17, func_586);
    sv_set_mem(0x1, 0x3, 0x18, func_586);
    sv_set_mem(0x1, 0x3, 0x1a, func_586);
    sv_set_mem(0x1, 0x3, 0xb2, func_234);
    sv_set_mem(0x1, 0x3, 0x11, func_622);
    sv_set_mem(0x1, 0x3, 0x12, func_622);
    sv_set_mem(0x1, 0x3, 0x13, func_626);
    sv_set_mem(0x1, 0x3, 0x14, func_626);
    sv_set_mem(0x1, 0x3, 0x69, func_1721);
    sv_set_mem(0x1, 0x3, 0x6a, func_1721);
    sv_set_mem(0x1, 0x3, 0x14f, func_2161);
    sv_set_mem(0x1, 0x3, 0x1, func_765);
    sv_set_mem(0x1, 0x3, 0x2, func_777);
    sv_set_mem(0x1, 0x3, 0x3, func_743);
    sv_set_mem(0x1, 0x3, 0x4, func_750);
    sv_set_mem(0x1, 0x3, 0x5, func_753);
    sv_set_mem(0x1, 0x3, 0x6, func_756);
    sv_set_mem(0x1, 0x3, 0x7, func_756);
    sv_set_mem(0x1, 0x3, 0x8, func_759);
    sv_set_mem(0x1, 0x3, 0x9, func_753);
    sv_set_mem(0x1, 0x3, 0x6b, func_1721);
    sv_set_mem(0x1, 0x3, 0xb3, func_1148);
    sv_set_mem(0x1, 0x3, 0xb7, func_1170);
    sv_set_mem(0x1, 0x3, 0x36, func_1038);
    sv_set_mem(0x1, 0x3, 0x38, func_1038);
    sv_set_mem(0x1, 0x3, 0x3a, func_1060);
    sv_set_mem(0x1, 0x3, 0x3b, func_1060);
    sv_set_mem(0x1, 0x3, 0x3c, func_1072);
    sv_set_mem(0x1, 0x3, 0x3e, func_1081);
    sv_set_mem(0x1, 0x3, 0x3f, func_1089);
    sv_set_mem(0x1, 0x3, 0x40, func_1100);
    sv_set_mem(0x1, 0x3, 0x41, func_1111);
    sv_set_mem(0x1, 0x3, 0x42, func_1120);
    sv_set_mem(0x1, 0x3, 0x44, func_1129);
    sv_set_mem(0x1, 0x3, 0xb8, func_1587);
    sv_set_mem(0x1, 0x3, 0xb9, func_1598);
    sv_set_mem(0x1, 0x3, 0xba, func_1609);
    sv_set_mem(0x1, 0x3, 0xbb, func_1620);
    sv_set_mem(0x1, 0x3, 0xbc, func_1631);
    sv_set_mem(0x1, 0x3, 0xbd, func_1657);
    sv_set_mem(0x1, 0x3, 0xbe, func_1663);
    sv_set_mem(0x1, 0x3, 0xec, func_1089);
    sv_set_mem(0x1, 0x3, 0xee, func_1089);
    sv_set_mem(0x1, 0x3, 0x8b, func_999);
    sv_set_mem(0x1, 0x3, 0x8e, func_999);
    sv_set_mem(0x1, 0x3, 0x8f, func_999);
    sv_set_mem(0x1, 0x3, 0x90, func_999);
    sv_set_mem(0x1, 0x3, 0x96, func_1761);
    sv_set_mem(0x1, 0x3, 0x95, func_1761);
    sv_set_mem(0x1, 0x3, 0x98, func_1537);
    sv_set_mem(0x1, 0x3, 0x99, func_1537);
    sv_set_mem(0x1, 0x3, 0x9a, func_1537);
    sv_set_mem(0x1, 0x3, 0x9b, func_1537);
    sv_set_mem(0x1, 0x3, 0x9c, func_1537);
    sv_set_mem(0x1, 0x3, 0x9d, func_1537);
    sv_set_mem(0x1, 0x3, 0x9e, func_1537);
    sv_set_mem(0x1, 0x3, 0x9f, func_1537);
    sv_set_mem(0x1, 0x3, 0xa0, func_1537);
    sv_set_mem(0x1, 0x3, 0xa1, func_1537);
    sv_set_mem(0x1, 0x3, 0xa2, func_1537);
    sv_set_mem(0x1, 0x3, 0xd3, func_1003);
    sv_set_mem(0x1, 0x3, 0xd4, func_1003);
    sv_set_mem(0x1, 0x3, 0xd5, func_1003);
    sv_set_mem(0x1, 0x3, 0xd6, func_1003);
    sv_set_mem(0x1, 0x3, 0xd7, func_1003);
    sv_set_mem(0x1, 0x3, 0xd8, func_1003);
    sv_set_mem(0x1, 0x3, 0xd9, func_1003);
    sv_set_mem(0x1, 0x3, 0xda, func_1011);
    sv_set_mem(0x1, 0x3, 0xdb, func_918);
    sv_set_mem(0x1, 0x3, 0xbf, func_1683);
    sv_set_mem(0x1, 0x3, 0xc0, func_1683);
    sv_set_mem(0x1, 0x3, 0xc1, func_1690);
    sv_set_mem(0x1, 0x3, 0x64, func_1721);
    sv_set_mem(0x1, 0x3, 0x65, func_1721);
    sv_set_mem(0x1, 0x3, 0x66, func_1721);
    sv_set_mem(0x1, 0x3, 0x67, func_1721);
    sv_set_mem(0x1, 0x3, 0x68, func_1721);
    sv_set_mem(0x1, 0x3, 0x71, func_677);
    sv_set_mem(0x1, 0x3, 0xc2, func_1770);
    sv_set_mem(0x1, 0x3, 0xc3, func_1780);
    sv_set_mem(0x1, 0x3, 0xc4, func_1792);
    sv_set_mem(0x1, 0x3, 0xc8, func_1805);
    sv_set_mem(0x1, 0x3, 0xc7, func_1813);
    sv_set_mem(0x1, 0x3, 0xc9, func_1821);
    sv_set_mem(0x1, 0x3, 0xfa, func_1835);
    sv_set_mem(0x1, 0x3, 0xcc, func_1841);
    sv_set_mem(0x1, 0x3, 0xcd, func_1847);
    sv_set_mem(0x1, 0x3, 0xce, func_1853);
    sv_set_mem(0x1, 0x3, 0xcf, func_1859);
    sv_set_mem(0x1, 0x3, 0x141, func_1865);
    sv_set_mem(0x1, 0x3, 0xff, func_1978);
    sv_set_mem(0x1, 0x3, 0x10e, func_1241);
    sv_set_mem(0x1, 0x3, 0x10c, func_1317);
    sv_set_mem(0x1, 0x3, 0x139, func_858);
    sv_set_mem(0x1, 0x3, 0x13a, func_858);
    sv_set_mem(0x1, 0x3, 0x13d, func_858);
    sv_set_mem(0x1, 0x3, 0x110, func_2019);
    sv_set_mem(0x1, 0x3, 0x118, func_2048);
    sv_set_mem(0x1, 0x3, 0x11c, func_2061);
    sv_set_mem(0x1, 0x3, 0x142, func_2074);
    sv_set_mem(0x1, 0x3, 0x148, func_2095);
    sv_set_mem(0x1, 0x3, 0x15f, gm_ss_throw_init); // v14: the command throw's catch hold
}

void func_117()
{
    sv_set_mem(0x1, 0x4, 0x1, gm_walk_exec);
    sv_set_mem(0x1, 0x4, 0x34, func_340);
    sv_set_mem(0x1, 0x4, 0x72, func_205);
    sv_set_mem(0x1, 0x4, 0x73, func_198);
    sv_set_mem(0x1, 0x4, 0x74, func_198);
    sv_set_mem(0x1, 0x4, 0x75, func_198);
    sv_set_mem(0x1, 0x4, 0x76, func_198);
    sv_set_mem(0x1, 0x4, 0x77, func_198);
    sv_set_mem(0x1, 0x4, 0x78, func_198);
    sv_set_mem(0x1, 0x4, 0x79, func_198);
    sv_set_mem(0x1, 0x4, 0x7a, func_198);
    sv_set_mem(0x1, 0x4, 0x108, func_208);
    sv_set_mem(0x1, 0x4, 0x7b, func_1029);
    sv_set_mem(0x1, 0x4, 0x7c, func_1029);
    sv_set_mem(0x1, 0x4, 0x45, func_859);
    sv_set_mem(0x1, 0x4, 0x46, func_859);
    sv_set_mem(0x1, 0x4, 0x47, func_859);
    sv_set_mem(0x1, 0x4, 0x48, func_859);
    sv_set_mem(0x1, 0x4, 0x49, func_907);
    sv_set_mem(0x1, 0x4, 0x4a, func_907);
    sv_set_mem(0x1, 0x4, 0x4b, func_907);
    sv_set_mem(0x1, 0x4, 0x4c, func_898);
    sv_set_mem(0x1, 0x4, 0xb1, func_221);
    sv_set_mem(0x1, 0x4, 0x58, func_995);
    sv_set_mem(0x1, 0x4, 0x10, func_582);
    sv_set_mem(0x1, 0x4, 0x19, func_590);
    sv_set_mem(0x1, 0x4, 0x5d, func_859);
    sv_set_mem(0x1, 0x4, 0x60, func_859);
    sv_set_mem(0x1, 0x4, 0x61, func_859);
    sv_set_mem(0x1, 0x4, 0x63, func_859);
    sv_set_mem(0x1, 0x4, 0xe, func_582);
    sv_set_mem(0x1, 0x4, 0xf, func_582);
    sv_set_mem(0x1, 0x4, 0x16, func_590);
    sv_set_mem(0x1, 0x4, 0x17, func_590);
    sv_set_mem(0x1, 0x4, 0x18, func_590);
    sv_set_mem(0x1, 0x4, 0x1a, func_590);
    sv_set_mem(0x1, 0x4, 0xb2, func_241);
    sv_set_mem(0x1, 0x4, 0x11, func_623);
    sv_set_mem(0x1, 0x4, 0x12, func_623);
    sv_set_mem(0x1, 0x4, 0x13, func_627);
    sv_set_mem(0x1, 0x4, 0x14, func_627);
    sv_set_mem(0x1, 0x4, 0x2, func_778);
    sv_set_mem(0x1, 0x4, 0x3, func_744);
    sv_set_mem(0x1, 0x4, 0x4, func_751);
    sv_set_mem(0x1, 0x4, 0x5, func_754);
    sv_set_mem(0x1, 0x4, 0x6, func_757);
    sv_set_mem(0x1, 0x4, 0x7, func_757);
    sv_set_mem(0x1, 0x4, 0x8, func_760);
    sv_set_mem(0x1, 0x4, 0x9, func_754);
    sv_set_mem(0x1, 0x4, 0x1b, func_449);
    sv_set_mem(0x1, 0x4, 0x1c, func_441);
    sv_set_mem(0x1, 0x4, 0x1e, func_461);
    sv_set_mem(0x1, 0x4, 0x1d, func_457);
    sv_set_mem(0x1, 0x4, 0xb7, func_1171);
    sv_set_mem(0x1, 0x4, 0x3f, func_1093);
    sv_set_mem(0x1, 0x4, 0x40, func_1102);
    sv_set_mem(0x1, 0x4, 0x41, func_1115);
    sv_set_mem(0x1, 0x4, 0xb8, func_1589);
    sv_set_mem(0x1, 0x4, 0xb9, func_1600);
    sv_set_mem(0x1, 0x4, 0xba, func_1611);
    sv_set_mem(0x1, 0x4, 0xbb, func_1622);
    sv_set_mem(0x1, 0x4, 0xbc, func_1633);
    sv_set_mem(0x1, 0x4, 0xec, func_1907);
    sv_set_mem(0x1, 0x4, 0xee, func_1093);
    sv_set_mem(0x1, 0x4, 0xbe, func_1664);
    sv_set_mem(0x1, 0x4, 0x8b, func_1000);
    sv_set_mem(0x1, 0x4, 0x8e, func_1000);
    sv_set_mem(0x1, 0x4, 0x8f, func_1000);
    sv_set_mem(0x1, 0x4, 0x90, func_1000);
    sv_set_mem(0x1, 0x4, 0x98, func_1540);
    sv_set_mem(0x1, 0x4, 0x99, func_1540);
    sv_set_mem(0x1, 0x4, 0x9a, func_1540);
    sv_set_mem(0x1, 0x4, 0x9b, func_1540);
    sv_set_mem(0x1, 0x4, 0x9c, func_1540);
    sv_set_mem(0x1, 0x4, 0x9d, func_1540);
    sv_set_mem(0x1, 0x4, 0x9e, func_1540);
    sv_set_mem(0x1, 0x4, 0x9f, func_1540);
    sv_set_mem(0x1, 0x4, 0xa0, func_1540);
    sv_set_mem(0x1, 0x4, 0xa1, func_1540);
    sv_set_mem(0x1, 0x4, 0xa2, func_1540);
    sv_set_mem(0x1, 0x4, 0xd3, func_1004);
    sv_set_mem(0x1, 0x4, 0xd4, func_1004);
    sv_set_mem(0x1, 0x4, 0xd5, func_1004);
    sv_set_mem(0x1, 0x4, 0xd6, func_1004);
    sv_set_mem(0x1, 0x4, 0xd7, func_1004);
    sv_set_mem(0x1, 0x4, 0xd8, func_1004);
    sv_set_mem(0x1, 0x4, 0xd9, func_1004);
    sv_set_mem(0x1, 0x4, 0xdb, func_859);
    sv_set_mem(0x1, 0x4, 0xc2, func_1771);
    sv_set_mem(0x1, 0x4, 0xc3, func_1782);
    sv_set_mem(0x1, 0x4, 0xc4, func_1794);
    sv_set_mem(0x1, 0x4, 0xc8, func_1806);
    sv_set_mem(0x1, 0x4, 0xc7, func_1814);
    sv_set_mem(0x1, 0x4, 0xc9, func_1822);
    sv_set_mem(0x1, 0x4, 0x10e, func_1242);
    sv_set_mem(0x1, 0x4, 0x41, func_1115);
    sv_set_mem(0x1, 0x4, 0x71, func_678);
    sv_set_mem(0x1, 0x4, 0xa, func_489);
    sv_set_mem(0x1, 0x4, 0x6c, func_1723);
    sv_set_mem(0x1, 0x4, 0x6d, func_1723);
    sv_set_mem(0x1, 0x4, 0x66, func_1723);
    sv_set_mem(0x1, 0x4, 0x67, func_1723);
    sv_set_mem(0x1, 0x4, 0x6b, func_1723);
    sv_set_mem(0x1, 0x4, 0x139, func_2234);
    sv_set_mem(0x1, 0x4, 0x13a, func_859);
    sv_set_mem(0x1, 0x4, 0x13d, func_859);
}

void func_118()
{
    sv_set_mem(0x1, 0x5, 0x1c, func_443);
    sv_set_mem(0x1, 0x5, 0x1b, func_453);
    sv_set_mem(0x1, 0x5, 0x1e, func_463);
    sv_set_mem(0x1, 0x5, 0x1d, func_458);
    sv_set_mem(0x1, 0x5, 0x6c, func_1722);
    sv_set_mem(0x1, 0x5, 0x6d, func_1722);
    sv_set_mem(0x1, 0x5, 0x66, func_1722);
    sv_set_mem(0x1, 0x5, 0x67, func_1722);
    sv_set_mem(0x1, 0x5, 0x6b, func_1722);
    sv_set_mem(0x1, 0x5, 0x18, func_591);
    sv_set_mem(0x1, 0x5, 0xb8, func_1592);
    sv_set_mem(0x1, 0x5, 0xb9, func_1603);
    sv_set_mem(0x1, 0x5, 0xba, func_1614);
    sv_set_mem(0x1, 0x5, 0xbb, func_1625);
    sv_set_mem(0x1, 0x5, 0xbc, func_1636);
    sv_set_mem(0x1, 0x5, 0x45, func_860);
    sv_set_mem(0x1, 0x5, 0x46, func_860);
    sv_set_mem(0x1, 0x5, 0x47, func_860);
    sv_set_mem(0x1, 0x5, 0x48, func_892);
    sv_set_mem(0x1, 0x5, 0x57, func_860);
    sv_set_mem(0x1, 0x5, 0x10e, func_1243);
    sv_set_mem(0x1, 0x5, 0x139, func_860);
    sv_set_mem(0x1, 0x5, 0x13a, func_860);
    sv_set_mem(0x1, 0x5, 0x13d, func_860);
}

void func_119()
{
    sv_set_mem(0x1, 0x6, 0x1c, func_445);
    sv_set_mem(0x1, 0x6, 0x1b, func_451);
    sv_set_mem(0x1, 0x6, 0x1e, func_466);
    sv_set_mem(0x1, 0x6, 0x6c, func_1725);
    sv_set_mem(0x1, 0x6, 0x6d, func_1725);
    sv_set_mem(0x1, 0x6, 0x6e, func_1725);
    sv_set_mem(0x1, 0x6, 0x6f, func_1725);
    sv_set_mem(0x1, 0x6, 0x70, func_1725);
    sv_set_mem(0x1, 0x6, 0x2b, func_347);
    sv_set_mem(0x1, 0x6, 0x2c, func_348);
    sv_set_mem(0x1, 0x6, 0x2d, func_348);
    sv_set_mem(0x1, 0x6, 0x33, func_348);
    sv_set_mem(0x1, 0x6, 0x32, func_348);
    sv_set_mem(0x1, 0x6, 0x30, func_348);
    sv_set_mem(0x1, 0x6, 0x2f, func_348);
    sv_set_mem(0x1, 0x6, 0x34, func_342);
    sv_set_mem(0x1, 0x6, 0x72, func_206);
    sv_set_mem(0x1, 0x6, 0x73, func_201);
    sv_set_mem(0x1, 0x6, 0x74, func_201);
    sv_set_mem(0x1, 0x6, 0x75, func_201);
    sv_set_mem(0x1, 0x6, 0x77, func_201);
    sv_set_mem(0x1, 0x6, 0x76, func_201);
    sv_set_mem(0x1, 0x6, 0x78, func_201);
    sv_set_mem(0x1, 0x6, 0x79, func_201);
    sv_set_mem(0x1, 0x6, 0x7a, func_201);
    sv_set_mem(0x1, 0x6, 0x108, func_209);
    sv_set_mem(0x1, 0x6, 0x7b, func_1031);
    sv_set_mem(0x1, 0x6, 0x7c, func_1031);
    sv_set_mem(0x1, 0x6, 0x45, func_861);
    sv_set_mem(0x1, 0x6, 0x46, func_861);
    sv_set_mem(0x1, 0x6, 0x47, func_889);
    sv_set_mem(0x1, 0x6, 0x48, func_893);
    sv_set_mem(0x1, 0x6, 0x49, func_889);
    sv_set_mem(0x1, 0x6, 0x4a, func_889);
    sv_set_mem(0x1, 0x6, 0x4b, func_889);
    sv_set_mem(0x1, 0x6, 0x57, func_993);
    sv_set_mem(0x1, 0x6, 0xb1, func_224);
    sv_set_mem(0x1, 0x6, 0x10, func_583);
    sv_set_mem(0x1, 0x6, 0x19, func_592);
    sv_set_mem(0x1, 0x6, 0x5d, func_861);
    sv_set_mem(0x1, 0x6, 0x60, func_861);
    sv_set_mem(0x1, 0x6, 0x61, func_861);
    sv_set_mem(0x1, 0x6, 0x63, func_861);
    sv_set_mem(0x1, 0x6, 0xe, func_583);
    sv_set_mem(0x1, 0x6, 0xf, func_583);
    sv_set_mem(0x1, 0x6, 0x16, func_592);
    sv_set_mem(0x1, 0x6, 0x17, func_592);
    sv_set_mem(0x1, 0x6, 0x18, func_592);
    sv_set_mem(0x1, 0x6, 0x1a, func_592);
    sv_set_mem(0x1, 0x6, 0xb2, func_243);
    sv_set_mem(0x1, 0x6, 0x11, func_625);
    sv_set_mem(0x1, 0x6, 0x12, func_625);
    sv_set_mem(0x1, 0x6, 0x13, func_628);
    sv_set_mem(0x1, 0x6, 0x14, func_628);
    sv_set_mem(0x1, 0x6, 0x69, func_1725);
    sv_set_mem(0x1, 0x6, 0x6a, func_1725);
    sv_set_mem(0x1, 0x6, 0x14f, func_2163);
    sv_set_mem(0x1, 0x6, 0x1, func_768);
    sv_set_mem(0x1, 0x6, 0x2, func_779);
    sv_set_mem(0x1, 0x6, 0x3, func_745);
    sv_set_mem(0x1, 0x6, 0x4, func_752);
    sv_set_mem(0x1, 0x6, 0x5, func_755);
    sv_set_mem(0x1, 0x6, 0x6, func_758);
    sv_set_mem(0x1, 0x6, 0x7, func_758);
    sv_set_mem(0x1, 0x6, 0x8, func_761);
    sv_set_mem(0x1, 0x6, 0x9, func_755);
    sv_set_mem(0x1, 0x6, 0x6b, func_1725);
    sv_set_mem(0x1, 0x6, 0xb3, func_1150);
    sv_set_mem(0x1, 0x6, 0xb4, func_1155);
    sv_set_mem(0x1, 0x6, 0xb6, func_1164);
    sv_set_mem(0x1, 0x6, 0x36, func_1042);
    sv_set_mem(0x1, 0x6, 0x38, func_1042);
    sv_set_mem(0x1, 0x6, 0x3a, func_1064);
    sv_set_mem(0x1, 0x6, 0x3b, func_1064);
    sv_set_mem(0x1, 0x6, 0x3e, func_1085);
    sv_set_mem(0x1, 0x6, 0x3f, func_1097);
    sv_set_mem(0x1, 0x6, 0x40, func_1097);
    sv_set_mem(0x1, 0x6, 0x41, func_1097);
    sv_set_mem(0x1, 0x6, 0x44, func_1133);
    sv_set_mem(0x1, 0x6, 0xb8, func_1593);
    sv_set_mem(0x1, 0x6, 0xb9, func_1604);
    sv_set_mem(0x1, 0x6, 0xba, func_1615);
    sv_set_mem(0x1, 0x6, 0xbb, func_1626);
    sv_set_mem(0x1, 0x6, 0xbc, func_1637);
    sv_set_mem(0x1, 0x6, 0xbd, func_1658);
    sv_set_mem(0x1, 0x6, 0xbe, func_1665);
    sv_set_mem(0x1, 0x6, 0x8b, func_1001);
    sv_set_mem(0x1, 0x6, 0x8e, func_1001);
    sv_set_mem(0x1, 0x6, 0x8f, func_1001);
    sv_set_mem(0x1, 0x6, 0x90, func_1001);
    sv_set_mem(0x1, 0x6, 0x96, func_1762);
    sv_set_mem(0x1, 0x6, 0x95, func_1762);
    sv_set_mem(0x1, 0x6, 0x98, func_1543);
    sv_set_mem(0x1, 0x6, 0x99, func_1543);
    sv_set_mem(0x1, 0x6, 0x9a, func_1543);
    sv_set_mem(0x1, 0x6, 0x9b, func_1543);
    sv_set_mem(0x1, 0x6, 0x9c, func_1543);
    sv_set_mem(0x1, 0x6, 0x9d, func_1543);
    sv_set_mem(0x1, 0x6, 0x9e, func_1543);
    sv_set_mem(0x1, 0x6, 0x9f, func_1543);
    sv_set_mem(0x1, 0x6, 0xa0, func_1543);
    sv_set_mem(0x1, 0x6, 0xa1, func_1543);
    sv_set_mem(0x1, 0x6, 0xa2, func_1543);
    sv_set_mem(0x1, 0x6, 0xd3, func_1006);
    sv_set_mem(0x1, 0x6, 0xd4, func_1006);
    sv_set_mem(0x1, 0x6, 0xd5, func_1006);
    sv_set_mem(0x1, 0x6, 0xd6, func_1006);
    sv_set_mem(0x1, 0x6, 0xd7, func_1006);
    sv_set_mem(0x1, 0x6, 0xd8, func_1006);
    sv_set_mem(0x1, 0x6, 0xd9, func_1006);
    sv_set_mem(0x1, 0x6, 0xda, func_1015);
    sv_set_mem(0x1, 0x6, 0xdb, func_919);
    sv_set_mem(0x1, 0x6, 0xbf, func_1689);
    sv_set_mem(0x1, 0x6, 0xc0, func_1689);
    sv_set_mem(0x1, 0x6, 0xc1, func_1696);
    sv_set_mem(0x1, 0x6, 0x64, func_1725);
    sv_set_mem(0x1, 0x6, 0x65, func_1725);
    sv_set_mem(0x1, 0x6, 0x66, func_1725);
    sv_set_mem(0x1, 0x6, 0x67, func_1725);
    sv_set_mem(0x1, 0x6, 0x68, func_1725);
    sv_set_mem(0x1, 0x6, 0x68, func_1725);
    sv_set_mem(0x1, 0x6, 0xc2, func_1775);
    sv_set_mem(0x1, 0x6, 0xc3, func_1786);
    sv_set_mem(0x1, 0x6, 0xc4, func_1798);
    sv_set_mem(0x1, 0x6, 0xc8, func_1808);
    sv_set_mem(0x1, 0x6, 0xc7, func_1815);
    sv_set_mem(0x1, 0x6, 0xc9, func_1823);
    sv_set_mem(0x1, 0x6, 0xfa, func_1836);
    sv_set_mem(0x1, 0x6, 0xcc, func_1842);
    sv_set_mem(0x1, 0x6, 0xcd, func_1848);
    sv_set_mem(0x1, 0x6, 0xce, func_1854);
    sv_set_mem(0x1, 0x6, 0xcf, func_1860);
    sv_set_mem(0x1, 0x6, 0x141, func_1866);
    sv_set_mem(0x1, 0x6, 0x10e, func_1244);
    sv_set_mem(0x1, 0x6, 0x139, func_861);
    sv_set_mem(0x1, 0x6, 0x13a, func_889);
    sv_set_mem(0x1, 0x6, 0x13d, func_861);
}

void func_120()
{
    
}

void func_121()
{
    sv_set_mem(0x1, 0x8, 0xb1, func_223);
    sv_set_mem(0x1, 0x8, 0x3f, func_1096);
    sv_set_mem(0x1, 0x8, 0x40, func_1108);
    sv_set_mem(0x1, 0x8, 0x41, func_1117);
    sv_set_mem(0x1, 0x8, 0xf6, func_1966);
    sv_set_mem(0x1, 0x8, 0xec, func_1096);
    sv_set_mem(0x1, 0x8, 0xee, func_1096);
}

void func_122()
{
    sv_set_mem(0x1, 0x3, 0x127, sv_get_mem(0x1, 0x3, 0x47));
    sv_set_mem(0x1, 0x4, 0x127, sv_get_mem(0x1, 0x4, 0x47));
    sv_set_mem(0x1, 0x6, 0x127, sv_get_mem(0x1, 0x6, 0x47));
    sv_set_mem(0x1, 0x5, 0x127, sv_get_mem(0x1, 0x5, 0x47));
    sv_set_mem(0x1, 0x7, 0x127, sv_get_mem(0x1, 0x7, 0x47));
    sv_set_mem(0x1, 0x8, 0x127, sv_get_mem(0x1, 0x8, 0x47));
}

int func_123()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x1, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0x1, 0x832, 0x4002, 0x1000, 0x20000);
    return 0;
}

void func_124()
{
    WorkModule(0xa, 0x11000003);
    if (WorkModule(0x10, 0x2100000d))
    {
        WorkModule(0x2710, 0x2100000e);
    }
    if (WorkModule(0x10, 0x2100000e) && !WorkModule(0x10, 0x2100000d))
    {
        GroundModule(0x2712, 0);
        WorkModule(0x2711, 0x2100000e);
    }
}

void func_125()
{
    int var0;
    int var1;
    WorkModule(0x19, 0x1f000008);
    var0 = WorkModule(0x6, 0x120000c1);
    if (global5 == 0x22)
    {
        var0 = WorkModule(0x6, 0x120000bf);
    }
    var0 -= 0x1;
    WorkModule(0x7, var0, 0x10000076);
    WorkModule(0x17, 0x1e00001c);
    if (MotionModule(0x22, 0x91))
    {
        func_22(0x91, 0, 1.0f);
    }
    if (!StopModule(0x1))
    {
        func_124();
    }
    global16 = func_124;
    var1 = WorkModule(0x6, 0x11000004);
    if (var1 >= 0x2)
    {
        GroundModule(0x2712, var1);
        WorkModule(0x1a, 0x1f000009);
    }
    func_78(func_126);
}

int func_126()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (func_55())
    {
        return 0x1;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (func_99() == 0x1 && WorkModule(0x2712, 0x2100000d))
    {
        func_16(0xf2, 0);
        return 0x1;
    }
    return 0;
}

void func_127()
{
    if (global6 != 0xf3 && global6 != 0xf2)
    {
        ArticleModule(0x2712, WorkModule(0x6, 0x11000002));
    }
}

int func_128()
{
    StatusModule(0x5, 0x2, 0x13, 0x4, 0, 0, 0, 0xc, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0x1, 0, 0x4002, 0, 0);
    return 0;
}

void func_129()
{
    WorkModule(0x19, 0x1f000008);
    WorkModule(0x7, 0x95, 0x11000005);
    if (!WorkModule(0x10, 0x21000010))
    {
        func_22(0x92, 0, 1.0f);
        MotionModule(0x4, 0);
    }
    ArticleModule(0x2713, WorkModule(0x6, 0x11000002), WorkModule(0x6, 0x11000004));
    func_78(func_130);
}

void func_130()
{
    if (func_55())
    {
        return 0x1;
    }
}

void func_131()
{
    if (global6 != 0xf3 && global6 != 0xf5)
    {
        ArticleModule(0x2712, WorkModule(0x6, 0x11000002));
    }
}

int func_132()
{
    StatusModule(0x5, 0x2, 0x58, 0x7, 0, 0, 0, 0xc, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_133()
{
    if (global9 >= 1.0f)
    {
        WorkModule(0xa, 0x11000003);
        if (ControlModuleF(0x3) > WorkModuleF(0, 0x200001a))
        {
            WorkModule(0x2710, 0x21000013);
        }
    }
}

void func_134()
{
    float var0;
    float var1;
    float var2;
    var0 = GroundModuleF(0x7);
    PostureModule(0, -var0);
    PostureModule(0x2);
    func_22(0x93, 0, 1.0f);
    WorkModule(0x9, 0x10000044);
    WorkModule(0x19, 0x1f000008);
    if (!StopModule(0x1))
    {
        func_133();
    }
    global16 = func_133;
    BattleObject(0x6a);
    GroundModule(0x8, 0x1);
    var1 = KineticModuleF(0xa, 0x3);
    var2 = KineticModuleF(0xb, 0x3);
    WorkModule(0, var1, 0x1000006);
    WorkModule(0, var2, 0x1000007);
    func_78(func_136);
}

void func_135()
{
    float var0;
    float var1;
    float var2;
    var0 = KineticModuleF(0xa, 0x3);
    var1 = WorkModuleF(0, 0x3000016);
    if (func_13(var0) > var1)
    {
        if (var0 > 0)
        {
            var2 = var1 - var0;
        }
        else
        {
            var2 = -var1 - var0;
        }
        KineticModule(0x19, 0x3, var2, 0);
    }
}

void func_136()
{
    if (global9 >= 1.0f)
    {
        if (func_55())
        {
            func_135();
            return 0x1;
        }
        if (!GroundModule(0x2724))
        {
            func_16(0xe, 0);
            return;
        }
        if (WorkModule(0x10, 0x2100000f))
        {
            func_16(0xe, 0);
            return;
        }
        if (ControlModule(0x2710, 0) || ControlModule(0x2710, 0x1) || ControlModule(0x2710, 0x2) || WorkModule(0x6, 0x11000003) <= 0)
        {
            func_16(0xf4, 0);
            return;
        }
        if (global24 & 0x100000)
        {
            func_16(0xf4, 0);
            return;
        }
        if (ControlModuleF(0x1) <= WorkModuleF(0, 0x200001a) && WorkModule(0x10, 0x21000013))
        {
            func_16(0xe, 0);
            return;
        }
    }
}

void func_137()
{
    float var0;
    float var1;
    if (global6 != 0xf4)
    {
        ArticleModule(0x2712, WorkModule(0x6, 0x11000002));
        PostureModule(0x4, 0, 0, 0);
        if (global9 <= 5.0f)
        {
            var0 = WorkModuleF(0, 0x1000006);
            var1 = WorkModuleF(0, 0x1000007);
            KineticModule(0x11, 0x3, var0, var1);
        }
    }
}

int func_138()
{
    StatusModule(0x5, 0x2, 0x59, 0x7, 0, 0, 0x50000, 0x14, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_139()
{
    float var0;
    float var1;
    float var2;
    WorkModule(0x19, 0x1f000008);
    ArticleModule(0x2713, WorkModule(0x6, 0x11000002), WorkModule(0x6, 0x11000003));
    BattleObject(0x72, 0x94);
    var0 = (float)MotionModule(0);
    var1 = (float)WorkModule(0x6, 0x11000005);
    MotionModule(0x4, var0 / var1);
    var2 = (float)WorkModule(0x6, 0x11000006);
    if (var2 >= 0)
    {
        MotionModule(0x2713, var2);
    }
    GroundModule(0x8, 0x1);
    func_78(func_140);
}

void func_140()
{
    if (func_55())
    {
        func_135();
        return 0x1;
    }
    if (WorkModule(0x10, 0x2100000f))
    {
        func_16(0xe, 0);
        return;
    }
    if (!GroundModule(0x2724))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_141()
{
    ArticleModule(0x2712, WorkModule(0x6, 0x11000002));
    PostureModule(0x4, 0, 0, 0);
}

int func_142()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0, 0, 0, 0x24, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_143(int arg0, int arg1)
{
    if (!WorkModule(0x10, 0x21000010) && global9 >= (float)WorkModule(0x6, 0x11000007))
    {
        ArticleModule(0x2714, arg0, arg1);
        WorkModule(0x2710, 0x21000010);
    }
}

void func_144(int arg0)
{
    WorkModule(0x19, 0x1f000008);
    if (!StopModule(0x1))
    {
        (*arg0)();
    }
    global16 = arg0;
    func_78(func_145);
}

void func_145()
{
    if (func_55())
    {
        return 0x1;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (global18 == 0x2)
        {
            func_16(0xe, 0);
            return;
        }
    }
}

void func_146()
{
    ArticleModule(0x2712, WorkModule(0x6, 0x11000002));
}

int func_147()
{
    StatusModule(0x5, 0x1, 0x14, 0x4, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

int func_148()
{
    StatusModule(0x5, 0x1, 0x15, 0x4, 0, 0x1, 0, 0, 0, 0x60);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

int func_149()
{
    StatusModule(0x5, 0x1, 0x15, 0x4, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x1004002, 0, 0);
    return 0;
}

int func_150()
{
    StatusModule(0x5, 0x1, 0x16, 0x4, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0x4002, 0x10, 0x200);
    return 0;
}

int func_151()
{
    StatusModule(0x5, 0x1, 0x16, 0x4, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

int func_152()
{
    StatusModule(0x5, 0x1, 0x16, 0x4, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4002, 0, 0x1);
    return 0;
}

int func_153()
{
    StatusModule(0x5, 0x1, 0x15, 0x4, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

int func_154()
{
    StatusModule(0x5, 0x2, 0x4, 0x5, 0x4, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0x4);
    return 0;
}

int func_155()
{
    StatusModule(0x5, 0x2, 0x5, 0x5, 0x4, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

int func_156()
{
    StatusModule(0x5, 0x2, 0x17, 0x5, 0, 0x1, 0x82, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4, 0, 0);
    return 0;
}

int func_157()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_158()
{
    WorkModule(0x7, WorkModule(0x6, 0x1200006d), 0x11000002);
    func_78(func_159);
}

void func_159()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (!GroundModule(0x2724))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (WorkModule(0x6, 0x11000002) <= 0 || GroundModuleF(0x2) <= GroundModuleF(0x11))
    {
        func_16(0x73, 0);
        return 0x1;
    }
    if (global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
}

void func_160()
{
    MotionModule(0x4, 1.0f);
}

void func_161()
{
    func_162();
    func_78(func_164);
}

void func_162()
{
    func_160();
}

int func_163()
{
    if (global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (!GroundModule(0x2724))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_16(0x74, 0);
        return 0x1;
    }
    func_197();
    return 0;
}

void func_164()
{
    if (func_163())
    {
        return 0x1;
    }
}

void func_165()
{
    BattleObject(0xa, 0x1, WorkModule(0x6, 0x12000095));
    WorkModule(0x16, 0x1e00004c);
    WorkModule(0x16, 0x1e00004b);
    WorkModule(0x16, 0x1e000046);
    WorkModule(0x16, 0x1e000047);
    WorkModule(0x16, 0x1e000048);
    WorkModule(0x16, 0x1e000049);
    WorkModule(0x16, 0x1e000002);
    func_22(0x104, 0, 1.0f);
    WorkModule(0, 0, 0);
    WorkModule(0x12, 0x20000003);
    if (global5 == 0xf4)
    {
        if (GroundModule(0x2724))
        {
            GroundModule(0x12);
        }
    }
    func_78(func_166);
}

void func_166()
{
    if (global18 == 0)
    {
        func_16(0, 0);
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (!GroundModule(0x2724))
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x2712, 0x2100000f))
    {
        func_16(0x4c, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00004c))
    {
        if (global18 == 0x1)
        {
            if (global38 & 0x10)
            {
                func_16(0x78, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e00004b))
    {
        if (global18 == 0x1)
        {
            if (WorkModule(0x2712, 0x21000011))
            {
                func_16(0x78, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000046))
    {
        if (global18 == 0x1)
        {
            if (global38 & 0x1)
            {
                func_16(0x75, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000047))
    {
        if (global18 == 0x1)
        {
            if (global38 & 0x4)
            {
                func_16(0x75, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000048))
    {
        if (global18 == 0x1)
        {
            if (global38 & 0x40)
            {
                func_16(0x77, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000049))
    {
        if (global18 == 0x1)
        {
            if (WorkModule(0x2712, 0x2100000d))
            {
                func_16(0x76, 0);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (global18 == 0x1)
        {
            if (WorkModule(0x2712, 0x21000013))
            {
                func_16(0x108, 0);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (global18 == 0x1)
        {
            if (WorkModule(0x2712, 0x2100000e))
            {
                func_16(0xe, 0);
                return;
            }
        }
    }
    func_197();
}

void func_167()
{
    func_22(0x106, 0, 1.0f);
    BattleObject(0xd, 0x2, 0x52);
    func_78(func_168);
}

void func_168()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
        if (global18 == 0x1)
        {
            func_16(0xe, 0);
            return;
        }
    }
    func_197();
}

void func_169()
{
    func_22(0x105, 0, 1.0f);
    func_78(func_170);
}

void func_170()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        printf("status_CliffClimb_Main SITUATION_KIND_AIR");
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0x1)
        {
            func_16(0xe, 0);
            return;
        }
    }
    func_197();
}

void func_171()
{
    func_22(0x107, 0, 1.0f);
    func_78(func_172);
}

void func_172()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        if (GroundModule(0x2716) == 0)
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0x1)
        {
            func_16(0xe, 0);
            return;
        }
    }
    var0 = GroundModuleF(0x2);
    var1 = PostureModuleF(0x2);
    if (var1 > var0 - 10.0f)
    {
        var2 = KineticModuleF(0xa, 0);
        var3 = KineticModuleF(0xb, 0);
        if (var3 < 0)
        {
            KineticModule(0x11, 0, var2, 0);
        }
    }
    func_197();
}

void func_173()
{
    ControlModule(0x271f);
    ControlModule(0x271b);
    func_76();
    WorkModule(0x16, 0x1e00004b);
    func_22(0x108, 0, 1.0f);
    func_78(func_174);
}

void func_174()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00004b))
    {
        if (MotionModule(0x2712))
        {
            func_16(0x79, 0);
            return;
        }
    }
    func_197();
}

void func_175()
{
    ControlModule(0x271f);
    func_40();
    func_564();
    WorkModule(0x1a, 0x1f00000a);
    WorkModule(0x1a, 0x1f00000b);
    WorkModule(0x1a, 0x1f00000e);
    func_22(0x109, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_179();
    }
    global16 = func_179;
    func_78(func_176);
}

void func_176()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global9 > 1.0f)
    {
        if (func_41())
        {
            return;
        }
    }
    if (func_565())
    {
        return;
    }
    if (func_58())
    {
        return 0x1;
    }
    if (func_59())
    {
        return 0x1;
    }
    if (func_63())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
    if (global9 > 1.0f)
    {
        func_555();
    }
    func_197();
}

void func_177()
{
    func_175();
    func_78(func_178);
}

void func_178()
{
    func_176();
}

void func_179()
{
    if (WorkModule(0x6, 0x11000003) <= 0)
    {
        WorkModule(0x19, 0x1f00000a);
        WorkModule(0x19, 0x1f00000b);
        WorkModule(0x19, 0x1f00000e);
        func_105();
        func_104();
    }
    func_550();
}

void func_180()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    WorkModule(0x7, 0, 0x10000057);
    var0 = 0xcd;
    if (global1 == 0x3a || global1 == 0x3c)
    {
        var0 = 0x24;
    }
    var1 = WorkModule(0x6, 0x1200007d);
    var2 = (float)MotionModule(0, var0);
    func_22(var0, 0, var2 / (float)var1);
    var3 = WorkModuleF(0, 0x200007b);
    var4 = WorkModuleF(0, 0x200007c);
    var5 = WorkModuleF(0, 0x3000018);
    KineticModule(0x2710, -var3, var4 * var5, 0);
    ShakeModule(0, 0, 0x5, 0, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_182();
    }
    global16 = func_182;
    func_78(func_181);
}

void func_181()
{
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
    if (func_41())
    {
        return;
    }
}

void func_182()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x10000057);
    var1 = WorkModule(0x6, 0x1200007d);
    if (var0 >= var1)
    {
        func_40();
        if (var0 == var1)
        {
            KineticModule(0xe, 0x2, 0, 0, 0, 0, 0, 0);
            KineticModule(0xb, 0x2);
        }
    }
    WorkModule(0x9, 0x10000057);
    func_550();
}

void func_183()
{
    KineticModule(0x2717, 0x2);
    WorkModule(0x16, 0x1e00000d);
    func_22(0x102, 0, 1.0f);
    func_78(func_184);
}

void func_184()
{
    if (func_56())
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        if (MotionModule(0x2712) == 0x1)
        {
            func_16(0x4c, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e00000d))
    {
        if (global18 == 0)
        {
            func_16(0x4d);
            return;
        }
    }
    if (global9 == 8.0f)
    {
        KineticModule(0x2718, 0x2);
    }
}

void func_185()
{
    
}

void func_186()
{
    
}

void func_187()
{
    
}

void func_188()
{
    
}

void func_189()
{
    
}

void func_190()
{
    
}

void func_191()
{
    if (global6 != 0x79)
    {
        if (global18 != 0x1 && global18 != 0x2)
        {
            WorkModule(0x7, 0, 0x10000044);
        }
        if (global18 == 0 || global18 == 0x6)
        {
            WorkModule(0x11, 0x20000059);
        }
    }
}

void func_192()
{
    if (global18 == 0 || global18 == 0x6)
    {
        WorkModule(0x11, 0x20000059);
    }
}

void func_193()
{
    if (global18 == 0 || global18 == 0x6)
    {
        WorkModule(0x11, 0x20000059);
    }
}

void func_194()
{
    
}

void func_195()
{
    
}

void func_196()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    int var11;
    float var12;
    float var13;
    float var14;
    float var15;
    int var16;
    float var17;
    float var18;
    float var19;
    float var20;
    int var21;
    if (GroundModule(0x2724))
    {
        var0 = 0x1;
        var1 = 0;
        if (global4 == 0x73)
        {
            var2 = PostureModuleF(0);
            var3 = GroundModuleF(0x1);
            var4 = GroundModuleF(0x2);
            var5 = PostureModuleF(0x3);
            var6 = MotionModuleF(0x7);
            var7 = MotionModuleF(0x8);
            var8 = var3 + var7 * var2;
            var9 = var4 + var6;
            var10 = var5;
            ControlModule(0x2714, 0xd, 0);
            if (WorkModule(0x10, 0x20000059) == 0x1)
            {
                HitModule(0, 0x2);
            }
            var1 = 0x1;
        }
        else if (global4 == 0x75 || global4 == 0x76 || global4 == 0x77 || global4 == 0x78)
        {
            var1 = 0x1;
        }
        else if (global4 == 0x74)
        {
            var11 = (int)((float)WorkModule(0x6, 0x1200006f) * WorkModuleF(0, 0x30000fc));
            WorkModule(0x7, var11, 0x11000002);
            if (WorkModule(0x10, 0x20000059) == 0x1)
            {
                var12 = (float)WorkModule(0x6, 0x12000076);
                var13 = (float)WorkModule(0x6, 0x12000077);
                var14 = (float)WorkModule(0x6, 0x12000078);
                var15 = (float)WorkModule(0x6, 0x12000079);
                var16 = WorkModule(0x6, 0x1200007a);
                var17 = (float)WorkModule(0x6, 0x10000055);
                var18 = var12 * var17 / var13;
                if (var18 > var12)
                {
                    var18 = var12;
                }
                else if (var18 < (float)0)
                {
                    var18 = (float)0;
                }
                var19 = DamageModuleF(0);
                var20 = var14 - var14 * var19 / var15;
                if (var20 > var14)
                {
                    var20 = var14;
                }
                else if (var20 < (float)0)
                {
                    var20 = (float)0;
                }
                var21 = (int)(var18 + var20);
                if (var21 < var16)
                {
                    var21 = var16;
                }
                HitModule(0x2, var21);
                WorkModule(0x12, 0x20000059);
            }
            var1 = 0x1;
        }
        else if (global4 == 0x79)
        {
            var0 = 0;
        }
        if (var0 == 0x1)
        {
            WorkModule(0x11, 0x20000002);
        }
        if (var1 == 0x1)
        {
            GroundModule(0x2717, 0xe, 0x1);
        }
    }
}

void func_197()
{
    if (!global3)
    {
        func_199();
    }
}

void func_198()
{
    float var0;
    float var1;
    float var2;
    if (global4 == 0x74)
    {
        var0 = WorkModuleF(0, 0x2000071);
        if (func_13(global48) >= var0 || func_13(global32) >= var0)
        {
            if (global32 >= WorkModuleF(0, 0x200001f) && global47 < WorkModule(0x6, 0x12000020))
            {
                if (WorkModule(0x10, 0x21000010))
                {
                    WorkModule(0x11, 0x21000011);
                }
            }
            else if (WorkModule(0x10, 0x21000010))
            {
                var1 = ControlModuleF(0x4);
                var2 = WorkModuleF(0, 0x2000072);
                if (var1 > var2)
                {
                    if (global32 >= WorkModuleF(0, 0x200001f))
                    {
                        WorkModule(0x11, 0x2100000d);
                    }
                }
                else if (var1 > -var2 && global48 * PostureModuleF(0) >= 0)
                {
                    WorkModule(0x11, 0x2100000d);
                }
                else
                {
                    WorkModule(0x11, 0x2100000e);
                }
            }
        }
        else
        {
            WorkModule(0x11, 0x21000010);
        }
        if (WorkModule(0x6, 0x11000002) > 0)
        {
            WorkModule(0xa, 0x11000002);
        }
        if (WorkModule(0x6, 0x11000002) <= 0)
        {
            WorkModule(0x11, 0x2100000f);
        }
    }
}

void func_199()
{
    int var0;
    if (global4 == 0x74)
    {
        if (GroundModule(0x2722, 0x8))
        {
            func_20(0);
            func_16(0, 0);
        }
    }
    else if (global4 == 0x74 || global4 == 0x73 || global4 == 0x75 || global4 == 0x76 || global4 == 0x77 || global4 == 0x78)
    {
        if (GroundModule(0x2724))
        {
            var0 = 0;
            if (KineticModule(0x9, 0))
            {
                if (MotionModuleF(0x8) >= 0.30000001192092896f && MotionModuleF(0x7) >= -0.029999999329447746f)
                {
                    var0 = 0x1;
                }
            }
            if (var0)
            {
                KineticModule(0xa, 0);
                GroundModule(0x2717, 0xe, 0);
                func_20(0);
                GroundModule(0x2710, 0x2);
                GroundModule(0x3);
                GroundModule(0x13);
                WorkModule(0x11, 0x21000012);
            }
        }
        else if (global18 == 0)
        {
            if (GroundModule(0x9) == 0x4)
            {
                KineticModule(0xa, 0);
                GroundModule(0x2717, 0xe, 0);
                GroundModule(0x2710, 0x2);
                WorkModule(0x11, 0x21000012);
            }
        }
        else if (global18 == 0x1)
        {
            func_20(0x2);
            func_16(0xe, 0);
        }
    }
}

void func_200(int arg0)
{
    if (WorkModule(0x10, 0x20000002))
    {
        WorkModule(0x7, WorkModule(0x6, 0x12000073), 0x10000003);
        HitModule(0x2, 0);
    }
    WorkModule(0x2711, 0x20000002);
    if (arg0)
    {
        WorkModule(0x12, 0x20000002);
        GroundModule(0x13);
        HitModule(0x2, 0);
    }
}

void func_201()
{
    func_200(func_202(global6));
}

int func_202(int arg0)
{
    if (arg0 == 0x73 || arg0 == 0x74 || arg0 == 0x75 || arg0 == 0x76 || arg0 == 0x77 || arg0 == 0x78)
    {
        return 0;
    }
    return 0x1;
}

void func_203()
{
    gm_bomb_clear(); // v15: a ledge grab empties the explosion charge
    KineticModule(0xe, 0x5, 0, 0, 0, 0, 0, 0);
    func_204(0x103);
}

void func_204(int arg0)
{
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    if (GroundModule(0x2724))
    {
        BattleObject(0x6f);
        var1 = ModelModuleF(0, 0x3);
        var2 = ModelModuleF(0x1, 0x3);
        var3 = GroundModuleF(0x7);
        var3 = -var3;
        PostureModule(0, var3);
        GroundModule(0x2717, 0xe, 0x1);
        func_22(arg0, 0, 1.0f);
        MotionModule(0x4, 0);
        PostureModule(0x2);
        var4 = ModelModuleF(0x3, 0x3, var1);
        var5 = ModelModuleF(0x4, 0x3, var2);
        var6 = PostureModuleF(0x3);
        PostureModule(0x3, var4, var5, var6);
        GroundModule(0x2717, 0xe, 0x1);
        GroundModule(0x11);
        WorkModule(0x2711, 0x2100000b);
        BattleObject(0x55, 0x1, 0x1b);
    }
}

void func_205()
{
    WorkModule(0xa, 0x11000002);
}

void func_206()
{
    if (func_202(global6))
    {
        GroundModule(0x13);
        WorkModule(0x7, WorkModule(0x6, 0x12000073), 0x10000003);
        GroundModule(0x13);
    }
    PostureModule(0x4, 0, 0, 0);
}

void func_207()
{
    
}

void func_208()
{
    
}

void func_209()
{
    
}

void func_210(int arg0)
{
    float var1;
    float var2;
    float var3;
    if (StageData(0x10) > 10.0f)
    {
        return;
    }
    var1 = func_13(arg0);
    if (var1 > 0)
    {
        var2 = 1.0f - (var1 - 0) / 340.0f;
        var3 = (1.0f - 0.5f) * var2 + 0.5f;
        if (var3 > 1.0f)
        {
            var3 = 1.0f;
        }
        PostureModule(0x2713, var3);
    }
}

int func_211()
{
    StatusModule(0x5, 0x5, 0x33, 0, 0, 0, 0, 0, 0, 0x100);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x3e2, 0, 0);
    return 0;
}

int func_212()
{
    StatusModule(0x5, 0x5, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x403e0, 0, 0);
    return 0;
}

void func_213()
{
    func_214();
    func_78(func_215);
}

void func_214()
{
    HitModule(0x2710, 0x3);
    AreaModule(0x2710, 0);
    ItemModule(0x10);
    ShadowModule(0x1);
    BattleObject(0x29);
}

void func_215()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        func_16(0x14c, 0);
        return 0x1;
    }
}

void func_216()
{
    MotionModule(0x1, 0, 0, 0, 0);
    AreaModule(0x2710, 0);
    CameraModule(0x2717, 0);
    HitModule(0x2710, 0x3);
    ItemModule(0xf, 0);
    VisibilityModule(0x2710, 0);
    BattleObject(0x29);
    ShadowModule(0x1);
    PhysicsModule(0x1);
    BattleObject(0x68, 0);
    func_78(func_217);
}

void func_217()
{
    
}

void func_218()
{
    
}

void func_219()
{
    CameraModule(0x2717, 0x1);
    HitModule(0x2710, 0);
    VisibilityModule(0x2710, 0x1);
    EffectModule(0x2733, 0, 0);
}

void func_220()
{
    int var0;
    int var1;
    int var2;
    float var3;
    float var4;
    int var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    float var12;
    float var13;
    float var14;
    float var15;
    int var16;
    float var17;
    int var18;
    int var19;
    int var20;
    int var21;
    float var22;
    int var23;
    int var24;
    int var25;
    int var26;
    int var27;
    float var28;
    int var29;
    float var30;
    float var31;
    int var32;
    float var33;
    float var34;
    float var35;
    float var36;
    float var37;
    float var38;
    float var39;
    float var40;
    float var41;
    float var42;
    float var43;
    int var44;
    int var45;
    float var46;
    float var47;
    float var48;
    int var49;
    float var50;
    float var51;
    float var52;
    float var53;
    int var54;
    int var55;
    float var56;
    float var57;
    float var58;
    float var59;
    int var60;
    int var61;
    float var62;
    float var63;
    float var64;
    float var65;
    float var66;
    float var67;
    float var68;
    float var69;
    float var70;
    float var71;
    float var72;
    float var73;
    float var74;
    float var75;
    float var76;
    float var77;
    float var78;
    float var79;
    gm_bomb_clear(); // v15: a KO (Dead) empties the explosion charge
    WorkModule(0x7, 0, 0x1000002e);
    var0 = WorkModule(0x6, 0x10000000);
    var1 = WorkModule(0x6, 0x1000002d);
    var2 = 0;
    var3 = var4 = 0;
    var5 = WorkModule(0x10, 0x2000001a);
    if (var5 == 0x1)
    {
        var6 = WorkModuleF(0, 0x2c);
        var7 = WorkModuleF(0, 0x2d);
        var8 = WorkModuleF(0, 0x2e);
    }
    else
    {
        var6 = ModelModuleF(0, 0x3);
        var7 = ModelModuleF(0x1, 0x3);
        var8 = ModelModuleF(0x2, 0x3);
    }
    WorkModule(0x7, 0xffffffff, 0x11000008);
    WorkModule(0x7, 0xffffffff, 0x11000009);
    if (var5)
    {
        var9 = StageData(0x2);
        var10 = StageData(0x3);
        var11 = StageData(0);
        var12 = StageData(0x1);
        var13 = var6;
        var14 = var7;
        var13 = StageData(0x14, var6, var7, 0x1000010);
        var14 = WorkModuleF(0, 0x1000010);
        var15 = WorkModuleF(0, 0x200012c);
        if (sys_7(0x13))
        {
            var15 = 0;
        }
        var16 = GroundModule(0x14, var6, var7, var8, 0, var15);
        if (var16 == 0xffffffff)
        {
            if (var1 != 0xffffffff)
            {
                if (var1 == 0)
                {
                    var14 = var9 + 0.009999999776482582f;
                }
                else if (var1 == 0x1)
                {
                    var14 = var10 - 0.009999999776482582f;
                }
                else if (var1 == 0x2)
                {
                    var13 = var11 - 0.009999999776482582f;
                }
                else if (var1 == 0x3)
                {
                    var13 = var12 + 0.009999999776482582f;
                }
                var6 = StageData(0x15, var13, var14, 0x1000010);
                var7 = WorkModuleF(0, 0x1000010);
                var16 = GroundModule(0x14, var6, var7, var8, 0, WorkModuleF(0, 0x200012c));
            }
        }
        if (var16 == 0x2)
        {
            if (var14 > var9)
            {
                var14 = var9;
            }
            if (var14 < var10)
            {
                var14 = var10;
            }
            var13 = var11 - 0.009999999776482582f;
            var3 = 50.0f;
            var6 = StageData(0x15, var13, var14, 0x1000010);
            var7 = WorkModuleF(0, 0x1000010);
            func_226(var6, var7, var8, 0, 0x1);
        }
        else if (var16 == 0x3)
        {
            if (var14 > var9)
            {
                var14 = var9;
            }
            if (var14 < var10)
            {
                var14 = var10;
            }
            var13 = var12 + 0.009999999776482582f;
            var3 = -50.0f;
            var6 = StageData(0x15, var13, var14, 0x1000010);
            var7 = WorkModuleF(0, 0x1000010);
            var17 = 180.0f * M_PI / (float)0xb4;
            func_226(var6, var7, var8, var17, 0x1);
        }
        else if (var16 == 0x1)
        {
            if (var13 > var12)
            {
                var13 = var12;
            }
            if (var13 < var11)
            {
                var13 = var11;
            }
            var14 = var10 - 0.009999999776482582f;
            var4 = 70.0f;
            var6 = StageData(0x15, var13, var14, 0x1000010);
            var7 = WorkModuleF(0, 0x1000010);
            var17 = 90.0f * M_PI / (float)0xb4;
            func_226(var6, var7, var8, var17, 0x1);
        }
        else if (var16 == 0)
        {
            if (var13 > var12)
            {
                var13 = var12;
            }
            if (var13 < var11)
            {
                var13 = var11;
            }
            var14 = var9 + 0.009999999776482582f;
            var4 = -60.0f;
            var6 = StageData(0x15, var13, var14, 0x1000010);
            var7 = WorkModuleF(0, 0x1000010);
            if (sys_7(0x11) == 0 && WorkModule(0x10, 0x20000027) == 0)
            {
                if (sys_7(0x12) == 0)
                {
                    var2 = 0;
                }
                else
                {
                    var2 = 0x1;
                }
            }
            else
            {
                var2 = 0x1;
            }
            var18 = 0;
            var19 = sys_7(0x7);
            var20 = FighterUtil(0x15);
            var21 = FighterUtil(0x16);
            if (var21 >= randi(0, 0x64) + 0x1)
            {
                var18 = 0x1;
            }
            if (sys_7(0x8) == 0x3)
            {
                var18 = 0x1;
            }
            if (WorkModule(0x10, 0x2000005b))
            {
                var18 = 0;
            }
            if (FighterUtil(0x13) == 0xffffffff)
            {
                var18 = 0;
            }
            if (var18)
            {
                if (var19 <= 0)
                {
                    var22 = WorkModuleF(0, 0x3000131);
                    var23 = FighterUtil(0x11);
                    WorkModule(0, var22 + 0, 0x100000f);
                    WorkModule(0x7, var23, 0x1100000a);
                }
                else if (FighterUtil(0x12))
                {
                    var23 = FighterUtil(0x11);
                    var24 = WorkModule(0x6, 0x1100000a);
                    if (var23 != var24)
                    {
                        var18 = 0;
                    }
                }
                else
                {
                    var18 = 0;
                }
            }
            if (var18)
            {
                var2 = 0x2;
            }
            else if (var20 >= randi(0, 0x64) + 0x1)
            {
                var2 = 0x1;
            }
            if (sys_7(0x9) == 0)
            {
                if (var2 == 0x2)
                {
                    var2 = 0;
                }
            }
            if (sys_7(0xa) == 0)
            {
                if (var2 == 0x1)
                {
                    var2 = 0;
                }
            }
            if (sys_7(0x4))
            {
                var2 = 0;
            }
            if (global5 == 0x124)
            {
                var2 = 0;
            }
            if (WorkModule(0x10, 0x20000061) && sys_7(0x8) == 0)
            {
                var2 = 0;
                WorkModule(0x2711, 0x20000061);
            }
            if (WorkModule(0x10, 0x20000062))
            {
                var2 = 0;
                WorkModule(0x2711, 0x20000062);
            }
            if (sys_7(0x8) == 0x1)
            {
                var2 = 0;
            }
            else if (sys_7(0x8) == 0x2)
            {
                var2 = 0x1;
            }
            var17 = 270.0f * M_PI / (float)0xb4;
            func_226(var6, var7, var8, var17, 0x1);
        }
    }
    else if (var1 == 0x6)
    {
        func_226(var6, var7, var8, var17, 0x1);
    }
    WorkModule(0x7, var2, 0x1000002e);
    if (var2 == 0)
    {
        CameraModule(0x2, 0);
        VisibilityModule(0x2710, 0);
        func_22(0, 0, 1.0f);
        SoundModule(0x2718, 0x47);
        var25 = 0x47;
        if (global1 == 0x32)
        {
            var25 = 0x23d00a0;
        }
        SoundModule(0x2710, var25, 0x1, 0x1, 0x1);
        var26 = WorkModule(0x6, 0x1300004c);
        var27 = SoundModule(0x2727, 0);
        if (var26 != 0 && randi(0, var26) == 0)
        {
            var27 = SoundModule(0x2727, 0x1);
        }
        SoundModule(0x2710, var27, 0x1, 0x1, 0x1);
        if (sys_7(0xf))
        {
            CameraModule(0x3, 0x6);
        }
        else
        {
            CameraModule(0x3, 0x5);
        }
        func_225();
        if (var5)
        {
            var28 = WorkModuleF(0, 0x200012c);
            var29 = EffectModule(0x1e, var6, var7, var8, var28);
            var30 = EffectModuleF(0, var6, var7, var8, var28);
            var31 = 1.0f;
            if (var29 == 0x1)
            {
                var31 = WorkModuleF(0, 0x200012d);
            }
            EffectModule(0x3, 0x1000016, var6, var7, var8, 0, 0, M_PI * var30, var31 * 1.0f, 0, FighterUtil(0x8));
            if (global1 == 0x32)
            {
                var3 = 70.0f * MathF(0x5, -3.1415927410125732f * var30);
                var4 = 70.0f * MathF(0x4, -3.1415927410125732f * var30);
                var32 = WorkModule(0x6, 0x1000003c);
                if (var32 < 0)
                {
                    var32 = 0;
                }
                else if (var32 > 0x7)
                {
                    var32 = 0x7;
                }
                EffectModule(0x3, 0x3320028 + var32, var6 + var3, var7 + var4, var8, 0, 0, 0, var31 * 1.0f, 0, 0xffffffff);
            }
            var33 = MathF(0x5, M_PI * var30);
            var34 = MathF(0x4, M_PI * var30);
            var35 = var33;
            var36 = -var34 * 16.0f / 9.0f;
            var37 = -var33;
            var38 = var34 * 16.0f / 9.0f;
            var39 = 0.5f;
            var40 = 1.5f;
            var41 = 0.5f;
            var42 = 1.5f;
            if (var30 > 0.4000000059604645f && var30 < 0.6000000238418579f || var30 > 1.399999976158142f && var30 < 1.600000023841858f)
            {
                var35 = -1.0f;
                var36 = 0;
                var37 = 1.0f;
                var38 = 0;
                var39 *= 9.0f / 16.0f;
                var40 *= 9.0f / 16.0f;
                var41 *= 9.0f / 16.0f;
                var42 *= 9.0f / 16.0f;
            }
            EffectModule(0x2735, 0, var35, var36, var37, var38, var39, var40, var41, var42, 0x1, 0x2);
            var43 = PostureModuleF(0);
            var44 = WorkModule(0x6, 0x1200012b) + 0x8;
            CameraModule(0x271e, var0, var43, var44);
            CameraModule(0x2, 0);
        }
        else
        {
            var45 = WorkModule(0x6, 0x130000cb);
            var46 = ModelModuleF(0, var45);
            var47 = ModelModuleF(0x1, var45);
            var48 = ModelModuleF(0x2, var45);
            EffectModule(0x3, 0x10000ae, var46, var47, var48, 0, 0, 0, 1.0f, 0, 0xffffffff);
            BattleObject(0x7f);
            if (global1 == 0x32)
            {
                var32 = WorkModule(0x6, 0x1000003c);
                if (var32 < 0)
                {
                    var32 = 0;
                }
                else if (var32 > 0x7)
                {
                    var32 = 0x7;
                }
                EffectModule(0x3, 0x3320028 + var32, var46, var47, var48, 0, 0, 0, 1.0f, 0, 0xffffffff);
            }
        }
    }
    else if (var2 == 0x1)
    {
        WorkModule(0x7, WorkModule(0x6, 0x12000130), 0x11000003);
        WorkModule(0x7, 0, 0x11000002);
        var27 = SoundModule(0x2727, 0x2);
        SoundModule(0x2710, var27, 0x1, 0x1, 0x1);
        if (var49 == 0xc5)
        {
            WorkModule(0x2710, 0x2100000e);
            ControlModule(0x19, 0x2, 0, 0, 0x3);
        }
        else
        {
            func_22(0x2e, 0, 1.0f);
        }
        WorkModule(0x2710, 0x2000001f);
        WorkModule(0x7, 0, 0x10000021);
        var50 = (StageData(0xc) * WorkModuleF(0, 0x2000134) - PostureModuleF(0x2)) / (float)WorkModule(0x6, 0x12000131);
        WorkModule(0, var50 + 0, 0x1000007);
        var51 = WorkModuleF(0, 0x2000133) / (float)WorkModule(0x6, 0x12000131);
        WorkModule(0, var51 + 0, 0x1000008);
        WorkModule(0, PostureModuleF(0x7) + 0, 0x1000011);
    }
    else if (var2 == 0x2)
    {
        WorkModule(0x7, WorkModule(0x6, 0x12000137), 0x11000003);
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x2710, 0x2100000f);
        if (var49 == 0xc5)
        {
            WorkModule(0x2710, 0x2100000e);
            ControlModule(0x19, 0x2, 0, 0, 0x3);
        }
        else
        {
            func_22(0x2e, 0, 1.0f);
        }
        var52 = 0;
        var53 = 0;
        var54 = WorkModule(0x6, 0x11000008);
        if (var54 == 0)
        {
            var52 = -10.0f;
        }
        else if (var54 == 0x1)
        {
            var52 = 0;
        }
        else if (var54 == 0x2)
        {
            var52 = 10.0f;
        }
        var55 = 0xb4;
        var56 = (float)(randi(0, var55 * 0x2) - var55);
        var57 = WorkModuleF(0, 0x300012f) - 90.0f;
        var58 = WorkModuleF(0, 0x3000130) - 90.0f;
        var59 = var58 - var57;
        var60 = (int)(var59 / ((float)0x3 + 0));
        var61 = FighterUtil(0x14);
        if (var61 == 0)
        {
            var56 = var57 + (float)randi(0, var60) + 0;
        }
        else if (var61 == 0x1)
        {
            var56 = var57 + (float)(var60 * 0x1) + (float)randi(0, var60) + 0;
        }
        else if (var61 == 0x2)
        {
            var56 = var57 + (float)(var60 * 0x2) + (float)randi(0, var60) + 0;
        }
        WorkModule(0, var56 + 0, 0x100000e);
        var62 = ModelModuleF(0, 0);
        var63 = ModelModuleF(0x1, 0);
        var64 = ModelModuleF(0, 0x2);
        var65 = ModelModuleF(0x1, 0x2);
        var66 = MathF(0x3, var62 - var64, var63 - var65, 0);
        var67 = var66;
        var68 = var66;
        var67 -= WorkModuleF(0, 0x300012e);
        var68 -= WorkModuleF(0, 0x300012e);
        var53 -= MathF(0x4, var56 * M_PI / (float)0xb4) * var68;
        var53 += WorkModuleF(0, 0x3000132);
        var69 = WorkModuleF(0, 0x100000f);
        var70 = var52 + WorkModuleF(0, 0x200013c);
        var71 = var53 + WorkModuleF(0, 0x200013d);
        var72 = WorkModuleF(0, 0x200013e);
        WorkModule(0, var70 + 0, 0x100000a);
        WorkModule(0, var71 + 0, 0x100000b);
        WorkModule(0, var72 + 0, 0x100000c);
        var73 = var52;
        var74 = var53;
        var75 = -30.0f - var69;
        var76 = (float)WorkModule(0x6, 0x12000138);
        printf("*****************************$FL_end_x:%f\n*******************************", var73);
        var77 = (var73 - var70) / var76;
        var78 = (var74 - var71) / var76;
        var79 = (var75 - var72) / var76;
        WorkModule(0, var77 + 0, 0x1000006);
        WorkModule(0, var78 + 0, 0x1000007);
        WorkModule(0, var79 + 0, 0x1000008);
        func_22(0xfa, 0, 0);
        MotionModule(0x1b, 0);
        MotionModule(0x4, 0);
        MotionModule(0x2713, 0);
        CameraModule(0x2, 0);
        BattleObject(0x68, 0x1, 0.25f, 0.25f, 0.25f, 0.25f);
        BattleObject(0x83, 0x1);
    }
    WorkModule(0x7, 0, 0x11000006);
}

void func_221()
{
    int var0;
    int var1;
    int var2;
    int var3;
    float var4;
    float var5;
    float var6;
    float var7;
    int var8;
    float var9;
    float var10;
    float var11;
    float var12;
    float var13;
    float var14;
    float var15;
    float var16;
    float var17;
    var0 = WorkModule(0x6, 0x11000006);
    var1 = WorkModule(0x6, 0x1000002e);
    if (var0 == 0)
    {
        if (var1 == 0)
        {
            var0 = func_222();
        }
        else if (var1 == 0x1)
        {
            var2 = WorkModule(0x6, 0x11000002);
            if (var2 == 0)
            {
                var3 = WorkModule(0x6, 0x11000003);
                var3++;
                WorkModule(0x7, var3, 0x11000003);
                if (var3 > WorkModule(0x6, 0x12000131))
                {
                    var4 = PostureModuleF(0x1);
                    var5 = PostureModuleF(0x2);
                    var6 = PostureModuleF(0x3);
                    WorkModule(0x7, 0x1, 0x11000002);
                    EffectModule(0x3, 0x1000069, var4, var5, var6, 0, 0, 0, WorkModuleF(0, 0x3000031), 0, 0);
                    SoundModule(0x2710, 0x58, 0, 0x1, 0x1);
                    var0 = func_222();
                }
                else
                {
                    var4 = PostureModuleF(0x1);
                    var5 = PostureModuleF(0x2);
                    var6 = PostureModuleF(0x3);
                    var5 += WorkModuleF(0, 0x1000007);
                    var6 += WorkModuleF(0, 0x1000008);
                    PostureModule(0x3, var4, var5, var6);
                    func_210(var6);
                    if (WorkModule(0x10, 0x2100000e))
                    {
                        var7 = WorkModuleF(0, 0x1000009);
                        var7 += WorkModuleF(0, 0x2000135);
                        WorkModule(0, var7 + 0, 0x1000009);
                        FighterUtil(0x6, var7);
                    }
                }
            }
        }
        else if (var1 == 0x2)
        {
            var3 = WorkModule(0x6, 0x11000003);
            var3++;
            WorkModule(0x7, var3, 0x11000003);
            if (WorkModule(0x10, 0x2100000e))
            {
                var7 = WorkModuleF(0, 0x1000009);
                var7 += WorkModuleF(0, 0x2000146);
                WorkModule(0, var7 + 0, 0x1000009);
                FighterUtil(0x6, var7);
            }
            var2 = WorkModule(0x6, 0x11000002);
            if (var2 == 0)
            {
                var8 = WorkModule(0x6, 0x12000138);
                if (var3 > var8)
                {
                    WorkModule(0x7, 0, 0x11000003);
                    WorkModule(0x7, 0x1, 0x11000002);
                    var9 = WorkModuleF(0, 0x100000a);
                    var10 = WorkModuleF(0, 0x100000b);
                    var11 = WorkModuleF(0, 0x100000c);
                    var11 *= 30.0f / StageData(0x10);
                    var4 = StageData(0x4, var9, var10, var11);
                    var5 = StageData(0x5, var9, var10, var11);
                    var6 = StageData(0x6, var9, var10, var11);
                    EffectModule(0x2732, 0x1, 0, 10.0f, 10.0f, var4, var5, var6, 0, 0);
                    CameraModule(0x3, 0x6);
                    func_225();
                    var4 = PostureModuleF(0x1);
                    var5 = PostureModuleF(0x2);
                    var6 = PostureModuleF(0x3);
                    var12 = 90.0f * M_PI / (float)0xb4;
                    func_226(var4, var5, var6, var12, 0);
                    SoundModule(0x2710, 0x143, 0x1, 0x1, 0x1);
                    func_22(0xfa, 0, 1.0f);
                    MotionModule(0x1b, 0);
                    FighterUtil(0x17);
                }
                else
                {
                    var13 = WorkModuleF(0, 0x100000a) + WorkModuleF(0, 0x1000006);
                    var14 = WorkModuleF(0, 0x100000b) + WorkModuleF(0, 0x1000007);
                    var15 = WorkModuleF(0, 0x100000c) + WorkModuleF(0, 0x1000008);
                    WorkModule(0, var13 + 0, 0x100000a);
                    WorkModule(0, var14 + 0, 0x100000b);
                    WorkModule(0, var15 + 0, 0x100000c);
                }
            }
            else if (var2 == 0x1)
            {
                if (var3 > 0x14)
                {
                    WorkModule(0x7, 0x2, 0x11000002);
                    WorkModule(0x7, 0, 0x11000003);
                    WorkModule(0, 0 + 0, 0x1000006);
                    WorkModule(0, WorkModuleF(0, 0x2000142) + 0, 0x1000007);
                    WorkModule(0, WorkModuleF(0, 0x2000145) + 0, 0x1000008);
                    WorkModule(0, 0 + 0, 0x1000007);
                    if (sys_7(0x5) == 0)
                    {
                        CameraModule(0x2721, 0x1);
                    }
                }
            }
            else if (var2 == 0x2)
            {
                if (var3 > 0x50)
                {
                    WorkModule(0x7, 0x3, 0x11000002);
                    WorkModule(0x7, 0, 0x11000003);
                    SoundModule(0x2710, 0x47, 0, 0x1, 0x1);
                    if (sys_7(0xf))
                    {
                        CameraModule(0x3, 0x6);
                    }
                    else
                    {
                        CameraModule(0x3, 0x5);
                    }
                    ControlModule(0x2714, 0xe, 0);
                    var0 = func_222();
                }
                else
                {
                    var16 = WorkModuleF(0, 0x1000007);
                    var17 = sys_35(0, var16, 0.03999999910593033f, WorkModuleF(0, 0x2000144), WorkModuleF(0, 0x300001a));
                    var16 += var17;
                    WorkModule(0, var16 + 0, 0x1000006);
                    var13 = WorkModuleF(0, 0x100000a);
                    var14 = WorkModuleF(0, 0x100000b) - var16;
                    var15 = WorkModuleF(0, 0x100000c);
                    WorkModule(0, var13 + 0, 0x100000a);
                    WorkModule(0, var14 + 0, 0x100000b);
                    WorkModule(0, var15 + 0, 0x100000c);
                    WorkModule(0, var16 + 0, 0x1000007);
                }
            }
        }
    }
    WorkModule(0x7, var0, 0x11000006);
    if (var0 == 0x2)
    {
        WorkModule(0x2710, 0x2100000d);
        if (sys_7(0x5) == 0)
        {
            if (sys_7(0x7) == 0)
            {
                CameraModule(0x2721, 0);
            }
        }
    }
}

int func_222()
{
    return 0x2;
}

void func_223()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    int var9;
    int var10;
    int var11;
    int var12;
    int var13;
    float var14;
    float var15;
    if (WorkModule(0x10, 0x2100000f))
    {
        var0 = WorkModuleF(0, 0x100000a);
        var1 = WorkModuleF(0, 0x100000b);
        var2 = WorkModuleF(0, 0x100000c);
        var2 *= 30.0f / StageData(0x10);
        var3 = StageData(0x4, var0, var1, var2);
        var4 = StageData(0x5, var0, var1, var2);
        var5 = StageData(0x6, var0, var1, var2);
        ModelModule(0x7, 0, var3, var4, var5);
        var6 = StageData(0x7);
        var7 = StageData(0x8);
        var8 = StageData(0x9);
        if (PostureModuleF(0) < 0)
        {
            var7 += 90.0f;
        }
        else
        {
            var7 -= 90.0f;
        }
        var9 = WorkModule(0x6, 0x11000006);
        var10 = WorkModule(0x6, 0x1000002e);
        var11 = WorkModule(0x6, 0x11000003);
        var12 = WorkModule(0x6, 0x11000002);
        var13 = WorkModule(0x6, 0x12000138);
        if (var9 == 0 && var10 == 0x2 && var12 == 0 && var11 <= var13)
        {
            var14 = WorkModuleF(0, 0x100000d);
            var15 = sys_8(0x2) * SlowModuleF(0);
            var14 += WorkModuleF(0, 0x2000310) * var15;
            WorkModule(0, var14 + 0, 0x100000d);
            var6 += var14;
        }
        var8 += WorkModuleF(0, 0x100000e);
        PostureModule(0x4, var6, var7, var8);
        if (var9 == 0 && var10 == 0x2)
        {
            if (var12 == 0)
            {
                
            }
            else if (var12 == 0x1)
            {
                EffectModule(0x2734, 0x1, 10.0f, 10.0f, var3, var4, var5, 0);
            }
        }
    }
}

void func_224()
{
    int var0;
    int var1;
    int var2;
    var0 = WorkModule(0x6, 0x11000005);
    if (var0 != 0)
    {
        EffectModule(0x6, var0);
        WorkModule(0x7, 0, 0x11000005);
    }
    var1 = WorkModule(0x6, 0x1000002e);
    var2 = (int)0;
    if (var1 == 0)
    {
        var2 = WorkModule(0x6, 0x1200012b);
    }
    else if (var1 == 0x1)
    {
        var2 = WorkModule(0x6, 0x1200012b);
    }
    else if (var1 == 0x2)
    {
        var2 = WorkModule(0x6, 0x1200013b);
    }
    WorkModule(0x7, var2, 0x1000002f);
    WorkModule(0x11, 0x20000000);
    if (var1 == 0x2)
    {
        BattleObject(0x83, 0);
    }
    else if (var1 == 0x1)
    {
        PostureModule(0x2713, WorkModuleF(0, 0x1000011));
    }
}

void func_225()
{
    FighterUtil(0x1c);
}

void func_226(int arg0, int arg1, int arg2, int arg3, int arg4)
{
    FighterUtil(0x1a, arg0, arg1, arg2, arg3, arg4);
}

int func_227()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x403e2, 0, 0);
    return 0;
}

void func_228()
{
    func_230();
    func_78(func_229);
}

void func_229()
{
    if (func_231())
    {
        return;
    }
    func_681();
    if (func_41())
    {
        return 0x1;
    }
    func_240();
}

void func_230()
{
    CameraModule(0x2719);
    BattleObject(0xa, 0x1);
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0x1);
    BattleObject(0x29);
    MotionModule(0x1, 0, 0, 1.0f, 0);
    if (!StopModule(0x1))
    {
        func_232();
    }
    global16 = func_232;
}

void func_231()
{
    if (WorkModule(0x6, 0x11000004) > WorkModule(0x6, 0x12000148))
    {
        func_16(0xe, 0);
        return 0x1;
    }
}

void func_232()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        WorkModule(0x9, 0x11000004);
        if (global32 <= WorkModuleF(0, 0x200001a))
        {
            func_16(0xe, 0x1);
            return 0x1;
        }
        if (func_88() <= WorkModuleF(0, 0x2000006))
        {
            func_16(0xe, 0x1);
            return 0x1;
        }
        if (func_84() >= WorkModuleF(0, 0x2000001))
        {
            func_16(0xe, 0x1);
            return 0x1;
        }
        if (!WorkModule(0x10, 0x2100000e))
        {
            func_40();
            BattleObject(0xc, 0x1);
            WorkModule(0x11, 0x2100000e);
        }
    }
}

void func_233()
{
    
}

void func_234()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    int var6;
    int var7;
    float var8;
    int var9;
    gm_bomb_clear(); // v15: the respawn platform (Rebirth): the explosion charge empty
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    var2 = PostureModuleF(0x3);
    var3 = var0;
    var4 = var1;
    var5 = var2;
    var6 = WorkModule(0x6, 0x10000000);
    if (WorkModule(0x10, 0x20000027))
    {
        
    }
    else if (WorkModule(0x10, 0x20000021))
    {
        
    }
    else
    {
        var7 = WorkModule(0x6, 0x12000147);
        CameraModule(0x2, 0);
        var0 = var0 + 0;
        var1 = var1 + 100.0f;
        var2 = 0;
        PostureModule(0x3, var0, var1, var2);
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x7, var7, 0x11000003);
        WorkModule(0, var0, 0x1000006);
        WorkModule(0, var1, 0x1000007);
        WorkModule(0, var3, 0x1000008);
        WorkModule(0, var4, 0x1000009);
        WorkModule(0x11, 0x20000001);
        if (!WorkModule(0x10, 0x20000033))
        {
            var8 = PostureModuleF(0);
            var9 = (int)0;
            CameraModule(0x271f, var6, var3, var4 + (float)var9, var5, var8, var7, 0.09399999678134918f);
            func_237(var0, var1, var2);
        }
        func_236(var6);
        GroundModule(0x1c, 0);
    }
    HitModule(0, 0x3);
    BattleObject(0x79, 0, 0x8);
}

void func_235()
{
    printf("status_Rebirth sub_end_move");
    WorkModule(0x11, 0x2100000d);
    WorkModule(0x12, 0x20000001);
    GroundModule(0x2710, 0x5);
    CameraModule(0x2, 0x1);
}

void func_236(int arg0)
{
    
}

void func_237(int arg0, int arg1, int arg2)
{
    float var3;
    int var4;
    var3 = WorkModuleF(0, 0x3000062);
    var4 = EffectModule(0x3, 0x1000061, arg0, arg1, arg2, 0, 0, 0, var3, 0, 0xffffffff);
    WorkModule(0x7, var4, 0x11000005);
}

void func_238(int arg0, int arg1, int arg2)
{
    int var3;
    var3 = WorkModule(0x6, 0x11000005);
    if (var3 != 0)
    {
        EffectModule(0x17, var3, arg0, arg1, arg2);
    }
}

void func_239()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000005);
    if (var0 != 0)
    {
        EffectModule(0x6, var0);
        WorkModule(0x7, 0, 0x11000005);
    }
}

void func_240()
{
    if (!global3)
    {
        func_242();
    }
}

void func_241()
{
    int var0;
    int var1;
    if (!WorkModule(0x10, 0x21000011) && global9 > 1.0f)
    {
        printf("sub_rebirth_uniq_process_exec_status FIGHTER_EFFECT_KIND_REBIRTH");
        EffectModule(0x1f, 0x21, 0);
        WorkModule(0x2710, 0x21000011);
    }
    if (!WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x11000002);
        var1 = WorkModule(0x6, 0x11000003);
        var0++;
        WorkModule(0x7, var0, 0x11000002);
        if (var0 > var1)
        {
            func_235();
            FighterUtil(0xe);
        }
        else if (!WorkModule(0x10, 0x21000010))
        {
            FighterUtil(0xf, WorkModuleF(0, 0x1000006), WorkModuleF(0, 0x1000007), 0, WorkModuleF(0, 0x1000008), WorkModuleF(0, 0x1000009), 0, var0, var1);
        }
    }
    else
    {
        FighterUtil(0xe);
    }
}

void func_242()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    if (!WorkModule(0x10, 0x2100000d))
    {
        if (!WorkModule(0x10, 0x2100000f))
        {
            var0 = WorkModule(0x6, 0x11000002);
            var1 = WorkModule(0x6, 0x11000003);
            if (var0 > var1 / 0x2)
            {
                BattleObject(0x31);
                BattleObject(0x54);
                WorkModule(0x11, 0x2100000f);
            }
        }
    }
    if (!WorkModule(0x10, 0x20000033))
    {
        var2 = PostureModuleF(0x1);
        var3 = PostureModuleF(0x2);
        var4 = PostureModuleF(0x3);
        func_238(var2, var3, var4);
    }
}

void func_243()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x10000000);
    func_239();
    WorkModule(0x12, 0x20000001);
    if (!WorkModule(0x10, 0x20000027))
    {
        var1 = (int)((float)WorkModule(0x6, 0x12000149) * WorkModuleF(0, 0x30000fd));
        HitModule(0x1, var1, 0);
    }
    CameraModule(0x2, 0x1);
    FighterUtil(0x19, 0);
}

int func_244()
{
    StatusModule(0x5, 0, 0xf, 0x9, 0, 0x1, 2.0f, 0x40, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0, 0x1, 0);
    return 0;
}

int func_245()
{
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x52, 0, 0x4, 0x80);
    return 0;
}

int func_246()
{
    int var0;
    var0 = 0x1062;
    if (BattleObject(0x89) == 0)
    {
        var0 = 0x62;
    }
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, var0, 0, 0x2, 0x40);
    return 0;
}

int func_247()
{
    int var0;
    var0 = 0x1092;
    if (BattleObject(0x89) == 0)
    {
        var0 = 0x92;
    }
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, var0, 0, 0x2, 0x40);
    if (global48 < -0.12f && PostureModuleF(0) == 1.0f || global48 > 0.12f && PostureModuleF(0) == -1.0f)
    {
        PostureModule(0x2710); // reverse facing direction (universal: reverse tilts) (universal mechanics)
    }
    return 0;
}

int func_248()
{
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x9, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x10a2, 0, 0x2, 0x40);
    if (global48 < -0.12f && PostureModuleF(0) == 1.0f || global48 > 0.12f && PostureModuleF(0) == -1.0f)
    {
        PostureModule(0x2710); // reverse facing direction (universal: reverse tilts) (universal mechanics)
    }
    return 0;
}

int func_249()
{
    if (gm_ar_pre(0x1, 0, 0, 0x180, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0x180, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x210b2, 0, 0, 0x800);
    return 0;
}

int func_250()
{
    func_251(0, 0x4, 0x1c0);
    return 0;
}

void func_251(int arg0, int arg1, int arg2)
{
    if (gm_ar_pre(0x1, arg0, arg1, arg2, 0x9c0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200b2, 0, 0, 0);
}

int func_252()
{
    if (gm_ar_pre(0x1, 0x4, 0x4, 0x1c1, 0x860) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200b2, 0, 0x40, 0);
    return 0;
}

int func_253()
{
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0x6, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x210c2, 0, 0, 0x800);
    return 0;
}

int func_254()
{
    func_255(0, 0x4, 0x1c0);
    return 0;
}

int func_255(int arg0, int arg1, int arg2)
{
    if (gm_ar_pre(0x1, arg0, arg1, arg2, 0x9c0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0x6, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200c2, 0, 0, 0);
    return 0;
}

int func_256()
{
    if (gm_ar_pre(0x1, 0x4, 0x4, 0x1c1, 0x860) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200c2, 0, 0x40, 0);
    return 0;
}

int func_257()
{
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x210d2, 0, 0, 0x800);
    return 0;
}

int func_258()
{
    func_259(0, 0x4, 0x1c0);
    return 0;
}

int func_259(int arg0, int arg1, int arg2)
{
    if (gm_ar_pre(0x1, arg0, arg1, arg2, 0x9c0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200d2, 0, 0, 0);
    return 0;
}

int func_260()
{
    if (gm_ar_pre(0x1, 0x4, 0x4, 0x1c1, 0x860) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200d2, 0, 0x40, 0);
    return 0;
}

int func_261()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0, 0x1, 0x2002, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4000, 0x8, 0x100);
    return 0;
}

void func_262()
{
    if (global5 != 0x25)
    {
        WorkModule(0x7, 0, 0x11000006);
    }
    if (ComboModule(0) >= WorkModule(0x6, 0x13000107))
    {
        ComboModule(0x2);
    }
    WorkModule(0x16, 0x1e000053);
}

void func_263()
{
    int var0;
    func_262();
    var0 = WorkModule(0x6, 0x13000106);
    if (!StopModule(0x1))
    {
        func_268();
    }
    global15 = func_268;
    if (var0 == 0)
    {
        if (ControlModule(0x2712, 0) == 0x1 && WorkModule(0x10, 0x21000013) == 0x1)
        {
            WorkModule(0x2710, 0x2100001a);
        }
        if (!StopModule(0x1))
        {
            func_266();
        }
        global16 = func_266;
    }
    else if (var0 == 0x1)
    {
        if (!StopModule(0x1))
        {
            func_267();
        }
        global16 = func_267;
    }
    else if (var0 == 0x2)
    {
        if (!StopModule(0x1))
        {
            func_267();
        }
        global16 = func_267;
    }
    func_78(func_270);
}

void func_264()
{
    if (!global3)
    {
        if (ControlModule(0x2710, 0) || ControlModule(0x2711, 0))
        {
            WorkModule(0x9, 0x11000003);
        }
    }
    else if (ControlModule(0x2726, 0) || ControlModule(0x2727, 0))
    {
        WorkModule(0x9, 0x11000003);
    }
}

void func_265()
{
    if (global38 & 0x1)
    {
        WorkModule(0x2710, 0x21000010);
    }
}

void func_266()
{
    if (ControlModule(0x2712, 0) == 0x1)
    {
        if (WorkModule(0x10, 0x21000013) == 0x1)
        {
            WorkModule(0x2710, 0x2100001a);
            WorkModule(0x2710, 0x2100001e);
        }
    }
    func_265();
}

void func_267()
{
    func_265();
    if (global38 & 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        WorkModule(0x2710, 0x21000012);
    }
    if (ControlModule(0x2712, 0) == 0x1)
    {
        if (AttackModule(0x2727))
        {
            if (WorkModule(0x10, 0x2100000d) == 0x1)
            {
                WorkModule(0x2710, 0x21000012);
            }
        }
        else
        {
            if (WorkModule(0x10, 0x21000013) == 0x1 && WorkModule(0x10, 0x21000019) == 0)
            {
                WorkModule(0x2710, 0x2100001a);
                WorkModule(0x2710, 0x2100001e);
                ComboModule(0x2);
            }
            if (WorkModule(0x10, 0x2100000e) == 0x1)
            {
                WorkModule(0x2710, 0x21000012);
                if (ControlModule(0x2710, 0) == 0x1)
                {
                    WorkModule(0x2710, 0x2100001f);
                }
            }
        }
    }
    else
    {
        WorkModule(0x2710, 0x21000019);
    }
    if (WorkModule(0x10, 0x2100001d) == 0x1 && WorkModule(0x10, 0x21000012) == 0x1 && ComboModule(0) == WorkModule(0x6, 0x13000107))
    {
        WorkModule(0x2710, 0x2100001a);
        ComboModule(0x2);
        if (WorkModule(0x10, 0x2100000e) == 0x1 && WorkModule(0x10, 0x2100001f) == 0)
        {
            WorkModule(0x2710, 0x2100001e);
        }
    }
}

void func_268()
{
    if (StatusModule(0x6))
    {
        func_269();
    }
    else if (gm_jab_one() == 0 && ComboModule(0) < WorkModule(0x6, 0x13000107) && WorkModule(0x10, 0x21000012) == 0x1) // v19
    {
        func_269();
    }
}

void func_269()
{
    int var0;
    int var1;
    int var2;
    int var3;
    ControlModule(0x271b);
    AttackModule(0x2719);
    AttackModule(0x2724);
    CancelModule(0x2711);
    ControlModule(0x271f);
    var0 = WorkModule(0x10, 0x2100000e);
    WorkModule(0x2711, 0x21000012);
    WorkModule(0x2711, 0x21000013);
    WorkModule(0x2711, 0x2100000d);
    WorkModule(0x2711, 0x2100000e);
    WorkModule(0x2711, 0x21000010);
    WorkModule(0x2711, 0x21000019);
    WorkModule(0x2711, 0x2100001a);
    WorkModule(0x2711, 0x21000011);
    ComboModule(0x1, 0);
    var1 = gm_jab_hit(ComboModule(0)); // v19: every jab the first hit (was the combo count: 2 jab 2, 3 jab 3)
    var2 = WorkModule(0x6, 0x13000106);
    if (var1 == 0x1)
    {
        func_22(gm_jab_motion(FighterUtil(0x1e)), 0, 1.0f); // v19: Jab 3's motion (attack13, 0x52)
        if (global1 != 0x34)
        {
            BattleObject(0xd, 0x2, gm_jab_kind(0x1), 0x1); // v19: Jab 3's attack kind (3)
        }
        var3 = 0x1;
        if (WorkModule(0x10, 0x2100001e) && global5 == 0x25)
        {
            var3 = 0;
        }
        if (var3)
        {
            BattleObject(0x1c, 0x5);
        }
    }
    else if (var1 == 0x2)
    {
        func_22(0x51, 0, 1.0f);
        BattleObject(0xd, 0x2, 0x2);
        KineticModule(0x7, 0);
        BattleObject(0xe);
        var3 = 0x1;
        if (var0 && WorkModule(0x10, 0x2100001f) == 0)
        {
            var3 = 0;
        }
        if (var3)
        {
            BattleObject(0x1c, 0x5);
        }
    }
    else if (var1 == 0x3)
    {
        func_22(0x52, 0, 1.0f);
        BattleObject(0xd, 0x2, 0x3);
        BattleObject(0xe);
        var3 = 0x1;
        if (var0 && WorkModule(0x10, 0x2100001f) == 0)
        {
            var3 = 0;
        }
        if (var3)
        {
            BattleObject(0x1c, 0x5);
        }
    }
    WorkModule(0x2711, 0x2100001e);
    WorkModule(0x2711, 0x2100001f);
}

void func_270()
{
    int var0;
    func_264();
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (WorkModule(0x6, 0x13000108) != 0 && gm_jab_one() == 0) // v19: no rapid jab
    {
        if (AttackModule(0x2727))
        {
            if (WorkModule(0x10, 0x21000011))
            {
                if (ControlModule(0x2712, 0))
                {
                    if (ComboModule(0) >= WorkModule(0x6, 0x13000107))
                    {
                        if (WorkModule(0x10, 0x2100000d))
                        {
                            if (global18 == 0)
                            {
                                func_16(0x26, 0x1);
                                return 0x1;
                            }
                        }
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000053))
        {
            if (WorkModule(0x10, 0x21000011))
            {
                if (WorkModule(0x6, 0x11000003) >= WorkModule(0x6, 0x13000056))
                {
                    if (global18 == 0)
                    {
                        printf("ATTACK 100 2 100_COUNT: %d, ENABLE_CNT: %d", WorkModule(0x6, 0x11000003), WorkModule(0x6, 0x13000056));
                        func_16(0x26, 0);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    var0 = WorkModule(0x6, 0x13000106);
    if (var0 == 0)
    {
        if (WorkModule(0x10, 0x2100001a) == 0x1)
        {
            func_16(0x25, 0);
            return;
        }
    }
    else if (var0 == 0x1)
    {
        if (WorkModule(0x10, 0x2100001a) == 0x1)
        {
            func_16(0x25, 0);
            return;
        }
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_271()
{
    if (WorkModule(0x6, 0x11000002) >= 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) < 0)
        {
            WorkModule(0x17, 0x1e00006f);
            WorkModule(0x17, 0x1e00006e);
        }
    }
    WorkModule(0x9, 0x11000003);
    if (WorkModule(0x6, 0x11000003) <= WorkModule(0x6, 0x120001ef))
    {
        func_103();
    }
    if (WorkModule(0x6, 0x11000003) >= WorkModule(0x6, 0x1300000c) && WorkModule(0x10, 0x2100000d) == 0)
    {
        WorkModule(0x17, 0x1e00005c);
        WorkModule(0x2710, 0x2100000d);
    }
}

void func_272()
{
    func_22(0x56, 0, 1.0f);
    WorkModule(0x16, 0x1e00006f);
    WorkModule(0x16, 0x1e00006e);
    WorkModule(0x16, 0x1e00005c);
    WorkModule(0x7, WorkModule(0x6, 0x120000e0), 0x11000002);
    WorkModule(0x2711, 0x2100000d);
    if (!StopModule(0x1))
    {
        func_271();
    }
    global16 = func_271;
    func_78(func_273);
}

void func_273()
{
    int var0;
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00006f) == 0x1 && func_88() <= WorkModuleF(0, 0x2000014) && ControlModule(0x2712, 0x3) == 0x1 && global18 == 0 && ItemModule(0x4) == 0)
    {
        func_16(0x39, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00006e) == 0x1 && ControlModule(0x2712, 0x3) == 0x1 && global18 == 0 && ItemModule(0x4) == 0)
    {
        func_16(0x37, 0x1);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        var0 = WorkModule(0x6, 0x1300011c);
        if (var0 == 0x1)
        {
            func_16(0x12, 0);
        }
        else
        {
            func_16(0, 0);
        }
    }
}

void func_274()
{
    if (global38 & 0x1 && WorkModule(0x10, 0x2100000f) == 0x1)
    {
        WorkModule(0x2710, 0x21000010);
    }
}

void func_275()
{
    if (global5 == 0x8)
    {
        KineticModule(0, 0x7);
        if (global1 == 0x38)
        {
            KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
            KineticModule(0xb, 0);
        }
    }
    ControlModule(0x271b);
    if (!StopModule(0x1))
    {
        func_274();
    }
    global16 = func_274;
    func_33();
    KineticModule(0x13, 0, PostureModuleF(0));
    func_78(func_277);
}

void func_276()
{
    int var0;
    float var1;
    ControlModule(0x271b);
    ControlModule(0x271f);
    WorkModule(0x2711, 0x2100000d);
    WorkModule(0x2711, 0x21000010);
    WorkModule(0x2710, 0x2100000f);
    ComboModule(0x1, 0x1);
    var0 = ComboModule(0);
    if (var0 == 0x1)
    {
        var1 = ControlModuleF(0x4);
        if (MotionModule(0xc, 0x57) == 0x1 && var1 > WorkModuleF(0, 0x2000032))
        {
            func_22(0x57, 0, 1.0f);
        }
        else if (MotionModule(0xc, 0x5b) == 0x1 && var1 < WorkModuleF(0, 0x2000033))
        {
            func_22(0x5b, 0, 1.0f);
        }
        else
        {
            func_22(FighterUtil(0x1f), 0, 1.0f);
        }
    }
    else if (var0 == 0x2)
    {
        func_22(0x59, 0, 1.0f);
        BattleObject(0xd, 0x2, 0x7);
        BattleObject(0xe);
        BattleObject(0x1c, 0x6);
    }
    else if (var0 == 0x3)
    {
        func_22(0x5a, 0, 1.0f);
        BattleObject(0xd, 0x2, 0x8);
        BattleObject(0xe);
        BattleObject(0x1c, 0x6);
    }
}

void func_277()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x13000109) && WorkModule(0x10, 0x21000010) == 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_276();
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_278()
{
    func_22(FighterUtil(0x20), 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_274();
    }
    global16 = func_274;
    func_78(func_279);
}

void func_279()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (WorkModule(0x10, 0x21000010) == 0x1)
    {
        if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x13000109) && WorkModule(0x10, 0x21000010) == 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_276();
        }
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_280()
{
    func_22(FighterUtil(0x21), 0, 1.0f);
    WorkModule(0x1b, 0x1e000034);
    WorkModule(0x1b, 0x1e00002f);
}

void func_281()
{
    func_280();
    if (!StopModule(0x1))
    {
        func_274();
    }
    global16 = func_274;
    func_78(func_282);
}

int func_282()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (WorkModule(0x10, 0x21000010) == 0x1)
    {
        if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x13000109) && WorkModule(0x10, 0x21000010) == 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_276();
        }
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0x12, 0);
        return 0x1;
    }
    return 0;
}

void func_283()
{
    WorkModule(0xa, 0x11000005);
}

void func_284()
{
    if (global4 == 0x2c || global4 == 0x2d)
    {
        if (TurnModule(0) && TurnModule(0x1) == 0)
        {
            if (PostureModuleF(0) != WorkModuleF(0, 0x1000007))
            {
                TurnModule(0x2);
                WorkModule(0, PostureModuleF(0), 0x1000007);
            }
            if (PostureModuleF(0) != WorkModuleF(0, 0x1000008))
            {
                KineticModule(0x13, 0, WorkModuleF(0, 0x1000008));
            }
        }
    }
}

void func_285()
{
    if (TurnModule(0) && TurnModule(0x1) == 0)
    {
        if (PostureModuleF(0) == WorkModuleF(0, 0x1000007))
        {
            if (PostureModuleF(0) == 1.0f)
            {
                BattleObject(0x67, 1.0f);
            }
            else if (PostureModuleF(0) == -1.0f)
            {
                BattleObject(0x67, -1.0f);
            }
        }
        TurnModule(0x2711);
    }
}

void func_286()
{
    if (global5 == 0x8)
    {
        KineticModule(0, 0x7);
    }
    WorkModule(0x16, 0x1e00005a);
    WorkModule(0x16, 0x1e000058);
    PostureModule(0x2);
    func_22(0x5f, 0, 1.0f);
    func_78(func_287);
}

void func_287()
{
    int var0;
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00005a) != 0 && var0 == 0x1 && ControlModule(0x2712, 0))
    {
        func_16(0x2c, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000058) && var0 == 0x1)
    {
        func_16(0x2d, 0);
        return 0x1;
    }
}

void func_288()
{
    float var0;
    float var1;
    int var2;
    float var3;
    if (!StopModule(0x1))
    {
        func_283();
    }
    global16 = func_283;
    var0 = WorkModuleF(0, 0x30000e1);
    var1 = (float)WorkModule(0x6, 0x1300005b);
    var2 = (int)(var1 / var0);
    WorkModule(0x7, var2, 0x11000008);
    var3 = WorkModuleF(0, 0x25);
    if (var3 > 0)
    {
        var2 = (int)((float)var2 * var3);
    }
    var0 = var1 / (float)var2;
    WorkModule(0x7, var2, 0x11000005);
    WorkModule(0x7, var2, 0x11000009);
    func_22(0x62, 0, var0);
    func_78(func_289);
}

void func_289()
{
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0 || gm_ar_on) // the charge ends in the air too (air run, v5)
    {
        if (WorkModule(0x6, 0x11000005) <= 0 || !ControlModule(0x2712, 0))
        {
            func_16(0x2d, 0x1);
            return 0x1;
        }
    }
}

void func_290()
{
    func_291(0x1);
    WorkModule(0x2710, 0x2100001c);
    func_78(func_293);
}

void func_291(int arg0)
{
    float var1;
    if (arg0 == 0x1)
    {
        var1 = ControlModuleF(0x4);
        if (MotionModule(0xc, 0x5e) == 0x1 && var1 > WorkModuleF(0, 0x2000038))
        {
            WorkModule(0x7, 0x5e, 0x11000002);
        }
        else if (MotionModule(0xc, 0x61) == 0x1 && var1 < WorkModuleF(0, 0x2000039))
        {
            WorkModule(0x7, 0x61, 0x11000002);
        }
        else
        {
            WorkModule(0x7, 0x5f, 0x11000002);
        }
    }
    else
    {
        WorkModule(0x7, 0x5f, 0x11000002);
    }
}

void func_292()
{
    int var0;
    int var1;
    float var2;
    ControlModule(0x271b);
    WorkModule(0x2711, 0x2100000d);
    ComboModule(0x1, 0x2);
    var0 = ComboModule(0);
    if (var0 == 0x1)
    {
        var1 = WorkModule(0x6, 0x11000002);
        var2 = WorkModuleF(0, 0x1000006);
        MotionModule(0x26, var1, var2, 1.0f);
    }
    else if (var0 == 0x2)
    {
        func_22(0x60, 0, 1.0f);
        BattleObject(0xe);
        BattleObject(0x1c, 0xb);
    }
}

void func_293()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x1300010a) && global38 & 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_292();
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_294(int arg0)
{
    WorkModule(0x16, 0x1e00005d);
    WorkModule(0x16, 0x1e00005b);
    func_22(arg0, 0, 1.0f);
    func_78(func_296);
}

void func_295()
{
    func_294(0x63);
}

int func_296()
{
    int var0;
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00005d) != 0 && var0 == 0x1 && ControlModule(0x2712, 0))
    {
        func_16(0x32, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00005b) != 0 && var0 == 0x1)
    {
        func_16(0x33, 0);
        return 0x1;
    }
    return 0;
}

void func_297(int arg0)
{
    float var1;
    float var2;
    int var3;
    float var4;
    if (!StopModule(0x1))
    {
        func_283();
    }
    global16 = func_283;
    var1 = WorkModuleF(0, 0x30000e1);
    var2 = (float)WorkModule(0x6, 0x1300005c);
    var3 = (int)(var2 / var1);
    WorkModule(0x7, var3, 0x11000008);
    var4 = WorkModuleF(0, 0x25);
    if (var4 > 0)
    {
        var3 = (int)((float)var3 * var4);
    }
    var1 = var2 / (float)var3;
    WorkModule(0x7, var3, 0x11000005);
    WorkModule(0x7, var3, 0x11000009);
    func_22(arg0, 0, var1);
    func_78(func_299);
}

void func_298()
{
    func_297(0x64);
}

int func_299()
{
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0 || gm_ar_on) // the charge ends in the air too (air run, v5)
    {
        if (WorkModule(0x6, 0x11000005) <= 0 || !ControlModule(0x2712, 0))
        {
            func_16(0x33, 0x1);
            return 0x1;
        }
    }
    return 0;
}

void func_300(int arg0)
{
    float var1;
    WorkModule(0x2710, 0x2100001c);
    var1 = WorkModuleF(0, 0x1000006);
    MotionModule(0x26, arg0, var1, 1.0f);
    func_78(func_302);
}

void func_301()
{
    func_300(0x63);
}

void func_302()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_303()
{
    WorkModule(0x16, 0x1e000060);
    WorkModule(0x16, 0x1e00005e);
    func_22(0x65, 0, 1.0f);
    func_78(func_304);
}

void func_304()
{
    int var0;
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000060) != 0 && var0 == 0x1 && ControlModule(0x2712, 0))
    {
        func_16(0x2f, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00005e) != 0 && var0 == 0x1)
    {
        func_16(0x30, 0);
        return 0x1;
    }
}

void func_305()
{
    float var0;
    float var1;
    int var2;
    float var3;
    if (!StopModule(0x1))
    {
        func_283();
    }
    global16 = func_283;
    var0 = WorkModuleF(0, 0x30000e1);
    var1 = (float)WorkModule(0x6, 0x1300005d);
    var2 = (int)(var1 / var0);
    WorkModule(0x7, var2, 0x11000008);
    var3 = WorkModuleF(0, 0x25);
    if (var3 > 0)
    {
        var2 = (int)((float)var2 * var3);
    }
    var0 = var1 / (float)var2;
    WorkModule(0x7, var2, 0x11000005);
    WorkModule(0x7, var2, 0x11000009);
    func_22(0x67, 0, var0);
    func_78(func_306);
}

int func_306()
{
    if (gm_ar_move_update(0)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0 || gm_ar_on) // the charge ends in the air too (air run, v5)
    {
        if (WorkModule(0x6, 0x11000005) <= 0 || !ControlModule(0x2712, 0))
        {
            func_16(0x30, 0x1);
            return 0x1;
        }
    }
    return 0;
}

void func_307()
{
    WorkModule(0x2710, 0x2100001c);
    func_78(func_309);
}

void func_308()
{
    int var0;
    int var1;
    float var2;
    ControlModule(0x271b);
    WorkModule(0x2711, 0x2100000d);
    ComboModule(0x1, 0x2);
    var0 = ComboModule(0);
    if (var0 == 0x1)
    {
        var1 = 0x65;
        var2 = WorkModuleF(0, 0x1000006);
        MotionModule(0x26, var1, var2, 1.0f);
    }
    else if (var0 == 0x2)
    {
        func_22(0x66, 0, 1.0f);
        BattleObject(0xe);
        BattleObject(0x1c, 0xb);
    }
}

void func_309()
{
    if (gm_ar_move_update(1)) // out of the air run (v5)
    {
        return 0x1;
    }
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x1300010b) && global38 & 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_308();
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2 && gm_ar_on == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_310()
{
    int var0;
    var0 = 0x68;
    var0 = func_311();
    func_22(var0, 0, gm_nr_start(var0)); // v19: a nair after a nair plays faster (was 1.0)
    WorkModule(0x7, var0, 0x11000002);
}

int func_311()
{
    int var0;
    int var1;
    var0 = 0x68;
    var1 = ControlModule(0x10);
    if (var1 == 0x1)
    {
        BattleObject(0xd, 0x2, 0xe);
    }
    else if (var1 == 0x2)
    {
        var0 = 0x69;
        BattleObject(0xd, 0x2, 0xf);
    }
    else if (var1 == 0x3)
    {
        var0 = 0x6a;
        BattleObject(0xd, 0x2, 0x12);
    }
    else if (var1 == 0x4)
    {
        var0 = 0x6b;
        BattleObject(0xd, 0x2, 0x13);
    }
    else if (var1 == 0x5)
    {
        var0 = 0x6c;
        BattleObject(0xd, 0x2, 0x14);
    }
    return var0;
}

void func_312(int arg0)
{
    ControlModule(0x271b);
    WorkModule(0x19, 0x1f000008);
    if (!StopModule(0x1))
    {
        func_316();
    }
    global16 = func_316;
    if (arg0 == 0x1)
    {
        func_310();
    }
    ControlModule(0x11);
}

void func_313()
{
    if (func_55())
    {
        return 0x1;
    }
}

void func_314()
{
    func_312(0x1);
}

void func_315()
{
    func_314();
    func_78(func_319);
}

void func_316()
{
    WorkModule(0x9, 0x11000003);
    if (WorkModule(0x6, 0x11000003) <= WorkModule(0x6, 0x120001f0))
    {
        func_103();
    }
    func_550();
}

void func_317()
{
    if (global18 == 0)
    {
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_16(0x18, 0);
        }
        else
        {
            func_16(0x16, 0);
        }
        return 0x1;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (func_313())
    {
        return 0x1;
    }
}

int func_318()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    func_317();
    return 0;
}

void func_319()
{
    gm_nr_loop(); // v19: a repeated nair's rate
    if (func_318())
    {
        return;
    }
    func_555();
    if (!global3)
    {
        func_341();
    }
}

void func_320()
{
    
}

void func_321()
{
    
}

void func_322()
{
    
}

void func_323()
{
    
}

void func_324()
{
    
}

void func_325()
{
    int var0;
    WorkModule(0, MotionModuleF(0x1) + 0, 0x1000006);
    var0 = global6;
    if (var0 == 0x2c)
    {
        KineticModule(0x11, 0, 0, 0);
    }
}

void func_326()
{
    PhysicsModule(0x8);
}

void func_327()
{
    
}

void func_328()
{
    func_325();
}

void func_329()
{
    PhysicsModule(0x8);
}

void func_330()
{
    
}

void func_331()
{
    func_325();
}

void func_332()
{
    PhysicsModule(0x8);
}

void func_333()
{
    
}

void func_334()
{
    
}

int func_335()
{
    StatusModule(0x5, 0, 0xf, 0x9, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x42, 0, 0x1, 0x20000000);
    return 0;
}

void func_336()
{
    if (MotionModule(0xc, 0x53))
    {
        func_22(0x53, 0, 1.0f);
    }
    WorkModule(0x7, 0, 0x11000007);
    func_78(func_337);
}

void func_337()
{
    int var0;
    int var1;
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    var0 = WorkModule(0x6, 0x11000007);
    if (var0 == 0)
    {
        var1 = MotionModule(0x7);
        if (var1 != 0x53 || MotionModule(0x2712))
        {
            WorkModule(0x2710, 0x21000015);
            WorkModule(0x2711, 0x21000016);
            WorkModule(0x2711, 0x21000017);
            func_22(0x54, 0, 1.0f);
            WorkModule(0x7, 0x1, 0x11000007);
        }
    }
    else if (var0 == 0x1)
    {
        if (!StopModule(0x1))
        {
            func_338();
        }
        global16 = func_338;
        if (!WorkModule(0x10, 0x21000015))
        {
            func_22(0x55, 0, 1.0f);
            WorkModule(0x7, 0x2, 0x11000007);
        }
    }
    else if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_338()
{
    if (ControlModule(0x2710, 0) || ControlModule(0x2711, 0))
    {
        WorkModule(0x2710, 0x21000010);
    }
    if (WorkModule(0x10, 0x21000018))
    {
        if (WorkModule(0x10, 0x21000016))
        {
            WorkModule(0x2711, 0x21000016);
            if (WorkModule(0x10, 0x21000010))
            {
                WorkModule(0x2711, 0x21000010);
            }
            else if (ControlModule(0x2713, 0))
            {
                WorkModule(0x2711, 0x21000015);
            }
        }
    }
    else if (MotionModule(0xb))
    {
        WorkModule(0x2710, 0x21000018);
    }
    if (WorkModule(0x10, 0x21000021))
    {
        WorkModule(0x2711, 0x21000021);
        if (WorkModule(0x6, 0x11000004) > 0)
        {
            WorkModule(0xa, 0x11000004);
            if (WorkModule(0x6, 0x11000004) == 0)
            {
                WorkModule(0x2711, 0x21000015);
            }
        }
    }
}

void func_339()
{
    
}

void func_340()
{
    FighterUtil(0x1);
}

void func_341()
{
    FighterUtil(0x2);
}

void func_342()
{
    if (WorkModule(0x10, 0x2100000e))
    {
        if (global6 == 0x18 || global6 == 0x16 || global6 == 0x17)
        {
            KineticModule(0x3);
        }
    }
}

void func_343()
{
    if (global4 == 0x2b)
    {
        if (TurnModule(0) && TurnModule(0x1) == 0)
        {
            if (PostureModuleF(0) != WorkModuleF(0, 0x1000008))
            {
                BattleObject(0x67, WorkModuleF(0, 0x1000008));
                KineticModule(0x13, 0, WorkModuleF(0, 0x1000008));
            }
        }
    }
    else if (global4 == 0x2c || global4 == 0x2d)
    {
        func_284();
    }
}

void func_344()
{
    int var0;
    float var1;
    func_343();
    var0 = global4;
    if (var0 == 0x2e || var0 == 0x31 || var0 == 0x2b || var0 == 0x94)
    {
        if (WorkModuleF(0, 0x25) > 0)
        {
            DamageModule(0xb, 0x2, WorkModuleF(0, 0x27) + 0);
        }
    }
    else if (var0 == 0x2f || var0 == 0x32 || var0 == 0x2c || var0 == 0x96)
    {
        var1 = WorkModuleF(0, 0x200003f);
        DamageModule(0xa, var1);
        EffectModule(0x1f, 0x19, 0);
        if (BattleObject(0x6e, 0x31) == 0x1)
        {
            func_346();
        }
    }
    else if (var0 == 0x30 || var0 == 0x33 || var0 == 0x2d || var0 == 0x95)
    {
        func_345();
    }
}

void func_345()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    int var5;
    int var6;
    var0 = 1.0f;
    if (WorkModule(0x10, 0x21000002))
    {
        var1 = WorkModuleF(0, 0x1000000);
        var2 = WorkModuleF(0, 0x200003e);
        var0 = (var2 - 1.0f) * var1 + 1.0f;
    }
    var3 = WorkModuleF(0, 0x26);
    if (var3 > 1.0f)
    {
        var0 *= var3;
    }
    AttackModule(0x2728, var0);
    if (BattleObject(0x6e, 0x31) == 0x1 && WorkModuleF(0, 0x25) <= 0)
    {
        var4 = 0x1;
        if (var5 == 0x95)
        {
            var6 = ItemModule(0x11);
            if (var6 == 0x33 || var6 == 0x34)
            {
                var4 = 0;
            }
        }
        if (var4)
        {
            DamageModule(0xb, 0, 0);
        }
    }
    if (BattleObject(0x86, 0xa))
    {
        if (var5 != 0x95)
        {
            if (randi(0, 0x64) < WorkModule(0x6, 0x1200033d))
            {
                AttackModule(0x272e, WorkModuleF(0, 0x200033e));
                WorkModule(0x2710, 0x21000020);
            }
        }
    }
}

void func_346()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    var0 = BattleObject(0x77, 0x31);
    var1 = 0x9000087 + var0 - 0x1;
    var2 = WorkModuleF(0, var1);
    if (WorkModuleF(0, 0x25) > 0)
    {
        var3 = WorkModuleF(0, 0x27);
        if (var2 < var3)
        {
            var2 = var3;
        }
    }
    DamageModule(0xb, 0x2, var2 + 0);
    var4 = DamageModuleF(0xc);
    var1 = 0x9000084 + var0 - 0x1;
    var4 *= WorkModuleF(0, var1);
    DamageModule(0x10, var4);
}

void func_347()
{
    if (global4 == 0x2b || global4 == 0x2c || global4 == 0x2d)
    {
        if (global6 != 0x2b && global6 != 0x2c && global6 != 0x2d)
        {
            func_285();
        }
    }
}

void func_348()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    float var6;
    float var7;
    float var8;
    float var9;
    int var10;
    int var11;
    int var12;
    float var13;
    func_347();
    var0 = global4;
    var1 = global6;
    var2 = 0;
    if (var0 == 0x2f || var0 == 0x32 || var0 == 0x2c || var0 == 0x96)
    {
        var2 = 0x1;
    }
    if (var1 == 0x30 || var1 == 0x33 || var1 == 0x2d || var1 == 0x95)
    {
        if (var2 == 0x1)
        {
            if (var1 == 0x95)
            {
                var3 = 0x11000005;
                var4 = 0x11000007;
                var5 = 0x11000006;
            }
            else
            {
                var3 = 0x11000005;
                var4 = 0x11000009;
                var5 = 0x11000008;
            }
            var6 = (float)WorkModule(0x6, var3);
            var7 = (float)WorkModule(0x6, var4);
            if (var6 < 0)
            {
                var6 = 0;
            }
            var6 = var7 - var6;
            var8 = 0;
            var9 = (float)WorkModule(0x6, var5);
            if (var9 > 0)
            {
                var8 = var6 / var9;
            }
            WorkModule(0, var8 + 0, 0x1000000);
            if (var1 == 0x95)
            {
                var10 = ItemModule(0x11);
                if (var10 != 0x3a)
                {
                    var11 = (int)var6;
                    WorkModule(0x7, var11, 0x11000004);
                }
                else
                {
                    var12 = func_1740() + 0x2;
                    var13 = (float)MotionModule(0, var12);
                    var11 = (int)(var8 * var13);
                    WorkModule(0x7, var11, 0x11000004);
                }
            }
            WorkModule(0x2710, 0x21000002);
        }
        else
        {
            WorkModule(0, 0 + 0, 0x1000000);
            WorkModule(0x2711, 0x21000002);
        }
    }
    if (var2 == 0x1)
    {
        EffectModule(0x20, 0x19);
    }
    if (WorkModule(0x10, 0x21000020))
    {
        AttackModule(0x272e, 1.0f);
        WorkModule(0x2711, 0x21000020);
    }
}

int func_349()
{
    StatusModule(0x5, 0, 0x4b, 0x1, 0, 0x1, 0, 0, 0xe, 0x6c0);
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_350()
{
    MotionModule(0x4, 0);
    func_78(func_351);
}

void func_351()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (global9 > 1.0f)
    {
        func_16(0x24, 0);
        return;
    }
}

void func_352()
{
    
}

int func_353()
{
    StatusModule(0x5, 0, 0x4b, 0x1, 0, 0x1, 0, 0, 0xe, 0);
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_354()
{
    func_22(0x4f, 0, WorkModuleF(0, 0x1000003));
    func_78(func_355);
}

void func_355()
{
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
}

void func_356()
{
    
}

void func_357()
{
    int var0;
    float var1;
    var0 = MotionModule(0x7);
    var1 = MotionModuleF(0x1);
    func_310();
    if (var0 == 0x1d || var0 == 0x1e)
    {
        if (WorkModule(0x10, 0x2000004e) == 0)
        {
            MotionModule(0x8, var0, 0, var1, 1.0f);
            MotionModule(0x13, 1.0f);
        }
        KineticModule(0, 0x50);
    }
    else
    {
        KineticModule(0, 0x13);
    }
}

void func_358()
{
    func_340();
}

void func_359()
{
    func_341();
    if (MotionModule(0x14))
    {
        KineticModule(0, 0x13);
    }
}

void func_360()
{
    func_342();
}

int func_361()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0x400000);
    return 0;
}

int func_362()
{
    if (func_364())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0x6, 0x2, 0, 0, 0, 0, 0, 0); // roll-off: kinetic 0x6 (ACMD sets the speed) (universal mechanics)
    global62 = 0; // roll-off: new roll, shield-hold count starts over
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x80000, 0, 0x400001);
    return 0;
}

int func_363()
{
    if (func_364())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0x6, 0x2, 0, 0, 0, 0x10, 0, 0); // roll-off: kinetic 0x6 (ACMD sets the speed) (universal mechanics)
    global62 = 0; // roll-off: new roll, shield-hold count starts over
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x80000, 0, 0x400001);
    return 0;
}

int func_364()
{
    if (ItemModule(0x4) == 0x1)
    {
        if (ControlModule(0x9) & 0x1)
        {
            if (ItemModule(0x5, 0x800000) == 0)
            {
                func_16(0x8c, 0);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_365()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0x400002);
    return 0;
}

void func_366()
{
    func_76();
    func_22(0x4b, 0, 1.0f);
    ControlModule(0x2714, 0x18, 0);
    if (!StopModule(0x1))
    {
        func_368();
    }
    global16 = func_368;
    func_78(func_367);
}

void func_367()
{
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_368()
{
    WorkModule(0x9, 0x11000002);
    if (WorkModule(0x6, 0x11000004) >= 0)
    {
        WorkModule(0xa, 0x11000004);
        if (WorkModule(0x6, 0x11000004) < 0)
        {
            WorkModule(0x17, 0x1e00006f);
            WorkModule(0x17, 0x1e00006e);
        }
    }
}

void func_369()
{
    float var0;
    if (global5 == 0x3)
    {
        WorkModule(0x16, 0x1e00006e);
        WorkModule(0x7, WorkModule(0x6, 0x120000e0), 0x11000004);
    }
    func_373();
    var0 = 1.0f;
    if (BattleObject(0x86, 0x4))
    {
        var0 = WorkModuleF(0, 0x2000333);
    }
    func_22(0x4c, 0, var0);
    func_78(func_370);
}

void func_370()
{
    rolloff_update(); // roll-off: edge sliding from the speed frame, not while shield is held (universal mechanics)
    if (func_374())
    {
        return;
    }
}

void func_371()
{
    float var0;
    if (global5 == 0x4 || global5 == 0x3 || global5 == 0x8)
    {
        WorkModule(0x16, 0x1e00006f);
        WorkModule(0x7, WorkModule(0x6, 0x120000e2), 0x11000004);
    }
    else if (global5 == 0x1b)
    {
        WorkModule(0x16, 0x1e00006f);
        WorkModule(0x9, 0x11000004);
    }
    func_373();
    var0 = 1.0f;
    if (BattleObject(0x86, 0x4))
    {
        var0 = WorkModuleF(0, 0x2000333);
    }
    func_22(0x4d, 0, var0);
    func_78(func_372);
}

void func_372()
{
    rolloff_update(); // roll-off: edge sliding from the speed frame, not while shield is held (universal mechanics)
    if (func_374())
    {
        return;
    }
}

void func_373()
{
    func_75();
    WorkModule(0x16, 0x1e000074);
    ControlModule(0x2714, 0x18, 0);
    if (!StopModule(0x1))
    {
        func_368();
    }
    global16 = func_368;
}

void func_374()
{
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e000074))
    {
        if (global38 & 0x1)
        {
            if (ItemModule(0x4) == 0x1)
            {
                if (ItemModule(0x5, 0x800000) == 0)
                {
                    if (WorkModule(0x6, 0x11000002) <= WorkModule(0x6, 0x120001f5))
                    {
                        func_16(0x8c, 0);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e00006e) == 0x1 && global38 & 0x1 && ItemModule(0x4) == 0)
    {
        func_16(0x37, 0x1);
        return;
    }
}

void func_375()
{
    func_376();
    func_22(0x4e, 0, 1.0f);
    func_78(func_377);
}

void func_376()
{
    ControlModule(0x271b);
    WorkModule(0x7, 0, 0x11000002);
    WorkModule(0x19, 0x1f000008);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x16, 0x1e000051);
    WorkModule(0x16, 0x1e000014);
    WorkModule(0x16, 0x1e000013);
    WorkModule(0x16, 0x1e000017);
    WorkModule(0x16, 0x1e000016);
    WorkModule(0x16, 0x1e000015);
    WorkModule(0x16, 0x1e000018);
    WorkModule(0x17, 0x1e00001c);
    ControlModule(0x2714, 0x18, 0);
    if (!StopModule(0x1))
    {
        func_379();
    }
    global16 = func_379;
}

void func_377()
{
    if (func_378())
    {
        return;
    }
}

void func_378()
{
    int var0;
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000074))
    {
        if (global38 & 0x1)
        {
            if (ItemModule(0x4) == 0x1)
            {
                if (ItemModule(0x5, 0x800000) == 0)
                {
                    if (WorkModule(0x6, 0x11000002) <= WorkModule(0x6, 0x120001f5))
                    {
                        func_16(0x8c, 0);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e000051))
    {
        if (WorkModule(0x6, 0x1300011f) != 0)
        {
            if (ControlModule(0x2712, 0x3))
            {
                if (global38 & 0x1)
                {
                    var0 = LinkModule(0x2, 0x3);
                    if (!var0)
                    {
                        func_16(0xf1, 0x1);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (WorkModule(0x2712, 0x2100000f))
    {
        if (WorkModule(0x15, 0x1e000014))
        {
            if (global18 == 0)
            {
                if (func_84() >= WorkModuleF(0, 0x2000082))
                {
                    if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                    {
                        func_16(0x65, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000013))
        {
            if (global18 == 0)
            {
                if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                {
                    func_16(0x64, 0);
                    return 0x1;
                }
            }
        }
    }
    if (WorkModule(0x2712, 0x21000010))
    {
        if (WorkModule(0x15, 0x1e000017))
        {
            if (GroundModule(0x2722, 0x6) == 0x1)
            {
                if (ControlModule(0x2722, 0x2) < WorkModule(0x6, 0x12000081))
                {
                    if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                    {
                        func_16(0x67, 0);
                        return 0x1;
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000016))
        {
            if (GroundModule(0x2722, 0x6) == 0x1)
            {
                if (global32 >= WorkModuleF(0, 0x200001f))
                {
                    if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                    {
                        func_16(0x67, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000015))
        {
            if (GroundModule(0x2722, 0x6) == 0x1)
            {
                if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                {
                    func_16(0x66, 0);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e000018))
        {
            if (GroundModule(0x2722, 0x1) == 0x1)
            {
                if (WorkModule(0x6, 0x11000002) < WorkModule(0x6, 0x12000081))
                {
                    func_16(0x68, 0);
                    return 0x1;
                }
            }
        }
    }
    if (func_55())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
}

void func_379()
{
    WorkModule(0x9, 0x11000002);
    if (WorkModule(0x6, 0x11000002) <= WorkModule(0x6, 0x120001f1))
    {
        func_103();
    }
    if (ItemModule(0x4) == 0x1)
    {
        if (WorkModule(0x6, 0x11000002) <= WorkModule(0x6, 0x120001f5))
        {
            func_105();
        }
    }
    if (WorkModule(0x2712, 0x2100000d))
    {
        if (!WorkModule(0x2712, 0x2100000e))
        {
            KineticModule(0, 0);
            WorkModule(0x2710, 0x2100000e);
            BattleObject(0x17, 0x4);
        }
        func_550();
    }
    if (WorkModule(0x15, 0x1e00001c) == 0 && global9 >= (float)WorkModule(0x6, 0x1300002a))
    {
        WorkModule(0x16, 0x1e00001c);
    }
}

void func_380()
{
    
}

void func_381()
{
    if (global6 == 0xe || StatusModule(0x1) == 0x2) // roll-off: slid off an edge (into Fall, or an attack buffered off the edge) -> no air speed cap (universal mechanics)
    {
        WorkModule(0x13, 0x1, 0x20000044);
        global63 = 1; // roll-off: the speed carried off x rolloff_air_speed_mult(), once (rolloff_fall_speed)
        global64 = 1; // roll-off: the cap stays off while the stick holds the way he moves (rolloff_hold_update)
        rolloff_dir = 0; // roll-off: that way, from his movement once he's off (rolloff_hold_update)
    }
    func_383();
}

void func_382()
{
    if (global6 == 0xe || StatusModule(0x1) == 0x2) // roll-off: slid off an edge (into Fall, or an attack buffered off the edge) -> no air speed cap (universal mechanics)
    {
        WorkModule(0x13, 0x1, 0x20000044);
        global63 = 1; // roll-off: the speed carried off x rolloff_air_speed_mult(), once (rolloff_fall_speed)
        global64 = 1; // roll-off: the cap stays off while the stick holds the way he moves (rolloff_hold_update)
        rolloff_dir = 0; // roll-off: that way, from his movement once he's off (rolloff_hold_update)
    }
    func_383();
}

void func_383()
{
    KineticModule(0x11, 0, 0, 0);
}

void func_384()
{
    float var0;
    if (global6 == 0x16 && WorkModule(0x15, 0x1e00001c) == 0)
    {
        var0 = (float)WorkModule(0x6, 0x120000bf) / WorkModuleF(0, 0x20000c0);
        WorkModule(0, var0, 0);
    }
}

void func_385()
{
    int var0;
    if (global4 == 0x22)
    {
        var0 = global5;
        if (var0 == 0x4c)
        {
            WorkModule(0x11, 0x2100000f);
        }
        else if (var0 == 0x47 || var0 == 0x48 || var0 == 0x49 || var0 == 0x4a || var0 == 0x4b || var0 == 0x13a)
        {
            WorkModule(0x11, 0x2100000f);
            WorkModule(0x11, 0x21000010);
            KineticModule(0x16, 0);
            KineticModule(0x17, 0);
        }
    }
    else
    {
        KineticModule(0x7, 0x4);
    }
}

void func_386()
{
    int var0;
    float var1;
    func_385();
    var0 = MotionModule(0x7);
    var1 = MotionModuleF(0x1);
    func_22(0x4e, 0, 1.0f);
    if (var0 == 0x1d || var0 == 0x1e)
    {
        if (WorkModule(0x10, 0x2000004e) == 0)
        {
            MotionModule(0x8, var0, 0, var1, 1.0f);
            MotionModule(0x13, 1.0f);
        }
        KineticModule(0, 0x50);
    }
    else
    {
        KineticModule(0, 0x13);
    }
}

void func_387()
{
    if (MotionModule(0x14))
    {
        KineticModule(0, 0x13);
    }
}

int func_388()
{
    StatusModule(0x5, 0, 0x51, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x2000, 0, 0x200000);
    return 0;
}

int func_389()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0xc000, 0xec, 0xc0, 0x42);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_390()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4000, 0x68, 0, 0x2);
    StatusModule(0x2713, 0, 0x1, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

int func_391()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0xc000, 0xcec, 0x1900, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_392()
{
    StatusModule(0x5, 0x2, 0x23, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x2000, 0, 0x1000000);
    return 0;
}

int func_393()
{
    StatusModule(0x5, 0x2, 0xa, 0x5, 0, 0x1, 0, 0, 0, 0x1a0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_394()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 2.0f, 0, 0x8000, 0x1a0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_395()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 2.0f, 0, 0x8000, 0x1a0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_396()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x180);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

int func_397()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2000, 0, 0);
    return 0;
}

void func_398()
{
    BattleObject(0x2d);
}

void func_399()
{
    float var0;
    int var1;
    WorkModule(0x7, WorkModule(0x6, 0x120000c4) + 0x2, 0x11000002);
    var0 = (float)WorkModule(0x6, 0x120000d5) + 0;
    var1 = (int)(var0 * WorkModuleF(0, 0x30000f9) + 0.5f);
    WorkModule(0x7, var1, 0x11000003);
    func_22(0x47, 0, 1.0f);
    if (WorkModule(0x10, 0x2000004e) == 0)
    {
        MotionModule(0x8, 0x48);
        MotionModule(0x5, 0);
    }
    func_401();
    if (!StopModule(0x1))
    {
        func_403();
    }
    global16 = func_403;
    func_78(func_400);
}

void func_400()
{
    if (WorkModule(0x10, 0x2100000d) == 0 && global9 > (float)0)
    {
        func_398();
        WorkModule(0x2710, 0x2100000d);
    }
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_402())
    {
        return;
    }
    if (WorkModuleF(0, 0x3) < 0)
    {
        func_16(0x59, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x1c, 0);
            return;
        }
    }
}

void func_401()
{
    WorkModule(0x16, 0x1e000075);
    if (global4 == 0x1b)
    {
        if (global5 == 0x4)
        {
            WorkModule(0x16, 0x1e00006f);
        }
    }
    if (global4 == 0x1b)
    {
        if (global5 == 0x4)
        {
            WorkModule(0x16, 0x1e00006e);
            WorkModule(0x7, WorkModule(0x6, 0x120000e0), 0x11000004);
        }
    }
    WorkModule(0x16, 0x1e00006d);
    WorkModule(0x16, 0x1e000026);
    WorkModule(0x16, 0x1e000027);
    WorkModule(0x16, 0x1e000028);
    WorkModule(0x19, 0x1f000006);
}

int func_402()
{
    if (func_71(global56))
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000075))
    {
        if (ItemModule(0x4) == 0x1)
        {
            if (ItemModule(0x5, 0x800000) == 0)
            {
                if (global38 & 0x1)
                {
                    if (global18 == 0)
                    {
                        func_16(0x8c, 0);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (global4 == 0x1b)
    {
        if (global5 == 0x4)
        {
            if (WorkModule(0x15, 0x1e00006f))
            {
                if (func_88() <= WorkModuleF(0, 0x2000014))
                {
                    if (ControlModule(0x2712, 0))
                    {
                        if (global18 == 0)
                        {
                            if (ItemModule(0x4) == 0)
                            {
                                func_16(0x39, 0x1);
                                return 0x1;
                            }
                        }
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e000026))
    {
        if (global31 & 0x10000)
        {
            if (global18 == 0)
            {
                func_16(0x1f, 0x1);
                return 0x1;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000027))
    {
        if (global31 & 0x4000)
        {
            if (global18 == 0)
            {
                func_16(0x20, 0x1);
                return 0x1;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000028))
    {
        if (global31 & 0x8000)
        {
            if (global18 == 0)
            {
                func_16(0x21, 0x1);
                return 0x1;
            }
        }
    }
    if (global4 == 0x1b)
    {
        if (global5 == 0x4)
        {
            if (WorkModule(0x15, 0x1e00006e))
            {
                if (ControlModule(0x2712, 0))
                {
                    if (global18 == 0)
                    {
                        if (ItemModule(0x4) == 0)
                        {
                            func_16(0x37, 0x1);
                            return 0x1;
                        }
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e00006d))
    {
        if (global24 & 0x20000000)
        {
            if (global18 == 0)
            {
                func_16(0x35, 0x1);
                return 0x1;
            }
        }
    }
    if (func_51())
    {
        return 0x1;
    }
    if (global31 & 0x200)
    {
        if (func_34())
        {
            func_16(0x71, 0x1);
            return 0x1;
        }
    }
    return 0;
}

void func_403()
{
    float var0;
    if (WorkModule(0x10, 0x20000070) == 0)
    {
        var0 = WorkModuleF(0, 0x20000c7);
        var0 /= WorkModuleF(0, 0x30000f6);
        WorkModule(0x3, var0, 0x3);
        if (WorkModuleF(0, 0x3) < WorkModuleF(0, 0x4))
        {
            WorkModule(0, WorkModuleF(0, 0x4), 0x3);
        }
    }
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
    }
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        WorkModule(0xa, 0x11000003);
    }
    if (WorkModule(0x6, 0x11000004) >= 0)
    {
        WorkModule(0xa, 0x11000004);
        if (WorkModule(0x6, 0x11000004) < 0)
        {
            WorkModule(0x17, 0x1e00006f);
            WorkModule(0x17, 0x1e00006e);
        }
    }
    func_404();
}

void func_404()
{
    WorkModule(0xa, 0x11000007);
    if (WorkModule(0x6, 0x11000007) <= 0)
    {
        BattleObject(0x85);
        WorkModule(0x7, 0x8, 0x11000007);
    }
}

void func_405()
{
    func_401();
    if (!StopModule(0x1))
    {
        func_407();
    }
    global16 = func_407;
    func_78(func_406);
}

void func_406()
{
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_402())
    {
        return;
    }
    if (WorkModuleF(0, 0x3) < 0)
    {
        func_16(0x59, 0);
        return;
    }
    if (ControlModule(0x2713, 0x3))
    {
        if (WorkModule(0x6, 0x11000002) <= 0)
        {
            if (global18 == 0)
            {
                func_16(0x1d, 0x1);
                return;
            }
        }
    }
}

void func_407()
{
    func_403();
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        WorkModule(0xa, 0x11000003);
    }
    if (WorkModule(0x6, 0x11000005) > 0)
    {
        WorkModule(0xa, 0x11000005);
    }
}

void func_408()
{
    WorkModule(0x16, 0x1e00002c);
    WorkModule(0x16, 0x1e00002b);
    if (WorkModule(0x6, 0x11000005) > 0)
    {
        WorkModule(0x19, 0x1f000000);
        WorkModule(0x19, 0x1f000001);
        WorkModule(0x19, 0x1f000003);
    }
    WorkModule(0x7, WorkModule(0x6, 0x120000df), 0x11000009);
}

void func_409()
{
    func_408();
    func_22(0x49, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_411();
    }
    global16 = func_411;
    func_78(func_410);
}

void func_410()
{
    if (CancelModule(0x2713) == 0x1)
    {
        if (func_39() != 0)
        {
            return;
        }
    }
    else
    {
        if (func_43())
        {
            return;
        }
        if (func_44())
        {
            return;
        }
        if (func_47())
        {
            return;
        }
    }
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00002c))
    {
        if (global38 & 0x10)
        {
            if (global18 == 0)
            {
                func_16(0xa, 0x1);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e00002b))
    {
        if (global32 >= WorkModuleF(0, 0x200001f))
        {
            if (global47 < WorkModule(0x6, 0x12000020))
            {
                if (ControlModule(0x271c))
                {
                    if (global18 == 0)
                    {
                        func_16(0xa, 0x1);
                        return;
                    }
                }
            }
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_411()
{
    if (WorkModule(0x6, 0x11000009) > 0)
    {
        WorkModule(0xa, 0x11000009);
        if (WorkModule(0x6, 0x11000009) == 0)
        {
            CancelModule(0x2710);
        }
    }
}

void func_412()
{
    func_413(0x1);
    if (!WorkModule(0x10, 0x2100000f))
    {
        BattleObject(0x55, 0x1, 0x4a);
        WorkModule(0x2710, 0x2100000f);
    }
    func_78(func_414);
}

void func_413(int arg0)
{
    int var1;
    int var2;
    func_75();
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x7, WorkModule(0x6, 0x120000d6), 0x11000005);
        SoundModule(0x2710, 0xd9);
        if (BattleObject(0x6e, 0x37))
        {
            var1 = BattleObject(0x77, 0x37);
            var2 = WorkModule(0x6, 0x1900006c + var1 - 0x1);
            WorkModule(0x7, var2 + 0x1, 0x11000006);
            WorkModule(0x2711, 0x2100000e);
        }
    }
    else if (arg0 == 0x1)
    {
        BattleObject(0x2e);
    }
    WorkModule(0x16, 0x1e00002a);
    if (!StopModule(0x1))
    {
        func_415();
    }
    global16 = func_415;
}

void func_414()
{
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
        func_16(0x4c, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00002a))
    {
        if (WorkModule(0x6, 0x11000009) == 0)
        {
            func_16(0x1c, 0);
            return;
        }
    }
    if (WorkModule(0x6, 0x11000009) == 0)
    {
        if (global18 == 0)
        {
            func_16(0x1d, 0);
            return;
        }
    }
    if (WorkModule(0x6, 0x1100000b) >= WorkModule(0x6, 0x12000350))
    {
        if (global18 == 0 && ControlModule(0x2712, 0x3) == 0x1)
        {
            if (global31 & 0x10000)
            {
                func_16(0x1f, 0x1);
                return 0x1;
            }
            if (global31 & 0x4000)
            {
                func_16(0x20, 0x1);
                return 0x1;
            }
            if (global31 & 0x8000)
            {
                func_16(0x21, 0x1);
                return 0x1;
            }
        }
    }
}

void func_415()
{
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
    }
    if (ControlModule(0x2713, 0x3))
    {
        if (WorkModule(0x6, 0x11000002) <= 0)
        {
            WorkModule(0x17, 0x1e00002a);
        }
    }
    if (WorkModule(0x6, 0x11000009) > 0)
    {
        WorkModule(0xa, 0x11000009);
    }
    func_404();
}

void func_416()
{
    WorkModule(0, WorkModuleF(0, 0x20000c9), 0x3);
    WorkModule(0x2710, 0x21000003);
    HitModule(0x2710, 0x2);
    func_22(0xf0, 0, 1.0f);
    SoundModule(0x2710, 0x62);
    func_78(func_417);
}

void func_417()
{
    if (MotionModule(0x2712))
    {
        func_16(0x5a, 0);
        return;
    }
    if (global18 == 0)
    {
        func_16(0x5b, 0);
        return;
    }
}

void func_418()
{
    func_22(0x2e, 0, 1.0f);
    ControlModule(0x2718, 0x9, 0);
    func_78(func_419);
}

void func_419()
{
    if (global18 == 0)
    {
        func_16(0x5b, 0);
        return;
    }
}

void func_420()
{
    if (FighterUtil(0))
    {
        WorkModule(0x11, 0x2100001e);
    }
    else
    {
        WorkModule(0x12, 0x2100001e);
    }
    if (WorkModule(0x10, 0x2100001e))
    {
        func_22(0xd5, 0, 1.0f);
    }
    else
    {
        func_22(0xdf, 0, 1.0f);
    }
    func_78(func_421);
}

void func_421()
{
    if (!GroundModule(0x2722, 0x8))
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x5c, 0);
            return;
        }
    }
}

void func_422()
{
    int var0;
    if (WorkModule(0x10, 0x2100001e))
    {
        func_22(0xf3, 0, 1.0f);
    }
    else
    {
        func_22(0xf4, 0, 1.0f);
    }
    var0 = WorkModule(0x6, 0x12000311) + 0x1;
    WorkModule(0x7, var0, 0x11000011);
    if (!StopModule(0x1))
    {
        func_424();
    }
    global16 = func_424;
    func_78(func_423);
}

void func_423()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x10, 0x2000006f))
        {
            func_16(0x5e, 0);
            return;
        }
        if (global18 == 0)
        {
            func_16(0x5d, 0);
            return;
        }
    }
}

void func_424()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000011);
    if (var0 > 0)
    {
        var0--;
        if (var0 <= 0 && WorkModule(0x10, 0x21000022) == 0)
        {
            HitModule(0x2710, 0);
            WorkModule(0x2710, 0x21000022);
        }
        WorkModule(0x7, var0, 0x11000011);
    }
}

void func_425()
{
    func_22(0xf1, 0, 1.0f);
    func_78(func_426);
}

void func_426()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_96() || WorkModule(0x10, 0x2000006f))
    {
        if (global18 == 0)
        {
            func_16(0x5e, 0);
            return;
        }
    }
}

void func_427()
{
    func_22(0xf5, 0, 1.0f);
    func_78(func_428);
}

void func_428()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (global5 == 0x63)
    {
        if (CancelModule(0x2713) == 0x1 && func_39() != 0)
        {
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_429()
{
    int var0;
    var0 = global6;
    if (var0 == 0x1c || var0 == 0x1e)
    {
        if (WorkModule(0x10, 0x2100000d) == 0)
        {
            func_398();
        }
    }
    else
    {
        EffectModule(0x2723, 0x1000013, 0x1, 0x1);
        EffectModule(0x2723, 0x1000014, 0x1, 0x1);
    }
}

void func_430()
{
    int var0;
    var0 = global6;
    if (var0 == 0x1c || var0 == 0x1e)
    {
        
    }
    else
    {
        EffectModule(0x2723, 0x1000013, 0x1, 0x1);
        EffectModule(0x2723, 0x1000014, 0x1, 0x1);
    }
}

void func_431()
{
    
}

void func_432()
{
    int var0;
    func_430();
    var0 = global6;
    if (var0 == 0x1c)
    {
        if (WorkModule(0x10, 0x2000004e) == 0)
        {
            MotionModule(0x8, 0x48);
            MotionModule(0x5, 0);
        }
    }
}

void func_433()
{
    
}

void func_434()
{
    
}

void func_435()
{
    
}

void func_436()
{
    
}

void func_437()
{
    
}

void func_438()
{
    
}

void func_439()
{
    func_440();
}

void func_440()
{
    ShieldModule(0x2710, 0x2, 0);
}

void func_441()
{
    func_442();
}

void func_442()
{
    func_449();
    func_465();
}

void func_443()
{
    func_444();
}

void func_444()
{
    func_453();
    func_465();
}

void func_445()
{
    func_446();
}

void func_446()
{
    ShieldModule(0x2711, 0x2, 0);
}

void func_447()
{
    func_448();
}

void func_448()
{
    ShieldModule(0x2710, 0x2, 0);
    func_455();
}

void func_449()
{
    func_450();
}

void func_450()
{
    func_455();
}

void func_451()
{
    func_452();
}

void func_452()
{
    ShieldModule(0x2711, 0x2, 0);
}

void func_453()
{
    func_456();
    func_454();
}

void func_454()
{
    if (BattleObject(0x5d) == 0x1)
    {
        global46 = 0xfe;
        ControlModule(0x271f);
        global24 = 0;
        global31 = 0;
        global29 = 0;
    }
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        WorkModule(0xa, 0x11000003);
    }
}

void func_455()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    if (WorkModule(0x10, 0x2000004e) == 0)
    {
        var0 = WorkModuleF(0, 0x1000006);
        var1 = WorkModuleF(0, 0x1000007);
        var2 = ControlModuleF(0x7);
        var3 = ControlModuleF(0x8);
        var2 = var0 + (var2 - var0) * WorkModuleF(0, 0x20000d4);
        var3 = var1 + (var3 - var1) * WorkModuleF(0, 0x20000d4);
        var4 = MathF(0, var2 * var2 + var3 * var3);
        if (var4 > 1.0f)
        {
            var4 = 1.0f;
        }
        MotionModule(0xa, 1.0f - var4 - MotionModuleF(0x2));
        var5 = MathF(0x1, var3, var2 * PostureModuleF(0)) * (float)0xb4 / M_PI;
        if (var5 > 360.0f)
        {
            var5 -= (float)0x168;
        }
        else if (var5 < (float)0)
        {
            var5 += 360.0f;
        }
        MotionModule(0x34, var5);
        WorkModule(0, var2, 0x1000006);
        WorkModule(0, var3, 0x1000007);
    }
    func_456();
}

void func_456()
{
    float var0;
    float var1;
    float var2;
    int var3;
    var0 = WorkModuleF(0, 0x3) / WorkModuleF(0, 0x20000c2) * WorkModuleF(0, 0x20000d3);
    var1 = WorkModuleF(0, 0x20000c3);
    var2 = WorkModuleF(0, 0x300002d);
    var0 = (var1 + (1.0f - var1) * var0) * var2;
    var3 = 0x1a;
    ModelModule(0, var3, var0, var0, var0);
}

void func_457()
{
    func_465();
}

void func_458()
{
    func_465();
}

void func_459()
{
    func_460();
    func_456();
}

void func_460()
{
    int var0;
    float var1;
    int var2;
    int var3;
    float var4;
    int var5;
    float var6;
    float var7;
    float var8;
    float var9;
    ShieldModule(0x2710, 0x2, 0);
    var0 = 0x4a;
    var1 = WorkModuleF(0, 0x100000b) * WorkModuleF(0, 0x20000cc);
    var2 = WorkModule(0x6, 0x1100000a);
    if (WorkModule(0x10, 0x20000075) == 0x1)
    {
        var1 *= WorkModuleF(0, 0x20000ce);
    }
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        var0 = FighterUtil(0x22);
        var1 *= WorkModuleF(0, 0x20000d7);
    }
    var1 += WorkModuleF(0, 0x20000cd);
    var3 = (int)var1;
    if (var2 != 0x50000000)
    {
        CaptureModule(0xc, var2);
        var4 = (float)(var3 + WorkModule(0x6, 0x120000df));
        var4 = var4 * WorkModuleF(0, 0x20000cf);
        var5 = (int)var4;
        WorkModule(0x7, var5, 0x10000082);
    }
    WorkModule(0x7, var3, 0x11000009);
    var6 = sys_40(0x10, var0);
    func_22(var0, 0, var6);
    var7 = var1 * WorkModuleF(0, 0x20000d0);
    if (WorkModule(0x6, 0x11000003) > 0)
    {
        var7 *= WorkModuleF(0, 0x20000d8);
    }
    if (var7 > WorkModuleF(0, 0x20000d1))
    {
        var7 = WorkModuleF(0, 0x20000d1);
    }
    var8 = var7 * -WorkModuleF(0, 0x100000c);
    var9 = 0;
    KineticModule(0xe, 0x4, 0xb, var8, var9, 0, 0, 0);
    KineticModule(0xb, 0x4);
}

void func_461()
{
    func_462();
}

void func_462()
{
    func_456();
    func_465();
}

void func_463()
{
    func_464();
}

void func_464()
{
    func_453();
    func_465();
}

void func_465()
{
    int var0;
    int var1;
    float var2;
    float var3;
    int var4;
    float var5;
    float var6;
    var0 = WorkModule(0x6, 0x11000006);
    if (var0 > 0)
    {
        if (WorkModule(0x10, 0x2100000e) == 0)
        {
            BattleObject(0x7b);
            var1 = BattleObject(0x77, 0x37);
            var2 = WorkModuleF(0, 0x9000069 + var1 - 0x1);
            AttackModule(0x271a, 0, var2);
            var3 = WorkModuleF(0, 0x300002d) * WorkModuleF(0, 0x900006f + var1 - 0x1);
            AttackModule(0x271b, 0, var3);
            BattleObject(0x7c);
            var4 = EffectModule(0x30);
            var5 = WorkModuleF(0, 0x1000009);
            var6 = var3 / var5;
            EffectModule(0x19, var4, var6, var6, var6);
            WorkModule(0x2710, 0x2100000e);
        }
        var0--;
        if (var0 <= 0)
        {
            AttackModule(0x2718, 0);
        }
        WorkModule(0x7, var0, 0x11000006);
    }
}

void func_466()
{
    func_467();
}

void func_467()
{
    ShieldModule(0x2711, 0x2, 0);
    EffectModule(0x20, 0x1b);
}

void func_468()
{
    EffectModule(0x4, 0x1000003, 0x1a);
    ControlModule(0x2714, 0x19, 0);
}

int func_469()
{
    if (gm_ar_pre(0x1, 0, 0, 0, 0) == 0) // in the air run: in the air (v5)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    }
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

int func_470()
{
    if (WorkModule(0x2712, 0x2000000b))
    {
        StatusModule(0x2711, 0xd7);
        return 0x1;
    }
    else if (WorkModule(0x2712, 0x2000000f))
    {
        if (WorkModule(0x6, 0x10000041) < 0x2)
        {
            StatusModule(0x2711, 0xa3);
            return 0x1;
        }
    }
    else if (ItemModule(0x11) == 0x6c)
    {
        StatusModule(0x2711, 0xa0);
        return 0x1;
    }
    return 0;
}

void func_471()
{
    int var0;
    var0 = 0x1;
    if (KineticModule(0x18) == var0)
    {
        var0 = 0x32;
    }
    StatusModule(0x5, 0x2, var0, 0x5, 0x4, 0x1, 0x20, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x1000010, 0, 0x4);
}

int func_472()
{
    if (func_470() != 0)
    {
        return 0x1;
    }
    func_471();
    return 0;
}

int func_473()
{
    if (WorkModule(0x2712, 0x2000000b))
    {
        StatusModule(0x2711, 0xd7);
        return 0x1;
    }
    else if (WorkModule(0x2712, 0x2000000f))
    {
        if (WorkModule(0x6, 0x10000041) < 0x10000041)
        {
            StatusModule(0x2711, 0xa4);
            return 0x1;
        }
    }
    else if (ItemModule(0x11) == 0x6c)
    {
        StatusModule(0x2711, 0xa0);
        return 0x1;
    }
    return 0;
}

int func_474()
{
    if (func_473() != 0)
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x2, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x1000010, 0, 0x8);
    return 0;
}

int func_475()
{
    if (WorkModule(0x2712, 0x2000000b))
    {
        StatusModule(0x2711, 0xd7);
        return 0x1;
    }
    else if (WorkModule(0x2712, 0x2000000f) && WorkModule(0x6, 0x10000041) < 0x2)
    {
        StatusModule(0x2711, 0xa4);
        return 0x1;
    }
    else if (ItemModule(0x11) == 0x6c)
    {
        StatusModule(0x2711, 0xa0);
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x10, 0, 0x8);
    return 0;
}

int func_476()
{
    if (func_548())
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0x82, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x1000010, 0, 0);
    return 0;
}

int func_477()
{
    if (func_548())
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0x82, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x1000010, 0, 0);
    return 0;
}

int func_478()
{
    if (func_558())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, func_559(), 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

int func_479()
{
    if (func_558())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, func_559(), 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

int func_480()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0x4, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x10, 0x8, 0);
    return 0;
}

int func_481()
{
    return func_478();
}

int func_482()
{
    StatusModule(0x5, 0x2, 0x8, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

int func_483()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x2, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

int func_484()
{
    StatusModule(0x5, 0, 0x9, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

int func_485()
{
    StatusModule(0x5, 0x2, 0xa, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x542, 0, 0, 0);
    return 0;
}

int func_486()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x10, 0, 0);
    return 0;
}

void func_487()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1000007b);
    var1 = WorkModule(0x6, 0x12000020) + var0;
    if (global47 >= var1 || global49 <= 0)
    {
        WorkModule(0x2710, 0x2100000d);
    }
    WorkModule(0x7, 0, 0x1000007b);
    func_76();
    WorkModule(0x16, 0x1e000002);
    WorkModule(0x16, 0x1e000064);
    WorkModule(0x16, 0x1e00005c);
    WorkModule(0x16, 0x1e000076);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x17, 0x1e000099);
    if (WorkModule(0x10, 0x2000004c))
    {
        WorkModule(0x2710, 0x21000005);
    }
    func_78(func_488);
}

void func_488()
{
    if (func_71(global57))
    {
        return 0x1;
    }
    if (gm_ar_move_update(0)) // the air run's ground jump (v5)
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000099))
    {
        func_16(0xb, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (global18 == 0x2 && gm_ar_on == 0) // (air run's jump squat: in the air, v5)
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000064))
    {
        if (global24 & 0x4000)
        {
            if (global18 == 0)
            {
                func_16(0x154, 0x1);
                return;
            }
        }
    }
    if (func_45())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e00005c))
    {
        if (global31 & 0x8)
        {
            if (global18 == 0)
            {
                func_16(0x31, 0x1);
                return;
            }
        }
    }
}

void func_489()
{
    int var0;
    float var1;
    float var2;
    int var3;
    func_546();
    var0 = MotionModule(0x7);
    var1 = MotionModuleF(0x1);
    var2 = MotionModuleF(0xa);
    var3 = MotionModule(0, var0);
    if (var1 + var2 >= (float)var3)
    {
        func_20(0x2);
        GroundModule(0x2710, 0x5);
        KineticModule(0, 0x1);
        WorkModule(0x16, 0x1e000099);
    }
}

int func_490(int arg0)
{
    int var1;
    func_76();
    ControlModule(0x271b);
    func_40();
    func_564();
    if (WorkModule(0x10, 0x20000039))
    {
        var1 = 0x1a;
    }
    else
    {
        if (func_89() >= WorkModuleF(0, 0x2000021))
        {
            if (WorkModule(0x10, 0x21000005))
            {
                var1 = 0x1c;
            }
            else
            {
                var1 = 0x1b;
            }
        }
        else if (WorkModule(0x10, 0x21000005))
        {
            var1 = 0x1a;
        }
        else
        {
            var1 = 0x19;
        }
        if (WorkModule(0x10, 0x20000016))
        {
            SoundModule(0x2710, 0x350063);
        }
    }
    if (arg0 != 0xffffffff)
    {
        var1 = arg0;
    }
    func_22(var1, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    return var1;
}

void func_491()
{
    if (WorkModule(0x10, 0x2000004b) == 0x1)
    {
        if (WorkModuleF(0, 0x1a) > 0)
        {
            ItemModule(0x27, 0x63, 0x3);
        }
    }
}

void func_492()
{
    if (gm_ar_jump) // the ground jump out of the air run leaves his double jump (v5)
    {
        gm_ar_jump = 0;
        WorkModule(0x7, 0x1, 0x10000001);
    }
    func_491();
    func_490(0xffffffff);
    func_78(func_493);
}

void func_493()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_41())
    {
        return 0x1;
    }
    if (func_565())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    func_555();
}

void func_494()
{
    if (WorkModule(0x10, 0x2000004b) == 0x1)
    {
        if (WorkModuleF(0, 0x1a) > 0)
        {
            ItemModule(0x27, 0x63, 0x3);
        }
    }
}

void func_495()
{
    func_494();
    func_496(0, 0);
    func_78(func_497);
}

int func_496(int arg0, int arg1)
{
    int var2;
    func_76();
    ControlModule(0x271b);
    if (global4 == 0xc)
    {
        WorkModule(0x2710, 0x2000006c);
        WorkModule(0x7, WorkModule(0x6, 0x120000ad), 0x11000003);
    }
    func_40();
    func_564();
    if (arg1 == 0)
    {
        WorkModule(0x9, 0x10000001);
    }
    if (WorkModule(0x6, 0x1300010d) != 0)
    {
        if (WorkModule(0x2712, 0x20000019) == 0)
        {
            WorkModule(0x2710, 0x2100000f);
        }
    }
    var2 = 0xffffffff;
    if (arg0 != 0)
    {
        var2 = arg0;
    }
    else if (func_89() >= WorkModuleF(0, 0x2000021))
    {
        var2 = 0x1e;
    }
    else
    {
        var2 = 0x1d;
    }
    if (var2 != 0xffffffff)
    {
        func_22(var2, 0, 1.0f);
    }
    if (WorkModule(0x2712, 0x20000016))
    {
        SoundModule(0x2710, 0x350064);
    }
    WorkModule(0x2711, 0x2000005c);
    if (!StopModule(0x1))
    {
        func_551();
    }
    global16 = func_551;
    return var2;
}

int func_497()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_41())
    {
        return 0x1;
    }
    if (func_565())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0x2)
        {
            func_16(0xf, 0);
            return 0x1;
        }
    }
    if (WorkModule(0x6, 0x1300010d) != 0)
    {
        if (WorkModule(0x2712, 0x20000019) == 0)
        {
            if (func_566())
            {
                return 0x1;
            }
        }
    }
    func_555();
    return 0;
}

void func_498()
{
    int var0;
    func_75();
    func_76();
    ControlModule(0x271b);
    WorkModule(0x9, 0x10000001);
    func_40();
    if (WorkModule(0x6, 0x1300010d) != 0)
    {
        if (WorkModule(0x2712, 0x20000019) == 0)
        {
            WorkModule(0x2710, 0x2100000f);
        }
    }
    KineticModule(0, 0x3);
    var0 = func_499();
    func_22(var0, 0, 1.0f);
    WorkModule(0x2711, 0x2000005c);
    if (!StopModule(0x1))
    {
        func_552();
    }
    global16 = func_552;
    func_78(func_500);
}

int func_499()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x10000001);
    var1 = WorkModule(0x6, 0x13000022);
    if (var0 > var1)
    {
        var0 = var1;
    }
    if (var0 == 0x2)
    {
        return 0x1f;
    }
    else if (var0 == 0x3)
    {
        return 0x20;
    }
    else if (var0 == 0x4)
    {
        return 0x21;
    }
    else if (var0 == 0x5)
    {
        return 0x22;
    }
    return 0x23;
}

void func_500()
{
    int var0;
    if (func_41())
    {
        return;
    }
    if (WorkModule(0x6, 0x1300010d) != 0)
    {
        if (WorkModule(0x2712, 0x20000019) == 0)
        {
            if (func_566())
            {
                return;
            }
        }
    }
    var0 = WorkModule(0x6, 0x10000001);
    if (WorkModule(0x6, 0x10000001) == WorkModule(0x6, 0x10000002))
    {
        if (MotionModule(0x2712) && global18 == 0x2)
        {
            func_16(0xf, 0);
            return;
        }
    }
    else if (MotionModule(0x2712) && global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_501()
{
    float var0;
    var0 = MotionModuleF(0x1); // the Run motion's frame (air run, v5)
    func_502();
    rolloff_fall_speed(); // roll-off: speed carried off the ledge x rolloff_air_speed_mult() (universal mechanics)
    gm_ar_fall_main(var0); // the air run: Run motion, X cap off (v5)
    func_78(func_503);
}

void func_502()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    func_40();
    var0 = 0x24;
    var1 = MotionModule(0x7);
    WorkModule(0x2711, 0x2000004f);
    if (global5 == 0x1)
    {
        if (MotionModule(0xc, 0x30) == 0x1)
        {
            var2 = MotionModuleF(0x1);
            var0 = 0x2f;
            if (var1 == 0xa)
            {
                var3 = WorkModuleF(0, 0x300010e);
                var4 = WorkModuleF(0, 0x300010f);
            }
            else if (var1 == 0xb)
            {
                var3 = WorkModuleF(0, 0x3000110);
                var4 = WorkModuleF(0, 0x3000111);
            }
            else
            {
                var3 = WorkModuleF(0, 0x3000112);
                var4 = WorkModuleF(0, 0x3000113);
            }
            if (var3 > var4)
            {
                if (var2 < var4 || var2 >= var3)
                {
                    var0 = 0x30;
                }
            }
            else if (var2 >= var3 && var2 < var4)
            {
                var0 = 0x30;
            }
            WorkModule(0x11, 0x2100000e);
        }
    }
    else if (global5 == 0x4 || global5 == 0x3)
    {
        if (MotionModule(0xc, 0x32) == 0x1)
        {
            if (global5 == 0x3)
            {
                var2 = 0;
            }
            else
            {
                var2 = MotionModuleF(0x1);
            }
            var0 = 0x31;
            var3 = WorkModuleF(0, 0x3000114);
            var4 = WorkModuleF(0, 0x3000115);
            if (var3 > var4)
            {
                if (var2 < var4 || var2 >= var3)
                {
                    var0 = 0x32;
                }
            }
            else if (var2 >= var3 && var2 < var4)
            {
                var0 = 0x32;
            }
            WorkModule(0x11, 0x2100000e);
        }
        WorkModule(0x2710, 0x2000004f);
    }
    func_22(var0, 0, 1.0f);
    WorkModule(0x16, 0x1e00002c);
    WorkModule(0x16, 0x1e00002b);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
}

void func_503()
{
    if (gm_ar_fall_update()) // the air run (v5)
    {
        return 0x1;
    }
    if (func_56())
    {
        return 0x1;
    }
    if (func_549())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00002c))
    {
        if (!ControlModule(0x2724))
        {
            if (global24 & 0x10)
            {
                if (WorkModule(0x2712, 0x2100000d))
                {
                    if (WorkModule(0x6, 0x11000005) <= WorkModule(0x6, 0x12000027))
                    {
                        func_16(0xb, 0x1);
                        return;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e00002b))
    {
        if (global32 >= WorkModuleF(0, 0x2000023))
        {
            if (global31 & 0x10)
            {
                if (ControlModule(0x271c))
                {
                    if (WorkModule(0x2712, 0x2100000d))
                    {
                        if (WorkModule(0x6, 0x11000005) <= WorkModule(0x6, 0x12000027))
                        {
                            func_16(0xb, 0x1);
                            return;
                        }
                    }
                }
            }
        }
    }
    if (func_41())
    {
        return;
    }
    if (WorkModule(0x10, 0x2100000e) == 0x1)
    {
        if (MotionModule(0x2712) == 0x1)
        {
            func_22(0x24, 0, 1.0f);
            WorkModule(0x12, 0x2100000e);
        }
    }
    func_555();
}

void func_504()
{
    func_505();
    func_78(func_506);
}

void func_505()
{
    func_40();
    func_22(0x27, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
}

void func_506()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_549())
    {
        return 0x1;
    }
    if (func_41())
    {
        return;
    }
    func_555();
}

void func_507()
{
    func_508();
    func_510();
    func_78(func_511);
}

void func_508()
{
    if (func_109())
    {
        func_562();
        if (!StopModule(0x1))
        {
            func_560();
        }
        global16 = func_560;
    }
}

float func_509()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (global5 == 0x22)
    {
        var0 = WorkModuleF(0, 0);
        if (var0 != 0)
        {
            var1 = (float)WorkModule(0x6, 0x120000bf) * MotionModuleF(0x9) - 0.009999999776482582f;
        }
        else
        {
            var1 = WorkModuleF(0, 0x3000028);
        }
    }
    else if (global5 == 0x46 || global5 == 0x13d)
    {
        var2 = WorkModuleF(0, 0x3000028);
        var3 = (float)WorkModule(0x6, 0x1000003e);
        if (var3 > var2)
        {
            var1 = var3;
        }
        else
        {
            var1 = var2;
        }
    }
    else if (global5 == 0xf1)
    {
        var1 = (float)WorkModule(0x6, 0x10000076);
    }
    else
    {
        var1 = WorkModuleF(0, 0x3000028);
    }
    return var1;
}

void func_510()
{
    float var0;
    var0 = func_509();
    WorkModule(0, var0, 0x1000006);
}

void func_511()
{
    if (func_512())
    {
        return;
    }
}

int func_512()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (func_109())
    {
        if (func_563())
        {
            return 0x1;
        }
        if (func_561())
        {
            return 0x1;
        }
    }
    else if (MotionModule(0x2712))
    {
        func_16(0, 0);
        return 0x1;
    }
    return 0;
}

void func_513()
{
    func_514();
    func_78(func_515);
}

void func_514()
{
    func_22(0x3a, 0, 1.0f);
    if (func_109())
    {
        func_562();
        if (!StopModule(0x1))
        {
            func_560();
        }
        global16 = func_560;
    }
}

void func_515()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_109())
    {
        if (func_563())
        {
            return 0x1;
        }
        if (func_561())
        {
            return 0x1;
        }
    }
    else if (MotionModule(0x2712))
    {
        func_16(0, 0);
        return;
    }
}

void func_516()
{
    if (WorkModule(0x2712, 0x2100000e) == 0 && WorkModule(0x2712, 0x2100000d) == 0x1)
    {
        WorkModule(0x19, 0x1f000000);
        WorkModule(0x19, 0x1f000001);
        WorkModule(0x19, 0x1f000002);
        WorkModule(0x19, 0x1f000003);
        WorkModule(0x19, 0x1f000004);
        WorkModule(0x19, 0x1f000005);
        WorkModule(0x19, 0x1f000006);
        WorkModule(0x19, 0x1f000007);
        WorkModule(0x2710, 0x2100000e);
    }
    if (WorkModule(0x2712, 0x21000010) == 0x1)
    {
        WorkModule(0x16, 0x1e00000b);
        WorkModule(0x2711, 0x21000010);
    }
    else
    {
        WorkModule(0x17, 0x1e00000b);
    }
}

void func_517()
{
    func_518();
    func_78(func_519);
}

void func_518()
{
    if (func_109())
    {
        if (!StopModule(0x1))
        {
            func_516();
        }
        global16 = func_516;
    }
}

int func_519()
{
    int var0;
    int var1;
    var0 = func_109();
    if (var0)
    {
        var1 = WorkModule(0x10, 0x21000009) == 0;
        if (func_43())
        {
            return;
        }
        if (func_44())
        {
            return;
        }
        if (func_46())
        {
            return;
        }
        if (func_47())
        {
            return;
        }
        if (func_48())
        {
            return;
        }
        if (func_49())
        {
            return;
        }
        if (func_51())
        {
            return;
        }
        if (func_52(var1))
        {
            return;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (var0)
    {
        if (func_563() == 0x1)
        {
            return 0x1;
        }
    }
    else if (MotionModule(0x2712))
    {
        func_16(0, 0);
        return 0x1;
    }
    return 0;
}

void func_520()
{
    func_507();
}

void func_521()
{
    ControlModule(0x271b);
    WorkModule(0x16, 0x1e000020);
    WorkModule(0x16, 0x1e000021);
    func_22(0x41, 0, 1.0f);
    func_78(func_522);
}

void func_522()
{
    if (func_56())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000020))
    {
        if (MotionModule(0x2712))
        {
            if (global18 == 0x2)
            {
                func_16(0x7f, 0);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000021))
    {
        if (global18 == 0)
        {
            func_16(0x80);
            return;
        }
    }
}

void func_523()
{
    WorkModule(0x2710, 0x20000019);
    WorkModule(0x16, 0x1e000021);
    WorkModule(0x16, 0x1e00004f);
    WorkModule(0x19, 0x1f000008);
    func_78(func_524);
}

void func_524()
{
    if (func_56())
    {
        return 0x1;
    }
    if (global18 == 0 && MotionModuleF(0x1) >= WorkModuleF(0, 0x200004a) && KineticModuleF(0x2, 0x1) >= WorkModuleF(0, 0x200004b))
    {
        func_16(0x80);
        return;
    }
    if (func_55())
    {
        return;
    }
    if (global18 == 0x2)
    {
        if (ControlModule(0x2710, 0x2) || ControlModule(0x2710, 0x1) || WorkModule(0x2712, 0x2100000d))
        {
            func_16(0x82);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e00004f))
    {
        if (ControlModule(0x2710, 0))
        {
            if (global18 == 0x2)
            {
                func_16(0x81);
                return;
            }
        }
    }
}

void func_525()
{
    if (MotionModule(0xc, 0x46))
    {
        func_22(0x46, 0, 1.0f);
        WorkModule(0x16, 0x1e00000e);
    }
    else
    {
        WorkModule(0x16, 0x1e00000f);
    }
    func_78(func_526);
}

void func_526()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0xc, 0x46))
    {
        if (WorkModule(0x15, 0x1e00000e))
        {
            if (MotionModule(0x2712))
            {
                if (global18 == 0)
                {
                    func_16(0x50, 0);
                    return;
                }
            }
        }
    }
    else if (WorkModule(0x15, 0x1e00000f))
    {
        if (global18 == 0)
        {
            func_16(0x54, 0);
            return;
        }
    }
}

void func_527()
{
    WorkModule(0x19, 0x1f000008);
    func_22(0x44, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_528);
}

void func_528()
{
    if (func_55())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x6, 0x10000001) < WorkModule(0x6, 0x10000002))
        {
            func_16(0xf, 0);
            return;
        }
        else
        {
            func_16(0x10, 0);
            return;
        }
    }
}

void func_529()
{
    WorkModule(0x19, 0x1f000008);
    func_22(0x45, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_530);
}

void func_530()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_55())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x6, 0x10000001) < WorkModule(0x6, 0x10000002))
        {
            func_16(0xf, 0);
            return;
        }
        else
        {
            func_16(0x10, 0);
            return;
        }
    }
}

void func_531()
{
    
}

void func_532()
{
    
}

void func_533()
{
    WorkModule(0x2711, 0x2000006c);
}

void func_534()
{
    if (TurnModule(0) && TurnModule(0x1) == 0)
    {
        TurnModule(0x2711);
    }
}

void func_535()
{
    
}

void func_536()
{
    
}

void func_537()
{
    
}

void func_538()
{
    
}

void func_539()
{
    
}

void func_540()
{
    
}

void func_541()
{
    
}

void func_542()
{
    
}

void func_543()
{
    
}

void func_544()
{
    
}

void func_545()
{
    
}

void func_546()
{
    func_547(0x2100000d);
}

void func_547(int arg0)
{
    if (WorkModule(0x10, arg0))
    {
        if (ControlModule(0x2713, 0x2))
        {
            WorkModule(0x2710, 0x21000005);
        }
    }
    else if (global32 < WorkModuleF(0, 0x2000022))
    {
        WorkModule(0x2710, 0x21000005);
    }
}

int func_548()
{
    if (WorkModule(0x2712, 0x2000001b))
    {
        StatusModule(0x2711, 0x4c);
        return 0x1;
    }
    else if (WorkModule(0x2712, 0x2000000b))
    {
        StatusModule(0x2711, 0xd8);
        return 0x1;
    }
    else if (ItemModule(0x11) == 0x6c)
    {
        StatusModule(0x2711, 0xa1);
        return 0x1;
    }
    return 0;
}

int func_549()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        func_16(0xd8, 0);
        return 0x1;
    }
    return 0;
}

void func_550()
{
    if (WorkModule(0x1c, 0x1f00000e))
    {
        func_105();
        func_104();
    }
    func_553();
}

void func_551()
{
    if (ControlModule(0x2712, 0x2))
    {
        WorkModule(0x9, 0x11000002);
    }
    else
    {
        WorkModule(0x7, 0, 0x11000002);
    }
    func_550();
    if (WorkModule(0x2712, 0x2100000f))
    {
        func_557();
    }
    if (WorkModule(0xf, 0x11000003))
    {
        WorkModule(0x2711, 0x2000006c);
    }
}

void func_552()
{
    if (ControlModule(0x2712, 0x2))
    {
        WorkModule(0x9, 0x11000002);
    }
    else
    {
        WorkModule(0x7, 0, 0x11000002);
    }
    func_550();
    if (WorkModule(0x10, 0x2100000f))
    {
        func_557();
    }
}

void func_553()
{
    if (func_554())
    {
        func_76();
        WorkModule(0x2710, 0x21000001);
        if (WorkModuleF(0, 0x24) > 0)
        {
            GroundModule(0x8, 0x1);
        }
        WorkModule(0x2710, 0x2000006b);
    }
}

int func_554()
{
    float var0;
    if (WorkModule(0x10, 0x21000001))
    {
        return 0;
    }
    if (KineticModule(0x4, 0x2) == 0 || KineticModule(0x5, 0x2) == 0x1)
    {
        return 0;
    }
    var0 = KineticModuleF(0x1, 0x1);
    if (global32 <= WorkModuleF(0, 0x2000046) && global47 < WorkModule(0x6, 0x12000047) && var0 < 0)
    {
        if (var0 >= -WorkModuleF(0, 0x300001b))
        {
            return 0x1;
        }
    }
    return 0;
}

void func_555()
{
    if (WorkModule(0x10, 0x20000047) == 0)
    {
        return;
    }
    if (func_556())
    {
        WorkModule(0x2710, 0x21000007);
        WorkModule(0x2711, 0x21000001);
    }
    else
    {
        WorkModule(0x2711, 0x21000007);
    }
}

int func_556()
{
    int var0;
    if (WorkModule(0x6, 0x1000006a) <= 0)
    {
        return 0;
    }
    if (KineticModule(0x4, 0x2) == 0 || KineticModule(0x5, 0x2) == 0x1)
    {
        return 0;
    }
    var0 = ControlModule(0x2712, 0x2);
    if ((var0 || global32 >= WorkModuleF(0, 0x200001f)) && func_91() < 0)
    {
        return 0x1;
    }
    if (var0 && global32 <= WorkModuleF(0, 0x200001a))
    {
        if (WorkModule(0x10, 0x21000007) == 0)
        {
            if (KineticModuleF(0xb, 0x1) > 0)
            {
                KineticModule(0x2719, 0x1);
            }
        }
        return 0x1;
    }
    return 0;
}

void func_557()
{
    float var0;
    float var1;
    if (func_84() >= WorkModuleF(0, 0x2000048))
    {
        if (WorkModule(0x2712, 0x21000011) == 0)
        {
            var0 = (float)global46 * -PostureModuleF(0);
            if (var0 < (float)WorkModule(0x6, 0x12000049))
            {
                WorkModule(0x2710, 0x21000011);
            }
        }
        else
        {
            var1 = (float)global46 * PostureModuleF(0);
            if (var1 < (float)WorkModule(0x6, 0x12000049))
            {
                WorkModule(0x2710, 0x21000012);
            }
        }
    }
}

int func_558()
{
    float var0;
    if (WorkModule(0x2712, 0x2000001b))
    {
        StatusModule(0x2711, 0x4d);
        return 0x1;
    }
    var0 = WorkModuleF(0, 0x28);
    if (var0 > 0)
    {
        StatusModule(0x2711, 0x3);
        return 0x1;
    }
    return 0;
}

int func_559()
{
    if (WorkModule(0x10, 0x21000001) && WorkModuleF(0, 0x24) > 0)
    {
        return 0x10;
    }
    return 0xf;
}

void func_560()
{
    if (WorkModule(0x10, 0x2100000f))
    {
        WorkModule(0x1b, 0x1e000036);
        WorkModule(0x16, 0x1e000034);
        WorkModule(0x2711, 0x2100000f);
    }
    if (!WorkModule(0x10, 0x2100000e))
    {
        if (WorkModule(0x10, 0x2100000d))
        {
            func_38();
            WorkModule(0x1b, 0x1e000034);
            WorkModule(0x16, 0x1e000036);
            WorkModule(0x2710, 0x2100000f);
            WorkModule(0x2710, 0x2100000e);
        }
    }
    if (WorkModule(0x10, 0x21000010))
    {
        WorkModule(0x16, 0x1e00000b);
        WorkModule(0x2711, 0x21000010);
    }
    else
    {
        WorkModule(0x17, 0x1e00000b);
    }
}

int func_561()
{
    if (func_39())
    {
        return 0x1;
    }
    if (func_71(global58))
    {
        return 0x1;
    }
    return 0;
}

void func_562()
{
    WorkModule(0x2710, 0x21000010);
    WorkModule(0x17, 0x1e00000b);
}

int func_563()
{
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e000036))
    {
        if (global32 <= WorkModuleF(0, 0x200001a))
        {
            if (global18 == 0)
            {
                func_16(0x12, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

void func_564()
{
    WorkModule(0x16, 0x1e00001a);
}

int func_565()
{
    if (WorkModule(0x15, 0x1e00001a))
    {
        if (GroundModule(0x2722, 0x1))
        {
            if (global18 == 0x2)
            {
                func_16(0x6a, 0);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_566()
{
    if (WorkModule(0x6, 0x11000002) >= WorkModule(0x6, 0x13000025))
    {
        if (WorkModule(0x2712, 0x21000010))
        {
            if (global18 == 0x2)
            {
                func_16(0x7e, 0x1);
                return 0x1;
            }
        }
    }
    if (WorkModule(0x2712, 0x21000012))
    {
        if (WorkModule(0x2712, 0x21000010))
        {
            if (global18 == 0x2)
            {
                func_16(0x7e, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_567()
{
    if (WorkModule(0x10, 0x2000004b) == 0)
    {
        return 0;
    }
    if (global4 == 0x10a || global4 == 0x10b)
    {
        return 0;
    }
    if ((ControlModule(0x2712, 0x2) || global32 >= WorkModuleF(0, 0x200001f)) && func_91() < 0)
    {
        func_16(0x10a, 0x1);
        return 0x1;
    }
    return 0;
}

int func_568()
{
    StatusModule(0x5, 0x2, 0x47, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0x762, 0x10, 0x800, 0x4);
    return 0;
}

void func_569()
{
    ControlModule(0x271a);
    ControlModule(0x271b);
    ItemModule(0xf, 0);
    WorkModule(0x16, 0x1e00001c);
    WorkModule(0x16, 0x1e00001b);
    func_40();
    WorkModule(0x1a, 0x1f000008);
    WorkModule(0x9, 0x10000041);
    SoundModule(0x2710, 0x350021);
    if (WorkModule(0x10, 0x20000016))
    {
        SoundModule(0x2710, 0x350063);
    }
    func_22(0x15b, 0, 1.0f);
    func_78(func_570);
}

void func_570()
{
    float var0;
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xa5, 0);
        return;
    }
    if (global18 == 0)
    {
        var0 = KineticModuleF(0x1, 0x1);
        if (WorkModule(0x15, 0x1e00001c) && WorkModule(0x6, 0x1000000d) < WorkModule(0x6, 0x13000029) && var0 < WorkModuleF(0, 0x3000159))
        {
            func_16(0x17, 0);
            return;
        }
        if (WorkModule(0x15, 0x1e00001b) && var0 < WorkModuleF(0, 0x3000159))
        {
            func_16(0x16, 0);
        }
    }
}

void func_571()
{
    
}

int func_572()
{
    StatusModule(0x5, 0x2, 0x48, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0x762, 0x10, 0x800, 0x8);
    return 0;
}

void func_573()
{
    func_574();
    func_78(func_575);
}

void func_574()
{
    ControlModule(0x271a);
    ControlModule(0x271b);
    ItemModule(0xf, 0);
    WorkModule(0x9, 0x10000001);
    func_40();
    WorkModule(0x9, 0x10000041);
    SoundModule(0x2710, 0x350022);
    if (WorkModule(0x10, 0x20000016))
    {
        SoundModule(0x2710, 0x350064);
    }
    WorkModule(0x2711, 0x2000005c);
    func_22(0x15c, 0, 1.0f);
}

void func_575()
{
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xa5, 0);
        return;
    }
    func_555();
}

void func_576()
{
    
}

int func_577()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0x762, 0x10, 0, 0);
    return 0;
}

void func_578()
{
    ItemModule(0xf, 0);
    func_22(0x15d, 0, 1.0f);
    func_40();
    func_78(func_579);
}

void func_579()
{
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
    func_555();
}

void func_580()
{
    
}

void func_581()
{
    float var0;
    int var1;
    float var2;
    float var3;
    if (global4 == 0xe)
    {
        WorkModule(0x7, 0x25, 0x11000002);
        WorkModule(0x7, 0x26, 0x11000003);
        if (WorkModule(0x10, 0x2000005f))
        {
            var0 = WorkModuleF(0, 0x20000a8);
            KineticModule(0x11, 0x1, var0);
        }
    }
    else if (global4 == 0xf)
    {
        WorkModule(0x7, 0x28, 0x11000002);
        WorkModule(0x7, 0x29, 0x11000003);
    }
    else if (global4 == 0x10)
    {
        WorkModule(0x7, 0x2b, 0x11000002);
        WorkModule(0x7, 0x2c, 0x11000003);
        var1 = WorkModule(0x6, 0x10000000);
        var2 = PostureModuleF(0x2);
        AudienceManager(0x1, var1, var2);
        EffectModule(0x1f, 0x18, 0);
    }
    WorkModule(0x7, 0xffffffff, 0x11000004);
    WorkModule(0, 0, 0x1000006);
    var3 = WorkModuleF(0, 0x1);
    if (var3 != 1.0f)
    {
        KineticModule(0x6, 0x2, var3);
    }
    if (global5 == 0x1 || global5 == 0x4 || global5 == 0x3)
    {
        WorkModule(0x2710, 0x2100000d);
    }
}

void func_582()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    float var5;
    int var6;
    if (WorkModule(0x10, 0x2100000e) == 0 && gm_ar_on == 0) // (air run: the Run motion, v5)
    {
        if (WorkModule(0x10, 0x2000004e) == 0)
        {
            var0 = WorkModuleF(0, 0x1000006);
            var1 = (global48 - var0) * WorkModuleF(0, 0x2000029);
            var0 += var1;
            var2 = func_13(var0);
            WorkModule(0, var0, 0x1000006);
            var3 = MotionModuleF(0x2);
            if (var2 < WorkModuleF(0, 0x200002a))
            {
                MotionModule(0x9);
                MotionModule(0xa, 1.0f - var3);
                WorkModule(0x7, 0xffffffff, 0x11000004);
            }
            else
            {
                var4 = WorkModule(0x6, 0x11000004);
                var5 = var0 * PostureModuleF(0);
                if (var5 > (float)0)
                {
                    var6 = WorkModule(0x6, 0x11000002);
                }
                else
                {
                    var6 = WorkModule(0x6, 0x11000003);
                }
                if (var6 != var4)
                {
                    MotionModule(0x9);
                    MotionModule(0x8, var6, 0x1, MotionModuleF(0x1));
                    WorkModule(0x7, var6, 0x11000004);
                }
                MotionModule(0xa, 1.0f - var2 - var3);
            }
        }
    }
    if (WorkModule(0x10, 0x2100000d))
    {
        WorkModule(0x9, 0x11000005);
    }
}

void func_583()
{
    MotionModule(0x9);
    WorkModule(0, 1.0f, 0x1);
    if (global4 == 0x10)
    {
        EffectModule(0x20, 0x18);
    }
}

void func_584()
{
    int var0;
    float var1;
    float var2;
    var0 = WorkModule(0x6, 0x1300000c);
    if (var0 == 0)
    {
        
    }
    var1 = (float)var0;
    var2 = (float)MotionModule(0, 0x18) / var1;
    if (var2 < 1.0f)
    {
        var2 += 0.0010000000474974513f;
    }
    func_22(0x18, 0, var2);
}

void func_585()
{
    float var0;
    var0 = PostureModuleF(0);
    if (global48 * var0 < WorkModuleF(0, 0x2000006))
    {
        BattleObject(0x1d, var0, 0x1);
    }
}

void func_586()
{
    float var0;
    float var1;
    int var2;
    int var3;
    int var4;
    if (global4 == 0x16 || global4 == 0x1a)
    {
        if (global4 == 0x1a)
        {
            EffectModule(0x2f, 0x1);
        }
        var0 = 1.0f;
        if (global5 == 0x22)
        {
            var1 = WorkModuleF(0, 0);
            if (var1 != 0)
            {
                var2 = MotionModule(0, 0x3b);
                var0 = (float)var2 / var1;
            }
        }
        else if (global5 == 0x46 || global5 == 0x13d)
        {
            var1 = (float)WorkModule(0x6, 0x1000003e);
            var2 = MotionModule(0, 0x3b);
            if (var1 > (float)var2)
            {
                var0 = (float)var2 / var1;
            }
        }
        func_22(0x3b, 0, var0);
    }
    else if (global4 == 0x17)
    {
        
    }
    else if (global4 == 0x18)
    {
        var3 = WorkModule(0x6, 0x11000002) - 0x68;
        var4 = 0x6d + var3;
        func_587(var4, 0x300001c + var3);
    }
    else if (global4 == 0x19)
    {
        var0 = 1.0f;
        var1 = WorkModuleF(0, 0);
        if (var1 != (float)0)
        {
            var2 = MotionModule(0, 0x2d);
            var0 = (float)var2 / var1;
        }
        func_22(0x2d, 0, var0);
    }
    if (WorkModule(0x10, 0x2000004f) == 0x1)
    {
        WorkModule(0x2710, 0x21000008);
        WorkModule(0x2711, 0x2000004f);
    }
}

void func_587(int arg0, int arg1)
{
    float var2;
    float var3;
    int var4;
    float var5;
    var2 = WorkModuleF(0, arg1);
    var3 = 1.0f;
    if (var2 != (float)0)
    {
        var4 = MotionModule(0, arg0);
        var5 = var2 + var2 * WorkModuleF(0, 0x20000be);
        var3 = (float)var4 / var5;
    }
    func_22(arg0, 0, var3);
}

void func_588()
{
    int var0;
    int var1;
    float var2;
    float var3;
    if (global4 == 0x18)
    {
        var0 = WorkModule(0x6, 0x11000002) - 0x68;
        var1 = 0x6d + var0;
        var2 = 1.0f;
        var3 = WorkModuleF(0, 0x300001c + var0);
        if (var3 != (float)0)
        {
            var2 = 1.0f;
        }
        func_22(var1, 0, var2);
    }
    else
    {
        func_586();
    }
}

void func_589(int arg0)
{
    int var1;
    float var2;
    WorkModule(0x9, 0x11000004);
    var1 = WorkModule(0x6, 0x11000004);
    var2 = WorkModuleF(0, arg0);
    if ((float)var1 >= var2)
    {
        WorkModule(0x11, 0x2100000d);
    }
}

void func_590()
{
    float var0;
    int var1;
    int var2;
    if (!WorkModule(0x10, 0x20000003))
    {
        if (global4 == 0x16 || global4 == 0x1a)
        {
            var0 = WorkModuleF(0, 0x1000006);
            if (var0 != -1.0f && var0 <= MotionModuleF(0x1))
            {
                WorkModule(0x11, 0x2100000d);
            }
        }
        else if (global4 == 0x17)
        {
            var0 = WorkModuleF(0, 0x3000027);
            if (var0 != -1.0f && var0 <= MotionModuleF(0x1))
            {
                WorkModule(0x11, 0x2100000d);
            }
        }
        else if (global4 == 0x18)
        {
            var1 = MotionModule(0x7);
            var2 = var1 - 0x6d;
            func_589(0x300001c + var2);
        }
        else if (global4 == 0x19)
        {
            
        }
    }
}

void func_591()
{
    int var0;
    int var1;
    if (!WorkModule(0x10, 0x20000003))
    {
        if (global4 == 0x18)
        {
            if (WorkModule(0x10, 0x21000012) == 0)
            {
                var0 = MotionModule(0x7);
                var1 = var0 - 0x6d;
                func_589(0x300001c + var1);
            }
        }
    }
}

void func_592()
{
    if (global4 == 0x1a)
    {
        EffectModule(0x2f, 0);
    }
    WorkModule(0, 0, 0);
    WorkModule(0x12, 0x20000003);
}

int func_593()
{
    if (func_548())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

int func_594()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x1008010, 0, 0);
    return 0;
}

int func_595()
{
    StatusModule(0x5, 0, 0xe, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x1000010, 0, 0x8000000);
    return 0;
}

int func_596()
{
    StatusModule(0x5, 0, 0xe, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x1000010, 0, 0x8000000);
    return 0;
}

int func_597()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

void func_598()
{
    func_599();
    func_78(func_600);
}

void func_599()
{
    WorkModule(0x7, 0, 0x11000003);
    func_616();
    WorkModule(0x19, 0x1f000002);
    WorkModule(0x1b, 0x1e00003c);
    func_22(0x33, 0, 1.0f);
}

void func_600()
{
    if (func_549())
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    else if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x12, 0);
            return;
        }
    }
    if (func_617())
    {
        return;
    }
    if (func_46())
    {
        return;
    }
    if (WorkModule(0x6, 0x11000002) == 0)
    {
        if (global18 == 0)
        {
            func_16(0x71, 0);
            return;
        }
    }
}

void func_601()
{
    BattleObject(0xa, 0x1, WorkModule(0x6, 0x12000095));
    func_616();
    WorkModule(0x16, 0x1e000035);
    WorkModule(0x1b, 0x1e000062);
    WorkModule(0x1b, 0x1e000063);
    WorkModule(0x1b, 0x1e00003c);
    if (WorkModule(0x6, 0x1300011b) == 0x1)
    {
        WorkModule(0x1b, 0x1e00002d);
        func_618();
        func_620();
    }
    func_604();
    func_78(func_602);
}

void func_602()
{
    int var0;
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_617())
    {
        return;
    }
    if (func_619())
    {
        return 0x1;
    }
    if (func_621())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000035))
    {
        if (global32 > WorkModuleF(0, 0x200001a))
        {
            if (global18 == 0)
            {
                func_16(0x15, 0x1);
                return 0x1;
            }
        }
    }
    var0 = 0;
    if (!StatusModule(0x6))
    {
        var0 = func_603();
    }
    if (var0)
    {
        func_604();
    }
}

int func_603()
{
    int var0;
    int var1;
    int var2;
    var0 = 0;
    var1 = MotionModule(0x7);
    if (var1 == 0x36)
    {
        if (ItemModule(0x25) != 0x36)
        {
            var0 = 0x1;
        }
    }
    else if (global9 >= 1.0f)
    {
        if (MotionModule(0x2712))
        {
            var0 = 0x1;
        }
        else if (ItemModule(0x4, 0) && ItemModule(0x11) == 0x51)
        {
            var2 = ItemModule(0x19);
            if (var2 != 0xffffffff && var2 != var1)
            {
                var0 = 0x1;
            }
        }
    }
    return var0;
}

void func_604()
{
    int var0;
    if (ItemModule(0x25) == 0x36)
    {
        func_22(0x36, 0, 1.0f);
    }
    else
    {
        var0 = FighterUtil(0x10, 0x34);
        if (var0 == 0x1)
        {
            func_22(0x35, 0, 1.0f);
        }
        else if (var0 == 0xffffffff)
        {
            MotionModule(0x2711, 0);
        }
        else
        {
            func_22(0x34, 0, 1.0f);
        }
    }
}

void func_605()
{
    func_616();
    WorkModule(0x16, 0x1e000057);
    WorkModule(0x16, 0x1e000035);
    WorkModule(0x1b, 0x1e000062);
    WorkModule(0x1b, 0x1e000063);
    WorkModule(0x1b, 0x1e00003c);
    WorkModule(0x1b, 0x1e000058);
    func_620();
    func_22(0x37, 0, 1.0f);
    func_78(func_606);
}

void func_606()
{
    float var0;
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_617())
    {
        return;
    }
    if (func_621())
    {
        return 0x1;
    }
    if (global32 <= WorkModuleF(0, 0x200001a))
    {
        var0 = func_88();
        if (var0 < WorkModuleF(0, 0x200001b) && var0 >= WorkModuleF(0, 0x200001d))
        {
            if (global18 == 0)
            {
                func_16(0x12, 0x1);
                return;
            }
        }
    }
    if (global38 & 0x1)
    {
        if (global18 == 0)
        {
            if (WorkModule(0x15, 0x1e000057))
            {
                func_16(0x2a, 0x1);
                return 0x1;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000035))
    {
        if (global32 > WorkModuleF(0, 0x200001a))
        {
            if (global18 == 0)
            {
                func_16(0x15, 0x1);
                return 0x1;
            }
        }
    }
}

void func_607()
{
    func_616();
    WorkModule(0x16, 0x1e000057);
    WorkModule(0x16, 0x1e000035);
    WorkModule(0x1b, 0x1e000062);
    WorkModule(0x1b, 0x1e000063);
    WorkModule(0x1b, 0x1e00003c);
    WorkModule(0x1b, 0x1e000055);
    WorkModule(0x1b, 0x1e000058);
    func_618();
    func_22(0x38, 0, 1.0f);
    func_78(func_608);
}

void func_608()
{
    float var0;
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_617())
    {
        return;
    }
    if (func_619())
    {
        return 0x1;
    }
    if (global32 <= WorkModuleF(0, 0x200001a))
    {
        var0 = func_88();
        if (var0 >= WorkModuleF(0, 0x200001d) && var0 < WorkModuleF(0, 0x200001b))
        {
            if (global18 == 0)
            {
                func_16(0x12, 0x1);
                return;
            }
        }
    }
    if (global38 & 0x1)
    {
        if (global18 == 0)
        {
            if (WorkModule(0x15, 0x1e000057))
            {
                func_16(0x2a, 0x1);
                return 0x1;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000035))
    {
        if (global32 > WorkModuleF(0, 0x200001a))
        {
            if (global18 == 0)
            {
                func_16(0x15, 0x1);
                return 0x1;
            }
        }
    }
}

void func_609()
{
    func_616();
    WorkModule(0x1b, 0x1e000062);
    WorkModule(0x1b, 0x1e000063);
    func_22(0x39, 0, 1.0f);
    func_78(func_610);
}

void func_610()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (func_53())
        {
            func_16(0x11);
            return;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_617())
    {
        return;
    }
    else if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_611()
{
    
}

void func_612()
{
    
}

void func_613()
{
    
}

void func_614()
{
    
}

void func_615()
{
    
}

void func_616()
{
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000001);
    WorkModule(0x19, 0x1f000003);
    WorkModule(0x19, 0x1f000005);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x19, 0x1f000007);
    WorkModule(0x1b, 0x1e00002f);
    WorkModule(0x1b, 0x1e000031);
    WorkModule(0x1b, 0x1e000034);
}

int func_617()
{
    int var0;
    float var1;
    if (func_43())
    {
        return 0x1;
    }
    if (func_44())
    {
        return 0x1;
    }
    if ((global24 & 0x10) != 0)
    {
        if (WorkModule(0x15, 0x1e00007b) == 0x1 && ItemModule(0x5, 0x4) == 0x1)
        {
            func_16(0x94, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000082) == 0x1 && ItemModule(0x5, 0x2) == 0x1)
        {
            func_16(0x98, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000059))
        {
            func_16(0x2b, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e000055))
    {
        if (global24 & 0x2)
        {
            var0 = ControlModule(0x16, 0, 0x1);
            var1 = PostureModuleF(0);
            printf("status_SquatWait_Main turn_lr: %d, lr: %f", var0, var1);
            if (var0 == 0x1 && var1 != -1.0f || var0 == 0x2 && var1 != 1.0f)
            {
                printf("status_SquatWait_Main 1");
                ControlModule(0x17, 0, 0x1);
                ControlModule(0x18, 0, 0x1);
                global24 = ControlModule(0xa, 0);
            }
            else
            {
                printf("status_SquatWait_Main 2");
                func_16(0x28, 0x1);
                return 0x1;
            }
        }
    }
    if (func_47())
    {
        return 0x1;
    }
    if (func_49())
    {
        return 0x1;
    }
    if (func_51())
    {
        return 0x1;
    }
    if (func_52())
    {
        return 0x1;
    }
    return 0;
}

void func_618()
{
    WorkModule(0x16, 0x1e000037);
}

int func_619()
{
    if (WorkModule(0x15, 0x1e000037))
    {
        if (global31 & 0x400)
        {
            if (global18 == 0)
            {
                func_16(0x13, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

void func_620()
{
    WorkModule(0x16, 0x1e000038);
}

int func_621()
{
    if (WorkModule(0x15, 0x1e000038))
    {
        if (global31 & 0x800)
        {
            if (global18 == 0)
            {
                func_16(0x14, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

void func_622()
{
    int var0;
    if (StatusModule(0) == 0x11)
    {
        var0 = 0xffffffff;
        WorkModule(0x7, var0, 0x11000002);
    }
}

void func_623()
{
    int var0;
    float var1;
    int var2;
    if (StatusModule(0) == 0x11)
    {
        var0 = WorkModule(0x6, 0x11000002);
        if (var0 > 0)
        {
            WorkModule(0xa, 0x11000002);
        }
        if (var0 == 0xffffffff && global32 <= WorkModuleF(0, 0x2000066) && global47 < WorkModule(0x6, 0x12000067) && GroundModule(0xd) == 0x1)
        {
            var1 = WorkModuleF(0, 0x2000069);
            var2 = (int)(var1 + (float)WorkModule(0x6, 0x11000004));
            WorkModule(0x7, var2, 0x11000002);
        }
    }
    func_624();
}

void func_624()
{
    int var0;
    int var1;
    float var2;
    if (BattleObject(0x6e, 0x4c) == 0x1)
    {
        WorkModule(0x9, 0x11000003);
        var0 = WorkModule(0x6, 0x11000003);
        var1 = BattleObject(0x77, 0x4c);
        if (var0 >= WorkModule(0x6, 0x1900004b + var1 - 0x1))
        {
            WorkModule(0x7, 0, 0x11000003);
            var2 = WorkModuleF(0, 0x900004e + var1 - 0x1);
            BattleObject(0x1a, var2);
        }
    }
}

void func_625()
{
    
}

void func_626()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    float var5;
    int var6;
    float var7;
    float var8;
    var0 = func_629();
    var1 = KineticModuleF(0, 0x1);
    var2 = (float)0;
    var3 = PostureModuleF(0);
    if (var1 * var3 < (float)0)
    {
        var2 = 0;
    }
    else
    {
        var2 = var1 / var0;
    }
    WorkModule(0, var2, 0x1000006);
    var4 = func_630();
    var5 = MotionModuleF(0, var4);
    var6 = MotionModule(0, var4);
    if (func_13(var5) < 0.5f)
    {
        var5 = 20.0f;
    }
    var7 = var0 / (var5 / (float)var6);
    var8 = func_13(var7);
    WorkModule(0, var8, 0x1000007);
}

void func_627()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    var0 = WorkModuleF(0, 0x16);
    var1 = WorkModuleF(0, 0x1000006);
    var2 = func_631();
    var3 = WorkModuleF(0, 0x3000002);
    var4 = var3 / var0;
    var5 = WorkModuleF(0, 0x3000001);
    var6 = var5 / var0;
    var7 = var2 * var6;
    if (var2 > (float)0)
    {
        var7 += var4;
    }
    else
    {
        var7 -= var4;
    }
    var8 = var2;
    var9 = var1 / var8;
    if (var9 > (float)0 && var9 < 1.0f)
    {
        var9 = 1.0f - var9;
        var7 = var9 * WorkModuleF(0, 0x2000002) * var7;
    }
    var10 = WorkModuleF(0, 0x3000007);
    var11 = var10 / var0;
    if (var8 == (float)0)
    {
        if (func_13(var11) > func_13(var11))
        {
            var7 = -var1;
        }
        else if (var1 > (float)0)
        {
            var7 = -var11;
        }
        else
        {
            var7 = var11;
        }
    }
    else if (var7 > (float)0)
    {
        if (var1 + var7 > var8)
        {
            var7 = -var11;
            if (var1 + var7 < var8)
            {
                var7 = var8 - var1;
            }
        }
    }
    else if (var1 + var7 < var8)
    {
        var7 = var11;
        if (var1 + var7 > var8)
        {
            var7 = var8 - var1;
        }
    }
    WorkModule(0, var1 + var7, 0x1000006);
    func_632();
}

void func_628()
{
    
}

int func_629()
{
    if (StatusModule(0) == 0x13)
    {
        return WorkModuleF(0, 0x16);
    }
    else if (StatusModule(0) == 0x14)
    {
        return WorkModuleF(0, 0x17);
    }
    else
    {
        printf("ASSERT :: FL_get_max_speed() - MA_MSC_STATUS_GET_STATUS_KIND\n");
    }
    return 0;
}

int func_630()
{
    if (StatusModule(0) == 0x13)
    {
        return 0x37;
    }
    else if (StatusModule(0) == 0x14)
    {
        return 0x38;
    }
    else
    {
        printf("ASSERT :: get_motion_kind() - MA_MSC_STATUS_GET_STATUS_KIND\n");
    }
    return 0xffffffff;
}

float func_631()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    var0 = global48 * PostureModuleF(0);
    var1 = (float)0;
    var2 = (float)0;
    var3 = (float)0;
    if (StatusModule(0) == 0x13)
    {
        var1 = WorkModuleF(0, 0x200001b);
        var2 = WorkModuleF(0, 0x200001c);
        if (var0 < var1)
        {
            return 0.5f;
        }
        else if (var0 > var2)
        {
            return 1.0f;
        }
    }
    else if (StatusModule(0) == 0x14)
    {
        var1 = WorkModuleF(0, 0x200001d);
        var2 = WorkModuleF(0, 0x200001e);
        if (var0 > var1)
        {
            return 0.5f;
        }
        else if (var0 < var2)
        {
            return 1.0f;
        }
    }
    else
    {
        printf("ASSERT :: FL_get_stick_x_rate() - MA_MSC_STATUS_GET_STATUS_KIND\n");
    }
    var4 = var2 - var1;
    if (func_13(var4) > 0)
    {
        var3 = (var0 - var1) / var4;
        var3 = var3 * 0.5f + 0.5f;
    }
    else
    {
        var3 = 1.0f;
    }
    return var3;
}

void func_632()
{
    float var0;
    float var1;
    float var2;
    var0 = WorkModuleF(0, 0x1000006);
    var1 = WorkModuleF(0, 0x1000007);
    var2 = var0 * var1;
    var2 = func_13(var2);
    MotionModule(0x4, var2);
}

int func_633()
{
    StatusModule(0x5, 0, 0x33, 0x1, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2, 0, 0);
    return 0;
}

int func_634()
{
    StatusModule(0x5, 0x2, 0x2d, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_635()
{
    func_78(func_636);
}

void func_636()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (global18 == 0)
    {
        if (MotionModule(0x2712) == 0x1)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_637()
{
    if (!StopModule(0x1))
    {
        func_642();
    }
    global16 = func_642;
    MotionModule(0x4, WorkModuleF(0, 0x20000ac));
    func_78(func_638);
}

void func_638()
{
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
    if (GroundModule(0x2722, 0x1) != 0x1)
    {
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_16(0xe, 0);
            return;
        }
    }
}

void func_639()
{
    
}

void func_640()
{
    
}

int func_641()
{
    float var0;
    float var1;
    var0 = (float)0xffffffff;
    var1 = (float)0x1;
    if (GroundModule(0x2722, 0x2))
    {
        if (PostureModuleF(0) == var0)
        {
            if (func_90() > WorkModuleF(0, 0x3000003))
            {
                if (global18 == 0)
                {
                    func_16(0x69, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (GroundModule(0x2722, 0x4))
    {
        if (PostureModuleF(0) == var1)
        {
            if (func_90() > WorkModuleF(0, 0x3000003))
            {
                if (global18 == 0)
                {
                    func_16(0x69, 0x1);
                    return 0x1;
                }
            }
        }
    }
    return 0;
}

void func_642()
{
    if (WorkModule(0x10, 0x2100000d) == 0x1)
    {
        if (MotionModule(0x7) != 0x24)
        {
            MotionModule(0x1, 0x24, 0, 1.0f);
            if (func_41())
            {
                return;
            }
        }
        func_550();
    }
}

int func_643()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0x4, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x2, 0, 0x10);
    return 0;
}

void func_644()
{
    int var0;
    int var1;
    float var2;
    float var3;
    func_75();
    func_76();
    ControlModule(0x271b);
    var0 = WorkModule(0x6, 0x120000b1);
    WorkModule(0x7, var0, 0x11000002);
    var1 = WorkModule(0x6, 0x120000b3);
    WorkModule(0x7, var1, 0x11000004);
    WorkModule(0x9, 0x10000004);
    var2 = WorkModuleF(0, 0x20000b8);
    var3 = WorkModuleF(0, 0x20000b9);
    if (!StopModule(0x1))
    {
        func_647();
    }
    global16 = func_647;
    func_78(func_645);
}

void func_645()
{
    if (MotionModule(0x2712) != 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_41())
    {
        return;
    }
}

void func_646()
{
    
}

void func_647()
{
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) == 0)
        {
            func_40();
            KineticModule(0, 0x29);
            MotionModule(0x4, 1.0f);
        }
    }
    else if (WorkModule(0x6, 0x11000004) > 0)
    {
        WorkModule(0xa, 0x11000004);
    }
}

int func_648()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2, 0, 0);
    return 0;
}

void func_649()
{
    WorkModule(0x19, 0x1f00000b);
    WorkModule(0x19, 0x1f00000e);
    if (!StopModule(0x1))
    {
        func_651();
    }
    global16 = func_651;
    func_78(func_650);
}

void func_650()
{
    if (GroundModule(0x2728) == 0)
    {
        func_16(0xe, 0);
        return;
    }
    else if (GroundModule(0x2722, 0x1) != 0)
    {
        func_16(0xe, 0);
        return;
    }
    else if (GroundModule(0x2722, 0x6) == 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (global18 == 0)
    {
        func_16(0, 0);
        return;
    }
    if (global24 & 0x200000)
    {
        func_16(0x6b, 0x1);
        return;
    }
    if (global32 >= WorkModuleF(0, 0x200001f) && WorkModule(0x10, 0x2100000f))
    {
        func_16(0x6b, 0x1);
        return;
    }
    if (func_88() >= WorkModuleF(0, 0x20000af))
    {
        func_16(0x6b, 0x1);
        return;
    }
    if (global32 <= WorkModuleF(0, 0x2000046))
    {
        func_16(0x6f, 0x1);
        return;
    }
    if (MotionModule(0x2712) != 0 || WorkModule(0x10, 0x2100000e) != 0)
    {
        func_16(0x6d, 0);
        return;
    }
    if (func_59())
    {
        return;
    }
    if (func_63())
    {
        return;
    }
    if (func_1724() == 0x1)
    {
        return;
    }
}

void func_651()
{
    if (global32 < WorkModuleF(0, 0x2000022))
    {
        WorkModule(0x11, 0x2100000f);
    }
}

void func_652()
{
    WorkModule(0x7, WorkModule(0x6, 0x120000bd), 0x1000000b);
}

int func_653()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x2, 0, 0);
    return 0;
}

void func_654()
{
    WorkModule(0x19, 0x1f00000b);
    WorkModule(0x19, 0x1f00000e);
    func_23(0xef);
    MotionModule(0x4, 0);
    if (!StopModule(0x1))
    {
        func_656();
    }
    global16 = func_656;
    func_78(func_655);
}

void func_655()
{
    if (GroundModule(0x2722, 0x8) != 0)
    {
        func_16(0, 0);
        return;
    }
    if (GroundModule(0x2728) == 0)
    {
        func_16(0xe, 0);
        return;
    }
    else if (GroundModule(0x2722, 0x1) != 0)
    {
        func_16(0xe, 0);
        return;
    }
    else if (GroundModule(0x2722, 0x6) == 0)
    {
        func_16(0xe, 0);
        return;
    }
    else if (WorkModule(0x6, 0x11000004) <= 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (global24 & 0x200000)
    {
        func_16(0x70, 0x1);
        return;
    }
    if (global32 >= WorkModuleF(0, 0x200001f) && WorkModule(0x10, 0x2100000f))
    {
        func_16(0x70, 0x1);
        return;
    }
    if (func_88() >= WorkModuleF(0, 0x20000af))
    {
        func_16(0x6e, 0x1);
        return;
    }
    if (global32 <= WorkModuleF(0, 0x2000046))
    {
        func_16(0x6f, 0x1);
        return;
    }
    if (func_59())
    {
        return;
    }
    if (func_63())
    {
        return;
    }
    if (func_1724() == 0x1)
    {
        return;
    }
}

void func_656()
{
    if (WorkModule(0x6, 0x11000004) > 0)
    {
        WorkModule(0xa, 0x11000004);
    }
    if (global32 < WorkModuleF(0, 0x2000022))
    {
        WorkModule(0x11, 0x2100000f);
    }
}

void func_657()
{
    WorkModule(0x7, WorkModule(0x6, 0x120000bd), 0x1000000b);
}

int func_658()
{
    StatusModule(0x5, 0x2, 0x2a, 0x5, 0x4, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_659()
{
    func_40();
    func_23(0xef);
    MotionModule(0x4, 1.0f);
    func_78(func_660);
}

void func_660()
{
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_661()
{
    
}

int func_662()
{
    StatusModule(0x5, 0x2, 0x2c, 0x5, 0x3, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_663()
{
    func_40();
    func_23(0xef);
    MotionModule(0x4, 1.0f);
    func_78(func_664);
}

void func_664()
{
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_665()
{
    
}

int func_666()
{
    StatusModule(0x5, 0x2, 0x2b, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_667()
{
    int var0;
    var0 = 0x1;
    func_496(0, var0);
    func_78(func_668);
}

void func_668()
{
    int var0;
    var0 = func_497();
    if (var0)
    {
        return;
    }
}

void func_669()
{
    
}

int func_670()
{
    int var0;
    if (WorkModule(0x10, 0x2000001b))
    {
        StatusModule(0x2711, 0x4e);
        return 0x1;
    }
    else if (WorkModule(0x10, 0x2000000b))
    {
        StatusModule(0x2711, 0xd3);
        return 0x1;
    }
    else
    {
        var0 = ItemModule(0x11);
        if (var0 == 0)
        {
            StatusModule(0x2711, 0xa6);
            return 0x1;
        }
        else if (var0 == 0x6c)
        {
            StatusModule(0x2711, 0x98);
            return 0x1;
        }
    }
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0x1008010, 0, 0);
    return 0;
}

int func_671()
{
    StatusModule(0x5, 0, 0x32, 0x7, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_672()
{
    func_684();
    func_682();
    func_78(func_673);
}

void func_673()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        func_16(0xd3, 0);
        return 0x1;
    }
    if (func_685())
    {
        return;
    }
    if (func_681())
    {
        return;
    }
}

void func_674()
{
    func_40();
    WorkModule(0x16, 0x1e00005f);
    WorkModule(0x16, 0x1e000065);
    WorkModule(0x16, 0x1e000076);
    WorkModule(0x16, 0x1e000074);
    func_22(0xfb, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_675);
}

void func_675()
{
    if (WorkModule(0x6, 0x11000002) == 0)
    {
        if (!WorkModule(0x10, 0x2100000d))
        {
            WorkModule(0x2710, 0x2100000d);
            KineticModule(0, 0x13);
            func_676();
        }
        if (func_41())
        {
            return;
        }
        if (MotionModule(0x2712))
        {
            func_16(0xe, 0);
            return;
        }
    }
    else if (WorkModule(0x6, 0x11000002) > 0)
    {
        func_71(global35);
        if (func_72(global27))
        {
            if (WorkModule(0x15, 0x1e000065))
            {
                if (global24 & 0x8000)
                {
                    if (gm_dl_ok()) // v23: not on the ground while the stand is out
                    {
                        func_16(0x155, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if ((global24 & 0x20000000) != 0 && WorkModule(0x15, 0x1e000076) == 0x1 && ItemModule(0x4) == 0x1 && ItemModule(0x5, 0x800000) == 0)
        {
            func_16(0x8c, 0);
            return 0x1;
        }
        if ((global24 & 0x1) != 0 && WorkModule(0x15, 0x1e000074) == 0x1)
        {
            if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
            {
                func_16(0x8c, 0);
                return 0x1;
            }
        }
        if (global32 <= WorkModuleF(0, 0x200003c) && ControlModule(0x2710, 0))
        {
            if (WorkModule(0x15, 0x1e00005f))
            {
                func_16(0x2e, 0x1);
                return 0x1;
            }
        }
    }
}

void func_676()
{
    func_76();
    GroundModule(0x2715);
    func_94();
    KineticModule(0x2710, 0, WorkModuleF(0, 0x2000068));
}

void func_677()
{
    float var0;
    int var1;
    var0 = WorkModuleF(0, 0x20000a1);
    var1 = (int)var0;
    WorkModule(0x7, var1, 0x11000002);
}

void func_678()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 > 0)
    {
        WorkModule(0xa, 0x11000002);
    }
}

void func_679()
{
    
}

void func_680()
{
    
}

void func_681()
{
    int var0;
    int var1;
    int var2;
    int var3;
    var0 = StatusModule(0x6);
    var1 = 0;
    if (!var0)
    {
        var2 = MotionModule(0x7);
        if (var2 == 0x19a)
        {
            if (MotionModule(0x2712) || WorkModule(0x10, 0x2000000a) == 0)
            {
                var1 = 0x1;
            }
        }
        else if (var2 == 0x5)
        {
            if (ItemModule(0x19) != 0x5)
            {
                var1 = 0x1;
            }
        }
        else if (MotionModule(0x2712))
        {
            var1 = 0x1;
        }
        else if (ItemModule(0x4, 0) && ItemModule(0x11) == 0x51)
        {
            var3 = ItemModule(0x19);
            if (var3 != 0xffffffff && var3 != var2)
            {
                var1 = 0x1;
            }
        }
    }
    if (var1)
    {
        func_682();
    }
}

void func_682()
{
    int var0;
    if (func_683() == 0)
    {
        var0 = FighterUtil(0xd, 0);
        if (var0 == 0x1)
        {
            func_22(0x1, 0, 1.0f);
        }
        else if (var0 == 0x2)
        {
            func_22(0x2, 0, 1.0f);
        }
        else if (var0 == 0x3)
        {
            func_22(0x3, 0, 1.0f);
        }
        else if (var0 == 0x4)
        {
            func_22(0x4, 0, 1.0f);
        }
        else if (var0 == 0xffffffff)
        {
            MotionModule(0x2711, 0);
        }
        else
        {
            func_22(0, 0, 1.0f);
        }
    }
}

int func_683()
{
    if (WorkModule(0x10, 0x2000000a))
    {
        if (MotionModule(0x7) == 0x19a)
        {
            MotionModule(0x2711, 0);
        }
        else
        {
            func_22(0x19a, 0, 1.0f);
        }
        return 0x1;
    }
    else if (ItemModule(0x4, 0))
    {
        if (ItemModule(0x19) == 0x5)
        {
            func_22(0x5, 0, 1.0f);
        }
        else if (MotionModule(0x7) == 0)
        {
            MotionModule(0x2711, 0);
        }
        else
        {
            func_22(0, 0, 1.0f);
        }
        return 0x1;
    }
    return 0;
}

void func_684()
{
    BattleObject(0x9);
    BattleObject(0xa, 0x1, WorkModule(0x6, 0x12000095));
    BattleObject(0xc, 0x1);
    func_38();
}

int func_685()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (func_39())
    {
        return 0x1;
    }
    if (func_694())
    {
        return 0x1;
    }
    return 0;
}

int func_686()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0, 0x4000000);
    return 0;
}

void func_687()
{
    ControlModule(0x271b);
    if (sys_1F(0x1))
    {
        if (!WorkModule(0x10, 0x2000005e))
        {
            if (ControlModule(0x2712, 0x6))
            {
                callFunc3(func_688);
                return;
            }
        }
    }
    BattleObject(0x81);
    callFunc3(func_689);
}

void func_688()
{
    if (global9 < 2.0f)
    {
        return;
    }
    if (!ControlModule(0x2712, 0x6))
    {
        if (sys_1F(0x2))
        {
            WorkModule(0x2710, 0x2100000d);
            BattleObject(0x2b, 0x1);
            func_16(0x14e);
            return;
        }
        else
        {
            WorkModule(0x7, 0x1ab, 0x11000002);
            WorkModule(0x7, 0x1ac, 0x11000003);
        }
    }
    callFunc3(func_689);
}

void func_689()
{
    int var0;
    if (!WorkModule(0x10, 0x2100000d))
    {
        if (WorkModule(0x10, 0x2000005e))
        {
            var0 = randi(0, 0x3);
            if (var0 == 0)
            {
                WorkModule(0x7, 0x1a7, 0x11000002);
                WorkModule(0x7, 0x1a8, 0x11000003);
                BattleObject(0x2a, 0);
            }
            else if (var0 == 0x1)
            {
                WorkModule(0x7, 0x1ab, 0x11000002);
                WorkModule(0x7, 0x1ac, 0x11000003);
                BattleObject(0x2a, 0x1);
            }
            else if (var0 == 0x2)
            {
                WorkModule(0x7, 0x1a9, 0x11000002);
                WorkModule(0x7, 0x1aa, 0x11000003);
                var0 = randi(0, 0x2);
                if (var0 == 0x1)
                {
                    BattleObject(0x2a, 0x2);
                }
                else
                {
                    BattleObject(0x2a, 0x3);
                }
            }
        }
        else if (global31 & 0x2)
        {
            WorkModule(0x7, 0x1a7, 0x11000002);
            WorkModule(0x7, 0x1a8, 0x11000003);
            BattleObject(0x2a, 0);
        }
        else if (global31 & 0x4)
        {
            WorkModule(0x7, 0x1ab, 0x11000002);
            WorkModule(0x7, 0x1ac, 0x11000003);
            BattleObject(0x2a, 0x1);
        }
        else if (global31 & 0x1)
        {
            WorkModule(0x7, 0x1a9, 0x11000002);
            WorkModule(0x7, 0x1aa, 0x11000003);
            if (ControlModule(0x1e) == 0x1)
            {
                BattleObject(0x2a, 0x2);
            }
            else
            {
                BattleObject(0x2a, 0x3);
            }
        }
        if (MotionModule(0xc, WorkModule(0x6, 0x11000003)) == 0x1)
        {
            if (PostureModuleF(0) == -1.0f)
            {
                func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
            }
            else
            {
                func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
            }
        }
        else
        {
            func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
        }
    }
    callFunc3(func_690);
}

void func_690()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe);
        return;
    }
    if (!WorkModule(0x10, 0x2100000d))
    {
        if (MotionModule(0x2712))
        {
            func_16(0);
            return;
        }
    }
}

void func_691()
{
    
}

int func_692()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_693()
{
    
}

int func_694()
{
    float var0;
    var0 = 0.75f;
    if (GroundModule(0x2726, 0.8600000143051147f) == 0x1)
    {
        if (func_84() < var0)
        {
            if (!WorkModule(0x10, 0x20000028))
            {
                func_16(0x7b, 0x1);
                return 0x1;
            }
        }
    }
    return 0;
}

int func_695()
{
    float var0;
    var0 = 0.75f;
    if (GroundModule(0x2726, 0.8600000143051147f) == 0x1)
    {
        if (MotionModule(0x2712))
        {
            if (func_84() < var0)
            {
                if (!WorkModule(0x10, 0x20000028))
                {
                    func_16(0x7b, 0x1);
                    return 0x1;
                }
            }
        }
    }
    return 0;
}

void func_696()
{
    float var0;
    var0 = MotionModuleF(0x1);
    if (var0 > (float)0x2)
    {
        WorkModule(0x2711, 0x2100000a);
    }
}

int func_697()
{
    return func_698(0, 0, 0);
}

int func_698(int arg0, int arg1, int arg2)
{
    if (WorkModule(0x10, 0x2000000a))
    {
        StatusModule(0x2711, 0x4);
        return 0x1;
    }
    // Giga Mac's long walk: the MOTION kinetic type (0xF, as WalkBrake's), he moves by the walk animation's TransN
    // (tools/gigamac_walk.py; Little Mac's walk energy is 0xE)
    // v8: ground correction 2 ("cliff stop", every dash attack's): he stops at the edge of the ground he's on (was 3:
    // walks off). The status data's 6th value (the attack log) stays 0: the step explosion is never staled
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0);
    // v12: the status data's 2nd value (the treaded kind, bits 0x6000 of the data word, handler 0x02E882AC) 0 -> 2:
    // he can't be footstooled while he walks. The game's can-be-treaded check (fighter vtable 0x10126ED4 ->
    // 0x02E1D3D4) returns 0 for kind 2 (0x02E1D40C); 1 is a footstool with no reaction (the treaded event 0x02E33420).
    // Each status's pre writes its own, so it ends with Walk (gm_walk_tread())
    StatusModule(0x2713, 0x1, gm_walk_tread(), 0x1, 0, 0, 0, 0x1000010, 0, 0x8000000);
    return 0;
}

int func_699()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0); // WalkBrake: v8 cliff stop too (was 3: slides off)
    StatusModule(0x2713, 0, gm_walk_tread(), 0x1, 0, 0, 0, 0x1000010, 0, 0); // v12: no footstool (the walk's stop)
    return 0;
}

int func_700()
{
    StatusModule(0x5, 0, 0x6, 0x3, 0, 0x1, 0, 0, 0, 0); // kinetic 0x6 (was 0x1b): the dash build-up's speed is energy 3's (v6)
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0x10000000);
    return 0;
}

int func_701()
{
    StatusModule(0x5, 0, 0x32, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0x10000000);
    return 0;
}

int func_702()
{
    StatusModule(0x5, 0, 0x7, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

void func_703()
{
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000001);
    WorkModule(0x19, 0x1f000002);
    WorkModule(0x19, 0x1f000003);
    WorkModule(0x19, 0x1f000004);
    WorkModule(0x19, 0x1f000005);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x19, 0x1f000007);
    WorkModule(0x1b, 0x1e000031);
    WorkModule(0x1b, 0x1e00002f);
    WorkModule(0x1b, 0x1e00002d);
    WorkModule(0x1b, 0x1e00003c);
    WorkModule(0x1b, 0x1e000027);
    WorkModule(0x1b, 0x1e000028);
    WorkModule(0x2710, 0x2100000a);
    func_22(0x10, 0, 1.0f);
}

void func_704()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (global18 == 0 && MotionModule(0x2712))
    {
        func_16(0, 0);
        return 0x1;
    }
    func_696();
    if (func_43())
    {
        return 0x1;
    }
    if (func_44())
    {
        return 0x1;
    }
    if (func_46())
    {
        return 0x1;
    }
    if (func_47())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x10, 0x21000010) == 0)
        {
            if (global31 & 0x1000)
            {
                func_16(0x20, 0x1);
                return 0x1;
            }
            if (global31 & 0x2000)
            {
                func_16(0x21, 0x1);
                return 0x1;
            }
        }
    }
    if (func_48())
    {
        return 0x1;
    }
    if (func_49())
    {
        return 0x1;
    }
    if (func_51())
    {
        return 0x1;
    }
    if (func_52())
    {
        return 0x1;
    }
}

int func_705()
{
    StatusModule(0x5, 0, 0x35, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

int func_706()
{
    StatusModule(0x5, 0, 0x32, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0x10000000);
    return 0;
}

int func_707()
{
    StatusModule(0x5, 0, 0x1f, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0x10000000);
    return 0;
}

int func_708()
{
    StatusModule(0x5, 0, 0x7, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

void func_709()
{
    WorkModule(0x2710, 0x2100000d);
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000001);
    WorkModule(0x19, 0x1f000002);
    WorkModule(0x19, 0x1f000003);
    WorkModule(0x19, 0x1f000004);
    WorkModule(0x19, 0x1f000005);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x19, 0x1f000007);
    WorkModule(0x1b, 0x1e00002f);
    WorkModule(0x1b, 0x1e00003c);
    WorkModule(0x17, 0x1e00000b);
    if (!StopModule(0x1))
    {
        func_742();
    }
    global16 = func_742;
    func_78(func_710);
}

void func_710()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        func_16(0xd4, 0);
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (gm_walk_locked())
    {
        // v11: a stride (lead foot lift-off to plant): no attack, jump, shield, dodge, grab, turn, dash, stop. v24 (the
        // user: "allow Giga Mac to do any special during walk"): the specials only (func_43: neutral, side, up, down
        // (gm_dl_ok's stand lockout kept), the Final Smash with a Smash Ball), on every frame of it: the stride ends
        // there (Walk's exit, func_768: no plant, so no explosion; the armor and any explosion hitboxes off)
        func_43();
        return;
    }
    if (func_694())
    {
        return;
    }
    if (func_43())
    {
        return;
    }
    if (func_44())
    {
        return;
    }
    if (func_46())
    {
        return;
    }
    if (func_47())
    {
        return;
    }
    if (func_48())
    {
        return;
    }
    if (func_49())
    {
        return;
    }
    if (func_51())
    {
        return;
    }
    if (func_52())
    {
        return;
    }
    if (func_84() < WorkModuleF(0, 0x2000001))
    {
        if (GroundModuleF(0) < 1.0f)
        {
            if (global18 == 0)
            {
                func_16(0x2);
                return;
            }
        }
    }
    if (func_88() < 0)
    {
        if (GroundModuleF(0) < 1.0f)
        {
            if (global18 == 0)
            {
                func_16(0x2);
                return;
            }
        }
    }
    if (func_84() < WorkModuleF(0, 0x2000001))
    {
        if (global18 == 0)
        {
            func_16(0, 0x1);
            return;
        }
    }
    if (func_88() < (float)0)
    {
        if (global18 == 0)
        {
            func_16(0, 0x1);
            return;
        }
    }
}

void func_711()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    func_684();
    var0 = 0xd;
    var1 = MotionModule(0x7);
    if (MotionModule(0xc, 0xf) == 0x1)
    {
        var2 = MotionModuleF(0x1);
        var0 = 0xe;
        if (var1 == 0xa)
        {
            var3 = WorkModuleF(0, 0x300010e);
            var4 = WorkModuleF(0, 0x300010f);
        }
        else if (var1 == 0xb)
        {
            var3 = WorkModuleF(0, 0x3000110);
            var4 = WorkModuleF(0, 0x3000111);
        }
        else
        {
            var3 = WorkModuleF(0, 0x3000112);
            var4 = WorkModuleF(0, 0x3000113);
        }
        if (var3 > var4)
        {
            if (var2 < var4 || var2 >= var3)
            {
                var0 = 0xf;
            }
        }
        else if (var2 >= var3 && var2 < var4)
        {
            var0 = 0xf;
        }
    }
    func_22(var0, 0, 0);
    func_78(func_712);
}

void func_712()
{
    if (func_685())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0, 0);
        return;
    }
}

void func_713()
{
    func_22(0x11, 0, 1.0f);
    gm_dash_begin(); // every dash starts slow (v6)
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x16, 0x1e000063);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x16, 0x1e000078);
    WorkModule(0x16, 0x1e000076);
    WorkModule(0x16, 0x1e000077);
    WorkModule(0x16, 0x1e00006f);
    WorkModule(0x16, 0x1e00006e);
    WorkModule(0x16, 0x1e00007b);
    WorkModule(0x16, 0x1e000082);
    WorkModule(0x16, 0x1e00005c);
    WorkModule(0x16, 0x1e000059);
    WorkModule(0x16, 0x1e00000b);
    WorkModule(0x16, 0x1e00007f);
    WorkModule(0x16, 0x1e000072);
    WorkModule(0x16, 0x1e000073);
    WorkModule(0x16, 0x1e000054);
    WorkModule(0x16, 0x1e000031);
    WorkModule(0x16, 0x1e000066);
    WorkModule(0x16, 0x1e000067);
    WorkModule(0x16, 0x1e000068);
    WorkModule(0x16, 0x1e000069);
    WorkModule(0x7, WorkModule(0x6, 0x1200000b), 0x11000003);
    func_75();
    if (!StopModule(0x1))
    {
        func_714();
    }
    global16 = func_714;
    func_78(func_715);
}

void func_714()
{
    if (WorkModule(0x6, 0x11000003) >= 0)
    {
        WorkModule(0xa, 0x11000003);
        if (WorkModule(0x6, 0x11000003) < 0)
        {
            WorkModule(0x17, 0x1e000031);
            WorkModule(0x16, 0x1e000030);
        }
    }
}

void func_715()
{
    float var0;
    if (func_71(global59))
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        gm_ar_leave(); // the air run when the stick holds forward, off any floor (v5)
        func_16(0xe, 0);
        return;
    }
    if (run_attack_update()) // tilts / down smash out of the dash (universal mechanics)
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (func_60())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000063))
    {
        if (global24 & 0x2000)
        {
            if (func_72(global25))
            {
                func_16(0x153, 0x1);
                return;
            }
        }
    }
    if (global24 & 0x20 && WorkModule(0x15, 0x1e000074) == 0x1)
    {
        if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000074) == 0x1 && ItemModule(0x5, 0x8) == 0x1 && (global38 & 0x1) != 0 && WorkModule(0x2712, 0x2100000d) == 0)
    {
        func_16(0x8c, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000078) == 0x1 && ItemModule(0x5, 0x8) == 0x1 && (global38 & 0x1) != 0)
    {
        func_16(0x8d, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e000076) == 0x1 && ItemModule(0x4) == 0x1 && (global24 & 0x20000000) != 0 && WorkModule(0x2712, 0x2100000d) == 0 && ItemModule(0x5, 0x800000) == 0)
    {
        func_16(0x8c, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000077) == 0x1 && ItemModule(0x4) == 0x1 && (global24 & 0x20000000) != 0 && ItemModule(0x5, 0x800000) == 0)
    {
        func_16(0x8d, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00006f) == 0x1 && func_88() <= WorkModuleF(0, 0x2000014) && (global24 & 0x20000000) != 0 && ItemModule(0x4) == 0)
    {
        func_16(0x39, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00006e) == 0x1 && (global24 & 0x20000000) != 0 && ItemModule(0x4) == 0)
    {
        func_16(0x37, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00007b) == 0x1 && ItemModule(0x5, 0x4) == 0x1 && (global31 & 0x20) != 0 && WorkModule(0x2712, 0x2100000d) == 0)
    {
        func_16(0x94, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000082) == 0x1 && ItemModule(0x5, 0x2) == 0x1 && (global38 & 0x1) != 0 && WorkModule(0x2712, 0x2100000d) == 0)
    {
        if (ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
        }
        else
        {
            func_16(0x98, 0x1);
        }
        return;
    }
    if (WorkModule(0x15, 0x1e000059) == 0x1 && global31 & 0x20 && WorkModule(0x2712, 0x2100000d) == 0)
    {
        func_16(0x2b, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00007f) == 0x1 && ItemModule(0x5, 0x4) == 0x1 && (global38 & 0x1) != 0)
    {
        func_16(0x97, 0x1);
        return;
    }
    if (global24 & 0x20)
    {
        if (WorkModule(0x15, 0x1e00005c))
        {
            func_16(0x31, 0x1);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000054))
    {
        if (global38 & 0x1)
        {
            func_16(0x27, 0x1);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000072) == 0x1 && ItemModule(0) && ItemModule(0x22))
    {
        if ((global38 & 0x1) != 0)
        {
            func_16(0x8a, 0x1);
            return;
        }
        else if (BattleObject(0x86, 0x1))
        {
            func_16(0x8a, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000073) == 0x1 && ItemModule(0x1) && ItemModule(0x4) == 0)
    {
        if ((global38 & 0x1) != 0)
        {
            func_16(0x8b, 0x1);
            return;
        }
        else if (BattleObject(0x86, 0x1))
        {
            func_16(0x8b, 0);
            return;
        }
    }
    var0 = MotionModuleF(0x1);
    if (WorkModule(0x15, 0x1e000031) == 0x1 && global24 & 0x80000)
    {
        func_16(0x7, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e000030) == 0x1 && global24 & 0x80000)
    {
        func_16(0x8, 0x1);
        return;
    }
    if (global24 & 0x20000 && var0 >= (float)WorkModule(0x6, 0x1200000c))
    {
        func_16(0x3, 0x1);
        return;
    }
    if (ControlModule(0x2712, 0x3) == 0x1 && WorkModule(0x2712, 0x2100000e) == 0)
    {
        func_16(0x20, 0x1);
        return;
    }
    if (func_51())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e00000a) == 0x1 && func_88() >= WorkModuleF(0, 0x200000e))
    {
        func_16(0x4, 0x1);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (GroundModuleF(0) < 1.0f)
        {
            func_16(0x5, 0);
        }
        else
        {
            func_16(0, 0);
        }
        return;
    }
    if (func_641())
    {
        return;
    }
}

void func_716()
{
    func_22(0x12, 0, 1.0f);
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000005);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x16, 0x1e000078);
    WorkModule(0x16, 0x1e000077);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x16, 0x1e00006f);
    WorkModule(0x16, 0x1e00006e);
    WorkModule(0x16, 0x1e00007f);
    WorkModule(0x16, 0x1e00005c);
    WorkModule(0x16, 0x1e000054);
    WorkModule(0x16, 0x1e000056); // up tilt out of run (universal mechanics)
    WorkModule(0x16, 0x1e000057); // down tilt out of run (universal mechanics)
    WorkModule(0x16, 0x1e00005f); // down smash out of run (universal mechanics)
    WorkModule(0x16, 0x1e000030);
    if (WorkModule(0x10, 0x2000000a))
    {
        WorkModule(0x16, 0x1e000092);
    }
    func_78(func_717);
}

void func_717()
{
    if (func_71(global60))
    {
        return 0x1;
    }
    if (WorkModule(0x10, 0x2000000b))
    {
        func_16(0xd4, 0);
        return 0x1;
    }
    if (global18 == 0x2)
    {
        gm_ar_leave(); // the air run when the stick holds forward, off any floor (v5)
        func_16(0xe, 0);
        return;
    }
    if (run_attack_update()) // tilts / down smash out of run (universal mechanics)
    {
        return 0x1;
    }
    if (func_43())
    {
        return;
    }
    if (global24 & 0x20 && WorkModule(0x15, 0x1e000074) == 0x1)
    {
        if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000078) == 0x1 && ItemModule(0x5, 0x8) == 0x1 && (global38 & 0x1) != 0)
    {
        func_16(0x8d, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e000077) == 0x1 && ItemModule(0x4) == 0x1 && (global24 & 0x20000000) != 0 && ItemModule(0x5, 0x800000) == 0)
    {
        func_16(0x8d, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00006f) == 0x1 && WorkModuleF(0, 0x1000006) <= 0 && func_88() <= WorkModuleF(0, 0x2000014) && (global24 & 0x20000000) != 0 && ItemModule(0x4) == 0)
    {
        func_16(0x39, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00006e) == 0x1 && (global24 & 0x20000000) != 0 && ItemModule(0x4) == 0)
    {
        func_16(0x37, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e00007f) == 0x1 && ItemModule(0x5, 0x4) == 0x1 && (global38 & 0x1) != 0)
    {
        func_16(0x97, 0x1);
        return;
    }
    if (global24 & 0x20)
    {
        if (WorkModule(0x15, 0x1e00005c))
        {
            func_16(0x31, 0x1);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000054))
    {
        if (global38 & 0x1)
        {
            func_16(0x27, 0x1);
            return;
        }
    }
    if (func_49())
    {
        return;
    }
    if (func_51())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000030) == 0x1)
    {
        if (WorkModuleF(0, 0x1000006) <= 0 && func_88() <= WorkModuleF(0, 0x2000014))
        {
            func_16(0x8, 0x1);
            return;
        }
    }
    if (WorkModule(0x10, 0x2000000a))
    {
        if (WorkModule(0x15, 0x1e000092) == 0x1)
        {
            if (func_84() < WorkModuleF(0, 0x2000001))
            {
                func_16(0x5, 0x1);
                return;
            }
        }
    }
    else if (func_84() < WorkModuleF(0, 0x200000e))
    {
        func_16(0x5, 0x1);
        return;
    }
    if (func_641())
    {
        return;
    }
}

int func_718(float arg0, float arg1, float arg2)
{
    if (arg0 > arg1)
    {
        if (arg2 < arg1 || arg2 >= arg0)
        {
            return 0x1;
        }
    }
    else if (arg2 >= arg0 && arg2 < arg1)
    {
        return 0x1;
    }
    return 0;
}

void func_719()
{
    int var0;
    float var1;
    float var2;
    float var3;
    var0 = 0x13;
    if (MotionModule(0xc, 0x15) == 0x1)
    {
        var1 = MotionModuleF(0x1);
        var0 = 0x14;
        var2 = WorkModuleF(0, 0x3000114);
        var3 = WorkModuleF(0, 0x3000115);
        if (func_718(var2, var3, var1) == 0x1)
        {
            var0 = 0x15;
        }
        else
        {
            var2 = WorkModuleF(0, 0x3000116);
            var3 = WorkModuleF(0, 0x3000117);
            if ((var2 != 0 || var3 != 0) && func_718(var2, var3, var1) == 0x1)
            {
                var0 = 0x15;
            }
        }
    }
    func_22(var0, 0, 1.0f);
    WorkModule(0x19, 0x1f000000);
    WorkModule(0x19, 0x1f000006);
    WorkModule(0x16, 0x1e000072);
    WorkModule(0x16, 0x1e000073);
    WorkModule(0x16, 0x1e000078);
    WorkModule(0x16, 0x1e00007f);
    WorkModule(0x16, 0x1e00005c);
    WorkModule(0x16, 0x1e000054);
    if (!StopModule(0x1))
    {
        func_721();
    }
    global16 = func_721;
}

void func_720()
{
    func_719();
    func_78(func_722);
}

void func_721()
{
    int var0;
    if (WorkModule(0x2712, 0x21000010) == 0)
    {
        var0 = MotionModuleF(0x1) >= BattleObjectF(0x63);
        if (WorkModule(0x6, 0x11000002) > WorkModule(0x6, 0x12000012) || var0)
        {
            if (var0 == 0)
            {
                WorkModule(0x17, 0x1e000063);
                WorkModule(0x17, 0x1e000064);
                WorkModule(0x17, 0x1e000065);
                WorkModule(0x17, 0x1e000094);
                WorkModule(0x17, 0x1e000062);
                WorkModule(0x17, 0x1e000076);
                WorkModule(0x17, 0x1e000074);
            }
            WorkModule(0x17, 0x1e000078);
            WorkModule(0x17, 0x1e00007f);
            WorkModule(0x17, 0x1e000054);
            WorkModule(0x2710, 0x21000010);
        }
    }
    WorkModule(0x9, 0x11000002);
}

void func_722()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (run_attack_update()) // tilts / down smash out of run (RunBrake) (universal mechanics)
    {
        return;
    }
    if (func_43())
    {
        return;
    }
    if (func_49())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000072) == 0x1 && ItemModule(0) && ItemModule(0x22) && global18 == 0)
    {
        if ((global38 & 0x1) != 0)
        {
            func_16(0x8a, 0x1);
            return;
        }
        else if (BattleObject(0x86, 0x1))
        {
            func_16(0x8a, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000073) == 0x1 && ItemModule(0x1) && ItemModule(0x4) == 0 && global18 == 0)
    {
        if ((global38 & 0x1) != 0)
        {
            func_16(0x8b, 0x1);
            return;
        }
        else if (BattleObject(0x86, 0x1))
        {
            func_16(0x8b, 0);
            return;
        }
    }
    if (global24 & 0x20)
    {
        if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
        {
            func_16(0x8c, 0);
            return;
        }
    }
    func_45();
    if (WorkModule(0x15, 0x1e00007f) == 0x1 && ItemModule(0x5, 0x4) == 0x1 && (global38 & 0x1) != 0 && global18 == 0)
    {
        func_16(0x97, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e000078) == 0x1 && ItemModule(0x5, 0x8) == 0x1 && (global38 & 0x1) != 0 && global18 == 0)
    {
        func_16(0x8d, 0x1);
        return;
    }
    if (global24 & 0x20)
    {
        if (WorkModule(0x15, 0x1e00005c))
        {
            func_16(0x31, 0x1);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000054) == 0x1 && global38 & 0x1)
    {
        func_16(0x27, 0x1);
        return;
    }
    if (func_51())
    {
        return;
    }
    if (WorkModule(0x2712, 0x2100000f) == 0x1 && func_88() <= WorkModuleF(0, 0x2000014))
    {
        func_16(0x8, 0x1);
        return;
    }
    if (func_695())
    {
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_723()
{
    func_703();
    func_78(func_724);
}

void func_724()
{
    float var0;
    if (func_71(global61))
    {
        return 0x1;
    }
    if (dash_turn_attack_update()) // tilts / down smash turning out of a dash (universal mechanics)
    {
        return 0x1;
    }
    if (func_704())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x10, 0x2100000e))
        {
            if (WorkModule(0x10, 0x2100000d))
            {
                var0 = WorkModuleF(0, 0x2000007);
                if (global48 * -WorkModuleF(0, 0x1000006) >= var0)
                {
                    func_16(0x3, 0x1);
                    return 0x1;
                }
            }
        }
    }
}

void func_725()
{
    func_703();
    WorkModule(0x16, 0x1e000032);
    func_78(func_726);
}

void func_726()
{
    float var0;
    if (func_71(global61))
    {
        return 0x1;
    }
    if (dash_turn_attack_update()) // tilts / down smash turning out of a dash (universal mechanics)
    {
        return 0x1;
    }
    if (func_704())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x15, 0x1e000032))
        {
            if (WorkModule(0x10, 0x2100000e))
            {
                if (WorkModule(0x10, 0x2100000d))
                {
                    var0 = WorkModuleF(0, 0x2000007);
                    if (global48 * -WorkModuleF(0, 0x1000006) >= var0)
                    {
                        func_16(0x3, 0x1);
                        return 0x1;
                    }
                }
            }
        }
    }
}

void func_727()
{
    func_728();
    func_78(func_730);
}

void func_728()
{
    int var0;
    func_22(0x16, 0, 1.0f);
    var0 = WorkModule(0x6, 0x13000050);
    WorkModule(0x7, var0, 0x11000002);
    WorkModule(0x16, 0x1e00006f);
    WorkModule(0x7, 0, 0x10000056);
    WorkModule(0x7, WorkModule(0x6, 0x120000e2), 0x11000003);
    WorkModule(0x16, 0x1e000063);
    WorkModule(0x16, 0x1e000055);
    WorkModule(0x16, 0x1e000059);
    WorkModule(0x16, 0x1e00007d);
    WorkModule(0x16, 0x1e00007b);
    WorkModule(0x16, 0x1e000028);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x16, 0x1e000084);
    WorkModule(0x16, 0x1e000088);
    WorkModule(0x16, 0x1e00007b);
    WorkModule(0x16, 0x1e000066);
    WorkModule(0x16, 0x1e000067);
    WorkModule(0x16, 0x1e000068);
    WorkModule(0x16, 0x1e000069);
    WorkModule(0x2710, 0x2100000a);
    WorkModule(0x19, 0x1f000006);
    if (!StopModule(0x1))
    {
        func_729();
    }
    global16 = func_729;
}

void func_729()
{
    if (WorkModule(0x6, 0x11000002) >= 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) < 0)
        {
            PostureModule(0x1);
        }
    }
    if (WorkModule(0x6, 0x11000003) >= 0)
    {
        WorkModule(0xa, 0x11000003);
        if (WorkModule(0x6, 0x11000003) < 0)
        {
            WorkModule(0x17, 0x1e00006f);
        }
    }
    WorkModule(0x9, 0x10000056);
    func_696();
}

void func_730()
{
    float var0;
    float var1;
    float var2;
    int var3;
    int var4;
    int var5;
    int var6;
    int var7;
    float var8;
    float var9;
    if (func_71(global59))
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (func_60())
    {
        return 0x1;
    }
    if (global18 == 0 && run_attack_update()) // tilts / down smash turning from a run (universal mechanics)
    {
        return 0x1;
    }
    var0 = PostureModuleF(0);
    var1 = global48 * var0;
    var2 = ControlModuleF(0);
    var3 = WorkModule(0x6, 0x12000017);
    var4 = WorkModule(0x6, 0x12000018);
    var5 = WorkModule(0x6, 0x10000056);
    var6 = 0;
    if (var5 >= var3 && var5 <= var3 + var4)
    {
        if (func_88() > 0)
        {
            var6 = 0x1;
        }
    }
    if (var6 == 0x1)
    {
        if (WorkModule(0x15, 0x1e000063))
        {
            if (func_72(global25))
            {
                if (global24 & 0x2000)
                {
                    func_16(0x153, 0x1);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e00007b) && ItemModule(0x5, 0x4) == 0x1)
        {
            if (global24 & 0x10)
            {
                func_16(0x94, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e00007d) && ItemModule(0x5, 0x4) == 0x1)
        {
            if (global24 & 0x2)
            {
                func_16(0x93, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e000074) && ItemModule(0x5, 0x8) == 0x1)
        {
            if (global24 & 0x2)
            {
                func_16(0x8c, 0);
                return 0x1;
            }
        }
        if (WorkModule(0x15, 0x1e000088) && ItemModule(0x5, 0x2) == 0x1)
        {
            if (global24 & 0x10)
            {
                if (ItemModule(0x1a) <= 0)
                {
                    func_16(0x8c, 0);
                    return 0x1;
                }
                else
                {
                    func_16(0x98, 0x1);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e000084) && ItemModule(0x5, 0x2) == 0x1)
        {
            if (global24 & 0x2)
            {
                if (ItemModule(0x1a) <= 0)
                {
                    func_16(0x8c, 0);
                    return 0x1;
                }
                else
                {
                    func_16(0x98, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (global18 == 0)
    {
        if (WorkModule(0x15, 0x1e00006f))
        {
            if (global24 & 0x20000000)
            {
                if (ItemModule(0x4) == 0)
                {
                    func_16(0x39, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (var6 == 0x1)
    {
        if (WorkModule(0x15, 0x1e000059))
        {
            if (global24 & 0x10)
            {
                var7 = ControlModule(0x16, 0, 0x4);
                var8 = PostureModuleF(0);
                if (var7 == 0x1 && var8 != -1.0f || var7 == 0x2 && var8 != 1.0f)
                {
                    ControlModule(0x17, 0, 0x4);
                    ControlModule(0x18, 0, 0x4);
                }
                else
                {
                    func_16(0x2b, 0x1);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x15, 0x1e000055))
        {
            if (global24 & 0x2)
            {
                var7 = ControlModule(0x16, 0, 0x1);
                var8 = PostureModuleF(0);
                if (var7 == 0x1 && var8 != -1.0f || var7 == 0x2 && var8 != 1.0f)
                {
                    ControlModule(0x17, 0, 0x1);
                    ControlModule(0x18, 0, 0x1);
                }
                else
                {
                    func_16(0x28, 0x1);
                    return 0x1;
                }
            }
        }
    }
    else
    {
        if (global24 & 0x10)
        {
            var7 = ControlModule(0x16, 0, 0x4);
            var8 = PostureModuleF(0);
            if (var7 == 0x1 && var8 != -1.0f || var7 == 0x2 && var8 != 1.0f)
            {
                ControlModule(0x17, 0, 0x4);
                ControlModule(0x18, 0, 0x4);
            }
        }
        if (global24 & 0x2)
        {
            var7 = ControlModule(0x16, 0, 0x1);
            var8 = PostureModuleF(0);
            if (var7 == 0x1 && var8 != -1.0f || var7 == 0x2 && var8 != 1.0f)
            {
                ControlModule(0x17, 0, 0x1);
                ControlModule(0x18, 0, 0x1);
            }
        }
    }
    if (global18 == 0)
    {
        if (WorkModule(0x15, 0x1e000028) == 0x1 && global24 & 0x4000000)
        {
            func_16(0x21, 0x1);
            return 0x1;
        }
        if (func_51())
        {
            return 0x1;
        }
        if (MotionModule(0x2712) || WorkModule(0x10, 0x2100000f) == 0x1)
        {
            if (func_88() >= WorkModuleF(0, 0x200000e))
            {
                func_16(0x4, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x10, 0x2100000e))
        {
            if (WorkModule(0x10, 0x2100000d) == 0)
            {
                if (func_84() < WorkModuleF(0, 0x200000e))
                {
                    func_16(0x9, 0x1);
                    return 0x1;
                }
            }
        }
        if (WorkModule(0x10, 0x2100000e))
        {
            if (WorkModule(0x10, 0x2100000d) == 0)
            {
                if (func_89() >= var9)
                {
                    func_16(0, 0x1);
                    return 0x1;
                }
            }
        }
    }
}

void func_731()
{
    func_22(0x17, 0, 1.0f);
    func_78(func_732);
}

void func_732()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (global18 == 0 && run_attack_update()) // tilts / down smash turning from a run (TurnRunBrake) (universal mechanics)
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00002c))
    {
        if (ControlModule(0x2712, 0x2))
        {
            func_16(0xa, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e00002b))
    {
        if (global32 >= WorkModuleF(0, 0x2000048))
        {
            if (ControlModule(0x271c))
            {
                func_16(0xa, 0x1);
                return 0x1;
            }
        }
    }
    if (func_694())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (MotionModule(0x2712))
        {
            func_16(0, 0);
            return 0x1;
        }
    }
}

void func_733()
{
    
}

void func_734()
{
    
}

void func_735()
{
    
}

void func_736()
{
    
}

void func_737()
{
    
}

void func_738()
{
    func_780();
}

void func_739()
{
    func_780();
}

void func_740()
{
    
}

void func_741()
{
    
}

void func_742()
{
    if (WorkModule(0x2712, 0x2100000d))
    {
        WorkModule(0x16, 0x1e00000b);
        WorkModule(0x2711, 0x2100000d);
    }
    else
    {
        WorkModule(0x17, 0x1e00000b);
    }
}

void func_743()
{
    CameraModule(0);
}

void func_744()
{
    int var0;
    gm_dash_step(); // the dash build-up (v6)
    var0 = WorkModule(0x6, 0x11000002);
    var0++;
    WorkModule(0x7, var0, 0x11000002);
    if (WorkModule(0x2712, 0x2100000d) == 0)
    {
        if ((float)var0 > WorkModuleF(0, 0x2000009))
        {
            WorkModule(0x2710, 0x2100000d);
        }
    }
    if (WorkModule(0x2712, 0x2100000e) == 0)
    {
        if ((float)var0 > WorkModuleF(0, 0x200000a))
        {
            WorkModule(0x2710, 0x2100000e);
        }
    }
    if (WorkModule(0x2712, 0x21000010) == 0)
    {
        WorkModule(0x2710, 0x21000010);
    }
}

void func_745()
{
    int var0;
    float var1;
    float var2;
    float var3;
    var0 = global6;
    if (var0 == 0x4)
    {
        
    }
    else if (var0 == 0x27)
    {
        
    }
    else if (var0 == 0xa)
    {
        
    }
    else if (var0 == 0x2b || var0 == 0x153)
    {
        var1 = KineticModuleF(0xb, 0x2);
        KineticModule(0x11, 0x2, 0, var1);
        gm_dash_exit(0); // the build-up's speed (energy 3) too (v6)
    }
    else if (global18 == 0)
    {
        var2 = WorkModuleF(0, 0x200000d);
        var3 = GroundModuleF(0);
        if (var3 < 1.0f)
        {
            var2 += (1.0f - var2) * (1.0f - var3);
        }
        KineticModule(0x8, 0x2, var2, 1.0f, 1.0f);
        gm_dash_exit(var2); // the build-up's speed (energy 3) too (v6)
    }
    CameraModule(0x1);
}

void func_746()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    BattleObject(0x73);
    var0 = WorkModule(0x6, 0x130000cb);
    var1 = WorkModuleF(0, 0x30000cd);
    var2 = WorkModuleF(0, 0x30000ce);
    var3 = WorkModuleF(0, 0x30000cf);
    var4 = 1.0f;
    EffectModule(0x2717, 0x10000ea, var0, var1, var2, var3, 0, 0, 0, var4, 0);
    EffectModule(0x1f, 0x32, 0);
    func_747(0);
    var5 = WorkModuleF(0, 0x3000103);
    var6 = WorkModuleF(0, 0x3000104);
    var7 = WorkModuleF(0, 0x3000105);
    AttackModule(0x2720, 0, 0, var5, var6, var7);
    WorkModule(0x2710, 0x2100000e);
}

void func_747(int arg0)
{
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var1 = BattleObject(0x77, 0x36);
    var2 = WorkModuleF(0, 0x90000a8 + var1 - 0x1);
    var3 = WorkModuleF(0, 0x90000ab + var1 - 0x1);
    var4 = (float)WorkModule(0x6, 0x190000ae + var1 - 0x1) + 0;
    var5 = (float)arg0 / var4;
    if (var5 > 1.0f)
    {
        var5 = 1.0f;
    }
    var6 = var2 * (1.0f - var5) + var3 * var5;
    AttackModule(0x271a, 0, var6);
}

void func_748()
{
    EffectModule(0x9, 0x10000ea, 0, 0x1);
    WorkModule(0x2710, 0x2100000e);
    EffectModule(0x20, 0x32);
}

void func_749()
{
    float var0;
    float var1;
    float var2;
    float var3;
    var0 = WorkModuleF(0, 0x1000007);
    var1 = WorkModuleF(0, 0x1000008);
    if (WorkModule(0x10, 0x2000000a))
    {
        var2 = WorkModuleF(0, 0x200021d);
        var1 *= var2;
        if (var1 < var2)
        {
            var1 = var2;
        }
    }
    else
    {
        var1 *= func_13(var0);
    }
    var3 = WorkModuleF(0, 0x2000019);
    if (var1 > var3)
    {
        var1 = var3;
    }
    MotionModule(0x4, var1);
}

void func_750()
{
    float var0;
    int var1;
    float var2;
    float var3;
    if (BattleObject(0x6e, 0x36) == 0x1)
    {
        func_746();
    }
    var0 = WorkModuleF(0, 0x300000b);
    var1 = WorkModule(0x10, 0x2000000a);
    var2 = 0;
    var3 = 0;
    func_762(var0, 0x12, 0x1000007, 1.0f, 0x1000008, 0); // the animation factor (0x1000008)
    gm_run_begin(); // the dash build-up goes on (v6): kinetic 0x6 (was 0xe, or 0x46 with the curry), the speed
    func_749();
    CameraModule(0);
}

void func_751()
{
    float var0;
    float var1;
    var0 = WorkModuleF(0, 0x300000b);
    if (WorkModule(0x10, 0x2100000d))
    {
        func_762(var0, 0x12, 0x1000007, 1.0f, 0x1000008, 0);
        WorkModule(0x2711, 0x2100000d);
    }
    var1 = 0;
    gm_dash_step(); // the dash build-up, no cap (v6; was func_774: run_accel_mul / add to run_speed_max)
    func_749();
    if (WorkModuleF(0, 0x1000006) > 0)
    {
        WorkModule(0x3, 1.0f, 0x1000006);
    }
    if (WorkModule(0x10, 0x2100000e))
    {
        WorkModule(0x9, 0x11000002);
        func_747(WorkModule(0x6, 0x11000002));
    }
}

void func_752()
{
    CameraModule(0x1);
    if (WorkModule(0x10, 0x2100000e))
    {
        func_748();
    }
}

void func_753()
{
    WorkModule(0, WorkModule(0x6, 0x1300004d), 0x1000006);
    WorkModule(0x11, 0x2100000f);
    CameraModule(0);
}

void func_754()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    int var6;
    if (WorkModule(0x10, 0x2100000e) == 0)
    {
        var0 = WorkModuleF(0, 0x300000b) * WorkModuleF(0, 0x2000011);
        var1 = KineticModuleF(0, 0x1);
        var1 = func_13(var1);
        var2 = MotionModuleF(0x1);
        var3 = BattleObjectF(0x63);
        if (var1 > var0 && var3 > var2)
        {
            var5 = WorkModuleF(0, 0x3000007) * WorkModuleF(0, 0x2000010) * GroundModuleF(0);
            var6 = (int)((var1 - var0) / var5);
            if (var6 == 0)
            {
                var4 = var3 - var2;
            }
            else
            {
                var4 = (var3 - var2) / (float)var6;
            }
        }
        else
        {
            var4 = 1.0f;
            WorkModule(0x11, 0x2100000e);
        }
        MotionModule(0x4, var4);
    }
    if (WorkModuleF(0, 0x1000006) > 0)
    {
        WorkModule(0x3, 1.0f, 0x1000006);
    }
}

void func_755()
{
    CameraModule(0x1);
}

void func_756()
{
    float var0;
    float var1;
    float var2;
    if (StatusModule(0) == 0x7)
    {
        var0 = 0;
        WorkModule(0, var0, 0x1000007);
        WorkModule(0x11, 0x2100000d);
    }
    else
    {
        var1 = WorkModuleF(0, 0x300004f);
        WorkModule(0, var1, 0x1000007);
        WorkModule(0x12, 0x2100000d);
    }
    WorkModule(0x12, 0x2100000f);
    var2 = PostureModuleF(0);
    WorkModule(0, var2, 0x1000006);
    PostureModule(0x1);
    CameraModule(0);
}

void func_757()
{
    float var0;
    float var1;
    float var2;
    int var3;
    float var4;
    float var5;
    float var6;
    float var7;
    WorkModule(0x12, 0x2100000e);
    var0 = 0;
    if (WorkModuleF(0, 0x1000007) > var0)
    {
        var1 = 1.0f;
        WorkModule(0x3, var1, 0x1000007);
    }
    else if (WorkModule(0x10, 0x2100000f) == 0)
    {
        WorkModule(0x11, 0x2100000f);
        WorkModule(0x11, 0x2100000e);
    }
    var2 = WorkModuleF(0, 0x2000007);
    var3 = WorkModule(0x6, 0x12000008);
    var4 = ControlModuleF(0);
    var5 = -WorkModuleF(0, 0x1000006);
    var6 = var4 * var5;
    var7 = (float)ControlModule(0x2);
    if (var6 > var2 && var7 < (float)var3)
    {
        WorkModule(0x11, 0x2100000d);
    }
}

void func_758()
{
    CameraModule(0x1);
}

void func_759()
{
    float var0;
    float var1;
    var0 = PostureModuleF(0);
    WorkModule(0, var0, 0x1000007);
    WorkModule(0x12, 0x2100000e);
    var1 = WorkModuleF(0, 0x2000016);
    WorkModule(0, var1, 0x1000006);
    WorkModule(0x12, 0x2100000d);
    if (WorkModule(0x10, 0x20000016))
    {
        SoundModule(0x2710, 0x350062);
    }
    CameraModule(0);
}

void func_760()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    if (WorkModule(0x10, 0x2100000d))
    {
        if (WorkModule(0x10, 0x2100000e) == 0)
        {
            var0 = 0;
            MotionModule(0x4, var0);
            WorkModule(0x11, 0x2100000e);
        }
        else
        {
            var1 = 0;
            var2 = WorkModuleF(0, 0x1000007);
            if (var2 * KineticModuleF(0, 0x1) <= var1)
            {
                var0 = 1.0f;
                MotionModule(0x4, var0);
                WorkModule(0x12, 0x2100000d);
            }
            else if (WorkModule(0x6, 0x11000002) < 0)
            {
                var3 = 1.0f;
                var4 = GroundModuleF(0);
                if (var4 < var3 && GroundModule(0x10, var2))
                {
                    var0 = 1.0f;
                    MotionModule(0x4, var0);
                    WorkModule(0x12, 0x2100000d);
                }
            }
        }
    }
}

void func_761()
{
    int var0;
    var0 = global6;
    if (var0 == 0x39 || var0 == 0x21)
    {
        PostureModule(0, WorkModuleF(0, 0x1000007));
    }
    CameraModule(0x1);
}

void func_762(float arg0, int arg1, int arg2, float arg3, int arg4, int arg5)
{
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    int var11;
    float var12;
    float var13;
    var6 = KineticModuleF(0, 0x1);
    var7 = MotionModuleF(0, arg1);
    var8 = 0;
    var9 = arg3 * arg0;
    var10 = WorkModuleF(0, 0x2000289);
    if (var9 > var10)
    {
        var9 = var10;
    }
    if (arg5)
    {
        if (var6 * PostureModuleF(0) < 0)
        {
            var8 = var6 / arg0;
        }
    }
    else if (var6 * PostureModuleF(0) > 0)
    {
        var8 = var6 / arg0;
    }
    WorkModule(0, var8, arg2);
    var11 = MotionModule(0, arg1);
    var12 = var7 / (float)var11;
    if (var12 == 0)
    {
        var12 = 9.999999747378752e-05f;
    }
    var13 = var9 / var12;
    WorkModule(0, var13, arg4);
}

void func_763(int arg0, int arg1, int arg2, int arg3, int arg4, int arg5)
{
    float var6;
    int var7;
    float var8;
    float var9;
    int var10;
    int var11;
    var6 = func_13(WorkModuleF(0, arg3));
    var7 = func_770(var6, arg0, arg1, arg2);
    var8 = func_772(arg0, arg1, arg2, var7, var6, arg4, arg5);
    var9 = 0;
    var10 = MotionModule(0, var7);
    func_22(var7, var9, var8);
    var11 = MotionModule(0xe);
    MotionModule(0x5, func_772(arg0, arg1, arg2, var7, var6, 1.0f, 0x1000007));
}

void func_764(int arg0, int arg1, int arg2, int arg3)
{
    float var4;
    float var5;
    int var6;
    var4 = 1.0f;
    var5 = WorkModuleF(0, 0x3000003);
    arg0 = 0xc;
    var6 = 0;
    func_762(var5, arg0, 0x1000006, var4, 0x1000007, var6);
    func_763(arg1, arg2, arg3, 0x1000006, var4, 0x1000007);
    CameraModule(0);
}

void func_765()
{
    func_764(0xc, 0xc, 0xb, 0xa);
    gm_bomb_walk_begin(); // v8: a new walk (no armor until his first stride moves him)
}

void func_766(int arg0, int arg1, int arg2, int arg3)
{
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    var4 = 1.0f;
    var5 = WorkModuleF(0, 0x3000003);
    var6 = WorkModuleF(0, 0x3000001);
    var7 = WorkModuleF(0, 0x3000002);
    var8 = WorkModuleF(0, 0x2000002);
    var9 = WorkModuleF(0, 0x1000006);
    func_774(var9, var5, var6, var7, var8, 0x1000006, var4, 0x1);
    func_773(arg0, arg1, arg2, 0x1000006, var4, 0x1000007, arg3);
    if (StopModule(0x1) == 0 && SlowModule(0x2) == 0)
    {
        func_775();
    }
    func_776();
}

void func_767()
{
    func_766(0xc, 0xb, 0xa);
}

// Giga Mac's long walk (tools/gigamac_walk.py builds the animation from the same two numbers: keep them equal).
// The animation: step 1 (gm_walk_step frames), delay (gm_walk_delay), step 2, delay, + the end frame.
int gm_walk_step()
{
    return 50;
}

int gm_walk_delay()
{
    return 20; // v8: 24 -> 20
}

// v24 (the user: "make the walk stride have 25% less delay"): the delays (motion frames 50 - 70 and 120 - 140, where he
// stands still between strides) played at this rate instead of 1.0: their 20 motion frames in 15 game frames (25 %
// less). The animation, its frame numbers (lift-off 3 / 73, plant 44 / 114) and the steps' rate are unchanged
float gm_walk_drate() { return 1.3333334f; }

// v12: Walk's / WalkBrake's treaded kind (StatusModule(0x2713)'s 2nd value, fighters/gigamac/README.md "GigaMac v12"):
// 0 a footstool with its reaction (vanilla), 1 a footstool with none, 2 no footstool at all
int gm_walk_tread() { return 2; }

// v16 (the user: "make it so that Giga Mac's walk only uses the most forward walk speed, rather than having different
// speeds"): the stick's X as Little Mac's walk code (func_774) reads it, for a tilt in the walk range (at least the
// walk threshold, common 0x2000001): full (1.0) its way. Under the threshold (let go) it is as it was
float gm_walk_full(float x)
{
    if (x < 0.0f)
    {
        return -1.0f;
    }
    return 1.0f;
}

// The walk's exec: Little Mac's (func_767: the stick's walk speed, the animation's rate proportional to it), then in
// a delay the rate gm_walk_drate() whatever the tilt (he stands still: TransN is flat there; v4 - v23: 1.0), and in
// the last delay's last frame (the one its rate would carry to the end) the motion restarted at frame 0, so the loop
// never jumps TransN back (the walk moves by the MOTION kinetic type).
void gm_walk_exec()
{
    float var0;
    float var1;
    float var2;
    float pf;
    pf = gm_bomb_prev;
    gm_bomb_walk(MotionModuleF(0x1)); // v8: the walking armor and the step explosion
    func_767();
    var0 = MotionModuleF(0x1);
    var1 = (float)gm_walk_step();
    var2 = (float)(gm_walk_step() + gm_walk_delay());
    if (var0 >= var1 && var0 < var2)
    {
        MotionModule(0x4, gm_walk_drate());
    }
    if (var0 >= var2 + var1)
    {
        MotionModule(0x4, gm_walk_drate());
        if (var0 >= var2 + var2 - gm_walk_drate())
        {
            func_22(MotionModule(0x7), 0, 1.0f);
        }
    }
    gm_walk_stride(pf); // v11: a stride once started runs to its plant
}

// v11 (fighters/gigamac/README.md "GigaMac v11"): the stride lock. From the lead foot's lift-off (gm_walk_lift() frames
// into a step: motion frames 3 and 73) to its plant (gm_bomb_plant(): 44 and 114) Walk's loop (func_710) takes no
// transition but the game's own (Fall when the floor goes; being hit or grabbed changes the status from outside), and
// the step runs on: Walk's exec never lets a stride slow down (the walk speed, work float 0x1000006, stays at the
// highest it has had since the lift-off, the rate with it: the one Little Mac's func_772 gives that speed), and with
// the stick let go it runs at gm_walk_rmin() at least. Past the plant everything is as before.
float gm_walk_lift() { return 3.0f; }
float gm_walk_rmin() { return 0.5f; }
float gm_walk_v0;   // the walk speed (work float 0x1000006): the highest since this stride's lift-off
int gm_walk_vok;    // 1 once this walk has had a lift-off (gm_walk_v0 set)

int gm_walk_locked()
{
    float ph;
    ph = gm_bomb_phase(MotionModuleF(0x1));
    if (ph >= gm_walk_lift() && ph < gm_bomb_plant())
    {
        return 0x1;
    }
    return 0;
}

// Walk's exec, last (pf: the motion frame at the last exec, -1 in a new walk)
void gm_walk_stride(float pf)
{
    float f;
    float r;
    f = MotionModuleF(0x1);
    if (pf >= 0 && f > pf && gm_bomb_phase(pf) < gm_walk_lift() && gm_walk_locked())
    {
        gm_walk_v0 = WorkModuleF(0, 0x1000006); // the lift-off, crossed this frame
        gm_walk_vok = 0x1;
    }
    if (gm_walk_locked() && gm_walk_vok && func_13(WorkModuleF(0, 0x1000006)) > func_13(gm_walk_v0))
    {
        gm_walk_v0 = WorkModuleF(0, 0x1000006); // faster: the stick tilted further (or still building from a stand)
    }
    if (gm_walk_locked() && gm_walk_vok && func_13(WorkModuleF(0, 0x1000006)) < func_13(gm_walk_v0))
    {
        r = func_772(0xc, 0xb, 0xa, MotionModule(0x7), func_13(gm_walk_v0), 1.0f, 0x1000007); // func_773's rate for it
        if (func_84() < WorkModuleF(0, 0x2000001) && r < gm_walk_rmin())
        {
            r = gm_walk_rmin(); // the stick let go
        }
        WorkModule(0, gm_walk_v0, 0x1000006);
        MotionModule(0x4, r);
    }
}

void func_768()
{
    CameraModule(0x1);
    gm_bomb_walk_end(); // v8: leaving Walk: the armor off
}

void func_769()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000006);
    WorkModule(0, -var0, 0x1000006);
}

int func_770(float arg0, int arg1, int arg2, int arg3)
{
    float var4;
    int var5;
    var4 = 1.0f;
    var5 = 0;
    if (arg0 > WorkModuleF(0, 0x3000006) * var4)
    {
        var5 = arg1;
    }
    else if (arg0 >= WorkModuleF(0, 0x3000005) * var4)
    {
        var5 = arg2;
    }
    else
    {
        var5 = arg3;
    }
    return var5;
}

float func_771(float arg0, float arg1)
{
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var2 = WorkModuleF(0, 0x3000004);
    var3 = arg0;
    if (var2 > 0)
    {
        var4 = 0.014999999664723873f * var2;
        var5 = 0.20000000298023224f * var2;
        var6 = arg0 * 2.0f;
        var3 = MathF(0xb, var4, var5, var6) * 0.5f;
        var3 *= 0.5f / arg1;
    }
    return var3;
}

float func_772(int arg0, int arg1, int arg2, int arg3, float arg4, float arg5, int arg6)
{
    float var7;
    float var8;
    float var9;
    float var10;
    var7 = 0;
    var8 = WorkModuleF(0, 0x3000005);
    if (arg3 == arg2)
    {
        var9 = func_771(arg4, var8);
        var7 = var9 / (var8 * 0.5f * arg5);
    }
    else if (arg3 == arg1)
    {
        var7 = arg4 / ((var8 * arg5 + WorkModuleF(0, 0x3000006) * arg5) * 0.5f);
    }
    else
    {
        var7 = arg4 / arg5;
    }
    var7 *= WorkModuleF(0, arg6);
    var7 *= WorkModuleF(0, 0x18);
    var10 = WorkModuleF(0, 0x2000004);
    if (var7 > var10)
    {
        var7 = var10;
    }
    return var7;
}

void func_773(int arg0, int arg1, int arg2, int arg3, int arg4, int arg5, int arg6)
{
    float var7;
    int var8;
    int var9;
    float var10;
    int var11;
    float var12;
    int var13;
    var7 = func_13(WorkModuleF(0, arg3));
    if (MotionModule(0x6))
    {
        var8 = MotionModule(0x7);
        var9 = MotionModule(0xe);
        var10 = func_772(arg0, arg1, arg2, var8, var7, arg4, arg5);
        MotionModule(0x4, var10);
        MotionModule(0x5, func_772(arg0, arg1, arg2, var9, var7, arg4, arg5));
    }
    else
    {
        var8 = func_770(var7, arg0, arg1, arg2);
        var10 = func_772(arg0, arg1, arg2, var8, var7, arg4, arg5);
        var11 = MotionModule(0x7);
        if (var8 != var11)
        {
            if (arg6 != 0)
            {
                if ((*arg6)(var8, var11) == 0x1)
                {
                    var12 = MotionModuleF(0x1);
                    func_22(var8, var12, var10);
                    return;
                }
            }
            var13 = MotionModule(0, var8);
            var12 = MotionModuleF(0x1) / (float)MotionModule(0) * (float)var13;
            func_22(var8, var12, var10);
            var9 = MotionModule(0xe);
            MotionModule(0x5, func_772(arg0, arg1, arg2, var9, var7, 1.0f, 0x1000007));
        }
        else
        {
            MotionModule(0x4, var10);
        }
    }
}

void func_774(float arg0, float arg1, float arg2, float arg3, float arg4, int arg5, float arg6, int arg7)
{
    float var8;
    float var9;
    float var10;
    float var11;
    float var12;
    float var13;
    float var14;
    float var15;
    float var16;
    float var17;
    var8 = ControlModuleF(0);
    if (arg7 == 0x1 && func_13(var8) >= WorkModuleF(0, 0x2000001))
    {
        // v16 (Giga Mac's walk, the only arg7 1 caller): any tilt in the walk range walks as at full tilt (the speed,
        // its build-up and the animation's rate are the full tilt's)
        var8 = gm_walk_full(var8);
    }
    var9 = arg2 / arg1;
    var10 = arg3 / arg1;
    var11 = var8 * var9 * arg6;
    if (var8 > 0)
    {
        var11 += var10 * arg6;
    }
    else
    {
        var11 += -var10 * arg6;
    }
    var12 = var8 * arg6;
    var13 = WorkModuleF(0, 0x2000289);
    if (var12 > var13)
    {
        var12 = var13;
    }
    if (arg7 == 0x1 && WorkModule(0x10, 0x2000004c))
    {
        var14 = WorkModuleF(0, 0x3000005) / arg6 - 0.0010000000474974513f;
        if (var12 > var14)
        {
            var12 = var14;
        }
        else if (var12 < -var14)
        {
            var12 = -var14;
        }
    }
    if (var12 > 9.999999747378752e-06f || var12 < -9.999999747378752e-06f)
    {
        var15 = arg0 / var12;
        if (var15 > 0 && var15 < 1.0f)
        {
            var15 = 1.0f - var15;
            var11 *= var15 * arg4;
        }
    }
    else
    {
        var11 = 0;
    }
    var16 = WorkModuleF(0, 0x3000007) / arg1;
    if (var12 == 0)
    {
        if (func_13(var16) > func_13(arg0))
        {
            var11 = -arg0;
        }
        else if (arg0 > 0)
        {
            var11 = -var16;
        }
        else
        {
            var11 = var16;
        }
    }
    else if (var11 > 0)
    {
        if (arg0 + var11 > var12)
        {
            var11 = -var16;
            if (arg0 + var11 < var12)
            {
                var11 = var12 - arg0;
            }
        }
    }
    else if (arg0 + var11 < var12)
    {
        var11 = var16;
        if (arg0 + var11 > var12)
        {
            var11 = var12 - arg0;
        }
    }
    var17 = arg0 + var11;
    WorkModule(0, var17, arg5);
}

void func_775()
{
    
}

void func_776()
{
    
}

void func_777()
{
    CameraModule(0);
}

void func_778()
{
    float var0;
    float var1;
    var0 = 0.0010000000474974513f;
    var1 = KineticModuleF(0, 0x1);
    if (!WorkModule(0x10, 0x2100000e))
    {
        if (func_13(var1) > var0)
        {
            MotionModule(0x4, WorkModuleF(0, 0x2000005));
            WorkModule(0x11, 0x2100000e);
        }
        else
        {
            MotionModule(0x4, 1.0f);
        }
    }
    else if (func_13(var1) <= var0)
    {
        MotionModule(0x4, 1.0f);
    }
}

void func_779()
{
    CameraModule(0x1);
}

void func_780()
{
    int var0;
    var0 = global6;
    if (var0 == 0x20 || var0 == 0x21)
    {
        PostureModule(0x1);
        PostureModule(0x2);
    }
    else if (WorkModule(0x10, 0x2100000f) == 0)
    {
        if (var0 == 0xa)
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
    }
}

void func_781()
{
    float var0;
    int var1;
    if (!global3 && global4 != 0x4b)
    {
        var0 = (float)WorkModule(0x6, 0x1000003e);
        var1 = (int)(var0 * WorkModuleF(0, 0x2000115));
        if (var1 > WorkModule(0x6, 0x12000116))
        {
            var1 = WorkModule(0x6, 0x12000116);
        }
        if (var1 > 0)
        {
            WorkModule(0x7, var1, 0x1100000c);
            WorkModule(0, 1.0f + 0, 0x100000c);
            WorkModule(0x2710, 0x21000015);
            KineticModule(0xc, 0x1);
            KineticModule(0xc, 0x4);
            StatusModule(0x2712, 0x1);
            GroundModule(0x2719, 0xff);
        }
    }
}

void func_782()
{
    if (WorkModule(0x10, 0x21000015))
    {
        KineticModule(0xb, 0x1);
        KineticModule(0xb, 0x4);
        StatusModule(0x2712, 0);
        MotionModule(0x4, WorkModuleF(0, 0x100000c));
        GroundModule(0x271a);
        WorkModule(0x2711, 0x21000015);
    }
}

int func_783()
{
    int var0;
    var0 = 0x4;
    if (WorkModule(0x6, 0x1000006b) != 0)
    {
        var0 |= 0x3e0;
    }
    StatusModule(0x5, 0, 0x20, 0x1, 0, 0x1, 0, 0, 0x80, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, var0, 0, 0);
    return 0;
}

void func_784()
{
    WorkModule(0x16, 0x1e000000);
    WorkModule(0x16, 0x1e000002);
    WorkModule(0x16, 0x1e000005);
    if (!StopModule(0x1))
    {
        func_785();
    }
    global16 = func_785;
    func_78(func_786);
}

void func_785()
{
    if (WorkModule(0x10, 0x2100000e) == 0x1 && WorkModule(0x10, 0x2100000d) == 0)
    {
        CancelModule(0x2710);
        WorkModule(0x2710, 0x2100000d);
    }
}

void func_786()
{
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000002) == 0x1 && WorkModule(0x10, 0x2100000e) == 0x1 && MotionModule(0x2712) == 0x1 && global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000000) == 0x1)
    {
        if (WorkModule(0x10, 0x2100000e) == 0x1)
        {
            if (MotionModule(0x2712) == 0x1)
            {
                if (global18 == 0)
                {
                    func_16(0, 0);
                    return;
                }
            }
        }
    }
    if (GroundModule(0x2722, 0x2) == 0x1 && -KineticModuleF(0x4, 0x4) > WorkModuleF(0, 0x200010b))
    {
        func_16(0x49, 0);
        return 0x1;
    }
    if (GroundModule(0x2722, 0x4) == 0x1 && KineticModuleF(0x4, 0x4) > WorkModuleF(0, 0x200010b))
    {
        func_16(0x49, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000005) == 0x1 && global18 == 0x2)
    {
        func_16(0x4c, 0);
        return;
    }
}

void func_787()
{
    
}

int func_788()
{
    int var0;
    var0 = 0x4;
    if (WorkModule(0x6, 0x1000006b) != 0)
    {
        var0 |= 0x3e0;
    }
    StatusModule(0x5, 0x2, 0x21, 0x5, 0, 0x1, 0, 0, 0x80, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, var0, 0, 0);
    return 0;
}

void func_789()
{
    WorkModule(0x16, 0x1e000002);
    WorkModule(0x16, 0x1e00000d);
    WorkModule(0x16, 0x1e00001b);
    if (!StopModule(0x1))
    {
        func_790();
    }
    global16 = func_790;
    WorkModule(0, PostureModuleF(0x2) + 0, 0x100000b);
    func_78(func_791);
}

void func_790()
{
    int var0;
    if (StopModule(0) == 0)
    {
        if (WorkModule(0x10, 0x2100000e) == 0x1 && WorkModule(0x10, 0x2000000b) == 0 && WorkModule(0x10, 0x20000032) == 0)
        {
            if (WorkModule(0x10, 0x2100000d) == 0)
            {
                CancelModule(0x2710);
                KineticModule(0, 0);
                WorkModule(0x19, 0x1f00000a);
                BattleObject(0x17, 0x4);
                WorkModule(0x2710, 0x2100000d);
            }
            if (KineticModuleF(0x5, 0x4) <= 0)
            {
                WorkModule(0x19, 0x1f00000f);
                WorkModule(0x19, 0x1f000010);
                WorkModule(0x19, 0x1f000011);
            }
            func_550();
        }
        var0 = WorkModule(0x6, 0x1100000e);
        if (var0 > 0)
        {
            if (StatusModule(0x6) == 0)
            {
                var0--;
                if (var0 <= 0)
                {
                    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
                    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
                }
                WorkModule(0x7, var0, 0x1100000e);
            }
        }
    }
}

void func_791()
{
    float var0;
    float var1;
    float var2;
    if (CancelModule(0x2713) == 0x1)
    {
        if (global18 == 0)
        {
            var0 = WorkModuleF(0, 0x100000b) - PostureModuleF(0x2);
            if (var0 < 2.0f)
            {
                func_16(0x1a, 0);
                return;
            }
        }
        if (func_41() != 0)
        {
            return;
        }
    }
    if (func_58())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000002) == 0x1 && WorkModule(0x10, 0x2100000e) == 0x1 && MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00000d) == 0x1 && global18 == 0 && KineticModuleF(0x3, 0x4) >= WorkModuleF(0, 0x2000058) && !(StopModule(0) == 0x1 || WorkModule(0x6, 0x11000003) > 0))
    {
        func_16(0x4d, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00001b) == 0x1 && global18 == 0 && !(StopModule(0) == 0x1 || WorkModule(0x6, 0x11000003) > 0))
    {
        func_16(0x16, 0);
        return;
    }
    if (StatusModule(0x6) == 0)
    {
        var1 = PostureModuleF(0x2);
        var2 = PostureModuleF(0x9);
        if (var1 <= var2)
        {
            if (WorkModule(0x10, 0x21000014) == 0)
            {
                WorkModule(0, var2 + 0, 0x100000b);
                WorkModule(0x2710, 0x21000014);
            }
        }
        else
        {
            WorkModule(0x2711, 0x21000014);
        }
    }
}

void func_792()
{
    
}

int func_793()
{
    int var0;
    var0 = 0x4;
    if (WorkModule(0x6, 0x1000006b) != 0)
    {
        var0 |= 0x3e0;
    }
    StatusModule(0x5, 0x2, 0x22, 0x5, 0, 0x1, 0x11000000, 0, 0x80, 0);
    if (WorkModule(0x10, 0x2100001c))
    {
        var0 |= 0x8;
        WorkModule(0x2711, 0x2100001c);
    }
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, var0, 0, 0);
    return 0;
}

int func_794()
{
    int var0;
    var0 = 0x4;
    if (WorkModule(0x6, 0x1000006b) != 0)
    {
        var0 |= 0x3e0;
    }
    StatusModule(0x5, 0x2, 0x22, 0x5, 0, 0x1, 0, 0, 0x80, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, var0, 0, 0);
    return 0;
}

int func_795()
{
    StatusModule(0x5, 0x2, 0x5a, 0x5, 0x4, 0x1, 0x2, 0, 0, 0x100);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_796()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (BattleObject(0x57) == 0x1 && !WorkModule(0x10, 0x20000076))
    {
        EffectModule(0x2723, 0x100009f, 0x1, 0x1);
        EffectModule(0x2710, 0x100009f, WorkModule(0x6, 0x1300006a), 0, 0, 0, 0, 90.0f * PostureModuleF(0), 0, 1.0f, 0, 0, 0, 0, 0, 0, 0);
    }
    var0 = sys_40(0xe);
    if (var0 > 0)
    {
        var1 = ModelModuleF(0, 0x3);
        var2 = ModelModuleF(0x1, 0x3);
        var3 = ModelModuleF(0x2, 0x3);
        EffectModule(0x2732, 0x2, 0, var0, var0, var1, var2, var3, 0, 0x1);
    }
}

void func_797()
{
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e00000d);
    WorkModule(0x16, 0x1e000006);
    WorkModule(0x16, 0x1e000007);
    WorkModule(0x16, 0x1e000008);
    WorkModule(0x16, 0x1e000009);
    if (WorkModule(0x10, 0x21000018) == 0)
    {
        WorkModule(0x16, 0x1e000017);
        WorkModule(0x16, 0x1e000016);
        WorkModule(0x16, 0x1e000015);
        WorkModule(0x16, 0x1e000018);
        WorkModule(0x16, 0x1e000014);
        WorkModule(0x16, 0x1e000013);
    }
    else
    {
        WorkModule(0x17, 0x1e000017);
        WorkModule(0x17, 0x1e000016);
        WorkModule(0x17, 0x1e000015);
        WorkModule(0x17, 0x1e000018);
        WorkModule(0x17, 0x1e000014);
        WorkModule(0x17, 0x1e000013);
    }
}

void func_798()
{
    func_797();
    func_800();
    func_796();
    func_78(func_799);
}

int func_799()
{
    if (CancelModule(0x2713) == 0x1 && func_41() != 0)
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000005))
    {
        if (MotionModule(0x2712))
        {
            if (WorkModule(0x10, 0x2100000e))
            {
                func_16(0x4c, 0);
                return 0x1;
            }
        }
    }
    if (func_805())
    {
        return 0x1;
    }
    if (func_806() == 0x1)
    {
        return 0x1;
    }
    if (func_807() == 0x1)
    {
        return 0x1;
    }
    if (func_808() == 0x1)
    {
        return 0x1;
    }
    return 0;
}

void func_800()
{
    if (DamageModuleF(0x7) < WorkModuleF(0, 0x200014b))
    {
        WorkModule(0x7, 0x1, 0x11000005);
    }
    else if (DamageModuleF(0x7) < WorkModuleF(0, 0x200014c))
    {
        WorkModule(0x7, 0x2, 0x11000005);
    }
    else
    {
        WorkModule(0x7, 0x3, 0x11000005);
    }
}

int func_801()
{
    if (BattleObject(0x86, 0))
    {
        return 0x1;
    }
    return ControlModule(0x2722, 0x3) < WorkModule(0x6, 0x12000081) && ControlModule(0x2723, 0x3) >= WorkModule(0x6, 0x12000080);
}

int func_802()
{
    if (WorkModule(0x10, 0x2000005a))
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000017) == 0x1 && GroundModule(0x2722, 0x6) == 0x1 && func_801() == 0x1 && ControlModule(0x2722, 0x2) < WorkModule(0x6, 0x12000081) && func_95() == 0 && global18 == 0x2)
    {
        func_16(0x67, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000016) == 0x1 && GroundModule(0x2722, 0x6) == 0x1 && func_801() == 0x1 && global32 >= WorkModuleF(0, 0x200001f) && func_95() == 0 && global18 == 0x2)
    {
        func_16(0x67, 0x1);
        return 0x1;
    }
    return 0;
}

int func_803()
{
    if (WorkModule(0x10, 0x2000005a))
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000015) == 0x1 && GroundModule(0x2722, 0x6) == 0x1 && func_801() == 0x1 && func_95() == 0 && global18 == 0x2)
    {
        func_16(0x66, 0x1);
        return 0x1;
    }
    return 0;
}

int func_804()
{
    if (WorkModule(0x10, 0x2000005a))
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000018) == 0x1 && GroundModule(0x2722, 0x1) == 0x1 && func_801() == 0x1 && func_95() == 0 && global18 == 0x2)
    {
        func_16(0x68, 0x1);
        return 0x1;
    }
    return 0;
}

int func_805()
{
    if (func_802() == 0x1)
    {
        return 0x1;
    }
    if (func_803() == 0x1)
    {
        return 0x1;
    }
    if (func_804() == 0x1)
    {
        return 0x1;
    }
    if (func_59())
    {
        return 0x1;
    }
    if (func_61())
    {
        return 0x1;
    }
    if (func_62())
    {
        return 0x1;
    }
    if (func_63())
    {
        return 0x1;
    }
    if (!global3)
    {
        if (func_809())
        {
            return 0x1;
        }
    }
    else
    {
        func_811();
    }
    return 0;
}

int func_806()
{
    if (WorkModule(0x15, 0x1e000006) == 0x1 && global18 == 0x2 && GroundModule(0x2722, 0x2) == 0x1 && -KineticModuleF(0x4, 0x4) > WorkModuleF(0, 0x200010b) && WorkModule(0x6, 0x11000001) != 0x2 && WorkModuleF(0, 0x100000e) <= 0 && WorkModule(0x6, 0x10000043) <= WorkModule(0x6, 0x12000111))
    {
        func_16(0x49, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000007) == 0x1 && global18 == 0x2 && GroundModule(0x2722, 0x4) == 0x1 && KineticModuleF(0x4, 0x4) > WorkModuleF(0, 0x200010b) && WorkModule(0x6, 0x11000001) != 0x1 && WorkModuleF(0, 0x100000e) <= 0 && WorkModule(0x6, 0x10000043) <= WorkModule(0x6, 0x12000111))
    {
        func_16(0x49, 0);
        return 0x1;
    }
    return 0;
}

int func_807()
{
    if (WorkModule(0x15, 0x1e000008) == 0x1 && global18 == 0x2 && GroundModule(0x2722, 0x1) == 0x1 && KineticModuleF(0x5, 0x4) > WorkModuleF(0, 0x200010b) && WorkModule(0x6, 0x11000001) != 0x3 && WorkModule(0x6, 0x10000043) <= WorkModule(0x6, 0x12000111))
    {
        func_16(0x4a, 0);
        return 0x1;
    }
    return 0;
}

int func_808()
{
    if (WorkModule(0x15, 0x1e000009) == 0x1 && global18 == 0 && KineticModuleF(0x1, 0x2) <= -WorkModuleF(0, 0x2000113) && WorkModule(0x6, 0x11000001) != 0x4 && WorkModule(0x6, 0x10000043) <= WorkModule(0x6, 0x12000111))
    {
        func_16(0x4b, 0);
        return 0x1;
    }
    return 0;
}

int func_809()
{
    float var0;
    float var1;
    func_790();
    if (func_95() == 0)
    {
        if (WorkModule(0x10, 0x2100001a))
        {
            if (func_84() >= WorkModuleF(0, 0x2000082))
            {
                func_16(0x65, 0x1);
                return 0x1;
            }
            else
            {
                func_16(0x64, 0x1);
                return 0x1;
            }
        }
        if (WorkModule(0x10, 0x21000012) == 0)
        {
            var0 = func_93();
            var1 = (float)WorkModule(0x6, 0x11000004);
            if (var0 < -1.0f || var1 >= (float)WorkModule(0x6, 0x1200011d))
            {
                if (func_812())
                {
                    return 0x1;
                }
                WorkModule(0x2710, 0x21000012);
            }
        }
        else if (func_812())
        {
            return 0x1;
        }
        if (WorkModule(0x10, 0x2000000b) == 0 && WorkModule(0x10, 0x20000032) == 0)
        {
            if (WorkModule(0x6, 0x11000006) <= 0 && KineticModuleF(0x3, 0x4) <= WorkModuleF(0, 0x20000ff))
            {
                WorkModule(0x19, 0x1f00000b);
                WorkModule(0x19, 0x1f00000e);
                func_105();
                func_104();
            }
            if (WorkModule(0x6, 0x11000007) <= 0 && KineticModuleF(0x3, 0x4) <= WorkModuleF(0, 0x2000101))
            {
                WorkModule(0x19, 0x1f00000c);
                WorkModule(0x19, 0x1f00000d);
            }
        }
    }
    return 0;
}

int func_810()
{
    if (WorkModule(0x10, 0x2000005a))
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000014) == 0x1 && global18 == 0 && func_801() == 0x1 && func_84() >= WorkModuleF(0, 0x2000082) && func_95() == 0)
    {
        func_16(0x65, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000013) == 0x1 && global18 == 0 && func_801() == 0x1 && func_95() == 0)
    {
        func_16(0x64, 0x1);
        return 0x1;
    }
    return 0;
}

int func_811()
{
    if (WorkModule(0x10, 0x2000005a))
    {
        return 0;
    }
    if (WorkModule(0x10, 0x2100001a))
    {
        return 0;
    }
    if (WorkModule(0x10, 0x21000019) == 0)
    {
        return 0;
    }
    if (WorkModule(0x10, 0x2100000f) == 0)
    {
        return 0;
    }
    if (WorkModule(0x10, 0x2100001b) == 0x1)
    {
        return 0;
    }
    if (WorkModule(0x15, 0x1e000014) == 0x1 && func_801() == 0x1 && func_84() >= WorkModuleF(0, 0x2000082))
    {
        WorkModule(0x2710, 0x2100001a);
        KineticModule(0x7, 0x4);
        GroundModule(0x2710, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000013) == 0x1 && func_801() == 0x1)
    {
        WorkModule(0x2710, 0x2100001a);
        KineticModule(0x7, 0x4);
        GroundModule(0x2710, 0x1);
        return 0x1;
    }
    return 0;
}

int func_812()
{
    if (func_810() == 0x1)
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00000d) == 0x1)
    {
        if (!func_95())
        {
            if (func_808() == 0x1)
            {
                return 0x1;
            }
            if (global18 == 0)
            {
                func_16(0x4d, 0);
                return 0x1;
            }
        }
    }
    return 0;
}

void func_813()
{
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e000006);
    WorkModule(0x16, 0x1e000007);
    WorkModule(0x16, 0x1e000008);
    WorkModule(0x16, 0x1e000009);
    WorkModule(0x16, 0x1e000017);
    WorkModule(0x16, 0x1e000016);
    WorkModule(0x16, 0x1e000015);
    WorkModule(0x16, 0x1e000018);
    WorkModule(0x16, 0x1e000014);
    WorkModule(0x16, 0x1e000013);
    func_800();
    func_796();
    func_78(func_814);
}

void func_814()
{
    if (WorkModule(0x15, 0x1e000005))
    {
        if (WorkModule(0x10, 0x2100000e))
        {
            func_16(0x4c, 0);
            return;
        }
    }
    if (func_808() == 0x1)
    {
        return;
    }
    if (global18 == 0 && WorkModule(0x10, 0x2100001a) == 0)
    {
        func_16(0x4d, 0);
        return;
    }
    if (func_805())
    {
        return;
    }
    if (func_806() == 0x1)
    {
        return;
    }
    if (func_807() == 0x1)
    {
        return;
    }
}

void func_815()
{
    WorkModule(0x16, 0x1e00000d);
    if (0x47 == global5 || 0x48 == global5 || 0x49 == global5 || 0x4a == global5 || 0x4b == global5 || 0x13a == global5)
    {
        if (MotionModule(0x7) != 0x2e)
        {
            WorkModule(0, WorkModuleF(0, 0x2000120) + 0, 0x1000006);
        }
    }
    if (MotionModule(0x28) == 0x1)
    {
        WorkModule(0x2710, 0x2100000d);
    }
    else
    {
        WorkModule(0x2711, 0x2100000d);
    }
    if (0xc8 == global5 || 0x48 == global5)
    {
        MotionModule(0x27, 0x1);
    }
    if (WorkModule(0x10, 0x20000054))
    {
        WorkModule(0x16, 0x1e000013);
        WorkModule(0x16, 0x1e000014);
    }
    if (MotionModule(0x7) != 0x2e)
    {
        func_22(0x2e, 0, 1.0f);
    }
    if (!WorkModule(0x10, 0x2000001b))
    {
        if (!StopModule(0x1))
        {
            func_817();
        }
        global16 = func_817;
    }
    func_78(func_816);
}

void func_816()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_896())
    {
        return;
    }
    if (WorkModule(0x10, 0x20000054))
    {
        if (WorkModule(0x15, 0x1e000014) == 0x1 && global18 == 0 && (ControlModule(0x2722, 0x3) < 0x4 && ControlModule(0x2723, 0x3) >= WorkModule(0x6, 0x12000080) || BattleObject(0x86, 0)) && func_84() >= WorkModuleF(0, 0x2000082) && func_95() == 0)
        {
            func_16(0x65, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000013) == 0x1 && global18 == 0 && (ControlModule(0x2722, 0x3) < 0x4 && ControlModule(0x2723, 0x3) >= WorkModule(0x6, 0x12000080) || BattleObject(0x86, 0)) && func_95() == 0)
        {
            func_16(0x64, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e00000d))
    {
        if (global18 == 0)
        {
            if (BattleObject(0x86, 0))
            {
                if (WorkModule(0x15, 0x1e00003d))
                {
                    func_16(0x22, 0);
                    return;
                }
            }
            func_16(0x4d, 0);
            return;
        }
    }
    if (!WorkModule(0x10, 0x2000001b))
    {
        if (func_84() >= WorkModuleF(0, 0x2000127))
        {
            if (global31 & 0x40)
            {
                if (WorkModule(0x6, 0x11000002) <= 0)
                {
                    if (!WorkModule(0x10, 0x2000000b) && !WorkModule(0x10, 0x20000032) == 0)
                    {
                        func_16(0xe, 0x1);
                        return;
                    }
                }
            }
        }
    }
    func_897();
}

void func_817()
{
    float var0;
    if (0 < WorkModuleF(0, 0x1000006))
    {
        WorkModule(0x2, -1.0f, 0x1000006);
    }
    else
    {
        WorkModule(0, 0 + 0, 0x1000006);
    }
    var0 = WorkModuleF(0, 0x2000120);
    if (9.999999747378752e-06f < var0)
    {
        MotionModule(0x4, (var0 - WorkModuleF(0, 0x1000006)) / var0);
    }
    else
    {
        MotionModule(0x4, 1.0f);
    }
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
    }
    else
    {
        func_105();
        func_104();
    }
}

void func_818()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2711, 0x21000018);
    }
    else if (global6 == 0xb1)
    {
        func_820();
    }
}

void func_819()
{
    if (global6 == 0xb1)
    {
        func_820();
    }
}

void func_820()
{
    int var0;
    EffectModule(0x2723, 0x1000094, 0x1, 0x1);
    var0 = WorkModule(0x6, 0x10000065);
    EffectModule(0x2723, 0x1000095 + var0, 0x1, 0x1);
}

void func_821()
{
    WorkModule(0x2711, 0x20000054);
    if (WorkModule(0x10, 0x2100000d) == 0x1)
    {
        MotionModule(0x27, 0x1);
    }
    else
    {
        MotionModule(0x27, 0);
    }
    if (WorkModule(0x10, 0x20000072))
    {
        MotionModule(0x36, 0);
        WorkModule(0x2711, 0x20000072);
    }
}

int func_822()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0x2000, 0x2c, 0x40, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x1, 0, 0);
    return 0;
}

void func_823()
{
    AreaModule(0x2710, 0);
    SoundModule(0x2710, 0xc3);
    func_826();
    BattleObject(0x66, 0x1);
    if (!StopModule(0x1))
    {
        func_825();
    }
    global16 = func_825;
    func_78(func_824);
}

void func_824()
{
    int var0;
    var0 = WorkModule(0x10, 0x2100000f);
    if (StatusModule(0x6) == 0 && !var0 && global18 == 0x2 || var0 && global18 == 0 && WorkModule(0x6, 0x11000002) >= WorkModule(0x6, 0x11000004))
    {
        func_826();
    }
    if (func_96() || WorkModule(0x10, 0x2000006f))
    {
        func_16(0xc6, 0x1);
        return;
    }
}

void func_825()
{
    WorkModule(0x9, 0x11000002);
}

void func_826()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x1);
        WorkModule(0x2711, 0x2100000f);
    }
    else
    {
        KineticModule(0, 0x44);
        GroundModule(0x2710, 0x5);
        WorkModule(0x2710, 0x2100000f);
    }
}

void func_827()
{
    BattleObject(0x66, 0);
}

int func_828()
{
    if (func_470() != 0)
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x45, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_829()
{
    func_40();
    func_564();
    func_22(0x19, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_831();
    }
    global16 = func_831;
    func_78(func_830);
}

void func_830()
{
    if (func_56())
    {
        return;
    }
    if (func_41())
    {
        return;
    }
    if (func_565())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x6, 0x11000002) >= WorkModule(0x6, 0x12000188))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_831()
{
    WorkModule(0x9, 0x11000002);
    func_550();
}

void func_832()
{
    
}

int func_833()
{
    if (func_42())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0x1a, 0x1, 0, 0x1, 0, 0, 0, 0);
    KineticModule(0x7, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_834()
{
    func_22(0xf2, 0, 1.0f);
    func_78(func_835);
}

void func_835()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_96() == 0x1 && global18 == 0 || WorkModule(0x10, 0x2000006f))
    {
        func_16(0x5e, 0);
        return;
    }
}

void func_836()
{
    int var0;
    var0 = WorkModule(0x6, 0x1200016d);
    WorkModule(0x7, var0, 0x10000080);
}

int func_837()
{
    StatusModule(0x5, 0, 0x32, 0x1, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_838()
{
    GroundModule(0x2715);
    func_94();
    KineticModule(0, 0x4c);
    func_78(func_839);
}

void func_839()
{
    if (global18 == 0)
    {
        func_16(0x4d, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_840()
{
    func_1769();
    if (global6 == 0x4d)
    {
        WorkModule(0x2710, 0x20000066);
    }
    else
    {
        WorkModule(0x2711, 0x20000066);
    }
}

int func_841()
{
    if (func_42())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_842()
{
    func_22(0xf6, 0, 1.0f);
    func_78(func_843);
}

void func_843()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x10, 0x2000006f))
        {
            func_16(0x62, 0);
            return;
        }
        if (global18 == 0)
        {
            func_16(0x60, 0);
            return;
        }
    }
}

void func_844()
{
    func_845();
}

void func_845()
{
    if (global6 == 0x60)
    {
        
    }
    else
    {
        EffectModule(0x20, 0x1e);
    }
}

int func_846()
{
    if (func_42())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x80);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_847()
{
    func_22(0xf7, 0, 1.0f);
    BattleObject(0x65, 0x1);
    func_78(func_848);
}

void func_848()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (func_96() == 0x1 && global18 == 0 || WorkModule(0x10, 0x2000006f))
    {
        func_16(0x62, 0);
        return;
    }
}

void func_849()
{
    BattleObject(0x65, 0);
    func_845();
}

int func_850()
{
    StatusModule(0x5, 0x2, 0x5b, 0x5, 0, 0x1, 0, 0, 0, 0x100);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_851()
{
    func_22(0x2e, 0, 1.0f);
    if (!WorkModule(0x10, 0x2000001b))
    {
        if (!StopModule(0x1))
        {
            func_817();
        }
        global16 = func_817;
    }
    func_78(func_852);
}

void func_852()
{
    if (global18 == 0)
    {
        func_16(0x60, 0);
        return;
    }
    if (func_96() == 0x1 || WorkModule(0x10, 0x2000006f))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_853()
{
    if (global6 != 0x60)
    {
        EffectModule(0x20, 0x1e);
    }
}

int func_854()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_855()
{
    func_22(0xf8, 0, 1.0f);
    func_78(func_856);
}

void func_856()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
    }
}

void func_857()
{
    func_845();
}

void func_858()
{
    int var0;
    float var1;
    int var2;
    int var3;
    int var4;
    int var5;
    if (global5 == 0x61)
    {
        return;
    }
    var0 = StatusModule(0);
    func_75();
    func_76();
    WorkModule(0x7, 0, 0x11000004);
    WorkModule(0x7, 0, 0x11000001);
    WorkModule(0x7, 0, 0x11000003);
    WorkModule(0x2711, 0x2100000e);
    if (DamageModule(0x1))
    {
        WorkModule(0x2710, 0x2100000f);
    }
    if (global19 == 0)
    {
        WorkModule(0x2710, 0x21000019);
    }
    else
    {
        WorkModule(0x2711, 0x21000019);
    }
    if (global5 == 0x4d || global5 == 0x4e || global5 == 0x4f || global5 == 0x50 || global5 == 0x51 || global5 == 0x52 || global5 == 0x57)
    {
        WorkModule(0x2710, 0x2100001b);
    }
    else
    {
        WorkModule(0x2711, 0x2100001b);
    }
    if (WorkModule(0x10, 0x2000005a))
    {
        func_2199(0x1);
    }
    if (var0 == 0x5d)
    {
        var1 = WorkModuleF(0, 0x2000086);
        if (StatusModule(0xa, 0x3) == 0x59)
        {
            var1 *= WorkModuleF(0, 0x30000f8);
        }
        var1 -= DamageModuleF(0);
        var1 *= WorkModuleF(0, 0x30000fe);
        ControlModule(0x6, var1, WorkModuleF(0, 0x2000088), WorkModuleF(0, 0x2000089));
        ControlModule(0x2718, 0x1a, 0);
        EffectModule(0x1f, 0x1d, 0);
    }
    else if (var0 == 0x60 || var0 == 0x61)
    {
        var1 = WorkModuleF(0, 0x2000157) + WorkModuleF(0, 0x2000159) * sys_8(0) + WorkModuleF(0, 0x2000158) * ((float)0x3 - DamageModuleF(0xb)) + WorkModuleF(0, 0x200015a) * DamageModuleF(0x8) + WorkModuleF(0, 0x200015b) * DamageModuleF(0);
        var1 *= sys_8(0x1);
        if (DamageModule(0x7) == 0xa)
        {
            var1 *= WorkModuleF(0, 0x200015e);
        }
        var1 *= WorkModuleF(0, 0x30000fe);
        ControlModule(0x6, var1, WorkModuleF(0, 0x200015c), WorkModuleF(0, 0x200015d), 0x1);
        EffectModule(0x1f, 0x1e, 0);
    }
    else if (var0 == 0x63)
    {
        if (DamageModule(0x7) == 0x1f)
        {
            var2 = 0x2000166;
        }
        else
        {
            var2 = 0x200015f;
        }
        var1 = WorkModuleF(0, var2) + WorkModuleF(0, var2 + 0x2000161 - 0x200015f) * sys_8(0) + WorkModuleF(0, var2 + 0x2000160 - 0x200015f) * (3.0f - DamageModuleF(0xb)) + WorkModuleF(0, var2 + 0x2000162 - 0x200015f) * DamageModuleF(0x8) + WorkModuleF(0, var2 + 0x2000163 - 0x200015f) * DamageModuleF(0);
        var1 *= WorkModuleF(0, 0x30000fe);
        ControlModule(0x6, var1, WorkModuleF(0, var2 + 0x2000164 - 0x200015f), WorkModuleF(0, var2 + 0x2000165 - 0x200015f), 0x3);
        ControlModule(0x2714, 0xd, 0);
    }
    else if (var0 == 0x13a || var0 == 0x13d)
    {
        WorkModule(0x2710, 0x21000010);
        var1 = (float)DamageModule(0x8);
        var1 *= WorkModuleF(0, 0x30000fe);
        var3 = (int)var1;
        WorkModule(0x7, var3, 0x11000003);
        WorkModule(0, 0 + 0, 0x1000007);
        printf("N");
        func_22(0xd0, 0, 0);
        if (KineticModule(0x4, 0x1))
        {
            WorkModule(0x2710, 0x21000011);
        }
        else
        {
            WorkModule(0x2711, 0x21000011);
        }
        KineticModule(0xc, 0x1);
        KineticModule(0xc, 0x4);
        StatusModule(0x2712, 0x1);
    }
    else
    {
        var4 = DamageModule(0x7);
        if (var4 != 0x3 && var4 != 0x14)
        {
            func_870(0);
        }
        else
        {
            WorkModule(0x2710, 0x21000010);
            var1 = (float)DamageModule(0x8);
            if (var4 == 0x14)
            {
                var1 *= WorkModuleF(0, 0x30000fe);
            }
            var3 = (int)var1;
            WorkModule(0x7, var3, 0x11000003);
            if (global5 == 0x4c)
            {
                MotionModule(0x4, 0);
            }
            else if (WorkModule(0x10, 0x2100001b) == 0x1)
            {
                if (FighterUtil(0) == 0x1)
                {
                    var5 = 0xd8;
                }
                else
                {
                    var5 = 0xe2;
                }
                func_22(var5, 0, 0);
            }
            else
            {
                WorkModule(0, 0 + 0, 0x1000007);
                func_22(0xd4, 0, 1.0f);
            }
            if (KineticModule(0x4, 0x1))
            {
                WorkModule(0x2710, 0x21000011);
            }
            else
            {
                WorkModule(0x2711, 0x21000011);
            }
            KineticModule(0xc, 0x1);
            KineticModule(0xc, 0x4);
            StatusModule(0x2712, 0x1);
        }
    }
}

void func_859()
{
    int var0;
    float var1;
    int var2;
    if (WorkModule(0x10, 0x21000010))
    {
        var0 = WorkModule(0x6, 0x11000003);
        if (var0 > 0)
        {
            var0--;
            WorkModule(0x7, var0, 0x11000003);
        }
        if (var0 <= 0)
        {
            WorkModule(0x2711, 0x21000010);
            KineticModule(0xb, 0x4);
            if (WorkModule(0x10, 0x21000011))
            {
                KineticModule(0xb, 0x1);
            }
            if (DamageModule(0x2) == 0)
            {
                BattleObject(0x5a);
            }
            StatusModule(0x2712, 0);
            var1 = WorkModuleF(0, 0x1000007);
            if (var1 != 0)
            {
                PostureModule(0, var1);
                PostureModule(0x2);
            }
            func_870(0x1);
            if (WorkModule(0x10, 0x20000060) == 0x1)
            {
                WorkModule(0x2711, 0x20000060);
                var2 = WorkModule(0x6, 0x10000073);
                EffectModule(0x6, var2);
            }
            WorkModule(0x2711, 0x2000003c);
        }
        else if (DamageModule(0x2) == 0 && WorkModule(0x10, 0x2000003c) == 0)
        {
            BattleObject(0x5b);
        }
    }
    else
    {
        func_871();
    }
}

void func_860()
{
    if (StopModule(0) && DamageModule(0x2) == 0 && WorkModule(0x10, 0x2000003c) == 0)
    {
        BattleObject(0x5b);
    }
}

void func_861()
{
    int var0;
    var0 = global4;
    WorkModule(0x2711, 0x2000003c);
    if (global18 != 0x2)
    {
        WorkModule(0x2711, 0x20000011);
    }
    if (WorkModule(0x10, 0x2100000f) && WorkModule(0x6, 0x1000003f) <= 0)
    {
        if (var0 == 0x154 || var0 == 0xc || var0 == 0xd)
        {
            KineticModule(0x7, 0x4);
            WorkModule(0x7, 0, 0x1000003e);
        }
    }
}

int func_862(int arg0, int arg1)
{
    int var2;
    var2 = WorkModule(0x6, 0x10000064);
    if (var2 != 0xffffffff)
    {
        return var2;
    }
    if (arg0 == 0)
    {
        if (arg1 == 0)
        {
            return 0xc9;
        }
        else if (arg1 == 0x1)
        {
            return 0xc6;
        }
        else if (arg1 == 0x2)
        {
            return 0xc3;
        }
    }
    else if (arg0 == 0x1)
    {
        if (arg1 == 0)
        {
            return 0xca;
        }
        else if (arg1 == 0x1)
        {
            return 0xc7;
        }
        else if (arg1 == 0x2)
        {
            return 0xc4;
        }
    }
    else if (arg0 == 0x2)
    {
        if (arg1 == 0)
        {
            return 0xcb;
        }
        else if (arg1 == 0x1)
        {
            return 0xc8;
        }
        else if (arg1 == 0x2)
        {
            return 0xc5;
        }
    }
    return 0xc6;
}

int func_863()
{
    int var0;
    int var1;
    int var2;
    var0 = DamageModule(0x3);
    var1 = DamageModule(0);
    if (var1 >= 0x3)
    {
        var1 = 0x2;
    }
    var2 = func_862(var1, var0);
    if (var2 == MotionModule(0x7))
    {
        var0 += randi(0, 0x2) + 0x1;
        if (var0 >= 0x3)
        {
            var0 -= 0x3;
        }
        return func_862(var1, var0);
    }
    return var2;
}

int func_864()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x10000064);
    if (var0 != 0xffffffff)
    {
        return var0;
    }
    if (DamageModule(0xd) == 0x1)
    {
        return 0xfe;
    }
    var1 = DamageModule(0);
    if (var1 == 0)
    {
        return 0xcc;
    }
    else if (var1 == 0x1)
    {
        return 0xcd;
    }
    else if (var1 == 0x2)
    {
        return 0xce;
    }
    return 0xcc;
}

void func_865()
{
    int var0;
    float var1;
    float var2;
    int var3;
    int var4;
    float var5;
    var0 = (int)DamageModuleF(0x1);
    var1 = DamageModuleF(0x2);
    var2 = DamageModuleF(0x3);
    var3 = StatusModule(0);
    if (WorkModule(0x10, 0x2100000f))
    {
        var4 = WorkModule(0x6, 0x13000049);
        WorkModule(0x7, var4, 0x1000003f);
    }
    if (var0 > 0)
    {
        WorkModule(0x2711, 0x2100000e);
        WorkModule(0x7, var0, 0x1000003e);
        if (global18 == 0x2)
        {
            WorkModule(0x2710, 0x2000005c);
        }
        else
        {
            WorkModule(0x2711, 0x2000005c);
        }
    }
    else
    {
        WorkModule(0x2710, 0x2100000e);
        WorkModule(0x7, 0, 0x1000003e);
    }
    var4 = WorkModule(0x6, 0x12000073);
    WorkModule(0x7, var4, 0x10000003);
    var5 = WorkModuleF(0, 0x2000093);
    if (var1 * var1 + var2 * var2 > var5 * var5)
    {
        WorkModule(0x2710, 0x2000001f);
        var4 = WorkModule(0x6, 0x12000094);
        WorkModule(0x7, var4, 0x10000021);
    }
    var4 = WorkModule(0x6, 0x120000fe);
    WorkModule(0x7, var4, 0x11000006);
    var4 = WorkModule(0x6, 0x12000100);
    WorkModule(0x7, var4, 0x11000007);
}

void func_866(int arg0)
{
    float var1;
    float var2;
    var1 = (float)WorkModule(0x6, 0x1000003e);
    if (var1 > 0)
    {
        var2 = (float)MotionModule(0, arg0) / var1 * WorkModuleF(0, 0x20000fa);
        if (WorkModule(0x10, 0x20000076))
        {
            WorkModule(0, var2 + 0, 0x100000d);
            var2 = WorkModuleF(0, 0x20001ec);
        }
        MotionModule(0x4, var2);
    }
}

void func_867(int arg0)
{
    int var1;
    float var2;
    var1 = func_863();
    if (global5 == 0x4c && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
    }
    else
    {
        WorkModule(0, 0 + 0, 0x1000007);
        var2 = (float)WorkModule(0x6, 0x120000f9);
        func_29(var1, 0, 1.0f, var2);
    }
    func_872();
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000d);
    }
    func_866(var1);
}

void func_868()
{
    float var0;
    int var1;
    if (!WorkModule(0x10, 0x2100000e))
    {
        if (WorkModule(0x6, 0x1000003e) <= 0)
        {
            WorkModule(0x2710, 0x2100000e);
        }
    }
    if (WorkModule(0x10, 0x20000076) && !LinkModule(0x2, 0x7) && global9 > 1.0f)
    {
        WorkModule(0x2711, 0x20000076);
        var0 = WorkModuleF(0, 0x100000d);
        var1 = WorkModule(0x6, 0x1100000f);
        if (var1 != 0xffffffff)
        {
            func_22(var1, 0, var0);
            printf("sub_ftStatusUniqProcessDamage_execNormalDamageCommon motion kind: %d rate: %f", var1, var0);
        }
        else
        {
            MotionModule(0x4, var0);
            printf("sub_ftStatusUniqProcessDamage_execNormalDamageCommon motion rate: %f", var0);
        }
    }
    WorkModule(0x9, 0x11000004);
    WorkModule(0xf, 0x11000006);
    WorkModule(0xf, 0x11000007);
    if (WorkModule(0x10, 0x2000005a))
    {
        if (KineticModuleF(0x2, 0xffffffff) <= WorkModuleF(0, 0x1f))
        {
            func_2200(0x1);
        }
    }
}

void func_869()
{
    func_873();
}

void func_870(int arg0)
{
    int var1;
    var1 = global4;
    if (var1 == 0x127)
    {
        var1 = 0x47;
    }
    else if (var1 == 0x13a)
    {
        var1 = 0x47;
    }
    else if (var1 == 0x13d)
    {
        var1 = 0x46;
    }
    if (var1 == 0x48)
    {
        func_890(arg0);
    }
    else if (var1 == 0x47)
    {
        func_883(arg0);
    }
    else if (var1 == 0x46)
    {
        func_882(arg0);
    }
    else
    {
        func_867(arg0);
    }
}

void func_871()
{
    int var0;
    var0 = global4;
    if (var0 == 0x127)
    {
        var0 = 0x47;
    }
    else if (var0 == 0x13a)
    {
        var0 = 0x47;
    }
    if (var0 == 0x48)
    {
        func_891();
    }
    else if (var0 == 0x47)
    {
        func_887();
    }
    else
    {
        func_869();
    }
}

void func_872()
{
    int var0;
    var0 = global4;
    if (var0 == 0x127)
    {
        var0 = 0x47;
    }
    else if (var0 == 0x13a)
    {
        var0 = 0x47;
    }
    if (var0 == 0x48)
    {
        func_881();
    }
    else if (var0 == 0x47)
    {
        func_881();
    }
    else
    {
        func_865();
    }
}

void func_873()
{
    int var0;
    var0 = global4;
    if (var0 == 0x127)
    {
        var0 = 0x47;
    }
    else if (var0 == 0x13a)
    {
        var0 = 0x47;
    }
    if (var0 == 0x48)
    {
        func_884();
    }
    else if (var0 == 0x47)
    {
        func_884();
    }
    else
    {
        func_868();
    }
}

int func_874(int arg0)
{
    int var1;
    if (global4 == 0x127)
    {
        return 0x2e;
    }
    var1 = WorkModule(0x6, 0x10000064);
    if (var1 != 0xffffffff)
    {
        return var1;
    }
    if (arg0 == 0)
    {
        return 0xd1;
    }
    else if (arg0 == 0x1)
    {
        return 0xd0;
    }
    else if (arg0 == 0x2)
    {
        return 0xcf;
    }
    return 0xd0;
}

void func_875()
{
    float var0;
    int var1;
    int var2;
    var0 = DamageModuleF(0x9);
    if (var0 > BattleObjectParamFloat(0, 0x200001f) && var0 < BattleObjectParamFloat(0, 0x2000020))
    {
        return 0xd2;
    }
    else if (DamageModule(0xd) == 0x1)
    {
        return 0xfe;
    }
    else
    {
        var1 = DamageModule(0x3);
        var2 = func_874(var1);
        if (var2 == MotionModule(0x7))
        {
            var1 += randi(0, 0x2) + 0x1;
            if (var1 >= 0x3)
            {
                var1 -= 0x3;
            }
            var2 = func_874(var1);
        }
        return var2;
    }
}

int func_876(float arg0, int arg1, int arg2)
{
    int var3;
    int var4;
    float var5;
    var3 = 0;
    if (arg0 >= WorkModuleF(0, arg1) && StopModule(0x1) == 0 && SlowModule(0x2) == 0)
    {
        var3 = 0x1;
        if (arg2 != 0x11000010)
        {
            var4 = WorkModule(0x6, arg2);
            var5 = WorkModuleF(0, 0x100000a);
            if (var4 < WorkModule(0x6, 0x12000108) || var5 < WorkModuleF(0, 0x2000109))
            {
                var3 = 0;
            }
            WorkModule(0x9, arg2);
        }
    }
    else if (arg2 != 0x11000010)
    {
        WorkModule(0x7, 0, arg2);
    }
    return var3;
}

int func_877(int arg0, int arg1, int arg2, int arg3, int arg4)
{
    int var5;
    int var6;
    float var7;
    float var8;
    var5 = WorkModule(0x6, arg1);
    if (arg0 == 0)
    {
        if (var5 != 0)
        {
            EffectModule(0x6, var5, 0x12);
            WorkModule(0x7, 0, arg1);
        }
    }
    else
    {
        if (var5 != 0 && arg4 == 0x1)
        {
            EffectModule(0x6, var5, 0);
            var5 = 0;
        }
        if (var5 == 0)
        {
            if (global4 == 0x48)
            {
                var6 = WorkModule(0x6, 0x1300006d);
                var7 = WorkModuleF(0, 0x300006e);
                var8 = WorkModuleF(0, 0x300006f);
            }
            else
            {
                var6 = WorkModule(0x6, 0x1300006a);
                var7 = WorkModuleF(0, 0x300006b);
                var8 = WorkModuleF(0, 0x300006c);
            }
            var5 = EffectModule(0xb, arg2, var6, var7, var8, 0, 0, 0, 0, 1.0f, 0x1, 0, 0, arg3);
            WorkModule(0x7, var5, arg1);
        }
        return var5;
    }
    return 0;
}

void func_878()
{
    float var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    int var6;
    float var7;
    float var8;
    float var9;
    if (WorkModule(0x10, 0x21000016) == 0)
    {
        var0 = KineticModuleF(0x3, 0x4);
        var1 = WorkModule(0x6, 0x10000065);
        var2 = 0;
        if (var1 != WorkModule(0x6, 0x1100000b))
        {
            var2 = 0x1;
        }
        var3 = func_876(var0, 0x2000106, 0x11000010);
        func_877(var3, 0x11000002, 0x100000b, 0xffffffff, 0);
        var4 = func_876(var0, 0x2000107, 0x1100000a);
        var5 = func_877(var4, 0x11000008, 0x1000094, var1, var2);
        var6 = func_877(var4, 0x11000009, 0x1000095 + var1, 0xffffffff, var2);
        if (var5 != 0 || var6 != 0)
        {
            var7 = KineticModuleF(0, 0xffffffff);
            var8 = KineticModuleF(0x1, 0xffffffff);
            var9 = MathF(0x1, var8, var7) * (float)0xb4 / M_PI;
            if (var5 != 0)
            {
                EffectModule(0x18, var5, 0, 90.0f, var9);
            }
            if (var6 != 0)
            {
                EffectModule(0x18, var6, 0, 90.0f, var9);
            }
            WorkModule(0x7, var1, 0x1100000b);
        }
        else
        {
            WorkModule(0x7, 0xffffffff, 0x1100000b);
        }
    }
}

void func_879()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 != 0)
    {
        EffectModule(0x32, var0, 0);
    }
    var0 = WorkModule(0x6, 0x11000008);
    if (var0 != 0)
    {
        EffectModule(0x32, var0, 0x12);
    }
    var0 = WorkModule(0x6, 0x11000009);
    if (var0 != 0)
    {
        EffectModule(0x32, var0, 0x12);
    }
}

void func_880()
{
    CameraModule(0x4);
}

void func_881()
{
    func_865();
    GroundModule(0x2712, 0x1);
}

void func_882(int arg0)
{
    int var1;
    int var2;
    float var3;
    var1 = func_864();
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000f);
    }
    if (global5 == 0x4c && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
    }
    else if (WorkModule(0x10, 0x2100001b) == 0x1 && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
        if (FighterUtil(0) == 0x1)
        {
            var1 = 0xd8;
        }
        else
        {
            var1 = 0xe2;
        }
        var2 = 0;
        if (WorkModule(0x10, 0x20000076))
        {
            if (global1 == 0x8)
            {
                var2 = 0x1;
            }
        }
        if (var2 == 0x1)
        {
            func_22(var1, 1.0f, 1.0f);
        }
        else
        {
            func_22(var1, 0, 1.0f);
        }
    }
    else
    {
        WorkModule(0, 0 + 0, 0x1000007);
        var3 = (float)WorkModule(0x6, 0x120000f9);
        if (WorkModule(0x10, 0x20000076) && global19 == 0)
        {
            WorkModule(0x7, var1, 0x1100000f);
            var1 = 0xc4;
            WorkModule(0x2710, 0x20000077);
        }
        func_29(var1, 0, 1.0f, var3);
    }
    func_872();
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000d);
    }
    func_866(var1);
}

void func_883(int arg0)
{
    int var1;
    int var2;
    float var3;
    var1 = func_875();
    func_872();
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000f);
    }
    if (global5 == 0x4c && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
        if (WorkModule(0x10, 0x20000076) && global19 == 0)
        {
            WorkModule(0x2710, 0x20000077);
        }
        WorkModule(0, 1.0f + 0, 0x100000d);
    }
    else if (WorkModule(0x10, 0x2100001b) == 0x1 && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
        if (FighterUtil(0) == 0x1)
        {
            var1 = 0xd8;
        }
        else
        {
            var1 = 0xe2;
        }
        var2 = 0;
        if (WorkModule(0x10, 0x20000076))
        {
            if (global1 == 0x8)
            {
                var2 = 0x1;
            }
        }
        if (var2 == 0x1)
        {
            func_22(var1, 1.0f, 1.0f);
        }
        else
        {
            func_22(var1, 0, 1.0f);
        }
        WorkModule(0, 1.0f + 0, 0x100000d);
    }
    else
    {
        WorkModule(0, 0 + 0, 0x1000007);
        var3 = (float)WorkModule(0x6, 0x120000f9);
        if (WorkModule(0x10, 0x20000076) && global19 == 0)
        {
            WorkModule(0x7, var1, 0x1100000f);
            var1 = 0xc4;
            WorkModule(0x2710, 0x20000077);
        }
        func_29(var1, 0, 1.0f, var3);
        func_866(var1);
    }
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000d);
        if (global19 == 0)
        {
            WorkModule(0x2710, 0x20000077);
        }
        MotionModule(0x4, WorkModuleF(0, 0x20001ec));
    }
    func_880();
}

void func_884()
{
    func_868();
    func_878();
    FighterUtil(0x1);
    if (WorkModule(0x10, 0x21000013) == 0)
    {
        WorkModule(0x2710, 0x21000013);
        if (global18 == 0x2 && 0x1)
        {
            func_885();
        }
    }
    func_886();
    if (StopModule(0x1) == 0 && SlowModule(0x2) == 0)
    {
        if (func_888() != 0)
        {
            return 0x1;
        }
    }
}

void func_885()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    float var12;
    float var13;
    float var14;
    float var15;
    float var16;
    var0 = global48;
    var1 = global32;
    if (var0 != 0 || var1 != 0)
    {
        if (KineticModule(0x4, 0x4) == 0)
        {
            return;
        }
        var2 = KineticModuleF(0x4, 0x4);
        var3 = KineticModuleF(0x5, 0x4);
        var4 = 0;
        var5 = KineticModuleF(0x3, 0x4);
        if (var5 < 9.999999747378752e-06f)
        {
            return;
        }
        var6 = WorkModuleF(0, 0x200011a);
        if (MathF(0x1, func_13(var3), func_13(var2)) > var6)
        {
            var7 = MathF(0x1, var3, var2);
            var8 = func_13(var3 * var0 + -var2 * var1) / var5;
            var9 = var2 * var1 - var3 * var0;
            if (var9 < 0)
            {
                var8 = -var8;
            }
            var7 += var6 * var8;
            var10 = var7 * (float)0xb4 / M_PI;
            var10 = func_13(var10);
            var11 = 25.0f;
            if (var10 <= 90.0f - var11 || var10 >= 90.0f + var11)
            {
                var12 = 1.0f;
                var13 = WorkModuleF(0, 0x200011b);
                var14 = WorkModuleF(0, 0x200011c);
                if (var1 > 0)
                {
                    var12 = (var13 - 1.0f) * var1 + 1.0f;
                }
                else if (var1 < 0)
                {
                    var12 = 1.0f - (1.0f - var14) * -var1;
                }
                if (var12 < var14)
                {
                    var12 = var14;
                }
                if (var12 > var13)
                {
                    var12 = var13;
                }
                var5 = var5 * var12;
            }
            var15 = var5 * MathF(0x4, var7);
            var16 = var5 * MathF(0x5, var7);
            KineticModule(0xd, var15, var16);
        }
    }
}

void func_886()
{
    BattleObject(0x70);
}

void func_887()
{
    func_873();
}

void func_888()
{
    int var0;
    if (FighterUtil(0x2) == 0x1)
    {
        var0 = WorkModule(0x6, 0x1000003e);
        var0 = (int)((float)var0 * WorkModuleF(0, 0x200011f));
        WorkModule(0x7, var0, 0x1000003e);
    }
}

void func_889()
{
    CameraModule(0x5);
    if (WorkModule(0x10, 0x2000005a))
    {
        func_2200(0x1);
    }
    func_861();
    func_879();
    EffectModule(0x2733, 0, 0);
}

void func_890(int arg0)
{
    int var1;
    int var2;
    float var3;
    var1 = WorkModule(0x6, 0x10000064);
    if (var1 == 0xffffffff)
    {
        var1 = 0xd3;
    }
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000f);
    }
    if (global5 == 0x4c && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
    }
    else if (WorkModule(0x10, 0x2100001b) == 0x1 && arg0 == 0 && StopModule(0) == 0x1)
    {
        WorkModule(0x7, var1, 0x1100000d);
        if (FighterUtil(0) == 0x1)
        {
            var1 = 0xd8;
        }
        else
        {
            var1 = 0xe2;
        }
        var2 = 0;
        if (WorkModule(0x10, 0x20000076))
        {
            if (global1 == 0x8)
            {
                var2 = 0x1;
            }
        }
        if (var2 == 0x1)
        {
            printf("1");
            func_22(var1, 1.0f, 1.0f);
        }
        else
        {
            func_22(var1, 0, 1.0f);
        }
    }
    else if (StopModule(0) == 0x1)
    {
        WorkModule(0, 0 + 0, 0x1000007);
        WorkModule(0x7, var1, 0x1100000d);
        var1 = func_875();
        var3 = (float)WorkModule(0x6, 0x120000f9);
        if (WorkModule(0x10, 0x20000076) && global19 == 0)
        {
            WorkModule(0x7, var1, 0x1100000f);
            var1 = 0xc4;
            WorkModule(0x2710, 0x20000077);
        }
        func_29(var1, 0, 1.0f, var3);
    }
    else
    {
        func_22(var1, 0, 1.0f);
        WorkModule(0x2710, 0x21000017);
        FighterUtil(0x5);
    }
    func_881();
    if (WorkModule(0x10, 0x20000076))
    {
        WorkModule(0x7, 0xffffffff, 0x1100000d);
        WorkModule(0, MotionModuleF(0x9) + 0, 0x100000d);
        MotionModule(0x4, WorkModuleF(0, 0x20001ec));
    }
    func_880();
}

void func_891()
{
    func_884();
    if (WorkModule(0x10, 0x21000017) == 0x1)
    {
        FighterUtil(0x5);
    }
}

void func_892()
{
    func_860();
    if (WorkModule(0x10, 0x21000017) == 0x1)
    {
        FighterUtil(0x5);
    }
}

void func_893()
{
    func_889();
    FighterUtil(0x6, 0);
    EffectModule(0x2733, 0, 0);
}

void func_894()
{
    int var0;
    float var1;
    if (global5 == 0xbc)
    {
        var0 = WorkModule(0x6, 0x12000250);
        WorkModule(0x7, var0, 0x11000002);
        var1 = WorkModuleF(0, 0x2000251);
        KineticModule(0x11, 0x1, -var1);
    }
    if (WorkModule(0x10, 0x2000000b))
    {
        var0 = WorkModule(0x6, 0x12000225);
        WorkModule(0x7, var0, 0x1000001d);
    }
    else if (WorkModule(0x10, 0x20000032))
    {
        func_895(0);
    }
    else
    {
        func_895(0x1);
    }
    ControlModule(0x2718, 0x9, 0);
}

void func_895(int arg0)
{
    if (arg0 == 0x1)
    {
        if (!(WorkModule(0x10, 0x2100000e) || WorkModule(0x10, 0x2000001b)) && WorkModule(0x6, 0x11000002) <= 0)
        {
            WorkModule(0x19, 0x1f00000a);
            WorkModule(0x19, 0x1f00000b);
            WorkModule(0x19, 0x1f00000e);
            WorkModule(0x19, 0x1f000010);
            WorkModule(0x19, 0x1f000011);
            WorkModule(0x19, 0x1f00000d);
            WorkModule(0x2710, 0x2100000e);
        }
    }
    else if (WorkModule(0x10, 0x2100000e))
    {
        WorkModule(0x1a, 0x1f00000a);
        WorkModule(0x1a, 0x1f00000b);
        WorkModule(0x1a, 0x1f00000e);
        WorkModule(0x1a, 0x1f000010);
        WorkModule(0x1a, 0x1f000011);
        WorkModule(0x1a, 0x1f00000d);
        WorkModule(0x2711, 0x2100000e);
    }
}

void func_896()
{
    if (func_58())
    {
        return 0x1;
    }
    if (func_59())
    {
        return 0x1;
    }
    if (func_63())
    {
        return 0x1;
    }
    if (func_66())
    {
        return 0x1;
    }
    if (func_67())
    {
        return 0x1;
    }
    if (func_62())
    {
        return 0x1;
    }
}

void func_897()
{
    if (!global3)
    {
        func_899();
    }
}

void func_898()
{
    FighterUtil(0x1);
}

void func_899()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        if (ControlModule(0x2710, 0) || ControlModule(0x2710, 0x1))
        {
            ControlModule(0x271b);
            func_16(0xd8, 0x1);
            return;
        }
        else
        {
            func_895(0);
        }
    }
    else if (WorkModule(0x10, 0x20000032))
    {
        if (func_1459())
        {
            return;
        }
        func_895(0);
    }
    else
    {
        FighterUtil(0x2);
        func_895(0x1);
    }
}

int func_900()
{
    StatusModule(0x5, 0x2, 0x24, 0x5, 0, 0x1, 0x1404000, 0x12, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4, 0, 0);
    return 0;
}

void func_901()
{
    WorkModule(0x9, 0x10000043);
    WorkModule(0x16, 0x1e00000d);
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e000008);
    WorkModule(0x16, 0x1e000009);
    if (WorkModule(0x10, 0x21000018) == 0)
    {
        WorkModule(0x16, 0x1e000017);
        WorkModule(0x16, 0x1e000016);
        WorkModule(0x16, 0x1e000015);
        WorkModule(0x16, 0x1e000018);
        WorkModule(0x16, 0x1e000014);
        WorkModule(0x16, 0x1e000013);
    }
    else
    {
        WorkModule(0x17, 0x1e000017);
        WorkModule(0x17, 0x1e000016);
        WorkModule(0x17, 0x1e000015);
        WorkModule(0x17, 0x1e000018);
        WorkModule(0x17, 0x1e000014);
        WorkModule(0x17, 0x1e000013);
    }
    func_800();
    func_78(func_902);
}

void func_902()
{
    int var0;
    var0 = WorkModule(0x6, 0x10000064);
    if (var0 == 0xffffffff)
    {
        var0 = 0x2e;
    }
    if (WorkModule(0x15, 0x1e000005) == 0x1 && MotionModule(0x7) != var0 && MotionModule(0x2712) == 0x1)
    {
        func_22(var0, 0, 1.0f);
        if (0x2 != global1 && 0 != global1 && 0x1 != global1 && 0xc != global1 && 0x23 != global1 && 0xe != global1 && 0x13 != global1 && 0x18 != global1 && 0x1b != global1 && 0x1e != global1 && 0x1d != global1 && 0x21 != global1 && 0x22 != global1 && 0x26 != global1 && 0x27 != global1 && 0x28 != global1 && 0x29 != global1 && 0x2a != global1 && 0x2f != global1 && 0x30 != global1 && 0x32 != global1 && 0xf != global1 && 0xd != global1 && 0x10 != global1)
        {
            MotionModule(0x36, 0x1);
            WorkModule(0x2710, 0x20000072);
        }
    }
    if (WorkModule(0x15, 0x1e000005) == 0x1 && MotionModule(0x7) == var0 && WorkModule(0x10, 0x2100000e) == 0x1)
    {
        func_16(0x4c, 0);
        return;
    }
    if (func_805() == 0x1)
    {
        return;
    }
    if (func_807() == 0x1)
    {
        return;
    }
    if (func_808() == 0x1)
    {
        return;
    }
    if (func_806() == 0x1)
    {
        return;
    }
}

void func_903()
{
    func_782();
    WorkModule(0x2711, 0x21000018);
    if (WorkModule(0x10, 0x20000072) && 0x4c != global6)
    {
        MotionModule(0x36, 0);
        WorkModule(0x2711, 0x20000072);
    }
}

void func_904(int arg0)
{
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var1 = GroundModule(0xa);
    if (var1 != 0)
    {
        if (var1 & 0x8)
        {
            var2 = GroundModuleF(0x3, 0x8);
            var3 = GroundModuleF(0x4, 0x8);
            var4 = GroundModuleF(0x5, 0x8);
            var5 = GroundModuleF(0x6, 0x8);
        }
        else if (var1 & 0x1)
        {
            var2 = GroundModuleF(0x3, 0x1);
            var3 = GroundModuleF(0x4, 0x1);
            var4 = GroundModuleF(0x5, 0x1);
            var5 = GroundModuleF(0x6, 0x1);
        }
        else if (var1 & 0x2)
        {
            var2 = GroundModuleF(0x3, 0x2);
            var3 = GroundModuleF(0x4, 0x2);
            var4 = GroundModuleF(0x5, 0x2);
            var5 = GroundModuleF(0x6, 0x2);
        }
        else if (var1 & 0x4)
        {
            var2 = GroundModuleF(0x3, 0x4);
            var3 = GroundModuleF(0x4, 0x4);
            var4 = GroundModuleF(0x5, 0x4);
            var5 = GroundModuleF(0x6, 0x4);
        }
        var6 = MathF(0x1, -var4, var5);
        EffectModule(0x3, 0x1000008, var2, var3, GroundModuleF(0xc), 0, 0, var6, 1.0f, 0, 0xffffffff);
        if (arg0)
        {
            CameraModule(0x3, 0x3, var2, var3, 0);
        }
    }
}

void func_905()
{
    float var0;
    int var1;
    var0 = (float)WorkModule(0x6, 0x1000003e);
    var1 = (int)(var0 * WorkModuleF(0, 0x2000112));
    func_781();
    WorkModule(0x7, var1, 0x1000003e);
    WorkModule(0x2710, 0x2000005c);
    WorkModule(0x7, 0, 0x1000003f);
    GroundModule(0x2712, 0x1);
}

void func_906()
{
    float var0;
    float var1;
    float var2;
    int var3;
    int var4;
    int var5;
    var0 = KineticModuleF(0, 0x2);
    var1 = KineticModuleF(0x1, 0x2);
    func_905();
    if (GroundModule(0x2722, 0x4) == 0x1)
    {
        var2 = -1.0f;
    }
    else
    {
        var2 = 1.0f;
    }
    if (PostureModuleF(0) * var2 > 0)
    {
        var3 = 0xfe;
        if (func_13(var0) > 3.0f)
        {
            if (MathF(0x6) < 0.30000001192092896f)
            {
                var4 = WorkModule(0x6, 0x10000064);
                if (var4 != 0xffffffff)
                {
                    var3 = var4;
                }
                else
                {
                    var3 = 0x2e;
                }
            }
        }
        func_22(var3, 0, 1.0f);
        if (var3 == 0xfe)
        {
            FighterUtil(0x3, var2, var2, 1.0f, 0x1);
        }
        else
        {
            PostureModule(0, var2);
            PostureModule(0x2);
        }
    }
    else
    {
        GroundModule(0x2717, 0xb, 0x1);
        func_22(0xd0, 0, 1.0f);
    }
    WorkModule(0, WorkModuleF(0, 0x2000110) + 0, 0x100000e);
    if (var2 == -1.0f)
    {
        var5 = 0x1;
    }
    else
    {
        var5 = 0x2;
    }
    WorkModule(0x7, var5, 0x11000001);
    HitModule(0x2, WorkModule(0x6, 0x1200010c));
    func_904(0x1);
    ControlModule(0x2718, 0x8, 0);
    if (WorkModule(0x10, 0x21000015))
    {
        WorkModule(0, MotionModuleF(0x9) + 0, 0x100000c);
        MotionModule(0x4, 0);
    }
}

void func_907()
{
    float var0;
    int var1;
    func_884();
    var0 = WorkModuleF(0, 0x100000e);
    if (var0 > 0)
    {
        var0 -= 1.0f;
        WorkModule(0, var0 + 0, 0x100000e);
    }
    if (WorkModule(0x10, 0x21000015))
    {
        var1 = WorkModule(0x6, 0x1100000c);
        if (var1 > 0)
        {
            var1--;
            WorkModule(0x7, var1, 0x1100000c);
        }
        if (var1 <= 0)
        {
            func_782();
        }
    }
}

int func_908()
{
    StatusModule(0x5, 0x2, 0x25, 0x5, 0, 0x1, 0x1404000, 0x12, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4, 0, 0);
    return 0;
}

void func_909()
{
    float var0;
    float var1;
    var0 = KineticModuleF(0, 0x2);
    func_905();
    func_22(0x100, 0, 1.0f);
    var1 = PostureModuleF(0);
    FighterUtil(0x4, var1, 0x1);
    WorkModule(0, WorkModuleF(0, 0x2000110) + 0, 0x100000e);
    WorkModule(0x7, 0x3, 0x11000001);
    WorkModule(0x7, 0, 0x10000043);
    HitModule(0x2, WorkModule(0x6, 0x1200010c));
    func_904(0x1);
    ControlModule(0x2718, 0x8, 0);
    if (WorkModule(0x10, 0x21000015))
    {
        WorkModule(0, MotionModuleF(0x9) + 0, 0x100000c);
        MotionModule(0x4, 0);
    }
}

void func_910()
{
    WorkModule(0x9, 0x10000043);
    WorkModule(0x16, 0x1e00000d);
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e000006);
    WorkModule(0x16, 0x1e000007);
    WorkModule(0x16, 0x1e000009);
    if (WorkModule(0x10, 0x21000018) == 0)
    {
        WorkModule(0x16, 0x1e000017);
        WorkModule(0x16, 0x1e000016);
        WorkModule(0x16, 0x1e000015);
        WorkModule(0x16, 0x1e000018);
        WorkModule(0x16, 0x1e000014);
        WorkModule(0x16, 0x1e000013);
    }
    else
    {
        WorkModule(0x17, 0x1e000017);
        WorkModule(0x17, 0x1e000016);
        WorkModule(0x17, 0x1e000015);
        WorkModule(0x17, 0x1e000018);
        WorkModule(0x17, 0x1e000014);
        WorkModule(0x17, 0x1e000013);
    }
    func_800();
    func_78(func_911);
}

void func_911()
{
    int var0;
    var0 = WorkModule(0x6, 0x10000064);
    if (var0 == 0xffffffff)
    {
        var0 = 0x2e;
    }
    if (WorkModule(0x15, 0x1e000005) == 0x1 && MotionModule(0x7) != var0 && MotionModule(0x2712) == 0x1)
    {
        func_22(var0, 0, 1.0f);
    }
    if (WorkModule(0x15, 0x1e000005) == 0x1 && MotionModule(0x7) == var0 && WorkModule(0x10, 0x2100000e) == 0x1)
    {
        func_16(0x4c, 0);
        return;
    }
    if (func_805() == 0x1)
    {
        return;
    }
    if (func_808() == 0x1)
    {
        return;
    }
    if (func_806() == 0x1)
    {
        return;
    }
}

void func_912()
{
    func_782();
    WorkModule(0x2711, 0x21000018);
}

int func_913()
{
    StatusModule(0x5, 0x2, 0x55, 0x5, 0, 0x1, 0x1404000, 0x12, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4, 0, 0);
    return 0;
}

void func_914()
{
    int var0;
    func_905();
    if (FighterUtil(0) == 0x1)
    {
        var0 = 0xd5;
    }
    else
    {
        var0 = 0xdf;
    }
    func_22(var0, 0, 1.0f);
    WorkModule(0, WorkModuleF(0, 0x2000110) + 0, 0x100000e);
    WorkModule(0x7, 0x4, 0x11000001);
    WorkModule(0x7, 0, 0x10000043);
    HitModule(0x2, WorkModule(0x6, 0x1200010c));
    ControlModule(0x2718, 0x8, 0);
}

void func_915()
{
    WorkModule(0x9, 0x10000043);
    WorkModule(0x16, 0x1e00000d);
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e000006);
    WorkModule(0x16, 0x1e000007);
    WorkModule(0x16, 0x1e000008);
    if (WorkModule(0x10, 0x21000018) == 0)
    {
        WorkModule(0x16, 0x1e000017);
        WorkModule(0x16, 0x1e000016);
        WorkModule(0x16, 0x1e000015);
        WorkModule(0x16, 0x1e000018);
        WorkModule(0x16, 0x1e000014);
        WorkModule(0x16, 0x1e000013);
    }
    else
    {
        WorkModule(0x17, 0x1e000017);
        WorkModule(0x17, 0x1e000016);
        WorkModule(0x17, 0x1e000015);
        WorkModule(0x17, 0x1e000018);
        WorkModule(0x17, 0x1e000014);
        WorkModule(0x17, 0x1e000013);
    }
    WorkModule(0x2711, 0x20000003);
    func_800();
    func_78(func_916);
}

void func_916()
{
    float var0;
    float var1;
    float var2;
    int var3;
    if (WorkModule(0x15, 0x1e000005) == 0x1 && MotionModule(0x2712) == 0x1 && WorkModule(0x10, 0x2100000e) == 0x1)
    {
        func_16(0x4c, 0);
        return;
    }
    if (func_805() == 0x1)
    {
        return;
    }
    if (func_806() == 0x1)
    {
        return;
    }
    if (func_807() == 0x1)
    {
        return;
    }
    if (global9 == 1.0f)
    {
        var0 = KineticModuleF(0x4, 0x4);
        var1 = KineticModuleF(0x5, 0x4);
        var2 = MathF(0x1, var1, var0);
        if (var2 > BattleObjectParamFloat(0, 0x200001f) && var2 < BattleObjectParamFloat(0, 0x2000020))
        {
            var3 = 0xd2;
        }
        else
        {
            var3 = 0xd0;
        }
        func_22(var3, 0, 1.0f);
        func_866(var3);
    }
}

void func_917()
{
    WorkModule(0x2711, 0x21000018);
}

void func_918()
{
    int var0;
    int var1;
    int var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    int var8;
    var0 = DamageModule(0);
    var1 = DamageModule(0x3);
    if (var0 == 0x2)
    {
        if (var1 == 0x2)
        {
            var2 = 0xc5;
        }
        else if (var1 == 0x1)
        {
            var2 = 0xc8;
        }
        else
        {
            var2 = 0xcb;
        }
    }
    else if (var0 == 0x1)
    {
        if (var1 == 0x2)
        {
            var2 = 0xc4;
        }
        else if (var1 == 0x1)
        {
            var2 = 0xc7;
        }
        else
        {
            var2 = 0xca;
        }
    }
    else if (var1 == 0x2)
    {
        var2 = 0xc3;
    }
    else if (var1 == 0x1)
    {
        var2 = 0xc6;
    }
    else
    {
        var2 = 0xc9;
    }
    func_22(var2, 0, 1.0f);
    var3 = 0;
    if (GroundModule(0x2722, 0x8))
    {
        var4 = GroundModuleF(0x5, 0x8);
        var5 = GroundModuleF(0x6, 0x8);
        var3 = MathF(0x1, var4, var5);
    }
    var6 = GroundModuleF(0x3, 0x8);
    var7 = GroundModuleF(0x4, 0x8);
    var8 = EffectModule(0x3, 0x1000044, var6, var7, GroundModuleF(0xc), 0, 0, -var3, 1.0f, 0, 0xffffffff);
    WorkModule(0x7, var8, 0x11000003);
}

void func_919()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000003);
    EffectModule(0x8, var0, 0x1, 0x1);
    func_861();
}

int func_920()
{
    StatusModule(0x5, 0, 0xffffffff, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_921()
{
    func_960();
    WorkModule(0x2711, 0x20000003);
    func_78(func_922);
}

void func_922()
{
    func_961();
    if (GroundModule(0x2722, 0x8))
    {
        KineticModule(0, 0x6);
    }
}

void func_923()
{
    if (global6 != 0xc2)
    {
        WorkModule(0x2711, 0x20000066);
    }
}

int func_924()
{
    StatusModule(0x5, 0, 0xffffffff, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_925()
{
    func_921();
    func_78(func_926);
}

void func_926()
{
    func_922();
}

void func_927()
{
    
}

int func_928()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_929()
{
    func_960();
    func_78(func_930);
}

void func_930()
{
    func_961();
}

void func_931()
{
    
}

int func_932()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_933()
{
    WorkModule(0, WorkModuleF(0, 0x200005b), 0x100000f);
    if (global5 == 0x52)
    {
        WorkModule(0x2710, 0x21000021);
    }
    else
    {
        WorkModule(0x2711, 0x21000021);
    }
    if (global5 == 0x80)
    {
        func_22(0xe0, 0, 1.0f);
    }
    else if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xd6, 0, 1.0f);
    }
    else
    {
        func_22(0xe0, 0, 1.0f);
    }
    func_962();
    func_78(func_934);
}

void func_934()
{
    if (func_963())
    {
        return;
    }
}

void func_935()
{
    
}

int func_936()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_937()
{
    if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xd6, 0, 1.0f);
    }
    else
    {
        func_22(0xe0, 0, 1.0f);
    }
    func_962();
    func_78(func_938);
}

void func_938()
{
    if (func_963())
    {
        return;
    }
}

void func_939()
{
    
}

int func_940()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_941()
{
    if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xda, 0, 1.0f);
    }
    else
    {
        func_22(0xe4, 0, 1.0f);
    }
    func_78(func_942);
}

void func_942()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
}

void func_943()
{
    
}

int func_944()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x80000, 0, 0x1);
    return 0;
}

void func_945()
{
    int var0;
    var0 = ControlModule(0x1b);
    if (var0 != 0)
    {
        if (var0 == 0x1)
        {
            if (WorkModule(0x2712, 0x2100001e))
            {
                func_22(0xdc, 0, 1.0f);
            }
            else
            {
                func_22(0xe6, 0, 1.0f);
            }
        }
        else if (WorkModule(0x2712, 0x2100001e))
        {
            func_22(0xdd, 0, 1.0f);
        }
        else
        {
            func_22(0xe7, 0, 1.0f);
        }
    }
    else if (func_88() >= (float)0)
    {
        if (WorkModule(0x2712, 0x2100001e))
        {
            func_22(0xdc, 0, 1.0f);
        }
        else
        {
            func_22(0xe6, 0, 1.0f);
        }
    }
    else if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xdd, 0, 1.0f);
    }
    else
    {
        func_22(0xe7, 0, 1.0f);
    }
    ControlModule(0x1c);
    func_78(func_946);
}

void func_946()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
}

void func_947()
{
    
}

int func_948()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0x452, 0, 0x20, 0x400);
    return 0;
}

void func_949()
{
    if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xdb, 0, 1.0f);
    }
    else
    {
        func_22(0xe5, 0, 1.0f);
    }
    func_78(func_950);
}

void func_950()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
}

void func_951()
{
    
}

int func_952()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0x4, 0x1, -2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x10004, 0, 0);
    return 0;
}

void func_953()
{
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e000002);
    WorkModule(0x16, 0x1e00000f);
    WorkModule(0x16, 0x1e00000e);
    if (WorkModule(0x2712, 0x2100001f))
    {
        if (WorkModule(0x2712, 0x2100001e))
        {
            func_22(0xd8, 0, 1.0f);
        }
        else
        {
            func_22(0xe2, 0, 1.0f);
        }
    }
    else if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xd7, 0, 1.0f);
    }
    else
    {
        func_22(0xe1, 0, 1.0f);
    }
    if (!StopModule(0x1))
    {
        func_965();
    }
    global16 = func_965;
    func_966();
    PhysicsModule(0x9);
    func_78(func_954);
}

void func_954()
{
    if (!WorkModule(0x2712, 0x21000022))
    {
        if (WorkModule(0x15, 0x1e000005))
        {
            if (global18 == 0x2)
            {
                func_16(0x4c, 0);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (MotionModule(0x2712))
        {
            if (global18 == 0x2)
            {
                func_16(0x4c, 0);
                return;
            }
        }
    }
    if (WorkModule(0x15, 0x1e00000f))
    {
        if (global18 == 0)
        {
            if (MotionModule(0x2712))
            {
                if (!WorkModule(0x2712, 0x2000001b))
                {
                    if (WorkModuleF(0, 0x100000f) <= (float)0)
                    {
                        func_16(0x54, 0);
                        return;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e00000e))
    {
        if (global18 == 0)
        {
            if (MotionModule(0x2712))
            {
                func_16(0x51, 0);
                return;
            }
        }
    }
    func_967();
    if (StatusModule(0x6) == 0x1 || global18 == 0 && global19 != 0 || global18 == 0x2 && global19 == 0)
    {
        if (StatusModule(0x6) != 0x1)
        {
            WorkModule(0x2710, 0x21000023);
        }
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x1);
            if (WorkModule(0x2712, 0x21000023))
            {
                KineticModule(0, 0x6);
            }
        }
        else
        {
            GroundModule(0x2710, 0x5);
            if (WorkModule(0x2712, 0x21000023))
            {
                KineticModule(0, 0xa);
            }
        }
    }
}

void func_955()
{
    
}

int func_956()
{
    StatusModule(0x5, 0x2, 0x24, 0x5, 0x4, 0x1, -2.0f, 0x2, 0x8000, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x4, 0, 0);
    return 0;
}

void func_957()
{
    WorkModule(0x16, 0x1e000005);
    WorkModule(0x16, 0x1e00000d);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_958);
}

void func_958()
{
    if (WorkModule(0x15, 0x1e000005))
    {
        if (MotionModule(0x2712))
        {
            func_16(0x4c, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e00000d))
    {
        if (global18 == 0)
        {
            func_16(0x4f, 0);
            return;
        }
    }
}

void func_959()
{
    
}

void func_960()
{
    func_22(WorkModule(0x6, 0x11000010), 0, 1.0f);
    func_966();
    PhysicsModule(0x9);
}

void func_961()
{
    if (!GroundModule(0x2722, 0x8))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global38 & 0x1 || global38 & 0x4)
        {
            if (global18 == 0)
            {
                func_16(0x56, 0x1);
                return 0x1;
            }
        }
    }
    if (MotionModule(0x2712))
    {
        if (func_84() >= WorkModuleF(0, 0x200005d))
        {
            if (ControlModule(0x271d))
            {
                if (global18 == 0)
                {
                    func_16(0x55, 0x1);
                    return 0x1;
                }
            }
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x50, 0);
            return 0x1;
        }
    }
    func_967();
}

void func_962()
{
    if (!WorkModule(0x2712, 0x2000001b))
    {
        if (AreaModule(0x2713, 0x4))
        {
            AreaModule(0x2711, 0x4, 0x1);
        }
        if (!StopModule(0x1))
        {
            func_964();
        }
        global16 = func_964;
    }
    PhysicsModule(0x9);
}

void func_963()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (!WorkModule(0x2712, 0x2000001b))
    {
        if (ItemModule(0) && ItemModule(0x22) && ItemModule(0x2, 0x2000) && global38 & 0x1 && global18 == 0)
        {
            func_16(0x52, 0x1);
            return 0x1;
        }
        if (global38 & 0x1 || global38 & 0x4)
        {
            if (global18 == 0)
            {
                func_16(0x56, 0x1);
                return 0x1;
            }
        }
        if (global31 & 0x80)
        {
            if (global18 == 0)
            {
                func_16(0x55, 0x1);
                return 0x1;
            }
        }
        if (global31 & 0x100)
        {
            if (global18 == 0)
            {
                func_16(0x54, 0x1);
                return 0x1;
            }
        }
        if (WorkModuleF(0, 0x100000f) <= (float)0)
        {
            if (global18 == 0)
            {
                func_16(0x54, 0);
                return 0x1;
            }
        }
    }
}

void func_964()
{
    WorkModule(0x3, 1.0f, 0x100000f);
}

void func_965()
{
    func_964();
}

void func_966()
{
    WorkModule(0x16, 0x1e000006);
    WorkModule(0x16, 0x1e000007);
    WorkModule(0x16, 0x1e000011);
    WorkModule(0x16, 0x1e000012);
}

void func_967()
{
    if (WorkModule(0x15, 0x1e000006))
    {
        if (global18 == 0x2)
        {
            if (GroundModule(0x2722, 0x2))
            {
                if (-func_92() > WorkModuleF(0, 0x200010b))
                {
                    if (WorkModule(0x6, 0x11000001) != 0x2)
                    {
                        func_16(0x49, 0);
                        return;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e000007))
    {
        if (global18 == 0x2)
        {
            if (GroundModule(0x2722, 0x4))
            {
                if (func_92() > WorkModuleF(0, 0x200010b))
                {
                    if (WorkModule(0x6, 0x11000001) != 0x1)
                    {
                        func_16(0x49, 0);
                        return;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e000011))
    {
        if (global18 == 0)
        {
            if (GroundModule(0x2722, 0x2))
            {
                if (-func_92() > WorkModuleF(0, 0x200010b))
                {
                    if (WorkModule(0x6, 0x11000001) != 0x2)
                    {
                        func_16(0x58, 0);
                        return;
                    }
                }
            }
        }
    }
    if (WorkModule(0x15, 0x1e000012))
    {
        if (global18 == 0)
        {
            if (GroundModule(0x2722, 0x4))
            {
                if (func_92() > WorkModuleF(0, 0x200010b))
                {
                    if (WorkModule(0x6, 0x11000001) != 0x1)
                    {
                        func_16(0x58, 0);
                        return;
                    }
                }
            }
        }
    }
}

void func_968()
{
    int var0;
    var0 = 0;
    if (FighterUtil(0))
    {
        var0 = 0xd5;
        WorkModule(0x11, 0x2100001e);
    }
    else
    {
        var0 = 0xdf;
        WorkModule(0x12, 0x2100001e);
    }
    WorkModule(0x7, var0, 0x11000010);
}

int func_969()
{
    StatusModule(0x5, 0xffffffff, 0xf, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x8, 0, 0);
    return 0;
}

void func_970()
{
    if (GroundModule(0x2722, 0x8))
    {
        func_20(0);
    }
    WorkModule(0, WorkModuleF(0, 0x200005b) + 0, 0x100000f);
    WorkModule(0x2710, 0x2100001e);
    func_22(0xe0, 0, 1.0f);
    func_962();
    func_78(func_971);
}

void func_971()
{
    if (func_963())
    {
        return;
    }
}

void func_972()
{
    
}

int func_973()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 2.0f, 0, 0x8000, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_974()
{
    if (AreaModule(0x2713, 0x4))
    {
        AreaModule(0x2711, 0x4, 0x1);
    }
    if (WorkModule(0x2712, 0x2100001e))
    {
        func_22(0xd9, 0, 1.0f);
    }
    else
    {
        func_22(0xe3, 0, 1.0f);
    }
    if (!StopModule(0x1))
    {
        func_964();
    }
    global16 = func_964;
    PhysicsModule(0x9);
    func_78(func_975);
}

void func_975()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0x50, 0);
        return;
    }
}

void func_976()
{
    
}

int func_977()
{
    if (func_548())
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x13, 0x5, 0x4, 0x1, 0x82, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x10, 0, 0);
    return 0;
}

int func_978()
{
    StatusModule(0x5, 0, func_559(), 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

void func_979()
{
    WorkModule(0x16, 0x1e00001e);
    MotionModule(0x1, 0x2a, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_980);
}

void func_980()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_549())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00001e) != 0 && global18 == 0)
    {
        func_16(0x19, 0);
        return 0x1;
    }
}

void func_981()
{
    func_983();
    func_78(func_984);
}

void func_982()
{
    func_983();
    func_78(func_987);
}

void func_983()
{
    if (func_109())
    {
        func_562();
    }
}

void func_984()
{
    func_986();
}

void func_985()
{
    if (func_109())
    {
        if (func_563() != 0)
        {
            return 0x1;
        }
    }
    else
    {
        if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
        {
            return;
        }
        if (MotionModule(0x2712) != 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
}

void func_986()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    func_985();
}

void func_987()
{
    if (global18 == 0x2)
    {
        func_16(0x10, 0);
        return 0x1;
    }
    func_985();
}

void func_988()
{
    
}

void func_989()
{
    
}

void func_990()
{
    int var0;
    float var1;
    var0 = 0;
    if (MotionModule(0xc, 0xde) == 0x1)
    {
        var0 = 0xde;
        WorkModule(0x11, 0x2100001e);
    }
    else
    {
        var0 = 0xe8;
        WorkModule(0x12, 0x2100001e);
    }
    WorkModule(0x7, var0, 0x11000010);
    var1 = (float)MotionModule(0, var0);
    WorkModule(0, var1, 0x100000e);
}

void func_991()
{
    if (global5 != 0x4d && global5 != 0x50 && global5 != 0x57)
    {
        WorkModule(0x12, 0x2100001e);
        WorkModule(0x12, 0x2100001f);
        WorkModule(0, 0, 0x100000f);
    }
    func_865();
    if (global18 == 0)
    {
        KineticModule(0, 0x20);
    }
    else
    {
        KineticModule(0, 0x21);
        WorkModule(0x11, 0x21000022);
    }
}

void func_992()
{
    func_868();
    if (WorkModuleF(0, 0x100000f) > 0)
    {
        WorkModule(0x3, 1.0f, 0x100000f);
    }
}

void func_993()
{
    WorkModule(0x2711, 0x2000003c);
    if (global18 != 0x2)
    {
        WorkModule(0x2711, 0x20000011);
    }
}

void func_994()
{
    float var0;
    int var1;
    float var2;
    float var3;
    float var4;
    int var5;
    int var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    func_996();
    if (global4 == 0x58)
    {
        var0 = KineticModuleF(0x4);
        if (var0 < 0)
        {
            var1 = 0x1;
        }
        else
        {
            var1 = 0;
        }
        var2 = PostureModuleF(0);
        if (var1 == 0x1)
        {
            var3 = -1.0f;
        }
        else
        {
            var3 = 1.0f;
        }
        if (var2 * var3 > 0)
        {
            func_22(0xfe, 0, 1.0f);
            FighterUtil(0x3, var3, var3, 1.0f, 0);
        }
        else
        {
            GroundModule(0x2717, 0xb, 0x1);
            func_22(0xd0, 0, 1.0f);
        }
        var4 = WorkModuleF(0, 0x2000110);
        WorkModule(0, var4, 0x100000e);
        if (var1 == 0x1)
        {
            WorkModule(0x7, 0x1, 0x11000001);
        }
        else
        {
            WorkModule(0x7, 0x2, 0x11000001);
        }
        var5 = WorkModule(0x6, 0x1200010c);
        HitModule(0x2, var5);
        var6 = GroundModule(0xa);
        if (var6 != 0)
        {
            if (var6 & 0x8)
            {
                var7 = GroundModuleF(0x3, 0x8);
                var8 = GroundModuleF(0x4, 0x8);
                var9 = GroundModuleF(0x5, 0x8);
                var10 = GroundModuleF(0x6, 0x8);
            }
            else if (var6 & 0x1)
            {
                var7 = GroundModuleF(0x3, 0x1);
                var8 = GroundModuleF(0x4, 0x1);
                var9 = GroundModuleF(0x5, 0x1);
                var10 = GroundModuleF(0x6, 0x1);
            }
            else if (var6 & 0x2)
            {
                var7 = GroundModuleF(0x3, 0x2);
                var8 = GroundModuleF(0x4, 0x2);
                var9 = GroundModuleF(0x5, 0x2);
                var10 = GroundModuleF(0x6, 0x2);
            }
            else if (var6 & 0x4)
            {
                var7 = GroundModuleF(0x3, 0x4);
                var8 = GroundModuleF(0x4, 0x4);
                var9 = GroundModuleF(0x5, 0x4);
                var10 = GroundModuleF(0x6, 0x4);
            }
            var11 = MathF(0x1, -var9, var10);
            EffectModule(0x3, 0x1000008, var7, var8, GroundModuleF(0xc), 0, 0, var11, 1.0f, 0, 0xffffffff);
            CameraModule(0x3, 0x3, var7, var8, 0);
        }
        ControlModule(0x2718, 0x8, 0);
    }
}

void func_995()
{
    func_997();
    if (WorkModuleF(0, 0x100000e) > 0)
    {
        WorkModule(0x3, 1.0f, 0x100000e);
    }
}

void func_996()
{
    func_865();
}

void func_997()
{
    func_868();
}

void func_998()
{
    float var0;
    float var1;
    float var2;
    var0 = WorkModuleF(0, 0x1000007);
    var1 = WorkModuleF(0, 0x1000008);
    var1 *= func_13(var0);
    var2 = WorkModuleF(0, 0x2000004);
    if (var1 > var2)
    {
        var1 = var2;
    }
    MotionModule(0x4, var1);
}

void func_999()
{
    float var0;
    float var1;
    if (global4 == 0x8b)
    {
        var0 = sys_40(0) * WorkModuleF(0, 0x20000a6);
        func_22(0x127, 0, var0);
    }
    else if (global4 == 0x90)
    {
        KineticModule(0, 0xe);
        var1 = WorkModuleF(0, 0x300003b);
        func_762(var1, 0x128, 0x1000007, 1.0f, 0x1000008, 0);
        func_998();
    }
}

void func_1000()
{
    float var0;
    float var1;
    if (global4 == 0x90)
    {
        var0 = WorkModuleF(0, 0x1000007);
        var1 = WorkModuleF(0, 0x300003b);
        func_774(var0, var1, WorkModuleF(0, 0x3000039), WorkModuleF(0, 0x300003a), WorkModuleF(0, 0x2000002), 0x1000007, 1.0f, 0);
        func_998();
    }
}

void func_1001()
{
    if (global6 == 0x8b || global6 == 0x91 || global6 == 0x8e || global6 == 0x8f || global6 == 0x90)
    {
        
    }
    else if (ItemModule(0x4) != 0)
    {
        ItemModule(0x8);
    }
}

void func_1002()
{
    int var0;
    int var1;
    if (WorkModule(0x10, 0x21000010))
    {
        return;
    }
    if (sys_7(0x15))
    {
        if (WorkModule(0x6, 0x1000001e) == 0xffffffff)
        {
            var0 = ItemModule(0x11);
            if (var0 == 0x31)
            {
                var1 = SoundModule(0x272a, 0x1);
                printf("**** hammer %d", var1);
                WorkModule(0x7, var1, 0x1000001e);
            }
            else if (var0 == 0x30)
            {
                var1 = SoundModule(0x272a, 0x2);
                printf("**** golden hammer %d", var1);
                WorkModule(0x7, var1, 0x1000001e);
            }
        }
        WorkModule(0x2710, 0x21000010);
    }
}

void func_1003()
{
    float var0;
    int var1;
    if (global4 == 0xd4)
    {
        var0 = KineticModuleF(0, 0x1);
        WorkModule(0, var0, 0x1000006);
    }
    if (FighterUtil(0xb, global5) == 0)
    {
        ItemModule(0x1c, 0);
        WorkModule(0x7, 0, 0x11000004);
        WorkModule(0x7, 0, 0x11000003);
        WorkModule(0x12, 0x2100000e);
        VisibilityModule(0x2714);
        if (ItemModule(0x11) == 0x31)
        {
            EffectModule(0x1f, 0x14, 0);
            var1 = ItemModule(0x1e, 0);
            WorkModule(0x7, var1, 0x11000003);
            if (WorkModule(0x10, 0x2000000c) == 0)
            {
                ItemModule(0x1d, 0x1);
            }
        }
        else
        {
            EffectModule(0x1f, 0x15, 0);
            ItemModule(0x1d, 0x1);
        }
        func_1002();
        ControlModule(0x19, 0x2, 0, 0, 0x1);
    }
}

void func_1004()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    int var8;
    int var9;
    float var10;
    float var11;
    float var12;
    int var13;
    if (global4 == 0xd4)
    {
        var0 = sys_40(0x2);
        var1 = WorkModuleF(0, 0x3000003);
        var2 = WorkModuleF(0, 0x3000001);
        var3 = WorkModuleF(0, 0x3000002);
        var4 = WorkModuleF(0, 0x2000002);
        var5 = WorkModuleF(0, 0x1000006);
        func_774(var5, var1, var2, var3, var4, 0x1000006, var0, 0);
        var6 = sys_40(0x8);
        var7 = var1 - var6;
        var7 += 1.0f;
        printf("sub_uniq_process_hammer_exec_status $FL_hammer_speed_mul: %f", var7);
        KineticModule(0x11, 0, WorkModuleF(0, 0x1000006) * var7, 0);
    }
    var8 = ItemModule(0x11) == 0x30;
    if (var8)
    {
        var9 = WorkModule(0x6, 0x11000004);
        if (WorkModule(0x10, 0x2000000d) == 0)
        {
            if (ControlModule(0x2710, 0) || ControlModule(0x2710, 0x2) && global18 != 0)
            {
                var9 = WorkModule(0x6, 0x1200022a) - WorkModule(0x6, 0x11000006);
                var10 = PostureModuleF(0x1);
                var11 = PostureModuleF(0x2);
                var12 = PostureModuleF(0x3);
                EffectModule(0x3, 0x100000a, var10, var11, var12, 0, 0, 0, 1.0f, 0, 0xffffffff);
            }
        }
        if (global18 == 0x2)
        {
            if (var9 > 0)
            {
                var9--;
                if (var9 <= 0)
                {
                    WorkModule(0x11, 0x2000000d);
                }
            }
            if (var9 > 0)
            {
                var13 = WorkModule(0x6, 0x11000005);
                var13++;
                if (var13 > WorkModule(0x6, 0x1200022b))
                {
                    var13 = 0;
                    WorkModule(0x9, 0x11000006);
                }
                WorkModule(0x7, var13, 0x11000005);
                KineticModule(0x2719, 0x1);
                KineticModule(0x2717, 0x1);
            }
            else
            {
                KineticModule(0x2718, 0x1);
            }
        }
        else if (var9 > 0)
        {
            var9--;
        }
        WorkModule(0x7, var9, 0x11000004);
        if (WorkModule(0x10, 0x2100000e) == 0)
        {
            var13 = WorkModule(0x6, 0x1000001c);
            if (var13 < WorkModule(0x6, 0x12000229))
            {
                WorkModule(0x11, 0x2100000e);
                EffectModule(0x1f, 0x16, 0);
            }
        }
    }
}

int func_1005()
{
    func_1002();
    if (global3 == 0)
    {
        if (func_1007() != 0)
        {
            return 0x1;
        }
    }
    if (func_1008() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1006()
{
    if (FighterUtil(0xb, global6) == 0)
    {
        if (ItemModule(0x11) == 0x31)
        {
            ItemModule(0x1d, 0x2);
            EffectModule(0x20, 0x14);
        }
        else
        {
            ItemModule(0x1d, 0x2);
            EffectModule(0x20, 0x15);
        }
        ControlModule(0x1a, 0x2, 0x1);
        EffectModule(0x2723, 0x100000b, 0, 0);
    }
}

void func_1007()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000003);
    if (var0 > 0)
    {
        var0--;
        if (var0 <= 0)
        {
            WorkModule(0x11, 0x2000000c);
            ItemModule(0x1d, 0);
        }
        WorkModule(0x7, var0, 0x11000003);
    }
    if (MotionModule(0xb) == 0x1)
    {
        BattleObject(0xd, 0x2, 0x77, 0x1);
        ItemModule(0x28);
    }
}

void func_1008()
{
    
}

int func_1009()
{
    return 0x1;
}

int func_1010()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3ea, 0, 0);
    BattleObject(0x8e, 0x1b);
    return 0;
}

void func_1011()
{
    int var0;
    var0 = global5;
    if (var0 != 0xda)
    {
        WorkModule(0x2711, 0x2100000d);
        WorkModule(0x2711, 0x2100000f);
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x7, 0xce, 0x11000002);
    }
    else
    {
        
    }
}

int func_1012()
{
    if (!StatusModule(0x6))
    {
        if (global3 == 0)
        {
            if (func_1013() != 0)
            {
                return 0x1;
            }
        }
        if (func_1014() != 0)
        {
            return 0x1;
        }
    }
    return 0;
}

int func_1013()
{
    return 0;
}

int func_1014()
{
    if (LinkModule(0x2, 0))
    {
        LinkModule(0x2716, 0, 0);
    }
    BattleObject(0x27);
    func_20(0x2);
    GroundModule(0x2710, 0);
    KineticModule(0x3);
    KineticModule(0x2);
    func_1016();
    return 0;
}

void func_1015()
{
    int var0;
    if (global6 == 0xda)
    {
        var0 = func_1018();
        WorkModule(0x7, var0, 0x11000003);
        if (MotionModule(0x7) != 0xd0)
        {
            func_22(var0, 0, 1.0f);
        }
    }
    if (global6 == 0x44 || global6 == 0xda)
    {
        
    }
    else
    {
        printf("sub_uniq_process_link_final_exit capture cut");
        LinkModule(0xb);
        CaptureModule(0x5, 0);
        CaptureModule(0x1);
    }
}

void func_1016()
{
    int var0;
    var0 = func_1017();
    if (WorkModule(0x2712, 0x2100000f) == 0x1 || var0 == 0)
    {
        if (WorkModule(0x2712, 0x2100000f) == 0x1)
        {
            printf("sub_check_cancel FIGHTER_STATUS_LINK_FINAL_FLAG_ABORT");
        }
        printf("$is_link : %d", var0);
        if (global18 == 0)
        {
            printf("sub_check_cancel FIGHTER_STATUS_KIND_LANDING_LIGHT");
            func_16(0x17, 0);
            return;
        }
        else
        {
            printf("sub_check_cancel FIGHTER_STATUS_KIND_FALL");
            func_16(0xe, 0);
            return;
        }
    }
}

int func_1017()
{
    return BattleObject(0x28);
}

int func_1018()
{
    int var0;
    int var1;
    var0 = 0x8;
    var1 = randi(0, var0);
    if (0 == var1)
    {
        return 0xc4;
    }
    else if (0x1 == var1)
    {
        return 0xc5;
    }
    else if (0x2 == var1)
    {
        return 0xc7;
    }
    else if (0x3 == var1)
    {
        return 0xc8;
    }
    else if (0x4 == var1)
    {
        return 0xca;
    }
    else if (0x5 == var1)
    {
        return 0xcb;
    }
    else if (0x6 == var1)
    {
        return 0xcd;
    }
    else if (0x7 == var1)
    {
        return 0xce;
    }
    return 0xc4;
}

int func_1019()
{
    StatusModule(0x5, 0, 0x34, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0x10, 0, 0);
    return 0;
}

void func_1020()
{
    func_38();
    WorkModule(0x1b, 0x1e00003c);
}

int func_1021()
{
    float var0;
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (func_39())
    {
        return 0x1;
    }
    var0 = 0.75f;
    if (func_88() >= var0)
    {
        if (global18 == 0)
        {
            func_16(0x1, 0x1);
            return 0x1;
        }
    }
    return 0;
}

void func_1022()
{
    func_1020();
    func_22(0xfc, 0, 1.0f);
    func_78(func_1024);
}

void func_1023()
{
    func_1020();
    func_22(0xfd, 0, 1.0f);
    func_78(func_1025);
}

void func_1024()
{
    if (func_1021())
    {
        return 0x1;
    }
    if (MotionModule(0x2712) != 0)
    {
        func_16(0x7c, 0);
        return 0x1;
    }
}

void func_1025()
{
    if (func_1021())
    {
        return 0x1;
    }
    func_1028();
}

void func_1026()
{
    
}

void func_1027()
{
    float var0;
    float var1;
    float var2;
    if (global4 == 0x7b)
    {
        var0 = PostureModuleF(0x1);
        var1 = PostureModuleF(0x2);
        var2 = PostureModuleF(0x3);
        PostureModule(0x3, var0, var1, var2);
    }
}

void func_1028()
{
    if (!global3)
    {
        func_1030();
    }
}

void func_1029()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    var0++;
    WorkModule(0x7, 0, 0x11000002);
}

void func_1030()
{
    int var0;
    int var1;
    int var2;
    var0 = global4;
    if (var0 == 0x7c)
    {
        var1 = global18;
        if (var1 == 0)
        {
            if (GroundModule(0x2726, 0.8600000143051147f) == 0)
            {
                var2 = WorkModule(0x6, 0x11000002);
                if (GroundModule(0x2726, 2.75f) == 0 || var2 > 0x78)
                {
                    func_16(0, 0);
                }
            }
        }
    }
}

void func_1031()
{
    
}

int func_1032()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x5, 0x4000000, 0, 0x20000);
    return 0;
}

void func_1033()
{
    func_22(0x72, 0, 1.0f);
    WorkModule(0x16, 0x1e000000);
}

void func_1034()
{
    ItemModule(0xf, 0);
    func_1033();
    func_78(func_1035);
}

void func_1035()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000000) == 0x1 && MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
}

void func_1036()
{
    
}

int func_1037()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x4);
    StatusModule(0x2713, 0, 0, 0, 0x1, 0, 0, 0x4000002, 0, 0);
    return 0;
}

void func_1038()
{
    CatchModule(0x2710);
}

void func_1039()
{
    ItemModule(0xf, 0);
    func_22(0x75, 0, 1.0f);
    func_78(func_1041);
}

void func_1040()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0x3d, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0x3a, 0);
        return;
    }
}

void func_1041()
{
    func_1040();
    if (global9 >= 1.0f && global18 == 0)
    {
        func_16(0x3a, 0);
    }
}

void func_1042()
{
    if (global6 != 0x3a)
    {
        CatchModule(0x2711);
    }
    if (WorkModule(0x10, 0x2100000d) == 0)
    {
        ModelModule(0x2, 0x1);
    }
}

void func_1043()
{
    if (global6 == 0x3a)
    {
        BattleObject(0x2f);
    }
}

int func_1044()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x5, 0x4000000, 0, 0x20000);
    return 0;
}

void func_1045()
{
    func_22(0x73, 0, 1.0f);
    WorkModule(0x7, WorkModule(0x6, 0x120000e2), 0x11000002);
    WorkModule(0x16, 0x1e000000);
    if (!StopModule(0x1))
    {
        func_1047();
    }
    global16 = func_1047;
}

void func_1046()
{
    ItemModule(0xf, 0);
    func_1045();
    func_78(func_1048);
}

void func_1047()
{
    if (WorkModule(0x6, 0x11000002) >= 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) <= WorkModule(0x6, 0x120000e2) - 0x2)
        {
            if (WorkModule(0x15, 0x1e00006f) == 0)
            {
                WorkModule(0x16, 0x1e00006f);
            }
        }
        if (WorkModule(0x6, 0x11000002) < 0)
        {
            WorkModule(0x17, 0x1e00006f);
        }
    }
}

void func_1048()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00006f) == 0x1 && func_88() <= WorkModuleF(0, 0x2000014) && global18 == 0 && 0x1)
    {
        func_16(0x39, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000000) == 0x1 && MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
}

void func_1049()
{
    
}

int func_1050()
{
    StatusModule(0x5, 0, 0x49, 0x2, 0, 0x1, 0, 0, 0, 0x4);
    StatusModule(0x2713, 0, 0, 0, 0x1, 0, 0, 0x4000002, 0, 0);
    return 0;
}

void func_1051()
{
    ItemModule(0xf, 0);
    func_22(0x75, 0, 1.0f);
    func_78(func_1052);
}

void func_1052()
{
    func_1041();
}

void func_1053()
{
    func_1043();
}

int func_1054()
{
    StatusModule(0x5, 0, 0x7, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x5, 0x4000000, 0, 0x20000);
    return 0;
}

void func_1055()
{
    if (global5 == 0x8)
    {
        func_22(0x74, MotionModuleF(0x1), 1.0f);
    }
    else
    {
        func_22(0x74, 0, 1.0f);
    }
    PostureModule(0x1);
    WorkModule(0x16, 0x1e000000);
}

void func_1056()
{
    ItemModule(0xf, 0);
    func_1055();
    func_78(func_1057);
}

void func_1057()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000000) == 0x1 && MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
}

void func_1058()
{
    if (global6 == 0x36)
    {
        PostureModule(0x2);
    }
}

int func_1059()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x4);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x4000002, 0, 0);
    return 0;
}

void func_1060()
{
    if (global5 == 0x36)
    {
        ControlModule(0x2718, 0x4, 0);
    }
}

void func_1061()
{
    ItemModule(0xf, 0);
    func_22(0x75, 0, 1.0f);
    WorkModule(0x16, 0x1e00006a);
    WorkModule(0x16, 0x1e00006b);
    WorkModule(0x16, 0x1e00006c);
    func_78(func_1063);
}

int func_1062()
{
    if (global38 & 0x1 && global18 == 0)
    {
        func_16(0x3b, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00006a) == 0x1 && func_86() < WorkModuleF(0, 0x2000007) && func_84() >= WorkModuleF(0, 0x2000007) && global18 == 0)
    {
        WorkModule(0x7, 0x1e00006a, 0x11000003);
        func_16(0x3e, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00006b) == 0x1 && ControlModuleF(0x3) < WorkModuleF(0, 0x200003a) && global32 >= WorkModuleF(0, 0x200003a) && global18 == 0)
    {
        WorkModule(0x7, 0x1e00006b, 0x11000003);
        func_16(0x3e, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00006c) == 0x1 && ControlModuleF(0x3) > WorkModuleF(0, 0x200003c) && global32 <= WorkModuleF(0, 0x200003c) && global18 == 0)
    {
        WorkModule(0x7, 0x1e00006c, 0x11000003);
        func_16(0x3e, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1063()
{
    if (global18 == 0x2)
    {
        func_16(0x3d, 0);
        return;
    }
    if (StatusModule(0x6) == 0x1)
    {
        return;
    }
    func_1062();
}

void func_1064()
{
    if (global6 != 0x3a && global6 != 0x3b && global6 != 0x3c && global6 != 0x3e && global6 != 0xdc)
    {
        CatchModule(0x2711);
    }
}

void func_1065()
{
    if (global6 == 0x3e)
    {
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            if (func_84() >= WorkModuleF(0, 0x2000007))
            {
                if (func_88() < 0)
                {
                    WorkModule(0x7, 0x79, 0x11000002);
                }
                else
                {
                    WorkModule(0x7, 0x78, 0x11000002);
                }
            }
            else if (global32 >= WorkModuleF(0, 0x200003a))
            {
                WorkModule(0x7, 0x7a, 0x11000002);
            }
            else if (global32 <= WorkModuleF(0, 0x200003c))
            {
                WorkModule(0x7, 0x7b, 0x11000002);
            }
            else
            {
                WorkModule(0x7, 0x78, 0x11000002);
            }
        }
        else if (WorkModule(0x6, 0x11000003) == 0x1e00006a)
        {
            if (func_88() > 0)
            {
                WorkModule(0x7, 0x78, 0x11000002);
            }
            else
            {
                WorkModule(0x7, 0x79, 0x11000002);
            }
        }
        else if (WorkModule(0x6, 0x11000003) == 0x1e00006b)
        {
            WorkModule(0x7, 0x7a, 0x11000002);
        }
        else
        {
            WorkModule(0x7, 0x7b, 0x11000002);
        }
    }
}

int func_1066()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x4);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0x482, 0x4000002, 0x1000, 0x40000);
    return 0;
}

void func_1067()
{
    ItemModule(0xf, 0);
    WorkModule(0x16, 0x1e00006a);
    WorkModule(0x16, 0x1e00006b);
    WorkModule(0x16, 0x1e00006c);
    func_22(0x76, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_1068();
    }
    global16 = func_1068;
    func_78(func_1069);
}

void func_1068()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        func_1062();
    }
}

void func_1069()
{
    if (global18 == 0x2)
    {
        func_16(0x3d, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0x3a, 0);
        return;
    }
}

void func_1070()
{
    func_1065();
}

int func_1071()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4000000, 0, 0);
    return 0;
}

void func_1072()
{
    float var0;
    float var1;
    var0 = KineticModuleF(0xa, 0x3);
    var1 = KineticModuleF(0xb, 0x3);
    var0 += WorkModuleF(0, 0x20000f0) * -PostureModuleF(0);
    KineticModule(0x11, 0x3, var0, var1);
}

void func_1073()
{
    ItemModule(0xf, 0);
    func_22(0x77, 0, 1.0f);
    WorkModule(0x7, 0xffffffff, 0x11000002);
    func_78(func_1074);
}

void func_1074()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
        else if (global18 == 0x2)
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (global18 != WorkModule(0x6, 0x11000002))
    {
        if (global18 == 0)
        {
            KineticModule(0, 0x2f);
            GroundModule(0x2710, 0x1);
        }
        else
        {
            KineticModule(0, 0);
            GroundModule(0x2710, 0x5);
        }
        WorkModule(0x7, global18, 0x11000002);
    }
}

void func_1075()
{
    
}

int func_1076()
{
    if (func_470() != 0)
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x30, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1077()
{
    ItemModule(0xf, 0);
    WorkModule(0x19, 0x1f000008);
    func_22(0x77, 0, 1.0f);
    KineticModule(0, 0x30);
    WorkModule(0x16, 0x1e000002);
    func_78(func_1078);
}

void func_1078()
{
    if (WorkModule(0x15, 0x1e000002) == 0x1 && MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1079()
{
    
}

int func_1080()
{
    int var0;
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0x4, 0, 0);
    var0 = 0x80000;
    if (WorkModule(0x6, 0x11000002) == 0x7b)
    {
        var0 = 0x100000;
    }
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0x40001, 0x4000002, 0x2000, var0);
    return 0;
}

void func_1081()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x11000002) - 0x78;
    LinkModule(0x271b, 0xb, 0x7c + var0, (0x1 << var0 & WorkModule(0x6, 0x13000074)) != 0, 0x11000006, 0x11000007, 0x1000006);
    var1 = LinkModule(0x1, 0);
    WorkModule(0x7, var1, 0x11000005);
    HitModule(0x1, WorkModule(0x6, 0x120000f3), 0);
    JostleModule(0, var1);
}

void func_1082()
{
    ItemModule(0xf, 0);
    func_22(WorkModule(0x6, 0x11000002), 0, WorkModuleF(0, 0x1000006));
    func_1083();
    func_78(func_1084);
}

void func_1083()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0x78)
    {
        BattleObject(0xd, 0x2, 0x49);
    }
    else if (var0 == 0x79)
    {
        BattleObject(0xd, 0x2, 0x4a);
    }
    else if (var0 == 0x7a)
    {
        BattleObject(0xd, 0x2, 0x4b);
    }
    else if (var0 == 0x7b)
    {
        BattleObject(0xd, 0x2, 0x4c);
    }
}

void func_1084()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        if (CatchModule(0x2712) == 0)
        {
            func_16(0xe, 0);
        }
        else
        {
            func_16(0x3d, 0);
        }
        return;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
}

void func_1085()
{
    JostleModule(0, 0x50000000);
    if (global6 != 0 && global6 != 0x3c)
    {
        CatchModule(0x2711);
    }
}

void func_1086()
{
    
}

int func_1087()
{
    float var0;
    StatusModule(0x5, 0xffffffff, 0x2e, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3, 0, 0);
    var0 = -LinkModuleF(0x7, 0);
    PostureModule(0, var0);
    PostureModule(0x2);
    return 0;
}

int func_1088(int arg0, int arg1)
{
    float var2;
    float var3;
    float var4;
    float var5;
    int var6;
    float var7;
    var2 = CaptureModuleF(0);
    var3 = PostureModuleF(0x7);
    var4 = PostureModuleF(0x2);
    var5 = var4;
    var6 = WorkModule(0x6, 0x13000123);
    if (var6 == 0)
    {
        var4 += 12.5f * var3;
        var5 += 8.5f * var3;
    }
    else if (var6 == 0x1)
    {
        var4 += 8.5f * var3;
        var5 = var4;
    }
    else
    {
        printf("ASSERT invalid motion_height");
    }
    var7 = WorkModuleF(0, 0x20000e7);
    if (var2 >= var4 + var7)
    {
        WorkModule(0x2710, 0x21000011);
    }
    else
    {
        WorkModule(0x2711, 0x21000011);
    }
    if (WorkModule(0x10, 0x2000004a))
    {
        if (WorkModule(0x6, 0x13000126) == 0)
        {
            return arg0;
        }
    }
    else if (var2 >= var5 + var7)
    {
        return arg0;
    }
    return arg1;
}

void func_1089()
{
    float var0;
    int var1;
    int var2;
    int var3;
    CaptureModule(0xa);
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x15, 0x3, -1.0f, -1.0f);
    KineticModule(0xb, 0x3);
    var0 = (float)WorkModule(0x6, 0x120000ec) + DamageModuleF(0) * WorkModuleF(0, 0x20000ed);
    var0 *= CaptureModuleF(0x3, 0x30000f1);
    var0 *= WorkModuleF(0, 0x30000fe);
    ControlModule(0x6, var0, WorkModuleF(0, 0x20000e3), WorkModuleF(0, 0x20000e4));
    var1 = CaptureModule(0);
    if (var1 > 0)
    {
        WorkModule(0x7, var1, 0x11000004);
    }
    var2 = CaptureModule(0xb);
    if (var2 > 0)
    {
        WorkModule(0x7, var2, 0x11000005);
    }
    if (CaptureModule(0x7))
    {
        var3 = func_1088(0x88 + var1, 0x8b + var2);
    }
    else
    {
        var3 = 0x88 + var1;
    }
    WorkModule(0x7, var3, 0x11000002);
    GroundModule(0x15, 0x1);
}

void func_1090()
{
    WorkModule(0x7, WorkModule(0x6, 0x120000e8), 0x11000003);
}

void func_1091()
{
    func_1090();
    WorkModule(0x7, 0xffffffff, 0x11000006);
    WorkModule(0x16, 0x1e000024);
    WorkModule(0x2711, 0x20000003);
    func_1094();
    func_78(func_1095);
}

void func_1092(int arg0, int arg1, int arg2)
{
    float var3;
    float var4;
    int var5;
    int var6;
    var3 = CaptureModuleF(0x1);
    var4 = CaptureModuleF(0x2);
    if (global18 == 0x2)
    {
        if (PostureModuleF(0) == -1.0f)
        {
            var5 = 0x50;
        }
        else
        {
            var5 = 0xa0;
        }
        if (GroundModule(0x2722, var5) == 0x1)
        {
            if (WorkModule(0x10, 0x2100000f) == 0x1)
            {
                var3 = var4 = 0;
            }
            else
            {
                WorkModule(0x2710, 0x2100000f);
            }
        }
        else
        {
            WorkModule(0x2711, 0x2100000f);
        }
    }
    KineticModule(0x11, 0x3, var3, var4);
    if (global18 == 0)
    {
        if (CaptureModule(0x7) == 0x1)
        {
            var6 = func_1088(arg0, arg1);
        }
        else
        {
            var6 = arg0;
            func_1088(arg0, arg0);
        }
        if (WorkModule(0x10, 0x21000011) == 0x1)
        {
            GroundModule(0x2710, 0x5);
            WorkModule(0x2711, 0x2100000f);
            return;
        }
        if (var6 != WorkModule(0x6, arg2))
        {
            WorkModule(0x7, var6, arg2);
            func_23(var6);
        }
    }
}

void func_1093()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x11000004);
    var1 = WorkModule(0x6, 0x11000005);
    func_1092(0x88 + var0, 0x8b + var1, 0x11000002);
}

void func_1094()
{
    int var0;
    int var1;
    if (global18 != WorkModule(0x6, 0x11000006))
    {
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x1);
            var0 = WorkModule(0x6, 0x11000002);
        }
        else
        {
            GroundModule(0x2710, 0x5);
            if (WorkModule(0x10, 0x2000004a))
            {
                var0 = WorkModule(0x6, 0x11000002);
            }
            else
            {
                var1 = WorkModule(0x6, 0x11000004);
                var0 = 0x88 + var1;
            }
        }
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            if (global1 == 0x19 || global1 == 0x11)
            {
                if (MotionModule(0x2712) == 0x1)
                {
                    WorkModule(0x2710, 0x21000012);
                }
            }
            func_23(var0);
        }
        else
        {
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x7, global18, 0x11000006);
    }
}

void func_1095()
{
    func_1094();
    if (WorkModule(0x15, 0x1e000024) == 0x1)
    {
        if (global1 == 0x19 || global1 == 0x11)
        {
            if (MotionModule(0x2712) == 0x1 || WorkModule(0x10, 0x21000012) == 0x1)
            {
                func_16(0x40, 0);
                return;
            }
        }
        else if (MotionModule(0x2712) == 0x1)
        {
            func_16(0x40, 0);
            return;
        }
    }
    if (global1 == 0x19 || global1 == 0x11)
    {
        WorkModule(0x2711, 0x21000012);
    }
}

void func_1096()
{
    CaptureModule(0xa);
}

void func_1097()
{
    if (global6 != 0x3f && global6 != 0x40 && global6 != 0x41 && global6 != 0xee && global6 != 0xef && global6 != 0xf0 && global6 != 0x44 && global6 != 0xbf && global6 != 0xc0)
    {
        KineticModule(0x11, 0x3, 0, 0);
        CaptureModule(0x1);
    }
}

void func_1098()
{
    
}

int func_1099()
{
    StatusModule(0x5, 0xffffffff, 0x2e, 0x7, 0, 0, 0x1c000, 0x3c, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xb, 0, 0);
    return 0;
}

void func_1100()
{
    int var0;
    int var1;
    int var2;
    KineticModule(0xb, 0x3);
    var0 = WorkModule(0x6, 0x11000002);
    var1 = WorkModule(0x6, 0x11000004);
    var2 = WorkModule(0x6, 0x11000005);
    if (var0 == 0x88 + var1 || var0 == 0x8a + var1)
    {
        var0 = 0x89 + var1;
    }
    else if (var0 == 0x8b + var1 || var0 == 0x8d + var1)
    {
        var0 = 0x8c + var2;
    }
    else
    {
        printf("ASSERT invalid motion");
    }
    WorkModule(0x7, var0, 0x11000002);
    GroundModule(0x15, 0x1);
    if (StatusModule(0xa) == 0x3f)
    {
        ControlModule(0x2718, 0x4, 0);
    }
}

void func_1101()
{
    WorkModule(0x16, 0x1e000025);
    WorkModule(0x7, 0xffffffff, 0x11000006);
    func_1106();
    if (!StopModule(0x1))
    {
        func_1103();
    }
    global16 = func_1103;
    func_78(func_1107);
}

void func_1102()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x11000004);
    var1 = WorkModule(0x6, 0x11000005);
    func_1092(0x89 + var0, 0x8c + var1, 0x11000002);
}

void func_1103()
{
    if (WorkModule(0x6, 0x11000003) >= 0)
    {
        WorkModule(0xa, 0x11000003);
        if (ControlModule(0x2710, 0x2) == 0x1)
        {
            WorkModule(0x2710, 0x2100000e);
        }
        if (global32 >= WorkModuleF(0, 0x2000023) && global47 < WorkModule(0x6, 0x12000020))
        {
            WorkModule(0x2710, 0x2100000e);
        }
    }
}

int func_1104()
{
    if (ControlModuleF(0x5) <= 0)
    {
        if (WorkModule(0x10, 0x2100000e) == 0x1 || global18 == 0x2)
        {
            func_16(0x43, 0);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000025) == 0x1)
        {
            func_16(0x42, 0);
            return 0x1;
        }
    }
    return 0;
}

int func_1105()
{
    float var0;
    float var1;
    float var2;
    if (FighterUtil(0x1d) == 0x1)
    {
        var0 = func_13(CaptureModuleF(0x1));
        var1 = func_13(CaptureModuleF(0x2));
        var2 = 1.0f / LinkModuleF(0xa, 0);
        if (var2 < 1.0f)
        {
            var0 *= var2;
            var1 *= var2;
        }
        if (var0 > WorkModuleF(0, 0x20000ea) || var1 > WorkModuleF(0, 0x20000eb))
        {
            func_16(0x42, 0);
            return 0x1;
        }
    }
    return 0;
}

void func_1106()
{
    int var0;
    int var1;
    if (global18 != WorkModule(0x6, 0x11000006))
    {
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x2);
            var0 = WorkModule(0x6, 0x11000002);
        }
        else
        {
            GroundModule(0x2710, 0x5);
            if (WorkModule(0x10, 0x2000004a))
            {
                var0 = WorkModule(0x6, 0x11000002);
            }
            else
            {
                var1 = WorkModule(0x6, 0x11000004);
                var0 = 0x89 + var1;
            }
        }
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_23(var0);
        }
        else
        {
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x7, global18, 0x11000006);
    }
}

void func_1107()
{
    func_1106();
    if (func_1104() == 0x1)
    {
        return;
    }
    if (func_1105() == 0x1)
    {
        return;
    }
}

void func_1108()
{
    CaptureModule(0xa);
}

void func_1109()
{
    func_1098();
}

int func_1110()
{
    StatusModule(0x5, 0xffffffff, 0x2e, 0x7, 0, 0, 0x1c000, 0x3c, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xf, 0, 0);
    return 0;
}

void func_1111()
{
    int var0;
    int var1;
    int var2;
    KineticModule(0xb, 0x3);
    var0 = WorkModule(0x6, 0x11000002);
    var1 = WorkModule(0x6, 0x11000004);
    var2 = WorkModule(0x6, 0x11000005);
    if (var0 == 0x88 + var1 || var0 == 0x89 + var1 || var0 == 0x8a + var1)
    {
        var0 = 0x8a + var1;
    }
    else if (var0 == 0x8b + var2 || var0 == 0x8c + var2 || var0 == 0x8d + var2)
    {
        var0 = 0x8d + var2;
    }
    else
    {
        printf("ASSERT invalid motion_kind");
    }
    WorkModule(0x7, var0, 0x11000002);
    GroundModule(0x15, 0x1);
}

void func_1112()
{
    WorkModule(0x16, 0x1e000025);
    WorkModule(0x16, 0x1e000024);
    WorkModule(0x7, 0xffffffff, 0x11000006);
    func_1113();
    func_78(func_1116);
}

void func_1113()
{
    int var0;
    int var1;
    if (global18 != WorkModule(0x6, 0x11000006))
    {
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x2);
            var0 = WorkModule(0x6, 0x11000002);
        }
        else
        {
            GroundModule(0x2710, 0x5);
            if (WorkModule(0x10, 0x2000004a))
            {
                var0 = WorkModule(0x6, 0x11000002);
            }
            else
            {
                var1 = WorkModule(0x6, 0x11000004);
                var0 = 0x8a + var1;
            }
        }
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_23(var0);
        }
        else
        {
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x7, global18, 0x11000006);
    }
}

int func_1114()
{
    func_1113();
    if (WorkModule(0x15, 0x1e000025) == 0x1 && ControlModuleF(0x5) <= 0)
    {
        func_16(0x42, 0);
        return 0x1;
    }
    return 0;
}

void func_1115()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x11000004);
    var1 = WorkModule(0x6, 0x11000005);
    func_1092(0x8a + var0, 0x8d + var1, 0x11000002);
}

void func_1116()
{
    func_1114();
    if (WorkModule(0x15, 0x1e000024) == 0x1)
    {
        if (MotionModule(0x2712) == 0x1)
        {
            func_16(0x40, 0);
            return;
        }
    }
}

void func_1117()
{
    CaptureModule(0xa);
}

void func_1118()
{
    func_1098();
}

int func_1119()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1120()
{
    int var0;
    float var1;
    float var2;
    if (global18 == 0)
    {
        var0 = 0x3;
    }
    else
    {
        var0 = 0x2;
    }
    var1 = KineticModuleF(0xa, var0);
    var2 = KineticModuleF(0xb, var0);
    var1 += WorkModuleF(0, 0x20000f0) * -PostureModuleF(0);
    KineticModule(0x11, var0, var1, var2);
    KineticModule(0xb, var0);
}

void func_1121()
{
    func_22(0x8e, 0, 1.0f);
    WorkModule(0x7, 0xffffffff, 0x11000002);
    PhysicsModule(0xb, 0);
    func_78(func_1122);
}

void func_1122()
{
    if (CancelModule(0x2713) == 0x1)
    {
        if (global18 == 0)
        {
            if (func_39() != 0)
            {
                return;
            }
        }
        else if (global18 == 0x2)
        {
            if (func_41() != 0)
            {
                return;
            }
        }
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
        else if (global18 == 0x2)
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (global18 != WorkModule(0x6, 0x11000002))
    {
        if (global18 == 0)
        {
            KineticModule(0, 0x2f);
            GroundModule(0x2710, 0x1);
        }
        else
        {
            KineticModule(0, 0);
            GroundModule(0x2710, 0x5);
        }
        WorkModule(0x7, global18, 0x11000002);
    }
}

void func_1123()
{
    int var0;
    PhysicsModule(0xb, 0x1);
    var0 = WorkModule(0x6, 0x120000f8);
    WorkModule(0x7, var0, 0x10000058);
    WorkModule(0x2711, 0x20000031);
}

int func_1124()
{
    int var0;
    if (func_470() != 0)
    {
        return 0x1;
    }
    if (global5 == 0x100)
    {
        var0 = 0x54;
    }
    else if (global5 == 0x101)
    {
        var0 = 0x56;
    }
    else if (global5 == 0xf6)
    {
        var0 = 0x57;
    }
    else
    {
        var0 = 0x30;
    }
    StatusModule(0x5, 0x2, var0, 0x5, 0x4, 0x1, 0, 0, 0, 0x4);
    StatusModule(0x2713, 0, 0, 0x1, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1125()
{
    WorkModule(0x19, 0x1f000008);
    WorkModule(0x7, WorkModule(0x6, 0x120000e9), 0x11000002);
    func_22(0x8f, 0, 1.0f);
    WorkModule(0x16, 0x1e000002);
    PhysicsModule(0xb, 0);
    func_78(func_1126);
}

void func_1126()
{
    if (func_55())
    {
        return;
    }
    if (CancelModule(0x2713) == 0x1 && func_41() != 0)
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000002) == 0x1 && MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1127()
{
    int var0;
    PhysicsModule(0xb, 0x1);
    var0 = WorkModule(0x6, 0x120000f8);
    WorkModule(0x7, var0, 0x10000058);
    WorkModule(0x2711, 0x20000031);
}

int func_1128()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0x4, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xe, 0, 0);
    return 0;
}

void func_1129()
{
    int var0;
    int var1;
    CaptureModule(0x2);
    var0 = WorkModule(0x6, 0x13000120);
    var1 = 0x96;
    if (0x1 == var0)
    {
        MotionModule(0x29, 0x4);
    }
    else if (0x3 == var0)
    {
        MotionModule(0x29, 0x8);
    }
    LinkModule(0x2716, 0, 0x3);
}

void func_1130()
{
    func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    func_78(func_1132);
}

void func_1131()
{
    
}

void func_1132()
{
    func_1131();
}

void func_1133()
{
    int var0;
    float var1;
    float var2;
    float var3;
    var0 = 0;
    if (global6 == 0x53)
    {
        var0 = FighterUtil(0xc);
    }
    CaptureModule(0x4);
    if (var0 == 0x1)
    {
        GroundModule(0x271c);
        GroundModule(0x271b);
        var1 = GroundModuleF(0x8);
        var2 = GroundModuleF(0x9);
        var3 = PostureModuleF(0x3);
        PostureModule(0x3, var1, var2, var3);
        GroundModule(0x2716);
        if (GroundModule(0xa) & 0x8)
        {
            var1 = GroundModuleF(0x8);
            var2 = GroundModuleF(0x9);
            PostureModule(0x3, var1, var2, var3);
            GroundModule(0x2710, 0x1);
            func_20(0);
        }
    }
}

void func_1134()
{
    int var0;
    var0 = WorkModule(0x6, 0x120000f8);
    WorkModule(0x7, var0, 0x10000058);
    WorkModule(0x2711, 0x20000031);
}

int func_1135()
{
    int var0;
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0, 0, 0x4, 0, 0);
    var0 = 0x80000;
    if (WorkModule(0x6, 0x11000002) == 0x7b)
    {
        var0 = 0x100000;
    }
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0x40001, 0x4000002, 0x2000, var0);
    return 0;
}

void func_1136()
{
    KineticModule(0xc, 0x5);
    func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    WorkModule(0x16, 0x1e000093);
    func_1083();
    if (!StopModule(0x1))
    {
        func_1138();
    }
    global16 = func_1138;
    func_78(func_1137);
}

void func_1137()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000093) && global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        KineticModule(0, 0x13);
        func_16(0xe, 0);
        return 0x1;
    }
    func_1141();
}

void func_1138()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        GroundModule(0x2710, 0x5);
        func_20(0x2);
        KineticModule(0, 0x12);
        WorkModule(0x17, 0x1e000093);
        WorkModule(0x2711, 0x2100000d);
    }
}

void func_1139()
{
    KineticModule(0xb, 0x5);
    if (global18 == 0)
    {
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    }
    else
    {
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
    }
    KineticModule(0xc, 0);
}

void func_1140()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x11000002);
    var1 = var0 - 0x79;
    BattleObject(0x5e, 0xb, 0x7d + var1);
    if (var0 == 0x7a)
    {
        CameraModule(0x2720, 0);
    }
    WorkModule(0x2710, 0x2000002d);
    WorkModule(0x2711, 0x2000001d);
    HitModule(0x1, WorkModule(0x6, 0x120000f3), 0);
}

void func_1141()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    int var6;
    GroundModule(0x8, 0x1);
    var0 = KineticModuleF(0, 0x1);
    var1 = KineticModuleF(0x1, 0x1);
    if (var1 < 0)
    {
        var2 = PostureModuleF(0x2);
        var3 = StageData(0x2);
        var4 = StageData(0xc);
        var5 = var4 + func_13(var3 - var4) * 0.5f;
        var6 = 0;
        if (var2 > var5)
        {
            var6 = 0x1;
        }
        if (var6)
        {
            GroundModule(0x2710, 0);
            func_20(0x2);
        }
        else
        {
            GroundModule(0x2710, 0x5);
        }
    }
}

void func_1142()
{
    if (WorkModule(0x6, 0x11000002) == 0x7a)
    {
        CameraModule(0x2720, 0x7);
    }
    if (global6 == 0xe)
    {
        if (!MotionModule(0x2712))
        {
            CatchModule(0x2711);
        }
    }
    else
    {
        CatchModule(0x2711);
    }
}

int func_1143()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        StatusModule(0x2711, 0xd7);
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x33, 0x5, 0x4, 0, 0, 0, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x10, 0, 0);
    return 0;
}

void func_1144()
{
    if (!WorkModule(0x10, 0x2100000d))
    {
        if (WorkModule(0x10, 0x2100000e))
        {
            if (ControlModule(0x2713, 0x2))
            {
                WorkModule(0x2710, 0x21000005);
            }
        }
        else if (global32 < WorkModuleF(0, 0x2000022))
        {
            WorkModule(0x2710, 0x21000005);
        }
    }
}

void func_1145()
{
    if (ControlModule(0x2710, 0x2))
    {
        WorkModule(0x2710, 0x2100000e);
        ControlModule(0x271b);
    }
    else
    {
        ControlModule(0x271a);
    }
    WorkModule(0x9, 0x10000006);
    WorkModule(0x7, WorkModule(0x6, 0x120000b7), 0x10000007);
    WorkModule(0x7, 0x1, 0x11000000);
    func_1149();
    if (!StopModule(0x1))
    {
        func_1144();
    }
    global16 = func_1144;
    func_78(func_1146);
}

void func_1146()
{
    if (MotionModule(0x2712) || WorkModule(0x10, 0x2100000d) || !LinkModule(0x2, 0x3))
    {
        func_16(0xb, 0);
        return;
    }
}

void func_1147()
{
    WorkModule(0x7, WorkModule(0x6, 0x120000b7), 0x10000007);
}

void func_1148()
{
    
}

void func_1149()
{
    if (LinkModule(0x5, 0x3, WorkModule(0x6, 0x10000008)))
    {
        LinkModule(0x3, 0x3, 0x6, 0x11000004, 0x1000007, 0x21000010);
        if (WorkModule(0x10, 0x21000010) == 0x1)
        {
            func_22(0x3c, 0, 1.0f);
            LinkModule(0x7, 0x3, 0, WorkModule(0x6, 0x11000004), 0x5);
            LinkModule(0xc, 0x3);
        }
        else
        {
            WorkModule(0x2710, 0x2100000d);
            PostureModule(0x3, WorkModuleF(0, 0x1000007), WorkModuleF(0, 0x1000008), GroundModuleF(0xc));
        }
        if (!WorkModule(0x10, 0x21000011))
        {
            WorkModule(0x7, 0, 0x10000006);
        }
        WorkModule(0, WorkModuleF(0, 0x1000009) + 0, 0x1000006);
    }
}

void func_1150()
{
    FighterUtil(0x7);
}

int func_1151()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1152()
{
    func_22(0x3d, 0, 1.0f);
    func_78(func_1153);
}

void func_1153()
{
    if (MotionModule(0x2712) && global18 == 0)
    {
        func_16(0xb5, 0);
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1154()
{
    
}

void func_1155()
{
    LinkModule(0x4, 0x3, 0x7, 0);
}

int func_1156()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1157()
{
    func_22(0x40, 0, 1.0f);
    func_78(func_1158);
}

void func_1158()
{
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (MotionModule(0x2712) && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1159()
{
    
}

int func_1160()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0x1, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1161()
{
    func_22(0x3e, 0, 1.0f);
    func_78(func_1162);
}

void func_1162()
{
    if (MotionModule(0x2712))
    {
        func_16(0xb7, 0);
        return;
    }
}

void func_1163()
{
    
}

void func_1164()
{
    LinkModule(0x4, 0x3, 0x7, 0);
}

int func_1165()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1166()
{
    if (!WorkModule(0x2712, 0x2100000f))
    {
        if (WorkModule(0x6, 0x11000003) <= 0)
        {
            printf("sub_tread_fall_uniq_check FIGHTER_STATUS_TREAD_WORK_INT_RECOVERY_FRAME <= 0");
            func_40();
            WorkModule(0x2710, 0x2100000f);
            func_100(0x4);
        }
    }
}

void func_1167()
{
    func_22(0x3f, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_1166();
    }
    global16 = func_1166;
    func_78(func_1168);
}

void func_1168()
{
    if (WorkModule(0x2712, 0x2100000f))
    {
        if (func_41())
        {
            return;
        }
    }
    if (global18 == 0)
    {
        func_16(0x4d, 0);
        return;
    }
}

void func_1169()
{
    
}

void func_1170()
{
    WorkModule(0x7, WorkModule(0x6, 0x13000038), 0x11000003);
}

void func_1171()
{
    WorkModule(0xf, 0x11000003);
}

int func_1172()
{
    StatusModule(0x5, 0, 0x32, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000000, 0, 0);
    return 0;
}

void func_1173()
{
    KineticModule(0, 0xf);
    if (ItemModule(0x2, 0x2000))
    {
        if (KineticModuleF(0x2, 0x1) >= WorkModuleF(0, 0x3000003) * WorkModuleF(0, 0x200020b))
        {
            func_22(0x114, 0, 1.0f);
        }
        else
        {
            func_22(0x113, 0, 1.0f);
        }
    }
    else if (KineticModuleF(0x2, 0x1) >= WorkModuleF(0, 0x3000003) * WorkModuleF(0, 0x200020b))
    {
        func_22(0x112, 0, 1.0f);
    }
    else
    {
        func_22(0x111, 0, 1.0f);
    }
    func_78(func_1174);
}

void func_1174()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_1175()
{
    
}

int func_1176()
{
    if (ItemModule(0x11) == 0x69)
    {
        StatusModule(0x2711, 0xf8);
        return 0x1;
    }
    return 0;
}

int func_1177()
{
    if (func_1176())
    {
        return 0x1;
    }
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x7d2, 0x8000000, 0, 0x10000);
    return 0;
}

void func_1178()
{
    
}

void func_1179()
{
    
}

void func_1180()
{
    if ((global29 & 0xf) != 0)
    {
        if ((global29 & 0x1) != 0)
        {
            WorkModule(0x7, 0x119, 0x11000002);
            WorkModule(0x7, 0x123, 0x11000003);
        }
        else if ((global29 & 0x2) != 0)
        {
            WorkModule(0x7, 0x11a, 0x11000002);
            WorkModule(0x7, 0x124, 0x11000003);
            WorkModule(0, -PostureModuleF(0), 0x1000006);
        }
        else if ((global29 & 0x4) != 0)
        {
            WorkModule(0x7, 0x11b, 0x11000002);
            WorkModule(0x7, 0x125, 0x11000003);
        }
        else
        {
            WorkModule(0x7, 0x11c, 0x11000002);
            WorkModule(0x7, 0x126, 0x11000003);
        }
        WorkModule(0x11, 0x2000002e);
    }
    else if ((global29 & 0x10) != 0)
    {
        WorkModule(0x7, 0x117, 0x11000002);
        WorkModule(0x7, 0x121, 0x11000003);
    }
    else if ((global29 & 0x20) != 0)
    {
        WorkModule(0x7, 0x118, 0x11000002);
        WorkModule(0x7, 0x122, 0x11000003);
    }
    else if ((global29 & 0x40) != 0 && (ItemModule(0x4) == 0 || ItemModule(0x5, 0x8) == 0))
    {
        WorkModule(0x7, 0x11e, 0x11000002);
        WorkModule(0x7, 0x11e, 0x11000003);
    }
    else if ((global29 & 0x80) != 0)
    {
        WorkModule(0x7, 0x115, 0x11000002);
        WorkModule(0x7, 0x11f, 0x11000003);
    }
    else if ((global29 & 0x100) != 0)
    {
        WorkModule(0x7, 0x116, 0x11000002);
        WorkModule(0x7, 0x120, 0x11000003);
        WorkModule(0, -PostureModuleF(0), 0x1000006);
    }
}

void func_1181()
{
    if ((global29 & 0x15400) != 0)
    {
        if ((global29 & 0x400) != 0)
        {
            WorkModule(0x7, 0x123, 0x11000002);
            WorkModule(0x7, 0x119, 0x11000003);
        }
        else if ((global29 & 0x1000) != 0)
        {
            WorkModule(0x7, 0x124, 0x11000002);
            WorkModule(0x7, 0x11a, 0x11000003);
            WorkModule(0, -PostureModuleF(0), 0x1000006);
        }
        else if ((global29 & 0x4000) != 0)
        {
            WorkModule(0x7, 0x125, 0x11000002);
            WorkModule(0x7, 0x11b, 0x11000003);
        }
        else
        {
            WorkModule(0x7, 0x126, 0x11000002);
            WorkModule(0x7, 0x11c, 0x11000003);
        }
        WorkModule(0x11, 0x2000002e);
    }
    else if ((global29 & 0x200) != 0)
    {
        WorkModule(0x7, 0x11f, 0x11000002);
        WorkModule(0x7, 0x115, 0x11000003);
    }
    else if ((global29 & 0x800) != 0)
    {
        WorkModule(0x7, 0x120, 0x11000002);
        WorkModule(0x7, 0x116, 0x11000003);
        WorkModule(0, -PostureModuleF(0), 0x1000006);
    }
    else if ((global29 & 0x2000) != 0)
    {
        WorkModule(0x7, 0x121, 0x11000002);
        WorkModule(0x7, 0x117, 0x11000003);
    }
    else if ((global29 & 0x8000) != 0)
    {
        WorkModule(0x7, 0x122, 0x11000002);
        WorkModule(0x7, 0x118, 0x11000003);
    }
}

void func_1182()
{
    if (global5 == 0x8)
    {
        WorkModule(0x2710, 0x21000011);
        KineticModule(0, 0x7);
        KineticModule(0xb, 0);
    }
    else
    {
        WorkModule(0x2711, 0x21000011);
    }
    WorkModule(0, PostureModuleF(0), 0x1000006);
    if (WorkModule(0x6, 0x11000002) == 0)
    {
        if (global18 == 0)
        {
            func_1180();
        }
        else
        {
            func_1181();
        }
    }
    ControlModule(0x271f);
    func_75();
    func_76();
    ControlModule(0x271b);
    WorkModule(0x7, 0xffffffff, 0x11000006);
    WorkModule(0x11, 0x2100000f);
    func_1183();
    func_78(func_1185);
}

void func_1183()
{
    if (global18 != WorkModule(0x6, 0x11000006))
    {
        if (WorkModule(0x10, 0x2100000f) == 0)
        {
            WorkModule(0x7, WorkModule(0x6, 0x11000002), 0x11000004);
            WorkModule(0x7, WorkModule(0x6, 0x11000003), 0x11000002);
            WorkModule(0x7, WorkModule(0x6, 0x11000004), 0x11000003);
        }
        if (WorkModule(0x10, 0x2100000d) == 0x1)
        {
            func_23(WorkModule(0x6, 0x11000002));
        }
        else
        {
            func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
            WorkModule(0x11, 0x2100000d);
        }
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x2);
            if (WorkModule(0x10, 0x21000011) == 0)
            {
                KineticModule(0, 0xf);
            }
            WorkModule(0x2711, 0x20000003);
        }
        else
        {
            GroundModule(0x2710, 0x5);
            KineticModule(0, 0);
        }
        WorkModule(0x7, global18, 0x11000006);
        WorkModule(0x12, 0x2100000f);
    }
}

void func_1184()
{
    
}

void func_1185()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    func_1184();
    func_1183();
    if (WorkModule(0x10, 0x21000010))
    {
        func_16(0xf8);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        if (global18 == 0x2)
        {
            func_16(0xe, 0);
        }
        else
        {
            func_16(0, 0);
        }
        return;
    }
}

void func_1186()
{
    
}

void func_1187()
{
    func_1186();
    WorkModule(0x12, 0x2000002e);
    if (global18 == 0)
    {
        WorkModule(0x2711, 0x20000003);
    }
}

int func_1188()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x7d2, 0x8000000, 0, 0x10000);
    return 0;
}

void func_1189()
{
    WorkModule(0, PostureModuleF(0), 0x1000006);
    WorkModule(0x16, 0x1e000074);
    func_22(0x11d, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_1190();
    }
    global16 = func_1190;
    func_78(func_1191);
}

void func_1190()
{
    WorkModule(0x9, 0x11000005);
    if (WorkModule(0x6, 0x11000005) >= WorkModule(0x6, 0x1300000c))
    {
        WorkModule(0x17, 0x1e000074);
    }
}

void func_1191()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    func_1184();
    if (WorkModule(0x10, 0x21000010))
    {
        func_16(0xf8);
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000074) == 0x1 && (global38 & 0x1) != 0 && ControlModule(0x271c) == 0 && global32 >= WorkModuleF(0, 0x200003a) && global18 == 0)
    {
        func_16(0x8c, 0);
        return;
    }
}

void func_1192()
{
    func_1186();
}

int func_1193()
{
    if (ItemModule(0x23) == 0xb)
    {
        StatusModule(0x2711, 0xf9);
        return 0x1;
    }
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000000, 0, 0);
    return 0;
}

void func_1194()
{
    func_78(func_1195);
}

void func_1195()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0x4c, 0);
        return;
    }
    if (global18 == 0 && MotionModule(0x2712) == 0x1)
    {
        if (ItemModule(0x4))
        {
            if (ItemModule(0x11) == 0x6000001f)
            {
                func_16(0x91, 0);
            }
            else
            {
                func_16(0x8e, 0);
            }
        }
        else
        {
            func_16(0, 0);
        }
        return;
    }
}

void func_1196()
{
    
}

int func_1197()
{
    if (global18 == 0x2)
    {
        func_16(0x4c, 0);
        return 0x1;
    }
    if (global18 == 0 && global24 & 0x1)
    {
        func_16(0x91, 0);
        return 0x1;
    }
    if (ItemModule(0x4) == 0 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return 0;
}

int func_1198()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0, 0x4, 0x180, 0x40);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000010, 0, 0);
    return 0;
}

void func_1199()
{
    TurnModule(0x2710, 0x1);
    WorkModule(0x2711, 0x2100000e);
    func_78(func_1200);
}

void func_1200()
{
    if (func_1197())
    {
        return;
    }
    if (global18 == 0 && TurnModule(0) == 0)
    {
        func_16(0x8e, 0);
        return;
    }
    if (WorkModule(0x6, 0x13000121) == 0x1)
    {
        if (!WorkModule(0x10, 0x2100000e) && TurnModule(0x3))
        {
            MotionModule(0x1b, !MotionModule(0x2e));
            WorkModule(0x2710, 0x2100000e);
        }
    }
}

void func_1201()
{
    float var0;
    int var1;
    if (TurnModule(0) && TurnModule(0x1) == 0)
    {
        TurnModule(0x2711);
    }
    if (WorkModule(0x6, 0x13000121) == 0x1)
    {
        if (WorkModule(0x10, 0x2100000e))
        {
            var0 = PostureModuleF(0);
            var1 = MotionModule(0x2e);
            if (var0 == 1.0f && var1 == 0x1)
            {
                MotionModule(0x1b, 0);
            }
            else if (var0 == -1.0f && var1 == 0)
            {
                MotionModule(0x1b, 0x1);
            }
        }
    }
}

int func_1202()
{
    StatusModule(0x5, 0, 0x32, 0x1, 0, 0x1, 0, 0x4, 0x180, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000010, 0, 0);
    return 0;
}

void func_1203()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0)
    {
        return 0;
    }
    else
    {
        return WorkModuleF(0, 0x3000119);
    }
}

void func_1204()
{
    float var0;
    var0 = func_1203();
    func_22(0x128, var0, 1.0f);
    func_78(func_1205);
}

void func_1205()
{
    float var0;
    if (func_1197())
    {
        return;
    }
    if (global18 == 0)
    {
        var0 = func_88();
        if (var0 < WorkModuleF(0, 0x20001fc))
        {
            func_16(0x8e, 0);
            return;
        }
    }
}

void func_1206()
{
    float var0;
    int var1;
    if (global6 == 0x8e)
    {
        var0 = MotionModuleF(0x1);
        if (var0 >= WorkModuleF(0, 0x3000118) && var0 < WorkModuleF(0, 0x300011a))
        {
            var1 = 0x1;
        }
        else
        {
            var1 = 0;
        }
        WorkModule(0x7, var1, 0x11000002);
    }
}

int func_1207()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0, 0x4, 0x180, 0x40);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000010, 0, 0);
    return 0;
}

void func_1208()
{
    float var0;
    float var1;
    float var2;
    if (global5 != 0x8b && global5 != 0x91 && global5 != 0x8e && global5 != 0x8f && global5 != 0x90)
    {
        var0 = (float)MotionModule(0, 0x127);
        var1 = sys_40(0) * WorkModuleF(0, 0x20000a6);
        func_22(0x127, var0, var1);
    }
    else if (global5 == 0x90)
    {
        var2 = func_1203();
        MotionModule(0x1, 0x128, var2, 0, 6.0f);
    }
    func_78(func_1209);
}

void func_1209()
{
    float var0;
    if (func_1197())
    {
        return;
    }
    if (global18 == 0)
    {
        var0 = func_88();
        if (var0 >= WorkModuleF(0, 0x20001fc))
        {
            func_16(0x90, 0);
            return;
        }
        if (var0 <= WorkModuleF(0, 0x20001fd))
        {
            func_16(0x8f, 0);
            return;
        }
    }
}

void func_1210()
{
    
}

void func_1211()
{
    int var0;
    float var1;
    WorkModule(0, PostureModuleF(0) + 0, 0x1000006);
    if ((global29 & 0x1) != 0)
    {
        WorkModule(0x7, 0x12f, 0x11000002);
        WorkModule(0x2710, 0x2000002e);
    }
    else if ((global29 & 0x2) != 0)
    {
        WorkModule(0x7, 0x130, 0x11000002);
        WorkModule(0, -PostureModuleF(0) + 0, 0x1000006);
        WorkModule(0x2710, 0x2000002e);
    }
    else if ((global29 & 0x4) != 0)
    {
        WorkModule(0x7, 0x131, 0x11000002);
        WorkModule(0x2710, 0x2000002e);
    }
    else if ((global29 & 0x8) != 0)
    {
        WorkModule(0x7, 0x132, 0x11000002);
        WorkModule(0x2710, 0x2000002e);
    }
    else if ((global29 & 0x10) != 0)
    {
        WorkModule(0x7, 0x12d, 0x11000002);
    }
    else if ((global29 & 0x20) != 0)
    {
        WorkModule(0x7, 0x12e, 0x11000002);
    }
    else if ((global29 & 0x80000) != 0)
    {
        WorkModule(0x7, 0x12c, 0x11000002);
        WorkModule(0, -PostureModuleF(0) + 0, 0x1000006);
    }
    else
    {
        WorkModule(0x7, 0x12b, 0x11000002);
    }
    var0 = WorkModule(0x6, 0x11000002);
    var1 = WorkModuleF(0, 0x20000a7);
    func_22(var0, 0, var1);
    ControlModule(0x271f);
    func_75();
    func_76();
    ControlModule(0x271b);
    global24 = 0;
    global31 = 0;
    global29 = 0;
}

int func_1212()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x7d2, 0x8000000, 0, 0x10000);
    return 0;
}

void func_1213()
{
    KineticModule(0, 0xf);
    func_1211();
    func_78(func_1214);
}

void func_1214()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0 && MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_1215()
{
    if (ItemModule(0x4))
    {
        if (ItemModule(0x24) == 0x1)
        {
            ItemModule(0x8);
        }
    }
}

int func_1216()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x8000000, 0, 0);
    return 0;
}

void func_1217()
{
    func_22(0x197, 0, 1.0f);
    BattleObject(0x23);
    func_78(func_1218);
}

void func_1218()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
    if (global9 == 12.0f)
    {
        ItemModule(0x14);
    }
}

void func_1219()
{
    if (ItemModule(0x11) == 0)
    {
        BattleObject(0x24, 0);
    }
}

int func_1220()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0x782, 0x4403ea, 0x800, 0);
    return 0;
}

void func_1221()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    BattleObject(0x29);
    PostureModule(0x271b, 0);
    WorkModule(0x2710, 0x20000001);
    func_22(0x160, 0, 1.0f);
    func_78(func_1222);
}

void func_1222()
{
    
}

void func_1223()
{
    if (global6 != 0xd1)
    {
        WorkModule(0x2710, 0x2100000d);
        ItemModule(0x10, 0x1);
    }
}

int func_1224()
{
    StatusModule(0x5, 0x2, 0x1, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0x782, 0, 0x800, 0);
    return 0;
}

void func_1225()
{
    func_40();
    func_564();
    func_22(0x1b, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1226);
}

void func_1226()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_41())
    {
        return;
    }
    if (func_565())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1227()
{
    
}

int func_1228()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0x792, 0x4403ea, 0x800, 0);
    return 0;
}

void func_1229()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    BattleObject(0x29);
    WorkModule(0x2710, 0x20000001);
    func_22(0x15e, 0, 1.0f);
    WorkModule(0x2710, 0x20000065);
    func_78(func_1230);
}

void func_1230()
{
    if (MotionModule(0x2712))
    {
        BattleObject(0x30);
        CameraModule(0x2717, 0);
        func_22(0x15f, 0, 1.0f);
        callFunc3(func_1231);
        return;
    }
}

void func_1231()
{
    
}

void func_1232()
{
    CameraModule(0x2717, 0x1);
}

int func_1233()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0x822, 0x4403ea, 0x800, 0);
    return 0;
}

void func_1234()
{
    func_33();
    WorkModule(0, PostureModuleF(0), 0x1000006);
    ControlModule(0x271f);
    func_75();
    func_76();
    ControlModule(0x271b);
    DamageModule(0xb, 0x1, (float)0 + 0);
    VisibilityModule(0x2710, 0);
    MotionModule(0x4, 0);
    ItemModule(0x10, 0);
    ItemModule(0xe, 0x6a, 0, 0, 0x1);
    func_78(func_1235);
}

void func_1235()
{
    
}

void func_1236()
{
    if (global6 != 0x10e)
    {
        ItemModule(0x1d, 0);
        LinkModule(0x9, 0, 0, 0, 0, 0, 0);
        LinkModule(0x2717, 0x3);
    }
    VisibilityModule(0x2710, 0x1);
}

int func_1237()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x4, 0x1, 0, 0, 0x40, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_1238()
{
    func_40();
    func_564();
    func_22(0xd3, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1239);
}

void func_1239()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_41())
    {
        return;
    }
    if (func_565())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1240()
{
    
}

void func_1241()
{
    float var0;
    float var1;
    var0 = WorkModuleF(0, 0x1000006);
    ModelModule(0x1, 0x2, var0 + 90.0f, 0, 0, 0x1);
    var1 = WorkModuleF(0, 0x2000306) * func_13(MathF(0x4, var0 * M_PI / (float)0xb4));
    func_1318(var1, WorkModuleF(0, 0x2000307));
}

void func_1242()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000006);
    ModelModule(0x1, 0x2, var0 + 90.0f, 0, 0, 0x1);
}

void func_1243()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000006);
    ModelModule(0x1, 0x2, var0 + 90.0f, 0, 0, 0x1);
}

void func_1244()
{
    ModelModule(0x2, 0x2);
}

void func_1245()
{
    if (global18 == 0)
    {
        if (global24 & 0x200000)
        {
            func_16(0xd6, 0x1);
            return;
        }
        if (global24 & 0x100000 && ControlModule(0x271c))
        {
            func_16(0xd6, 0x1);
            return;
        }
    }
}

void func_1246()
{
    if (func_34())
    {
        if (global31 & 0x200)
        {
            func_676();
        }
    }
}

void func_1247()
{
    func_1246();
}

void func_1248()
{
    int var0;
    float var1;
    BattleObject(0x23);
    var0 = WorkModule(0x6, 0x11000007);
    if (FighterUtil(0xa))
    {
        var1 = MotionModuleF(0x9);
        func_23(var0);
        MotionModule(0x4, var1);
    }
    else
    {
        func_22(var0, 0, 1.0f);
        if (ItemModule(0x11) == 0x30)
        {
            MotionModule(0x4, 2.0f);
        }
    }
}

void func_1249()
{
    if (WorkModule(0x10, 0x2000000b))
    {
        BattleObject(0x24, 0x2);
    }
}

void func_1250()
{
    func_1249();
    if (TurnModule(0) && !TurnModule(0x1))
    {
        TurnModule(0x2711);
    }
}

int func_1251()
{
    int var0;
    if (global5 == 0xd4 || global5 == 0xd5 || global5 == 0xd9)
    {
        var0 = 0x40;
    }
    else
    {
        var0 = 0;
    }
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x1c000, 0x18, 0, var0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0x772, 0x10, 0x800, 0);
    return 0;
}

void func_1252()
{
    WorkModule(0x7, 0x155, 0x11000007);
    func_1248();
    if (!StopModule(0x1))
    {
        func_1247();
    }
    global16 = func_1247;
    func_78(func_1253);
}

int func_1253()
{
    if (WorkModule(0x10, 0x2000000b) == 0 && global18 == 0)
    {
        func_16(0, 0);
        return 0;
    }
    if (global18 == 0x2)
    {
        func_16(0xd8, 0);
        return 0;
    }
    if (global18 == 0)
    {
        if (func_88() <= WorkModuleF(0, 0x2000006))
        {
            func_16(0xd5, 0x1);
            return 0;
        }
    }
    if (global18 == 0)
    {
        if (func_88() >= WorkModuleF(0, 0x2000001))
        {
            func_16(0xd4, 0x1);
            return 0;
        }
    }
    func_1245();
    func_1005();
    return 0;
}

int func_1254()
{
    func_1249();
    return 0;
}

int func_1255()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0x772, 0x10, 0x800, 0x8000000);
    return 0;
}

void func_1256()
{
    WorkModule(0x7, 0x156, 0x11000007);
    func_1248();
    if (!StopModule(0x1))
    {
        func_1247();
    }
    global16 = func_1247;
    func_78(func_1257);
}

int func_1257()
{
    if (WorkModule(0x10, 0x2000000b) == 0 && global18 == 0)
    {
        func_16(0, 0);
        return 0;
    }
    if (global18 == 0x2)
    {
        func_16(0xd8, 0);
        return 0;
    }
    if (global18 == 0)
    {
        if (func_84() < WorkModuleF(0, 0x2000001))
        {
            func_16(0xd3, 0x1);
            return 0;
        }
        if (func_88() < 0)
        {
            func_16(0xd3, 0x1);
            return 0;
        }
    }
    func_1245();
    func_1005();
    return 0;
}

int func_1258()
{
    func_1249();
    return 0;
}

int func_1259()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0x772, 0x10, 0x800, 0);
    return 0;
}

void func_1260()
{
    WorkModule(0x7, 0x156, 0x11000007);
    func_1248();
    TurnModule(0x2710, 0x3);
    if (!StopModule(0x1))
    {
        func_1247();
    }
    global16 = func_1247;
    func_78(func_1261);
}

int func_1261()
{
    if (!WorkModule(0x10, 0x2000000b) && global18 == 0)
    {
        func_16(0, 0);
        return 0;
    }
    if (global18 == 0x2)
    {
        func_16(0xd8, 0);
        return 0;
    }
    if (!TurnModule(0) && global18 == 0)
    {
        func_16(0xd3, 0);
        return 0;
    }
    func_1245();
    func_1005();
    return 0;
}

void func_1262()
{
    WorkModule(0x9, 0x11000002);
    if (WorkModule(0x10, 0x2100000d))
    {
        if (!(global24 & 0x15))
        {
            
        }
    }
    else if (global32 < (float)0x2000022)
    {
        
    }
}

int func_1263()
{
    func_1250();
    return 0;
}

int func_1264()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0x772, 0x10, 0x800, 0);
    return 0;
}

void func_1265()
{
    WorkModule(0x7, 0x156, 0x11000007);
    func_1248();
    if (!StopModule(0x1))
    {
        func_1262();
    }
    global16 = func_1262;
    func_78(func_1266);
}

int func_1266()
{
    if (WorkModule(0x10, 0x2000000b) == 0 && global18 == 0)
    {
        func_16(0, 0);
        return 0;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x6, 0x11000002) > WorkModule(0x6, 0x1300000c))
        {
            func_16(0xd7, 0);
            return 0;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xd8, 0);
        return 0;
    }
    if (global47 >= WorkModule(0x6, 0x12000020) || global49 <= 0)
    {
        WorkModule(0x11, 0x2100000d);
    }
    func_1005();
    return 0;
}

int func_1267()
{
    func_1249();
    return 0;
}

int func_1268()
{
    StatusModule(0x5, 0x2, 0x1, 0x5, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0x772, 0x10, 0x800, 0x4);
    return 0;
}

void func_1269()
{
    WorkModule(0x7, 0x157, 0x11000007);
    func_1248();
    func_78(func_1270);
}

int func_1270()
{
    if (WorkModule(0x10, 0x2000000b) == 0)
    {
        func_16(0xe, 0);
        return 0;
    }
    if (global18 == 0)
    {
        func_16(0xd9, 0);
        return 0;
    }
    func_1005();
    return 0;
}

int func_1271()
{
    func_1249();
    return 0;
}

int func_1272()
{
    StatusModule(0x5, 0x2, 0x13, 0x5, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0x1, 0x772, 0x10, 0x800, 0);
    return 0;
}

void func_1273()
{
    WorkModule(0x7, 0x157, 0x11000007);
    func_1248();
    func_78(func_1274);
}

int func_1274()
{
    if (!WorkModule(0x10, 0x2000000b))
    {
        func_16(0xe, 0);
        return 0;
    }
    if (global18 == 0)
    {
        func_16(0xd9, 0);
        return 0;
    }
    func_1005();
    return 0;
}

int func_1275()
{
    func_1249();
    return 0;
}

int func_1276()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x1c000, 0x18, 0, 0x40);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0x772, 0x10, 0x800, 0);
    return 0;
}

void func_1277()
{
    WorkModule(0x7, 0x156, 0x11000007);
    func_1248();
    if (!StopModule(0x1))
    {
        func_1279();
    }
    global16 = func_1279;
    func_78(func_1278);
}

int func_1278()
{
    if (global18 == 0)
    {
        if (WorkModule(0x6, 0x11000002) > WorkModule(0x6, 0x12000224))
        {
            func_16(0xd3, 0);
            return 0;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xd8, 0);
        return 0;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x10, 0x2000000b) == 0)
        {
            func_16(0xd8, 0);
            return 0;
        }
    }
    func_1005();
    return 0;
}

void func_1279()
{
    WorkModule(0x9, 0x11000002);
}

int func_1280()
{
    func_1249();
    return 0;
}

void func_1281()
{
    if (global18 == 0)
    {
        GroundModule(0x2710, 0x1);
        KineticModule(0, 0x6);
    }
    else
    {
        GroundModule(0x2710, 0x5);
        KineticModule(0xc, 0);
        KineticModule(0xc, 0x1);
        KineticModule(0xc, 0x3);
        KineticModule(0xc, 0x2);
        KineticModule(0xc, 0x4);
    }
}

void func_1282()
{
    AreaModule(0x2710, 0);
    MotionModule(0x19, 0x1);
    if (global5 == 0xf)
    {
        WorkModule(0x7, 0xf, 0x11000005);
    }
    else if (global5 == 0x10)
    {
        WorkModule(0x7, 0x10, 0x11000005);
    }
    else
    {
        WorkModule(0x7, 0xe, 0x11000005);
    }
    func_1281();
}

void func_1283()
{
    if (StatusModule(0x6) == 0 && global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1281();
    }
    if (WorkModule(0x6, 0x11000002) >= WorkModule(0x6, 0x11000003))
    {
        if (global18 == 0x2)
        {
            func_16(WorkModule(0x6, 0x11000005));
            return 0x1;
        }
        else if (global18 == 0)
        {
            if (MotionModule(0x2712))
            {
                func_16(0);
                return 0x1;
            }
        }
    }
}

void func_1284()
{
    if (global18 == 0x2)
    {
        KineticModule(0xb, 0x1);
        KineticModule(0xb, 0x2);
        KineticModule(0xb, 0x4);
        KineticModule(0x8, 0x2, 1.0f, 0);
    }
}

int func_1285()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0x2, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1286()
{
    func_1282();
    func_78(func_1287);
}

void func_1287()
{
    if (func_1283())
    {
        return;
    }
}

void func_1288()
{
    func_1284();
}

int func_1289()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0x2, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1290()
{
    func_1282();
    func_78(func_1291);
}

void func_1291()
{
    if (func_1283())
    {
        return;
    }
}

void func_1292()
{
    func_1284();
}

int func_1293()
{
    StatusModule(0x5, 0, 0x32, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x8000000, 0, 0);
    return 0;
}

void func_1294()
{
    func_22(0x199, 0, 1.0f);
    func_78(func_1295);
}

void func_1295()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    if (global18 == 0x2)
    {
        func_16(0x4c, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1 || WorkModule(0x10, 0x2100000d) && WorkModule(0x10, 0x2100000e))
    {
        func_16(0, 0);
        return;
    }
}

void func_1296()
{
    
}

int func_1297()
{
    StatusModule(0x5, 0x2, 0x53, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1298()
{
    float var0;
    float var1;
    var0 = LinkModuleF(0x7, 0);
    PostureModule(0, -var0);
    PostureModule(0x2);
    func_22(0x89, 0, 1.0f);
    WorkModule(0x2710, 0x21000003);
    var1 = (float)WorkModule(0x6, 0x1200030a) + DamageModuleF(0) * WorkModuleF(0, 0x200030b);
    ControlModule(0x6, var1, WorkModuleF(0, 0x2000308), WorkModuleF(0, 0x2000309));
    func_78(func_1299);
}

void func_1299()
{
    if (ControlModuleF(0x5) <= 0)
    {
        func_16(0x43, 0);
    }
}

void func_1300()
{
    CaptureModule(0x1);
}

int func_1301()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0, 0, 0);
    return 0;
}

void func_1302()
{
    float var0;
    int var1;
    var0 = -LinkModuleF(0x7, 0);
    PostureModule(0, var0);
    PostureModule(0x2);
    var1 = CaptureModule(0x8);
    WorkModule(0x7, var1, 0x11000002);
    CaptureModule(0x9, 0);
    func_22(0x2e, 0, 1.0f);
    WorkModule(0x2710, 0x21000003);
    func_78(func_1303);
}

void func_1303()
{
    float var0;
    if (WorkModule(0x10, 0x2100000d) && !WorkModule(0x10, 0x2100000e))
    {
        var0 = (float)WorkModule(0x6, 0x12000315) + DamageModuleF(0) * WorkModuleF(0, 0x2000316);
        ControlModule(0x6, var0, WorkModuleF(0, 0x2000313), WorkModuleF(0, 0x2000314));
        WorkModule(0x2710, 0x2100000e);
    }
    if (WorkModule(0x10, 0x2100000e))
    {
        if (ControlModuleF(0x5) <= 0)
        {
            func_16(0x43, 0);
        }
    }
}

void func_1304()
{
    int var0;
    CaptureModule(0x1);
    var0 = WorkModule(0x6, 0x11000002);
    CaptureModule(0x9, var0);
}

int func_1305()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0x2, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

void func_1306()
{
    float var0;
    var0 = 6.0f;
    MotionModule(0x1, 0x19b, 0, 1.0f, var0);
    GroundModule(0x2710, 0x5);
    func_20(0x2);
    WorkModule(0x2711, 0x2000005c);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1307);
}

void func_1307()
{
    if (func_56())
    {
        return 0x1;
    }
    if (WorkModule(0x6, 0x11000002) <= 0)
    {
        func_16(0x10b, 0);
        return;
    }
}

void func_1308()
{
    
}

int func_1309()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x2, 0x1, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

void func_1310()
{
    func_40();
    WorkModule(0x17, 0x1e00003e);
    WorkModule(0x17, 0x1e00003f);
    WorkModule(0x17, 0x1e000044);
    WorkModule(0x17, 0x1e000043);
    WorkModule(0x17, 0x1e000045);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1311);
}

void func_1311()
{
    if (WorkModule(0x15, 0x1e00003e) == 0)
    {
        if (WorkModuleF(0, 0x1a) <= 0)
        {
            WorkModule(0x16, 0x1e00003e);
            WorkModule(0x16, 0x1e00003f);
            WorkModule(0x16, 0x1e000044);
            WorkModule(0x16, 0x1e000043);
            WorkModule(0x16, 0x1e000045);
        }
    }
    if (func_56())
    {
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00001b) && global18 == 0)
    {
        func_16(0x16, 0);
        return 0x1;
    }
    if (func_41())
    {
        return;
    }
}

void func_1312()
{
    
}

int func_1313()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0x2, 0, 0, 0);
    return 0;
}

void func_1314()
{
    func_40();
    func_564();
    func_22(0x19, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1315);
}

void func_1315()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_41())
    {
        return;
    }
    if (func_565())
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1316()
{
    
}

void func_1317()
{
    func_1318(WorkModuleF(0, 0x2000302), WorkModuleF(0, 0x2000303));
}

void func_1318(float arg0, float arg1)
{
    float var2;
    float var3;
    float var4;
    float var5;
    var2 = KineticModuleF(0, 0x1);
    var3 = KineticModuleF(0x1, 0x1);
    var4 = PostureModuleF(0);
    var2 = var2 * WorkModuleF(0, 0x300000e) + arg0 * var4;
    var3 = var3 * WorkModuleF(0, 0x2000024) + arg1;
    var5 = WorkModuleF(0, 0x300000f);
    if (var2 > var5)
    {
        var2 = var5;
    }
    else if (var2 < -var5)
    {
        var2 = -var5;
    }
    KineticModule(0xe, 0x1, 0, 0, var3, 0, 0, 0);
    KineticModule(0xe, 0x2, 0, var2, 0, 0, 0, 0);
    KineticModule(0xb, 0x1);
    KineticModule(0xb, 0x2);
    KineticModule(0xc, 0);
    KineticModule(0xc, 0x3);
}

int func_1319()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x8000000, 0, 0);
    return 0;
}

void func_1320()
{
    func_22(0x198, 0, 1.0f);
    BattleObject(0x23);
    if (!StopModule(0x1))
    {
        func_1322();
    }
    global16 = func_1322;
    func_78(func_1321);
}

void func_1321()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
    }
    if (WorkModule(0x10, 0x2100000f) && MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_1322()
{
    int var0;
    if (WorkModule(0x10, 0x2100000d) == 0)
    {
        return;
    }
    if (WorkModule(0x10, 0x2100000e) == 0)
    {
        MotionModule(0x4, 0);
        ItemModule(0x1d, 0);
        WorkModule(0x2710, 0x2100000e);
    }
    if (WorkModule(0x10, 0x2100000f) == 0)
    {
        var0 = ItemModule(0x1e, 0x1);
        if (var0 == 0)
        {
            BattleObject(0x62);
            MotionModule(0x4, 1.0f);
            ItemModule(0x1d, 0x1);
            WorkModule(0x2710, 0x2100000f);
        }
    }
}

void func_1323()
{
    if (ItemModule(0x11) == 0x6f)
    {
        BattleObject(0x24, 0);
    }
    if (WorkModule(0x10, 0x2100000e) == 0x1 && WorkModule(0x10, 0x2100000f) == 0)
    {
        ItemModule(0x1d, 0x2);
    }
}

void func_1324()
{
    
}

int func_1325()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (ItemModule(0x4) == 0)
    {
        if (global18 == 0x2)
        {
            func_16(0xe, 0);
            return 0x1;
        }
        else if (global18 == 0)
        {
            func_16(0, 0);
            return 0x1;
        }
    }
    return 0;
}

int func_1326()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1327()
{
    int var0;
    if (global5 == 0x8)
    {
        WorkModule(0x2710, 0x21000010);
        KineticModule(0, 0x7);
        KineticModule(0xb, 0);
    }
    else
    {
        WorkModule(0x2711, 0x21000010);
    }
    ControlModule(0x271b);
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1397();
    }
    else if (var0 == 0x24)
    {
        func_1419();
    }
    else if (var0 == 0x27)
    {
        func_1441();
    }
    else if (var0 == 0x6c)
    {
        func_1467();
    }
    else if (var0 == 0x29)
    {
        func_1397();
    }
    else if (var0 == 0x2d)
    {
        func_1489();
    }
    else if (var0 == 0x2b)
    {
        func_1397();
    }
    func_78(func_1328);
}

void func_1328()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1398())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1420())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1442())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1468())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1398())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1490())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1398())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1329()
{
    
}

int func_1330()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1331()
{
    int var0;
    if (WorkModule(0x10, 0x21000010) == 0x1)
    {
        KineticModule(0, 0x7);
        KineticModule(0xb, 0);
    }
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1399();
    }
    else if (var0 == 0x24)
    {
        func_1421();
    }
    else if (var0 == 0x27)
    {
        func_1443();
    }
    else if (var0 == 0x6c)
    {
        func_1469();
    }
    else if (var0 == 0x29)
    {
        func_1399();
    }
    else if (var0 == 0x2d)
    {
        func_1491();
    }
    else if (var0 == 0x2b)
    {
        func_1399();
    }
    func_78(func_1332);
}

void func_1332()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1400())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1422())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1444())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1470())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1400())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1492())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1400())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1333()
{
    
}

int func_1334()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1335()
{
    int var0;
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1403();
    }
    else if (var0 == 0x24)
    {
        func_1425();
    }
    else if (var0 == 0x27)
    {
        func_1447();
    }
    else if (var0 == 0x6c)
    {
        func_1473();
    }
    else if (var0 == 0x29)
    {
        func_1403();
    }
    else if (var0 == 0x2d)
    {
        func_1495();
    }
    else if (var0 == 0x2b)
    {
        func_1403();
    }
    func_78(func_1336);
}

void func_1336()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1404())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1426())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1448())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1474())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1404())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1496())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1404())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1337()
{
    
}

int func_1338()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1339()
{
    int var0;
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1401();
    }
    else if (var0 == 0x24)
    {
        func_1423();
    }
    else if (var0 == 0x27)
    {
        func_1445();
    }
    else if (var0 == 0x6c)
    {
        func_1471();
    }
    else if (var0 == 0x29)
    {
        func_1401();
    }
    else if (var0 == 0x2d)
    {
        func_1493();
    }
    else if (var0 == 0x2b)
    {
        func_1401();
    }
    func_78(func_1340);
}

void func_1340()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1402())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1424())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1446())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1472())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1402())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1494())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1402())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1341()
{
    
}

int func_1342()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1343()
{
    int var0;
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1405();
    }
    else if (var0 == 0x24)
    {
        func_1427();
    }
    else if (var0 == 0x27)
    {
        func_1449();
    }
    else if (var0 == 0x6c)
    {
        func_1475();
    }
    else if (var0 == 0x29)
    {
        func_1405();
    }
    else if (var0 == 0x2d)
    {
        func_1497();
    }
    else if (var0 == 0x2b)
    {
        func_1405();
    }
    func_78(func_1344);
}

void func_1344()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1406())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1428())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1450())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1474())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1406())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1498())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1406())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1345()
{
    
}

int func_1346()
{
    StatusModule(0x5, 0, 0x32, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1347()
{
    int var0;
    if (WorkModule(0x10, 0x21000010) == 0x1)
    {
        KineticModule(0, 0x7);
        KineticModule(0xb, 0);
    }
    func_75();
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1407();
    }
    else if (var0 == 0x24)
    {
        func_1429();
    }
    else if (var0 == 0x27)
    {
        func_1451();
    }
    else if (var0 == 0x6c)
    {
        func_1477();
    }
    else if (var0 == 0x29)
    {
        func_1407();
    }
    else if (var0 == 0x2d)
    {
        func_1499();
    }
    else if (var0 == 0x2b)
    {
        func_1407();
    }
    func_78(func_1348);
}

void func_1348()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1408())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1430())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1452())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1478())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1408())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1500())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1408())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1349()
{
    
}

int func_1350()
{
    StatusModule(0x5, 0, 0x32, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1351()
{
    int var0;
    func_75();
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1409();
    }
    else if (var0 == 0x24)
    {
        func_1431();
    }
    else if (var0 == 0x27)
    {
        func_1453();
    }
    else if (var0 == 0x6c)
    {
        func_1479();
    }
    else if (var0 == 0x29)
    {
        func_1409();
    }
    else if (var0 == 0x2d)
    {
        func_1501();
    }
    else if (var0 == 0x2b)
    {
        func_1409();
    }
    func_78(func_1352);
}

void func_1352()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1410())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1432())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1454())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1480())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1410())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1502())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1410())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1353()
{
    
}

int func_1354()
{
    int var0;
    if (ItemModule(0x11) == 0x6c)
    {
        var0 = 0x4;
    }
    else
    {
        var0 = 0;
    }
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, var0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1355()
{
    func_75();
    func_1324();
    if (global18 == 0)
    {
        func_676();
    }
    func_94();
}

void func_1356()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1393();
    }
    else if (var0 == 0x24)
    {
        func_1415();
    }
    else if (var0 == 0x27)
    {
        func_1437();
    }
    else if (var0 == 0x6c)
    {
        func_1460();
    }
    else if (var0 == 0x29)
    {
        func_1393();
    }
    else if (var0 == 0x2d)
    {
        func_1485();
    }
    else if (var0 == 0x2b)
    {
        func_1393();
    }
}

void func_1357()
{
    func_1355();
    KineticModule(0, 0x13);
    func_1356();
    func_78(func_1358);
}

void func_1358()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1394())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1416())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1438())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1461())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1394())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1486())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1394())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1359()
{
    
}

int func_1360()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1361()
{
    int var0;
    WorkModule(0x2711, 0x21000005);
    if (global32 >= (float)WorkModule(0x6, 0x12000020) || global49 <= 0)
    {
        WorkModule(0x2710, 0x2100000e);
    }
    func_75();
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1411();
    }
    else if (var0 == 0x24)
    {
        func_1433();
    }
    else if (var0 == 0x27)
    {
        func_1455();
    }
    else if (var0 == 0x6c)
    {
        func_1481();
    }
    else if (var0 == 0x29)
    {
        func_1411();
    }
    else if (var0 == 0x2d)
    {
        func_1503();
    }
    else if (var0 == 0x2b)
    {
        func_1411();
    }
    if (!StopModule(0x1))
    {
        func_1363();
    }
    global16 = func_1363;
    func_78(func_1362);
}

void func_1362()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1412())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1434())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1456())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1482())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1412())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1504())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1412())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1363()
{
    func_547(0x2100000e);
}

void func_1364()
{
    
}

int func_1365()
{
    int var0;
    if (ItemModule(0x11) == 0x6c)
    {
        var0 = 0x4;
    }
    else
    {
        var0 = 0;
    }
    StatusModule(0x5, 0x2, 0x1, 0x5, var0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1366()
{
    int var0;
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1395();
    }
    else if (var0 == 0x24)
    {
        func_1417();
    }
    else if (var0 == 0x27)
    {
        func_1439();
    }
    else if (var0 == 0x6c)
    {
        func_1462();
    }
    else if (var0 == 0x29)
    {
        func_1395();
    }
    else if (var0 == 0x2d)
    {
        func_1487();
    }
    else if (var0 == 0x2b)
    {
        func_1395();
    }
    func_78(func_1367);
}

void func_1367()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1396())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1418())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1440())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1463())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1396())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1488())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1396())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1368()
{
    
}

int func_1369()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0x68020, 0x1fff8, 0x3c0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x1, 0x8000010, 0x4000, 0);
    return 0;
}

void func_1370()
{
    int var0;
    WorkModule(0x2711, 0x20000003);
    func_1324();
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        func_1413();
    }
    else if (var0 == 0x24)
    {
        func_1435();
    }
    else if (var0 == 0x27)
    {
        func_1457();
    }
    else if (var0 == 0x6c)
    {
        func_1483();
    }
    else if (var0 == 0x29)
    {
        func_1413();
    }
    else if (var0 == 0x2d)
    {
        func_1505();
    }
    else if (var0 == 0x2b)
    {
        func_1413();
    }
    func_78(func_1371);
}

void func_1371()
{
    int var0;
    if (func_1325())
    {
        return;
    }
    var0 = ItemModule(0x11);
    if (var0 == 0x25)
    {
        if (func_1414())
        {
            return;
        }
    }
    else if (var0 == 0x24)
    {
        if (func_1436())
        {
            return;
        }
    }
    else if (var0 == 0x27)
    {
        if (func_1458())
        {
            return;
        }
    }
    else if (var0 == 0x6c)
    {
        if (func_1484())
        {
            return;
        }
    }
    else if (var0 == 0x29)
    {
        if (func_1414())
        {
            return;
        }
    }
    else if (var0 == 0x2d)
    {
        if (func_1506())
        {
            return;
        }
    }
    else if (var0 == 0x2b)
    {
        if (func_1414())
        {
            return;
        }
    }
    if (global3 == 0)
    {
        func_1541();
    }
    func_1542();
}

void func_1372()
{
    
}

void func_1373()
{
    WorkModule(0x2711, 0x2100000f);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008b);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e00002d);
    WorkModule(0x16, 0x1e000088);
    WorkModule(0x16, 0x1e000031);
    WorkModule(0x16, 0x1e000089);
    WorkModule(0x16, 0x1e000084);
    WorkModule(0x16, 0x1e000086);
}

int func_1374()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00002d) && WorkModule(0x10, 0x2100000f) && global24 & 0x20000)
    {
        func_16(0x3, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000088) && global24 & 0x20000)
    {
        var0 = WorkModule(0x6, 0x11000008);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000031) && WorkModule(0x10, 0x2100000f) && global24 & 0x80000)
    {
        func_16(0x7, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000089) && global24 & 0x80000)
    {
        var0 = WorkModule(0x6, 0x11000009);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000084) && func_88() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000004);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000086) && func_89() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000005);
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1375()
{
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008b);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e00002d);
    WorkModule(0x16, 0x1e000088);
    WorkModule(0x16, 0x1e000083);
}

int func_1376()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00002d) && WorkModule(0x10, 0x2100000f) && global24 & 0x20000)
    {
        func_16(0x3, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000088) && global24 & 0x20000)
    {
        var0 = WorkModule(0x6, 0x11000008);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (func_84() < WorkModuleF(0, 0x2000001) && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000006);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (func_88() < 0 && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000006);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000083) && func_88() < WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1377()
{
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008b);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e000031);
    WorkModule(0x16, 0x1e000089);
    WorkModule(0x16, 0x1e000083);
}

int func_1378()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000031) && WorkModule(0x10, 0x2100000f) && global24 & 0x80000)
    {
        func_16(0x7, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000089) && global24 & 0x80000)
    {
        var0 = WorkModule(0x6, 0x11000009);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (func_84() < WorkModuleF(0, 0x2000001) && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000007);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (func_89() < 0 && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000007);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000083) && func_89() < WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1379()
{
    func_22(0x167, 0, 1.0f);
    MotionModule(0x30);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008b);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e000083);
    WorkModule(0x16, 0x1e000084);
    WorkModule(0x16, 0x1e000086);
}

int func_1380()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000084) && func_88() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000004);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000086) && func_89() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000005);
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1381()
{
    func_22(0x16c, 0, 1.0f);
    MotionModule(0x30);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008b);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e000083);
    WorkModule(0x16, 0x1e000084);
    WorkModule(0x16, 0x1e000086);
}

int func_1382()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000083) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000084) && func_88() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000004);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000086) && func_89() >= WorkModuleF(0, 0x2000001))
    {
        var0 = WorkModule(0x6, 0x11000005);
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1383()
{
    float var0;
    var0 = func_88();
    if (var0 < 0)
    {
        TurnModule(0x2710, 0x2, 0);
        PostureModule(0x271c);
    }
    if (WorkModule(0x10, 0x21000010) == 0)
    {
        KineticModule(0, 0x1c);
    }
    func_22(0x168, 0, 1.0f);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e000083);
}

int func_1384()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (MotionModule(0x2712) && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000006);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000083) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0);
        return 0x1;
    }
    return 0;
}

void func_1385()
{
    KineticModule(0, 0x1d);
    func_22(0x16d, 0, 1.0f);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008c);
    WorkModule(0x16, 0x1e00008d);
    WorkModule(0x16, 0x1e000083);
}

int func_1386()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (MotionModule(0x2712) && GroundModuleF(0) < 1.0f)
    {
        var0 = WorkModule(0x6, 0x11000007);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
    {
        var0 = WorkModule(0x6, 0x1100000c);
        func_16(var0, 0x1);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000083) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0);
        return 0x1;
    }
    return 0;
}

void func_1387()
{
    func_22(0x16e, 0, 1.0f);
    WorkModule(0x16, 0x1e00008a);
    WorkModule(0x16, 0x1e00008d);
}

int func_1388()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e00008d) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x1100000b);
        func_16(var0, 0);
        return 0x1;
    }
    return 0;
}

void func_1389()
{
    func_22(0x16f, 0, 1.0f);
    func_1373();
    WorkModule(0x16, 0x1e000083);
}

int func_1390()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008a) && global18 == 0x2)
    {
        var0 = WorkModule(0x6, 0x1100000a);
        func_16(var0, 0);
        return 0x1;
    }
    if (MotionModuleF(0x1) > WorkModuleF(0, 0x3000028))
    {
        if (WorkModule(0x15, 0x1e00008b) && WorkModule(0x10, 0x2100000d))
        {
            var0 = WorkModule(0x6, 0x1100000a);
            func_16(var0, 0);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e00008c) && global24 & 0x200000)
        {
            var0 = WorkModule(0x6, 0x1100000c);
            func_16(var0, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e00008d) && global24 & 0x100000 && ControlModule(0x271c))
        {
            var0 = WorkModule(0x6, 0x1100000c);
            func_16(var0, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e00002d) && WorkModule(0x10, 0x2100000f) && global24 & 0x20000)
        {
            func_16(0x3, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000088) && global24 & 0x20000)
        {
            var0 = WorkModule(0x6, 0x11000008);
            func_16(var0, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000031) && WorkModule(0x10, 0x2100000f) && global24 & 0x80000)
        {
            func_16(0x7, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000089) && global24 & 0x80000)
        {
            var0 = WorkModule(0x6, 0x11000009);
            func_16(var0, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000084) && func_88() >= WorkModuleF(0, 0x2000001))
        {
            var0 = WorkModule(0x6, 0x11000004);
            func_16(var0, 0x1);
            return 0x1;
        }
        if (WorkModule(0x15, 0x1e000086) && func_89() >= WorkModuleF(0, 0x2000001))
        {
            var0 = WorkModule(0x6, 0x11000005);
            func_16(var0, 0x1);
            return 0x1;
        }
    }
    if (WorkModule(0x15, 0x1e000083) && MotionModule(0x2712))
    {
        var0 = WorkModule(0x6, 0x11000003);
        func_16(var0, 0);
        return 0x1;
    }
    return 0;
}

void func_1391()
{
    WorkModule(0x16, 0x1e00008f);
}

int func_1392()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008f) && global18 == 0)
    {
        var0 = WorkModule(0x6, 0x1100000d);
        func_16(var0, 0);
        return 0x1;
    }
    return 0;
}

void func_1393()
{
    func_1391();
}

int func_1394()
{
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1395()
{
    func_1391();
}

int func_1396()
{
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1397()
{
    WorkModule(0x16, 0x1e000000);
    func_1373();
}

int func_1398()
{
    if (WorkModule(0x15, 0x1e000000) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return func_1374();
}

void func_1399()
{
    WorkModule(0x16, 0x1e00003c);
    func_1375();
}

int func_1400()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1376();
}

void func_1401()
{
    WorkModule(0x16, 0x1e00003c);
    func_1377();
}

int func_1402()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1378();
}

void func_1403()
{
    func_1379();
}

int func_1404()
{
    return func_1380();
}

void func_1405()
{
    func_1381();
}

int func_1406()
{
    return func_1382();
}

void func_1407()
{
    func_1383();
}

int func_1408()
{
    return func_1384();
}

void func_1409()
{
    func_1385();
}

int func_1410()
{
    return func_1386();
}

void func_1411()
{
    func_1387();
}

int func_1412()
{
    return func_1388();
}

void func_1413()
{
    func_1389();
}

int func_1414()
{
    return func_1390();
}

void func_1415()
{
    func_1391();
}

int func_1416()
{
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1417()
{
    func_1391();
}

int func_1418()
{
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1419()
{
    WorkModule(0x16, 0x1e000000);
    func_1373();
}

int func_1420()
{
    if (WorkModule(0x15, 0x1e000000) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return func_1374();
}

void func_1421()
{
    WorkModule(0x16, 0x1e00003c);
    func_1375();
}

int func_1422()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1376();
}

void func_1423()
{
    WorkModule(0x16, 0x1e00003c);
    func_1377();
}

int func_1424()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1378();
}

void func_1425()
{
    func_1379();
}

int func_1426()
{
    return func_1380();
}

void func_1427()
{
    func_1381();
}

int func_1428()
{
    return func_1382();
}

void func_1429()
{
    func_1383();
}

int func_1430()
{
    return func_1384();
}

void func_1431()
{
    func_1385();
}

int func_1432()
{
    return func_1386();
}

void func_1433()
{
    func_1387();
}

int func_1434()
{
    return func_1388();
}

void func_1435()
{
    func_1389();
}

int func_1436()
{
    return func_1390();
}

void func_1437()
{
    WorkModule(0x16, 0x1e000002);
    func_1391();
}

int func_1438()
{
    if (WorkModule(0x15, 0x1e000002) && MotionModule(0x2712) && WorkModule(0x6, 0x1100000e) >= 0x3)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1439()
{
    WorkModule(0x16, 0x1e000002);
    func_1391();
}

int func_1440()
{
    if (WorkModule(0x15, 0x1e000002) && MotionModule(0x2712) && WorkModule(0x6, 0x1100000e) >= 0x3)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1441()
{
    WorkModule(0x16, 0x1e000000);
    func_1373();
}

int func_1442()
{
    if (WorkModule(0x15, 0x1e000000) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x3 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return func_1374();
}

void func_1443()
{
    WorkModule(0x16, 0x1e00003c);
    func_1375();
}

int func_1444()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x3 && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1376();
}

void func_1445()
{
    WorkModule(0x16, 0x1e00003c);
    func_1377();
}

int func_1446()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x3 && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1378();
}

void func_1447()
{
    func_1379();
}

int func_1448()
{
    return func_1380();
}

void func_1449()
{
    func_1381();
}

int func_1450()
{
    return func_1382();
}

void func_1451()
{
    func_1383();
}

int func_1452()
{
    return func_1384();
}

void func_1453()
{
    func_1385();
}

int func_1454()
{
    return func_1386();
}

void func_1455()
{
    func_1387();
}

int func_1456()
{
    return func_1388();
}

void func_1457()
{
    func_1389();
}

int func_1458()
{
    return func_1390();
}

int func_1459()
{
    if (global38 & 0x1)
    {
        func_16(0xfb, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1460()
{
    func_1391();
}

int func_1461()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_1459())
    {
        return 0x1;
    }
    return func_1392();
}

void func_1462()
{
    func_1391();
}

int func_1463()
{
    if (func_56())
    {
        return 0x1;
    }
    if (func_1459())
    {
        return 0x1;
    }
    return func_1392();
}

void func_1464()
{
    WorkModule(0x17, 0x1e000089);
}

void func_1465()
{
    WorkModule(0x16, 0x1e00008e);
}

int func_1466()
{
    int var0;
    if (WorkModule(0x15, 0x1e00008e) && func_89() >= WorkModuleF(0, 0x2000007) && global24 & 0x80000)
    {
        if (ControlModule(0x2712, 0x3))
        {
            var0 = WorkModule(0x6, 0x11000009);
        }
        else
        {
            var0 = WorkModule(0x6, 0x11000008);
        }
        func_16(var0, 0x1);
        return 0x1;
    }
    return 0;
}

void func_1467()
{
    WorkModule(0x16, 0x1e000000);
    func_1373();
    func_1464();
    func_1465();
}

int func_1468()
{
    if (func_1459())
    {
        return 0x1;
    }
    if (func_1374())
    {
        return 0x1;
    }
    return func_1466();
}

void func_1469()
{
    WorkModule(0x16, 0x1e00003c);
    func_1375();
    func_1464();
    func_1465();
}

int func_1470()
{
    if (func_1459())
    {
        return 0x1;
    }
    if (func_1376())
    {
        return 0x1;
    }
    return func_1466();
}

void func_1471()
{
    WorkModule(0x16, 0x1e00003c);
    func_1377();
    func_1464();
    func_1465();
}

int func_1472()
{
    if (func_1459())
    {
        return 0x1;
    }
    if (func_1378())
    {
        return 0x1;
    }
    return func_1466();
}

void func_1473()
{
    func_1379();
    func_1464();
}

int func_1474()
{
    if (func_1459())
    {
        return 0x1;
    }
    return func_1380();
}

void func_1475()
{
    func_1381();
    func_1464();
}

int func_1476()
{
    if (func_1459())
    {
        return 0x1;
    }
    return func_1382();
}

void func_1477()
{
    func_1383();
    func_1464();
}

int func_1478()
{
    if (func_1459())
    {
        return 0x1;
    }
    return func_1384();
}

void func_1479()
{
    func_1385();
    func_1464();
}

int func_1480()
{
    if (func_1459())
    {
        return 0x1;
    }
    return func_1386();
}

void func_1481()
{
    func_1387();
}

int func_1482()
{
    if (func_1459())
    {
        return 0x1;
    }
    return func_1388();
}

void func_1483()
{
    func_1389();
    func_1464();
    func_1465();
}

int func_1484()
{
    if (func_1459())
    {
        return 0x1;
    }
    if (func_1390())
    {
        return 0x1;
    }
    if (MotionModuleF(0x1) > WorkModuleF(0, 0x3000028))
    {
        return func_1466();
    }
    return 0;
}

void func_1485()
{
    WorkModule(0x16, 0x1e000002);
    func_1391();
}

int func_1486()
{
    if (WorkModule(0x15, 0x1e000002) && MotionModule(0x2712) && WorkModule(0x6, 0x1100000e) >= 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1487()
{
    WorkModule(0x16, 0x1e000002);
    func_1391();
}

int func_1488()
{
    if (WorkModule(0x15, 0x1e000002) && MotionModule(0x2712) && WorkModule(0x6, 0x1100000e) >= 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return func_1392();
}

void func_1489()
{
    WorkModule(0x16, 0x1e000000);
    func_1373();
}

int func_1490()
{
    if (WorkModule(0x15, 0x1e000000) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x2 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return func_1374();
}

void func_1491()
{
    WorkModule(0x16, 0x1e00003c);
    func_1375();
}

int func_1492()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x2 && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1376();
}

void func_1493()
{
    WorkModule(0x16, 0x1e00003c);
    func_1377();
}

int func_1494()
{
    if (WorkModule(0x15, 0x1e00003c) && MotionModule(0x1a, 0x1) && WorkModule(0x6, 0x1100000e) >= 0x2 && global18 == 0)
    {
        func_16(0x1, 0);
        return 0x1;
    }
    return func_1378();
}

void func_1495()
{
    func_1379();
}

int func_1496()
{
    return func_1380();
}

void func_1497()
{
    func_1381();
}

int func_1498()
{
    return func_1382();
}

void func_1499()
{
    func_1383();
}

int func_1500()
{
    return func_1384();
}

void func_1501()
{
    func_1385();
}

int func_1502()
{
    return func_1386();
}

void func_1503()
{
    func_1387();
}

int func_1504()
{
    return func_1388();
}

void func_1505()
{
    func_1389();
}

int func_1506()
{
    return func_1390();
}

int func_1507()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0x1, 0x84403ea, 0, 0);
    return 0;
}

void func_1508()
{
    KineticModule(0x2716, 0);
    KineticModule(0x2716, 0x1);
    KineticModule(0x2716, 0x2);
    KineticModule(0x2716, 0x3);
    ItemModule(0x12, 0x2);
    EffectModule(0x2732, 0, 0, 10.0f, 10.0f, 0, 0, 0, 0x1, 0x3);
    HitModule(0x2710, 0x2);
    func_1511();
    if (!StopModule(0x1))
    {
        func_1510();
    }
    global16 = func_1510;
    func_78(func_1509);
}

void func_1509()
{
    int var0;
    if (StatusModule(0x6) == 0 && global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1511();
    }
    var0 = ItemModule(0x1e, 0x1);
    if (var0 == 0x1)
    {
        EffectModule(0x2733, 0x1e, 0x1);
        BattleObject(0x53);
        if (global18 == 0)
        {
            func_16(0x98, 0);
        }
        else
        {
            func_16(0xa1, 0);
        }
    }
}

void func_1510()
{
    WorkModule(0x9, 0x11000002);
}

void func_1511()
{
    if (global18 == 0)
    {
        GroundModule(0x2710, 0x1);
    }
    else
    {
        GroundModule(0x2710, 0x5);
    }
    if (WorkModule(0x2712, 0x2100000d) == 0)
    {
        func_22(0x18e, 0, 1.0f);
        WorkModule(0x2710, 0x2100000d);
    }
}

void func_1512()
{
    int var0;
    KineticModule(0x2715, 0);
    KineticModule(0x2715, 0x1);
    KineticModule(0x2715, 0x2);
    KineticModule(0x2715, 0x3);
    var0 = 0;
    if (ItemModule(0x4) == 0x1)
    {
        ItemModule(0x1b);
        var0 = ItemModule(0x1e, 0x1);
    }
    if (var0 == 0)
    {
        EffectModule(0x2733, 0x1e, 0x1);
        BattleObject(0x53);
    }
}

void func_1513()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x17e2, 0x80003e2, 0x4000, 0x8000);
}

void func_1514()
{
    HitModule(0x2710, 0x1);
    AreaModule(0x2710, 0);
    KineticModule(0x3);
    ItemModule(0x13, 0);
    func_78(func_1515);
}

void func_1515()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1516(0x191, 0x194, 0x2100000d);
    }
    if (WorkModule(0x10, 0x2100000e) && !WorkModule(0x10, 0x2100000f))
    {
        ItemModule(0xb);
        ItemModule(0x13, 0x1);
        WorkModule(0x2710, 0x2100000f);
        WorkModule(0x7, 0, 0x11000002);
        if (!StopModule(0x1))
        {
            func_1521();
        }
        global16 = func_1521;
        BattleObject(0x55, 0x1, 0x1c);
    }
    if (MotionModule(0x2712))
    {
        func_16(0xfc, 0);
        return 0x1;
    }
}

void func_1516(int arg0, int arg1, int arg2)
{
    if (global18 == 0)
    {
        KineticModule(0, 0xf);
        GroundModule(0x2710, 0x1);
        if (WorkModule(0x2712, arg2))
        {
            func_23(arg0);
        }
        else
        {
            func_22(arg0, 0, 1.0f);
            WorkModule(0x2710, arg2);
        }
    }
    else
    {
        KineticModule(0, 0x11);
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x2712, arg2))
        {
            func_23(arg1);
        }
        else
        {
            func_22(arg1, 0, 1.0f);
            WorkModule(0x2710, arg2);
        }
    }
}

void func_1517()
{
    
}

void func_1518()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x20);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x7e2, 0x80003e2, 0x4000, 0);
}

void func_1519()
{
    WorkModule(0x2711, 0x2100000d);
    AreaModule(0x2710, 0);
    func_1516(0x192, 0x195, 0x2100000d);
    if (!StopModule(0x1))
    {
        func_1521();
    }
    global16 = func_1521;
    func_78(func_1520);
}

void func_1520()
{
    if (StatusModule(0x6) == 0 && global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1516(0x192, 0x195, 0x2100000d);
    }
    if (WorkModule(0x6, 0x11000002) >= WorkModule(0x6, 0x1200030e))
    {
        func_16(0xfd, 0);
        return 0x1;
    }
}

void func_1521()
{
    WorkModule(0x9, 0x11000002);
}

void func_1522()
{
    
}

void func_1523()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x20);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x80003e2, 0x4000, 0);
}

void func_1524()
{
    WorkModule(0x2711, 0x2100000d);
    AreaModule(0x2710, 0);
    ItemModule(0x13, 0x2);
    func_78(func_1525);
}

void func_1525()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1516(0x193, 0x196, 0x2100000d);
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
}

void func_1526()
{
    ItemModule(0x10, 0);
}

int func_1527(int arg0)
{
    return func_1528(arg0) == 0x1 || func_1529(arg0) == 0x1;
}

int func_1528(int arg0)
{
    return arg0 == WorkModule(0x6, 0x11000003) || arg0 == WorkModule(0x6, 0x11000004) || arg0 == WorkModule(0x6, 0x11000006) || arg0 == WorkModule(0x6, 0x11000005) || arg0 == WorkModule(0x6, 0x11000007) || arg0 == WorkModule(0x6, 0x11000008) || arg0 == WorkModule(0x6, 0x11000009) || arg0 == WorkModule(0x6, 0x1100000c) || arg0 == WorkModule(0x6, 0x1100000d);
}

int func_1529(int arg0)
{
    return arg0 == WorkModule(0x6, 0x1100000a) || arg0 == WorkModule(0x6, 0x1100000b);
}

void func_1530(int arg0, int arg1)
{
    int var2;
    int var3;
    int var4;
    float var5;
    float var6;
    int var7;
    float var8;
    float var9;
    var2 = global4;
    var3 = global5;
    if (var2 == WorkModule(0x6, 0x11000003) || var2 == WorkModule(0x6, 0x1100000d))
    {
        var4 = 0;
        var5 = 0;
        var6 = 1.0f;
        if (func_1529(var3) == 0x1)
        {
            var5 = MotionModuleF(0x1);
            var6 = MotionModuleF(0x9);
            var4 = 0x1;
        }
        var7 = 0x163;
        func_22(var7, 0, 1.0f);
        if (MotionModule(0x15, 0x1) == 0xffffffff)
        {
            if (var4 == 0x1)
            {
                MotionModule(0x17, 0x1, arg0, 0, var5, var6, 0x1);
            }
            else
            {
                MotionModule(0x17, 0x1, arg0, 0, var5, var6);
            }
        }
    }
    else if (var2 == WorkModule(0x6, 0x11000004))
    {
        var8 = sys_40(0x2);
        var9 = WorkModuleF(0, 0x3000040);
        func_762(var9, 0xc, 0x1000006, var8, 0x1000007, 0);
        func_763(0x166, 0x165, 0x164, 0x1000006, var8, 0x1000007);
    }
    else if (var2 == WorkModule(0x6, 0x11000005))
    {
        var8 = sys_40(0x2);
        var9 = WorkModuleF(0, 0x3000040) * WorkModuleF(0, 0x2000208);
        func_762(var9, 0xc, 0x1000006, var8, 0x1000007, 0x1);
        func_763(0x16b, 0x16a, 0x169, 0x1000006, var8, 0x1000007);
    }
    else if (func_1529(var2) == 0x1)
    {
        var4 = 0;
        var5 = 0;
        var6 = 1.0f;
        if (func_1528(var3) == 0x1)
        {
            var5 = WorkModuleF(0, 0x1000006);
            if (var5 != -1.0f)
            {
                var6 = WorkModuleF(0, 0x1000007);
                var4 = 0x1;
            }
            else
            {
                var5 = 0;
            }
        }
        if (MotionModule(0x15, 0x1) != 0xffffffff)
        {
            MotionModule(0x19, 0x1);
        }
        if (var4 == 0x1)
        {
            MotionModule(0x3, arg1, var5, var6);
        }
        else
        {
            MotionModule(0x1, arg1, var5, var6);
        }
    }
}

void func_1531(int arg0, int arg1)
{
    int var2;
    int var3;
    int var4;
    float var5;
    float var6;
    float var7;
    float var8;
    var2 = global4;
    var3 = global5;
    if (var2 == WorkModule(0x6, 0x11000003) || var2 == WorkModule(0x6, 0x1100000d))
    {
        var4 = 0;
        var5 = 0;
        var6 = 1.0f;
        if (func_1529(var3) == 0x1)
        {
            var5 = MotionModuleF(0x1);
            var6 = MotionModuleF(0x9);
            var4 = 0x1;
        }
        if (var4 == 0x1)
        {
            MotionModule(0x3, arg0, var5, var6);
        }
        else
        {
            MotionModule(0x1, arg0, var5, var6);
        }
    }
    else if (var2 == WorkModule(0x6, 0x11000004))
    {
        var7 = sys_40(0x2);
        var8 = WorkModuleF(0, 0x3000040);
        func_762(var8, 0xc, 0x1000006, var7, 0x1000007, 0);
        func_763(0x166, 0x165, 0x164, 0x1000006, var7, 0x1000007);
    }
    else if (var2 == WorkModule(0x6, 0x11000005))
    {
        var7 = sys_40(0x2);
        var8 = WorkModuleF(0, 0x3000040) * WorkModuleF(0, 0x2000208);
        func_762(var8, 0xc, 0x1000006, var7, 0x1000007, 0x1);
        func_763(0x16b, 0x16a, 0x169, 0x1000006, var7, 0x1000007);
    }
    else if (func_1529(var2) == 0x1)
    {
        var4 = 0;
        var5 = 0;
        var6 = 1.0f;
        if (func_1528(var3) == 0x1)
        {
            var5 = MotionModuleF(0x1);
            var6 = MotionModuleF(0x9);
            var4 = 0x1;
        }
        if (var4 == 0x1)
        {
            MotionModule(0x3, arg1, var5, var6);
        }
        else
        {
            MotionModule(0x1, arg1, var5, var6);
        }
    }
}

void func_1532()
{
    int var0;
    float var1;
    float var2;
    float var3;
    var0 = global4;
    if (var0 == WorkModule(0x6, 0x11000004))
    {
        var1 = sys_40(0x2);
        func_774(WorkModuleF(0, 0x1000006), WorkModuleF(0, 0x3000040), WorkModuleF(0, 0x300003e), WorkModuleF(0, 0x300003f), WorkModuleF(0, 0x2000002), 0x1000006, var1, 0x1);
        func_773(0x166, 0x165, 0x164, 0x1000006, var1, 0x1000007);
    }
    else if (var0 == WorkModule(0x6, 0x11000005))
    {
        var1 = sys_40(0x2);
        func_774(WorkModuleF(0, 0x1000006), WorkModuleF(0, 0x3000040) * WorkModuleF(0, 0x2000208), WorkModuleF(0, 0x300003e), WorkModuleF(0, 0x300003f), WorkModuleF(0, 0x2000002), 0x1000006, var1, 0x1);
        func_773(0x16b, 0x16a, 0x169, 0x1000006, var1, 0x1000007);
    }
    else if (var0 == WorkModule(0x6, 0x11000006) || var0 == WorkModule(0x6, 0x11000007))
    {
        var2 = 0.0010000000474974513f;
        var3 = KineticModuleF(0, 0x1);
        if (func_13(var3) <= var2)
        {
            MotionModule(0x4, 1.0f);
        }
    }
}

void func_1533(int arg0)
{
    float var1;
    float var2;
    if (func_1527(arg0) == 0x1)
    {
        var1 = -1.0f;
        if (MotionModule(0x15, 0x1) != 0xffffffff)
        {
            var1 = MotionModuleF(0xd, 0x1);
            var2 = MotionModuleF(0xe, 0x1);
            WorkModule(0, var2 + 0, 0x1000007);
        }
        WorkModule(0, var1 + 0, 0x1000006);
        if (func_1529(arg0) == 0x1)
        {
            if (MotionModule(0x15, 0x1) != 0xffffffff)
            {
                MotionModule(0x19, 0x1);
            }
        }
        WorkModule(0x7, 0x3, 0x11000000);
        if (WorkModule(0x10, 0x2000004c))
        {
            WorkModule(0x2710, 0x21000005);
        }
    }
    else
    {
        if (MotionModule(0x15, 0x1) != 0xffffffff)
        {
            MotionModule(0x19, 0x1);
        }
        ItemModule(0x1b);
    }
}

void func_1534(int arg0)
{
    float var1;
    if (func_1527(arg0) == 0x1)
    {
        var1 = -1.0f;
        WorkModule(0, var1 + 0, 0x1000006);
        WorkModule(0x7, 0x3, 0x11000000);
        if (WorkModule(0x10, 0x2000004c))
        {
            WorkModule(0x2710, 0x21000005);
        }
    }
    else
    {
        if (MotionModule(0x15, 0x1) != 0xffffffff)
        {
            MotionModule(0x19, 0x1);
        }
        ItemModule(0x1b);
    }
}

void func_1535()
{
    int var0;
    var0 = ItemModule(0x11);
    WorkModule(0x7, var0, 0x11000002);
    if (var0 == 0x25)
    {
        func_1544();
    }
    else if (var0 == 0x27)
    {
        func_1556();
    }
    else if (var0 == 0x24)
    {
        func_1549();
    }
    else if (var0 == 0x6c)
    {
        func_1567();
    }
    else if (var0 == 0x29)
    {
        func_1572();
    }
    else if (var0 == 0x2d)
    {
        func_1573();
    }
    else if (var0 == 0x2b)
    {
        func_1582();
    }
}

void func_1536()
{
    WorkModule(0x7, 0x98, 0x11000003);
    WorkModule(0x7, 0x99, 0x11000004);
    WorkModule(0x7, 0x9b, 0x11000005);
    WorkModule(0x7, 0x9a, 0x11000006);
    WorkModule(0x7, 0x9c, 0x11000007);
    WorkModule(0x7, 0x9d, 0x11000008);
    WorkModule(0x7, 0x9e, 0x11000009);
    WorkModule(0x7, 0xa1, 0x1100000a);
    WorkModule(0x7, 0xa0, 0x1100000b);
    WorkModule(0x7, 0x9f, 0x1100000c);
    WorkModule(0x7, 0xa2, 0x1100000d);
}

void func_1537()
{
    func_1536();
    func_1535();
}

void func_1538()
{
    BattleObject(0x23);
}

void func_1539(int arg0)
{
    BattleObject(0x24, arg0);
}

void func_1540()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0x25)
    {
        func_1545();
    }
    else if (var0 == 0x27)
    {
        func_1557();
    }
    else if (var0 == 0x24)
    {
        func_1550();
    }
    else if (var0 == 0x6c)
    {
        func_1568();
    }
    else if (var0 == 0x29)
    {
        func_1545();
    }
    else if (var0 == 0x2d)
    {
        func_1574();
    }
    else if (var0 == 0x2b)
    {
        func_1545();
    }
}

void func_1541()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0x25)
    {
        func_1546();
    }
    else if (var0 == 0x27)
    {
        func_1558();
    }
    else if (var0 == 0x24)
    {
        func_1551();
    }
    else if (var0 == 0x6c)
    {
        func_1569();
    }
    else if (var0 == 0x29)
    {
        func_1546();
    }
    else if (var0 == 0x2d)
    {
        func_1575();
    }
    else if (var0 == 0x2b)
    {
        func_1546();
    }
}

void func_1542()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0x25)
    {
        func_1547();
    }
    else if (var0 == 0x27)
    {
        func_1559();
    }
    else if (var0 == 0x24)
    {
        func_1552();
    }
    else if (var0 == 0x6c)
    {
        func_1570();
    }
    else if (var0 == 0x29)
    {
        func_1547();
    }
    else if (var0 == 0x2d)
    {
        func_1576();
    }
    else if (var0 == 0x2b)
    {
        func_1547();
    }
    if (global18 == 0)
    {
        if (GroundModule(0xd) == 0x1)
        {
            if (global31 & 0x200)
            {
                WorkModule(0x2710, 0x2100000d);
            }
        }
    }
}

void func_1543()
{
    int var0;
    int var1;
    var0 = global6;
    var1 = WorkModule(0x6, 0x11000002);
    if (var1 == 0x25)
    {
        func_1548(var0);
    }
    else if (var1 == 0x27)
    {
        func_1560(var0);
    }
    else if (var1 == 0x24)
    {
        func_1553(var0);
    }
    else if (var1 == 0x6c)
    {
        func_1571(var0);
    }
    else if (var1 == 0x29)
    {
        func_1548(var0);
    }
    else if (var1 == 0x2d)
    {
        func_1577(var0);
    }
    else if (var1 == 0x2b)
    {
        func_1548(var0);
    }
}

void func_1544()
{
    int var0;
    int var1;
    var0 = global5;
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        func_1538();
    }
    var1 = ItemModule(0x1a);
    if (var1 == 0)
    {
        func_1530(0x172, 0x173);
        if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
        {
            SoundModule(0x2710, 0x350057);
        }
    }
    else
    {
        func_1530(0x170, 0x171);
    }
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        BattleObject(0xd, 0x2, 0x71, 0x1);
        BattleObject(0x1c, 0xf);
    }
}

void func_1545()
{
    func_1532();
}

void func_1546()
{
    
}

void func_1547()
{
    
}

void func_1548(int arg0)
{
    if ((arg0 == 0x98 || arg0 == 0x98 || arg0 == 0x99 || arg0 == 0x9a || arg0 == 0x9b || arg0 == 0x9c || arg0 == 0x9d || arg0 == 0x9e || arg0 == 0xa1 || arg0 == 0xa0 || arg0 == 0x9f || arg0 == 0xa2) == 0)
    {
        func_1539(0x2);
    }
    func_1533(arg0);
}

void func_1549()
{
    if ((global5 == 0x98 || global5 == 0x98 || global5 == 0x99 || global5 == 0x9a || global5 == 0x9b || global5 == 0x9c || global5 == 0x9d || global5 == 0x9e || global5 == 0xa1 || global5 == 0xa0 || global5 == 0x9f || global5 == 0xa2) == 0)
    {
        func_1538();
        WorkModule(0x2711, 0x21000011);
        WorkModule(0x7, 0, 0x1100000e);
        BattleObject(0xd, 0x2, 0x72, 0x1);
        BattleObject(0x1c, 0xf);
    }
    func_1530(0x174, 0x175);
}

void func_1550()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0)
    {
        if (WorkModule(0x10, 0x21000011))
        {
            func_1554();
            if (ItemModule(0x1a) > 0)
            {
                BattleObject(0x55, 0x1, 0x1c);
            }
        }
    }
    else if (var0 == 0x1)
    {
        if (ControlModule(0x2712, 0) == 0)
        {
            var1 = WorkModule(0x6, 0x12000202);
            if (ControlModule(0x2722, 0) >= var1)
            {
                WorkModule(0x2710, 0x21000012);
                WorkModule(0x2710, 0x2100000f);
            }
        }
    }
    func_1532();
}

void func_1551()
{
    int var0;
    int var1;
    int var2;
    int var3;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0x1)
    {
        var1 = WorkModule(0x6, 0x1100000f);
        if (WorkModule(0x10, 0x21000012))
        {
            if (var1 >= WorkModule(0x6, 0x12000200))
            {
                func_1555();
            }
        }
        var2 = WorkModule(0x6, 0x11000010);
        var2--;
        WorkModule(0x7, var2, 0x11000010);
        if (var2 <= 0)
        {
            var3 = WorkModule(0x6, 0x12000201);
            WorkModule(0x7, var3, 0x11000010);
            WorkModule(0x9, 0x1100000f);
            if (ItemModule(0x1a) == 0)
            {
                SoundModule(0x2710, 0x35005a);
            }
            else
            {
                ItemModule(0xb);
                ControlModule(0x2714, 0, 0);
                if (var1 % 0x2 == 0)
                {
                    EffectModule(0x2711, 0x1000009, 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 1.0f + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0x1);
                }
            }
        }
    }
}

void func_1552()
{
    
}

void func_1553(int arg0)
{
    if ((arg0 == 0x98 || arg0 == 0x98 || arg0 == 0x99 || arg0 == 0x9a || arg0 == 0x9b || arg0 == 0x9c || arg0 == 0x9d || arg0 == 0x9e || arg0 == 0xa1 || arg0 == 0xa0 || arg0 == 0x9f || arg0 == 0xa2) == 0)
    {
        func_1539(0x2);
        if (WorkModule(0x10, 0x21000011))
        {
            ItemModule(0x1d, 0x1);
        }
    }
    func_1533(arg0);
}

void func_1554()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        MotionModule(0x21, 0x1, 0);
    }
    else
    {
        MotionModule(0x4, 0);
    }
    WorkModule(0x7, 0x1, 0x1100000e);
}

void func_1555()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        MotionModule(0x21, 0x1, 1.0f);
    }
    else
    {
        MotionModule(0x4, 1.0f);
    }
    WorkModule(0x7, 0x2, 0x1100000e);
}

void func_1556()
{
    int var0;
    int var1;
    if ((global5 == 0x98 || global5 == 0x98 || global5 == 0x99 || global5 == 0x9a || global5 == 0x9b || global5 == 0x9c || global5 == 0x9d || global5 == 0x9e || global5 == 0xa1 || global5 == 0xa0 || global5 == 0x9f || global5 == 0xa2) == 0)
    {
        func_1538();
        WorkModule(0x2711, 0x21000011);
        WorkModule(0x7, 0, 0x1100000e);
        WorkModule(0x7, WorkModule(0x6, 0x120001ff), 0x1100000f);
        WorkModule(0x7, 0, 0x11000010);
        SoundModule(0x2710, 0x350049);
        BattleObject(0x1c, 0xf);
    }
    var0 = ItemModule(0x1a);
    var1 = WorkModule(0x6, 0x1100000e);
    if (var1 == 0)
    {
        if (var0 == 0)
        {
            func_1530(0x17e, 0x182);
        }
        else
        {
            func_1530(0x176, 0x17a);
        }
    }
    else if (var1 == 0x1)
    {
        if (var0 == 0)
        {
            func_1530(0x17f, 0x183);
        }
        else
        {
            func_1530(0x177, 0x17b);
        }
    }
    else if (var1 == 0x2)
    {
        if (var0 == 0)
        {
            func_1530(0x17e, 0x182);
        }
        else
        {
            func_1530(0x176, 0x17a);
        }
    }
    else if (var1 == 0x3)
    {
        if (var0 == 0)
        {
            func_1530(0x180, 0x184);
        }
        else
        {
            func_1530(0x178, 0x17c);
        }
        ItemModule(0x1d, 0x1);
    }
    else if (var1 == 0x4)
    {
        if (var0 == 0)
        {
            func_1530(0x181, 0x185);
        }
        else
        {
            func_1530(0x179, 0x17d);
        }
    }
}

void func_1557()
{
    int var0;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0)
    {
        if (ControlModule(0x2713, 0))
        {
            WorkModule(0x2710, 0x21000011);
        }
    }
    else if (var0 == 0x1)
    {
        if (ControlModule(0x2710, 0))
        {
            WorkModule(0x7, WorkModule(0x6, 0x120001ff), 0x1100000f);
        }
    }
    func_1532();
}

void func_1558()
{
    int var0;
    int var1;
    int var2;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0)
    {
        WorkModule(0x9, 0x11000010);
        if (func_1561() == 0x1)
        {
            if (WorkModule(0x10, 0x21000011))
            {
                func_1565();
                if (ItemModule(0x1a) > 0)
                {
                    BattleObject(0x55, 0x1, 0x1c);
                }
            }
            else
            {
                func_1563();
            }
        }
    }
    else if (var0 == 0x1)
    {
        if (func_1561() == 0x1)
        {
            var1 = WorkModule(0x6, 0x1100000f);
            var1--;
            WorkModule(0x7, var1, 0x1100000f);
            if (var1 <= 0)
            {
                func_1566();
            }
            else
            {
                func_1562();
            }
        }
    }
    else if (var0 == 0x2)
    {
        WorkModule(0x9, 0x11000010);
        var2 = WorkModule(0x6, 0x11000010);
        if (ControlModule(0x2712, 0) == 0 || var2 >= WorkModule(0x6, 0x120001fe))
        {
            func_1564();
        }
    }
}

void func_1559()
{
    
}

void func_1560(int arg0)
{
    if ((arg0 == 0x98 || arg0 == 0x98 || arg0 == 0x99 || arg0 == 0x9a || arg0 == 0x9b || arg0 == 0x9c || arg0 == 0x9d || arg0 == 0x9e || arg0 == 0xa1 || arg0 == 0xa0 || arg0 == 0x9f || arg0 == 0xa2) == 0)
    {
        func_1539(0x2);
        ItemModule(0x1d, 0x1);
        if (WorkModule(0x6, 0x1100000e) == 0x2)
        {
            ItemModule(0x21, WorkModule(0x6, 0x11000010));
        }
    }
    func_1533(arg0);
}

int func_1561()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        return MotionModule(0x1a, 0x1);
    }
    return MotionModule(0x2712);
}

void func_1562()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        MotionModule(0x23, 0x1, 0);
    }
    else
    {
        MotionModule(0x2711, 0);
    }
    if (ItemModule(0x1a) == 0)
    {
        SoundModule(0x2710, 0x350055);
    }
}

void func_1563()
{
    WorkModule(0x7, 0x2, 0x1100000e);
    ItemModule(0x1d, 0);
    BattleObject(0xd, 0x2, 0x75, 0x1);
}

void func_1564()
{
    int var0;
    int var1;
    var0 = ItemModule(0x1a);
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        if (var0 == 0)
        {
            var1 = 0x180;
        }
        else
        {
            var1 = 0x178;
        }
        MotionModule(0x18, 0x1);
        MotionModule(0x17, 0x1, var1, 0, 0, 1.0f);
    }
    else
    {
        if (var0 == 0)
        {
            var1 = 0x184;
        }
        else
        {
            var1 = 0x17c;
        }
        func_22(var1, 0, 1.0f);
    }
    ItemModule(0x1d, 0x1);
    if (var0 == 0)
    {
        SoundModule(0x2710, 0x350055);
    }
    WorkModule(0x7, 0x3, 0x1100000e);
    if (var0 > 0)
    {
        BattleObject(0x55, 0x1, 0x1c);
    }
    BattleObject(0xd, 0x2, 0x75, 0);
}

void func_1565()
{
    int var0;
    int var1;
    var0 = ItemModule(0x1a);
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        if (var0 == 0)
        {
            var1 = 0x17f;
        }
        else
        {
            var1 = 0x177;
        }
        MotionModule(0x18, 0x1);
        MotionModule(0x17, 0x1, var1, 0, 0, 1.0f);
    }
    else
    {
        if (var0 == 0)
        {
            var1 = 0x183;
        }
        else
        {
            var1 = 0x17b;
        }
        func_22(var1, 0, 1.0f);
    }
    if (var0 == 0)
    {
        SoundModule(0x2710, 0x350055);
    }
    WorkModule(0x7, 0x1, 0x1100000e);
    BattleObject(0xd, 0x2, 0x74, 0x1);
}

void func_1566()
{
    int var0;
    int var1;
    var0 = ItemModule(0x1a);
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        if (var0 == 0)
        {
            var1 = 0x181;
        }
        else
        {
            var1 = 0x179;
        }
        MotionModule(0x18, 0x1);
        MotionModule(0x17, 0x1, var1, 0, 0, 1.0f);
    }
    else
    {
        if (var0 == 0)
        {
            var1 = 0x185;
        }
        else
        {
            var1 = 0x17d;
        }
        func_22(var1, 0, 1.0f);
    }
    WorkModule(0x7, 0x4, 0x1100000e);
    WorkModule(0x2710, 0x2100000f);
}

void func_1567()
{
    if ((global5 == 0x98 || global5 == 0x98 || global5 == 0x99 || global5 == 0x9a || global5 == 0x9b || global5 == 0x9c || global5 == 0x9d || global5 == 0x9e || global5 == 0xa1 || global5 == 0xa0 || global5 == 0x9f || global5 == 0xa2) == 0)
    {
        func_1538();
        MotionModule(0x18, 0x1);
        MotionModule(0x17, 0x1, 0x18f, 0, 0, 1.0f);
    }
    func_1531(0x163, 0x190);
}

void func_1568()
{
    func_1532();
}

void func_1569()
{
    
}

void func_1570()
{
    
}

void func_1571(int arg0)
{
    func_1534(arg0);
}

void func_1572()
{
    int var0;
    var0 = global5;
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        func_1538();
    }
    func_1530(0x18a, 0x18b);
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        BattleObject(0xd, 0x2, 0x7f, 0x1);
        BattleObject(0x1c, 0xf);
    }
}

void func_1573()
{
    int var0;
    int var1;
    if ((global5 == 0x98 || global5 == 0x98 || global5 == 0x99 || global5 == 0x9a || global5 == 0x9b || global5 == 0x9c || global5 == 0x9d || global5 == 0x9e || global5 == 0xa1 || global5 == 0xa0 || global5 == 0x9f || global5 == 0xa2) == 0)
    {
        func_1538();
        WorkModule(0x2711, 0x21000011);
        WorkModule(0x2711, 0x21000012);
        WorkModule(0x7, 0, 0x11000011);
        WorkModule(0x7, 0, 0x1100000e);
        BattleObject(0x1c, 0xf);
    }
    var0 = ItemModule(0x1a);
    var1 = WorkModule(0x6, 0x1100000e);
    if (var1 == 0)
    {
        func_1530(0x186, 0x188);
    }
    else if (var1 == 0x1)
    {
        func_1530(0x186, 0x188);
    }
    else if (var1 == 0x2)
    {
        func_1530(0x187, 0x189);
    }
}

void func_1574()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0x1)
    {
        if (ControlModule(0x2712, 0) == 0)
        {
            var1 = WorkModule(0x6, 0x120002f1);
            if (ControlModule(0x2722, 0) >= var1)
            {
                WorkModule(0x2710, 0x21000011);
                WorkModule(0x2710, 0x2100000f);
            }
        }
    }
    func_1532();
}

void func_1575()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    var0 = WorkModule(0x6, 0x1100000e);
    if (var0 == 0)
    {
        if (WorkModule(0x10, 0x21000012) == 0 && ItemModule(0x1a) > 0)
        {
            EffectModule(0x2711, 0x1000009, 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 1.0f + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0x1);
            WorkModule(0x2710, 0x21000012);
        }
        if (func_1578() == 0x1)
        {
            if (ItemModule(0x1a) > 0)
            {
                BattleObject(0x55, 0x1, 0x1c);
            }
            func_1580();
        }
    }
    else if (var0 == 0x1)
    {
        var1 = WorkModule(0x6, 0x1100000f);
        if (WorkModule(0x10, 0x21000011))
        {
            if (var1 >= WorkModule(0x6, 0x120002ef))
            {
                func_1581();
                return;
            }
        }
        var2 = WorkModule(0x6, 0x11000010);
        var2--;
        WorkModule(0x7, var2, 0x11000010);
        var3 = ItemModule(0x1a);
        if (var2 <= 0)
        {
            var4 = WorkModule(0x6, 0x120002f0);
            WorkModule(0x7, var4, 0x11000010);
            WorkModule(0x9, 0x1100000f);
            if (var3 == 0)
            {
                
            }
            else
            {
                ItemModule(0xb);
                ControlModule(0x2714, 0, 0);
            }
        }
        if (var3 > 0)
        {
            var5 = WorkModule(0x6, 0x11000011);
            var5--;
            if (var5 <= 0)
            {
                var5 = 0x8;
                EffectModule(0x2711, 0x1000019, 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 1.0f + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0 + 0, 0x1);
            }
            WorkModule(0x7, var5, 0x11000011);
        }
    }
}

void func_1576()
{
    
}

void func_1577(int arg0)
{
    if ((arg0 == 0x98 || arg0 == 0x98 || arg0 == 0x99 || arg0 == 0x9a || arg0 == 0x9b || arg0 == 0x9c || arg0 == 0x9d || arg0 == 0x9e || arg0 == 0xa1 || arg0 == 0xa0 || arg0 == 0x9f || arg0 == 0xa2) == 0)
    {
        func_1539(0x2);
        if (WorkModule(0x6, 0x1100000e) == 0x1)
        {
            ItemModule(0x1d, 0x1);
        }
    }
    func_1533(arg0);
}

int func_1578()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        return MotionModule(0x1a, 0x1);
    }
    return MotionModule(0x2712);
}

void func_1579()
{
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        MotionModule(0x23, 0x1, 0);
    }
    else
    {
        MotionModule(0x2711, 0);
    }
}

void func_1580()
{
    WorkModule(0x7, 0x1, 0x1100000e);
    ItemModule(0x1d, 0);
    BattleObject(0xd, 0x2, 0x80, 0x1);
}

void func_1581()
{
    int var0;
    if (MotionModule(0x15, 0x1) != 0xffffffff)
    {
        var0 = 0x187;
        MotionModule(0x18, 0x1);
        MotionModule(0x17, 0x1, var0, 0, 0, 1.0f);
    }
    else
    {
        var0 = 0x189;
        func_22(var0, 0, 1.0f);
    }
    WorkModule(0x7, 0x2, 0x1100000e);
    ItemModule(0x1d, 0x1);
    WorkModule(0x2710, 0x2100000f);
}

void func_1582()
{
    int var0;
    var0 = global5;
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        func_1538();
    }
    func_1530(0x18c, 0x18d);
    if ((var0 == 0x98 || var0 == 0x98 || var0 == 0x99 || var0 == 0x9a || var0 == 0x9b || var0 == 0x9c || var0 == 0x9d || var0 == 0x9e || var0 == 0xa1 || var0 == 0xa0 || var0 == 0x9f || var0 == 0xa2) == 0)
    {
        BattleObject(0xd, 0x2, 0x81, 0x1);
        BattleObject(0x1c, 0xf);
    }
}

int func_1583()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1584()
{
    int var0;
    func_22(0x1be, 0, 1.0f);
    if (global18 == 0)
    {
        var0 = WorkModule(0x6, 0x13000123);
        if (var0 == 0)
        {
            GroundModule(0x7, -5.199999809265137f);
        }
    }
    func_78(func_1585);
}

void func_1585()
{
    func_1588();
}

void func_1586()
{
    int var0;
    float var1;
    float var2;
    float var3;
    if (global18 == 0)
    {
        var0 = WorkModule(0x6, 0x13000123);
        if (var0 == 0)
        {
            var1 = PostureModuleF(0x1);
            var2 = PostureModuleF(0x2);
            var3 = PostureModuleF(0x3);
            PostureModule(0x3, var1, var2 + -5.199999809265137f, var3);
        }
    }
    GroundModule(0x7, 0);
}

void func_1587()
{
    int var0;
    int var1;
    PostureModule(0, -LinkModuleF(0x7, 0));
    PostureModule(0x2);
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x1;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x2;
    }
    MotionModule(0x29, var0);
    LinkModule(0x2716, 0, 0x3);
}

int func_1588()
{
    if (global3 == 0)
    {
        if (func_1590() != 0)
        {
            return 0x1;
        }
    }
    if (func_1591() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1589()
{
    
}

int func_1590()
{
    return 0;
}

int func_1591()
{
    return 0;
}

void func_1592()
{
    
}

void func_1593()
{
    if (global6 != 0x44)
    {
        CaptureModule(0x4);
    }
}

int func_1594()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1595()
{
    func_22(0x1c1, 0, 1.0f);
    func_78(func_1596);
}

void func_1596()
{
    func_16(0xbc, 0);
    return;
    func_1599();
}

void func_1597()
{
    
}

void func_1598()
{
    int var0;
    int var1;
    PostureModule(0, -LinkModuleF(0x7, 0));
    PostureModule(0x2);
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x4;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x8;
    }
    MotionModule(0x29, var0);
    WorkModule(0x7, 0x1c1, 0x11000002);
    LinkModule(0x2716, 0, 0x3);
}

int func_1599()
{
    if (global3 == 0)
    {
        if (func_1601() != 0)
        {
            return 0x1;
        }
    }
    if (func_1602() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1600()
{
    
}

int func_1601()
{
    return 0;
}

int func_1602()
{
    return 0;
}

void func_1603()
{
    
}

void func_1604()
{
    if (global6 == 0x44 || global6 == 0xbc)
    {
        return;
    }
    else
    {
        CaptureModule(0x5, 0);
        CaptureModule(0x1);
    }
}

int func_1605()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1606()
{
    func_22(0x1c2, 0, 1.0f);
    func_78(func_1607);
}

void func_1607()
{
    func_1610();
}

void func_1608()
{
    
}

void func_1609()
{
    int var0;
    int var1;
    PostureModule(0, -LinkModuleF(0x7, 0));
    PostureModule(0x2);
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x4;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x8;
    }
    MotionModule(0x29, var0);
    CaptureModule(0x2);
    LinkModule(0x2716, 0, 0x3);
}

int func_1610()
{
    if (global3 == 0)
    {
        if (func_1612() != 0)
        {
            return 0x1;
        }
    }
    if (func_1613() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1611()
{
    
}

int func_1612()
{
    return 0;
}

int func_1613()
{
    return 0;
}

void func_1614()
{
    
}

void func_1615()
{
    if (global6 == 0xbb || global6 == 0xbc)
    {
        return;
    }
    else
    {
        CaptureModule(0x1);
    }
}

int func_1616()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1617()
{
    func_22(0x1c3, 0, 1.0f);
    func_78(func_1618);
}

void func_1618()
{
    func_1621();
}

void func_1619()
{
    
}

void func_1620()
{
    int var0;
    int var1;
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x4;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x8;
    }
    MotionModule(0x29, var0);
    CaptureModule(0x2);
}

int func_1621()
{
    if (global3 == 0)
    {
        if (func_1623() != 0)
        {
            return 0x1;
        }
    }
    if (func_1624() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1622()
{
    
}

int func_1623()
{
    return 0;
}

int func_1624()
{
    return 0;
}

void func_1625()
{
    
}

void func_1626()
{
    if (global6 == 0xbc)
    {
        return;
    }
    else
    {
        CaptureModule(0x1);
    }
}

int func_1627()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1628()
{
    func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    func_78(func_1629);
}

void func_1629()
{
    if (MotionModule(0x2712))
    {
        func_16(0x4c, 0);
    }
    func_1632();
}

void func_1630()
{
    if (global5 == 0xba || global5 == 0xbb)
    {
        
    }
    else
    {
        WorkModule(0x2710, 0x20000054);
    }
}

void func_1631()
{
    int var0;
    int var1;
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x4;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x8;
    }
    MotionModule(0x29, var0);
    CaptureModule(0x2);
    LinkModule(0x2716, 0, 0x3);
}

int func_1632()
{
    if (global3 == 0)
    {
        if (func_1634() != 0)
        {
            return 0x1;
        }
    }
    if (func_1635() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1633()
{
    
}

int func_1634()
{
    return 0;
}

int func_1635()
{
    return 0;
}

void func_1636()
{
    
}

void func_1637()
{
    if (global5 == 0xba && global5 == 0xbb)
    {
        CaptureModule(0x5, 0);
        CaptureModule(0x1);
    }
    else
    {
        if (MotionModule(0x2712))
        {
            CaptureModule(0x5, 0);
        }
        CaptureModule(0x1);
    }
}

int func_1638()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1639()
{
    if (WorkModule(0x2712, 0x2100000d))
    {
        func_22(0x1d4, 0, 1.0f);
    }
    else if (WorkModule(0x6, 0x13000120) == 0x3)
    {
        func_22(0x1d7, 0, 1.0f);
    }
    else
    {
        func_22(0x1d1, 0, 1.0f);
    }
    LinkModule(0x2716, 0, 0x3);
    func_1641();
    func_78(func_1640);
}

void func_1640()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1641();
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (global18 == 0 && func_39() != 0)
        {
            return;
        }
        else if (global18 == 0x2 && func_41() != 0)
        {
            return;
        }
    }
}

void func_1641()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x1);
    }
    else
    {
        KineticModule(0, 0xa);
        GroundModule(0x2710, 0x5);
    }
}

void func_1642()
{
    
}

int func_1643()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1644()
{
    func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    func_1646();
    func_78(func_1645);
}

void func_1645()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_1646();
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (global18 == 0 && func_39() != 0)
        {
            return;
        }
        else if (global18 == 0x2 && func_41() != 0)
        {
            return;
        }
    }
}

void func_1646()
{
    int var0;
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x1);
    }
    else
    {
        var0 = WorkModule(0x6, 0x11000002);
        if (var0 == 0x1d3 || var0 == 0x1d9)
        {
            KineticModule(0, 0xd);
        }
        else
        {
            KineticModule(0, 0xa);
        }
        GroundModule(0x2710, 0x5);
    }
}

void func_1647()
{
    
}

int func_1648()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1649()
{
    int var0;
    var0 = MotionModule(0x7);
    if (var0 == 0x1d3 || var0 == 0x1d9 || var0 == 0x1d6)
    {
        func_78(func_1650);
    }
    else
    {
        func_78(func_1651);
    }
}

void func_1650()
{
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1651()
{
    
}

void func_1652()
{
    
}

int func_1653()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1654()
{
    func_22(0x1ce, 0, 1.0f);
    func_78(func_1655);
}

void func_1655()
{
    
}

void func_1656()
{
    
}

void func_1657()
{
    int var0;
    int var1;
    PostureModule(0, LinkModuleF(0x7, 0));
    PostureModule(0x2);
    var0 = WorkModule(0x6, 0x13000120);
    var1 = 0;
    if (var0 == 0x1)
    {
        var1 = 0x1;
    }
    else if (var0 == 0x3)
    {
        var1 = 0x2;
    }
    MotionModule(0x29, var1);
    LinkModule(0x2716, 0, 0x3);
}

void func_1658()
{
    if (global6 != 0x44)
    {
        CaptureModule(0x4);
    }
}

int func_1659()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1660()
{
    int var0;
    float var1;
    int var2;
    float var3;
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    func_22(0x1da, 0, 1.0f);
    CameraModule(0x2720, 0x7);
    var0 = WorkModule(0x6, 0x10000000);
    var1 = PostureModuleF(0);
    var2 = 0x64;
    CameraModule(0x271e, var0, var1, var2);
    var3 = PostureModuleF(0x2);
    WorkModule(0, var3, 0x1000006);
    func_78(func_1655);
}

void func_1661()
{
    
}

void func_1662()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    int var8;
    var0 = WorkModule(0x6, 0x10000000);
    var1 = PostureModuleF(0x1);
    var2 = PostureModuleF(0x2);
    var3 = PostureModuleF(0x3);
    var4 = var1;
    var5 = var2;
    var6 = var3;
    var7 = PostureModuleF(0);
    var8 = WorkModule(0x6, 0x12000147);
    CameraModule(0x271f, var0, var4, var5, var6, var7, var8, 0);
}

void func_1663()
{
    int var0;
    int var1;
    CaptureModule(0x2);
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (0x1 == var1)
    {
        var0 = 0x1;
    }
    else if (0x3 == var1)
    {
        var0 = 0x2;
    }
    else
    {
        
    }
    MotionModule(0x29, var0);
    LinkModule(0x2716, 0, 0x3);
}

void func_1664()
{
    float var0;
    if (WorkModule(0x10, 0x2100000d) == 0 && LinkModule(0xd, 0) == 0x2)
    {
        var0 = PostureModuleF(0x2);
        if (var0 < WorkModuleF(0, 0x1000006))
        {
            CameraModule(0x2720, 0x7);
            WorkModule(0x11, 0x2100000d);
        }
    }
}

void func_1665()
{
    if (global6 != 0x44)
    {
        CaptureModule(0x4);
    }
    else
    {
        LinkModule(0xb);
    }
}

int func_1666()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3ea, 0, 0);
    return 0;
}

void func_1667()
{
    int var0;
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    WorkModule(0x2711, 0x2000001c);
    if (MotionModule(0x7) == 0xffffffff)
    {
        var0 = randi(0, 0x5);
        if (var0 == 0x1)
        {
            func_22(0xd0, 0, 1.0f);
        }
        else if (var0 == 0x2)
        {
            func_22(0xd1, 0, 1.0f);
        }
        else if (var0 == 0x3)
        {
            func_22(0xd2, 0, 1.0f);
        }
        else if (var0 == 0x4)
        {
            func_22(0xd3, 0, 1.0f);
        }
        else
        {
            func_22(0xcf, 0, 1.0f);
        }
    }
    MotionModule(0x4, 0);
    HitModule(0x2710, 0x2);
    func_78(func_1668);
}

void func_1668()
{
    if (WorkModule(0x10, 0x2100000d) && global9 >= 3.0f)
    {
        func_16(0xe, 0);
    }
}

void func_1669()
{
    
}

int func_1670()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1671()
{
    WorkModule(0x2710, 0x20000065);
    func_22(0x7c, 0, 1.0f);
    func_78(func_1672);
}

int func_1672()
{
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xc0, 0);
        return 0x1;
    }
    if (func_1684())
    {
        return 0x1;
    }
    return 0;
}

void func_1673()
{
    
}

int func_1674()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1675()
{
    if (ControlModuleF(0x5) <= 0)
    {
        LinkModule(0x2713, 0, 0x4ba);
    }
}

void func_1676()
{
    WorkModule(0x2710, 0x20000065);
    func_22(0x96, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_1675();
    }
    global16 = func_1675;
    func_78(func_1677);
}

int func_1677()
{
    if (func_1684())
    {
        return 0x1;
    }
    return 0;
}

void func_1678()
{
    
}

int func_1679()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0x1, 0, 0x4, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1680()
{
    func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    func_78(func_1681);
}

int func_1681()
{
    if (func_1691())
    {
        return 0x1;
    }
    return 0;
}

void func_1682()
{
    
}

void func_1683()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    int var5;
    if (global4 == 0xbf)
    {
        var0 = WorkModuleF(0, 0x20001c0);
        var1 = WorkModuleF(0, 0x20001c1);
        var2 = WorkModuleF(0, 0x20001c2);
        var3 = DamageModuleF(0) * var1 + var0;
        ControlModule(0x6, var3, 0, var2);
        var4 = 0;
        var5 = WorkModule(0x6, 0x13000120);
        if (0x1 == var5)
        {
            var4 = 0x4;
        }
        else if (0x3 == var5)
        {
            var4 = 0x8;
        }
        MotionModule(0x29, var4);
        CaptureModule(0x2);
        LinkModule(0x2716, 0, 0x3);
    }
    else if (global4 == 0xc0)
    {
        var4 = 0;
        var5 = WorkModule(0x6, 0x13000120);
        if (0x1 == var5)
        {
            var4 = 0x1;
        }
        else if (0x3 == var5)
        {
            var4 = 0x2;
        }
        MotionModule(0x29, var4);
    }
}

int func_1684()
{
    if (global3 == 0)
    {
        if (func_1686() != 0)
        {
            return 0x1;
        }
    }
    if (func_1687() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1685()
{
    
}

int func_1686()
{
    float var0;
    float var1;
    if (global4 == 0xc0)
    {
        var0 = ControlModuleF(0x5);
        if (LinkModule(0xd, 0) == 0)
        {
            var1 = WorkModuleF(0, 0x20001c2);
        }
        else
        {
            var1 = WorkModuleF(0, 0x20001c3);
        }
        ControlModule(0x6, var0, 1.0f, var1);
    }
    return 0;
}

int func_1687()
{
    return 0;
}

void func_1688()
{
    
}

void func_1689()
{
    float var0;
    if (global6 != 0xc0 && global6 != 0xc1)
    {
        var0 = -LinkModuleF(0x7, 0);
        PostureModule(0, var0);
        PostureModule(0x2);
        CaptureModule(0x1);
    }
}

void func_1690()
{
    int var0;
    int var1;
    var0 = 0;
    var1 = WorkModule(0x6, 0x13000120);
    if (var1 == 0x1)
    {
        var0 = 0x4;
    }
    else if (var1 == 0x3)
    {
        var0 = 0x8;
    }
    MotionModule(0x29, var0);
}

int func_1691()
{
    if (global3 == 0)
    {
        if (func_1693() != 0)
        {
            return 0x1;
        }
    }
    if (func_1694() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1692()
{
    
}

int func_1693()
{
    return 0;
}

int func_1694()
{
    return 0;
}

void func_1695()
{
    
}

void func_1696()
{
    CaptureModule(0x4);
}

int func_1697()
{
    StatusModule(0x5, 0, 0x4d, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x2, 0, 0x800000);
    return 0;
}

void func_1698()
{
    BattleObject(0x9);
    WorkModule(0x2711, 0x20000003);
    func_22(0xe9, 0, 1.0f);
    func_78(func_1699);
}

void func_1699()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
}

void func_1700()
{
    
}

int func_1701()
{
    StatusModule(0x5, 0, 0x4e, 0x2, 0, 0x1, 0x2000, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x80002, 0, 0x800000);
    return 0;
}

void func_1702()
{
    BattleObject(0x9);
    WorkModule(0x2711, 0x20000003);
    if (func_88() >= 0)
    {
        func_22(0xea, 0, 1.0f);
    }
    else
    {
        func_22(0xeb, 0, 1.0f);
    }
    func_78(func_1703);
}

void func_1703()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return;
    }
}

void func_1704()
{
    
}

int func_1705()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0x3, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0, 0x2, 0, 0x800000);
    return 0;
}

void func_1706()
{
    BattleObject(0x9);
    func_75();
    func_76();
    WorkModule(0x7, 0, 0x10000004);
    WorkModule(0x7, WorkModule(0x6, 0x12000084), 0x11000002);
    WorkModule(0x16, 0x1e000017);
    WorkModule(0x16, 0x1e000016);
    if (!StopModule(0x1))
    {
        func_1707();
    }
    global16 = func_1707;
    func_78(func_1708);
}

void func_1707()
{
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) == 0)
        {
            func_40();
            KineticModule(0, 0x27);
            MotionModule(0x4, 1.0f);
        }
    }
}

void func_1708()
{
    if (func_41())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e000017) == 0x1 && ControlModule(0x2722, 0x2) < WorkModule(0x6, 0x12000081) && WorkModule(0x6, 0x11000002) > 0)
    {
        func_16(0x67, 0x1);
        return;
    }
    if (WorkModule(0x15, 0x1e000016) == 0x1 && global32 >= WorkModuleF(0, 0x200001f) && WorkModule(0x6, 0x11000002) > 0)
    {
        func_16(0x67, 0x1);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1709()
{
    
}

int func_1710()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0x3, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_1711()
{
    BattleObject(0x9);
    func_75();
    func_76();
    WorkModule(0x7, WorkModule(0x6, 0x12000084), 0x11000002);
    if (!StopModule(0x1))
    {
        func_1712();
    }
    global16 = func_1712;
    func_78(func_1713);
}

void func_1712()
{
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
        if (WorkModule(0x6, 0x11000002) == 0)
        {
            func_40();
            KineticModule(0, 0x28);
            MotionModule(0x4, 1.0f);
        }
    }
}

void func_1713()
{
    if (func_41())
    {
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1714()
{
    
}

int func_1715()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0x3, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0x1, 0, 0x2, 0, 0x800000);
    return 0;
}

void func_1716()
{
    BattleObject(0x9);
    if (!StopModule(0x1))
    {
        func_550();
    }
    global16 = func_550;
    func_78(func_1717);
}

void func_1717()
{
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return;
    }
}

void func_1718()
{
    
}

float func_1719()
{
    float var0;
    int var1;
    var0 = 0;
    var1 = GroundModule(0xa);
    if ((var1 & 0x4) != 0)
    {
        var0 = -1.0f;
    }
    else if ((var1 & 0x2) != 0)
    {
        var0 = 1.0f;
    }
    return var0;
}

void func_1720(int arg0)
{
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var1 = GroundModule(0xa);
    if (var1 != 0)
    {
        if (var1 & 0x8)
        {
            var2 = GroundModuleF(0x3, 0x8);
            var3 = GroundModuleF(0x4, 0x8);
            var4 = GroundModuleF(0x5, 0x8);
            var5 = GroundModuleF(0x6, 0x8);
        }
        else if (var1 & 0x1)
        {
            var2 = GroundModuleF(0x3, 0x1);
            var3 = GroundModuleF(0x4, 0x1);
            var4 = GroundModuleF(0x5, 0x1);
            var5 = GroundModuleF(0x6, 0x1);
        }
        else if (var1 & 0x2)
        {
            var2 = GroundModuleF(0x3, 0x2);
            var3 = GroundModuleF(0x4, 0x2);
            var4 = GroundModuleF(0x5, 0x2);
            var5 = GroundModuleF(0x6, 0x2);
        }
        else if (var1 & 0x4)
        {
            var2 = GroundModuleF(0x3, 0x4);
            var3 = GroundModuleF(0x4, 0x4);
            var4 = GroundModuleF(0x5, 0x4);
            var5 = GroundModuleF(0x6, 0x4);
        }
        var6 = MathF(0x1, -var4, var5);
        EffectModule(0x3, arg0, var2, var3, GroundModuleF(0xc), 0, 0, var6, 1.0f, 0, 0xffffffff);
    }
}

void func_1721()
{
    int var0;
    float var1;
    float var2;
    float var3;
    int var4;
    float var5;
    float var6;
    int var7;
    var0 = StatusModule(0);
    if (var0 == 0x64 || var0 == 0x65)
    {
        func_1720(0x100002b);
        ControlModule(0x2714, 0xd, 0);
    }
    else if (var0 == 0x66)
    {
        func_22(0xec, 0, 1.0f);
        var1 = func_1719();
        FighterUtil(0x3, var1, var1, 1.0f, 0x1);
        HitModule(0x2, WorkModule(0x6, 0x12000085));
        func_1720(0x100002b);
        ControlModule(0x2714, 0xd, 0);
    }
    else if (var0 == 0x67)
    {
        var2 = 0;
        var1 = func_1719();
        if (MotionModule(0x7) == 0xec)
        {
            var2 = MotionModuleF(0x1);
        }
        else
        {
            func_1720(0x100002b);
        }
        if (var3 != 0)
        {
            func_23(0xed);
        }
        else
        {
            func_22(0xed, var2, 1.0f);
        }
        if (var1 != 0)
        {
            FighterUtil(0x3, var1, var1, 1.0f, 0x1);
        }
        HitModule(0x2, WorkModule(0x6, 0x12000085));
    }
    else if (var0 == 0x6b)
    {
        func_22(0xed, 0, 1.0f);
        var1 = func_1719();
        if (var1 != 0)
        {
            FighterUtil(0x3, var1, var1, 1.0f, 0x1);
            func_1720(0x1000086);
        }
        WorkModule(0, var1, 0x2);
        WorkModule(0x7, WorkModule(0x6, 0x120000ae), 0x10000005);
    }
    else if (var0 == 0x6c)
    {
        func_22(0xef, 0, 1.0f);
        var1 = func_1719();
        if (var1 == -1.0f)
        {
            GroundModule(0x2719, 0x4);
        }
        else
        {
            GroundModule(0x2719, 0x2);
        }
        FighterUtil(0x3, var1, var1, 1.0f, 0x1);
        func_1720(0x1000086);
    }
    else if (var0 == 0x6d)
    {
        var4 = WorkModule(0x6, 0x1000000c);
        WorkModule(0x9, 0x1000000c);
        var5 = (float)WorkModule(0x6, 0x120000ba);
        if (var4 > 0)
        {
            var6 = WorkModuleF(0, 0x20000bb);
            var5 *= MathF(0x2, var6, var4 - 0x1);
        }
        var7 = (int)var5;
        WorkModule(0x7, var7, 0x11000004);
        if (PostureModuleF(0) == -1.0f)
        {
            GroundModule(0x2719, 0x4);
        }
        else
        {
            GroundModule(0x2719, 0x2);
        }
    }
    else if (var0 == 0x6e || var0 == 0x70 || var0 == 0x6f)
    {
        
    }
    else if (var0 == 0x68)
    {
        func_22(0xee, 0, 1.0f);
        FighterUtil(0x4, PostureModuleF(0), 0x1);
        ControlModule(0x2714, 0xd, 0);
        func_1720(0x100002b);
    }
    else if (var0 == 0x69)
    {
        func_22(0xff, 0, 1.0f);
        var1 = PostureModuleF(0);
        FighterUtil(0x3, var1, -var1, -1.0f, 0x1);
        ControlModule(0x2714, 0xd, 0);
    }
    else if (var0 == 0x6a)
    {
        func_22(0x101, 0, 1.0f);
        FighterUtil(0x4, PostureModuleF(0), 0x1);
    }
}

void func_1722()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000006);
    if (var0 != 0)
    {
        FighterUtil(0x6, var0);
    }
}

int func_1723()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var0 = StatusModule(0);
    if (var0 == 0x6c || var0 == 0x6d)
    {
        var1 = PostureModuleF(0);
        var2 = sys_40(0xf, var1);
        WorkModule(0, var2, 0x1000006);
        var3 = 0;
        var4 = 1.0f;
        if (var1 == 1.0f)
        {
            var3 = GroundModuleF(0x5, 0x2);
            var4 = GroundModuleF(0x6, 0x2);
        }
        else
        {
            var3 = GroundModuleF(0x5, 0x4);
            var4 = GroundModuleF(0x6, 0x4);
        }
        var5 = MathF(0x1, var3, var4);
        var6 = var5 * -var1 * (float)0xb4 / M_PI + 90.0f;
        WorkModule(0, var6, 0x1000007);
    }
    else if (var0 == 0x66 || var0 == 0x67 || var0 == 0x6b)
    {
        if (MotionModuleF(0x9) == 0)
        {
            var2 = sys_40(0xf, PostureModuleF(0));
            WorkModule(0, var2, 0x1000006);
        }
    }
    return 0;
}

int func_1724()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000007);
    if (var0 >= WorkModuleF(0, 0x20000b8) || var0 <= WorkModuleF(0, 0x20000b9))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return 0;
}

void func_1725()
{
    if (global4 == 0x6a)
    {
        KineticModule(0x7, 0x1);
    }
}

int func_1726()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0x8000000, 0x800, 0x4000);
    return 0;
}

int func_1727()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x2f)
    {
        return 0x133;
    }
    else if (var0 == 0x33)
    {
        return 0x139;
    }
    else if (var0 == 0x34)
    {
        return 0x139;
    }
    else if (var0 == 0x38)
    {
        return 0x13d;
    }
    else if (var0 == 0x35)
    {
        return 0x143;
    }
    else if (var0 == 0x3c)
    {
        return 0x149;
    }
    else if (var0 == 0x3a)
    {
        WorkModule(0, ItemModuleF(0, 0) + 0, 0x1000007);
        return 0x14f;
    }
    return 0x133;
}

float func_1728()
{
    int var0;
    int var1;
    int var2;
    var0 = ItemModule(0x11);
    if (var0 == 0x2f)
    {
        var1 = 0;
    }
    else if (var0 == 0x33)
    {
        var1 = 0x1;
    }
    else if (var0 == 0x34)
    {
        var1 = 0x1;
    }
    else if (var0 == 0x38)
    {
        var1 = 0x3;
    }
    else if (var0 == 0x35)
    {
        var1 = 0x4;
    }
    else if (var0 == 0x3c)
    {
        var1 = 0x5;
    }
    else if (var0 == 0x3a)
    {
        var1 = 0x6;
    }
    if (global4 == 0x92)
    {
        var2 = 0;
    }
    else if (global4 == 0x93)
    {
        var2 = 0x1;
    }
    else if (global4 == 0x94 || global4 == 0x95)
    {
        var2 = 0x2;
    }
    else if (global4 == 0x97)
    {
        var2 = 0x4;
    }
    return sys_40(0x1, var1, var2);
}

void func_1729()
{
    int var0;
    var0 = func_1727();
    func_22(var0, 0, func_1728());
    if (var0 == 0x133)
    {
        BattleObject(0xd, 0x2, 0x55, 0x1);
        BattleObject(0x33);
    }
    else if (var0 == 0x139)
    {
        BattleObject(0xd, 0x2, 0x59, 0x1);
        BattleObject(0x37);
    }
    else if (var0 == 0x13d)
    {
        BattleObject(0xd, 0x2, 0x61, 0x1);
        BattleObject(0x3f);
    }
    else if (var0 == 0x143)
    {
        BattleObject(0xd, 0x2, 0x65, 0x1);
        BattleObject(0x43);
    }
    else if (var0 == 0x149)
    {
        BattleObject(0xd, 0x2, 0x69, 0x1);
        BattleObject(0x4b);
    }
    else if (var0 == 0x14f)
    {
        BattleObject(0xd, 0x2, 0x6d, 0x1);
        BattleObject(0x47);
    }
    func_78(func_1731);
}

int func_1730()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (global18 == 0 && func_39() != 0)
        {
            return 0x1;
        }
        else if (global18 == 0x2 && func_41() != 0)
        {
            return 0x1;
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    if (MotionModule(0x2712) == 0x1 && global18 == 0)
    {
        func_16(0, 0);
        return 0x1;
    }
    return 0;
}

void func_1731()
{
    if (func_1730() == 0x1)
    {
        return;
    }
}

void func_1732()
{
    int var0;
    if (ItemModule(0x4) == 0x1)
    {
        ItemModule(0x13, 0x65);
        var0 = ItemModule(0x11);
        if (var0 == 0x2f || var0 == 0x3a)
        {
            ItemModule(0xa, 0, 1.0f);
        }
    }
}

int func_1733()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0x8000000, 0x800, 0x4000);
    return 0;
}

int func_1734()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x2f)
    {
        return 0x134;
    }
    else if (var0 == 0x33)
    {
        return 0x13a;
    }
    else if (var0 == 0x34)
    {
        return 0x13a;
    }
    else if (var0 == 0x38)
    {
        return 0x13e;
    }
    else if (var0 == 0x35)
    {
        return 0x144;
    }
    else if (var0 == 0x3c)
    {
        return 0x14a;
    }
    else if (var0 == 0x3a)
    {
        WorkModule(0, ItemModuleF(0, 0) + 0, 0x1000007);
        return 0x150;
    }
    return 0x134;
}

void func_1735()
{
    int var0;
    if (global5 == 0x8)
    {
        KineticModule(0, 0x7);
    }
    func_33();
    var0 = func_1734();
    func_22(var0, 0, func_1728());
    if (var0 == 0x134)
    {
        BattleObject(0xd, 0x2, 0x56, 0x1);
        BattleObject(0x34);
    }
    else if (var0 == 0x13a)
    {
        BattleObject(0xd, 0x2, 0x5a, 0x1);
        BattleObject(0x38);
    }
    else if (var0 == 0x13e)
    {
        BattleObject(0xd, 0x2, 0x62, 0x1);
        BattleObject(0x40);
    }
    else if (var0 == 0x144)
    {
        BattleObject(0xd, 0x2, 0x66, 0x1);
        BattleObject(0x44);
    }
    else if (var0 == 0x14a)
    {
        BattleObject(0xd, 0x2, 0x6a, 0x1);
        BattleObject(0x4c);
    }
    else if (var0 == 0x150)
    {
        BattleObject(0xd, 0x2, 0x6e, 0x1);
        BattleObject(0x48);
    }
    func_78(func_1736);
}

void func_1736()
{
    if (func_1730() == 0x1)
    {
        return;
    }
}

void func_1737()
{
    func_1732();
}

void func_1738(int arg0)
{
    if (arg0 == 0x1)
    {
        ItemModule(0x1c, 0, 0);
    }
}

int func_1739()
{
    int var0;
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x20001, 0x8000000, 0, 0);
    var0 = ItemModule(0x11);
    if (var0 == 0x33 || var0 == 0x34)
    {
        StatusModule(0x2711, 0x95);
        func_1738(0x1);
        if (global48 >= WorkModuleF(0, 0x2000007))
        {
            PostureModule(0x2712);
        }
        else if (-global48 >= WorkModuleF(0, 0x2000007))
        {
            PostureModule(0x2711);
        }
        return 0x1;
    }
    return 0;
}

int func_1740()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x2f)
    {
        return 0x135;
    }
    else if (var0 == 0x33)
    {
        return 0x13b;
    }
    else if (var0 == 0x34)
    {
        return 0x13b;
    }
    else if (var0 == 0x38)
    {
        return 0x13f;
    }
    else if (var0 == 0x35)
    {
        return 0x145;
    }
    else if (var0 == 0x3c)
    {
        return 0x14b;
    }
    else if (var0 == 0x3a)
    {
        WorkModule(0, ItemModuleF(0, 0) + 0, 0x1000007);
        return 0x151;
    }
    return 0x135;
}

void func_1741()
{
    int var0;
    if (global5 == 0x8)
    {
        KineticModule(0, 0x7);
    }
    if (global48 >= WorkModuleF(0, 0x2000007))
    {
        PostureModule(0x2712);
    }
    else if (-global48 >= WorkModuleF(0, 0x2000007))
    {
        PostureModule(0x2711);
    }
    PostureModule(0x2);
    var0 = func_1740();
    WorkModule(0x7, var0, 0x11000002);
    func_22(var0, 0, func_1728());
    if (var0 == 0x135)
    {
        BattleObject(0xd, 0x2, 0x57, 0x1);
    }
    else if (var0 == 0x13f)
    {
        BattleObject(0xd, 0x2, 0x63, 0x1);
    }
    else if (var0 == 0x145)
    {
        BattleObject(0xd, 0x2, 0x67, 0x1);
    }
    else if (var0 == 0x14b)
    {
        BattleObject(0xd, 0x2, 0x6b, 0x1);
    }
    else if (var0 == 0x151)
    {
        BattleObject(0xd, 0x2, 0x6f, 0x1);
    }
    WorkModule(0x16, 0x1e00007c);
    func_78(func_1742);
}

void func_1742()
{
    int var0;
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return;
    }
    var0 = func_1743();
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e00007c) == 0x1 && var0 == 0x1 && ControlModule(0x2712, 0) == 0x1 && global18 == 0)
    {
        func_16(0x96, 0x1);
        return;
    }
    if (var0 == 0x1 && global18 == 0)
    {
        func_16(0x95, 0);
        return;
    }
}

int func_1743()
{
    if (WorkModule(0x10, 0x21000011))
    {
        return 0x1;
    }
    return 0;
}

void func_1744()
{
    WorkModule(0, MotionModuleF(0x1), 0x1000006);
    if (!(global6 == 0x96 || global6 == 0x95))
    {
        func_1732();
    }
}

int func_1745()
{
    func_1746(0, 0, 0x40);
    return 0;
}

int func_1746(int arg0, int arg1, int arg2)
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x20001, 0x8000000, 0, 0);
    return 0;
}

void func_1747()
{
    int var0;
    float var1;
    float var2;
    int var3;
    float var4;
    var0 = func_1740() + 0x2;
    var1 = WorkModuleF(0, 0x30000e1);
    var2 = (float)MotionModule(0, var0);
    var3 = (int)(var2 / var1);
    WorkModule(0x7, var3, 0x11000006);
    var4 = WorkModuleF(0, 0x25);
    if (var4 > 0)
    {
        var3 = (int)((float)var3 * var4);
    }
    var1 = var2 / (float)var3;
    WorkModule(0x7, var3, 0x11000005);
    WorkModule(0x7, var3, 0x11000007);
    func_22(var0, 0, var1);
    func_78(func_1748);
}

void func_1748()
{
    int var0;
    var0 = func_1749();
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    else if (global18 == 0)
    {
        if (var0)
        {
            func_16(0x95, 0);
            return;
        }
        if (ControlModule(0x2713, 0) == 0x1)
        {
            func_16(0x95, 0x1);
            return;
        }
    }
}

int func_1749()
{
    if (StatusModule(0x6) != 0x1)
    {
        WorkModule(0xa, 0x11000005);
    }
    if (WorkModule(0x6, 0x11000005) <= 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1750()
{
    PhysicsModule(0x8);
    if (!(global6 == 0x95))
    {
        func_1732();
    }
}

int func_1751()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x33 || var0 == 0x34)
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0x860);
    }
    else
    {
        StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x10, 0x41, 0x860);
    }
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x20001, 0x8000000, 0x800, 0x4000);
    return 0;
}

void func_1752()
{
    int var0;
    int var1;
    float var2;
    float var3;
    WorkModule(0x2710, 0x21000012);
    var0 = ItemModule(0x11);
    if (var0 == 0x33 || var0 == 0x34)
    {
        func_33();
    }
    ControlModule(0x271b);
    var1 = func_1740();
    var2 = WorkModuleF(0, 0x1000006);
    var3 = 1.0f;
    var0 = ItemModule(0x11);
    if (var0 == 0x33 || var0 == 0x34)
    {
        var3 /= WorkModuleF(0, 0x3000100);
    }
    MotionModule(0x26, var1, var2, var3);
    if (var1 == 0x13b)
    {
        BattleObject(0xd, 0x2, 0x5b, 0x1);
    }
    else
    {
        if (var1 == 0x135)
        {
            BattleObject(0x35);
        }
        else if (var1 == 0x13f)
        {
            BattleObject(0x41);
        }
        else if (var1 == 0x145)
        {
            BattleObject(0x45);
        }
        else if (var1 == 0x14b)
        {
            BattleObject(0x4d);
        }
        else if (var1 == 0x151)
        {
            BattleObject(0x49);
        }
        var1++;
        if (MotionModule(0xc, var1) == 0x1)
        {
            WorkModule(0x11, 0x21000010);
        }
    }
    WorkModule(0x7, var1, 0x11000002);
    if (!StopModule(0x1))
    {
        func_1753();
    }
    global16 = func_1753;
    func_78(func_1754);
}

void func_1753()
{
    if (ControlModule(0x2713, 0) == 0x1)
    {
        WorkModule(0x11, 0x2100000e);
    }
    else if (ControlModule(0x2710, 0) == 0x1)
    {
        WorkModule(0x11, 0x2100000f);
    }
}

void func_1754()
{
    if (func_1730() == 0x1)
    {
        return;
    }
    if (WorkModule(0x10, 0x21000010) == 0x1)
    {
        if (WorkModule(0x10, 0x2100000d) == 0x1 && WorkModule(0x10, 0x2100000e) == 0 || WorkModule(0x10, 0x2100000d) == 0x1 && WorkModule(0x10, 0x2100000f) == 0x1)
        {
            func_22(WorkModule(0x6, 0x11000002), 0, func_1728());
            WorkModule(0x12, 0x21000010);
        }
    }
}

void func_1755()
{
    func_1732();
    if (ItemModule(0x11) == 0x33 || ItemModule(0x11) == 0x34)
    {
        
    }
}

int func_1756()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0x8000000, 0x800, 0x4000);
    return 0;
}

int func_1757()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x2f)
    {
        return 0x138;
    }
    else if (var0 == 0x33)
    {
        return 0x13c;
    }
    else if (var0 == 0x34)
    {
        return 0x13c;
    }
    else if (var0 == 0x38)
    {
        return 0x142;
    }
    else if (var0 == 0x35)
    {
        return 0x148;
    }
    else if (var0 == 0x3c)
    {
        return 0x14e;
    }
    else if (var0 == 0x3a)
    {
        WorkModule(0, ItemModuleF(0, 0) + 0, 0x1000007);
        return 0x154;
    }
    return 0x138;
}

void func_1758()
{
    int var0;
    var0 = func_1757();
    func_22(var0, 0, func_1728());
    if (var0 == 0x138)
    {
        BattleObject(0xd, 0x2, 0x58, 0x1);
        BattleObject(0x36);
    }
    else if (var0 == 0x13c)
    {
        BattleObject(0xd, 0x2, 0x5c, 0x1);
        BattleObject(0x3a);
    }
    else if (var0 == 0x142)
    {
        BattleObject(0xd, 0x2, 0x64, 0x1);
        BattleObject(0x42);
    }
    else if (var0 == 0x148)
    {
        BattleObject(0xd, 0x2, 0x68, 0x1);
        BattleObject(0x46);
    }
    else if (var0 == 0x14e)
    {
        BattleObject(0xd, 0x2, 0x6c, 0x1);
        BattleObject(0x4e);
    }
    else if (var0 == 0x154)
    {
        BattleObject(0xd, 0x2, 0x70, 0x1);
        BattleObject(0x4a);
    }
    func_78(func_1759);
}

void func_1759()
{
    if (func_1730() == 0x1)
    {
        return;
    }
}

void func_1760()
{
    func_1732();
}

void func_1761()
{
    if (global4 == 0x95 || global4 == 0x96)
    {
        func_344();
    }
}

void func_1762()
{
    if (global4 == 0x95 || global4 == 0x96)
    {
        func_348();
    }
    ItemModule(0x13, 0x5);
}

void func_1763()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    var0 = WorkModule(0x6, 0x11000003);
    EffectModule(0x8, var0, 0x1, 0x1);
    if (GroundModule(0x2722, 0x8))
    {
        var1 = GroundModuleF(0x3, 0x8);
        var2 = GroundModuleF(0x4, 0x8);
        var3 = GroundModuleF(0xc);
        PostureModule(0x3, var1, var2, var3);
        var4 = GroundModuleF(0xa);
        var5 = GroundModuleF(0xb);
        GroundModule(0x1a, var4, var5);
    }
    GroundModule(0x7, 0);
}

void func_1764()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    int var5;
    var0 = GroundModuleF(0x5, 0x8);
    var1 = GroundModuleF(0x6, 0x8);
    var2 = MathF(0x1, var0, var1);
    var3 = GroundModuleF(0x3, 0x8);
    var4 = GroundModuleF(0x4, 0x8);
    var5 = WorkModule(0x6, 0x11000003);
    EffectModule(0x17, var5, var3, var4, GroundModuleF(0xc));
    EffectModule(0x18, var5, 0, 0, -(var2 * (float)0xb4 / M_PI));
}

int func_1765()
{
    if (func_42())
    {
        WorkModule(0x2711, 0x20000071);
        return 0x1;
    }
    if (!WorkModule(0x10, 0x20000066) && global5 == 0x4d || global5 == 0x50 || global5 == 0x57 || global5 == 0x51)
    {
        WorkModule(0x2711, 0x20000071);
        WorkModule(0x2711, 0x20000066);
        StatusModule(0x2711, 0x57);
        return 0x1;
    }
    WorkModule(0x2711, 0x20000066);
    StatusModule(0x5, 0, 0x33, 0x1, 0, 0x1, 0, 0, 0x40, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x400000a, 0, 0);
    return 0;
}

void func_1766()
{
    WorkModule(0xa, 0x11000002);
}

void func_1767()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    WorkModule(0x7, WorkModule(0x6, 0x1200016e), 0x11000002);
    DamageModule(0xb, 0x2, WorkModuleF(0, 0x2000179) + 0);
    if (!StopModule(0x1))
    {
        func_1766();
    }
    global16 = func_1766;
    func_78(func_1768);
}

int func_1768()
{
    if (func_96() == 0x1)
    {
        func_16(0xc4, 0x1);
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xc4, 0);
        return 0x1;
    }
    if (WorkModule(0x6, 0x11000002) <= 0)
    {
        func_16(0xc3, 0);
        return 0x1;
    }
    return 0;
}

void func_1769()
{
    DamageModule(0xb, 0, 0 + 0);
}

void func_1770()
{
    int var0;
    int var1;
    int var2;
    int var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    float var11;
    float var12;
    float var13;
    float var14;
    float var15;
    float var16;
    int var17;
    var0 = WorkModule(0x6, 0x130000b5);
    var1 = WorkModule(0x10, 0x20000071);
    if (var1)
    {
        var2 = 0;
    }
    else
    {
        var2 = DamageModule(0);
    }
    var3 = 0;
    if (var2 == 0)
    {
        if (var0 == 0)
        {
            var3 = 0xc9;
        }
        else if (var0 == 0x1)
        {
            var3 = 0xc6;
        }
        else if (var0 == 0x2)
        {
            var3 = 0xc3;
        }
    }
    else if (var2 == 0x1)
    {
        if (var0 == 0)
        {
            var3 = 0xca;
        }
        else if (var0 == 0x1)
        {
            var3 = 0xc7;
        }
        else if (var0 == 0x2)
        {
            var3 = 0xc4;
        }
    }
    else if (var2 == 0x2)
    {
        if (var0 == 0)
        {
            var3 = 0xcb;
        }
        else if (var0 == 0x1)
        {
            var3 = 0xc8;
        }
        else if (var0 == 0x2)
        {
            var3 = 0xc5;
        }
    }
    func_22(var3, 0, 0);
    if (var1)
    {
        var4 = 0;
    }
    else
    {
        var4 = DamageModuleF(0x8);
    }
    var5 = WorkModuleF(0, 0x200016f) + WorkModuleF(0, 0x2000171) * sys_8(0) + WorkModuleF(0, 0x2000170) * (3.0f - (float)BattleObject(0x1b)) + WorkModuleF(0, 0x2000172) * var4 + WorkModuleF(0, 0x2000173) * DamageModuleF(0);
    var5 *= WorkModuleF(0, 0x30000fe);
    ControlModule(0x6, var5, WorkModuleF(0, 0x2000174), WorkModuleF(0, 0x2000175), 0xffffffff, 0x1);
    var6 = ModelModuleF(0, 0);
    var7 = ModelModuleF(0x1, 0);
    var8 = ModelModuleF(0, 0x3);
    var9 = ModelModuleF(0x1, 0x3);
    var10 = (var9 - var7) / (float)(WorkModule(0x6, 0x1200016e) - 0x1);
    WorkModule(0, var10 + 0, 0x1000006);
    var11 = GroundModuleF(0x5, 0x8);
    var12 = GroundModuleF(0x6, 0x8);
    var13 = MathF(0x1, var11, var12);
    var14 = GroundModuleF(0x3, 0x8);
    var15 = GroundModuleF(0x4, 0x8);
    var16 = WorkModuleF(0, 0x3000031);
    var17 = EffectModule(0x3, 0x1000044, var14, var15, PostureModuleF(0x3), 0, 0, -var13, var16, 0, 0xffffffff);
    WorkModule(0x7, var17, 0x11000003);
}

void func_1771()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    var0 = GroundModuleF(0x15);
    var1 = GroundModuleF(0x17);
    var2 = GroundModuleF(0x13);
    var3 = WorkModuleF(0, 0x1000007);
    if (var0 < var1)
    {
        var4 = var0;
    }
    else
    {
        var4 = var1;
    }
    var3 += WorkModuleF(0, 0x1000006);
    var5 = PostureModuleF(0x7);
    if (var2 + var3 + 1.0f * var5 > var4)
    {
        var3 = var4 - (var2 + 1.0f * var5);
    }
    func_1764();
    WorkModule(0, var3 + 0, 0x1000007);
    GroundModule(0x7, var3 / var5);
    var6 = PostureModuleF(0x1);
    var7 = PostureModuleF(0x2);
    var8 = PostureModuleF(0x3);
    PostureModule(0x3, var6, var7 - var3 / var5, var8);
}

int func_1772()
{
    return 0;
}

int func_1773()
{
    return 0;
}

void func_1774()
{
    
}

void func_1775()
{
    WorkModule(0x2711, 0x20000071);
    func_861();
    if (global6 != 0xc3)
    {
        func_1763();
    }
}

int func_1776()
{
    StatusModule(0x5, 0, 0x33, 0x1, 0, 0x1, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x40);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x400000a, 0, 0);
    return 0;
}

void func_1777()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    DamageModule(0xb, 0x2, WorkModuleF(0, 0x2000179) + 0);
    BattleObject(0x64, 0x1);
    func_78(func_1778);
}

void func_1778()
{
    if (func_96() == 0x1)
    {
        func_16(0xc4, 0x1);
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_16(0xc4, 0);
        return 0x1;
    }
    if (func_1781())
    {
        return 0x1;
    }
}

void func_1779()
{
    func_1769();
    BattleObject(0x64, 0);
}

void func_1780()
{
    
}

int func_1781()
{
    if (global3 == 0)
    {
        if (func_1783() != 0)
        {
            return 0x1;
        }
    }
    if (func_1784() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1782()
{
    
}

int func_1783()
{
    if (GroundModule(0x2722, 0x8))
    {
        func_1764();
    }
    return 0;
}

int func_1784()
{
    return 0;
}

void func_1785()
{
    
}

void func_1786()
{
    func_1763();
}

void func_1787()
{
    WorkModule(0x2, 1.0f, 0x1000008);
    if (WorkModuleF(0, 0x1000008) >= WorkModuleF(0, 0x2000177))
    {
        WorkModule(0x19, 0x1f000008);
        WorkModule(0x19, 0x1f00000a);
        WorkModule(0x19, 0x1f00000b);
        WorkModule(0x19, 0x1f00000c);
        WorkModule(0x19, 0x1f00000d);
        WorkModule(0x19, 0x1f00000e);
        WorkModule(0x19, 0x1f00000f);
        WorkModule(0x19, 0x1f000010);
        WorkModule(0x19, 0x1f000011);
        func_100(0x4);
    }
}

int func_1788()
{
    if (func_470() != 0)
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0x1, 0x1, 0, 0, 0x2, 0, 0);
    return 0;
}

void func_1789()
{
    func_22(0x19, 0, 1.0f);
    DamageModule(0xb, 0, 0 + 0);
    if (!StopModule(0x1))
    {
        func_1787();
    }
    global16 = func_1787;
    func_78(func_1790);
}

void func_1790()
{
    if (func_41() != 0)
    {
        return;
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    func_1793();
}

void func_1791()
{
    
}

void func_1792()
{
    float var0;
    var0 = WorkModuleF(0, 0x3000158) * WorkModuleF(0, 0x2000176);
    KineticModule(0, 0);
    KineticModule(0x11, 0x1, var0);
    KineticModule(0x11, 0x3, 0, 0);
    KineticModule(0x11, 0x2, 0, 0);
    WorkModule(0, 0 + 0, 0x1000008);
}

int func_1793()
{
    if (global3 == 0)
    {
        if (func_1795() != 0)
        {
            return 0x1;
        }
    }
    if (func_1796() != 0)
    {
        return 0x1;
    }
    return 0;
}

void func_1794()
{
    
}

int func_1795()
{
    return 0;
}

int func_1796()
{
    return 0;
}

void func_1797()
{
    
}

void func_1798()
{
    
}

void func_1799()
{
    BattleObject(0x1e);
}

void func_1800(int arg0)
{
    BattleObject(0x1f, arg0);
}

int func_1801()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0x1, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1802()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    BattleObject(0xa, 0x1);
    func_22(0xffffffff, 0, 1.0f);
    WorkModule(0x19, 0x1f000008);
    func_78(func_1803);
}

void func_1803()
{
    func_1807();
    if (func_812())
    {
        return;
    }
    if (WorkModule(0x15, 0x1e00000d) == 0x1 && global18 == 0)
    {
        func_16(0x4d, 0);
        return;
    }
    if (func_806() == 0x1)
    {
        return;
    }
    if (func_807() == 0x1)
    {
        return;
    }
}

void func_1804()
{
    float var0;
    float var1;
    var0 = GroundModuleF(0xa);
    var1 = GroundModuleF(0xb);
    GroundModule(0x1a, var0, var1);
}

void func_1805()
{
    int var0;
    func_1799();
    WorkModule(0x7, 0, 0x11000005);
    var0 = WorkModule(0x6, 0x10000017);
    if (var0 == 0xa)
    {
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x2710, 0x2100000d);
    }
    else if (var0 == 0xb)
    {
        WorkModule(0x7, 0, 0x11000002);
        WorkModule(0x2710, 0x2100000d);
    }
    else if (var0 == 0xc)
    {
        WorkModule(0x7, 0x1, 0x11000002);
        WorkModule(0x2710, 0x2100000d);
    }
    else if (var0 == 0xd)
    {
        WorkModule(0x7, 0x1, 0x11000002);
        WorkModule(0x2710, 0x2100000d);
    }
    BattleObject(0x20);
    WorkModule(0x2710, 0x20000041);
    WorkModule(0, WorkModuleF(0, 0x200019b) + 0, 0x12);
}

void func_1806()
{
    int var0;
    float var1;
    float var2;
    int var3;
    var0 = WorkModule(0x6, 0x11000002);
    if (var0 == 0)
    {
        if (global38 & 0x1 || global38 & 0x4)
        {
            WorkModule(0x7, 0x1, 0x11000002);
            BattleObject(0x21);
        }
    }
    else if (var0 == 0x2)
    {
        if (WorkModule(0x10, 0x2100000e))
        {
            if (WorkModule(0x10, 0x2100000f))
            {
                WorkModule(0x2711, 0x20000041);
                AreaModule(0x2710, 0x1);
                var1 = PostureModuleF(0x1);
                var2 = PostureModuleF(0x2);
                GroundModule(0x1a, var1, var2);
                func_16(0x4c, 0);
            }
        }
        else
        {
            var3 = WorkModule(0x6, 0x11000005);
            if (var3 != 0)
            {
                if (KineticModuleF(0x3, 0x3) < WorkModuleF(0, 0x2000106))
                {
                    EffectModule(0x6, var3);
                    WorkModule(0x7, 0, 0x11000005);
                }
            }
            if (WorkModule(0x10, 0x2100000d) == 0x1)
            {
                if (KineticModuleF(0x3, 0x3) < WorkModuleF(0, 0x1000006))
                {
                    func_16(0x4c, 0);
                }
            }
            WorkModule(0x2711, 0x20000041);
        }
    }
}

void func_1807()
{
    
}

void func_1808()
{
    func_1800(0);
    VisibilityModule(0x2710, 0x1);
}

int func_1809()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x1, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1810()
{
    if (WorkModule(0x10, 0x2000000b) == 0x1)
    {
        ItemModule(0x8);
    }
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    CancelModule(0x2712);
    func_78(func_1811);
}

void func_1811()
{
    
}

void func_1812()
{
    
}

void func_1813()
{
    int var0;
    int var1;
    int var2;
    float var3;
    func_1799();
    BattleObject(0x22);
    var0 = WorkModule(0x6, 0x10000017);
    if (var0 == 0x13 || var0 == 0x15)
    {
        var3 = WorkModuleF(0, 0x1000006) - PostureModuleF(0x1);
        if (func_13(var3) < 1.0f)
        {
            var2 = 0x33;
            if (WorkModule(0x10, 0x2100000d) == 0)
            {
                var1 = 0xb;
                WorkModule(0x7, 0x2, 0x11000002);
            }
            else
            {
                var1 = 0;
                WorkModule(0x7, 0x3, 0x11000002);
            }
        }
        else if (var3 * PostureModuleF(0) < 0)
        {
            var1 = 0x10;
            var2 = 0x33;
            WorkModule(0x7, 0, 0x11000002);
        }
        else
        {
            var1 = 0xb;
            var2 = 0xe;
            WorkModule(0x7, 0x1, 0x11000002);
        }
        if (MotionModule(0x7) != var1)
        {
            func_22(var1, 0, 1.0f);
        }
        GroundModule(0x2710, 0x2);
        func_20(0);
        KineticModule(0, var2);
    }
    else if (var0 == 0x14)
    {
        var1 = 0x3f;
        func_22(var1, 0, 1.0f);
        GroundModule(0x2710, 0x5);
        func_20(0x2);
        KineticModule(0, 0x33);
    }
}

void func_1814()
{
    int var0;
    int var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    float var9;
    float var10;
    var0 = WorkModule(0x6, 0x10000017);
    if (var0 == 0x13 || var0 == 0x15)
    {
        var1 = WorkModule(0x6, 0x11000002);
        if (var1 == 0)
        {
            if (MotionModule(0x2712) == 0x1)
            {
                PostureModule(0x1);
                PostureModule(0x2);
                WorkModule(0x7, 0x1, 0x11000002);
                func_22(0xb, 0, 1.0f);
                KineticModule(0, 0xe);
            }
        }
        else if (var1 == 0x1)
        {
            var2 = WorkModuleF(0, 0x1000006) - PostureModuleF(0x1);
            if (var2 * PostureModuleF(0) < 0)
            {
                KineticModule(0, 0x33);
                if (WorkModule(0x10, 0x2100000d) == 0)
                {
                    WorkModule(0x7, 0x2, 0x11000002);
                }
                else
                {
                    func_22(0, 0, 1.0f);
                    WorkModule(0x7, 0x3, 0x11000002);
                }
            }
        }
        else if (var1 == 0x2)
        {
            if (PostureModuleF(0) < 0)
            {
                var3 = -90.0f;
            }
            else
            {
                var3 = 90.0f;
            }
            var4 = PostureModuleF(0x4);
            var5 = PostureModuleF(0x5);
            var6 = PostureModuleF(0x6);
            var7 = var3 - var5;
            var5 += var7 * 0.4699999988079071f;
            PostureModule(0x4, var4, var5, var6);
            var8 = PostureModuleF(0x1);
            var9 = PostureModuleF(0x2);
            var10 = PostureModuleF(0x3) - 0.4000000059604645f;
            PostureModule(0x3, var8, var9, var10);
        }
        else if (var1 == 0x3)
        {
            if (MotionModuleF(0x1) >= (float)MotionModule(0))
            {
                MotionModule(0x2711, 0);
            }
        }
    }
    else if (var0 == 0x14)
    {
        var8 = PostureModuleF(0x1);
        var9 = PostureModuleF(0x2);
        var10 = PostureModuleF(0x3);
        var8 += (WorkModuleF(0, 0x1000006) - var8) * 0.05000000074505806f;
        var9 += (WorkModuleF(0, 0x1000007) - var9) * 0.05000000074505806f;
        var10 -= 0.4000000059604645f;
        PostureModule(0x3, var8, var9, var10);
    }
}

void func_1815()
{
    func_1800(0);
}

int func_1816()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0x100000, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_1817()
{
    GroundModule(0x272a);
    func_1818();
    func_78(func_1819);
}

void func_1818()
{
    float var0;
    float var1;
    var0 = 1.0f;
    var1 = 0;
    func_22(0x18, var0, var1);
    WorkModule(0x7, 0x5, 0x11000000);
}

void func_1819()
{
    
}

void func_1820()
{
    
}

void func_1821()
{
    func_1799();
    BattleObject(0x2c);
}

void func_1822()
{
    
}

void func_1823()
{
    int var0;
    func_1800(0);
    var0 = WorkModule(0x6, 0x1200007f);
    WorkModule(0x7, var0, 0x10000012);
}

int func_1824()
{
    if (func_470() != 0)
    {
        return 0x1;
    }
    StatusModule(0x5, 0x2, 0x1, 0x5, 0x4, 0, 0x100000, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0x1, 0, 0, 0, 0x4);
    return 0;
}

void func_1825()
{
    float var0;
    float var1;
    if (WorkModule(0x10, 0x21000014))
    {
        printf("status_GimmickSpringJump from tokusetsu ring.");
    }
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
    ControlModule(0x2714, 0xd, 0);
    func_492();
}

void func_1826()
{
    float var0;
    float var1;
    var0 = GroundModuleF(0xa);
    var1 = GroundModuleF(0xb);
    GroundModule(0x1a, var0, var1);
}

int func_1827()
{
    StatusModule(0x5, 0, 0xf, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1828()
{
    func_22(0xc8, 0, 1.0f);
    func_78(func_1829);
}

void func_1829()
{
    if (global18 == 0x2)
    {
        func_16(0x4c, 0);
        return;
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_1830()
{
    
}

int func_1831()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1832()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    func_22(0xffffffff, 0, 1.0f);
    func_78(func_1833);
}

void func_1833()
{
    
}

void func_1834()
{
    
}

void func_1835()
{
    func_1799();
    BattleObject(0x51);
}

void func_1836()
{
    func_1800(0x1);
}

int func_1837()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1838()
{
    AreaModule(0x2710, 0);
    DamageModule(0x6, 0x1);
    MotionModule(0x4, 0);
    MotionModule(0x5, 0);
    func_78(func_1839);
}

void func_1839()
{
    
}

void func_1840()
{
    float var0;
    float var1;
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
}

void func_1841()
{
    func_1799();
}

void func_1842()
{
    func_1800(0);
}

int func_1843()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x9e2, 0, 0);
    return 0;
}

void func_1844()
{
    AreaModule(0x2710, 0);
    MotionModule(0x4, 0);
    WorkModule(0x7, 0x4, 0x11000003);
    func_78(func_1845);
}

int func_1845()
{
    if (WorkModule(0x10, 0x2100000e))
    {
        if (WorkModule(0xf, 0x11000002))
        {
            func_16(0x4c, 0);
            return;
        }
        if (WorkModule(0x6, 0x11000003) <= 0)
        {
            if (func_812())
            {
                return 0x1;
            }
            if (global18 == 0)
            {
                func_16(0x4d, 0);
                return 0x1;
            }
            if (func_806() == 0x1)
            {
                return 0x1;
            }
            if (func_807() == 0x1)
            {
                return 0x1;
            }
        }
    }
    return 0;
}

void func_1846()
{
    
}

void func_1847()
{
    func_1799();
}

void func_1848()
{
    float var0;
    float var1;
    float var2;
    func_1800(0);
    var0 = KineticModuleF(0x4);
    var1 = KineticModuleF(0x5);
    var2 = KineticModuleF(0xb, 0x1);
    printf("damage x: %f y: %f, gravity y: %f", var0, var1, var2);
    KineticModule(0x11, 0x1, var2 + var1);
    KineticModule(0xd, var0, 0);
}

int func_1849()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1850()
{
    float var0;
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    BattleObject(0x6b, 0x1);
    func_22(0x12, 0, WorkModuleF(0, 0x200021d));
    var0 = (float)WorkModule(0x6, 0x120002e7);
    var0 += DamageModuleF(0) * WorkModuleF(0, 0x20002e8);
    ControlModule(0x6, var0, WorkModuleF(0, 0x20002e9), WorkModuleF(0, 0x20002ea));
    func_78(func_1851);
}

void func_1851()
{
    if (ControlModuleF(0x5) <= 0)
    {
        WorkModule(0x2710, 0x21000005);
        func_16(0xb, 0x1);
        return 0x1;
    }
}

void func_1852()
{
    BattleObject(0x6b, 0);
}

void func_1853()
{
    func_1799();
    BattleObject(0x52);
}

void func_1854()
{
    func_1800(0x1);
}

int func_1855()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1856()
{
    float var0;
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    MotionModule(0x4, 0);
    var0 = (float)WorkModule(0x6, 0x120002eb);
    var0 += DamageModuleF(0) * WorkModuleF(0, 0x20002ec);
    ControlModule(0x6, var0, WorkModuleF(0, 0x20002ed), WorkModuleF(0, 0x20002ee));
    WorkModule(0, var0 + 0, 0x1000006);
    func_78(func_1857);
}

void func_1857()
{
    int var0;
    var0 = 0;
    if (WorkModule(0x10, 0x2100000e))
    {
        var0 = 0x1;
    }
    if (ControlModuleF(0x5) <= 0)
    {
        var0 = 0x1;
        WorkModule(0x2710, 0x2100000d);
    }
    if (var0)
    {
        if (global18 == 0x2)
        {
            func_16(0xe, 0);
        }
        else if (WorkModule(0x10, 0x2100000e) && WorkModule(0x10, 0x21000010))
        {
            func_16(0x63, 0);
        }
        else
        {
            MotionModule(0x4, 1.0f);
            func_16(0, 0);
        }
        return 0x1;
    }
}

void func_1858()
{
    float var0;
    float var1;
    HitModule(0x2710, 0);
    AreaModule(0x2710, 0x1);
    VisibilityModule(0x2710, 0x1);
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
}

void func_1859()
{
    func_1799();
}

void func_1860()
{
    func_1800(0x1);
}

int func_1861()
{
    StatusModule(0x5, 0x4, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xbe2, 0, 0);
    return 0;
}

void func_1862()
{
    AreaModule(0x2710, 0);
    func_78(func_1863);
}

void func_1863()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        if (StatusModule(0) == 0x141)
        {
            func_16(0xe, 0);
            return;
        }
    }
}

void func_1864()
{
    float var0;
    float var1;
    AreaModule(0x2710, 0x1);
    VisibilityModule(0x2710, 0x1);
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
}

void func_1865()
{
    func_1799();
}

void func_1866()
{
    func_1800(0x1);
}

int func_1867()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0x1, 0, 0x400002, 0, 0);
    return 0;
}

void func_1868()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    func_22(0x2e, 0, 1.0f);
    LinkModule(0x2716, 0, 0x3);
    func_78(func_1869);
}

void func_1869()
{
    
}

void func_1870()
{
    
}

int func_1871()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_1872()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    WorkModule(0x2711, 0x2000001c);
    func_22(WorkModule(0x6, 0x11000005), 0, 3.0f);
    func_78(func_1873);
}

void func_1873()
{
    
}

void func_1874()
{
    if (global6 != 0xe2)
    {
        CameraModule(0x6, 0x1, 0xffffffff);
    }
}

int func_1875()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0x1, 0, 0x2, 0, 0);
    return 0;
}

void func_1876()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    func_22(0xffffffff, 0, 1.0f);
    func_78(func_1877);
}

void func_1877()
{
    
}

void func_1878()
{
    CameraModule(0x6, 0x1, 0xffffffff);
}

int func_1879()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x3ea, 0, 0);
    return 0;
}

void func_1880()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    if (WorkModule(0x10, 0x2100000d))
    {
        func_22(0xffffffff, 0, 1.0f);
    }
    else
    {
        func_22(0xffffffff, 0, 1.0f);
    }
    func_78(func_1881);
}

void func_1881()
{
    
}

void func_1882()
{
    
}

int func_1883()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0x1, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1884()
{
    if (WorkModuleF(0, 0x1000006) < -0.5f || WorkModuleF(0, 0x1000006) > 0.5f)
    {
        func_22(0xfe, 0, 1.0f);
    }
    else
    {
        func_22(0xcc, 0, 1.0f);
    }
    func_78(func_1885);
}

void func_1885()
{
    
}

void func_1886()
{
    
}

int func_1887()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0x2, 0, 0);
    return 0;
}

void func_1888()
{
    func_22(0xcc, 0, 1.0f);
    func_78(func_1889);
}

void func_1889()
{
    
}

void func_1890()
{
    
}

int func_1891()
{
    printf("status_pre_BittenWario");
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1892()
{
    printf("status_BittenWario");
    ItemModule(0x16, 0);
    if (!StopModule(0x1))
    {
        func_1894();
    }
    global16 = func_1894;
    func_78(func_1893);
}

void func_1893()
{
    printf("status_BittenWario_Main");
}

void func_1894()
{
    printf("sub_status_BittenWario_uniq");
    if (func_96())
    {
        printf("clatter_recover");
        LinkModule(0x2713, 0, 0x10);
    }
}

int func_1895()
{
    printf("status_pre_BittenWarioEnd");
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1896()
{
    printf("status_BittenWarioEnd");
    ItemModule(0x16, 0);
    func_78(func_1897);
}

void func_1897()
{
    printf("status_BittenWarioEnd_Main");
}

int func_1898()
{
    printf("status_pre_BittenWarioStart 111");
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1899()
{
    printf("status_BittenWarioStart");
    ItemModule(0x16, 0);
    LinkModule(0x2716, 0, 0x3);
    func_78(func_1900);
}

void func_1900()
{
    if (MotionModuleF(0x1) >= WorkModuleF(0, 0x1000006))
    {
        func_16(0xe7);
        return;
    }
}

int func_1901()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3ea, 0, 0);
    return 0;
}

void func_1902()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    func_1905();
    func_78(func_1903);
}

void func_1903()
{
    int var0;
    int var1;
    var0 = StatusModule(0x6);
    var1 = 0;
    if (!var0)
    {
        if (global19 == 0 && global18 == 0x2)
        {
            var1 = 0x1;
        }
        else if (global19 == 0x2 && global18 == 0)
        {
            var1 = 0x1;
        }
    }
    if (var1)
    {
        func_1905();
    }
}

void func_1904()
{
    
}

void func_1905()
{
    int var0;
    if (global18 == 0)
    {
        if (!WorkModule(0x10, 0x20000040))
        {
            GroundModule(0x2710, 0x1);
            var0 = WorkModule(0x6, 0x11000002);
            if (WorkModule(0x10, 0x2100000d))
            {
                func_22(var0, 0, 1.0f);
            }
            else
            {
                func_23(var0);
                WorkModule(0x2710, 0x2100000d);
            }
        }
    }
    else if (!WorkModule(0x10, 0x20000040))
    {
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_22(0x88, 0, 1.0f);
        }
        else
        {
            func_23(0x88);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

void func_1906()
{
    
}

void func_1907()
{
    printf("sub_uniq_process_capture_yoshi_exec");
    if (WorkModule(0x10, 0x20000040) == 0)
    {
        printf("sub_uniq_process_capture_yoshi_exec false");
        func_1093();
    }
}

int func_1908()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x4, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_1909()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    BattleObject(0xa, 0x1);
    func_78(func_1910);
}

void func_1910()
{
    
}

void func_1911()
{
    
}

int func_1912()
{
    float var0;
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x400003, 0, 0);
    var0 = -LinkModuleF(0x7, 0);
    PostureModule(0, var0);
    PostureModule(0x2);
    return 0;
}

void func_1913()
{
    func_1090();
    func_1905();
    func_78(func_1914);
}

void func_1914()
{
    func_1094();
}

void func_1915()
{
    
}

int func_1916()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0x1c000, 0x3c, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xb, 0, 0);
    return 0;
}

void func_1917()
{
    if (!StopModule(0x1))
    {
        func_1103();
    }
    global16 = func_1103;
    func_78(func_1918);
}

void func_1918()
{
    if (func_1104() == 0x1)
    {
        return;
    }
    func_1105();
}

void func_1919()
{
    
}

int func_1920()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0x1c000, 0x3c, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xf, 0, 0);
    return 0;
}

void func_1921()
{
    WorkModule(0x16, 0x1e000025);
    WorkModule(0x16, 0x1e000024);
    func_1113();
    func_78(func_1922);
}

void func_1922()
{
    if (WorkModule(0x15, 0x1e000024) == 0x1 && MotionModule(0x2712))
    {
        func_16(0xef, 0);
        return 0x1;
    }
    if (WorkModule(0x15, 0x1e000025) == 0x1 && ControlModuleF(0x5) <= 0)
    {
        func_16(0x42, 0);
        return 0x1;
    }
}

void func_1923()
{
    
}

void func_1924()
{
    
}

int func_1925()
{
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return 0;
}

void func_1926()
{
    func_1924();
}

int func_1927()
{
    if (func_1925())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x85, 0);
            return 0x1;
        }
    }
    return 0;
}

void func_1928()
{
    func_1924();
}

void func_1929()
{
    if (func_1925())
    {
        return 0x1;
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_16(0, 0);
        return 0x1;
    }
}

int func_1930()
{
    StatusModule(0x5, 0, 0x52, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x3, 0x10000, 0, 0);
    return 0;
}

void func_1931()
{
    func_1926();
    func_22(0x10b, 0, 1.0f);
    func_78(func_1932);
}

void func_1932()
{
    if (func_1927())
    {
        return;
    }
}

void func_1933()
{
    
}

int func_1934()
{
    StatusModule(0x5, 0, 0x20, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x3, 0x10004, 0, 0);
    return 0;
}

void func_1935()
{
    WorkModule(0x7, WorkModule(0x6, 0x1200008e), 0x1000000a);
    func_1926();
    func_22(0x10a, 0, 1.0f);
    PhysicsModule(0x9);
    func_78(func_1936);
}

void func_1936()
{
    if (global18 == 0x2)
    {
        if (GroundModule(0x2727))
        {
            func_16(0x7d, 0);
            return;
        }
    }
    if (func_1927())
    {
        return;
    }
}

void func_1937()
{
    WorkModule(0x2711, 0x20000011);
}

int func_1938()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x10000, 0, 0);
    return 0;
}

void func_1939()
{
    WorkModule(0x7, WorkModule(0x6, 0x1200008e), 0x11000002);
    func_1924();
    func_22(0x10c, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_1940();
    }
    global16 = func_1940;
    PhysicsModule(0x9);
    func_78(func_1941);
}

void func_1940()
{
    if (WorkModule(0x6, 0x11000002) > 0)
    {
        WorkModule(0xa, 0x11000002);
    }
}

void func_1941()
{
    float var0;
    float var1;
    if (global18 == 0)
    {
        if (ControlModule(0x2710, 0))
        {
            func_16(0x87, 0x1);
            return;
        }
        if (ControlModule(0x2710, 0x1))
        {
            func_16(0x87, 0x1);
            return;
        }
        var0 = WorkModuleF(0, 0x200005d);
        if (func_88() >= var0)
        {
            if (ControlModule(0x271d))
            {
                func_16(0x88, 0x1);
                return;
            }
        }
        if (func_89() >= var0)
        {
            if (ControlModule(0x271d))
            {
                func_16(0x89, 0x1);
                return;
            }
        }
        var1 = WorkModuleF(0, 0x200005c);
        if (global32 >= var1)
        {
            if (!ControlModule(0x271d))
            {
                func_16(0x86, 0x1);
                return;
            }
        }
        if (WorkModule(0x6, 0x11000002) <= 0)
        {
            func_16(0x86, 0);
            return;
        }
    }
    if (func_1925())
    {
        return;
    }
}

void func_1942()
{
    
}

int func_1943()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1944()
{
    func_1928();
    func_22(0x10d, 0, 1.0f);
    func_78(func_1945);
}

void func_1945()
{
    if (func_1929())
    {
        return;
    }
}

void func_1946()
{
    
}

int func_1947()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0x1, 0x20);
    return 0;
}

void func_1948()
{
    func_1928();
    func_22(0x10e, 0, 1.0f);
    func_78(func_1949);
}

void func_1949()
{
    if (func_1929())
    {
        return;
    }
}

void func_1950()
{
    
}

int func_1951()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x80000, 0, 0x1);
    return 0;
}

void func_1952()
{
    func_1928();
    func_22(0x10f, 0, 1.0f);
    func_78(func_1953);
}

void func_1953()
{
    if (func_1929())
    {
        return;
    }
}

void func_1954()
{
    
}

int func_1955()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x80000, 0, 0x1);
    return 0;
}

void func_1956()
{
    func_1928();
    func_22(0x110, 0, 1.0f);
    func_78(func_1957);
}

void func_1957()
{
    if (func_1929())
    {
        return;
    }
}

void func_1958()
{
    
}

int func_1959()
{
    StatusModule(0x5, 0x2, 0x5c, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0x1, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1960()
{
    MotionModule(0x4, 0);
    func_38();
    func_40();
    func_78(func_1961);
}

void func_1961()
{
    if (global18 == 0x2)
    {
        if (func_58())
        {
            return;
        }
        if (func_59())
        {
            return;
        }
        if (func_61())
        {
            return;
        }
        if (func_62())
        {
            return;
        }
        if (func_63())
        {
            return;
        }
    }
    else
    {
        if (func_43())
        {
            return;
        }
        if (func_44())
        {
            return;
        }
        if (func_46())
        {
            return;
        }
        if (func_47())
        {
            return;
        }
        if (func_48())
        {
            return;
        }
        if (func_49())
        {
            return;
        }
    }
}

void func_1962()
{
    
}

int func_1963()
{
    StatusModule(0x5, 0x2, 0x2e, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_1964()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x15, 0x3, -1.0f, -1.0f);
    KineticModule(0xb, 0x3);
    func_22(0xd4, 0, 1.0f);
    GroundModule(0x15, 0x1);
    var0 = DamageModuleF(0);
    var1 = WorkModuleF(0, 0x20001dd);
    var2 = 1.0f;
    var3 = WorkModuleF(0, 0x20001df);
    var4 = WorkModuleF(0, 0x20001de);
    if (9.999999747378752e-06f < var4)
    {
        if (var0 < var4)
        {
            var3 = var3 * (var4 - var0) / var4;
        }
        else
        {
            var3 = 0;
        }
    }
    else
    {
        var3 = 0;
    }
    ControlModule(0x6, var1, var2, var3);
    CaptureModule(0xa);
    func_78(func_1965);
}

void func_1965()
{
    float var0;
    float var1;
    int var2;
    float var3;
    if (MotionModule(0x2712))
    {
        func_22(0xd4, 0, 1.0f);
    }
    if (func_96())
    {
        printf("clatter_recover");
        func_16(0x43, 0);
        return 0x1;
    }
    var0 = CaptureModuleF(0x1);
    var1 = CaptureModuleF(0x2);
    if (var0 < 0)
    {
        var2 = 0x50;
    }
    else
    {
        var2 = 0xa0;
    }
    if (GroundModule(0x2722, var2) == 0x1)
    {
        if (WorkModule(0x10, 0x2100000f) == 0x1)
        {
            var0 = var1 = 0;
        }
        else
        {
            WorkModule(0x2710, 0x2100000f);
        }
    }
    else
    {
        WorkModule(0x2711, 0x2100000f);
    }
    var3 = 0.20000000298023224f;
    KineticModule(0x11, 0x3, var0 * var3, var1 * var3);
    CaptureModule(0xa);
}

void func_1966()
{
    CaptureModule(0xa);
}

void func_1967()
{
    if (global6 == 0x43)
    {
        PostureModule(0, -LinkModuleF(0x7, 0));
        PostureModule(0x2);
    }
    if (global6 != 0x42)
    {
        LinkModule(0x2713, 0, 0x28);
    }
    if (LinkModule(0x2, 0))
    {
        LinkModule(0x6, 0);
    }
    ControlModule(0x6, 0, 0, 0);
}

int func_1968()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_1969()
{
    VisibilityModule(0x2710, 0);
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    HitModule(0x2710, 0x2);
    func_22(0xffffffff, 0, 1.0f);
    func_78(func_1970);
}

void func_1970()
{
    if (ControlModuleF(0x5) <= 0)
    {
        func_16(0x43, 0);
        return;
    }
}

void func_1971()
{
    VisibilityModule(0x2710, 0x1);
    AreaModule(0x2710, 0x1);
    ItemModule(0xf, 0x1);
    ItemModule(0x16, 0x1);
}

int func_1972()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_1973()
{
    float var0;
    var0 = PostureModuleF(0x7);
    WorkModule(0, var0 + 0, 0x1000006);
    WorkModule(0x7, 0xffffffff, 0x11000002);
    WorkModule(0x7, 0xffffffff, 0x11000003);
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    func_22(0x2e, 0, 1.0f);
    func_78(func_1974);
}

void func_1974()
{
    if (WorkModule(0x6, 0x11000002) < 0 || WorkModule(0x6, 0x11000003) < 0)
    {
        return;
    }
    func_1975();
}

void func_1975()
{
    int var0;
    float var1;
    float var2;
    var0 = WorkModule(0x6, 0x11000003);
    if (var0 > 0)
    {
        var0--;
        if (var0 == 0)
        {
            VisibilityModule(0x2710, 0);
            ItemModule(0xf, 0);
            ItemModule(0x16, 0);
            WorkModule(0x2710, 0x2100000d);
        }
        else
        {
            var1 = (float)var0 * 1.0f / (float)WorkModule(0x6, 0x11000002);
            var2 = WorkModuleF(0, 0x1000006) * var1;
            PostureModule(0x2713, var2);
        }
        WorkModule(0x7, var0, 0x11000003);
    }
}

void func_1976()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000006);
    PostureModule(0x2713, var0);
    VisibilityModule(0x2710, 0x1);
}

int func_1977()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_1978()
{
    WorkModule(0x11, 0x20000001);
    HitModule(0x271a, 0x1);
    AreaModule(0x2710, 0);
    BattleObject(0x29);
}

void func_1979()
{
    MotionModule(0x4, 0);
    func_78(func_1980);
}

void func_1980()
{
    
}

void func_1981()
{
    HitModule(0x271a, 0);
}

void func_1982()
{
    VisibilityModule(0x2710, 0x1);
    MotionModule(0x4, WorkModuleF(0, 0x1000006));
    BattleObject(0x82, 0x1);
}

int func_1983()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x3e8, 0, 0);
    return 0;
}

void func_1984()
{
    BattleObject(0x82, 0);
    WorkModule(0, MotionModuleF(0x9) + 0, 0x1000006);
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    MotionModule(0x4, 0);
    WorkModule(0x2710, 0x20000001);
    EffectModule(0x2726, 0x2a);
    SoundModule(0x272c, 0x4a60051);
    func_78(func_1985);
}

int func_1985()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        WorkModule(0x2711, 0x2100000d);
        BattleObject(0x58);
        return 0x1;
    }
    return 0;
}

void func_1986()
{
    WorkModule(0x2711, 0x20000001);
    if (global6 != 0x103)
    {
        func_1982();
    }
}

int func_1987()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0, 0, 0x3e8, 0, 0);
    return 0;
}

void func_1988()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    VisibilityModule(0x2710, 0);
    EffectModule(0x2726, 0x2b);
    SoundModule(0x272c, 0x4a60052);
    func_78(func_1989);
}

int func_1989()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return 0;
}

void func_1990()
{
    func_1982();
}

int func_1991()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x2, 0, 0, 0, 0, 0x10c0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

void func_1992()
{
    WorkModule(0x2711, 0x20000003);
    func_1994();
    func_78(func_1993);
}

void func_1993()
{
    if (global18 == 0x2)
    {
        if (GroundModule(0x2722, 0x6))
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (global18 == 0)
    {
        if (GroundModule(0x2722, 0x6))
        {
            func_16(0, 0);
            return;
        }
    }
    if (func_85() >= WorkModuleF(0, 0x200018a))
    {
        if (global20 >= WorkModuleF(0, 0x200018b))
        {
            func_16(0x106, 0x1);
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        func_16(0x106, 0x1);
        return;
    }
    if (func_43())
    {
        return 0x1;
    }
    if (func_44())
    {
        return 0x1;
    }
    if (func_47())
    {
        return 0x1;
    }
    if (func_55())
    {
        return 0x1;
    }
    if (global19 == 0x2 && global18 == 0 || global19 == 0 && global18 == 0x2)
    {
        func_1994();
    }
}

void func_1994()
{
    int var0;
    int var1;
    int var2;
    int var3;
    var0 = 0x1b7;
    var1 = 0x1b8;
    var2 = 0x1b9;
    var3 = 0x1ba;
    if (WorkModule(0x6, 0x13000121) == 0x1)
    {
        var1 = 0x1b7;
        var3 = 0x1b9;
    }
    if (global18 == 0)
    {
        GroundModule(0x2710, 0x1);
        WorkModule(0x19, 0x1f000000);
        WorkModule(0x19, 0x1f000001);
        WorkModule(0x19, 0x1f000003);
        WorkModule(0x1a, 0x1f000008);
        if (PostureModuleF(0) == 1.0f)
        {
            if (WorkModule(0x10, 0x21000004))
            {
                func_23(var0);
            }
            else
            {
                func_22(var0, 0, 1.0f);
                WorkModule(0x2710, 0x21000004);
            }
        }
        else if (WorkModule(0x10, 0x21000004))
        {
            func_23(var1);
        }
        else
        {
            func_22(var1, 0, 1.0f);
            WorkModule(0x2710, 0x21000004);
        }
    }
    else if (global18 == 0x2)
    {
        GroundModule(0x2710, 0x5);
        WorkModule(0x1a, 0x1f000000);
        WorkModule(0x1a, 0x1f000001);
        WorkModule(0x1a, 0x1f000003);
        WorkModule(0x19, 0x1f000008);
        if (PostureModuleF(0) == 1.0f)
        {
            if (WorkModule(0x10, 0x21000004))
            {
                func_23(var2);
            }
            else
            {
                func_22(var2, 0, 1.0f);
                WorkModule(0x2710, 0x21000004);
            }
        }
        else if (WorkModule(0x10, 0x21000004))
        {
            func_23(var3);
        }
        else
        {
            func_22(var3, 0, 1.0f);
            WorkModule(0x2710, 0x21000004);
        }
    }
}

void func_1995()
{
    
}

int func_1996()
{
    StatusModule(0x5, 0x6, 0x19, 0x7, 0, 0, 0, 0, 0x10c0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

void func_1997()
{
    func_1998();
    func_78(func_1999);
}

void func_1998()
{
    if (PostureModuleF(0) == 1.0f)
    {
        func_22(0x1bb, 0, 1.0f);
    }
    else if (WorkModule(0x6, 0x13000121) == 0x1)
    {
        func_22(0x1bb, 0, 1.0f);
    }
    else
    {
        func_22(0x1bc, 0, 1.0f);
    }
    MotionModule(0x36, 0x1);
    WorkModule(0x16, 0x1e000065);
    WorkModule(0x16, 0x1e000074);
    WorkModule(0x16, 0x1e00005f);
    WorkModule(0x16, 0x1e000057);
}

void func_1999()
{
    if (MotionModule(0x2712))
    {
        func_16(0x106, 0x1);
        return;
    }
    if (GroundModule(0x2722, 0x6))
    {
        func_16(0xe, 0x1);
        return;
    }
    if (global18 == 0)
    {
        func_16(0, 0x1);
        return;
    }
    if (StatusModule(0x6))
    {
        func_71(global23);
        func_71(global30);
        if (global24 & 0x8000)
        {
            if (WorkModule(0x15, 0x1e000065))
            {
                if (func_72(global27))
                {
                    if (gm_dl_ok()) // v23: not on the ground while the stand is out
                    {
                        func_16(0x155, 0x1);
                        return;
                    }
                }
            }
        }
        if ((global24 & 0x1) != 0 && WorkModule(0x15, 0x1e000074) == 0x1)
        {
            if (ItemModule(0x5, 0x8) == 0x1 || ItemModule(0x5, 0x2) == 0x1 && ItemModule(0x1a) <= 0)
            {
                func_16(0x8c, 0);
                return 0x1;
            }
        }
        if (global24 & 0x40)
        {
            if (WorkModule(0x15, 0x1e00005f))
            {
                func_16(0x2e, 0x1);
                return 0x1;
            }
        }
        if (global24 & 0x8)
        {
            if (WorkModule(0x15, 0x1e000057))
            {
                func_16(0x2a, 0x1);
                return 0x1;
            }
        }
        WorkModule(0x17, 0x1e000065);
        WorkModule(0x17, 0x1e000074);
        WorkModule(0x17, 0x1e00005f);
        WorkModule(0x17, 0x1e000057);
        GroundModule(0x2715);
        func_94();
    }
}

void func_2000()
{
    MotionModule(0x36, 0);
}

int func_2001()
{
    StatusModule(0x5, 0x6, 0x18, 0x5, 0, 0, 0, 0, 0x10c0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

void func_2002()
{
    printf("status_Ladder");
    WorkModule(0x7, 0x2, 0x11000000);
    WorkModule(0x19, 0x1f000008);
    if (!StopModule(0x1))
    {
        func_2005();
    }
    global16 = func_2005;
    func_78(func_2003);
}

void func_2003()
{
    if (func_55())
    {
        return 0x1;
    }
    if (global24 & 0x200000)
    {
        func_16(0xb, 0x1);
        return;
    }
    if (WorkModule(0x10, 0x2100000d))
    {
        func_16(0xe, 0);
        return;
    }
    if (GroundModule(0x2722, 0x6))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_2004()
{
    printf("status_end_Ladder");
}

void func_2005()
{
    if (func_84() >= WorkModuleF(0, 0x200018e))
    {
        WorkModule(0x9, 0x11000002);
        if (WorkModule(0x6, 0x11000002) > WorkModule(0x6, 0x1200018d))
        {
            if (global48 >= 0)
            {
                PostureModule(0x2712);
            }
            else
            {
                PostureModule(0x2711);
            }
            PostureModule(0x2719);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

int func_2006()
{
    StatusModule(0x5, 0xffffffff, 0x19, 0x5, 0, 0, 0, 0, 0x10c0, 0);
    StatusModule(0x2713, 0x1, 0, 0, 0, 0, 0, 0x4002, 0, 0);
    return 0;
}

void func_2007()
{
    func_78(func_2003);
}

void func_2008()
{
    if (GroundModule(0x2722, 0x7))
    {
        func_16(0xe, 0);
        return;
    }
}

void func_2009()
{
    if (global6 == 0)
    {
        func_22(0, 0, 1.0f);
        GroundModule(0x271b);
    }
}

int func_2010()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0x40);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x4403e2, 0, 0);
    return 0;
}

void func_2011()
{
    MotionModule(0x4, 0);
    WorkModule(0x2710, 0x21000006);
    KineticModule(0, 0xc);
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    WorkModule(0x2710, 0x2100000e);
    WorkModule(0x2711, 0x2000001d);
    WorkModule(0x2710, 0x20000038);
    if (!StopModule(0x1))
    {
        func_2014();
    }
    global16 = func_2014;
    func_78(func_2012);
}

void func_2012()
{
    if (WorkModule(0x10, 0x2100000e) == 0)
    {
        VisibilityModule(0x2710, 0x1);
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
    }
}

void func_2013()
{
    WorkModule(0x2711, 0x20000038);
}

void func_2014()
{
    if (WorkModule(0x10, 0x2100000f) && !WorkModule(0x10, 0x21000010))
    {
        BattleObject(0xc, 0x1);
        WorkModule(0x2710, 0x21000010);
    }
    else if (!WorkModule(0x10, 0x2100000f) && WorkModule(0x10, 0x21000010))
    {
        BattleObject(0xc, 0);
        WorkModule(0x2711, 0x21000010);
    }
}

int func_2015()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2016()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    func_22(0xd2, 0, 1.0f);
    func_78(func_2017);
}

void func_2017()
{
    
}

void func_2018()
{
    
}

void func_2019()
{
    KineticModule(0x2);
    KineticModule(0x3);
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, -0.8299999833106995f * PostureModuleF(0), 4.760000228881836f);
    KineticModule(0xf, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    KineticModule(0xb, 0x1);
}

int func_2020()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2021()
{
    AreaModule(0x2710, 0);
    func_78(func_2022);
}

void func_2022()
{
    
}

void func_2023()
{
    
}

int func_2024()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2025()
{
    WorkModule(0x2710, 0x2100000d);
    func_78(func_2026);
}

void func_2026()
{
    float var0;
    var0 = MotionModuleF(0x1);
    if (WorkModule(0x10, 0x2100000d) == 0x1)
    {
        if (var0 >= 3.0f)
        {
            WorkModule(0x2711, 0x2100000d);
            func_22(0x2e, 0, 1.0f);
            MotionModule(0x4, 4.0f);
        }
    }
}

void func_2027()
{
    AreaModule(0x2710, 0);
}

int func_2028()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2029()
{
    func_78(func_2030);
}

void func_2030()
{
    
}

void func_2031()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2032()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2033()
{
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    func_22(0, 0, 1.0f);
    KineticModule(0x3);
    KineticModule(0x2);
    func_78(func_2034);
}

void func_2034()
{
    
}

void func_2035()
{
    
}

int func_2036()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2037()
{
    VisibilityModule(0x2710, 0x1);
    AreaModule(0x2710, 0);
    func_22(0xf1, 0, 1.0f);
    KineticModule(0x3);
    KineticModule(0x2);
    func_78(func_2038);
}

void func_2038()
{
    
}

void func_2039()
{
    AreaModule(0x2710, 0);
}

int func_2040()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2041()
{
    func_78(func_2042);
}

void func_2042()
{
    
}

void func_2043()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2044()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2045()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    func_22(0xd2, 0, 1.0f);
    func_78(func_2046);
}

void func_2046()
{
    
}

void func_2047()
{
    
}

void func_2048()
{
    KineticModule(0x2);
    KineticModule(0x3);
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, -0.8299999833106995f * PostureModuleF(0), 4.760000228881836f);
    KineticModule(0xf, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    KineticModule(0xb, 0x1);
}

int func_2049()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2050()
{
    AreaModule(0x2710, 0);
    func_78(func_2051);
}

void func_2051()
{
    
}

void func_2052()
{
    
}

int func_2053()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2054()
{
    func_78(func_2055);
}

void func_2055()
{
    
}

void func_2056()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2057()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2058()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    if (global18 == 0)
    {
        func_22(0xc5, 0, 1.0f);
    }
    else
    {
        func_22(0xce, 0, 1.0f);
    }
    MotionModule(0x4, 0.699999988079071f);
    func_20(0x2);
    GroundModule(0x2710, 0x5);
    func_78(func_2059);
}

void func_2059()
{
    
}

void func_2060()
{
    
}

void func_2061()
{
    KineticModule(0x2);
    KineticModule(0x3);
}

int func_2062()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2063()
{
    AreaModule(0x2710, 0);
    func_78(func_2064);
}

void func_2064()
{
    
}

void func_2065()
{
    
}

int func_2066()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2067()
{
    func_78(func_2068);
}

void func_2068()
{
    
}

void func_2069()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2070()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2071()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    WorkModule(0x2710, 0x20000038);
    func_22(0xd2, 0, 1.0f);
    func_78(func_2072);
}

void func_2072()
{
    
}

void func_2073()
{
    WorkModule(0x2711, 0x20000038);
}

void func_2074()
{
    KineticModule(0x2);
    KineticModule(0x3);
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, -0.8299999833106995f * PostureModuleF(0), 4.760000228881836f);
    KineticModule(0xf, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    KineticModule(0xb, 0x1);
}

int func_2075()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2076()
{
    AreaModule(0x2710, 0);
    func_78(func_2077);
}

void func_2077()
{
    
}

void func_2078()
{
    
}

int func_2079()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2080()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    WorkModule(0x2710, 0x20000038);
    WorkModule(0x2710, 0x21000006);
    KineticModule(0, 0xc);
    func_78(func_2081);
}

void func_2081()
{
    
}

void func_2082()
{
    WorkModule(0x2711, 0x20000038);
}

int func_2083()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2084()
{
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    func_78(func_2085);
}

void func_2085()
{
    
}

void func_2086()
{
    HitModule(0x2710, 0);
}

int func_2087()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2088()
{
    func_78(func_2089);
}

void func_2089()
{
    
}

void func_2090()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2091()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e4, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2092()
{
    float var0;
    int var1;
    float var2;
    float var3;
    int var4;
    AreaModule(0x2710, 0);
    HitModule(0x2710, 0x2);
    var0 = WorkModuleF(0, 0x3000031);
    var1 = WorkModule(0x6, 0x1300006a);
    var2 = WorkModuleF(0, 0x300006b);
    var3 = WorkModuleF(0, 0x300006c);
    var4 = EffectModule(0xb, 0x4390001, var1, var2, var3, 0, 0, 0, 0, var0, 0x1, 0, 0, 0xffffffff);
    func_22(0xd2, 0, 1.0f);
    func_78(func_2093);
}

void func_2093()
{
    
}

void func_2094()
{
    EffectModule(0x9, 0x4390001, 0x1, 0x1);
}

void func_2095()
{
    KineticModule(0x2);
    KineticModule(0x3);
    KineticModule(0xe, 0x3, 0x16, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, -0.8299999833106995f * PostureModuleF(0), 4.760000228881836f);
    KineticModule(0xf, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    KineticModule(0xb, 0x1);
}

int func_2096()
{
    WorkModule(0x2710, 0x21000006);
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2097()
{
    AreaModule(0x2710, 0);
    PostureModule(0, 1.0f);
    PostureModule(0x2719);
    func_78(func_2098);
}

void func_2098()
{
    float var0;
    int var1;
    int var2;
    if (WorkModule(0x10, 0x2100000e))
    {
        var0 = WorkModuleF(0, 0x3000031);
        var1 = 0x3;
        var2 = EffectModule(0xb, 0x4390009, var1, 0, 0, 0, 0, 0, 0, var0, 0x1, 0, 0, 0xffffffff);
        WorkModule(0x2711, 0x2100000e);
    }
}

void func_2099()
{
    EffectModule(0x9, 0x4390009, 0x1, 0x1);
}

int func_2100()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403ea, 0, 0);
    return 0;
}

void func_2101()
{
    func_78(func_2102);
}

void func_2102()
{
    
}

void func_2103()
{
    if (global6 == 0x47)
    {
        WorkModule(0x2710, 0x21000018);
        WorkModule(0x2710, 0x2100001c);
    }
}

int func_2104()
{
    StatusModule(0x5, 0x3, 0x39, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2105()
{
    WorkModule(0, 0, 0);
    WorkModule(0x12, 0x20000003);
    func_2146();
    func_22(0x24, 0, 1.0f);
    func_78(func_2106);
}

void func_2106()
{
    
}

void func_2107()
{
    
}

int func_2108()
{
    StatusModule(0x5, 0x3, 0x3a, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2109()
{
    func_2146();
    func_22(0x19c, 0, 1.0f);
    func_78(func_2110);
}

void func_2110()
{
    
}

void func_2111()
{
    
}

int func_2112()
{
    StatusModule(0x5, 0x3, 0x3c, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2113()
{
    func_2146();
    if (WorkModule(0x10, 0x2100000d))
    {
        func_22(0x19e, 0, 1.0f);
    }
    else
    {
        func_22(0x19d, 0, 1.0f);
    }
    func_78(func_2114);
}

void func_2114()
{
    if (MotionModule(0x2712))
    {
        func_16(0xaa, 0);
        return;
    }
}

void func_2115()
{
    
}

int func_2116()
{
    StatusModule(0x5, 0x3, 0x3c, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2117()
{
    func_2148();
    func_2146();
    func_22(0x19f, 0, 1.0f);
    func_78(func_2118);
}

void func_2118()
{
    if (func_2147())
    {
        return;
    }
    if (func_2149())
    {
        return;
    }
    if (func_88() <= WorkModuleF(0, 0x2000006))
    {
        func_16(0xad, 0x1);
        return;
    }
    if (func_84() >= WorkModuleF(0, 0x2000001))
    {
        func_16(0xab, 0x1);
        return;
    }
}

void func_2119()
{
    
}

int func_2120()
{
    StatusModule(0x5, 0x3, 0x3b, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2121()
{
    func_2148();
    func_22(0x1a0, 0, 1.0f);
    func_78(func_2122);
}

void func_2122()
{
    if (func_84() < WorkModuleF(0, 0x2000001))
    {
        func_16(0xac, 0x1);
        return;
    }
    if (func_88() < (float)0)
    {
        func_16(0xac, 0x1);
        return;
    }
    if (func_2147())
    {
        return;
    }
    if (func_2149())
    {
        return;
    }
}

void func_2123()
{
    
}

int func_2124()
{
    StatusModule(0x5, 0x3, 0x3c, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2125()
{
    func_2148();
    func_22(0x1a1, 0, 1.0f);
    func_78(func_2126);
}

void func_2126()
{
    if (MotionModule(0x2712))
    {
        func_16(0xaa, 0);
        return;
    }
    if (func_88() <= WorkModuleF(0, 0x2000006))
    {
        func_16(0xad, 0x1);
        return;
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (func_88() >= WorkModuleF(0, 0x2000001))
        {
            func_16(0xab, 0x1);
            return;
        }
    }
    if (func_2147())
    {
        return;
    }
    if (func_2149())
    {
        return;
    }
}

void func_2127()
{
    
}

int func_2128()
{
    StatusModule(0x5, 0x3, 0x3c, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x2000, 0, 0, 0);
    return 0;
}

void func_2129()
{
    PostureModule(0x2710);
    func_2148();
    func_22(0x1a2, 0, 1.0f);
    func_78(func_2130);
}

void func_2130()
{
    if (MotionModule(0x2712))
    {
        func_16(0xaa, 0);
        return;
    }
    if (CancelModule(0x2713) == 0x1)
    {
        if (func_88() >= WorkModuleF(0, 0x2000001))
        {
            func_16(0xab, 0x1);
            return;
        }
    }
    if (func_2147())
    {
        return;
    }
    if (func_2149())
    {
        return;
    }
}

void func_2131()
{
    
}

int func_2132()
{
    StatusModule(0x5, 0x3, 0x3d, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_2133()
{
    func_76();
    ControlModule(0x271b);
    WorkModule(0x7, 0, 0x11000003);
    if (WorkModule(0x6, 0x10000013) < WorkModule(0x6, 0x12000194))
    {
        WorkModule(0x9, 0x10000013);
    }
    WorkModule(0x7, 0x4, 0x11000000);
    func_22(0x19, 0, 1.0f);
    MotionModule(0x4, 0);
    if (!StopModule(0x1))
    {
        func_2136();
    }
    global16 = func_2136;
    func_78(func_2134);
}

void func_2134()
{
    if (WorkModule(0x6, 0x11000003) > WorkModule(0x6, 0x12000191))
    {
        func_16(0xb, 0);
        return;
    }
}

void func_2135()
{
    
}

void func_2136()
{
    WorkModule(0x9, 0x11000003);
}

int func_2137()
{
    StatusModule(0x5, 0x3, 0x3e, 0x5, 0, 0x1, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0x4, 0, 0, 0);
    return 0;
}

void func_2138()
{
    WorkModule(0x7, 0, 0x11000003);
    func_22(0x1a3, 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_2141();
    }
    global16 = func_2141;
    func_78(func_2139);
}

void func_2139()
{
    if (WorkModule(0x6, 0x11000003) >= WorkModule(0x6, 0x12000199))
    {
        func_16(0xb0, 0);
    }
    if (func_2147())
    {
        return;
    }
}

void func_2140()
{
    
}

void func_2141()
{
    WorkModule(0x9, 0x11000003);
}

int func_2142()
{
    StatusModule(0x5, 0x3, 0x3f, 0, 0, 0, 0x2000, 0x30, 0, 0x1);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0x4, 0x800, 0, 0);
    return 0;
}

void func_2143()
{
    HitModule(0x2710, 0x3);
    AreaModule(0x2710, 0);
    func_22(0x1a4, 0, 1.0f);
    func_78(func_2144);
}

void func_2144()
{
    
}

void func_2145()
{
    
}

void func_2146()
{
    int var0;
    var0 = ItemModule(0x11);
    if (var0 == 0x73 || var0 == 0x77 || var0 == 0x3e || var0 == 0x4c)
    {
        ItemModule(0x8);
    }
}

int func_2147()
{
    if (global24 & 0x200000)
    {
        func_16(0xae, 0x1);
        return 0x1;
    }
    if (global24 & 0x100000)
    {
        func_16(0xae, 0x1);
        return 0x1;
    }
    return 0;
}

void func_2148()
{
    WorkModule(0x7, WorkModule(0x6, 0x12000196), 0x11000002);
}

int func_2149()
{
    if (WorkModule(0x10, 0x2000001b))
    {
        func_16(0xb0, 0);
        return 0x1;
    }
    if (WorkModule(0x6, 0x10000014) >= WorkModule(0x6, 0x11000002))
    {
        func_16(0xaf, 0);
        return 0x1;
    }
    return 0;
}

int func_2150()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa, 0, 0);
    return 0;
}

void func_2151()
{
    int var0;
    int var1;
    float var2;
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    CaptureModule(0x2);
    var0 = WorkModule(0x6, 0x13000120);
    if (var0 == 0x1)
    {
        var1 = 0x1;
    }
    else if (var0 == 0x3)
    {
        var1 = 0x2;
    }
    MotionModule(0x29, var1);
    LinkModule(0x2716, 0, 0x3);
    var2 = LinkModuleF(0x7, 0);
    PostureModule(0, -var2);
    func_22(0x20d, 0, 1.0f);
    DamageModule(0x12, 0x2);
    LinkModule(0x271d, 0, 0xbfc0058);
    func_78(func_1655);
}

void func_2152()
{
    int var0;
    DamageModule(0x12, 0xffffffff);
    CaptureModule(0x4);
    var0 = WorkModule(0x6, 0x120000f8);
    WorkModule(0x7, var0, 0x10000058);
    WorkModule(0x2711, 0x20000031);
}

int func_2153()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e6, 0, 0);
    return 0;
}

void func_2154()
{
    func_35(0xd4, 0, 1.0f);
    func_78(func_2155);
}

void func_2155()
{
    
}

void func_2156()
{
    
}

int func_2157()
{
    StatusModule(0x5, 0, 0x33, 0x2, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_2158()
{
    ItemModule(0xf, 0);
    HitModule(0x271a, 0x1);
    AreaModule(0x2710, 0);
    BattleObject(0x29);
    BattleObject(0xa, 0x1);
    if (global1 == 0x5 || global1 == 0xe)
    {
        MotionModule(0x32);
    }
    if (PostureModuleF(0) == -1.0f && MotionModule(0x22, 0x1a6))
    {
        func_22(0x1a6, 0, 1.0f);
    }
    else if (MotionModule(0x22, 0x1a5))
    {
        func_22(0x1a5, 0, 1.0f);
    }
    else
    {
        func_16(0);
        return;
    }
    func_78(func_2159);
}

void func_2159()
{
    if (MotionModule(0x2712))
    {
        func_16(0);
    }
    if (!global3)
    {
        func_2162();
    }
    if (StatusModule(0x6) == 0x1 || global18 == 0 && global19 != 0 || global18 == 0x2 && global19 == 0)
    {
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x2);
        }
        else
        {
            GroundModule(0x2710, 0x5);
        }
    }
}

void func_2160()
{
    if (global1 == 0x5 || global1 == 0xe)
    {
        MotionModule(0x31);
    }
}

void func_2161()
{
    int var0;
    printf("------------------sub_entry_uniq_process_init()------------------");
    WorkModule(0x2710, 0x20000001);
    var0 = PostureModuleF(0) == -1.0f;
    if (global1 == 0x3)
    {
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
    }
    else if (global1 == 0x9)
    {
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
    }
    else if (global1 == 0x15)
    {
        printf("------------------sub_entry_uniq_process_init()------------------");
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
    }
    else if (global1 == 0x16)
    {
        WorkModule(0, WorkModuleF(0, 0x6000007) + 0, 0x30);
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1, 0x1);
        }
        WorkModule(0x2710, 0x2000007c);
    }
    else if (global1 == 0x3b)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1, 0x1);
        }
        WorkModule(0x2710, 0x2000007c);
    }
    else if (global1 == 0x13)
    {
        ArticleModule(0x2710, 0x7);
    }
    else if (global1 == 0xc)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1, 0x1);
        }
    }
    else if (global1 == 0x17)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0x17, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x18, 0x1);
        }
    }
    else if (global1 == 0xb)
    {
        ArticleModule(0x2710, 0x1);
        if (var0)
        {
            ArticleModule(0x2715, 0x1, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x1, 0x1, 0x1);
        }
    }
    else if (global1 == 0x6)
    {
        ArticleModule(0x2710, 0x8);
        if (var0)
        {
            ArticleModule(0x2715, 0x8, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x8, 0x1, 0x1);
        }
    }
    else if (global1 == 0x8)
    {
        ArticleModule(0x2710, 0x1f);
        if (var0)
        {
            ArticleModule(0x2715, 0x1f, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x1f, 0x1, 0x1);
        }
    }
    else if (global1 == 0x1b)
    {
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
    }
    else if (global1 == 0x4)
    {
        ArticleModule(0x2710, 0x2);
        if (var0)
        {
            ArticleModule(0x2715, 0x2, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x2, 0x1, 0x1);
        }
    }
    else if (global1 == 0xa)
    {
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
    }
    else if (global1 == 0x23)
    {
        ArticleModule(0x2710, 0x1);
        ArticleModule(0x2715, 0x1, 0, 0x1);
    }
    else if (global1 == 0x21)
    {
        ArticleModule(0x2710, 0x4);
        ArticleModule(0x2715, 0x4, 0, 0x1);
    }
    else if (global1 == 0x30)
    {
        ArticleModule(0x2710, 0x4);
        ArticleModule(0x2715, 0x4, 0, 0x1);
    }
    else if (global1 == 0xe)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0x18, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1c, 0x1);
        }
    }
    else if (global1 == 0x1c)
    {
        ArticleModule(0x2710, 0x6);
        if (var0)
        {
            ArticleModule(0x2715, 0x6, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x6, 0x1, 0x1);
        }
    }
    else if (global1 == 0x27)
    {
        ArticleModule(0x2710, 0);
    }
    else if (global1 == 0x2a)
    {
        ArticleModule(0x2710, 0x10);
        if (var0)
        {
            ArticleModule(0x2715, 0x10, 0x1, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x10, 0x2, 0x1);
        }
    }
    else if (global1 == 0x31)
    {
        ArticleModule(0x2710, 0x3);
        ArticleModule(0x2715, 0x3, 0x2, 0x1);
    }
    else if (global1 == 0x2b)
    {
        ArticleModule(0x2710, 0x9);
        if (var0)
        {
            ArticleModule(0x2715, 0x9, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x9, 0x1, 0x1);
        }
    }
    else if (global1 == 0x1a)
    {
        ArticleModule(0x2710, 0x1);
        if (var0)
        {
            ArticleModule(0x2715, 0x1, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x1, 0x1, 0x1);
        }
    }
    else if (global1 == 0x28)
    {
        ArticleModule(0x2710, 0x2);
        ArticleModule(0x2710, 0x3);
        if (var0)
        {
            ArticleModule(0x2715, 0x2, 0, 0x1);
            ArticleModule(0x2715, 0x3, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x2, 0x1, 0x1);
            ArticleModule(0x2715, 0x3, 0x1, 0x1);
        }
    }
    else if (global1 == 0x19)
    {
        ArticleModule(0x2710, 0x4);
        if (var0)
        {
            ArticleModule(0x2715, 0x4, 0x1, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x4, 0x2, 0x1);
        }
    }
    else if (global1 == 0x24)
    {
        ArticleModule(0x2710, 0x1);
        if (var0)
        {
            ArticleModule(0x2715, 0x1, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x1, 0x1, 0x1);
        }
    }
    else if (global1 == 0x29)
    {
        ArticleModule(0x272d, 0x1);
        if (var0)
        {
            ArticleModule(0x272e, 0x1, 0, 0x1);
        }
        else
        {
            ArticleModule(0x272e, 0x1, 0x1, 0x1);
        }
        ArticleModule(0x2710, 0x2);
        if (var0)
        {
            ArticleModule(0x2715, 0x2, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x2, 0x1, 0x1);
        }
    }
    else if (global1 == 0x25)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1, 0x1);
        }
    }
    else if (global1 == 0x35)
    {
        ArticleModule(0x2710, 0x6);
        if (var0)
        {
            ArticleModule(0x2715, 0x6, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0x6, 0x1, 0x1);
        }
    }
    else if (global1 == 0x36)
    {
        ArticleModule(0x2710, 0);
        if (var0)
        {
            ArticleModule(0x2715, 0, 0, 0x1);
        }
        else
        {
            ArticleModule(0x2715, 0, 0x1, 0x1);
        }
    }
    GroundModule(0x2, 0x1);
    GroundModule(0x2717, 0x8, 0x1);
    GroundModule(0x2714, WorkModuleF(0, 0x300009a), 0, 4.0f);
    GroundModule(0x2721, 0);
    WorkModule(0x2710, 0x2000003d);
}

void func_2162()
{
    if (MotionModule(0x2712))
    {
        GroundModule(0x2, 0);
        if (GroundModule(0x2716))
        {
            func_20(0);
            func_16(0, 0x1);
        }
        else
        {
            func_20(0x2);
            func_16(0xe, 0x1);
        }
    }
}

void func_2163()
{
    printf("--------------sub_entry_uniq_process_exit()----------------");
    WorkModule(0x2711, 0x20000001);
    GroundModule(0x2, 0);
    HitModule(0x271a, 0);
    if (global1 == 0x3)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x9)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x15)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x16)
    {
        if (ArticleModule(0x2717, 0))
        {
            ArticleModule(0x2712, 0);
        }
    }
    else if (global1 == 0x3b)
    {
        if (ArticleModule(0x2717, 0))
        {
            ArticleModule(0x2712, 0);
        }
    }
    else if (global1 == 0xc)
    {
        if (ArticleModule(0x2717, 0))
        {
            ArticleModule(0x2712, 0);
        }
    }
    else if (global1 == 0x17)
    {
        if (ArticleModule(0x2717, 0))
        {
            ArticleModule(0x2712, 0);
        }
    }
    else if (global1 == 0xb)
    {
        ArticleModule(0x2711, 0x1);
    }
    else if (global1 == 0x6)
    {
        ArticleModule(0x2711, 0x8);
    }
    else if (global1 == 0x8)
    {
        ArticleModule(0x2711, 0x1f);
    }
    else if (global1 == 0x4)
    {
        ArticleModule(0x2711, 0x2);
    }
    else if (global1 == 0xa)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x23)
    {
        ArticleModule(0x2711, 0x1);
    }
    else if (global1 == 0x21)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x30)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0xe)
    {
        ArticleModule(0x2711, 0);
    }
    else if (global1 == 0x1c)
    {
        ArticleModule(0x2711, 0x6);
    }
    else if (global1 == 0x1a)
    {
        ArticleModule(0x2711, 0x1);
    }
    else if (global1 == 0x2a)
    {
        ArticleModule(0x2711, 0x10);
    }
    else if (global1 == 0x31)
    {
        if (ArticleModule(0x2717, 0x3))
        {
            ArticleModule(0x2711, 0x3);
        }
    }
    else if (global1 == 0x28)
    {
        ArticleModule(0x2711, 0x2);
        ArticleModule(0x2711, 0x3);
    }
    else if (global1 == 0x2d)
    {
        if (ArticleModule(0x2717, 0xc))
        {
            ArticleModule(0x2711, 0xc);
        }
    }
    else if (global1 == 0x19)
    {
        ArticleModule(0x2711, 0x4);
    }
    else if (global1 == 0x2b)
    {
        ArticleModule(0x2711, 0x9);
    }
    else if (global1 == 0x24)
    {
        ArticleModule(0x2711, 0x1);
    }
    else if (global1 == 0x29)
    {
        if (ArticleModule(0x2717, 0x1))
        {
            ArticleModule(0x2711, 0x1);
        }
        if (ArticleModule(0x2717, 0x2))
        {
            ArticleModule(0x2711, 0x2);
        }
    }
    else if (global1 == 0x25)
    {
        ArticleModule(0x2711, 0);
    }
    else if (global1 == 0x13)
    {
        ArticleModule(0x2711, 0x7);
    }
    else if (global1 == 0x35)
    {
        ArticleModule(0x2711, 0x6);
    }
    else if (global1 == 0x36)
    {
        ArticleModule(0x2711, 0);
    }
}

int func_2164()
{
    StatusModule(0x5, 0, 0x33, 0x2, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_2165()
{
    func_78(func_2166);
}

void func_2166()
{
    
}

void func_2167()
{
    
}

int func_2168()
{
    StatusModule(0x5, 0, 0x33, 0x2, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_2169()
{
    func_78(func_2170);
}

void func_2170()
{
    
}

void func_2171()
{
    
}

int func_2172(int arg0, int arg1)
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0x1c, 0x6100, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, arg1 | 0x2 | 0x3e0, 0, 0);
    BattleObject(0x8e, arg0);
    return 0;
}

int func_2173()
{
    return func_2172(0x1a, 0);
}

int func_2174()
{
    return func_2172(0x1b, 0);
}

int func_2175()
{
    return func_2172(0x1a, 0x2000000);
}

void func_2176()
{
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
    func_78(func_2178);
}

void func_2177()
{
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    func_78(func_2178);
}

void func_2178()
{
    
}

void func_2179()
{
    DamageModule(0xb, 0, (float)0 + 0);
}

int func_2180()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

void func_2181()
{
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
    func_78(func_2183);
}

void func_2182()
{
    if (MotionModule(0x28) == 0x1)
    {
        WorkModule(0x2710, 0x21000011);
    }
    else
    {
        WorkModule(0x2711, 0x21000011);
    }
    if (WorkModule(0x6, 0x11000004) < 0)
    {
        MotionModule(0x27, 0x1);
    }
    func_2181();
}

void func_2183()
{
    
}

void func_2184()
{
    float var0;
    float var1;
    DamageModule(0xb, 0, (float)0 + 0);
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
}

void func_2185()
{
    func_2184();
    if (WorkModule(0x10, 0x21000011) == 0x1)
    {
        MotionModule(0x27, 0x1);
    }
    else
    {
        MotionModule(0x27, 0);
    }
}

int func_2186()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

void func_2187()
{
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
    func_78(func_2188);
}

void func_2188()
{
    
}

void func_2189()
{
    DamageModule(0xb, 0, (float)0 + 0);
}

int func_2190()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403e2, 0, 0);
    BattleObject(0x8e, 0x1a);
    return 0;
}

int func_2191()
{
    StatusModule(0x5, 0, 0x32, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

int func_2192()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x200);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

int func_2193()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x200);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

int func_2194()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0, 0xffffe000, 0xfffffffc, 0xffffffc0, 0x200);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x3e2, 0, 0);
    return 0;
}

int func_2195()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403e2, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2196()
{
    func_2199(0);
    func_22(0xffffffff, 0, 1.0f);
    func_78(func_2197);
}

void func_2197()
{
    
}

void func_2198()
{
    if (global6 != 0x47 && global6 != 0x48)
    {
        func_2200(0);
    }
}

void func_2199(int arg0)
{
    int var1;
    int var2;
    WorkModule(0x2710, 0x2000005a);
    if (arg0)
    {
        HitModule(0x2710, 0x3);
    }
    else
    {
        HitModule(0x2710, 0x2);
    }
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    if (arg0)
    {
        var1 = WorkModule(0x6, 0x10000075);
        if (var1 == 0)
        {
            var2 = 0x431000b;
        }
        else if (var1 == 0x1)
        {
            var2 = 0x431000a;
        }
        else if (var1 == 0x2)
        {
            var2 = 0x4310008;
        }
        else
        {
            var2 = 0x4310009;
        }
        EffectModule(0xb, var2, 0, 0, 0, 0, 0, 0, 0, 1.0f, 0x1, 0x400000, 0, 0);
    }
}

void func_2200(int arg0)
{
    WorkModule(0x2711, 0x2000005a);
    HitModule(0x2710, 0);
    AreaModule(0x2710, 0x1);
    VisibilityModule(0x2710, 0x1);
    ItemModule(0xf, 0x1);
    ItemModule(0x16, 0x1);
    if (arg0)
    {
        EffectModule(0xa, 0x400000, 0x1, 0x1);
    }
}

int func_2201()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x40be2, 0, 0);
    BattleObject(0x8e, 0x1e);
    return 0;
}

void func_2202()
{
    WorkModule(0x2710, 0x20000001);
    WorkModule(0x2710, 0x20000065);
    AreaModule(0x2710, 0);
    func_22(0x2e, 0, 1.0f);
    func_78(func_2203);
}

void func_2203()
{
    
}

void func_2204()
{
    WorkModule(0x2711, 0x20000065);
    VisibilityModule(0x2710, 0x1);
    HitModule(0x2710, 0);
}

int func_2205()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0x403e2, 0, 0);
    BattleObject(0x8e, 0xffffffff);
    return 0;
}

void func_2206()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    func_22(0x2e, 0, 0);
    func_78(func_2207);
}

void func_2207()
{
    
}

void func_2208()
{
    
}

int func_2209()
{
    StatusModule(0x5, 0x2, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_2210()
{
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    func_22(0x2e, 0, 1.0f);
    func_78(func_2211);
}

void func_2211()
{
    if (WorkModule(0x10, 0x2100000d))
    {
        DamageModule(0xb, 0, (float)0 + 0);
    }
    else
    {
        DamageModule(0xb, 0x1, (float)0 + 0);
    }
}

void func_2212()
{
    DamageModule(0xb, 0, (float)0 + 0);
}

int func_2213()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_2214()
{
    VisibilityModule(0x2710, 0);
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    HitModule(0x2710, 0x2);
    WorkModule(0x2710, 0x21000003);
    func_22(0xffffffff, 0, 1.0f);
    func_78(func_2215);
}

void func_2215()
{
    if (ControlModuleF(0x5) <= 0)
    {
        func_16(0x43, 0);
        return;
    }
}

void func_2216()
{
    VisibilityModule(0x2710, 0x1);
    AreaModule(0x2710, 0x1);
    ItemModule(0xf, 0x1);
    ItemModule(0x16, 0x1);
    HitModule(0x2710, 0);
    if (global6 != 0xb1)
    {
        HitModule(0x1, WorkModule(0x6, 0x11000002), 0);
    }
}

int func_2217()
{
    StatusModule(0x5, 0x2, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x4003ea, 0, 0);
    return 0;
}

void func_2218()
{
    AreaModule(0x2710, 0);
    ItemModule(0xf, 0);
    ItemModule(0x16, 0);
    HitModule(0x2710, 0x2);
    WorkModule(0x2710, 0x20000001);
    func_22(0x89, 0, 1.0f);
    func_78(func_2219);
}

void func_2219()
{
    
}

void func_2220()
{
    
}

int func_2221()
{
    StatusModule(0x5, 0x4, 0x33, 0, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x2, 0, 0x1, 0x1, 0, 0x40be2, 0, 0);
    BattleObject(0x8e, 0x1a);
    return 0;
}

void func_2222()
{
    HitModule(0x2710, 0x3);
    AreaModule(0x2710, 0);
    DamageModule(0xb, 0x1, (float)0 + 0);
    WorkModule(0x2710, 0x20000001);
    func_22(0x2e, 0, 1.0f);
    func_78(func_2223);
}

void func_2223()
{
    
}

void func_2224()
{
    VisibilityModule(0x2710, 0x1);
}

int func_2225()
{
    return func_793();
}

void func_2226()
{
    WorkModule(0x2710, 0x21000016);
    func_797();
    func_800();
    BattleObject(0x6c);
    func_78(func_2227);
}

int func_2227()
{
    if (func_799())
    {
        return 0x1;
    }
    if (global9 >= 3.0f && WorkModule(0x10, 0x2100001d) == 0)
    {
        BattleObject(0x6d);
        WorkModule(0x2710, 0x2100001d);
    }
    func_2229();
    return 0;
}

void func_2228()
{
    
}

void func_2229()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    int var7;
    int var8;
    if (AttackModule(0, 0) == 0x1)
    {
        if (WorkModuleF(0, 0x100000e) == 0)
        {
            var0 = AttackModuleF(0, 0, 0);
            WorkModule(0, var0 + 0, 0x100000e);
            AttackModule(0x271b, 0, WorkModuleF(0, 0x3000030));
        }
        var1 = KineticModuleF(0x4);
        var2 = KineticModuleF(0x5);
        var3 = MathF(0, var1 * var1 + var2 * var2);
        var4 = WorkModuleF(0, 0x2000150);
        var5 = WorkModuleF(0, 0x2000151);
        if (var3 < var5 || var4 < var5)
        {
            AttackModule(0x2718, 0);
        }
        else
        {
            var6 = WorkModuleF(0, 0x100000e);
            var0 = var6 * (var3 - var5) / (var4 - var5);
            if (var0 > var6)
            {
                var0 = var6;
            }
            AttackModule(0x271a, 0, var0, 0);
            var7 = (int)MathF(0x1, var2, var1 * -PostureModuleF(0));
            var8 = (int)((float)(var7 * 0xb4) / M_PI);
            if (var8 < 0)
            {
                var8 += 0x168;
            }
            AttackModule(0x2739, 0, var8);
        }
    }
}

int func_2230()
{
    if (func_42())
    {
        return 0x1;
    }
    StatusModule(0x5, 0, 0x1a, 0x1, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0, 0, 0, 0, 0x4, 0, 0);
    return 0;
}

void func_2231()
{
    func_22(0xc3, 0, 1.0f);
    WorkModule(0x2711, 0x21000022);
    WorkModule(0x2711, 0x21000023);
    WorkModule(0x2711, 0x21000024);
    func_78(func_2232);
}

void func_2232()
{
    if (global18 != 0)
    {
        func_16(0xe, 0);
        return;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0x50, 0);
            return 0x1;
        }
    }
}

void func_2233()
{
    
}

void func_2234()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    int var5;
    func_859();
    if (WorkModule(0x10, 0x21000022) == 0)
    {
        if (func_95() == 0)
        {
            PhysicsModule(0x9);
            var0 = 0;
            if (MotionModule(0xc, 0xe8) == 0x1)
            {
                var0 = 0xe8;
                WorkModule(0x12, 0x2100001e);
            }
            else
            {
                var0 = 0xde;
                WorkModule(0x11, 0x2100001e);
            }
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x21000022);
        }
    }
    else if (WorkModule(0x10, 0x21000024) == 0)
    {
        var1 = MotionModuleF(0x1);
        if (var1 >= WorkModuleF(0, 0x20001e2))
        {
            var2 = WorkModuleF(0, 0x20001e3);
            var3 = (float)WorkModule(0x6, 0x11000011) + 0;
            var3 *= WorkModuleF(0, 0x30000fe);
            var4 = 1.0f;
            if (var3 != 0)
            {
                var4 = var2 / var3;
            }
            MotionModule(0x4, var4);
            var5 = (int)var3;
            WorkModule(0x7, var5, 0x11000011);
            WorkModule(0x2710, 0x21000024);
            WorkModule(0x2710, 0x21000023);
        }
    }
    else if (WorkModule(0x10, 0x21000023))
    {
        WorkModule(0xa, 0x11000011);
        if (WorkModule(0x6, 0x11000011) <= 0)
        {
            MotionModule(0x4, 1.0f);
            WorkModule(0x2711, 0x21000023);
        }
    }
}

int func_2235()
{
    StatusModule(0x5, 0x2, 0x33, 0x5, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0, 0xa6, 0, 0);
    return 0;
}

void func_2236()
{
    float var0;
    KineticModule(0x3);
    KineticModule(0xc, 0x4);
    KineticModule(0xc, 0x5);
    KineticModule(0xc, 0x7);
    KineticModule(0xc, 0x6);
    MotionModule(0x4, WorkModuleF(0, 0x20001ec));
    var0 = (float)WorkModule(0x6, 0x120001e8);
    var0 += DamageModuleF(0) * WorkModuleF(0, 0x20001e9);
    ControlModule(0x6, var0, WorkModuleF(0, 0x20001ea), WorkModuleF(0, 0x20001eb), 0xffffffff, 0x1);
    WorkModule(0x2711, 0x20000077);
    func_78(func_2237);
}

void func_2237()
{
    int var0;
    printf("status_KamuiPierce_Main clatter: %f", ControlModuleF(0x5));
    if (!LinkModule(0x2, 0x7) || WorkModule(0x10, 0x2100000d) || ControlModuleF(0x5) <= 0)
    {
        var0 = 0x4c;
        func_16(var0, 0);
        return 0x1;
    }
}

void func_2238()
{
    float var0;
    float var1;
    if (LinkModule(0x2, 0x7) == 0x1)
    {
        LinkModule(0x6, 0x7);
    }
    ControlModule(0x7);
    ShakeModule(0x2, 0x3);
    KineticModule(0xb, 0x4);
    KineticModule(0xb, 0x5);
    KineticModule(0xb, 0x7);
    MotionModule(0x4, 1.0f);
    WorkModule(0x2711, 0x20000076);
    var0 = PostureModuleF(0x1);
    var1 = PostureModuleF(0x2);
    GroundModule(0x1a, var0, var1);
}

void main()
{
    printf("ENTRY This Fighter is driven by msc.");
    func_0();
    global0 = sys_7(0);
    global1 = sys_7(0x1);
    func_2242();
    sys_0(0x2, func_1);
    sys_0(0x3, func_5);
    sys_0(0x4, func_10);
    set_main(func_73);
}

void func_2240()
{
    func_112();
    func_113();
    func_114();
    func_115();
    func_116();
    func_117();
    func_118();
    func_119();
    func_120();
    func_121();
    func_122();
}

void func_2241()
{
    global48 = 0;
    global32 = 0;
    global38 = 0;
    global24 = 0;
    global31 = 0;
    global29 = 0;
    global45 = 0;
    global50 = 0;
    global22 = 0;
    global51 = 0xffffffff;
    global52 = 0xffffffff;
    global53 = 0xffffffff;
    global54 = 0xffffffff;
    global55 = 0xffffffff;
    global33 = 0;
    global28 = 0;
    global25 = 0;
    global27 = 0;
    global26 = 0;
    global37 = 0;
    global11 = func_79;
    global12 = func_80;
    global14 = func_82;
    global13 = func_81;
    global21 = func_107;
    sys_0(0x7, func_36);
    BattleObject(0x32, 0x2f, 0x10000083, 0x20000078);
}

void func_2242()
{
    global7 = 0x166;
    func_2240();
    func_2243();
    func_2241();
    func_2245();
}

void func_2243()
{
    sv_set_mem(0x1, 0, 0x152, func_2251);
    sv_set_mem(0x1, 0x1, 0x152, func_2252);
    sv_set_mem(0x1, 0x2, 0x152, func_2254);
    sv_set_mem(0x1, 0, 0x153, func_2276);
    sv_set_mem(0x1, 0x1, 0x153, func_2277);
    sv_set_mem(0x1, 0x2, 0x153, func_2279);
    sv_set_mem(0x1, 0, 0x154, func_2298);
    sv_set_mem(0x1, 0x1, 0x154, func_2299);
    sv_set_mem(0x1, 0x2, 0x154, func_2300);
    sv_set_mem(0x1, 0, 0x155, func_2309);
    sv_set_mem(0x1, 0x1, 0x155, func_2310);
    sv_set_mem(0x1, 0x2, 0x155, func_2312);
    sv_set_mem(0x1, 0, 0x157, func_2255);
    sv_set_mem(0x1, 0x1, 0x157, func_2256);
    sv_set_mem(0x1, 0x2, 0x157, func_2259);
    sv_set_mem(0x1, 0, 0x158, func_2260);
    sv_set_mem(0x1, 0x1, 0x158, func_2261);
    sv_set_mem(0x1, 0x2, 0x158, func_2263);
    sv_set_mem(0x1, 0, 0x15a, func_2264);
    sv_set_mem(0x1, 0x1, 0x15a, func_2265);
    sv_set_mem(0x1, 0x2, 0x15a, func_2267);
    sv_set_mem(0x1, 0, 0x15b, func_2268);
    sv_set_mem(0x1, 0x1, 0x15b, func_2269);
    sv_set_mem(0x1, 0x2, 0x15b, func_2271);
    sv_set_mem(0x1, 0, 0x15d, func_2272);
    sv_set_mem(0x1, 0x1, 0x15d, func_2273);
    sv_set_mem(0x1, 0x2, 0x15d, func_2275);
    sv_set_mem(0x1, 0, 0x15e, func_2280);
    sv_set_mem(0x1, 0x1, 0x15e, func_2281);
    sv_set_mem(0x1, 0x2, 0x15e, func_2284);
    sv_set_mem(0x1, 0, 0x15f, func_2285);
    sv_set_mem(0x1, 0x1, 0x15f, func_2286);
    sv_set_mem(0x1, 0x2, 0x15f, func_2288);
    sv_set_mem(0x1, 0, 0x160, func_2289);
    sv_set_mem(0x1, 0x1, 0x160, func_2290);
    sv_set_mem(0x1, 0x2, 0x160, func_2293);
    sv_set_mem(0x1, 0, 0x161, func_2294);
    sv_set_mem(0x1, 0x1, 0x161, func_2295);
    sv_set_mem(0x1, 0x2, 0x161, func_2297);
    sv_set_mem(0x1, 0, 0x162, func_2301);
    sv_set_mem(0x1, 0x1, 0x162, func_2302);
    sv_set_mem(0x1, 0x2, 0x162, func_2304);
    sv_set_mem(0x1, 0, 0x163, func_2305);
    sv_set_mem(0x1, 0x1, 0x163, func_2306);
    sv_set_mem(0x1, 0x2, 0x163, func_2308);
    sv_set_mem(0x1, 0, 0x164, func_2313);
    sv_set_mem(0x1, 0x1, 0x164, func_2314);
    sv_set_mem(0x1, 0x2, 0x164, func_2316);
    sv_set_mem(0x1, 0, 0x156, func_2317);
    sv_set_mem(0x1, 0x1, 0x156, func_2318);
    sv_set_mem(0x1, 0x2, 0x156, func_2321);
    sv_set_mem(0x1, 0, 0x165, func_2322);
    sv_set_mem(0x1, 0x1, 0x165, func_2323);
    sv_set_mem(0x1, 0x2, 0x165, func_2326);
    sv_set_mem(0x1, 0x1, 0x25, func_2246);
}

void func_2244()
{
    
}

void func_2245()
{
    global51 = 0x229;
    global52 = 0x259;
    global53 = 0x275;
    global54 = 0x285;
    global55 = 0x292;
}

void func_2246()
{
    int var0;
    func_262();
    var0 = WorkModule(0x6, 0x13000106);
    func_269();
    if (var0 == 0)
    {
        if (ControlModule(0x2712, 0) == 0x1 && WorkModule(0x2712, 0x21000013) == 0x1)
        {
            WorkModule(0x2710, 0x2100001a);
        }
        if (!StopModule(0x1))
        {
            func_266();
        }
        global16 = func_266;
    }
    else if (var0 == 0x1)
    {
        if (!StopModule(0x1))
        {
            func_267();
        }
        global16 = func_267;
    }
    else if (var0 == 0x2)
    {
        if (!StopModule(0x1))
        {
            func_267();
        }
        global16 = func_267;
    }
    func_78(func_2247);
}

void func_2247()
{
    int var0;
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (gm_jab_one() == 0 && StatusModule(0x6) == 0 && ComboModule(0) < WorkModule(0x6, 0x13000107) && WorkModule(0x2712, 0x21000012) == 0x1) // v19
    {
        func_269();
    }
    if (WorkModule(0x6, 0x13000108) != 0 && gm_jab_one() == 0) // v19: no rapid jab
    {
        if (AttackModule(0x2727))
        {
            if (WorkModule(0x10, 0x21000011))
            {
                if (ControlModule(0x2712, 0))
                {
                    if (global18 == 0)
                    {
                        func_16(0x26, 0x1);
                        return 0x1;
                    }
                }
            }
        }
        if (WorkModule(0x15, 0x1e000053))
        {
            if (WorkModule(0x10, 0x21000011))
            {
                if (WorkModule(0x6, 0x11000003) >= WorkModule(0x6, 0x13000056))
                {
                    if (global18 == 0)
                    {
                        func_16(0x26, 0);
                        return 0x1;
                    }
                }
            }
        }
    }
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return;
    }
    var0 = WorkModule(0x6, 0x13000106);
    if (var0 == 0)
    {
        if (WorkModule(0x2712, 0x2100001a) == 0x1)
        {
            func_16(0x25, 0);
            return;
        }
    }
    else if (var0 == 0x1)
    {
        if (WorkModule(0x2712, 0x2100001a) == 0x1)
        {
            func_16(0x25, 0);
            return;
        }
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);
        return;
    }
}

void func_2248()
{
    WorkModule(0x2711, 0x20000079);
    WorkModule(0x2711, 0x2000007a);
    WorkModule(0x2711, 0x2000007b);
    WorkModule(0x2711, 0x2000007c);
}

int func_2249()
{
    if (WorkModule(0x10, 0x20000079) || WorkModule(0x10, 0x2000007a) || WorkModule(0x10, 0x2000007b) || WorkModule(0x10, 0x2000007c))
    {
        return 0x1;
    }
    return 0;
}

int func_2250()
{
    if (WorkModule(0x10, 0x20000079) && global18 == 0x2 || WorkModule(0x10, 0x2000007a) && global18 == 0 || WorkModule(0x10, 0x2000007b) && MotionModule(0x2712))
    {
        return 0x1;
    }
    if (WorkModule(0x10, 0x2000007c))
    {
        
    }
    return 0;
}

int func_2251()
{
    func_69();
    StatusModule(0x5, 0xffffffff, 0x32, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1192, 0x1000, 0x80, 0x1000);
    return 0;
}

int func_2252()
{
    if (global18 == 0)
    {
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    }
    else
    {
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
    }
    if (WorkModuleF(0, 0x2f) >= 100.0f)
    {
        func_16(0x15d, 0);
    }
    else
    {
        func_16(0x157, 0);
    }
    return 0x1;
}

void func_2253()
{
    
}

void func_2254()
{
    
}

int func_2255()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x192, 0, 0x80, 0);
    return 0;
}

void func_2256()
{
    float var0;
    float var1;
    func_2248();
    var0 = KineticModuleF(0, 0x1);
    var1 = KineticModuleF(0x1, 0x1);
    KineticModule(0x3);
    KineticModule(0xc, 0x2);
    gm_ns_begin(); // v18: the startup, at the charge animation's own speed
    if (global18 == 0)
    {
        func_22(0x22d, 0, 1.0f);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
    }
    else
    {
        func_22(0x241, 0, 1.0f);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
    }
    KineticModule(0x11, 0x3, var0, 0);
    KineticModule(0xf, 0x3, -0.009999999776482582f * PostureModuleF(0), 0);
    KineticModule(0xb, 0x3);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else
    {
        KineticModule(0xe, 0x1, 0, 0, var1, 0, 0, 0);
        KineticModule(0xb, 0x1);
    }
    gm_ns_grav(); // v18: the air's lighter gravity in the startup
    KineticModule(0xb, 0);
    DamageModule(0xb, 0x3, WorkModuleF(0, 0x500000d) + 0);
    if (!StopModule(0x1))
    {
        func_2257();
    }
    global16 = func_2257;
    func_78(func_2258);
}

void func_2257()
{
    WorkModule(0x9, 0x11000002);
}

void func_2258()
{
    float var0;
    float var1;
    if (global19 == 0x2 && global18 == 0)
    {
        KineticModule(0x3);
    }
    else if (global19 == 0 && global18 == 0x2)
    {
        KineticModule(0x3);
    }
    // v18: no charge (0x158) and no release: the punch on its own at gm_ns_go()
    if (gm_ns_charge())
    {
        DamageModule(0xb, 0, (float)0 + 0);
        func_16(0x15b, 0);
        return 0x1;
    }
    if (global19 != 0 && global18 == 0)
    {
        func_24(0x22d);
        MotionModule(0x4, 1.0f);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else if (global19 == 0 && global18 != 0)
    {
        func_24(0x241);
        MotionModule(0x4, 1.0f);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
        gm_ns_grav(); // v18
    }
}

void func_2259()
{
    gm_ns_end(global6 == 0x15b, global6 != 0x15b); // v18: the body boxes go on into the punch only; v24: anything else
                                                   // (a hit, a grab, a KO, a ledge grab ...) cuts every effect
}

int func_2260()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x192, 0, 0x80, 0);
    return 0;
}

void func_2261()
{
    float var0;
    func_2248();
    DamageModule(0xb, 0x3, WorkModuleF(0, 0x500000e) + 0);
    if (global18 == 0)
    {
        func_22(0x231, 0, 1.0f);
    }
    else
    {
        func_22(0x245, 0, 1.0f);
    }
    KineticModule(0xc, 0x2);
    if (global18 == 0)
    {
        var0 = WorkModuleF(0, 0x5000007) * PostureModuleF(0);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, -WorkModuleF(0, 0x5000009) * PostureModuleF(0), 0);
        KineticModule(0x14, 0x3, var0, 0);
    }
    else
    {
        var0 = WorkModuleF(0, 0x5000008) * PostureModuleF(0);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, -WorkModuleF(0, 0x500000a) * PostureModuleF(0), 0);
        KineticModule(0x14, 0x3, var0, 0);
    }
    KineticModule(0x10, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xc, 0x1);
    KineticModule(0x2712, 0);
    KineticModule(0x2712, 0x1);
    KineticModule(0x2712, 0x3);
    KineticModule(0x2712, 0x2);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    WorkModule(0x2710, 0x20000073);
    func_78(func_2262);
}

void func_2262()
{
    if (MotionModule(0x2712))
    {
        func_16(0x15a, 0);
        return 0x1;
    }
    if (global19 != 0 && global18 == 0)
    {
        func_24(0x231);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else if (global19 == 0 && global18 != 0)
    {
        func_24(0x245);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
    }
}

void func_2263()
{
    WorkModule(0x2711, 0x20000073);
}

int func_2264()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x192, 0, 0x80, 0);
    return 0;
}

void func_2265()
{
    float var0;
    float var1;
    func_2248();
    DamageModule(0xb, 0, (float)0 + 0);
    if (global18 == 0)
    {
        func_22(0x235, 0, 1.0f);
    }
    else
    {
        func_22(0x249, 0, 1.0f);
    }
    var0 = KineticModuleF(0, 0x1);
    var1 = KineticModuleF(0x1, 0x1);
    if (global18 == 0)
    {
        var0 *= WorkModuleF(0, 0x500000b);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    }
    else
    {
        var0 *= WorkModuleF(0, 0x500000c);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
    }
    KineticModule(0xb, 0x3);
    KineticModule(0xb, 0x1);
    KineticModule(0x2711, 0);
    KineticModule(0x2711, 0x1);
    KineticModule(0x2711, 0x3);
    KineticModule(0x2711, 0x2);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    func_78(func_2266);
}

void func_2266()
{
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
            KineticModule(0xc, 0);
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    if (global19 != 0 && global18 == 0)
    {
        func_23(0x235);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else if (global19 == 0 && global18 != 0)
    {
        func_23(0x249);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
    }
}

void func_2267()
{
    
}

int func_2268()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x192, 0, 0x80, 0);
    return 0;
}

void func_2269()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    float var7;
    float var8;
    func_2248();
    gm_ns_begin(); // v18
    gm_ns_body_boxes(); // again in the new status
    if (global18 == 0)
    {
        func_22(0x239, 0, 1.0f);
    }
    else
    {
        func_22(0x24d, 0, 1.0f);
    }
    KineticModule(0xc, 0x2);
    if (global18 == 0)
    {
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0);
    }
    else
    {
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0);
    }
    var0 = (float)WorkModule(0x6, 0x15000001) + 0;
    var1 = (float)WorkModule(0x6, 0x15000000) + 0;
    var1 += 1.0f;
    var2 = (float)WorkModule(0x6, 0x11000002) + 0;
    var3 = var2 - var1;
    var4 = var0 - var1;
    if (global18 == 0)
    {
        var5 = WorkModuleF(0, 0x5000006);
        var5 -= 1.0f;
        var6 = WorkModuleF(0, 0x5000002);
        var7 = var6;
        var7 += var6 * var5 * var3 / var4;
        var7 = gm_ns_v() * PostureModuleF(0); // v18: barely forward (was the charge's lunge, var7 above)
        var8 = gm_ns_brake();
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var7, 0);
        KineticModule(0x14, 0x3, var7, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0x10, 0x3, var8, 0);
    }
    else
    {
        var5 = WorkModuleF(0, 0x5000006);
        var5 -= 1.0f;
        var6 = WorkModuleF(0, 0x5000003);
        var7 = var6;
        var7 += var6 * var5 * var3 / var4;
        var7 = gm_ns_v() * PostureModuleF(0); // v18: barely forward
        var8 = gm_ns_brake();
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var7, 0);
        KineticModule(0x14, 0x3, var7, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0x10, 0x3, var8, 0);
    }
    KineticModule(0xb, 0x3);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    gm_ns_grav(); // v18: the startup's gravity in the air until the release
    func_78(func_2270);
}

void func_2270()
{
    float var0;
    float var1;
    gm_ns_punch(); // v18: the pull, the line, the recovery
    if (MotionModuleF(0x1) >= gm_ns_end_f())
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    if (global19 != 0 && global18 == 0)
    {
        var0 = KineticModuleF(0, 0x1);
        var1 = gm_ns_brake(); // v18
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0x10, 0x3, var1, 0);
        func_24(0x239);
        gm_ns_rate_again();
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else if (global19 == 0 && global18 != 0)
    {
        var0 = KineticModuleF(0, 0x1);
        var1 = gm_ns_brake(); // v18
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0x10, 0x3, var1, 0);
        func_24(0x24d);
        gm_ns_rate_again();
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
        gm_ns_grav(); // v18: the stage of the air's gravity he's at
    }
}

void func_2271()
{
    // v18; v24: anything but its own end (Wait / Fall from its end frame, func_2270) is an interrupt: every effect cut
    gm_ns_end(0, !(MotionModuleF(0x1) >= gm_ns_end_f() && (global6 == 0 || global6 == 0xe)));
}

int func_2272()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x192, 0, 0x80, 0);
    return 0;
}

void func_2273()
{
    float var0;
    func_2248();
    WorkModule(0x7, 0, 0x11000003);
    var0 = KineticModuleF(0, 0x1);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    }
    else
    {
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0xf, 0x3, 0, 0);
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
    }
    KineticModule(0xb, 0x3);
    KineticModule(0xb, 0);
    KineticModule(0xe, 0x2, 0xb, 0, 0, 0, 0, 0);
    KineticModule(0xc, 0x2);
    if (global18 == 0)
    {
        func_22(0x251, 0, 1.0f);
    }
    else
    {
        func_22(0x255, 0, 1.0f);
    }
    EffectModule(0x20, 0x1a);
    if (global18 == 0)
    {
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    func_78(func_2274);
}

void func_2274()
{
    float var0;
    float var1;
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    if (global19 != 0 && global18 == 0)
    {
        func_23(0x251);
        var0 = KineticModuleF(0xa, 0x3);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        var1 = KineticModuleF(0xa, 0);
        KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0, var1, 0);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
    }
    else if (global19 == 0 && global18 != 0)
    {
        func_23(0x255);
        var0 = KineticModuleF(0xa, 0x3);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        var1 = KineticModuleF(0xa, 0);
        KineticModule(0xe, 0, 0x4, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0, var1, 0);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
    }
}

void func_2275()
{
    WorkModule(0, 0 + 0, 0x2f);
    WorkModule(0x7, 0, 0x10000083);
}

int func_2276()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1412, 0x1000, 0x200, 0x1000);
    return 0;
}

void func_2277()
{
    func_16(0x15e, 0);
}

void func_2278()
{
    
}

void func_2279()
{
    
}

int func_2280()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x5, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x412, 0x1000, 0x200, 0);
    return 0;
}

void func_2281()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    func_2248();
    WorkModule(0x2711, 0x2100000d);
    var0 = 0;
    var1 = 0;
    // v14: Little Mac's custom 2 (Grounding Blow, its params in his vl rows) with its startup doubled: the jump plays at
    // gm_ss_jump_rate() (half the custom's 1 / 0.8) and the leap is the same arc slowed down as much (speeds / slow,
    // gravity and friction / slow^2); the take-off speed (0x6000002 / 3, read but never applied in vanilla) set here
    if (global18 == 0)
    {
        func_22(0x25d, 0, gm_ss_jump_rate());
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        var0 = WorkModuleF(0, 0x6000000) * PostureModuleF(0);
        var1 = WorkModuleF(0, 0x6000002);
    }
    else
    {
        func_22(0x265, 0, gm_ss_jump_rate());
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        var0 = WorkModuleF(0, 0x6000001) * PostureModuleF(0);
        var1 = WorkModuleF(0, 0x6000003);
    }
    func_20(0x2);
    KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, var0 / gm_ss_slow(), 0);
    var2 = WorkModuleF(0, 0x6000008);
    KineticModule(0xf, 0x3, 0, 0);
    KineticModule(0x10, 0x3, var2 / (gm_ss_slow() * gm_ss_slow()), 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x31) / (gm_ss_slow() * gm_ss_slow()));
    KineticModule(0x11, 0x1, var1 / gm_ss_slow());
    KineticModule(0xb, 0x1); // v14: the gravity energy on for the leap (whatever the status before left)
    KineticModule(0xc, 0x2);
    var3 = (float)WorkModule(0x6, 0x1600000b) + 0;
    WorkModule(0, var3 + 0, 0);
    var4 = WorkModule(0x6, 0x16000006);
    WorkModule(0x7, var4, 0x10000086);
    gm_ss_leap_start(); // v15: the guard point from the apex
    if (!StopModule(0x1))
    {
        func_2282();
    }
    global16 = func_2282;
    func_78(func_2283);
}

void func_2282()
{
    WorkModule(0xa, 0x10000086);
}

void func_2283()
{
    float var0;
    float var1;
    float var2;
    gm_ss_leap(); // v15: the guard point from the leap's apex, its hits
    if (global18 == 0)
    {
        if (WorkModule(0x6, 0x10000086) < 0)
        {
            var0 = KineticModuleF(0, 0x1);
            KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
            KineticModule(0x11, 0x3, var0, 0);
            KineticModule(0xb, 0x3);
            func_16(0x19, 0);
            return 0x1;
        }
    }
    if (MotionModule(0x2712))
    {
        func_16(0x160, 0);
        return 0x1;
    }
    if ((ControlModule(0x2710, 0x1) || ControlModule(0x2710, 0)) && global9 > (float)0)
    {
        WorkModule(0x2710, 0x2100000d);
    }
    if (WorkModule(0x10, 0x2100000d))
    {
        var1 = (float)WorkModule(0x6, 0x16000007) + 0;
        var2 = MotionModuleF(0x1);
        if (var1 <= var2)
        {
            func_16(0x160, 0);
            return 0x1;
        }
    }
}

void func_2284()
{
    gm_ss_guard_set(0); // v15: the leap's end (the punch's main turns it back on the same frame)
}

int func_2285()
{
    // v14: SpecialSJumpEnd (never entered in vanilla) is the command throw (gm_ss_throw_*): the catch attributes of
    // CatchPull / Throw (0x1, 0x4000002) on Little Mac's special's
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0x1, 0, 0x412, 0x4000002, 0x200, 0);
    return 0;
}

void func_2286()
{
    gm_ss_throw_start(); // v14 (vanilla: SpecialSJumpEnd's motion, then Wait / Fall at its end: func_2287)
}

void func_2287()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
}

void func_2288()
{
    gm_ss_throw_end(); // v14
}

int func_2289()
{
    StatusModule(0x5, 0x2, 0x32, 0x5, 0x2, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x412, 0, 0x200, 0);
    return 0;
}

void func_2290()
{
    func_2248();
    KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    func_22(0x269, 0, gm_ss_blow_rate()); // v14: the custom's 1 / 0.8
    gm_ss_blow_start(); // v14: gravity back from the slowed jump, the guard point on
    if (!StopModule(0x1))
    {
        func_2291();
    }
    global16 = func_2291;
    func_78(func_2292);
}

void func_2291()
{
    WorkModule(0xa, 0x10000086);
}

void func_2292()
{
    if (gm_ss_blow()) // v14: the guard point's hitstop / end, the catch -> the command throw
    {
        return 0x1;
    }
    if (func_56())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (WorkModule(0x6, 0x10000086) < 0)
        {
            func_16(0x161, 0);
            return 0x1;
        }
    }
    if (MotionModule(0x2712))
    {
        func_16(0xe, 0); // v16: Fall (was FallSpecial 0x10): he can act after the side special
        return 0x1;
    }
}

void func_2293()
{
    gm_ss_guard_set(0); // v14
}

int func_2294()
{
    StatusModule(0x5, 0, 0x32, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x412, 0, 0x200, 0);
    return 0;
}

void func_2295()
{
    float var0;
    float var1;
    func_2248();
    var0 = KineticModuleF(0, 0x1);
    KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
    KineticModule(0x11, 0x3, var0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0, 0x2, 0, 0, 0, 0, 0);
    KineticModule(0xb, 0);
    KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    KineticModule(0xc, 0x1);
    var1 = MotionModuleF(0x1) - 10.0f;
    if (var1 < 0)
    {
        var1 = 0;
    }
    func_22(0x271, var1, 1.0f);
    func_78(func_2296);
}

void func_2296()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712) && global9 >= (float)WorkModule(0x6, 0x1600000a))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0); // v16: Fall (was FallSpecial 0x10)
        }
        return 0x1;
    }
}

void func_2297()
{
    
}

int func_2298()
{
    StatusModule(0x2711, 0x162);
    return 0x1;
}

void func_2299()
{
    
}

void func_2300()
{
    
}

int func_2301()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1422, 0x1000, 0x100, 0x1000);
    return 0;
}

void func_2302()
{
    gm_uh_start(); // v27 (vanilla: SpecialHiStart / SpecialAirHiStart, then 0x163 at their end: func_2303)
}

void func_2303()
{
    if (MotionModule(0x2712))
    {
        func_16(0x163, 0);
        return 0x1;
    }
}

void func_2304()
{
    gm_uh_end(); // v27
}

int func_2305()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x5, 0x3, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x422, 0, 0x100, 0);
    return 0;
}

void func_2306()
{
    WorkModule(0x7, 0x275, 0x11000002);
    WorkModule(0x7, 0x275, 0x11000003);
    WorkModule(0, WorkModuleF(0, 0x7000003) + 0, 0x1000006);
    WorkModule(0, WorkModuleF(0, 0x7000005) + 0, 0x1000007);
    WorkModule(0, WorkModuleF(0, 0x7000006) + 0, 0x1000008);
    WorkModule(0, WorkModuleF(0, 0x7000000) + 0, 0x100000d);
    WorkModule(0, WorkModuleF(0, 0x7000004) + 0, 0x100000a);
    WorkModule(0, WorkModuleF(0, 0x7000002) + 0, 0x1000009);
    WorkModule(0, WorkModuleF(0, 0x7000001) + 0, 0x100000b);
    WorkModule(0, WorkModuleF(0, 0x7000007) + 0, 0x100000c);
    WorkModule(0x7, WorkModule(0x6, 0x17000008), 0x11000005);
    WorkModule(0x7, 0x10, 0x11000004);
    func_2328();
    WorkModule(0x2710, 0x2100000d);
    func_78(func_2307);
}

void func_2307()
{
    func_2329();
    if (MotionModuleF(0x1) > 28.0f)
    {
        WorkModule(0x2711, 0x2100000d);
    }
    if (global18 == 0 && KineticModuleF(0x1, 0x1) < 0)
    {
        func_16(0x10, 0);
    }
}

void func_2308()
{
    
}

int func_2309()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1432, 0, 0x400, 0x1000);
    return 0;
}

void func_2310()
{
    gm_dl_begin(); // v23: the stand on the ground, the slam in the air
    func_78(func_2311);
}

void func_2311()
{
    gm_dl_loop(); // v23
}

void func_2312()
{
    gm_dl_end(); // v23
}

int func_2313()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0xffffe000, 0xfffffffc, 0xffffffc0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x432, 0, 0x400, 0);
    return 0;
}

void func_2314()
{
    float var0;
    if (global9 < (float)0x1)
    {
        KineticModule(0xc, 0x1);
        KineticModule(0xc, 0);
        KineticModule(0xc, 0x2);
        if (global18 == 0)
        {
            func_22(0x289, 0, 1.0f);
        }
        else
        {
            func_22(0x291, 0, 1.0f);
        }
        return;
    }
    WorkModule(0x2710, 0x2100000d);
    if (global18 == 0)
    {
        var0 = -WorkModuleF(0, 0x8000009) * PostureModuleF(0);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0xb, 0x3);
    }
    else
    {
        var0 = -WorkModuleF(0, 0x800000a) * PostureModuleF(0);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0xb, 0x3);
    }
    func_78(func_2315);
}

void func_2315()
{
    float var0;
    float var1;
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
            return;
        }
        else
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (WorkModule(0x10, 0x21000013))
    {
        if (KineticModule(0x4, 0x1) == 0)
        {
            KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
            KineticModule(0xb, 0x1);
        }
        WorkModule(0x2711, 0x21000013);
    }
    if (WorkModule(0x10, 0x21000011))
    {
        if (global18 == 0)
        {
            var0 = WorkModuleF(0, 0x800000b) * PostureModuleF(0);
            var1 = WorkModuleF(0, 0x800000d);
            KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
            KineticModule(0x11, 0x3, var0, 0);
            KineticModule(0x14, 0x3, var0, 0);
            KineticModule(0x10, 0x3, var1, 0);
            KineticModule(0xb, 0x3);
        }
        else
        {
            var0 = WorkModuleF(0, 0x800000c) * PostureModuleF(0);
            var1 = WorkModuleF(0, 0x800000e);
            KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
            KineticModule(0x11, 0x3, var0, 0);
            KineticModule(0x14, 0x3, var0, 0);
            KineticModule(0x10, 0x3, var1, 0);
            KineticModule(0xb, 0x3);
        }
        WorkModule(0x2711, 0x21000011);
    }
    if (WorkModule(0x10, 0x21000012))
    {
        var0 = KineticModuleF(0, 0x1);
        if (global18 == 0)
        {
            var0 *= WorkModuleF(0, 0x8000015);
            var1 = WorkModuleF(0, 0x800000d);
            KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
            KineticModule(0x11, 0x3, var0, 0);
            KineticModule(0x10, 0x3, var1, 0);
            KineticModule(0xb, 0x3);
        }
        else
        {
            var0 *= WorkModuleF(0, 0x8000016);
            var1 = WorkModuleF(0, 0x800000e);
            KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
            KineticModule(0x11, 0x3, var0, 0);
            KineticModule(0x10, 0x3, var1, 0);
            KineticModule(0xb, 0x3);
        }
        WorkModule(0x2711, 0x21000012);
    }
    if (global19 != 0 && global18 == 0)
    {
        GroundModule(0x2710, 0x2);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x289);
        }
        else
        {
            func_22(0x289, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xc, 0x1);
        var0 = KineticModuleF(0, 0x1);
        var1 = WorkModuleF(0, 0x800000d);
        KineticModule(0xe, 0x3, 0, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0x10, 0x3, var1, 0);
        KineticModule(0xb, 0x3);
    }
    else if (global19 == 0 && global18 != 0)
    {
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x291);
        }
        else
        {
            func_22(0x291, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
        KineticModule(0xb, 0x1);
        var0 = KineticModuleF(0, 0x1);
        var1 = WorkModuleF(0, 0x800000d);
        KineticModule(0xe, 0x3, 0x6, 0, 0, 0, 0, 0);
        KineticModule(0x11, 0x3, var0, 0);
        KineticModule(0x14, 0x3, var0, 0);
        KineticModule(0x10, 0x3, var1, 0);
        KineticModule(0xb, 0x3);
    }
}

void func_2316()
{
    
}

int func_2317()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x6, 0x1003e2, 0, 0);
    return 0;
}

void func_2318()
{
    BattleObject(0x25);
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    ItemModule(0x18, 0x2);
    func_2320();
    func_78(func_2319);
}

void func_2319()
{
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0);
        }
        else
        {
            func_16(0xe);
        }
        return;
    }
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2320();
    }
}

void func_2320()
{
    if (global18 == 0)
    {
        GroundModule(0x2710, 0x1);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x295);
        }
        else
        {
            func_22(0x295, 0, 1.0f);
        }
    }
    else
    {
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x297);
        }
        else
        {
            func_22(0x297, 0, 1.0f);
        }
    }
    WorkModule(0x2710, 0x2100000d);
}

void func_2321()
{
    BattleObject(0x26);
}

int func_2322()
{
    StatusModule(0x5, 0xffffffff, 0x33, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0, 0x1003e2, 0, 0);
    return 0;
}

void func_2323()
{
    HitModule(0x2710, 0x2);
    AreaModule(0x2710, 0);
    func_2325();
    func_78(func_2324);
}

void func_2324()
{
    if (CancelModule(0x2713) == 0x1 && (func_39() != 0 || func_41() != 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0);
        }
        else
        {
            func_16(0xe);
        }
        return;
    }
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2325();
    }
}

void func_2325()
{
    if (global18 == 0)
    {
        GroundModule(0x2710, 0x1);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x296);
        }
        else
        {
            func_22(0x296, 0, 1.0f);
            func_22(0x296, 69.0f, 1.0f);
        }
    }
    else
    {
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x10, 0x2100000d))
        {
            func_23(0x298);
        }
        else
        {
            func_22(0x298, 0, 1.0f);
            func_22(0x298, 69.0f, 1.0f);
        }
    }
    WorkModule(0x2710, 0x2100000d);
}

void func_2326()
{
    func_110();
}

void func_2327()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (WorkModule(0x2712, 0x2100000e) == 0 && WorkModule(0x2712, 0x2100000d) == 0x1)
    {
        WorkModule(0x2710, 0x2100000e);
        KineticModule(0, 0x42);
        func_94();
        if (!WorkModule(0x10, 0x21000011))
        {
            BattleObject(0x17, 0x4);
        }
    }
    else if (global1 != 0x19 && WorkModule(0x10, 0x2100000e) && !WorkModule(0x10, 0x2100000d) && KineticModule(0x18) != 0xa)
    {
        KineticModule(0, 0xa);
        var0 = WorkModuleF(0, 0x100000e);
        var1 = WorkModuleF(0, 0x100000f);
        if (var0 > 0 && var0 != 1.0f)
        {
            var2 = KineticModuleF(0xa, 0x3);
            KineticModule(0x11, 0x3, var2 * var0, 0);
        }
        if (var1 > 0 && var1 != 1.0f)
        {
            var3 = KineticModuleF(0xb, 0x1);
            KineticModule(0x11, 0x1, var3 * var1);
        }
    }
    if (WorkModule(0x2712, 0x2100000f) == 0x1)
    {
        WorkModule(0x2711, 0x2100000f);
        printf("super_jump_punch_uniq x abs: %f LR_STICK_X: %f", func_84(), WorkModuleF(0, 0x1000006));
        if (func_84() > WorkModuleF(0, 0x1000006))
        {
            func_33();
        }
    }
}

void func_2328()
{
    float var0;
    WorkModule(0, WorkModuleF(0, 0x100000c), 0x1);
    var0 = (float)WorkModule(0x6, 0x11000005);
    WorkModule(0, var0, 0);
    WorkModule(0x2710, 0x20000003);
    if (global18 == 0)
    {
        KineticModule(0, 0x40);
        func_22(WorkModule(0x6, 0x11000002), 0, 1.0f);
    }
    else
    {
        func_94();
        KineticModule(0, 0x41);
        WorkModule(0x2710, 0x21000010);
        func_22(WorkModule(0x6, 0x11000003), 0, 1.0f);
        WorkModule(0x17, 0x1e000002);
    }
    WorkModule(0x16, 0x1e00001e);
    if (!StopModule(0x1))
    {
        func_2327();
    }
    global16 = func_2327;
}

void func_2329()
{
    if (func_56() == 0x1)
    {
        return;
    }
    if (WorkModule(0x15, 0x1e00001e) == 0x1 && global18 == 0)
    {
        if (WorkModule(0x2712, 0x2100000d) == 0x1)
        {
            if (MotionModuleF(0xb) < 0)
            {
                func_16(0x19, 0);
            }
        }
        else if (WorkModule(0x10, 0x2100000e))
        {
            if (KineticModuleF(0x1, 0x1) < 0)
            {
                func_16(0x19, 0);
            }
        }
    }
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(WorkModule(0x6, 0x11000004), 0);
    }
}

// ===================================================================
// Universal mechanics (docs/universal-mechanics.md), added by tools/universal_mechanics.py; the same
// code as Hero's (fighters/brave/brave.c, the universal roll-off) and Captain Falcon's / Kirby's /
// Luigi's / Sonic's.
// Roll-off: the rolls' ACMD gives them their speed (EscapeF +S / EscapeB -S added at frame
// rolloff_start_frame(), 0 at frame 27); kinetic 0x6 so the animation doesn't move gigamac.
// Every roll frame: before the speed frame, or while shield is held (ControlModule(0x2712, 3)),
// ground correction 0x2 (stops at edges); from the speed frame on, 0x1 (can slide off). Sliding off
// (into Fall, or an attack buffered off the edge) keeps the roll's speed: the roll end sets flag
// 0x20000044 (no max air speed), and it stays off until the stick stops holding the way he moves,
// he lands / grabs a ledge or he's hit (rolloff_hold_update, every frame). rolloff_fall_speed()
// scales the carried speed once. Lock: global62 counts the frames in a row shield has been held this
// roll; at rolloff_lock_frames() (10) the roll can't slide off for the rest of it. global63: slid off.
// global64: the roll-off took the air speed cap off (rolloff_hold_update puts it back).
// ===================================================================
float rolloff_start_frame() { return 5.0f; } // = the ACMD's speed frame
float rolloff_clear_frames() { return 3.0f; } // the carried speed is cleared on the roll's frames before this
int   rolloff_lock_frames()  { return 10; }   // shield held this many frames in a row: no roll-off for the rest of the roll
float rolloff_air_speed_mult() { return 1.0f; } // speed carried off a ledge x this (1.0 = unchanged)

void rolloff_fall_speed()
{
    float x;
    float y;
    if (global63 != 0)
    {
        global63 = 0;
        if (rolloff_air_speed_mult() != 1.0f)
        {
            x = KineticModuleF(0xa, 0x3);
            y = KineticModuleF(0xb, 0x3);
            KineticModule(0x11, 0x3, x * rolloff_air_speed_mult(), y);
        }
    }
}

void rolloff_update()
{
    if (MotionModuleF(0x1) < 1.0f)
    {
        global62 = 0; // new roll
    }
    if (MotionModuleF(0x1) < rolloff_clear_frames()) // no speed carried into the roll (it comes in when the roll
    {                                                // starts; the ACMD's clear didn't reach it), well before the
        KineticModule(0x11, 0x3, 0, 0);              // ACMD adds the roll's speed (user)
        KineticModule(0x11, 0x2, 0, KineticModuleF(0xb, 0x2)); // and a dash's slide, energy 2 (user: a back roll
    }                                                          // out of a dash went almost nowhere)
    if (global62 < rolloff_lock_frames())
    {
        if (ControlModule(0x2712, 0x3))
        {
            global62++;
        }
        else
        {
            global62 = 0;
        }
    }
    if (MotionModuleF(0x1) >= rolloff_start_frame() && !ControlModule(0x2712, 0x3) && global62 < rolloff_lock_frames())
    {
        GroundModule(0x2710, 0x1);
    }
    else
    {
        GroundModule(0x2710, 0x2);
    }
}

// ===================================================================
// Tilts / down smash out of run, the dash and the turns (universal mechanic): when attack is
// pressed, stick Y <= -run_tilt_y() (0.5): down smash if flicked down in the last run_smash_flick()
// (4) frames or the down smash command is set, else down tilt; stick Y >= run_tilt_y(): up tilt.
// Shield out of run is the game's own (Run main turns the Shield group on).
// ===================================================================
float run_tilt_y()      { return 0.5f; }
int   run_smash_flick() { return 4; }

int run_attack_update()
{
    if (!(global38 & 0x1)) // attack pressed this frame
    {
        return 0;
    }
    if (global24 & 0x20) // up smash: the loops' own check
    {
        return 0;
    }
    if (global24 & 0x40 || global32 <= -run_tilt_y() && global47 < run_smash_flick())
    {
        func_16(0x2e, 0x1); // AttackLw4Start
        return 0x1;
    }
    if (global32 <= -run_tilt_y())
    {
        func_16(0x2a, 0x1); // AttackLw3
        return 0x1;
    }
    if (global32 >= run_tilt_y())
    {
        func_16(0x29, 0x1); // AttackHi3
        return 0x1;
    }
    return 0;
}

// Turn (0x6) / TurnDash (0x7) loops: tilts / down smash when the turn came out of a Dash (0x3).
int dash_turn_attack_update()
{
    if (global5 != 0x3 || global18 != 0)
    {
        return 0;
    }
    return run_attack_update();
}


// ===================================================================
// Roll-off momentum (Hero's, the universal version: fighters/brave/brave.c, his fixes 61 / 62 / 85).
// The speed carried off a ledge isn't held to the air speed cap (flag 0x20000044 off) for as long as
// the stick holds the way he moves on screen (raw stick X, position variable 0x0F000260, times
// rolloff_dir, past rolloff_hold_x()), whatever he does in the air (Fall, an aerial, a special, an air
// dodge, a jump); on a frame attack or special is pressed the stick doesn't count (a stick click's
// neutral move zeroes it for that frame). Landing or a ledge (situation not air) or a hit (Damage
// 0x45 - DamageFall 0x4C) puts the cap back too. rolloff_dir: the way he moves (1 right, -1 left), from
// his X (position variable 0x0F000000) against the last frame's (rolloff_last_x) once he's off (a roll can
// turn him round, so not his facing). global64: the cap is off from a roll-off. The speed itself is
// the ACMD's, set once, x rolloff_air_speed_mult() once (Fall's main, or here when he slid straight
// into an air action: global63 still set outside Fall and the rolls), then air friction slows it.
// ===================================================================
float rolloff_dir;      // the way he moves on screen once he's off: 1 right, -1 left, 0 not known yet
float rolloff_last_x;   // his X the frame before
float rolloff_hold_x() { return 0.3f; } // the stick past this, on screen, the way he moves keeps the cap off

void rolloff_hold_update()
{
    float x;
    x = WorkModuleF(0, 0x0f000000);
    if (global64)
    {
        if (rolloff_dir == 0)
        {
            if (x > rolloff_last_x + 0.01f)
            {
                rolloff_dir = 1.0f;
            }
            else if (x < rolloff_last_x - 0.01f)
            {
                rolloff_dir = -1.0f;
            }
        }
        if (StatusModule(0x1) != 0x2 || global4 >= 0x45 && global4 <= 0x4c
            || rolloff_dir != 0 && WorkModuleF(0, 0x0f000260) * rolloff_dir < rolloff_hold_x()
               && ControlModule(0x2710, 0) == 0 && ControlModule(0x2710, 0x1) == 0)
        {
            global64 = 0;
            rolloff_dir = 0;
            WorkModule(0x14, 0x20000044);
        }
    }
    rolloff_last_x = x;
    if (global63 != 0 && global4 != 0xe && global4 != 0x20 && global4 != 0x21)
    {
        if (StatusModule(0x1) == 0x2)
        {
            rolloff_fall_speed(); // slid straight into an air action: the multiplier now, once
        }
        else
        {
            global63 = 0;
        }
    }
}

// ===================================================================
// Air run (Giga Mac v5, fighters/gigamac/README.md "Air run"): running off an edge (the stage's or a
// platform's: the trigger is only "Dash / Run left the ground", whatever the floor) with the stick held
// forward keeps him running in the air (Fall, playing the Run motion) at gm_ar_speed() a frame, while his
// fall speeds up slowly: gravity gm_ar_grav_start() for gm_ar_hover() frames, then rising linearly to his
// own gravity (param 0x3000018) over gm_ar_ramp() frames, max fall his own (0x3000019). gm_ar_t counts
// the frames (paused in hitlag) and keeps counting through the moves started from the air run (ground
// tilts / smashes / dash attack / jump squat / specials / air dodge, played in the air), so their fall
// matches uninterrupted air running; when one ends, the stick forward resumes the air run, else Fall.
// Moves (gm_ar_family): 1 ramp + air-run X speed, 2 ramp (the special moves him sideways itself),
// 3 counted only (the special's own movement both ways), 4 the air dodge: his normal one (own gravity,
// max fall and X cap; after it the ramp resumes at the frame whose fall speed is his: gm_ar_remap). Anything else ends the air run (gm_ar_shift,
// before that status's pre). Landing: from Fall, Run with the stick forward, else the normal landing;
// in a ground move, it goes on on the ground (kinetic / ground correction back to the move's own).
// ===================================================================
int   gm_ar_on;        // the air run (or a move out of it) is on
int   gm_ar_t;         // frames since he ran off
float gm_ar_dir;       // the way he runs: 1 right, -1 left
int   gm_ar_out;       // frames in a row the stick hasn't held forward
int   gm_ar_jump;      // the ground jump out of the air run (Jump's main sets the jump count)
int   gm_ar_e0;        // v12: 1 while gm_ar_apply holds energy 0 (the motion's own movement) off in Fall's air run
int   gm_ar_e3;        // v12: 1 while his X is energy 3's air-run speed (family 1: Fall and the moves that keep it)
int   gm_ar_ak;        // v13: 1 once an attack press has been seen in this air run (gm_ar_ax / gm_ar_ay hold its stick)
float gm_ar_ax;        // v13: the stick X (screen) on the frame attack was last pressed
float gm_ar_ay;        // v13: the stick Y on that frame

float gm_ar_speed()      { return gm_dash_v; } // air-run X speed a frame: the dash build-up's (v6; v5: run_speed_max, 2.8)
float gm_ar_grav_start() { return 0.004f; } // gravity while he barely sinks
int   gm_ar_hover()      { return 20; }     // frames at gm_ar_grav_start()
int   gm_ar_ramp()       { return 120; }    // frames for the gravity to rise to his own after that
float gm_ar_hold_x()     { return 0.3f; }   // stick forward past this keeps the run
// v13: A with the stick forward at least this: dash attack (as out of Run). The game's own "full" stick: fighter_param_common
// 0x2000007 "Dash / Fsmash sensitivity" 0.83 (the dash's and the forward smash's stick threshold; v5 - v12: 0.7)
float gm_ar_dash_x()     { return WorkModuleF(0, 0x2000007); }
// v13: A with the stick forward at least this (and under gm_ar_dash_x()): forward tilt. The game's own tilt threshold:
// fighter_param_common 0x2000031 "Ftilt sensitivity" 0.25 (the S3 command's, exe 0x02E71774; v5 - v12: 0.3). The C-stick's
// tilt setting presses attack with the stick at 105 x 0.32 = 33 / 118 = 0.28 its way (exe 0x030B6C54): a forward tilt
float gm_ar_tilt_x()     { return WorkModuleF(0, 0x2000031); }
// v13: frames the stick may be out of forward (let go, or pulled back) before the air run ends; the run (its speed, the
// Run motion, the slow fall) and all its inputs (jump, tilts, smashes, specials, air dodge) go on through them, and
// pushing forward again within them keeps the run going. The run ends at the end of the last one (v5 - v12: 3, ending
// on the 4th). Change this number to change the delay.
int   gm_ar_letgo_grace() { return 8; }

// v11: an aerial or the jump out of the air run keeps its X speed as the roll-off's momentum (Hero's, the universal
// version: docs/universal-mechanics.md "Roll-off" 4 - 6): energy 3's X (his X in the air run: energy 2 is off there)
// carried into the new status (set once, after its kinetic set-up: gm_ar_carry_set from func_78 / the per-frame hook),
// the air control back on (the stick drifts on top), the air X cap kept off (flag 0x20000044) with the roll-off's
// mark (global64, rolloff_dir = the way he ran) so rolloff_hold_update puts it back when the stick stops holding that
// way, he lands or is hit; meanwhile air friction (air_brake_x) slows it, as after a roll-off
int   gm_ar_cpend;     // 1: the carried speed is still to be set on the new status
float gm_ar_cv;        // the carried X speed (world)

void gm_ar_carry_set()
{
    if (StatusModule(0x1) == 0x2)
    {
        // world X already: the air run's speed x gm_ar_dir (his facing when he ran off), as gm_ar_apply sets it.
        // v12: on energy 2, the air control (v11 put it on energy 3, which the air kinetic types leave out of his
        // movement: the jump's set-up gives the X to energy 2 (0x02E7A41C), an aerial's (FALL) the summed speed
        // (0x02E7B5D0), as the game carries the roll-off's), energy 3's X 0
        KineticModule(0x11, 0x2, gm_ar_cv, KineticModuleF(0xb, 0x2));
        KineticModule(0x11, 0x3, 0, KineticModuleF(0xb, 0x3));
    }
    gm_ar_cpend = 0;
}

void gm_ar_carry()
{
    gm_ar_cv = gm_ar_speed() * gm_ar_dir; // his X in the air run (energy 3 alone, set every frame: not the braked
                                          // value the energy holds between frames)
    global64 = 0x1;
    rolloff_dir = gm_ar_dir;
    WorkModule(0x2710, 0x20000044);
    gm_ar_stop(0x1);
    gm_ar_cpend = 0x1;
}

int gm_ar_air()
{
    if (gm_ar_on && StatusModule(0x1) == 0x2)
    {
        return 0x1;
    }
    return 0;
}

int gm_ar_fwd()
{
    if (global48 * gm_ar_dir >= gm_ar_hold_x())
    {
        return 0x1;
    }
    return 0;
}

int gm_ar_family(int s)
{
    if (s == 0xe || s == 0xa || s >= 0x27 && s <= 0x33 || s == 0x152 || s == 0x157) // v23: not 0x155 (the slam's own)
    {
        return 0x1;
    }
    if (s == 0x22)
    {
        return 0x4; // the air dodge: his own, whole (own gravity / max fall, the X cap)
    }
    if (s == 0x15a || s == 0x15b || s == 0x15d)
    {
        return 0x2;
    }
    if (s == 0x3 || s == 0x4 || s == 0x153 || s == 0x15e || s == 0x15f || s == 0x160 || s == 0x158 || s == 0x164)
    {
        return 0x3;
    }
    return 0;
}

float gm_ar_g()
{
    float g;
    int k;
    g = gm_ar_grav_start();
    k = gm_ar_t - gm_ar_hover();
    if (k > 0)
    {
        if (k >= gm_ar_ramp())
        {
            return WorkModuleF(0, 0x3000018);
        }
        g += (WorkModuleF(0, 0x3000018) - g) * (float)k / (float)gm_ar_ramp();
    }
    return g;
}

// the ramp's gravity / the air-run X speed, for this frame (idempotent: every main calls it after its kinetic reset)
void gm_ar_apply()
{
    int k;
    if (gm_ar_cpend && !gm_ar_on)
    {
        gm_ar_carry_set(); // v11: the speed carried out of the air run, once the new status has set its kinetics up
    }
    if (!gm_ar_air())
    {
        return;
    }
    k = gm_ar_family(global4);
    gm_ar_e3 = 0;
    if (k == 0x1)
    {
        gm_ar_e3 = 0x1;
    }
    if (k == 0x1 || k == 0x2)
    {
        KineticModule(0xf, 0x1, -gm_ar_g());
        KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    }
    if (k == 0x1)
    {
        // world X: gm_ar_dir is his facing when he ran off (PostureModuleF(0) in gm_ar_leave), the way he runs
        KineticModule(0x11, 0x3, gm_ar_speed() * gm_ar_dir, KineticModuleF(0xb, 0x3));
        // v12: energy 3 on. The air kinetic types (Fall's FALL 0x13: 0x02E7B5D0) reset energies 0 / 1 / 2 only
        // (0x02C5474C turns each one it resets on), not 3, and his movement is the sum of the energies that are on
        // (0x02C508EC): v6 - v11's air-run speed on energy 3 is only his X with it on, as on the ground (Dash / Run's
        // type 0x6 resets energy 3 alone, 0x02E7AE40)
        KineticModule(0xb, 0x3);
        // v11: energy 2 (the air control: the stick's drift, up to air_speed_x_stable 1.7) at 0 and off, as Dash /
        // Run hold it at 0 on the ground (gm_dash_set): his X is energy 3's alone, the ground speed (v5 - v10 added
        // the stick's drift on top: the ledge run was up to 1.7 a frame faster than the run)
        KineticModule(0x11, 0x2, 0, KineticModuleF(0xb, 0x2));
        KineticModule(0xc, 0x2);
        if (global4 == 0xe)
        {
            // v12: energy 0 (the motion's movement) off in Fall's air run. FALL resets it on (type 4) and its update
            // (0x02E823F0) moves him by the playing motion's TransN: the air run plays the Run motion, whose TransN
            // moves 2.68 a frame (x his 1.09 scale: 2.92), so v5 - v11 ran off ledges at a fixed 2.92 a frame
            // whatever the dash, the build-up or the stick (the user's "set speed")
            KineticModule(0x11, 0, 0, 0);
            KineticModule(0xc, 0);
            gm_ar_e0 = 0x1;
        }
    }
    if (k == 0x4)
    {
        // the air dodge: his own gravity and max fall; v11: the X cap stays off (the air run's momentum, as the
        // roll-off's through an air dodge; v5 - v10 put the cap back for it), the air control on
        KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
        KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
        KineticModule(0xb, 0x2);
    }
}

// back into the air run after the air dodge: the ramp's frame whose fall speed (the ramp summed from frame 1)
// first reaches his fall speed now, so the fall speed goes on from where it is
void gm_ar_remap()
{
    float v;
    float s;
    int t;
    v = -KineticModuleF(0x1, 0x1); // his vertical speed now (as the specials read it)
    s = 0;
    t = 0;
    gm_ar_t = 0;
    while (s < v && t < gm_ar_hover() + gm_ar_ramp() + 0x3c)
    {
        t++;
        gm_ar_t = t;
        s += gm_ar_g();
    }
    gm_ar_t = t;
}

void gm_ar_stop(int restore)
{
    if (!gm_ar_on)
    {
        return;
    }
    gm_ar_on = 0;
    gm_ar_out = 0;
    if (global4 == 0xe)
    {
        gm_cr_stop(); // v18: Crash Run ends with the air run (not a frame later)
    }
    if (StatusModule(0x1) == 0x2 && gm_ar_e3)
    {
        // v12: the air run's X (energy 3's, as set this frame) handed to energy 2, the air control (as the game's own
        // Run -> Fall does: FALL's set-up puts the summed X there), energy 3's X 0: from here the air's own friction /
        // cap / stick act on it (not after a special that moves him itself: family 2 / 3)
        KineticModule(0x11, 0x2, KineticModuleF(0xa, 0x3), KineticModuleF(0xb, 0x2));
        KineticModule(0x11, 0x3, 0, KineticModuleF(0xb, 0x3));
    }
    gm_ar_e3 = 0;
    KineticModule(0xb, 0x2); // v11: the air control back on (gm_ar_apply turns it off in the air run)
    gm_ar_e0_back();
    if (global64 == 0) // the roll-off's own lift stays its own (and the momentum carried out of the air run, v11)
    {
        WorkModule(0x2711, 0x20000044);
    }
    if (restore && StatusModule(0x1) == 0x2)
    {
        KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
        KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    }
}

// v12: energy 0 (the motion's movement) back on once the air run has ended and the Run motion is no longer playing (the
// let-go / fast fall's Fall motion doesn't move him; with the Run motion on it would move him its 2.92 a frame). A status
// change drops the mark (gm_ar_shift): the new status's kinetic set-up decides
void gm_ar_e0_back()
{
    if (gm_ar_e0 && !gm_ar_on && MotionModule(0x7) != 0x12)
    {
        KineticModule(0x11, 0, 0, 0);
        KineticModule(0xb, 0);
        gm_ar_e0 = 0;
    }
}

// Dash / Run left the ground (any floor): the air run when the stick holds forward
void gm_ar_leave()
{
    gm_ar_on = 0;
    gm_ar_jump = 0;
    gm_ar_dir = PostureModuleF(0);
    gm_ar_ak = 0; // v13
    if (gm_ar_fwd())
    {
        gm_ar_on = 0x1;
        gm_ar_t = 0;
        gm_ar_out = 0; // the speed: the build-up's, whole (v7: no ground cap for him; the game's air cap 100 applies)
    }
}

// the status shift (func_6), before the new status's pre: a status outside the air run ends it (own gravity back)
void gm_ar_shift()
{
    gm_cr_shift(); // v18: Crash Run off unless the new status can keep it
    gm_nr_shift(); // v19: the nair repeats end on anything but a nair or the Fall out of one
    gm_ar_e0 = 0; // v12: the new status's kinetic set-up turns energy 0 on or off itself
    if (gm_ar_on && gm_ar_family(global4) == 0)
    {
        if (StatusModule(0x1) == 0x2 && (global4 == 0xb || global4 == 0x34))
        {
            gm_ar_carry(); // v11: the jump / an aerial out of the air run keeps its speed (the roll-off's momentum)
            return;
        }
        gm_ar_stop(0x1);
    }
}

// per frame (func_82)
void gm_ar_update()
{
    int s;
    gm_ar_e0_back(); // v12
    if (!gm_ar_on)
    {
        return;
    }
    s = global4;
    if (gm_ar_family(s) == 0)
    {
        gm_ar_stop(0x1);
        return;
    }
    gm_ar_press(); // v13: the stick of an attack press, for the moves' cancel windows
    if (StatusModule(0x1) == 0x2)
    {
        if (StopModule(0x1) == 0)
        {
            gm_ar_t++;
        }
        gm_ar_apply();
        if (StopModule(0x1) == 0 && s == 0xe)
        {
            // the air run keeps speeding up (v6), not during moves; v11: after this frame's speed is set (as
            // gm_dash_step: set, then add), so it goes on from the ground's next value, a frame at a time
            gm_dash_v += gm_dash_accel();
        }
        return;
    }
    if (s == 0xe || s == 0xa || s == 0x3 || s == 0x4 || s >= 0x27 && s <= 0x33)
    {
        return; // their loops land them (gm_ar_fall_update / gm_ar_move_update)
    }
    gm_ar_stop(0); // a special / the air dodge landed: the game's own landing
}

// Fall's main: resume the air run (Run motion, X cap off) when the stick holds forward, else plain Fall
void gm_ar_fall_main(float run_frame)
{
    if (!gm_ar_air())
    {
        return;
    }
    if (global5 != 0x3 && global5 != 0x4 && !gm_ar_fwd())
    {
        gm_ar_stop(0x1);
        return;
    }
    if (global5 != 0x4)
    {
        run_frame = 0;
    }
    if (global5 == 0x22)
    {
        gm_ar_remap();
    }
    if (PostureModuleF(0) * gm_ar_dir < 0) // a reverse tilt turned him: run the way he moves
    {
        PostureModule(0x2710);
    }
    func_22(0x12, run_frame, 1.0f);
    WorkModule(0x2711, 0x2100000e);
    WorkModule(0x2710, 0x20000044);
    gm_ar_out = 0;
    gm_ar_apply();
}

int gm_ar_go(int s)
{
    func_16(s, 0x1);
    return 0x1;
}

// v13: the stick on the frame attack was pressed (the press is buffered: global38 / the commands keep it 10 frames, so a
// press made during a move's lag is read at its cancel window, when the stick may be elsewhere: the C-stick's tilt
// replaces the stick on its press frame only). Recorded every frame of the air run (gm_ar_update) and here
void gm_ar_press()
{
    if (ControlModule(0x2710, 0))
    {
        gm_ar_ak = 0x1;
        gm_ar_ax = global48;
        gm_ar_ay = global32;
    }
}

// the air run's inputs (Fall, and the moves' cancel windows): see fighters/gigamac/README.md "Air run" for the table
int gm_ar_actions()
{
    float x;
    float y;
    if (global24 & 0x1000 && func_72(global28))
    {
        return gm_ar_go(0x152); // neutral special (ground Straight Lunge)
    }
    if (global24 & 0x2000 && func_72(global25))
    {
        return gm_ar_go(0x153); // side special (ground Jolting Haymaker)
    }
    if (global24 & 0x8000 && func_72(global27))
    {
        return gm_ar_go(0x155); // down special (ground Slip Counter)
    }
    if (global24 & 0x4000 && func_72(global26) && !gm_uh_blocked(0x154)) // v27: once per airtime
    {
        gm_ar_stop(0x1);
        return gm_ar_go(0x154); // up special: his own recovery, the air run ends
    }
    if (global24 & 0x400000)
    {
        return gm_ar_go(0x22); // his normal air dodge (no limit, as in Smash 4)
    }
    if (global24 & 0x20)
    {
        return gm_ar_go(0x31); // up smash
    }
    if (global24 & 0x40)
    {
        return gm_ar_go(0x2e); // down smash
    }
    if (global24 & 0x10)
    {
        return gm_ar_go(0x2b); // forward smash
    }
    if (global38 & 0x1)
    {
        // v13: the stick of the press (gm_ar_press), not of this frame
        gm_ar_press();
        x = global48;
        y = global32;
        if (gm_ar_ak)
        {
            x = gm_ar_ax;
            y = gm_ar_ay;
        }
        if (y <= -run_tilt_y() && global47 < run_smash_flick())
        {
            return gm_ar_go(0x2e); // down smash by a down flick, as out of Run
        }
        if (y >= run_tilt_y())
        {
            return gm_ar_go(0x29); // up tilt
        }
        if (y <= -run_tilt_y())
        {
            return gm_ar_go(0x2a); // down tilt
        }
        x = x * gm_ar_dir;
        if (x >= gm_ar_dash_x())
        {
            return gm_ar_go(0x27); // dash attack: the stick full forward (as running), as out of Run
        }
        if (x >= gm_ar_tilt_x())
        {
            // v13: forward tilt: the stick forward in the tilt range (the game's 0.25 - 0.83), or the C-stick's tilt
            // setting forward (its press: the stick at 0.28 its way). v5 - v12: 0.3 - 0.7, so the C-stick's tilt gave an
            // aerial and a stick between 0.7 and 0.83 dash attack
            return gm_ar_go(0x28);
        }
        if (global24 & 0x4)
        {
            return gm_ar_go(0x29); // v13: up tilt by the game's own tilt command (the C-stick's tilt setting up: 0.28)
        }
        if (global24 & 0x8)
        {
            return gm_ar_go(0x2a); // v13: down tilt by the game's own tilt command (the C-stick's tilt setting down)
        }
        gm_ar_carry(); // v11: the air run's speed carried (the roll-off's momentum)
        return gm_ar_go(0x34); // stick neutral / back: his aerial, the air run ends
    }
    if (global24 & 0x4)
    {
        return gm_ar_go(0x29); // C-stick, tilt setting
    }
    if (global24 & 0x8)
    {
        return gm_ar_go(0x2a);
    }
    if (global24 & 0x2)
    {
        return gm_ar_go(0x28);
    }
    if (global24 & 0x200000 || global24 & 0x100000 && ControlModule(0x271c))
    {
        gm_ar_jump = 0x1;
        return gm_ar_go(0xa); // his ground jump (JumpSquat); the Jump ends the air run, so once per air run
    }
    return 0;
}

// Fall's loop, first
int gm_ar_fall_update()
{
    if (!gm_ar_on)
    {
        return 0;
    }
    if (global18 != 0x2) // landed
    {
        if (gm_ar_fwd())
        {
            gm_ar_stop(0);
            gm_dash_keep = 0x1; // Run's init keeps the speed and the build-up goes on (v6)
            func_16(0x4, 0); // Run
            return 0x1;
        }
        gm_ar_stop(0);
        return 0; // Fall's own landing
    }
    if (WorkModule(0x10, 0x21000001)) // fast fall: plain Fall
    {
        gm_ar_stop(0x1);
        func_22(0x24, 0, 1.0f);
        return 0;
    }
    if (gm_ar_actions())
    {
        return 0x1;
    }
    if (gm_ar_fwd())
    {
        gm_ar_out = 0;
    }
    else
    {
        gm_ar_out++;
        if (gm_ar_out >= gm_ar_letgo_grace()) // v13: 8 frames (v5 - v12: > 3)
        {
            gm_ar_stop(0x1); // let go / pulled back: Fall with the speeds he has
            func_22(0x24, 0, 1.0f);
        }
    }
    return 0;
}

// a ground move out of the air run, first in its loop: landing (on the ground from here: the move's own kinetic
// type / ground correction), the air run's inputs in its cancel window, its end (ends != 0) into Fall
int gm_ar_move_update(int ends)
{
    if (!gm_ar_on)
    {
        return 0;
    }
    if (global18 != 0x2)
    {
        gm_ar_stop(0);
        gm_ar_jump = 0;
        if (global4 == 0x31)
        {
            KineticModule(0, 0x6);
        }
        else
        {
            KineticModule(0, 0xf);
        }
        if (global4 == 0x2a)
        {
            GroundModule(0x2710, 0x9);
        }
        else
        {
            GroundModule(0x2710, 0x2);
        }
        return 0;
    }
    gm_ar_apply();
    if (CancelModule(0x2713) == 0x1 && gm_ar_actions())
    {
        return 0x1;
    }
    if (ends && MotionModule(0x2712) == 0x1)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return 0;
}

// the ground moves' pre in the air run: air, FALL kinetics (gravity + air control, as an aerial), air correction
int gm_ar_pre(int a5, int a6, int a7, int a8, int a9)
{
    if (gm_ar_air())
    {
        StatusModule(0x5, 0x2, 0x13, 0x5, 0, a5, a6, a7, a8, a9);
        return 0x1;
    }
    return 0;
}

// the specials' air motions -> their ground ones while in the air run (func_107, global21: every func_22 / 23 / 24)
int gm_ar_motion(int m)
{
    if (!gm_ar_air())
    {
        return m;
    }
    if (m == 0x241) { return 0x22d; } // N special charge
    if (m == 0x245) { return 0x231; } // full-charge lunge
    if (m == 0x249) { return 0x235; } // N special end
    if (m == 0x24d) { return 0x239; } // uncharged punch
    if (m == 0x255) { return 0x251; } // KO punch
    if (m == 0x265) { return 0x25d; } // Jolting Haymaker
    if (m == 0x28d) { return 0x285; } // Slip Counter
    if (m == 0x291) { return 0x289; } // Slip Counter's hit
    return m;
}

// ===================================================================
// Dash build-up (Giga Mac v6, fighters/gigamac/README.md "Dash build-up"): every dash (the first one, a
// dash-dance re-dash, one out of the walk) starts at gm_dash_start() a frame and speeds up by gm_dash_accel()
// a frame through Dash and into Run, with no cap of his own (run_speed_max is no longer his top speed). The
// speed is kinetic energy 3's (kinetic type 0x6 in Dash and Run, the roll's: no stick acceleration), set every
// frame with the energy's limit lifted; energy 2 (the game's dash speed) is held at 0. Run's animation rate
// follows the speed the game's way (func_749: the speed / the Run motion's translation a frame, at most
// 0x2000019 = 5x). Only Dash -> Run and an air-run landing into Run carry the speed; anything else (a turn, a
// dash-dance turn, RunBrake, an attack / jump / shield) ends the build-up, so the next Dash / Run starts slow.
// The air run takes the speed he had when he left the ground and keeps speeding up by gm_dash_accel() a frame
// in Fall (not during the moves out of it, which keep the speed they start with).
// ===================================================================
float gm_dash_v;     // the build-up's speed a frame, along his facing (the air run: along gm_ar_dir)
int   gm_dash_keep;  // Run's init keeps gm_dash_v (an air-run landing into Run)

float gm_dash_start() { return 0.18f; } // a dash's first speed (his walk is 0.6633 on average since v8)
float gm_dash_accel() { return 0.01f; } // added a frame, Dash and Run (and the air run's Fall); v11: 0.03 -> 0.01

// energy 3's X = the speed along his facing (its Y kept) with no limit, energy 2's X 0, Run's speed ratio
// (0x1000007, the animation rate's and the game's own reads of it)
void gm_dash_set()
{
    float lr;
    lr = PostureModuleF(0);
    KineticModule(0x15, 0x3, -1.0f, -1.0f);
    KineticModule(0x11, 0x3, gm_dash_v * lr, KineticModuleF(0xb, 0x3));
    KineticModule(0x11, 0x2, 0, KineticModuleF(0xb, 0x2));
    WorkModule(0, gm_dash_v / WorkModuleF(0, 0x300000b), 0x1000007);
}

void gm_dash_kinetic()
{
    if (KineticModule(0x18) != 0x6)
    {
        KineticModule(0, 0x6);
    }
}

// Dash's main: a new dash starts slow
void gm_dash_begin()
{
    gm_dash_keep = 0;
    gm_dash_v = gm_dash_start();
    gm_dash_kinetic();
    gm_dash_set();
}

// Dash's / Run's exec: this frame's speed, then the build-up
void gm_dash_step()
{
    gm_dash_set();
    gm_dash_v += gm_dash_accel();
}

// Run's init: out of Dash or an air-run landing the speed goes on; out of anything else (TurnRun, RunBrake...)
// it starts slow
void gm_run_begin()
{
    if (global5 != 0x3 && gm_dash_keep == 0)
    {
        gm_dash_v = gm_dash_start();
    }
    gm_dash_keep = 0;
    gm_dash_kinetic();
    gm_dash_set();
}

// leaving Dash (func_745): the game scales (dash exit multiplier) or zeroes energy 2, the dash speed; the
// build-up's speed is energy 3's, so the same is done to it
void gm_dash_exit(float mul)
{
    KineticModule(0x11, 0x3, KineticModuleF(0xa, 0x3) * mul, KineticModuleF(0xb, 0x3));
}

// ===================================================================
// GigaMac v8: the step explosion and the walking armor (fighters/gigamac/README.md "GigaMac v8").
// A charge (gm_bomb_t, frames, 0 - gm_bomb_max()) builds while he is on the ground doing anything but walking;
// leaving the ground (any air status, JumpSquat / Jump), tumble and its landings (gm_bomb_resets) set it to 0; Walk
// neither builds nor drops it. Each walk step's lead-foot plant sets off an explosion centred on him, sized and
// powered by the charge (linear from the minimum at 0 to the full one at 20 s), then the charge goes to 0.
// The hitboxes are made in Walk, a status whose attack log (StatusModule(0x2713)'s 6th value) is 0: the game sets
// the attack power to exactly 1.0 for it (0x02E861F0) and never looks at the stale queue (0x02E87074 runs only
// for logged attacks), so the explosion is never staled, gets no freshness bonus and isn't added to the queue.
// ===================================================================
int gm_bomb_t;        // the charge: frames on the ground without walking (0 - gm_bomb_max())
int gm_bomb_live;     // the explosion's hitboxes: Walk frames they have left (0: none out)
float gm_bomb_prev;   // Walk's motion frame at its last exec (-1: a new walk)
int gm_bomb_armor;    // 1 once this walk's first stride has moved him: the 18 % armor is on until he leaves Walk
int gm_bomb_cue_s;    // the status the full-charge glow was last requested in (-1: off)
int gm_bomb_ss;       // v15: 1 from his side special's start to its end (v16: the Fall after it included): kept in the air

int gm_bomb_max() { return 1200; }          // 20 s: the full explosion
int gm_bomb_cue() { return 1; }             // 1: the full-charge glow (the smash-charge flicker, 0x19); 0: none
float gm_bomb_plant() { return 44.0f; }     // the lead foot's landing, frames into a step (tools/gigamac_walk.py)
float gm_bomb_armor_dmg() { return 17.99f; } // damage-based armor (mode 3): a hit of this or less: no flinch (< 18 %)
float gm_bomb_scale() { return 1.09f; }     // his fighter_param scale: the game multiplies hitbox sizes by it
float gm_bomb_r0() { return 4.5f; }         // the main hitbox's radius (game units) at no charge: Kirby is ~10 tall
float gm_bomb_r1() { return 47.0f; }        // at the full charge: 3 x his height (28.75 x 1.09 = 31.3) / 2
// v15 (the user: "slightly larger to match the visual better"): the hitboxes' radii x this. r0 - r1 above stay the
// effect's base (its size r x 1.35 / 8 and its centre unchanged): Nintendo's own explosion containers (barrel, crate,
// carrier box: common 0x1000017 at size 1.0 with a 9.6 hitbox) pair 9.6 units of hitbox with a unit of this effect,
// v8 had taken the Bob-omb's 8 (size 2, radius 16); so the sourspot's edge (the outer damaging one) now reaches 9.6 x
// the effect's size (README "GigaMac v15")
float gm_bomb_fit() { return 1.2f; }
float gm_bomb_dmg0() { return 6.0f; }       // the main hitbox's damage at no charge
float gm_bomb_dmg1() { return 54.0f; }      // at the full charge (the hitbox's own value: before the 1v1 multiplier)
float gm_bomb_sour() { return 1.35f; }      // the sourspot ring's radius / the main's
float gm_bomb_wind() { return 1.5f; }       // the windbox's radius / the main's
float gm_bomb_sour_dmg() { return 0.6f; }   // the sourspot's damage / the main's

// v11 (fighters/gigamac/README.md "GigaMac v11"): every shield an explosion hits (below a shield break) gets the same
// shield stun, gm_bomb_stun() frames, and the same slide, gm_bomb_push_d() along his facing, whatever the charge, the
// distance, the tilt and whether he walks on. Both are written in the shield's hitlag (it doesn't count or move then):
// its stun left (the position variables' q 7, 1000 + n: work int 0x11000009, which GuardDamage's init func_460 writes
// once and its exec func_415 only counts down) and its guard pushback energy made again (q 7 under 1000: energy 4, type
// 0xB, as func_460 makes it) with the one speed that slides it gm_bomb_push_d() under its own ground_brake (fighter_param
// 7 x common 0x2000121, 1.0: the game's own braking, so the slide eases out as any shield push does). Nothing is steered
// afterwards: no per-frame stun, no release. A shield's own cliff stop ends the slide early at an edge (the speed stays
// under its 2.0, v10); the stun stays the same.
int gm_bomb_mask;     // the slots (bit s = slot s) whose shield the last explosion hit, while they are in its hitlag
int gm_bomb_mwin;     // his frames (out of hitstop) left to find them after an explosion
float gm_bomb_lr;     // his facing at the explosion
float gm_bomb_ey;     // his Y at the explosion
float gm_bomb_cx;     // the explosion's centre X (the front of his lead foot)
float gm_bomb_reach;  // how far from the explosion's centre a hit shield's owner can be (the windbox's radius + a shield)
float gm_bomb_wz;     // the explosion's centre ahead of TransN (game units): the lead foot's front at its plant
int gm_bomb_tst;      // v18: the stun the shields found get (gm_bomb_stun(); the neutral special's line: gm_ns_stun())
float gm_bomb_tpd;    // v18: the slide they get (gm_bomb_push_d(); the line: gm_ns_push_d())

int gm_bomb_stun() { return 39; }       // every shield it hits: this many frames of shield stun after its hitlag
                                        // (v24: 44 -> 39 with the walk's delays 5 frames shorter: he still arrives
                                        // 4 frames after a typical shield can act, README "GigaMac v15" / "v24")
float gm_bomb_push_d() { return 22.0f; }    // and slid this far the way he faces
float gm_bomb_brake_x() { return 0.045f; }  // a fighter kind the table below doesn't know: this ground_brake
// the lead foot's front ahead of TransN at its plant (tools/gigamac_walk.py's animation, the VBN, x 1.09): the left
// toe (LToeN) at step 1's plant (motion frame 44), the right (RToeN) at step 2's (114)
float gm_bomb_foot1() { return 6.175f; }
float gm_bomb_foot2() { return 6.42f; }

// a fighter kind's ground_brake (fighter_param 7) in the installed fighter_param.bin (GigaMac v8's): the shield push's
// braking (energy 4, type 0xB: ground_brake x common 0x2000121, 1.0). Kinds not listed: gm_bomb_brake_x()
float gm_bomb_brake(int k)
{
    if (k == 0x1)
    {
        return 0.064f; // miiswordsman
    }
    if (k == 0x4)
    {
        return 0.0529f; // donkey
    }
    if (k == 0x5)
    {
        return 0.064f; // link
    }
    if (k == 0x6)
    {
        return 0.0585f; // samus
    }
    if (k == 0x7)
    {
        return 0.0426f; // yoshi
    }
    if (k == 0x8)
    {
        return 0.0493f; // kirby
    }
    if (k == 0x9)
    {
        return 0.06f; // fox
    }
    if (k == 0xa)
    {
        return 0.11f; // pikachu (this install: 0.11)
    }
    if (k == 0xb)
    {
        return 0.01f; // luigi (this install: 0.01)
    }
    if (k == 0xc)
    {
        return 0.05f; // captain
    }
    if (k == 0xd)
    {
        return 0.0546f; // ness
    }
    if (k == 0xe)
    {
        return 0.068f; // peach
    }
    if (k == 0xf)
    {
        return 0.0577f; // koopa
    }
    if (k == 0x10)
    {
        return 0.054f; // zelda
    }
    if (k == 0x11)
    {
        return 0.06f; // sheik
    }
    if (k == 0x12)
    {
        return 0.055f; // marth
    }
    if (k == 0x13)
    {
        return 0.06f; // gamewatch
    }
    if (k == 0x14)
    {
        return 0.068f; // ganon
    }
    if (k == 0x15)
    {
        return 0.065f; // falco
    }
    if (k == 0x16)
    {
        return 0.07f; // wario
    }
    if (k == 0x17)
    {
        return 0.055f; // metaknight
    }
    if (k == 0x18)
    {
        return 0.0505f; // pit
    }
    if (k == 0x19)
    {
        return 0.07f; // szerosuit
    }
    if (k == 0x1a)
    {
        return 0.06f; // pikmin
    }
    if (k == 0x1b)
    {
        return 0.0484f; // diddy
    }
    if (k == 0x1c)
    {
        return 0.0484f; // dedede
    }
    if (k == 0x1d)
    {
        return 0.044f; // ike
    }
    if (k == 0x1e)
    {
        return 0.0736f; // lucario
    }
    if (k == 0x1f)
    {
        return 0.06f; // robot
    }
    if (k == 0x20)
    {
        return 0.0547f; // toonlink
    }
    if (k == 0x21)
    {
        return 0.04f; // lizardon
    }
    if (k == 0x22)
    {
        return 0.06f; // sonic
    }
    if (k == 0x23)
    {
        return 0.0718f; // purin
    }
    if (k == 0x25)
    {
        return 0.055f; // lucina
    }
    if (k == 0x26)
    {
        return 0.0505f; // pitb
    }
    if (k == 0x27)
    {
        return 0.068f; // rosetta
    }
    if (k == 0x28)
    {
        return 0.06f; // wiifit
    }
    if (k == 0x29)
    {
        return 0.07f; // littlemac
    }
    if (k == 0x2a)
    {
        return 0.06f; // murabito
    }
    if (k == 0x2b)
    {
        return 0.068f; // palutena
    }
    if (k == 0x2c)
    {
        return 0.055f; // reflet
    }
    if (k == 0x2f)
    {
        return 0.044f; // shulk
    }
    if (k == 0x32)
    {
        return 0.06f; // rockman
    }
    if (k == 0x33)
    {
        return 0.04f; // mewtwo
    }
    if (k == 0x34)
    {
        return 0.06f; // ryu
    }
    if (k == 0x36)
    {
        return 0.06f; // roy
    }
    if (k == 0x37)
    {
        return 0.055f; // cloud
    }
    if (k == 0x38)
    {
        return 0.21f; // bayonetta (this install: 0.21)
    }
    if (k == 0x39)
    {
        return 0.065f; // kamui
    }
    if (k == 0x3a)
    {
        return 0.067f; // koopag
    }
    if (k == 0x3b)
    {
        return 0.06f; // warioman
    }
    if (k == 0x3c)
    {
        return 0.07f; // littlemacg
    }
    if (k == 0x3d)
    {
        return 0.0736f; // lucariom
    }
    if (k == 0x3f)
    {
        return 0.064f; // miienemys
    }
    if (k == 0x42)
    {
        return 0.054f; // edge
    }
    if (k == 0x43)
    {
        return 0.0513f; // gaogaen
    }
    if (k == 0x44)
    {
        return 0.043f; // pickel
    }
    if (k == 0x45)
    {
        return 0.05f; // brave
    }
    if (k == 0x46)
    {
        return 0.0396f; // pzenigame
    }
    if (k == 0x47)
    {
        return 0.05625f; // master
    }
    if (k == 0x49)
    {
        return 0.07f; // gigamac
    }
    return gm_bomb_brake_x();
}

// v10 (fighters/gigamac/README.md "GigaMac v10"): no shield is pushed off an edge by an explosion. A grounded fighter in
// a guard status (0x1B - 0x1E: their pre scripts, GuardDamage's func_391 too, use ground correction 2, the cliff stop)
// stops at the end of the floor it stands on unless its energy 4 (the damage / guard pushback energy) is faster than
// common 0x200030F (2.0): the fighter GroundModule's vt +0x5E4 (0x02E780F0) switches the cliff stop off then (0.9,
// common 0x2000125, in other statuses), the correction update 0x02C3443C (case 2, from the ground pre-step at
// 0x02C35CF4) asks it every frame, and the step's edge stop 0x02D622E4 (from 0x02D62B9C) runs only while it's on
// (the collision's +0x248 bit 0x40). Off the floor, the guard loops (GuardDamage func_414) go to MissFoot 0x7D (the edge
// slip). So every push these explosions give a shield stays under that speed: v9's slide at gm_bomb_vmax() (was up to 3,
// as Sephiroth's forward smash push, which is why both slid off), the windbox at gm_bomb_wind_safe() while a shield is
// in its reach; the game's own pushback is at most 1.3 (func_460, common 0x20000D1) and never turns it off.
int gm_bomb_wk;       // the windbox's set knockback as made (capped to gm_bomb_wind_safe() while a shield is in reach)
float gm_bomb_wr;     // the windbox's radius as made
float gm_bomb_wy;     // its centre's height above his feet

// the speed under which a shield's cliff stop holds: the game's own (common 0x200030F, 2.0)
float gm_bomb_vguard()
{
    float v;
    v = WorkModuleF(0, 0x200030f);
    if (v <= 0)
    {
        v = 2.0f;
    }
    return v;
}

float gm_bomb_vmax() { return gm_bomb_vguard() * 0.9f; } // v9's slide speed at most (1.8; v9: 3)
// the windbox's set knockback while a shield is in its reach: its push (KB x 0.03, battle_object 21) stays under
// gm_bomb_vmax() on the lightest fighter (weight 60) at full rage (x 1.15): ((37 / 2 + 1) x 1.4 x 200 / 160 + 18) x 1.15
// = 59.9 -> 1.80 (KBG 100, BKB 0); the design's 30 -> 100 above it (weight 100, no rage: 0.90 - 2.68)
int gm_bomb_wind_safe() { return 37; }

// v11: the speed that slides a shield gm_bomb_push_d() under brake b (a frame moves, then brakes: d = v^2 / 2b + v / 2
// to b / 8): (-b + sqrt(b^2 + 8 b d)) / 2, at most gm_bomb_vmax() (1.8: under the guard cliff stop's 2.0)
float gm_bomb_v0(float b)
{
    float v;
    float d;
    if (b <= 0)
    {
        b = gm_bomb_brake_x();
    }
    d = gm_bomb_tpd; // v18: the slide of the hit being tracked (an explosion's, the neutral special's line)
    if (d <= 0)
    {
        d = gm_bomb_push_d();
    }
    v = (MathF(0, b * b + 8.0f * b * d) - b) * 0.5f;
    if (v > gm_bomb_vmax())
    {
        v = gm_bomb_vmax();
    }
    return v;
}

float gm_bomb_k()
{
    return (float)gm_bomb_t / (float)gm_bomb_max();
}

float gm_bomb_mix(float a, float b)
{
    return a + (b - a) * gm_bomb_k();
}

int gm_bomb_int(float v)
{
    return (int)(v + 0.5f);
}

// statuses that drop the charge on the ground too (the air ones drop it by the situation)
int gm_bomb_resets(int s)
{
    if (s == 0xa || s == 0xb)
    {
        return 0x1; // JumpSquat, Jump
    }
    if (s >= 0x47 && s <= 0x5b)
    {
        return 0x1; // tumble: DamageFly 0x47 ... DownDamage 0x57, 0x58; shield-break launch 0x59 / 0x5a, its landing 0x5b
    }
    if (s >= 0x64 && s <= 0x68)
    {
        return 0x1; // techs (in place, roll, wall, wall jump, ceiling)
    }
    return 0;
}

// ---- v25: the charge's look (the user: "a growing effect like steam ... and a slight gradual tint change as his
// explosion charges more. There should be no effect or tint until after a few seconds"; then "Make the charge effects
// begin after 6s"). Read from gm_bomb_t alone (both follow the charge both ways: a reset drops them at once):
// - nothing until gm_bomb_t passes gm_bomb_fx_t0() (360 frames: 6 s of charge); from there p = the charge's share of
//   the rest of the way to gm_bomb_max() (0 -> 1 at 1200: 20 s);
// - steam: the common bank's PtcCommonSteam (0x10000CD: one emitter, 13 frames of emission, puffs rising ~13 units
//   over their 34-frame life; the looping Steam1 - 3, 0x10000F3 - F5, would need their handles kept), one puff every
//   gm_bomb_fx_gap() frames (24 -> 8) at size gm_bomb_fx_size() (0.35 -> 1.0, x his model's 1.09 by the bone),
//   off his back / shoulders / head in turn (on his position, bone 0: gm_bomb_fx_x / y / z), white with a faint
//   warmth; ends by kind: emission stopped (0, 0: the puffs out play out) when the charge drops under the
//   start (an explosion, a jump), killed (1, 1) on gm_bomb_clear (a KO, the respawn, a ledge grab). At most ~5
//   puffs (65 particles) alive at the full rate;
// - tint: Greninja's overlay op (ColorBlendModule 0x2711 r, g, b, a: the clones' burnout, re-set every frame), warm
//   red (255, 70, 40) at alpha 0 -> gm_bomb_fx_alpha() (72 of 255: 28 %); its priority left at the game's (no 0x271A:
//   a hit / charge flash in the game's own slot shows over it); off with (0, 0, 0, 0) + 0x2713, once
int gm_bomb_fx;       // v25: -1 off; else frames to the next steam puff (the tint is on)
int gm_bomb_fx_t0() { return 360; }         // 6 s of charge: the look starts after this
float gm_bomb_fx_alpha() { return 72.0f; }  // the tint's alpha at the full charge (of 255)
int gm_bomb_fx_id() { return 0x10000cd; }   // common PtcCommonSteam

float gm_bomb_fx_p()
{
    float p;
    p = (float)(gm_bomb_t - gm_bomb_fx_t0()) / (float)(gm_bomb_max() - gm_bomb_fx_t0());
    if (p < 0)
    {
        p = 0.0f;
    }
    if (p > 1.0f)
    {
        p = 1.0f;
    }
    return p;
}

int gm_bomb_fx_gap() { return 24 - (int)(16.0f * gm_bomb_fx_p()); }
float gm_bomb_fx_size() { return 0.35f + 0.65f * gm_bomb_fx_p(); }

// v25: where puff n of 4 starts, on his position (bone 0: upright, turned only by his facing, so the steam rises
// straight up; a body bone's frame tipped it sideways): his back, left / right shoulder, the top of his head in Wait
// (offsets in his model's units, x 1.09 by the game: x across him, y up, z forward)
float gm_bomb_fx_x(int n)
{
    if (n == 0x1)
    {
        return 3.5f;
    }
    if (n == 0x2)
    {
        return -3.5f;
    }
    return 0.0f;
}

float gm_bomb_fx_y(int n)
{
    if (n == 0)
    {
        return 16.0f;
    }
    if (n == 0x3)
    {
        return 21.0f;
    }
    return 18.0f;
}

float gm_bomb_fx_z(int n)
{
    if (n == 0)
    {
        return -3.0f;
    }
    return -1.0f;
}

// the look off: the tint once, the steam by kind (kill 1: the puffs gone at once; 0: their emission stopped)
void gm_bomb_fx_off(int kill)
{
    if (gm_bomb_fx != -1)
    {
        ColorBlendModule(0x2711, 0, 0, 0, 0);
        ColorBlendModule(0x2713);
        EffectModule(0x2723, gm_bomb_fx_id(), kill, kill);
        gm_bomb_fx = -1;
    }
}

void gm_bomb_fx_update()
{
    int n;
    if (gm_bomb_t <= gm_bomb_fx_t0())
    {
        gm_bomb_fx_off(0);
        return;
    }
    ColorBlendModule(0x2711, 255.0f, 70.0f, 40.0f, gm_bomb_fx_alpha() * gm_bomb_fx_p());
    if (gm_bomb_fx <= 0)
    {
        n = (gm_bomb_t / 7) % 4;
        EffectModule(0x272c, gm_bomb_fx_id(), 0, gm_bomb_fx_x(n), gm_bomb_fx_y(n), gm_bomb_fx_z(n), 0.0f, 0.0f, 0.0f,
                     gm_bomb_fx_size(),
                     0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, 255.0f, 248.0f, 240.0f);
        gm_bomb_fx = gm_bomb_fx_gap();
    }
    gm_bomb_fx -= 1;
}

// v15: the charge emptied with its full-charge glow (a KO, the respawn platform, a ledge grab)
void gm_bomb_clear()
{
    gm_bomb_t = 0;
    gm_bomb_ss = 0;
    gm_bomb_fx_off(0x1); // v25: the charge's look gone with it
    if (gm_bomb_cue_s != -1)
    {
        EffectModule(0x20, 0x19);
        gm_bomb_cue_s = -1;
    }
}

// v15: statuses that empty the charge whatever the situation: the ledge catch (CliffCatchMove 0x72, CliffCatch 0x73:
// from the side special or any air status), Dead 0xB1 (every KO: blast zones, star / screen, stamina, sudden death),
// Rebirth 0xB2 (the respawn platform: it reads as ground there, so the charge built on it), the wait for it 0x14C,
// Entry 0x14F
int gm_bomb_empties(int s)
{
    if (s == 0x72 || s == 0x73 || s == 0xb1 || s == 0xb2 || s == 0x14c || s == 0x14f)
    {
        return 0x1;
    }
    return 0;
}

// v15: his side special's statuses (SpecialS 0x153, the leap 0x15E, the punch 0x160, the command throw 0x15F, its
// landing 0x161): the charge is kept through them in the air
int gm_bomb_ss_status(int s)
{
    if (s == 0x153 || s == 0x15e || s == 0x15f || s == 0x160 || s == 0x161)
    {
        return 0x1;
    }
    return 0;
}

// every frame (func_82): the charge, the full-charge glow
void gm_bomb_update()
{
    int s;
    int sit;
    s = global4;
    sit = StatusModule(0x1);
    // v15: kept through the side special (and the FallSpecial it ends in) in the air: not built there, not dropped;
    // v16: it ends in Fall (0xE): kept through that Fall to the landing (any other air status after it: reset)
    if (gm_bomb_ss_status(s))
    {
        gm_bomb_ss = 0x1;
    }
    else if (s != 0x10 && s != 0xe)
    {
        gm_bomb_ss = 0;
    }
    if (gm_bomb_empties(s))
    {
        gm_bomb_clear();
    }
    else if ((sit != 0 && gm_bomb_ss == 0) || gm_bomb_resets(s))
    {
        gm_bomb_t = 0;
    }
    else if (sit == 0 && s != 0x1 && gm_bomb_t < gm_bomb_max())
    {
        gm_bomb_t += 1;
    }
    if (gm_bomb_cue() && gm_bomb_t >= gm_bomb_max())
    {
        if (gm_bomb_cue_s != s)
        {
            EffectModule(0x1f, 0x19, 0); // again in each status (a status change can end it)
            gm_bomb_cue_s = s;
        }
    }
    else if (gm_bomb_cue_s != -1)
    {
        EffectModule(0x20, 0x19);
        gm_bomb_cue_s = -1;
    }
    gm_bomb_fx_update(); // v25: the steam and the tint (from 6 s of charge)
    gm_bomb_track(); // v11: the shields the last explosion hit (their stun and slide, in their hitlag)
}

// one explosion hitbox: bone 0 (TransN), centred y above his feet and gm_bomb_wz ahead (Z, forward; v11: the lead
// foot's front; v8 - v10: 0, his centre), a sphere of radius r (game units); launched (and a
// shield pushed) the way he faces, whichever side of him the opponent is on (facing restriction 3, v9; v8 had 5: away
// from the centre). The game's side function 0x02C22684 (DamageModule vt +0x54, also called by the shield hit
// 0x02E35AC4) switches on attack data +0x4F: 3 returns -(the attacker AttackModule's facing, +0xB0); the launch's x
// is -that (0x02C257A0) and the shield pushback's -(work float 0x100000C = that) (func_460)
void gm_bomb_box(int id, float dmg, int ang, int kbg, int fkb, int bkb, float r, float y, int sd, int lvl)
{
    float sc;
    sc = gm_bomb_scale();
    if (dmg <= 0)
    {
        // the windbox: no damage, set knockback, flinchless, no hitlag / hit graphic, through shields
        AttackModule(0x272c, id, 0, 0, 0.0f, ang, kbg, fkb, bkb, r / sc, 0.0f, y / sc, gm_bomb_wz / sc, 0, 0.0f, 1.0f,
                     0.0f, 0, 0, 0, 0, 0, 0x3, 0, 0xd, 0x3f, 0, 0xf, 0, 0, 0, 0, 0, 0, 0, 0x3, 0, 0, 0x1, 0x1, 0x1,
                     0.0f, y / sc + 0.01f, gm_bomb_wz / sc);
        return;
    }
    // fire, explosion hit sound, explosive type, no clang / rebound
    AttackModule(0x272c, id, 0, 0, dmg, ang, kbg, fkb, bkb, r / sc, 0.0f, y / sc, gm_bomb_wz / sc, 0x5, 0.0f, 1.0f,
                 1.0f, 0, 0, sd, lvl, 0xb, 0x3, 0x1, 0xc, 0x3f, 0, 0xf, 0, 0x1, 0, 0, 0, 0, 0, 0x3, 0, 0, 0, 0, 0,
                 0.0f, y / sc + 0.01f, gm_bomb_wz / sc);
}

int gm_bomb_sound()
{
    if (gm_bomb_t < 400)
    {
        return 0x51; // common bank: Link's / Toon Link's bomb, the homing missile
    }
    if (gm_bomb_t < 900)
    {
        return 0x50; // common bank: Bob-omb, crates, capsules
    }
    return 0x52; // common bank: X Bomb, Dolphin Bomb, Electrode
}

// v11: the quake kinds are one-shots only. v8 asked for 1 - 5 as XS - XL, but kind 1 is a continuous quake: every vanilla
// QUAKE(1) (Smart Bomb, Entei, Deoxys, Kawashima) has its QUAKE_STOP(1), and nothing stopped his, so the screen shook
// until his KO ("continues after he respawns": the next explosion). Kind 2 is used nowhere in vanilla. The one-shot
// kinds as vanilla's explosions use them: 3 S (Link's bomb, Bullet Bill), 4 M (Sensor Bomb, fruit bomb), 5 L
// (Bob-omb, crates, capsules), 6 XL (Arceus), 7 (the POW Block); never stopped in vanilla, none has a QUAKE_STOP.
int gm_bomb_quake()
{
    if (gm_bomb_t < 300)
    {
        return 0x3; // S
    }
    if (gm_bomb_t < 600)
    {
        return 0x4; // M
    }
    if (gm_bomb_t < 900)
    {
        return 0x5; // L
    }
    if (gm_bomb_t < gm_bomb_max())
    {
        return 0x6; // XL
    }
    return 0x7; // the full explosion: the POW Block's
}

// the explosion: main hitbox (id 0), sourspot ring (1), windbox (2), all part 0 (the lowest id that reaches a fighter
// hits him, once); out for gm_bomb_live Walk frames
void gm_bomb_go()
{
    float r;
    float rb;
    float y;
    float dmg;
    int ang;
    int sang;
    int lvl;
    int sd;
    r = gm_bomb_mix(gm_bomb_r0(), gm_bomb_r1());
    rb = r * gm_bomb_fit(); // v15: the hitboxes' main radius (r: the effect's base, its centre)
    y = r;
    if (y > 14.0f)
    {
        y = 14.0f;
    }
    dmg = gm_bomb_mix(gm_bomb_dmg0(), gm_bomb_dmg1());
    ang = 45;
    sang = 40;
    if (gm_bomb_t < 300)
    {
        ang = 361;
        sang = 361;
    }
    lvl = 0x3;
    if (gm_bomb_t < 300)
    {
        lvl = 0x1;
    }
    else if (gm_bomb_t < 900)
    {
        lvl = 0x2;
    }
    sd = gm_bomb_int(30.0f * gm_bomb_k() * gm_bomb_k());
    gm_bomb_wz = gm_bomb_foot1(); // v11: at the front of the foot that plants: step 1's left, step 2's right
    if (MotionModuleF(0x1) >= (float)(gm_walk_step() + gm_walk_delay()))
    {
        gm_bomb_wz = gm_bomb_foot2();
    }
    AttackModule(0x2719);
    gm_bomb_box(0, dmg, ang, gm_bomb_int(gm_bomb_mix(80.0f, 65.0f)), 0, gm_bomb_int(gm_bomb_mix(40.0f, 80.0f)), rb, y,
                sd, lvl);
    gm_bomb_box(0x1, dmg * gm_bomb_sour_dmg(), sang, gm_bomb_int(gm_bomb_mix(70.0f, 60.0f)), 0,
                gm_bomb_int(gm_bomb_mix(30.0f, 60.0f)), rb * gm_bomb_sour(), y, sd, lvl);
    gm_bomb_wr = rb * gm_bomb_wind();
    gm_bomb_wy = y;
    gm_bomb_wk = gm_bomb_int(gm_bomb_mix(30.0f, 100.0f));
    if (gm_bomb_wk > gm_bomb_wind_safe() && gm_bomb_guard_near(gm_bomb_wr, y))
    {
        gm_bomb_wk = gm_bomb_wind_safe(); // v10: a shield in its reach: a push its cliff stop holds
    }
    gm_bomb_box(0x2, 0.0f, 20, 100, gm_bomb_wk, 0, gm_bomb_wr, y, 0, 0);
    gm_bomb_live = 0x2;
    EffectModule(0x3, 0x1000017, PostureModuleF(0x1) + gm_bomb_wz * PostureModuleF(0), PostureModuleF(0x2) + y,
                 PostureModuleF(0x3), 0, 0, 0,
                 r * gm_bomb_sour() / 8.0f, 0, 0xffffffff); // Bomb Explosion (common 0x17): size 1 ~ radius 8
    SoundModule(0x2710, gm_bomb_sound());
    CameraModule(0x3, gm_bomb_quake());
    gm_bomb_shield_start(rb); // v11: the shields it hits: one stun, one slide (gm_bomb_track); v15: the hitboxes' radius
    gm_bomb_t = 0;
}

// Walk's init: a new walk
void gm_bomb_walk_begin()
{
    gm_walk_vok = 0;
    gm_bomb_prev = -1.0f;
    gm_bomb_armor = 0;
}

// Walk's exec, first (f: the motion frame): the hitboxes' time, the armor from his first movement, the explosion at
// each step's lead-foot plant (crossed this frame; held at an edge he still plants)
void gm_bomb_walk(float f)
{
    float p1;
    float p2;
    if (gm_bomb_live > 0)
    {
        gm_bomb_live -= 1;
        if (gm_bomb_live == 0)
        {
            AttackModule(0x2719);
        }
        else if (gm_bomb_wk > gm_bomb_wind_safe() && gm_bomb_guard_near(gm_bomb_wr, gm_bomb_wy))
        {
            gm_bomb_wk = gm_bomb_wind_safe(); // v10: a shield came into the windbox's reach: made again, capped
            gm_bomb_box(0x2, 0.0f, 20, 100, gm_bomb_wk, 0, gm_bomb_wr, gm_bomb_wy, 0, 0);
        }
    }
    if (gm_bomb_armor == 0 && f > 0)
    {
        DamageModule(0xb, 0x3, gm_bomb_armor_dmg()); // his first stride has moved him: on for the rest of this walk
        gm_bomb_armor = 0x1;
    }
    p1 = gm_bomb_plant();
    p2 = (float)(gm_walk_step() + gm_walk_delay()) + p1;
    if (gm_bomb_prev >= 0)
    {
        if (gm_bomb_prev < p1 && f >= p1 || gm_bomb_prev < p2 && f >= p2)
        {
            gm_bomb_go();
        }
    }
    gm_bomb_prev = f;
}

// Walk's exit: the armor off, the explosion's hitboxes away
void gm_bomb_walk_end()
{
    if (gm_bomb_armor)
    {
        DamageModule(0xb, 0, 0);
        gm_bomb_armor = 0;
    }
    if (gm_bomb_live > 0)
    {
        AttackModule(0x2719);
        gm_bomb_live = 0;
    }
    gm_bomb_prev = -1.0f;
}

// ===================================================================
// GigaMac v9: the shields an explosion hits (fighters/gigamac/README.md "GigaMac v9"; the constants above, with v8's).
// ===================================================================

// a motion frame's place in its step + pause (0 - 70: the step below gm_walk_step(), then the pause)
float gm_bomb_phase(float f)
{
    float c;
    c = (float)(gm_walk_step() + gm_walk_delay());
    return f - c * (float)(int)(f / c);
}

// an explosion (gm_bomb_go): where it is, and the window to find the shields it hit
void gm_bomb_shield_start(float r)
{
    gm_bomb_mask = 0;
    gm_bomb_mwin = 0x4;
    gm_bomb_lr = PostureModuleF(0);
    gm_bomb_cx = PostureModuleF(0x1) + gm_bomb_wz * gm_bomb_lr;
    gm_bomb_ey = PostureModuleF(0x2);
    gm_bomb_reach = r * gm_bomb_wind() + 20.0f;
    gm_bomb_tst = gm_bomb_stun();
    gm_bomb_tpd = gm_bomb_push_d();
}

// slot s's shield stun left (q 7: 1000 + frames, work int 0x11000009) or pushback speed (q 7 under 1000: energy 4)
void gm_bomb_push(int s, float v)
{
    WorkModule(0, v, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x7);
}

// v10: is another fighter shielding (a guard status 0x1B - 0x1E, or on the ground with its shield button held: it may
// shield before the hit lands) where the windbox (radius wr, its centre wy above his feet and gm_bomb_wz ahead: v11)
// can reach its body (its middle 8 above its feet, + 14 for a body's half height / width)? On a platform too (the
// sphere's reach, not his level)
int gm_bomb_guard_near(float wr, float wy)
{
    int s;
    int st;
    float x;
    float y;
    float dx;
    float dy;
    float rr;
    rr = wr + 14.0f;
    s = 0;
    while (s < 0x8)
    {
        x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
        y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
        dx = x - PostureModuleF(0x1) - gm_bomb_wz * PostureModuleF(0);
        dy = y + 8.0f - PostureModuleF(0x2) - wy;
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0.0f && (x != PostureModuleF(0x1) || y != PostureModuleF(0x2))
            && dx * dx + dy * dy <= rr * rr)
        {
            st = (int)WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
            if (st >= 0x1b && st <= 0x1e)
            {
                return 0x1;
            }
            if (WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x3) != 0.0f
                && WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x16) == 0.0f)
            {
                return 0x1;
            }
        }
        s += 1;
    }
    return 0;
}

// every frame (gm_bomb_update): the fighters whose shield the explosion hit (guard damage 0x1E and in hitlag; in front
// of where he stood, within gm_bomb_reach of the explosion's centre, on his level), found in his first 4 frames out of
// hitstop after it; while each is in that hitlag its stun is set to gm_bomb_stun() and its pushback energy made again
// with gm_bomb_v0() (its kind's ground_brake) along his facing. Out of its hitlag it is let go: from then on the game
// counts the stun down and brakes the slide.
void gm_bomb_track()
{
    int s;
    int bit;
    int k;
    float x;
    float y;
    if (gm_bomb_mask == 0 && gm_bomb_mwin <= 0)
    {
        return;
    }
    s = 0;
    bit = 0x1;
    while (s < 0x8)
    {
        x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
        y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0.0f && (x != PostureModuleF(0x1) || y != PostureModuleF(0x2))
            && WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2) == 30.0f && WorkModuleF(0, 0x0f00005b + 0x8 * s) != 0.0f
            && ((gm_bomb_mask & bit) != 0 || gm_bomb_mwin > 0 && (x - gm_bomb_cx) * gm_bomb_lr >= -gm_bomb_wz
                && func_13(x - gm_bomb_cx) < gm_bomb_reach && func_13(y - gm_bomb_ey) < 8.0f))
        {
            if ((gm_bomb_mask & bit) == 0)
            {
                gm_bomb_mask = gm_bomb_mask + bit;
            }
            k = (int)WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x5);
            gm_bomb_push(s, gm_bomb_v0(gm_bomb_brake(k)) * gm_bomb_lr);
            gm_bomb_push(s, 1000.0f + (float)gm_bomb_tst);
        }
        else if (gm_bomb_mask & bit)
        {
            gm_bomb_mask = gm_bomb_mask - bit; // out of its hitlag (or guard damage, or gone): the game's from here
        }
        s += 1;
        bit = bit * 0x2;
    }
    if (WorkModuleF(0, 0x0f000043) == 0.0f && gm_bomb_mwin > 0)
    {
        gm_bomb_mwin -= 1;
    }
}

// ===================================================================
// v14 (fighters/gigamac/README.md "GigaMac v14"): his side special is Little Mac's custom 2 (Grounding Blow: the
// user's scripts and vl row, scaled to him; tools/gigamac_side_special.py) as a command grab. The jump (0x15E) has
// its startup doubled; the punch (0x160) has grab boxes (TargetStatus 0x3F, the grab's capture) instead of the
// hitboxes and a guard point (shield group 2, tools/gigamac_guard_cave.py) from its first frame to its last active
// one; a catch -> 0x15F (SpecialSJumpEnd, never entered in vanilla): the command throw, his ThrowLw animation slowed,
// held through a landing, the spike and the quake in its game / expression scripts.
// ===================================================================
int gm_ss_link;     // 0x15F: the thrown link event sent
int gm_ss_sit;      // 0x15F: the situation it last set his kinetics for (a landing / the ground going, in place)
int gm_ss_guard;    // the guard point's shapes on
int gm_ss_target;   // the slot caught (-1: none)
int gm_ss_ph;       // v16: 0x15F's phase: -1 the wind-up, > 0 the pause (frames left), 0 the slam, -2 after the release
int gm_ss_qk;       // v16: the release's quake: re-issues left (0: none)
int gm_ss_qn;       // v16: frames to its next re-issue
int gm_ss_act;      // v24: 0x15F: he can act (on the ground after the release)

float gm_ss_slow() { return 2.0f; }           // the startup's slow-down: the jump takes twice as long, the same arc
float gm_ss_jump_rate() { return 0.625f; }     // the jump's motion rate: the custom's 1 / 0.8 (1.25), / gm_ss_slow()
float gm_ss_blow_rate() { return 1.25f; }      // the punch's: the custom's 1 / 0.8
float gm_ss_guard_end() { return 12.0f; }      // the punch's motion frame its grab boxes go (its game script): the
//                                                guard point is on from frame 0 through 11, the last active frame
float gm_ss_find() { return 36.0f; }           // the slot caught: the nearest in the capture within |dx| + |dy| of
float gm_ss_grab_x() { return 8.0f; }          // his grab point: forward of him
float gm_ss_grab_y() { return 6.0f; }          // and up
float gm_ss_throw_rate() { return 0.8f; }      // the command throw: his ThrowLw animation at 0.8 (v16: after the release)
// v16 (the user: "add a small pause and increase the startup of the throw from side special, maybe around 3x slower
// with his arms up"): ThrowLw's motion frames 0 - gm_ss_peak() (the wind-up to his hands' highest, frame 9: LHandN
// 25.2, RHandN 23.8 up in main.pac's animation) at gm_ss_windup_rate(), held there gm_ss_pause() frames (rate 0), the
// slam on to the release (Throw_Applier, gm_ss_release()) at gm_ss_slam_rate(), then gm_ss_throw_rate()
// v17 (the user: "side special's throw begins moving faster from the part where he begins slamming his hands down"):
// the slam (from the pause's end) at the throw's own speed 0.8 (v16: 0.8 / 3); the wind-up and the pause as v16
float gm_ss_windup_rate() { return 0.26666667f; } // 0.8 / 3
float gm_ss_slam_rate() { return 0.8f; }          // v17: = gm_ss_throw_rate() (v16: 0.8 / 3)
float gm_ss_peak() { return 9.0f; }
int gm_ss_pause() { return 9; }
float gm_ss_release() { return 17.0f; }            // tools/gigamac_side_special.py THROW_RELEASE
// v16 ("make the spike's screen shake stronger and last longer"): at the release the POW Block's quake (kind 7: the
// highest kind, which the camera shows over any other; ACMD's XL kind 6 is below it) and the strong rumble (0x12),
// both again every gm_ss_quake_every() frames (a one-shot restarts from its start; kind 7 can't restart for 11
// frames), gm_ss_quake_n() times in all (the release, then 12, 24, 36, 48 frames after it); nothing after the last
// (a one-shot ends by itself), nothing more once he is KO'd
int gm_ss_quake_kind() { return 7; }
int gm_ss_quake_every() { return 12; }
int gm_ss_quake_n() { return 5; }
int gm_ss_rumble() { return 0x12; }
float gm_ss_fall() { return 0.6f; }            // the gentle fall while throwing in the air (max fall speed)
float gm_ss_fall_acc() { return 0.025f; }      // its gravity
float gm_ss_clamp() { return 0.5f; }           // a frame: his fall speed moves this much of the way to -gm_ss_fall()
float gm_ss_x_brake() { return 0.06f; }        // his X speed slows by this a frame while throwing in the air
// the victim's motion: ThrownLw (the Throw status's 0x7c + 3); v27: the up special's hold (VAR_16 1): ThrownF (0x7c)
int gm_ss_thrown()
{
    if (gm_uh_mode())
    {
        return 0x7c;
    }
    return 0x7f;
}

// the guard point's three shapes (the cave's group 2: the front of his core, the punching arm's upper arm, its
// forearm and fist) on / off
void gm_ss_guard_set(int on)
{
    int i;
    i = 0;
    while (i < 0x3)
    {
        ShieldModule(0, 0x2, i, on, 0x2);
        i += 1;
    }
    gm_ss_guard = on;
}

// 0x160's main: his gravity back (the slowed jump's was a quarter of it) and the guard point on, on the punch's first
// frame (the input's frame, or the jump's end; v15: already on from the leap's apex when that came first)
void gm_ss_blow_start()
{
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x31));
    WorkModule(0x2711, 0x21000010);
    WorkModule(0x2711, 0x21000011);
    gm_ss_target = -1;
    gm_ss_guard_set(0x1);
}

// a hit on the guard point (the cave's slot 42: flag 0x21000010, float 6 the damage, 7 the hitlag multiplier): his
// hitstop, the attacker's own on a shield (the game's formula, 0x02C26724). The leap (v15) and the punch
void gm_ss_guard_hit()
{
    int n;
    float h;
    if (WorkModule(0x10, 0x21000010))
    {
        WorkModule(0x2711, 0x21000010);
        h = (WorkModuleF(0, 0x1000006) * 0.3846154f + 5.0f) * WorkModuleF(0, 0x1000007);
        if (h > 30.0f)
        {
            h = 30.0f;
        }
        n = (int)h;
        if (n > 0)
        {
            StopModule(0x2, n);
        }
    }
}

// v15 (the user: "give side special guard point at the apex of the jump"): 0x15E's main: no guard point yet
void gm_ss_leap_start()
{
    WorkModule(0x2711, 0x21000010);
    gm_ss_guard_set(0);
}

// v15: 0x15E every frame (its loop runs only out of hitstop): from the apex (the frame he stops rising: his summed
// vertical speed, KineticModuleF(1, 1), read before this frame's gravity, plus the leap's gravity (his / 4) <= 0; the
// take-off speed set in its main, the jump scripts' Add_Momentum in it) the guard point is on, kept into the punch
// (its main turns it on anyway: an early input's punch before the apex gets it there, as before); a hit on it: the
// hitstop
void gm_ss_leap()
{
    gm_ss_guard_hit();
    if (gm_ss_guard == 0
        && KineticModuleF(0x1, 0x1) - WorkModuleF(0, 0x31) / (gm_ss_slow() * gm_ss_slow()) <= 0.0f)
    {
        gm_ss_guard_set(0x1);
    }
}

// 0x160 every frame: the guard point's hits; the guard point off after the last active frame; a catch -> the command
// throw. 1: the status changed
int gm_ss_blow()
{
    gm_ss_guard_hit();
    if (gm_ss_guard && MotionModuleF(0x1) >= gm_ss_guard_end())
    {
        gm_ss_guard_set(0);
    }
    return gm_ss_catch();
}

// the catch. v14 waited for a grab box's victim to be in the capture (0x3F / 0x40): it never was. The game captures
// only when the capturer answers the victim's capture event (link event 8): its CaptureModule (0x02E5E37C) unlinks and
// gives up otherwise (0x02E5E794), and Little Mac's code answers only in Catch / CatchDash / CatchTurn (0x02E31F68).
// v15: the exe cave answers it for him in 0x160 (tools/gigamac_guard_cave.py slot 38, as Ganondorf's / Bowser's own
// code do for their command grabs: the victim to the grab box's TargetStatus 0x3F, held at his ThrowN) and sets flag
// 0x21000011: then -> 0x15F. gm_ss_target: the slot caught (the nearest fighter in the capture near his grab point;
// -1 if none is seen: the throw needs none, its link event goes to the linked fighter)
int gm_ss_catch()
{
    if (!WorkModule(0x10, 0x21000011))
    {
        return 0;
    }
    WorkModule(0x2711, 0x21000011);
    gm_ss_target = gm_ss_nearest(gm_ss_grab_x(), gm_ss_grab_y());
    gm_vs(16, 0.0f); // v27: VAR_16 0: the side special's throw (1: the up special's hold)
    func_16(0x15f, 0); // v24: the guard point stays on (0x160's end turns it off, 0x15F's main back on, the same frame)
    return 0x1;
}

// the slot caught: the nearest fighter in the capture (0x3F / 0x40) within |dx| + |dy| of gm_ss_find() of the grab
// point (gx forward of him, gy up); -1: none seen (v27: the side special's search, shared with the up special's catch)
int gm_ss_nearest(float gx, float gy)
{
    int s;
    int best;
    float x;
    float y;
    float st;
    float d;
    float bd;
    float hx;
    float hy;
    best = -1;
    bd = gm_ss_find();
    hx = PostureModuleF(0x1) + gx * PostureModuleF(0);
    hy = PostureModuleF(0x2) + gy;
    s = 0;
    while (s < 0x8)
    {
        x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
        y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
        st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0.0f && (x != PostureModuleF(0x1) || y != PostureModuleF(0x2))
            && (st == 63.0f || st == 64.0f))
        {
            d = func_13(x - hx) + func_13(y - hy);
            if (d < bd)
            {
                bd = d;
                best = s;
            }
        }
        s += 1;
    }
    return best;
}

// 0x15F's init (slot 3): the catch hold, so the victim follows his ThrowN (CatchPull's func_1038)
void gm_ss_throw_init()
{
    CatchModule(0x2710);
}

// 0x15F's kinetics on the ground: the Throw status's (MOTION, the cliff stop)
void gm_ss_throw_ground()
{
    KineticModule(0, 0xf);
    func_20(0);
    GroundModule(0x2710, 0x2);
}

// 0x15F's kinetics in the air: the fall with no drift (energy 2, the stick's, off; energy 0, the motion's, off), his
// X slowing (energy 3, braked), a gentle gravity and max fall; his fall speed kept (gm_ss_throw_loop clamps it)
void gm_ss_throw_air()
{
    float vx;
    float vy;
    vx = KineticModuleF(0, 0x1);
    vy = KineticModuleF(0x1, 0x1);
    KineticModule(0, 0x13);
    func_20(0x2);
    GroundModule(0x2710, 0x5);
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xc, 0x2);
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xc, 0);
    KineticModule(0x11, 0x3, vx, 0);
    KineticModule(0x10, 0x3, gm_ss_x_brake(), 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xf, 0x1, -gm_ss_fall_acc());
    KineticModule(0x15, 0x1, gm_ss_fall());
    KineticModule(0x11, 0x1, vy);
}

// 0x15F's main: his ThrowLw animation at gm_ss_throw_rate() in this slot (its game script: the spike, its
// expression: the quake), in the air or on the ground
void gm_ss_throw_start()
{
    if (gm_uh_mode()) // v27: the up special's hold
    {
        gm_uh_hold_start();
        return;
    }
    func_2248();
    gm_ss_link = 0;
    gm_ss_sit = global18;
    gm_ss_ph = -1;
    gm_ss_act = 0;
    WorkModule(0x2711, 0x21000010);
    gm_ss_guard_set(0x1);                            // v24: the guard point through the hold and the throw
    WorkModule(0, gm_ss_victim_rate(), 0x1000006);   // the thrown motion's rate (the Throw status's 0x1000006)
    func_22(0x26d, 0, gm_ss_windup_rate());          // v16: the slow wind-up
    if (global18 == 0)
    {
        gm_ss_throw_ground();
    }
    else
    {
        gm_ss_throw_air();
    }
    func_78(gm_ss_throw_loop);
}

// v16: the rate sent with the link event (the victim's ThrownLw): the one that brings its motion to the release frame
// with his (the wind-up, the pause, the slam: release / their game frames), so they meet at the release
float gm_ss_victim_rate()
{
    return gm_ss_release() / (gm_ss_peak() / gm_ss_windup_rate() + (float)gm_ss_pause()
        + (gm_ss_release() - gm_ss_peak()) / gm_ss_slam_rate());
}

// v16: 0x15F every frame (its loop): the wind-up, the pause at its peak, the slam, the release's rate and quake
void gm_ss_throw_phase()
{
    float f;
    f = MotionModuleF(0x1);
    if (gm_ss_ph == -1)
    {
        if (f >= gm_ss_peak())
        {
            MotionModule(0x4, 0);
            gm_ss_ph = gm_ss_pause();
        }
    }
    else if (gm_ss_ph > 0)
    {
        gm_ss_ph -= 1;
        if (gm_ss_ph == 0)
        {
            MotionModule(0x4, gm_ss_slam_rate());
        }
    }
    else if (gm_ss_ph == 0 && f >= gm_ss_release())
    {
        MotionModule(0x4, gm_ss_throw_rate());
        gm_ss_ph = -2;
        gm_ss_quake_start();
    }
}

void gm_ss_quake_hit()
{
    CameraModule(0x3, gm_ss_quake_kind());
    ControlModule(0x2714, gm_ss_rumble(), 0);
    gm_ss_qn = gm_ss_quake_every();
}

void gm_ss_quake_start()
{
    gm_ss_quake_hit();
    gm_ss_qk = gm_ss_quake_n() - 1;
}

// every frame (func_82), any status: the release's quake re-issued (gm_ss_quake_n() in all); off at a KO / respawn
void gm_ss_quake_update()
{
    if (gm_ss_qk <= 0)
    {
        return;
    }
    if (global4 == 0xb1 || global4 == 0xb2 || global4 == 0x14c || global4 == 0x14f)
    {
        gm_ss_qk = 0;
        return;
    }
    gm_ss_qn -= 1;
    if (gm_ss_qn <= 0)
    {
        gm_ss_quake_hit();
        gm_ss_qk -= 1;
    }
}

// v24 (the user: "give the hold between side special guard point until after the throw"): the guard point (group 2's
// three shapes) stays on from the catch (0x15F's main: 0x160's end turned it off the same frame) through the hold, the
// wind-up, the pause and the slam to the release, and on until he can act (gm_ss_hold_act: on the ground the frame
// after the release; in the air the throw's end, or a landing after the release). Its hits there: the exe (v24 step
// 10c, tools/gigamac_guard_hold_cave.py) has the guard cave's slot 43 answer 0x15F too, so the game's shield damage /
// GuardDamage (which would end the throw) never runs; slot 42 already reported a group-2 hit in any status. A hit on
// it gives him NO hitstop here (the punch / leap give him the attacker's): the victim's ThrownLw plays on through his
// hitstop (it isn't stopped with him), so a hitstop would put the release frames after the victim's motion has passed
// the release; the attacker still gets the shield hitlag and pushback. The flag is cleared each frame.
// v24 (the user: "Can you let Giga Mac act out of Side special's throw immediately on the ground"): on the ground,
// from the frame after the release (gm_ss_ph -2 is set by gm_ss_throw_phase on the release frame, after this test,
// so this sees it the next frame: by then the game script's Throw_Applier at the same motion frame has thrown the
// victim, and the quake / rumble have started: gm_ss_quake_update re-issues them in any status), every action Wait
// allows: the term groups on and Wait's own action check (Wait's main func_38, its loop's func_685: func_39; not the
// vanilla Throw's func_41 as well: its landing check, func_55, would put him in a landing on the ground). Nothing
// pressed: the throw plays on (actionable) to its end, Wait. The air throw is unchanged (Fall at its end);
// landing after the release makes him actionable there (on the ground). 1: the status changed
int gm_ss_hold_act()
{
    if (WorkModule(0x10, 0x21000010))
    {
        WorkModule(0x2711, 0x21000010); // a hit on the guard point: no hitstop in the hold (above)
    }
    if (gm_ss_ph != -2 || global18 != 0)
    {
        return 0;
    }
    if (gm_ss_act == 0)
    {
        gm_ss_act = 0x1;
        gm_ss_guard_set(0);
        func_38();
    }
    if (func_39() != 0)
    {
        return 0x1;
    }
    return 0;
}

// the thrown link event (the Throw status's func_1081, ThrownLw): the victim -> Thrown, held at his ThrowN until the
// game script's Throw_Applier; its object id and hit group / no in 0x11000005 - 7 (what Throw_Applier reads)
void gm_ss_send()
{
    int v;
    LinkModule(0x271b, 0xb, gm_ss_thrown(), (0x8 & WorkModule(0x6, 0x13000074)) != 0, 0x11000006, 0x11000007, 0x1000006);
    v = LinkModule(0x1, 0);
    WorkModule(0x7, v, 0x11000005);
    JostleModule(0, v);
    gm_ss_link = 0x1;
}

// 0x15F every frame. A landing (or the ground going) changes his kinetics, never the status: the throw plays to its
// end wherever he is. In the air his fall speed is brought to -gm_ss_fall() quickly. The link event once, on the
// first frame after the hold (Ganondorf's Dark Dive: at the init it came too early). At the end: Wait on the ground,
// FallSpecial in the air
int gm_ss_throw_loop()
{
    float vy;
    if (gm_uh_mode()) // v27: the up special's hold, its finisher and its weak throw
    {
        return gm_uh_hold_loop();
    }
    if (global18 != gm_ss_sit)
    {
        if (global18 == 0)
        {
            gm_ss_throw_ground();
        }
        else
        {
            gm_ss_throw_air();
        }
        gm_ss_sit = global18;
    }
    if (global18 == 0x2)
    {
        vy = KineticModuleF(0x1, 0x1);
        if (vy < -gm_ss_fall())
        {
            KineticModule(0x11, 0x1, vy + (-gm_ss_fall() - vy) * gm_ss_clamp());
        }
    }
    if (gm_ss_link == 0 && global9 >= 1.0f)
    {
        gm_ss_send();
    }
    if (gm_ss_hold_act()) // v24: on the ground from the frame after the release: any action, as Wait
    {
        return 0x1;
    }
    gm_ss_throw_phase(); // v16
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0); // v16: Fall (was FallSpecial 0x10)
        }
        return 0x1;
    }
    return 0;
}

// 0x15F's end (any way out: the throw's end, a hit on him, a KO): the catch let go (the Throw status's exit),
// pushing back on, his own gravity and max fall
void gm_ss_throw_end()
{
    gm_ss_guard_set(0); // v24: the guard point ends with the throw
    WorkModule(0x2711, 0x21000010);
    JostleModule(0, 0x50000000);
    CatchModule(0x2711);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    gm_uh_unlock(); // v28.2: the finisher's victim let go (its inputs back), whatever ended it
    gm_vs(16, 0.0f); // v27: the up special's mode ends with the status
    gm_vs(21, 0.0f);
}

// ===================================================================
// GigaMac v27 (fighters/gigamac/README.md "GigaMac v27"): the up special is a leaping grab. The user: "For Giga Mac's
// up special, I want him to do his jumpsquat animation blending into the moving portion of his dash grab animation.
// The grab should be a real grab and the active frames should end once Giga Mac closes his arms in the whiffing
// segment. The grab should have 3 angles similar to in the clips. The leap should add speed and set similar gravity to
// the clips, but he should retain a small amount of it and he should not go into special fall from it but it should
// only be usable once per airtime and come back when he's been hit, grabs ledge or is KO'd. When used on the ground
// there should be a small area surrounding Giga Mac with dirt shockwaves and dust coming from the ground. When an
// opponent is in that area they should be sent at a diagonal up angle towards giga mac with extra hitstun and connect
// into the grab regardless of damage. A grabbed opponent should be held in front of his arm in the down air animation
// looping while he gains a slight bounce upwards and forward regardless of what angle he started with and do his
// landing animation to release them with a hit that buries them and a few frames later ends the bury into a hit that
// sends the opponent at a 45 degree angle ... The final hit should ignore weight. The ground shockwave from the start
// of the move should be frame 1 and short but able to hit opponents in the air"; "The ground shockwave from Up special
// should make Giga Mac's grab turn around its direction hit if it hit an opponent behind him and suction the opponent
// into the grab if they were put into hitstun from it"; "The successful grab should loop until an additional attack
// input is pressed + forward, which makes Giga Mac do a weaker version of his forward throw with lower gravity and fall
// speed. This should give him his up special use back if he's in the air"; "Opponents should not be able to mash out
// of Giga Mac's special grabs".
// - 0x154 -> 0x162 (func_2298, as vanilla), the whole leap in 0x162 (pre func_2301 kept: the situation and kinetics
//   as they were, cliff check 4), motion 0x279 (SpecialHiStart's file: his JumpSquat, frames 0 - 13, blending in 3
//   frames into CatchDash's lunge from its frame 4, its forward drift taken out: tools/gigamac_up_special.py), from
//   frame 0 on the ground, gm_uh_air_start() in the air (a shorter squat). On the ground, move frame 1 (its main): the
//   shockwave (gm_uh_wave: ids 0 ahead / 1 behind, 120 degrees with FacingRestrict 3 / 4, both toward him; KBG 0,
//   BKB gm_uh_wave_bkb(): the same launch at any percent and weight; ground and air; out 2 frames) with dust, the
//   shockwave and the ground's crack (EffectModule), a sound and a small quake. Move frame 2: the fighters in its area
//   that are in hitstun (shields, dodges and intangible ones aren't) are its targets (VAR_18), their hitstun raised to
//   gm_uh_stun(); hit only behind him (none ahead): he turns round (the leap and the grab mirrored).
// - The suction: from motion frame gm_uh_pull_from() each target is moved toward his grab point (gm_uh_grab_x() ahead,
//   gm_uh_grab_y() up: inside the grab box), reaching it by motion frame gm_uh_pull_at() and held there while the
//   box is out; let go when it leaves hitstun, reaches a ledge or is KO'd, when the grab connects (one fighter is
//   caught; the others keep their hitstun and the launch's speed) and when the box goes.
// - The leap: motion frame gm_uh_takeoff() (the squat's end): the angle by the stick then (up: gm_uh_ang(1) 60, v28 down:
//   gm_uh_ang(2) 32 (v27: forward), else gm_uh_ang(0) 45 degrees: forward, back, neutral); v28.3 the lunge (see
//   gm_uh_lunge_n: gm_uh_lunge_x(k) in gm_uh_lunge_n() frames along the angle, no air control, the peak at its end;
//   v27 - v28.2 gm_uh_speed() along it, gravity gm_uh_grav() to the apex); at its end (the apex before v28.3) his X
//   speed x gm_uh_keep() and his own gravity and air control back. VAR_15: used this airtime (set on the
//   take-off; cleared on the ground, at the ledge, in a hit or the capture, at a KO: gm_uh_update); while it is set in
//   the air func_16 refuses 0x154 (gm_uh_blocked). No FallSpecial: the motion's end is Fall (Wait on the ground), a
//   landing after the take-off (v28) LandingFallSpecial gm_uh_land_lag() frames (v27: Landing 0x16). v28: the X
//   speed x 1.2; v28.3 the lunge x 1.4 (17 frames, the distance at the box's end).
// - The grab box: the game script's Extended_Grab_Collision (TargetStatus 0x3F) on motion frames gm_uh_grab_on() -
//   gm_uh_grab_off() - 1 (18 - 30, v28.3; v27 - v28.2 18 - 25: CatchDash 8 - 15, the arms closed on 15). The exe (tools/gigamac_uspec_cave.py) answers the
//   capture in 0x162 as the side special's punch's (flag 0x21000011): gm_uh_catch -> 0x15F with VAR_16 1.
// - 0x15F with VAR_16 1 (gm_uh_hold_*; the side special's code untouched with VAR_16 0): the victim sent to Thrown
//   (ThrownF, rate 0: held still) on its first frame, so there is no mash: Thrown has no escape. He bounces (up
//   gm_uh_bounce_y(), forward gm_uh_bounce_x() whatever the leap's angle) and falls with his own gravity, motion 0x275
//   (SpecialHi's file: AttackAirLw's frames 10 - 14 back and forth, the victim on ThrowN in front of his fist) looped,
//   until
//   - a landing: the finisher (VAR_21 1, motion 0x281: SpecialAirHiStart's file, LandingAirLw): its game script
//     releases the victim (Throw_Applier, frame 1: no launch), the MSC puts it on his floor in front of him (frame 2),
//     the bury hit (ground only, frames 2 - 6), then the launch (frame 12: 45 degrees, Hitbox_KB_Weight 100);
//   - v28 a fresh attack / special / smash press once he falls (gm_uh_release; v27: attack + forward 0.5): the weak
//     forward throw (VAR_21 2, motion 0x291: SpecialAirLwHit's file, his
//     ThrowF; the game script his forward throw at 0.65 of its damage and, v28.1, 0.65 of its knockback (KBG / BKB
//     fitted: tools/gigamac_up_special.py WEAK / fit_kb; v28: v27's x 3), with gm_uh_weak_g() of his
//     gravity and max fall while it plays; in the air it gives the up special back (VAR_15 0), once an airtime (VAR_17);
//   - his being hit / KO'd (0x15F's end lets the catch go), the victim KO'd (Fall).
// VARs (gm_v: none are globals; all reset at a KO): VAR_6 1 started on the ground, VAR_7 the leap's angle, VAR_15 the
// use, VAR_16 0x15F's mode, VAR_17 the weak throw's give-back used, VAR_18 the shockwave's targets (bit s: slot s),
// VAR_19 move frames in 0x162 (1 on its main), VAR_20 the leap's phase (0 squat, 1 the lunge, 2 past its end), VAR_21
// the hold's phase (0 hold, 1 finisher, 2 weak throw), VAR_22 the shockwave's boxes out, VAR_23 the phase's frames
// ===================================================================
float gm_uh_air_start() { return 6.0f; }     // the air version's motion start (8 frames of squat: his air jumpsquat)
float gm_uh_takeoff() { return 14.0f; }      // the leap: motion frame (the end of his 14-frame jumpsquat)
// v28.3 (the user: "make it so Giga Mac can't drift during up special during the lunge and increase the duration of the
// lunge as well as distance by 1.4x"; "adjust the angles slightly on up special's lunge, they all are slightly lower
// than they should be"): the lunge = the take-off (motion gm_uh_takeoff() 14) to the arms closing (the grab box's end,
// motion gm_uh_grab_off()): v28.2 12 frames, now gm_uh_lunge_n() 17 (x 1.42). Through it no air control (energy 2
// off), no fast fall (0x162 never runs the fast-fall check), only the leap's own speeds: X constant (gm_uh_lunge_x(k) /
// gm_uh_lunge_n() a frame: 1.4 x v28.2's X at the box's end), Y along the angle and slowing to 0 on the lunge's last
// frame (the rising gravity: Y / gm_uh_lunge_n()): the peak at the lunge's end, its height following from the angle.
// The angle: the take-off frame's own travel (its X and Y moved; the game applies the frame's gravity before the move)
// is gm_uh_ang(k) exactly: Y = X tan(a) x n / (n - 1) (v28 - v28.2: X x 1.2 with the Y kept flattened the take-off to
// 55.3 / 39.8 / 27.5 degrees, its first frame's travel to 53.0 / 36.9 / 24.3). Then the hand-over (gm_uh_apex): X x gm_uh_keep(), his own gravity, his air control (v27 - v28.2: at the
// apex, 12 / 9 / 7 frames after the take-off, so the mid and low leaps drifted in the grab's last frames)
int gm_uh_lunge_n() { return 17; }
float gm_uh_lunge_x(int k)                   // 1.4 x v28.2's X at the box's end (42.48 / 51.565 / 51.636: the sim)
{
    if (k == 0x1)
    {
        return 59.47f;
    }
    if (k == 0x2)
    {
        return 72.29f;
    }
    return 72.19f;
}
float gm_uh_keep() { return 0.15f; }         // the X speed kept at the hand-over
// v28.3 (the user: "force up special to release opponents from the loop into forward throw after 80 frames"): the hold's
// frames (VAR_23, from 0x15F's first frame in the up special's mode: 1 on its first loop call) at which, still holding
// in the air (no landing, no press), he does the weak forward throw (gm_uh_weak_start: the pressed release's own)
// v28.4 (the user: "make Up special's loop force the forward throw after 50 frames"): 50 (v28.3 80)
int gm_uh_hold_max() { return 50; }
float gm_uh_land_lag() { return 30.0f; }     // v28 (the user: "make it have 30 frames of landing lag"): a landing in
//                                              the move after the take-off (no one held): LandingFallSpecial this long
float gm_uh_stick() { return 0.5f; }         // the stick's tilt that picks the up / forward angle
int gm_uh_ang(int k)                         // 0 forward / back / neutral, 1 up, 2 down (v28, v27: 2 forward) (degrees)
{
    if (k == 0x1)
    {
        return 60;
    }
    if (k == 0x2)
    {
        return 32;
    }
    return 45;
}
float gm_uh_cos(int k)
{
    if (k == 0x1)
    {
        return 0.5f;
    }
    if (k == 0x2)
    {
        return 0.8480481f;
    }
    return 0.70710678f;
}
float gm_uh_sin(int k)
{
    if (k == 0x1)
    {
        return 0.8660254f;
    }
    if (k == 0x2)
    {
        return 0.5299193f;
    }
    return 0.70710678f;
}
float gm_uh_air_g() { return 0.04f; }        // the air squat: his fall stopped, this gravity
float gm_uh_air_brake() { return 0.06f; }    // ... his X speed slowing
// the shockwave (move frame 1 on the ground, 2 frames): ids 0 ahead (FacingRestrict 3) / 1 behind (4), 120 degrees
// (up and back: toward him), KBG 0 (knockback = BKB at any percent and weight), capsules along his floor from
// gm_uh_wave_z0() to gm_uh_wave_z1() each way, gm_uh_wave_y() up, radius gm_uh_wave_r(); ground and air
float gm_uh_wave_dmg() { return 4.0f; }      // v28: 4 % (v27: 3): a hit that reads (the user: "I want the shockwave to
//                                              visibly hit before the grab"): its hit effect / sound, hitlag, the flinch
int gm_uh_wave_ang() { return 120; }
int gm_uh_wave_bkb() { return 40; }          // knockback 40: 1.2 a frame, 16 frames of hitstun (raised below)
// v28.3 (the user: "make grounded up special's shockwave hitbox slightly smaller, leave the effect the same"): the
// radius and offsets x 0.85 (v27 - v28.2: radius 10, 6 up, 3 - 18 out: reach 28 each way, 16 up; now 23.8, 13.6; x his
// scale 1.09 in the world: 30.5 / 17.4 -> 25.9 / 14.8); the effects (gm_uh_fx, gm_uh_side_fx) unchanged
float gm_uh_wave_r() { return 8.5f; }
float gm_uh_wave_y() { return 5.1f; }
float gm_uh_wave_z0() { return 2.55f; }
float gm_uh_wave_z1() { return 15.3f; }      // its reach: 23.8 each way, 13.6 up (v28.2: 28, 16)
float gm_uh_area_x() { return 30.0f; }       // the targets: |dx| <= this
float gm_uh_area_lo() { return -8.0f; }      // ... their feet from this under his
float gm_uh_area_hi() { return 22.0f; }      // ... to this over them
float gm_uh_stun_pad() { return 8.0f; }      // v28: a target's hitstun kept at least the box's frames left + this
//                                              (topped up every frame from its pick to the box's end: v27 set 30
//                                              once, on move frame 2)
float gm_uh_fx() { return 1.4f; }            // the dust's / shockwave's size
float gm_uh_side_fx() { return 14.0f; }      // v28: more dust this far either side (the boxes' middles)
int gm_uh_quake() { return 2; }
float gm_uh_pull_from() { return 10.0f; }    // the suction: from this motion frame (v28: 10, v27: 6: after the hit's
//                                              hitlag the launch is seen for 9 frames first; the targets are picked
//                                              until then)
float gm_uh_pull_at() { return 17.0f; }      // ... at the grab point by this one (v28: 17, v27: 19: there from the
//                                              box's first frame, 18, held there through its last, 25)
float gm_uh_grab_on() { return 18.0f; }      // the grab box (the game script's): motion frames 18 - 30 (v28.2: 25)
float gm_uh_grab_off() { return 31.0f; }      // v28.3: 31 (v27 - v28.2 26): the lunge's end, the arms closed
float gm_uh_grab_x() { return 13.0f; }       // his grab point (a target's feet there: its body in the box)
float gm_uh_grab_y() { return 2.7f; }        // v28: 2.7 (v27: -2): a target's body point (6 over its feet) on the
//                                              box's axis (8 x 1.09 up), not 4 under it
float gm_uh_hover_y() { return 6.0f; }       // before the take-off the pull's point this far up (in front of his waist:
//                                              the targets kept off their floor, in the air, until the leap lifts them)
float gm_uh_find_y() { return 6.0f; }        // the catch's search point (the side special's: 8 ahead, 6 up)
// the hold
float gm_uh_hold_in() { return 4.0f; }       // v28: 0x275's lead-in frames (from the catch's pose and ThrowN: no snap)
float gm_uh_bounce_x() { return 0.8f; }
float gm_uh_bounce_y() { return 1.6f; }
float gm_uh_weak_g() { return 0.5f; }        // the weak throw's gravity and max fall (x his)
float gm_uh_bury_x() { return 14.0f; }       // the finisher: the victim put on his floor this far ahead (frame 2)
int gm_uh_bury_at() { return 2; }
// v28 (the user: "Give the successful hit finisher 16 frames of end lag"): the finisher's launch box is out on its
// motion frames 12 - 13 (game script frames 13 - 14, tools/gigamac_up_special.py LAUNCH_ON / LAUNCH_OFF); 16 frames
// of end lag (motion frames 14 - 29), then he acts: on its frame 30 the status ends (Wait; Fall if the ground went),
// whatever the motion's length (LandingAirLw: 31 frames; v27: the motion's end)
int gm_uh_launch_last() { return 13; }
int gm_uh_end_lag() { return 16; }

int gm_uh_mode() { return gm_vi(16) == 0x1; }

// func_16: 0x154 refused in the air while the up special is used (VAR_15)
int gm_uh_blocked(int st)
{
    return st == 0x154 && global18 == 0x2 && gm_vi(15) == 0x1;
}

// every frame (func_82): the use back (VAR_15, and the weak throw's give-back VAR_17) on the ground (not in 0x162:
// before the take-off), in a hit (the damage statuses 0x45 - 0x4C, 0x13A) or the capture / a throw (0x3F - 0x44), at the ledge
// (0x72 - 0x7A), KO'd (0xB1 / 0xB2)
void gm_uh_update()
{
    int st;
    if (gm_vi(15) == 0 && gm_vi(17) == 0)
    {
        return;
    }
    st = global4;
    if ((global18 == 0 && st != 0x162) || (st >= 0x3f && st <= 0x4c) || st == 0x13a || (st >= 0x72 && st <= 0x7a)
        || st == 0xb1 || st == 0xb2)
    {
        gm_vs(15, 0.0f);
        gm_vs(17, 0.0f);
    }
}

// the jab (0x25: his one jab, Jab 3's motion, and its repeats) is solid as the walk (gm_solid_update)
int gm_sl_jab()
{
    return global4 == 0x25;
}

void gm_uh_box(int id, float z0, float z1, int fr)
{
    gm_dl_box(id, gm_uh_wave_dmg(), gm_uh_wave_ang(), 0, gm_uh_wave_bkb(), gm_uh_wave_r(), gm_uh_wave_y(), z0,
              gm_uh_wave_y(), z1, 0x3, fr);
}

// move frame 1 on the ground: the shockwave's boxes, its effects (dust, the shockwave, the ground's crack: common 0x6,
// 0x1 and 0x38, on his feet), its sound and quake
void gm_uh_wave()
{
    float x;
    float y;
    gm_uh_box(0, gm_uh_wave_z0(), gm_uh_wave_z1(), 0x3);
    gm_uh_box(0x1, -gm_uh_wave_z0(), -gm_uh_wave_z1(), 0x4);
    gm_vs(22, 1.0f);
    x = PostureModuleF(0x1);
    y = PostureModuleF(0x2);
    EffectModule(0x3, 0x1000006, x, y, 0, 0, 0, 0, gm_uh_fx(), 0, 0xffffffff);
    EffectModule(0x3, 0x1000038, x, y, 0, 0, 0, 0, gm_uh_fx(), 0, 0xffffffff);
    EffectModule(0x3, 0x1000006, x + gm_uh_side_fx(), y, 0, 0, 0, 0, gm_uh_fx(), 0, 0xffffffff);   // v28: dust on
    EffectModule(0x3, 0x1000006, x - gm_uh_side_fx(), y, 0, 0, 0, 0, gm_uh_fx(), 0, 0xffffffff);   // both sides
    SoundModule(0x2710, 0x120);
    CameraModule(0x3, gm_uh_quake());
}

void gm_uh_wave_off()
{
    if (gm_vi(22))
    {
        AttackModule(0x2718, 0);
        AttackModule(0x2718, 0x1);
        gm_vs(22, 0.0f);
    }
}

// in the shockwave's area: its feet within gm_uh_area_x() across and gm_uh_area_lo() - gm_uh_area_hi() up of his
int gm_uh_in(int s)
{
    float dx;
    float dy;
    dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
    dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - PostureModuleF(0x2);
    return func_13(dx) <= gm_uh_area_x() && dy >= gm_uh_area_lo() && dy <= gm_uh_area_hi();
}

int gm_uh_stunned(int s)
{
    return WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0.5f;
}

// v28: hit: in hitstun, or in a damage status (Damage 0x45, DamageAir 0x46, DamageFly 0x47 / 0x48: the hit's own
// status comes before its hitstun count, which the game sets after the frame the hit is known; a shield's hitstop is
// not a hit)
int gm_uh_hurt(int s)
{
    float st;
    if (gm_uh_stunned(s))
    {
        return 0x1;
    }
    st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
    return st >= 69.0f && st <= 72.0f;
}

// the targets (in its area, hit: gm_uh_hurt). v28: every frame from move frame 2 until the pull starts (VAR_18 adds
// the new ones; v27 looked on move frame 2 only, before the game had set the hit's hitstun: nobody was a target in game,
// so nobody was pulled and the launch carried them away from the grab: README "GigaMac v28"); the first frame any is
// found (VAR_30 0 -> 1): only behind him, he turns round (PostureModule 1 / 2: the facing and the model; the leap and
// the grab box follow the facing)
void gm_uh_targets()
{
    int s;
    int tg;
    int ahead;
    int behind;
    float dx;
    s = 0;
    tg = gm_vi(18);
    ahead = 0;
    behind = 0;
    while (s < 0x8)
    {
        if ((tg & gm_pl_bit(s)) == 0 && gm_pl_other(s) && !gm_pl_ledge(s) && gm_uh_in(s) && gm_uh_hurt(s))
        {
            tg = tg | gm_pl_bit(s);
            dx = (WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1)) * PostureModuleF(0);
            if (dx >= 0.0f)
            {
                ahead = 0x1;
            }
            else
            {
                behind = 0x1;
            }
        }
        s += 1;
    }
    gm_vs(18, (float)tg);
    if (tg && gm_vi(30) == 0)
    {
        gm_vs(30, 1.0f);
        if (behind && !ahead)
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
    }
}

// v28 (gm_uh_hold_tg): the targets kept (every frame from their pick to the box's end, motion frame f): let go when
// gone, at the ledge or no longer hit; their hitstun topped up to the box's frames left + gm_uh_stun_pad() (the game's own hitstun
// for the hit comes after its hitlag and would end before the box: v27's 30 on move frame 2 was overwritten by it)
void gm_uh_hold_tg(float f)
{
    int s;
    int tg;
    float need;
    tg = gm_vi(18);
    need = gm_uh_grab_off() - f + gm_uh_stun_pad();
    s = 0;
    while (s < 0x8)
    {
        if (tg & gm_pl_bit(s))
        {
            if (!gm_pl_other(s) || gm_pl_ledge(s) || !gm_uh_hurt(s))
            {
                tg = tg & (0xff - gm_pl_bit(s));
            }
            else if (WorkModuleF(0, 0x0f000058 + 0x8 * s) < need)
            {
                WorkModule(0, need, 0x0f000058 + 0x8 * s);
            }
        }
        s += 1;
    }
    gm_vs(18, (float)tg);
}

// the suction (motion frame f): each target toward his grab point (where it will be after his move this frame: his
// speed added), there by gm_uh_pull_at() (1 / the frames left of the way a frame, v28: carried with his speed too, so
// it does not lag behind his leap and catch up in one big step), then held there; before the take-off
// the point gm_uh_hover_y() up (his grab point is under his floor then: the targets kept in the air, in front of him);
// facing him. Let go: out of hitstun, at the ledge, gone
void gm_uh_pull(float f)
{
    int s;
    int tg;
    float px;
    float py;
    float x;
    float y;
    float k;
    float vx;
    float vy;
    tg = gm_vi(18);
    vx = KineticModuleF(0, 0x1);
    vy = KineticModuleF(0x1, 0x1);
    px = PostureModuleF(0x1) + gm_uh_grab_x() * PostureModuleF(0) + vx;
    py = PostureModuleF(0x2) + gm_uh_grab_y() + vy;
    if (global18 == 0)
    {
        py = PostureModuleF(0x2) + gm_uh_hover_y();
        vy = 0.0f;
    }
    k = 1.0f;
    if (f < gm_uh_pull_at() - 1.0f)
    {
        k = 1.0f / (gm_uh_pull_at() - f);
    }
    s = 0;
    while (s < 0x8)
    {
        if (tg & gm_pl_bit(s))
        {
            if (!gm_pl_other(s) || gm_pl_ledge(s) || !gm_uh_hurt(s))
            {
                tg = tg & (0xff - gm_pl_bit(s));
            }
            else
            {
                x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
                y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
                WorkModule(0, x + (px - x) * k + vx * (1.0f - k), 0x0f000020 + 0x4 * s);
                WorkModule(0, y + (py - y) * k + vy * (1.0f - k), 0x0f000021 + 0x4 * s);
                if (PostureModuleF(0x1) >= x)
                {
                    WorkModule(0, (float)(s + 0x1), 0x0f0003ce);     // SLOT_FACE: + right (toward him)
                }
                else
                {
                    WorkModule(0, (float)(-(s + 0x1)), 0x0f0003ce);
                }
            }
        }
        s += 1;
    }
    gm_vs(18, (float)tg);
}

// the air squat's kinetics: FALL, no stick drift and no motion speed, his X speed braked, his fall stopped, a light
// gravity
void gm_uh_air_squat()
{
    KineticModule(0, 0x13);
    GroundModule(0x2710, 0x5);
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xc, 0x2);
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xc, 0);
    KineticModule(0x11, 0x3, KineticModuleF(0, 0x1), 0);
    KineticModule(0x10, 0x3, gm_uh_air_brake(), 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xf, 0x1, -gm_uh_air_g());
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    KineticModule(0x11, 0x1, 0.0f);
}

void gm_uh_ground()
{
    KineticModule(0, 0xf);
    func_20(0);
    GroundModule(0x2710, 0x2);
}

// 0x162's main (move frame 1)
void gm_uh_start()
{
    sv_set_mem(0x1, 0x3, 0x15f, gm_ss_throw_init); // the catch hold on the way into 0x15F (as 0x160's main)
    WorkModule(0x2711, 0x21000011);
    gm_vs(16, 0.0f);
    gm_vs(18, 0.0f);
    gm_vs(19, 1.0f);
    gm_vs(20, 0.0f);
    gm_vs(22, 0.0f);
    gm_vs(30, 0.0f);
    gm_vs(7, 0.0f);
    gm_ss_sit = global18;
    if (global18 == 0)
    {
        gm_vs(6, 1.0f);
        func_22(0x279, 0, 1.0f);
        gm_uh_ground();
        gm_uh_wave();
    }
    else
    {
        gm_vs(6, 0.0f);
        func_22(0x279, gm_uh_air_start(), 1.0f);
        gm_uh_air_squat();
    }
    func_78(gm_uh_loop);
}

// the take-off: the angle by the stick, the speed along it, the rising gravity; used this airtime
void gm_uh_leap()
{
    int k;
    float lr;
    float sx;
    float sy;
    float vx;
    float vy;
    lr = PostureModuleF(0);
    sx = global48 * lr;
    sy = ControlModuleF(0x1);
    k = 0;                                       // v28 (the user: "holding up for the high angle, forward, backward
    if (sy > gm_uh_stick() && sy >= func_13(sx)) // or no direction for the mid angle and down for the low angle"):
    {                                            // up past the tilt and at least as far as across: 60; down the same:
        k = 0x1;                                 // 32; anything else (forward, back, neutral, a shallow diagonal):
    }                                            // 45. Back never turns him. Read at the take-off (motion frame 14,
    else if (-sy > gm_uh_stick() && -sy >= func_13(sx))  // the squat's end), not at the input (v27: forward 32)
    {
        k = 0x2;
    }
    gm_vs(7, (float)gm_uh_ang(k));
    gm_vs(15, 1.0f);
    gm_vs(20, 1.0f);
    if (global18 == 0)                           // the take-off's dust (from the ground)
    {
        EffectModule(0x3, 0x1000006, PostureModuleF(0x1), PostureModuleF(0x2), 0, 0, 0, 0, 1.0f, 0, 0xffffffff);
    }
    func_20(0x2);
    gm_ss_sit = 0x2;
    GroundModule(0x2710, 0x5);
    KineticModule(0, 0x13);
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xc, 0x2);
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xc, 0);
    vx = gm_uh_lunge_x(k) / (float)gm_uh_lunge_n();
    vy = vx * gm_uh_sin(k) / gm_uh_cos(k) * (float)gm_uh_lunge_n() / (float)(gm_uh_lunge_n() - 1);
    KineticModule(0x11, 0x3, lr * vx, 0);
    KineticModule(0x10, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xf, 0x1, -vy / (float)gm_uh_lunge_n());
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    KineticModule(0x11, 0x1, vy);
}

// the lunge's end (v28.3; v27 - v28.2 the apex): X x gm_uh_keep(), his own gravity, his air control (energy 2) back
void gm_uh_apex()
{
    gm_vs(20, 2.0f);
    KineticModule(0x11, 0x3, KineticModuleF(0xa, 0x3) * gm_uh_keep(), 0);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xb, 0x2);
}

// the catch (the exe's flag 0x21000011 from the grab box): the nearest fighter in the capture; the others let go;
// -> 0x15F in the up special's mode
int gm_uh_catch()
{
    if (!WorkModule(0x10, 0x21000011))
    {
        return 0;
    }
    WorkModule(0x2711, 0x21000011);
    gm_ss_target = gm_ss_nearest(gm_uh_grab_x(), gm_uh_find_y());
    gm_vs(18, 0.0f);
    gm_vs(16, 1.0f);
    func_16(0x15f, 0);
    return 0x1;
}

// 0x162 every frame. 1: the status changed
int gm_uh_loop()
{
    float f;
    int t;
    int ph;
    t = gm_vi(19) + 0x1;
    gm_vs(19, (float)t);
    f = MotionModuleF(0x1);
    ph = gm_vi(20);
    if (gm_uh_catch())
    {
        return 0x1;
    }
    if (t >= 0x2 && gm_vi(6) && f < gm_uh_pull_from())    // v28: every frame until the pull (v27: move frame 2)
    {
        gm_uh_targets();
    }
    if (t >= 0x3)
    {
        gm_uh_wave_off();
    }
    if (global18 != gm_ss_sit)                 // (gm_ss_sit: the situation his kinetics were last set for)
    {
        if (ph > 0 && global18 == 0)
        {
            WorkModule(0, gm_uh_land_lag(), 0);   // a landing after the take-off (v28): LandingFallSpecial (0x19)
            func_16(0x19, 0);                     // gm_uh_land_lag() frames (work float 0: its length; its motion
            return 0x1;                           // 0x2D fitted to them, func_586) (v27: Landing 0x16)
        }
        if (global18 == 0)                        // the air squat lands / the ground squat's floor goes: the move
        {                                         // goes on
            gm_uh_ground();
        }
        else if (ph == 0)
        {
            gm_uh_air_squat();
        }
        gm_ss_sit = global18;
    }
    if (ph == 0 && f >= gm_uh_takeoff())
    {
        gm_uh_leap();
        ph = 0x1;
    }
    else if (ph == 0x1 && f >= gm_uh_grab_off())     // v28.3: the lunge's end (v27 - v28.2: the apex, vy <= 0)
    {
        gm_uh_apex();
        ph = 0x2;
    }
    if (gm_vi(18))
    {
        if (f >= gm_uh_grab_off())
        {
            gm_vs(18, 0.0f);                      // the box gone: let go
        }
        else
        {
            gm_uh_hold_tg(f);                      // v28: hitstun kept to the box's end
            if (f >= gm_uh_pull_from())
            {
                gm_uh_pull(f);
            }
        }
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    return 0;
}

// 0x162's end: the shockwave's boxes, the targets, his gravity and air control as Fall's
void gm_uh_end()
{
    gm_uh_wave_off();
    gm_vs(18, 0.0f);
    gm_vs(20, 0.0f);
    gm_vs(30, 0.0f);
    WorkModule(0x2711, 0x21000011);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    KineticModule(0xb, 0x2);
}

// ---- 0x15F in the up special's mode (VAR_16 1)
// the hold's air kinetics: no stick drift, the bounce, his gravity (x g) and max fall (x g)
void gm_uh_hold_air(float vx, float vy, float g)
{
    KineticModule(0, 0x13);
    func_20(0x2);
    GroundModule(0x2710, 0x5);
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xc, 0x2);
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xc, 0);
    KineticModule(0x11, 0x3, vx, 0);
    KineticModule(0x10, 0x3, 0, 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018) * g);
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019) * g);
    KineticModule(0x11, 0x1, vy);
}

// 0x15F's main: the hold. On the ground too (a catch before leaving it): the bounce takes him up, the landing finishes
void gm_uh_hold_start()
{
    func_2248();
    gm_ss_link = 0;
    gm_ss_ph = -3;
    gm_ss_act = 0;
    WorkModule(0x2711, 0x21000010);
    gm_ss_guard_set(0);
    WorkModule(0, 0.0f, 0x1000006);              // the victim's ThrownF at rate 0: held still
    gm_vs(21, 0.0f);
    gm_vs(23, 0.0f);
    func_22(0x275, 0, 1.0f);
    gm_uh_hold_air(PostureModuleF(0) * gm_uh_bounce_x(), gm_uh_bounce_y(), 1.0f);
    gm_ss_sit = 0x2;
    ControlModule(0x2714, 0x11, 0);
    func_78(gm_ss_throw_loop);
}

// the finisher (a landing in the hold): the ground's kinetics, SpecialAirHiStart's file (LandingAirLw): its game
// script releases, buries and launches
void gm_uh_finish_start()
{
    gm_vs(21, 1.0f);
    gm_vs(23, 0.0f);
    gm_ss_throw_ground();
    gm_ss_sit = 0;
    func_22(0x281, 0, 1.0f);
    if (gm_ss_target >= 0 && !gm_uh_victim_gone())   // v28.2: the victim's own inputs off to the launch (gm_uh_lock)
    {
        WorkModule(0, 1.0f, 0x0f000100 + 0x20 * (gm_ss_target + 0x3) + 0x15);
        gm_nvs(gm_uh_nv_lock(), 1.0f);
        gm_nvs(gm_uh_nv_air(), 0.0f);
    }
}

// the weak forward throw (v28: gm_uh_release() in the hold): SpecialAirLwHit's file (ThrowF); in the air his gravity and
// max fall x gm_uh_weak_g() and the up special given back (once an airtime)
void gm_uh_weak_start()
{
    float vy;
    gm_vs(21, 2.0f);
    gm_vs(23, 0.0f);
    func_22(0x291, 0, 1.0f);
    if (global18 == 0)
    {
        gm_ss_throw_ground();
        gm_ss_sit = 0;
        return;
    }
    vy = KineticModuleF(0x1, 0x1);
    if (vy < -WorkModuleF(0, 0x3000019) * gm_uh_weak_g())
    {
        vy = -WorkModuleF(0, 0x3000019) * gm_uh_weak_g();
    }
    gm_uh_hold_air(KineticModuleF(0xa, 0x3), vy, gm_uh_weak_g());
    gm_ss_sit = 0x2;
    if (gm_vi(17) == 0)
    {
        gm_vs(15, 0.0f);
        gm_vs(17, 1.0f);
    }
}

// v28 (the user: "make the input for the early up special release any attack button after falling"; v27: attack +
// forward 0.5): a fresh press (this frame's, not held) of attack (button 0: A, and the C-stick set to attack or smash:
// the input frame's 0x1), special (1: B) or smash (4: A+B smash, the C-stick smash's 0x20), once he falls (his Y speed
// under 0: past the bounce's peak). A press before it, or the up + B still held, doesn't
int gm_uh_release()
{
    if (KineticModuleF(0x1, 0x1) >= 0.0f)
    {
        return 0;
    }
    if (ControlModule(0x2710, 0) || ControlModule(0x2710, 0x1) || ControlModule(0x2710, 0x4))
    {
        return 0x1;
    }
    return 0;
}

// the victim (gm_ss_target's slot) KO'd
int gm_uh_victim_gone()
{
    float st;
    if (gm_ss_target < 0)
    {
        return 0;
    }
    st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (gm_ss_target + 0x3) + 0x2);
    return st == 177.0f || st == 178.0f;
}

// v28.2: New_Var slots (0x0F000380 + n: each object's own 64, docs/acmd-extra-commands.md "New_Var"; none of his were
// used) for the new state: VAR_0 - 31 are all taken and the globals 127 of 128
float gm_nv(int n) { return WorkModuleF(0, 0x0f000380 + n); }
void gm_nvs(int n, float v) { WorkModule(0, v + 0, 0x0f000380 + n); }

// v28.2 (the user: "increase the knockback of the final hit ... and make it more consistent", "Sometimes misses"): the
// finisher's victim held in the launch's reach until it lands. The causes found (tools/gigamac_uspecial_msc_test.py
// "A", README "GigaMac v28.2"): the release (Throw_Applier, 0 knockback) left it free to act at once (no hitstun: an
// air dodge's intangibility or a jump out of the bury's and the launch's reach; mashing out of the bury), and 14 ahead
// off a platform's or the stage's end there is no floor (no bury: the 270-degree hit spikes it down, under the launch
// box). Now from the finisher's start its own inputs are off (INPUT_OFF 1: no dodge, jump or mash; back to 0 after the
// launch's last frame or whenever the status ends), and from motion frame gm_uh_bury_at() to the launch's first
// (gm_uh_lock_last()) it is put gm_uh_bury_x() ahead of him every frame: on the floor under that point when there is
// one (its height, situation ground, ground collision 1: the bury lands), else at his feet' height in the air (its
// collision none: held there, spiked or not); buried (0xC2 / 0xC3) only its X (it stays in its floor). On the
// launch's frame not once it is in the launch's hitlag (its launch untouched). Timing by his motion frame: his MSC
// runs in hitlag too (v28's frame count ran on through the bury's and the launch's hitlag)
int gm_uh_nv_lock() { return 0; }            // New_Var 0: 1 while the victim's inputs are ours (set by the finisher)
int gm_uh_nv_air() { return 1; }             // New_Var 1: 1 while its collision is written none (no floor there)
int gm_uh_lock_last() { return 12; }         // the launch's first motion frame (LAUNCH_ON - 1)

void gm_uh_unlock()
{
    int s;
    s = gm_ss_target;
    if (gm_nv(gm_uh_nv_lock()) > 0.5f && s >= 0)
    {
        WorkModule(0, 0.0f, 0x0f000100 + 0x20 * (s + 0x3) + 0x15);         // its inputs back
        if (gm_nv(gm_uh_nv_air()) > 0.5f)
        {
            WorkModule(0, 5.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);       // its air collision back
        }
    }
    gm_nvs(gm_uh_nv_lock(), 0.0f);
    gm_nvs(gm_uh_nv_air(), 0.0f);
}

void gm_uh_lock(float lr)
{
    int s;
    float mf;
    float x;
    float y;
    float st;
    s = gm_ss_target;
    if (s < 0 || gm_nv(gm_uh_nv_lock()) < 0.5f)
    {
        return;
    }
    mf = MotionModuleF(0x1);
    if (gm_uh_victim_gone() || mf > (float)gm_uh_launch_last() + 0.5f)
    {
        gm_uh_unlock();
        return;
    }
    if (mf < (float)gm_uh_bury_at() - 0.5f || mf > (float)gm_uh_lock_last() + 0.5f)
    {
        return;
    }
    if (mf > (float)gm_uh_lock_last() - 0.5f && WorkModuleF(0, 0x0f000058 + 0x8 * s + 0x3) > 0.5f)
    {
        return;                                  // the launch landed: its hitlag, then its flight, untouched
    }
    x = PostureModuleF(0x1) + lr * gm_uh_bury_x();
    WorkModule(0, x, 0x0f000020 + 0x4 * s);
    st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
    if (st == 194.0f || st == 195.0f)
    {
        return;                                  // buried: in its floor
    }
    y = PostureModuleF(0x2);
    if (gm_dl_probe(x, y))
    {
        WorkModule(0, gm_v(13), 0x0f000021 + 0x4 * s);
        WorkModule(0, 0.0f, 0x0f000100 + 0x20 * (s + 0x3) + 0x16);        // situation ground
        WorkModule(0, 1.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);          // ground collision
        if (gm_nv(gm_uh_nv_air()) > 0.5f)
        {
            gm_nvs(gm_uh_nv_air(), 0.0f);
        }
    }
    else
    {
        WorkModule(0, y, 0x0f000021 + 0x4 * s);
        WorkModule(0, 0.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);          // no floor: none (held in the air)
        gm_nvs(gm_uh_nv_air(), 1.0f);
    }
}

// 0x15F every frame in the up special's mode. 1: the status changed
int gm_uh_hold_loop()
{
    int ph;
    int t;
    float lr;
    ph = gm_vi(21);
    t = gm_vi(23) + 0x1;
    gm_vs(23, (float)t);
    if (gm_ss_link == 0 && global9 >= 1.0f)
    {
        gm_ss_send();                            // the victim to Thrown (ThrownF, rate 0): no escape from here
    }
    lr = PostureModuleF(0);
    if (ph == 0)
    {
        if (gm_uh_victim_gone())
        {
            func_16(0xe, 0);
            return 0x1;
        }
        if (global18 == 0 && t > 0x1)
        {
            gm_uh_finish_start();
            return 0;
        }
        if (gm_ss_link && (gm_uh_release() || t >= gm_uh_hold_max()))   // v28.3: forced after gm_uh_hold_max()
        {
            gm_uh_weak_start();
            return 0;
        }
        if (MotionModule(0x2712))
        {
            func_22(0x275, gm_uh_hold_in(), 1.0f);   // the loop (v28: past the lead-in, frames 0 - 3)
        }
        return 0;
    }
    if (global18 != gm_ss_sit)                   // a landing / the ground going: the status stays
    {
        if (global18 == 0)
        {
            gm_ss_throw_ground();
        }
        else if (ph == 0x2)
        {
            gm_uh_hold_air(KineticModuleF(0xa, 0x3), KineticModuleF(0x1, 0x1), gm_uh_weak_g());
        }
        else
        {
            gm_uh_hold_air(KineticModuleF(0xa, 0x3), KineticModuleF(0x1, 0x1), 1.0f);
        }
        gm_ss_sit = global18;
    }
    // v28: the finisher's end lag over; v28.2 by its motion frame (v28 counted the status's frames, hitlag included:
    // the bury's and the launch's hitlag ate the end lag)
    if (ph == 0x1 && MotionModuleF(0x1) > (float)(gm_uh_launch_last() + gm_uh_end_lag()) + 0.5f)
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    if (ph == 0x1)
    {
        gm_uh_lock(lr);                          // v28.2: the victim held in the bury's and the launch's reach
    }
    if (MotionModule(0x2712))
    {
        if (global18 == 0)
        {
            func_16(0, 0);
        }
        else
        {
            func_16(0xe, 0);
        }
        return 0x1;
    }
    return 0;
}

// ===================================================================
// v15 (fighters/gigamac/README.md "GigaMac v15"): solid while walking. The user: "make it so Giga Mac is solid while
// walking, from the start of his stride. This means fighters can't pass through him"; "Rolls should be able to pass
// through him though". In Walk (0x1) and WalkBrake (0x2), from their first frame, every other fighter in his column
// (its feet from gm_sl_below() under his to gm_sl_h() over them) is kept gm_sl_w() from his centre on the side it was
// on before it touched him (the position variables: its X set by the game's set_pos): walking, dashing, running,
// launched, airborne fighters stop at him or are pushed ahead of him (no overlap); his own X is never moved by it.
// Where it can't be pushed (a wall, its floor's end ahead of him: a pushed fighter still inside the next frame, or the
// floor ending within the push ahead of him, GroundModule(0x2726), Wait's teeter check) he is held instead: nobody is
// pushed off a ledge (v10's rule). Passing through (gm_sl_passes): rolls (forward / back, tech, getup, trip, ledge),
// fighters held / thrown, on the ledge, KO'd / respawning, in the game's capture and scene statuses.
// ===================================================================
int gm_sl_right;    // bit s: player slot s + 1 was last on his right
int gm_sl_seen;     // bit s: its side known (seen clear of him in this walk)
int gm_sl_push;     // bit s: pushed last frame
float gm_sl_mx;     // his X at the end of the last frame's update

float gm_sl_w() { return 12.0f; }      // the X gap kept between his centre and another's (his half width 7.5 + 4.5)
float gm_sl_below() { return 6.0f; }   // his column: from this far under his feet
// v25 (the user: "make the height of Giga Mac's walk push/walling slightly shorter because it's reaching platforms
// above him"): 18 (v15 - v24: 30, his height 28.75 x 1.09 = 31.3, which took fighters standing on the common stages'
// platforms: their .lvd floors over the main one, Lylat Cruise's side platforms 21.1 (the stage rocks), Kalos' sword
// hilts 23.9, Battlefield 24.1, Duck Hunt's dog 24.6, Kalos / Dream Land / Pokemon Stadium 2 / Duck Hunt's bush 26.8 -
// 27.3); 3 under the lowest. It is the other's feet that are tested: anyone on his floor, standing, crouching or short,
// has them at his and stays solid; only a fighter in the air with its feet 18 - 30 over his now passes over his head.
// The game's own fighter push is untouched (this is the MSC's: gm_solid_update)
float gm_sl_h() { return 18.0f; }
float gm_sl_stuck() { return 0.5f; }   // a fighter pushed last frame this much deeper inside than his own advance: it
//                                        can't go (a wall) or presses on: he doesn't advance into it (never moved back
//                                        past last frame's X)
float gm_sl_foot() { return 4.0f; }    // a pushed fighter's centre stays this far short of its floor's end
float gm_sl_level() { return 2.0f; }   // on his floor: its feet within this of his (the ledge check's fighters)

// statuses that pass through him
int gm_sl_passes(int st)
{
    if (st == 0x20 || st == 0x21 || st == 0x55 || st == 0x65 || st == 0x88 || st == 0x89)
    {
        return 0x1; // rolls: EscapeF / EscapeB, the getup roll, the tech roll, the trip rolls
    }
    if (st >= 0x3f && st <= 0x44)
    {
        return 0x1; // held / thrown (CapturePulled ... Thrown)
    }
    if (st >= 0x72 && st <= 0x7a)
    {
        return 0x1; // the ledge: its catch, hang, getups, the ledge roll (0x77), jumps
    }
    if (st >= 0xb1 && st < 0x152 && st != 0x14d && st != 0x14e)
    {
        return 0x1; // KO, respawn, footstools, captures, items' / Final Smashes' scenes, entry (a taunt is solid)
    }
    return 0;
}

int gm_sl_bit(int m, int b, int on)
{
    if (on && (m & b) == 0)
    {
        return m + b;
    }
    if (!on && (m & b) != 0)
    {
        return m - b;
    }
    return m;
}

// the distance ahead of him (his facing) to his floor's end, up to d (d: no end within it): Wait's teeter check
// (GroundModule(0x2726, distance): 1 if the floor ends within it), halved 8 times
float gm_sl_edge(float d)
{
    float lo;
    float hi;
    float m;
    int i;
    lo = 0.0f;
    hi = d;
    i = 0;
    while (i < 0x8)
    {
        m = (lo + hi) * 0.5f;
        if (GroundModule(0x2726, m) == 0x1)
        {
            hi = m;
        }
        else
        {
            lo = m;
        }
        i += 1;
    }
    return lo;
}

// every frame (func_82)
void gm_solid_update()
{
    int s;
    int b;
    int side;
    int ledge;
    float st;
    float mx;
    float my;
    float ox;
    float oy;
    float dx;
    float dy;
    float w;
    float in;
    float a;
    float r;
    float t;
    float lim;
    if (global4 != 0x1 && global4 != 0x2 && !gm_sl_jab()) // v27: the jab too
    {
        gm_sl_seen = 0;
        gm_sl_push = 0;
        gm_sl_mx = PostureModuleF(0x1);
        return;
    }
    mx = PostureModuleF(0x1);
    my = PostureModuleF(0x2);
    w = gm_sl_w();
    s = 0;
    while (s < 0x8)
    {
        b = 1 << s;
        ox = WorkModuleF(0, 0x0f000020 + 0x4 * s);
        oy = WorkModuleF(0, 0x0f000021 + 0x4 * s);
        st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
        dx = ox - mx;
        dy = oy - my;
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0.0f || (ox == mx && oy == my) || gm_sl_passes((int)st) ||
            dy < -gm_sl_below() || dy > gm_sl_h())
        {
            // not there, himself, passing through, or out of his column: its side as it is now
            gm_sl_seen = gm_sl_bit(gm_sl_seen, b, 0x1);
            gm_sl_right = gm_sl_bit(gm_sl_right, b, dx > 0.0f);
            gm_sl_push = gm_sl_bit(gm_sl_push, b, 0);
        }
        else
        {
            if ((gm_sl_seen & b) == 0)
            {
                // first seen already touching him (the walk's first frame): the side it is on (in front if level)
                gm_sl_seen = gm_sl_bit(gm_sl_seen, b, 0x1);
                gm_sl_right = gm_sl_bit(gm_sl_right, b, dx > 0.0f || (dx == 0.0f && PostureModuleF(0) > 0.0f));
            }
            side = -1;
            if (gm_sl_right & b)
            {
                side = 0x1;
            }
            in = w - (float)side * dx;
            if (in <= 0.0f)
            {
                gm_sl_right = gm_sl_bit(gm_sl_right, b, dx > 0.0f);
                gm_sl_push = gm_sl_bit(gm_sl_push, b, 0);
            }
            else
            {
                // its floor's end ahead of him, within the push (a fighter on his floor, in front): pushed only to
                // gm_sl_foot() short of it (lim: the farthest from his centre), never off
                ledge = 0;
                lim = w;
                if ((float)side * PostureModuleF(0) > 0.0f && func_13(dy) <= gm_sl_level() &&
                    GroundModule(0x2726, w + gm_sl_foot()) == 0x1)
                {
                    lim = gm_sl_edge(w + gm_sl_foot()) - gm_sl_foot();
                    ledge = 0x1;
                }
                // it can't be pushed clear (a wall: pushed last frame and now deeper inside than his own advance since
                // then; it presses on into him; the floor's end): he doesn't advance into it this frame (moved back by at
                // most his own advance since last frame: never pushed back)
                a = (float)side * (mx - gm_sl_mx);
                if (a < 0.0f)
                {
                    a = 0.0f;
                }
                // v28.4: in the jab his own advance (Jab 3's travel, his step) never shoves anyone: held as at a wall
                if (((gm_sl_push & b) != 0 && in - a > gm_sl_stuck()) || (ledge && lim < w) || (gm_sl_jab() && a > 0.0f))
                {
                    r = in;
                    if (a < r)
                    {
                        r = a;
                    }
                    if (r > 0.0f)
                    {
                        mx = mx - (float)side * r;
                        lim = lim + r;
                        WorkModule(0, mx, 0x0f000000);
                    }
                }
                t = w;
                if (t > lim)
                {
                    t = lim;
                }
                // never pulled towards him (one already nearer its floor's end than the limit stays where it is)
                if (t < (float)side * (ox - mx))
                {
                    t = (float)side * (ox - mx);
                }
                if (t < 0.0f)
                {
                    t = 0.0f;
                }
                WorkModule(0, mx + (float)side * t, 0x0f000020 + 0x4 * s);
                gm_sl_push = gm_sl_bit(gm_sl_push, b, 0x1);
            }
        }
        s += 1;
    }
    gm_sl_mx = mx;
}


// ===================================================================
// GigaMac v18 (fighters/gigamac/README.md "GigaMac v18"): the neutral special is a Flash Fist (Jiren's, DBFZ): no
// charge and no release. The charge animation (SpecialNStart / SpecialAirNStart, 0x157) plays as the startup and the
// punch (SpecialNDash / SpecialAirNDash, 0x15B) comes out on its own: on move frame 23 the fist's pull boxes (no
// damage: windboxes that move a fighter above / below the line onto it, Part 1), on move frame 24 the line (Part 0, id
// 0: from his front to 1101 units ahead, past any blast zone; half its length on frame 24, all of it on 25 - 27), gone
// on 28, then 60 frames of recovery (v21; v18: 30) (the motion's rest played at gm_ns_rate()). The same on the ground and in the air.
// From move frame 4 to the recovery's frame 15 the body boxes (Part 2, ids 3 - 7: hit nothing, meet only hitboxes) are
// out: the executable (tools/gigamac_nspec_cave.py) makes a projectile that meets them or the line lose the clank
// (removed by the game's own clank loss) and shows the guard mark on the body; the line wins every clank. The game
// scripts of 0x239 / 0x24D have no hitboxes any more (tools/gigamac_neutral_special.py): every box is made here.
// Times are move frames: frame 1 is SpecialN's (the B press), 0x157's main runs at its end.
// ===================================================================
int gm_ns_ph;     // 0x15B: 0 nothing out yet, 1 the pull boxes, 2 the line (half), 3 the line (full), 4 gone
int gm_ns_body;   // 1 while the body boxes are out
int gm_ns_gstate; // the air's gravity: 0 the startup's (lighter), 1 the stall (from the release), 2 the gentle fall
int gm_ns_stall_t; // the stall's frames left
int gm_ns_fl_t;   // the flash (white / blue) after the line connects: its loop frames so far (-1: no connection yet)
int gm_ns_beam;   // v21: 1 once gm_ns_fx has drawn the beam (it emits for 111 frames: gm_ns_beam_end fades it)
int gm_ns_slash;  // v22: 1 once gm_ns_fx has drawn the slash (gm_ns_slash_end ends it with the beam)

float gm_ns_go() { return 19.0f; }        // 0x157's motion frame (its loop's read) that starts the punch: move frame 21
float gm_ns_pull_f() { return 1.0f; }      // 0x15B's motion frame read on move frame 23: the pull boxes (that frame only)
float gm_ns_line_f() { return 2.0f; }      // move frame 24: the line, half its length (25 - 27: all of it)
float gm_ns_off_f() { return 6.0f; }       // move frame 28: the line gone; the recovery's rate from here
float gm_ns_end_f() { return 49.0f; }      // the end (SpecialNDash's last frame): read on move frame 87, actionable 88
// v21 (the user: "double Giga Mac's recovery on neutral special"): 60 frames of recovery (28 - 87; v18 - v20: 30, at
// 1.4838): (49 - 6) / 59 = 0.72881 (+ a margin: 59 steps reach 49.01, 58 only 48.28)
float gm_ns_rate() { return 0.729f; }
float gm_ns_body_on() { return 2.0f; }     // 0x157's motion frame read on move frame 4: the body boxes out
// the body boxes gone at the same point of the recovery as v18's (its frame 16 of 30): frame 32 of 60, move frame 59
// (6 + 30.5 x the rate: 31 steps reach 28.60, 30 only 27.87)
float gm_ns_body_off() { return 28.25f; }
// the line: 17 %, 48 degrees, KBG 75, BKB 80 (README: ~110 at 0 % and ~170 at 60 % on a 100-weight fighter),
// hitlag x2 (23 frames of hitstop), SDI 0, Clang 1 (the exe: it wins every clank), shield damage 0 (17 x 1.19 = 20.2
// shield HP of 50: 2 / 5; exactly 2 / 5 would need -0.19, and it is never negative)
float gm_ns_dmg() { return 17.0f; }
int gm_ns_ang() { return 48; }
int gm_ns_kbg() { return 75; }
int gm_ns_bkb() { return 80; }
float gm_ns_hitlag() { return 2.0f; }
float gm_ns_r() { return 6.0f; }          // its radius (model units, x 1.09 in game: 6.5)
float gm_ns_z0() { return 8.0f; }         // from his front (bone 0's Z)
float gm_ns_z1() { return 1010.0f; }      // to 1101 game units ahead (the farthest blast zone from a stage: 1057)
// its height above bone 0: the fist's on the ground (SpecialNDash frames 3 - 10: RHandN 8.8 - 9.8); in the air the
// fist is 8.8 - 9.8 above the model's origin and TransN 6.2 - 7.4: 5.5 is inside the line's radius either way
float gm_ns_y()
{
    if (global18 == 0)
    {
        return 9.2f;
    }
    return 5.5f;
}
// the pull: windboxes (no damage / hitstun / hitlag, flinchless) above (270) and, in the air, below (90) the line at
// the fist: a fighter in them moves ~2.5 a frame onto the line before it goes (README: the reach checked)
float gm_ns_pull_dy() { return 8.5f; }
float gm_ns_pull_r() { return 4.6f; }
float gm_ns_pull_z0() { return 10.0f; }
float gm_ns_pull_z1() { return 28.0f; }
int gm_ns_pull_kb() { return 90; }        // weight-based set knockback (KBG 100): 82 on a 100-weight fighter
// the punch's own movement: barely forward (0.5, braking 0.05 a frame: ~2.8 units), not the charge's lunge
float gm_ns_v() { return 0.5f; }
float gm_ns_brake() { return 0.05f; }
// the air (the user's v18 addition): the startup (and the punch to its release) at gm_ns_grav_mul() of his gravity;
// at the release (the line's first frame) his vertical speed stops and stays 0 for gm_ns_stall() frames (24 - 31), then
// a gentle fall (the side special throw's: gravity gm_ns_fall_acc(), at most gm_ns_fall() a frame) to the move's end;
// his own gravity again whatever ends it (gm_ns_end)
float gm_ns_grav_mul() { return 0.75f; }
int gm_ns_stall() { return 8; }
float gm_ns_fall_acc() { return 0.025f; }
float gm_ns_fall() { return 0.6f; }
// the line connecting (a hit or a shield: AttackModule 0x2727 mask 6, read the loop after the collision) flashes it and
// his arm's outline white / blue: gm_ns_flash_n() loop frames, a colour every gm_ns_flash_every() (white first, blue
// last), then redrawn blue every 4 frames while the line is out; each connection (a hit or a shield) also plays
// gm_ns_hit_se() once (each new connection: the flag cleared after it is read)
int gm_ns_flash_n() { return 12; }
int gm_ns_flash_every() { return 2; }
int gm_ns_hit_se() { return 0x82b002c; }   // snd_se_LittlemacG_KOgeuge_Burst (his bank: the KO meter's full burst)
// v19: the screen shake (the user: "screen shake for a few frames on neutral special's punch", "stronger on hit"):
// one-shot camera quakes (docs/native-notes.md "Camera quakes": kinds 2 - 7 are camera animations that end by
// themselves; only the strongest running one shows): gm_ns_quake() at the release (the line's first frame, every use),
// gm_ns_quake_hit() and the rumble gm_ns_rumble() when the line hits a fighter (a hurtbox: AttackModule 0x2727 mask 2,
// read with the flash; not a shield), once each connection
int gm_ns_quake() { return 4; }        // quake_camera "m"
int gm_ns_quake_hit() { return 6; }    // quake_camera "xl" (Arceus's; the side special's spike: 7, the POW Block's)
int gm_ns_rumble() { return 0x12; }    // the strong rumble (the side special's spike's)
// a shield the line hits: this much shield stun after its hitlag (17 % gives 13: x ~2.3) and a slight slide
int gm_ns_stun() { return 30; }
float gm_ns_push_d() { return 6.0f; }

// 0x157's / 0x15B's main
void gm_ns_begin()
{
    gm_ns_ph = 0;
    gm_ns_gstate = 0;
    gm_ns_stall_t = 0;
    gm_ns_fl_t = -1;
    WorkModule(0, 1.0f, 0x1000006); // the punch's sound script: the strong punch (a full charge's)
}

void gm_ns_bbox(int id, int bone, float r, float x, float y, float z, float x2, float y2, float z2)
{
    // Part 2, no damage, HitBits 0 (no target), Clang 1 (meets hitboxes only), not shieldable / reflectable /
    // absorbable, no hitlag / graphic, flinchless
    AttackModule(0x272c, id, 0x2, bone, 0.0f, 0, 0, 0, 0, r, x, y, z, 0, 0.0f, 0.0f, 0.0f, 0x1, 0, 0, 0, 0, 0x3, 0, 0,
                 0, 0, 0xf, 0, 0, 0, 0, 0, 0, 0, 0x3, 0, 0, 0x1, 0x1, 0x1, x2, y2, z2);
}

// his body (SpecialNStart / SpecialNDash / the air ones: main.pac + model.vbn, README): HipN, BustN, HeadN, the
// punching arm (RArmJ: the vanilla punch's capsule) and the guarding hand (LHandN). Joint ids: model.jtb table 0
void gm_ns_body_boxes()
{
    gm_ns_bbox(0x3, 0x3, 10.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.01f, 0.0f);
    gm_ns_bbox(0x4, 0xd, 10.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.01f, 0.0f);
    gm_ns_bbox(0x5, 0x13, 8.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.01f, 0.0f);
    gm_ns_bbox(0x6, 0x16, 5.0f, 8.0f, 0.0f, 0.0f, -17.0f, 0.0f, 0.0f);
    gm_ns_bbox(0x7, 0x11, 5.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.01f, 0.0f);
    gm_ns_body = 0x1;
}

void gm_ns_body_off_now()
{
    if (gm_ns_body)
    {
        AttackModule(0x2718, 0x3);
        AttackModule(0x2718, 0x4);
        AttackModule(0x2718, 0x5);
        AttackModule(0x2718, 0x6);
        AttackModule(0x2718, 0x7);
        gm_ns_body = 0;
    }
}

// the line, k of its length out (0.5 on its first frame, then 1)
void gm_ns_line(float k)
{
    float y;
    float z1;
    y = gm_ns_y();
    z1 = gm_ns_z0() + (gm_ns_z1() - gm_ns_z0()) * k;
    AttackModule(0x272c, 0, 0, 0, gm_ns_dmg(), gm_ns_ang(), gm_ns_kbg(), 0, gm_ns_bkb(), gm_ns_r(), 0.0f, y, gm_ns_z0(),
                 0, 0.0f, gm_ns_hitlag(), 0.0f, 0x1, 0, 0, 0x2, 0x1, 0x3, 0x1, 0x4, 0x3f, 0, 0xf, 0, 0x1, 0, 0, 0, 0, 0,
                 0x3, 0x1, 0, 0, 0, 0, 0.0f, y, z1);
}

void gm_ns_pull1(int id, int ang, int ga, float dy)
{
    float y;
    y = gm_ns_y() + dy;
    AttackModule(0x272c, id, 0x1, 0, 0.0f, ang, 100, gm_ns_pull_kb(), 0, gm_ns_pull_r(), 0.0f, y, gm_ns_pull_z0(), 0,
                 0.0f, 1.0f, 0.0f, 0, 0, 0, 0, 0, ga, 0, 0xd, 0x3f, 0, 0xf, 0, 0, 0, 0, 0, 0, 0, 0x3, 0, 0, 0x1, 0x1,
                 0x1, 0.0f, y, gm_ns_pull_z1());
}

// the pull boxes: above the line (down, 270; on the ground only fighters in the air: one on the ground is in the
// line already) and in the air below it too (up, 90)
void gm_ns_pull()
{
    if (global18 == 0)
    {
        gm_ns_pull1(0x1, 270, 0x2, gm_ns_pull_dy());
    }
    else
    {
        gm_ns_pull1(0x1, 270, 0x3, gm_ns_pull_dy());
        gm_ns_pull1(0x2, 90, 0x3, -gm_ns_pull_dy());
    }
}

// the shields the line hits (gm_bomb_track: guard damage, in hitlag, ahead of him within the line's reach, on its
// level): gm_ns_stun() frames of stun and gm_ns_push_d() of slide each
void gm_ns_shield_start()
{
    gm_bomb_mask = 0;
    gm_bomb_mwin = 0x4;
    gm_bomb_lr = PostureModuleF(0);
    gm_bomb_wz = 0.0f;
    gm_bomb_cx = PostureModuleF(0x1);
    gm_bomb_ey = PostureModuleF(0x2) + gm_ns_y() * gm_bomb_scale() - 10.0f;
    gm_bomb_reach = gm_ns_z1() * gm_bomb_scale();
    gm_bomb_tst = gm_ns_stun();
    gm_bomb_tpd = gm_ns_push_d();
}

// the line's and the arm outline's effects drawn again in white or blue (tools/gigamac_neutral_special.py's: the line's
// 16 particles on bone 0, the arm's line particle on RShoulderJ / RArmJ along each bone, the glow on RHandN): the old
// ones ended at once, the new ones plain bone requests (EffectModule 0x272C: the colour's; not following, so they play
// in the hitlag). v19: only the part of the line that is out: its gm_ns_fx_half() nearest particles while the line
// hitbox is half its length (gm_ns_ph 2: the effect script puts the rest out with the full length), all 16 after
int gm_ns_fx_half() { return 8; }
// v21 (the user: "add a straight blue line in the middle of the neutral special effect"): the beam down the line's
// middle, common PtcCommonDragoonAttack (tools/gigamac_neutral_special.py BEAM_*: 8 at size 0.6 from Z 144 every 130,
// the near 4 while the line is half out), white or its own blue (70, 150, 480) with the line's
int gm_ns_beam_fx() { return 0x1000070; }
int gm_ns_beam_half() { return 4; }
// v22 (the user: "add a blue slash effect at the center of the line effect that travels with the line"): the slash down
// the line's centre, common PtcCommonAttackLineB (tools/gigamac_neutral_special.py SLASH_*: 13 pieces unturned, sizes
// 2 / 3 / 4 at Z 38 / 85 / 155, then size 5 every 90 from 245; the near 7 while the line is half out), white or its
// own blue (90, 170, 560) with the line's
int gm_ns_slash_fx() { return 0x1000092; }
int gm_ns_slash_n() { return 13; }
int gm_ns_slash_half() { return 7; }
float gm_ns_slash_z(int i)
{
    if (i == 0)
    {
        return 38.0f;
    }
    if (i == 0x1)
    {
        return 85.0f;
    }
    if (i == 0x2)
    {
        return 155.0f;
    }
    return 245.0f + 90.0f * (float)(i - 0x3);
}
float gm_ns_slash_size(int i)
{
    if (i < 0x3)
    {
        return 2.0f + (float)i;
    }
    return 5.0f;
}

void gm_ns_fx(int white)
{
    float y;
    float r;
    float g;
    float b;
    int i;
    int n;
    int nb;
    int ns;
    float bb;
    y = gm_ns_y();
    n = 0x10;
    nb = 0x8;
    ns = gm_ns_slash_n();
    if (gm_ns_ph == 0x2)
    {
        n = gm_ns_fx_half();
        nb = gm_ns_beam_half();
        ns = gm_ns_slash_half();
    }
    r = 40.0f;
    g = 120.0f;
    b = 380.0f;
    bb = 480.0f;
    if (white)
    {
        r = 280.0f;
        g = 280.0f;
        b = 340.0f;
        bb = 340.0f;
    }
    EffectModule(0x2723, 0x3290001, 0x1, 0x1);
    EffectModule(0x2723, 0x3290002, 0x1, 0x1);
    EffectModule(0x2723, gm_ns_beam_fx(), 0x1, 0x1);
    EffectModule(0x2723, gm_ns_slash_fx(), 0x1, 0x1);
    i = 0;
    while (i < n)
    {
        EffectModule(0x272c, 0x3290001, 0, 0.0f, y, 40.0f + 70.0f * (float)i, 0.0f, 0.0f, 0.0f, 2.0f, 0.0f, 0.0f, 0.0f,
                     0.0f, 0.0f, 0.0f, 0x1, r, g, b);
        i += 1;
    }
    i = 0;
    while (i < nb)
    {
        if (white)
        {
            EffectModule(0x272c, gm_ns_beam_fx(), 0, 0.0f, y, 144.0f + 130.0f * (float)i, 0.0f, 0.0f, 0.0f, 0.6f, 0.0f,
                         0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, r, g, bb);
        }
        else
        {
            EffectModule(0x272c, gm_ns_beam_fx(), 0, 0.0f, y, 144.0f + 130.0f * (float)i, 0.0f, 0.0f, 0.0f, 0.6f, 0.0f,
                         0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, 70.0f, 150.0f, bb);
        }
        i += 1;
    }
    gm_ns_beam = 0x1;
    i = 0;
    while (i < ns)
    {
        if (white)
        {
            EffectModule(0x272c, gm_ns_slash_fx(), 0, 0.0f, y, gm_ns_slash_z(i), 0.0f, 0.0f, 0.0f, gm_ns_slash_size(i),
                         0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, r, g, b);
        }
        else
        {
            EffectModule(0x272c, gm_ns_slash_fx(), 0, 0.0f, y, gm_ns_slash_z(i), 0.0f, 0.0f, 0.0f, gm_ns_slash_size(i),
                         0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0x1, 90.0f, 170.0f, 560.0f);
        }
        i += 1;
    }
    gm_ns_slash = 0x1;
    EffectModule(0x272c, 0x3290001, 0x15, 3.5f, 0.0f, 0.0f, 0.0f, 90.0f, 0.0f, 0.25f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                 0x1, r, g, b);
    EffectModule(0x272c, 0x3290001, 0x16, 2.8f, 0.0f, 0.0f, 0.0f, 90.0f, 0.0f, 0.22f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                 0x1, r, g, b);
    EffectModule(0x272c, 0x3290002, 0x17, 2.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.8f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                 0x1, r, g, b);
}

// v22: the slash (each piece emits once, its particles live 6 frames: it ends by itself) ended as the beam is, by kind
// (emission stopped, its particles play out): the MSC's once the flash's redraws are over (gm_ns_slash), and at the
// punch's end, whatever ends it, once the line has come out (any: the effect script's pieces too)
void gm_ns_slash_end(int any)
{
    if (gm_ns_slash || any)
    {
        EffectModule(0x2723, gm_ns_slash_fx(), 0, 0);
        gm_ns_slash = 0;
    }
}

// v21: the beam the flash redrew (it emits for 111 frames): faded (emission stops, its particles play out) once the
// line is gone and the flash's redraws are over, or at the move's end
void gm_ns_beam_end()
{
    if (gm_ns_beam)
    {
        EffectModule(0x2723, gm_ns_beam_fx(), 0, 0);
        gm_ns_beam = 0;
    }
}

// 0x15B's loop: a connection of the line (out in the last collision: phase 2 / 3 when the loop began) starts the
// flash (and on a hit the sound); the flash's frames. v19: the line grown to its full length this loop (2 -> 3: the
// motion held at its half-length frame, e.g. through a hitstop, then moving on) while the flash or its blue redraws go
// on: drawn again at once in the colour of the moment, all of it (the effect script's far half replaced)
void gm_ns_flash(int was)
{
    int grew;
    grew = was == 0x2 && gm_ns_ph == 0x3;
    if ((was == 0x2 || was == 0x3) && AttackModule(0x2727, 0x6))
    {
        if (AttackModule(0x2727, 0x2))
        {
            CameraModule(0x3, gm_ns_quake_hit()); // v19: a hit (not a shield): the stronger shake, over the release's
            ControlModule(0x2714, gm_ns_rumble(), 0);
        }
        SoundModule(0x2710, gm_ns_hit_se()); // a hit or a shield (the user: "also play the sound when it's shielded")
        AttackModule(0x2724);
        gm_ns_fl_t = 0;
    }
    if (gm_ns_fl_t < 0)
    {
        return;
    }
    if (gm_ns_fl_t < gm_ns_flash_n())
    {
        if (gm_ns_fl_t % gm_ns_flash_every() == 0 || grew)
        {
            gm_ns_fx((gm_ns_fl_t / gm_ns_flash_every()) % 0x2 == 0);
        }
    }
    else if ((gm_ns_ph == 0x2 || gm_ns_ph == 0x3) && ((gm_ns_fl_t - gm_ns_flash_n()) % 0x4 == 0x2 || grew))
    {
        gm_ns_fx(0);
    }
    gm_ns_fl_t += 1;
}

// the air's gravity for the stage he's at (gm_ns_gstate); nothing on the ground (a landing turns gravity off there), nor
// out of the air run (gm_ar_air(): the move is the ground's, on the air run's own vertical curve, as every move out of
// it: gm_ar_apply sets that gravity every frame)
void gm_ns_grav()
{
    if (global18 == 0 || gm_ar_air())
    {
        return;
    }
    if (gm_ns_gstate == 0)
    {
        KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018) * gm_ns_grav_mul());
        KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    }
    else if (gm_ns_gstate == 0x1)
    {
        KineticModule(0x11, 0x1, 0.0f);
        KineticModule(0xf, 0x1, 0.0f);
    }
    else
    {
        KineticModule(0xf, 0x1, -gm_ns_fall_acc());
        KineticModule(0x15, 0x1, gm_ns_fall());
    }
}

// 0x157's loop (the startup): the body boxes, then the punch
int gm_ns_charge()
{
    float f;
    f = MotionModuleF(0x1);
    WorkModule(0, 1.0f, 0x1000006);
    if (gm_ns_body == 0 && f >= gm_ns_body_on())
    {
        gm_ns_body_boxes();
    }
    if (f >= gm_ns_go())
    {
        return 0x1;
    }
    return 0;
}

// 0x15B's loop: the pull, the line, the recovery's rate, the body boxes' end
void gm_ns_punch()
{
    float f;
    int was;
    f = MotionModuleF(0x1);
    was = gm_ns_ph;
    if (gm_ns_gstate == 0x1)
    {
        gm_ns_stall_t -= 1;
        if (gm_ns_stall_t <= 0)
        {
            gm_ns_gstate = 0x2;
            gm_ns_grav();
        }
    }
    if (gm_ns_ph == 0 && f >= gm_ns_pull_f())
    {
        gm_ns_pull();
        gm_ns_ph = 0x1;
    }
    if (gm_ns_ph == 0x1 && f >= gm_ns_line_f())
    {
        AttackModule(0x2718, 0x1);
        AttackModule(0x2718, 0x2);
        AttackModule(0x2724); // the pull's hits don't count as the line's
        gm_ns_line(0.5f);
        gm_ns_shield_start();
        CameraModule(0x3, gm_ns_quake()); // v19: the punch's shake, hit or whiff
        gm_ns_ph = 0x2;
        gm_ns_gstate = 0x1; // the air stall from the release
        gm_ns_stall_t = gm_ns_stall();
        gm_ns_grav();
    }
    else if (gm_ns_ph == 0x2 && f >= gm_ns_line_f() + 1.0f)
    {
        gm_ns_line(1.0f);
        gm_ns_ph = 0x3;
    }
    else if (gm_ns_ph == 0x3 && f >= gm_ns_off_f())
    {
        AttackModule(0x2718, 0);
        MotionModule(0x4, gm_ns_rate());
        gm_ns_ph = 0x4;
    }
    if (gm_ns_ph == 0x2 || gm_ns_ph == 0x3)
    {
        gm_bomb_mwin = 0x4; // the shields it hits are looked for until 4 of his frames after it goes
    }
    if (gm_ns_body && f >= gm_ns_body_off())
    {
        gm_ns_body_off_now();
    }
    gm_ns_flash(was);
    if (gm_ns_ph == 0x4 && gm_ns_fl_t >= gm_ns_flash_n())
    {
        gm_ns_beam_end(); // v21: the flash's redraws over after the line: its beam fades
        gm_ns_slash_end(0); // v22: and the slash
    }
}

// the motion's rate after a landing / leaving the ground re-motions it (func_24)
void gm_ns_rate_again()
{
    if (gm_ns_ph == 0x4)
    {
        MotionModule(0x4, gm_ns_rate());
    }
    else
    {
        MotionModule(0x4, 1.0f);
    }
}

// v24 (the user: "neutral special's effects persist when Giga Mac is hit during the move"): no generic fighter code
// ends a status's effects (docs/native-notes.md "EffectModule"), and the scripts' Terminate_Graphic_Effects only run
// if the motion gets to them. Interrupted (any status but the startup's own punch, or the punch's before its end
// frame), every effect the move's scripts or the MSC put out is ended at once by kind (0x2723 (id, 1, 1): the set and
// its particles gone), and its scripts' sounds stopped (0x2714). The effects: Little Mac's Straight (0x3290000), the
// line / the arm's outline (PtcLittlemacStraight 0x3290001), the charge on the fist / the outline's hand
// (PtcLittlemacStraightHold 0x3290002), the shockwave cone (0x1000001), the wind (0x10000B0), the beam (0x1000070),
// the slash (0x1000092), the dash smoke and dust (0x1000009, 0x100008C). The sounds: the startup's (0x82B001D) and the
// punch's (0x82B001F / 0x82B0020); the hit's burst (0x82B002C) plays out (the hit's own sound), the quakes and the
// rumble are one-shot (the MSC camera handler has no quake stop)
void gm_ns_cut()
{
    EffectModule(0x2723, 0x3290000, 0x1, 0x1);
    EffectModule(0x2723, 0x3290001, 0x1, 0x1);
    EffectModule(0x2723, 0x3290002, 0x1, 0x1);
    EffectModule(0x2723, 0x1000001, 0x1, 0x1);
    EffectModule(0x2723, 0x10000b0, 0x1, 0x1);
    EffectModule(0x2723, gm_ns_beam_fx(), 0x1, 0x1);
    EffectModule(0x2723, gm_ns_slash_fx(), 0x1, 0x1);
    EffectModule(0x2723, 0x1000009, 0x1, 0x1);
    EffectModule(0x2723, 0x100008c, 0x1, 0x1);
    SoundModule(0x2714, 0x82b001d);
    SoundModule(0x2714, 0x82b001f);
    SoundModule(0x2714, 0x82b0020);
    gm_ns_beam = 0;
    gm_ns_slash = 0;
}

// 0x157's / 0x15B's end: whatever comes next, nothing of the move stays out (v24: cut: interrupted, gm_ns_cut)
void gm_ns_end(int keep_body, int cut)
{
    if (keep_body == 0)
    {
        gm_ns_body_off_now();
    }
    if (gm_ns_ph >= 0x1 && gm_ns_ph <= 0x3)
    {
        AttackModule(0x2718, 0);
        AttackModule(0x2718, 0x1);
        AttackModule(0x2718, 0x2);
    }
    if (cut)
    {
        gm_ns_cut(); // v24
    }
    else
    {
        gm_ns_beam_end();
        gm_ns_slash_end(gm_ns_ph >= 0x2); // v22: the slash ended once the line has come out
    }
    gm_ns_ph = 0;
    gm_ns_gstate = 0;
    // his own gravity again (0x15B's main puts the startup's back when it follows)
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
}

// ===================================================================
// GigaMac v19: the neutral air used again in a row (README "GigaMac v19"; the user: "speed up every time its used in a
// row without doing any other action without landing"). AttackAir (0x34) playing the nair (motion 0x68, func_310) right
// after a nair -- out of its ENABLE_CANCEL window (game attackairn, ACMD frame 3), or out of the Fall its end gave
// (Fall after Fall too: no action) -- plays at gm_nr_step() ^ n of its rate, n the nairs before it in the row, at most
// gm_nr_max(). Any other status starts the row again: a landing (LandingAttackAir / Landing), a jump, another aerial
// (AttackAir with another motion), a special, an air dodge, a hit, a ledge grab, a KO / Rebirth, anything.
// The rate is the motion's own (MotionModule +0x48, func_22's); the script's Set_Frame_Duration (FT_MOTION_RATE,
// +0xF0) multiplies it as before; the ACMD runs on the motion's frames, so the hitbox / cancel frames come sooner too.
// The hitboxes are out one script frame (ACMD 2 -> 3): a frame that moved the motion past both would run their making
// and their removal together (never out). So until the motion is past them (gm_nr_hold_f()), the rate is at most
// gm_nr_safe(): one motion frame a game frame under the script's Set_Frame_Duration(1.25): every script frame on a game
// frame of its own. That is already the fastest startup (the hitbox on the nair's first frame); the rest of the move
// (from the cancel / removal frame) plays at the full rate.
// ===================================================================
int gm_nr_n;      // the nairs in this row before the one playing (0: the first)
int gm_nr_chain;  // 1 while the last action was a nair: its AttackAir, or the Fall straight out of it

float gm_nr_step() { return 1.25f; }   // +25 % a repeat
float gm_nr_max() { return 2.5f; }     // the user: "up to 1 frame": the startup's 2 script frames at FT 0.8 (2.5 game
                                       // frames) in 1; from the 5th repeat on (1.25 ^ 5 = 3.05)
float gm_nr_safe() { return 1.25f; }   // 1 / 0.8: one motion frame a game frame while gm_nr_hold_f() isn't passed
float gm_nr_hold_f() { return 3.0f; }  // the script's removal / ENABLE_CANCEL frame (ACMD 3)

float gm_nr_rate()
{
    float r;
    int i;
    r = 1.0f;
    i = 0;
    while (i < gm_nr_n)
    {
        r = r * gm_nr_step();
        i += 1;
    }
    if (r > gm_nr_max())
    {
        r = gm_nr_max();
    }
    return r;
}

// AttackAir's main (func_310), the aerial picked: its motion's rate
float gm_nr_start(int motion)
{
    if (motion != 0x68)
    {
        gm_nr_n = 0;
        gm_nr_chain = 0;
        return 1.0f;
    }
    if (gm_nr_chain)
    {
        if (gm_nr_n < 0x10)
        {
            gm_nr_n += 1;
        }
    }
    else
    {
        gm_nr_n = 0;
    }
    gm_nr_chain = 0x1;
    return gm_nr_cur(0.0f);
}

// the rate at this motion frame: the row's, held to gm_nr_safe() until the hitboxes' frames are passed
float gm_nr_cur(float f)
{
    float r;
    r = gm_nr_rate();
    if (f < gm_nr_hold_f() && r > gm_nr_safe())
    {
        r = gm_nr_safe();
    }
    return r;
}

// AttackAir's loop (func_319), before the frame's motion update: a repeated nair's rate for this frame
void gm_nr_loop()
{
    if (global4 == 0x34 && gm_nr_chain && gm_nr_n > 0)
    {
        MotionModule(0x4, gm_nr_cur(MotionModuleF(0x1)));
    }
}

// the status shift (gm_ar_shift, global5 the old status, global4 the new): AttackAir is decided in its main; the Fall
// straight out of a nair (or out of that Fall) keeps the row; anything else ends it
void gm_nr_shift()
{
    if (global4 == 0x34)
    {
        return;
    }
    if (global4 == 0xe && (global5 == 0x34 || global5 == 0xe) && gm_nr_chain)
    {
        return;
    }
    gm_nr_n = 0;
    gm_nr_chain = 0;
}

// ===================================================================
// GigaMac v19: one jab, his Jab 3 (README "GigaMac v19"; the user: "make Giga Mac only have one jab, and make his Jab 3
// into his jab"). The jab status (0x25: Little Mac's main func_2246 / loop func_2247, the common func_263 / func_270)
// picks its motion in func_269 by the combo count (ComboModule: 1 jab 1 FighterUtil(0x1e) = attack11, 2 attack12, 3
// attack13). Now every jab is the combo's first hit (a new attack, its voice, as jab 1 was) with Jab 3's motion attack13
// (0x52: its game / effect / sound / expression scripts, its hitboxes, its vl cancel frame) and attack kind 3; the
// loops' combo step (func_268 / func_2247 -> func_269 on flag 0x21000012) and rapid jab (-> 0x26 Attack100) are off.
// A press after its cancel window is a new jab (func_39 -> func_47 -> 0x25), Jab 3 again. 0: the combo as before.
// ===================================================================
int gm_jab_one() { return 1; }

int gm_jab_hit(int n)
{
    if (gm_jab_one())
    {
        return 0x1;
    }
    return n;
}

int gm_jab_motion(int m)
{
    if (gm_jab_one())
    {
        return 0x52;
    }
    return m;
}

int gm_jab_kind(int k)
{
    if (gm_jab_one())
    {
        return 0x3;
    }
    return k;
}

// v28.4 (the user: "make Giga Mac's jab advance him forward during before the attack enough that his body would be
// touching Marth's"; README "GigaMac v28.4"): in the jab's startup he steps forward gm_jab_d() on top of Jab 3's own
// travel (its TransN on the MOTION kinetic type: 5.4 by the hit), eased (smoothstep from gm_jab_t0() to
// gm_jab_hit_mf(), the motion frames his per-frame hook reads: attack13 at rate 0.8 (Set_Frame_Duration 1.25) is read
// 0 / 0.8 / 1.6 on move frames 2 / 3 / 4, its hit (ACMD frame 3) out on move frame 4 after the hook: 2.6 / 4.8 / 2.6,
// all of it by the hit; a repeat steps again from its motion's frame 0). Each frame's share
// is cut so that it never goes into anyone (another fighter in front in his column, as the solid rule's: kept
// gm_sl_w() from his centre less gm_jab_lead(), the motion's own advance that frame, which comes after) nor past his
// floor's end (Wait's teeter check, as gm_sl_edge: he stops at the ledge as his walk does); on the ground only. The step
// is a set_pos (his X), as the solid rule's hold; what a cut leaves isn't made up later
float gm_jab_d() { return 10.0f; }
float gm_jab_t0() { return -0.8f; }
float gm_jab_hit_mf() { return 1.6f; }
float gm_jab_lead() { return 2.2f; }
// its state in New_Var slots (gm_nv, as gm_uh_nv_lock; the globals are 127 of 128): 3 the step made so far in this
// jab (its target: gm_jab_d() x the ease), 4 the motion frame last seen (lower: a new jab)
int gm_jab_nv_done() { return 3; }
int gm_jab_nv_mf() { return 4; }

float gm_jab_ease(float u)
{
    if (u <= 0.0f)
    {
        return 0.0f;
    }
    if (u >= 1.0f)
    {
        return 1.0f;
    }
    return u * u * (3.0f - 2.0f * u);
}

// how far (<= d) he can step ahead now: not into a fighter in front (in his column, not passing through: gm_sl_*), not
// off his floor
float gm_jab_room(float d)
{
    int s;
    float lr;
    float mx;
    float my;
    float ox;
    float dx;
    float dy;
    float st;
    float r;
    lr = PostureModuleF(0);
    mx = PostureModuleF(0x1);
    my = PostureModuleF(0x2);
    s = 0;
    while (s < 0x8)
    {
        ox = WorkModuleF(0, 0x0f000020 + 0x4 * s);
        dx = lr * (ox - mx);
        dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - my;
        st = WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0.0f && dx > 0.0f && !gm_sl_passes((int)st) &&
            dy >= -gm_sl_below() && dy <= gm_sl_h())
        {
            r = dx - gm_sl_w() - gm_jab_lead();
            if (r < d)
            {
                d = r;
            }
        }
        s += 1;
    }
    if (d > 0.0f && GroundModule(0x2726, d) == 0x1)
    {
        r = gm_sl_edge(d);
        if (r < d)
        {
            d = r;
        }
    }
    if (d < 0.0f)
    {
        return 0.0f;
    }
    return d;
}

// every frame (func_82, after gm_solid_update)
void gm_jab_step()
{
    float mf;
    float want;
    float d;
    if (!gm_sl_jab() || global18 != 0 || MotionModule(0x7) != gm_jab_motion(0x52))
    {
        gm_nvs(gm_jab_nv_done(), 0.0f);
        gm_nvs(gm_jab_nv_mf(), -1.0f);
        return;
    }
    mf = MotionModuleF(0x1);
    if (mf < gm_nv(gm_jab_nv_mf()))
    {
        gm_nvs(gm_jab_nv_done(), 0.0f);         // a repeat (the motion from its start again)
    }
    gm_nvs(gm_jab_nv_mf(), mf);
    want = gm_jab_d() * gm_jab_ease((mf - gm_jab_t0()) / (gm_jab_hit_mf() - gm_jab_t0()));
    d = want - gm_nv(gm_jab_nv_done());
    if (d <= 0.0f)
    {
        return;
    }
    gm_nvs(gm_jab_nv_done(), want);
    d = gm_jab_room(d);
    if (d > 0.0f)
    {
        WorkModule(0, PostureModuleF(0x1) + PostureModuleF(0) * d, 0x0f000000);
    }
}

// ===================================================================
// GigaMac v18: Crash Run (README "GigaMac v18"). While he runs (Dash, Run, and the air run's Fall) faster than his walk
// (gm_dash_v, the build-up's speed, above walk_speed_max, fighter_param 0x3000003), Smash Tour's Crash Run shows on him
// and hits: the game's own speed-dash effect (common 0x10000EA, PtcCommonSpeedBooster: Smash Tour's Crash Run item is
// fs_speedbooster) on the joint and offsets the game's own run code puts it (func_746: fighter_param 0x130000CB, his
// HipN; 0x30000CD - CF), with the Crash Run item's own hitbox (animcmd/item/fs_speedbooster, game "attack"): 1 %,
// 20 degrees, KBG 100, set KB 22, BKB 5, size 9 on that joint, no hitlag, rebound, shield damage 1, indirect, once a
// target (rehit 0). Off (the effect killed as the game's func_748 does, the hitbox removed) the moment he is at walk
// speed or leaves those statuses (a KO's Dead too); a status change that keeps it puts it out again in the new one.
// v21 (README "GigaMac v21"; the user: "make Crash run's hitbox send opponents into tumble at an angle a moving Giga
// Mac can combo off of", "and make it not have growth"): 2 %, 50 degrees, KBG 0, no set knockback, BKB 95: knockback
// 95 at every percent and weight (KBG 0 leaves the formula's percent / weight term out: KB = BKB x rage), tumble
// (80+) even crouch-cancelled (x 0.85: 80.75), hitstun 38; hitlag on (x1: 4 frames for 2 %, both); once a target a run:
// rehit 0 within a status, and once it has connected (AttackModule 0x2727 mask 6) a status change in the same run puts
// the effect out again but not the hitbox (gm_cr_hit; a new run starts clean)
// v24 (README "GigaMac v24"; the user: "make Crash Run keep its hitbox during run turn and allow its hitbox to hit the
// same opponent every 16 frames"): kept through a run's turn (TurnRun 0x8, and TurnRunBrake 0x9 out of it) when it is
// on going in (it never starts there: gm_dash_v isn't updated in a turn, so the run's speed going in holds it through
// the turn; Run after the turn starts slow (gm_run_begin, v6) and it is off there until he is past walk again). The
// launch follows his facing (facing restriction 3, as v21), which TurnRun flips on its first frames (fighter_param
// 0x13000050: 1): a hit in the turn launches the way he is about to run. Rehit gm_cr_rehit() (16) instead of once a
// run: the game's own per-target rehit while the hitbox stays (within a status); the game forgets whom it hit when a
// status change makes the hitbox again, and MSC can't read whom it hit (docs/native-notes.md "MSC AttackModule"), so
// a hitbox made again within 16 frames of its last connection waits until then (gm_cr_since, counted out of his
// hitlag, as the hitbox's own rehit is: no module update in hitstop)
// ===================================================================
int gm_cr_s;      // the status the effect / hitbox were put out in (0: off)
int gm_cr_hit;    // v21: the hitbox has connected in this run (cleared when the run ends)
int gm_cr_since;  // v24: his frames (out of hitlag) since the hitbox last connected (with gm_cr_hit)
int gm_cr_box_on; // v24: 1 while the hitbox is out (0 while a new one waits for gm_cr_rehit())

int gm_cr_effect() { return 0x10000ea; }
float gm_cr_dmg() { return 2.0f; }         // v21: 2 % (v18: the item script's 1 %)
int gm_cr_ang() { return 50; }             // v21 (v18: 20)
int gm_cr_bkb() { return 95; }             // v21: KBG 0, set KB 0 (v18: KBG 100, set KB 22, BKB 5)
float gm_cr_size() { return 9.0f; }        // x 1.09: 9.8, the flare's bright core (30 x 30 billboard, soft edge)
int gm_cr_rehit() { return 16; }           // v24: a target can be hit again this many frames after its last hit

// statuses he runs in: Dash, Run, the air run's Fall; v24: a run's turn (TurnRun, TurnRunBrake) while it is on
int gm_cr_status(int s)
{
    if (s == 0x3 || s == 0x4 || (s == 0xe && gm_ar_on))
    {
        return 0x1;
    }
    if ((s == 0x8 || s == 0x9) && gm_cr_s != 0)
    {
        return 0x1;
    }
    return 0;
}

void gm_cr_box()
{
    AttackModule(0x272c, 0, 0, WorkModule(0x6, 0x130000cb), gm_cr_dmg(), gm_cr_ang(), 0, 0, gm_cr_bkb(), gm_cr_size(),
                 0.0f, 0.0f, 0.0f, 0, 0.0f, 1.0f, 1.0f, 0, 0x1, 0x1, 0x1, 0xb, 0x3, 0, 0, 0x3f, 0, 0xf, 0, 0x1, 0, 0,
                 gm_cr_rehit(), 0, 0, 0x3, 0, 0, 0, 0, 0, 0.0f, 0.01f, 0.0f); // v24: rehit 16 (v18 - v23: 0)
    gm_cr_box_on = 0x1;
}

// the effect and the hitbox off (the run's end, or before a status change puts them out again)
void gm_cr_off()
{
    if (gm_cr_s != 0)
    {
        EffectModule(0x9, gm_cr_effect(), 0, 0x1);
        AttackModule(0x2718, 0);
        gm_cr_s = 0;
        gm_cr_box_on = 0;
    }
}

// the run's end: off, and the next run's hitbox hits at once (v21)
void gm_cr_stop()
{
    gm_cr_off();
    gm_cr_hit = 0;
}

// v24: the hitbox may be made now: no connection in this run, or gm_cr_rehit() frames since the last one
int gm_cr_ready()
{
    if (gm_cr_hit == 0 || gm_cr_since >= gm_cr_rehit())
    {
        return 0x1;
    }
    return 0;
}

void gm_cr_start(int s)
{
    gm_cr_off();
    EffectModule(0x2717, gm_cr_effect(), WorkModule(0x6, 0x130000cb), WorkModuleF(0, 0x30000cd),
                 WorkModuleF(0, 0x30000ce), WorkModuleF(0, 0x30000cf), 0, 0, 0, 1.0f, 0);
    AttackModule(0x2724); // v21: a connection read from here on is this hitbox's
    if (gm_cr_ready())
    {
        gm_cr_box(); // v24: else gm_cr_update makes it once gm_cr_rehit() frames have passed since the last connection
    }
    gm_cr_s = s;
}

// every frame (func_82, after the air run's update)
void gm_cr_update()
{
    int s;
    s = global4;
    if (gm_cr_hit && !StopModule(0x1))
    {
        gm_cr_since += 1; // v24: his frames out of hitlag since the last connection (a status change's frame too)
    }
    if (gm_cr_status(s) && gm_dash_v > WorkModuleF(0, 0x3000003))
    {
        if (gm_cr_s != s)
        {
            gm_cr_start(s);
        }
        else
        {
            if (gm_cr_box_on && AttackModule(0x2727, 0x6))
            {
                gm_cr_hit = 0x1; // v21: it has hit (or been shielded); v24: the rehit's count starts again
                gm_cr_since = 0;
                AttackModule(0x2724);
            }
            if (gm_cr_box_on == 0 && gm_cr_ready())
            {
                AttackModule(0x2724);
                gm_cr_box(); // v24: made again after a status change, gm_cr_rehit() frames after the last connection
            }
        }
    }
    else
    {
        gm_cr_stop();
    }
}

// a status change (gm_ar_shift, before the new status's pre): off unless the new status can keep it (Fall only as the
// air run: gm_ar_leave has decided it by then)
void gm_cr_shift()
{
    if (!gm_cr_status(global4))
    {
        gm_cr_stop();
    }
}


// ===================================================================
// GigaMac v23 (fighters/gigamac/README.md "GigaMac v23"; timings, reach, the wind and the landing: "GigaMac v25"): the
// down special.
// On the ground: Giga Mac Platinum, a semi-transparent purple Giga Mac (his article 4: weapon kind 0x1A9 "platinum",
// tools/gigamac_down_special.py), comes out in front of him and breathes in (Star Platinum's "Beat in a single
// breath!"): a giant area (its hitbox, the article's game script: a capsule from 12 behind it to 64 ahead (v25: 96
// tapped), 26 round, 24 up, its bottom 2 under his feet) that hits weakly (2 %, set knockback 10 whatever the %:
// Hitbox_KB_Limit 10 / 10, its launch 0: Hitbox_Hold 2, v25: 21 frames of stun (v24: 28), the weak flinch) and pulls
// every fighter in it toward the stand (here, position writes: through invincibility and shields, never a fighter at
// the ledge). Tapped (special let go by move frame 8): v25: the hit and the pull's first frame on move frame 26 (v24:
// 10 / 11), up to 30 units (v24: 14) toward the point 12 ahead of the stand over 8 frames, never past it; his stance
// held to the hit, actionable on 47 (v24: 31). Held: the hit and the pull on gm_pl_hold_hit() (v28.2 39; v25 - v28.1
// 58), after he is actionable (31: his own
// animation at gm_dl_rate() as before), to that point whatever the distance (10 frames), the stand out 90 frames more
// (v24: hit 30, out to 64). The stand runs on its own (gm_pl_update, every frame whatever his status) and the down
// special can't be used on the ground again until it is gone (gm_pl_t). A pulled fighter faces the stand every pull
// frame (SLOT_FACE, tools/gigamac_dspec_cave.py; v24: him).
// In the air: no stand; a slam (SpecialAirLw: tools/gigamac_down_special.py's slam animation) with gm_dl_start()
// frames of startup in a short hop (his X speed x gm_dl_keep() kept), then a fast fall with a body hit (ids 0 / 1:
// sends away from him, 12 %) out from the slam's first frame to the landing, however long the fall (no ledge grab, no
// end in the air: off stage it falls to the blast zone); the landing (SpecialLwHit: the landing animation, 40 frames of
// lag) hits every opponent standing on the floor he lands on, at any distance (v25, gm_dl_land; v23: 26 either side),
// and bounces them toward him.
// ===================================================================
// Its state is in his own variables (no globals: the file keeps 128, v22 used 123; VAR_0 - 23 are his MSC's alone, all
// reset at a KO): VAR_0 frames since the stand was made (1 on its frame; 0: none out), VAR_1 the fighters pulled (bit
// s: player slot s + 1), VAR_2 unused since v25 (v24: those to put in DamageFly), VAR_3 pull frames done, VAR_4 his
// facing then; VAR_25 the mode (0 undecided, 1 tapped, 2 held), VAR_26 / 27 the stand's place (world): the article
// reads those three (VAR_24 - 31: any object can, docs/acmd-extra-commands.md "Shared variables"). The status's: VAR_8
// the phase, VAR_9 its frames, VAR_10 the landing's frames, VAR_11 the landing hit out, VAR_12 the slam's X speed.
// v25: VAR_5 his own (fallback) hit out, VAR_13 the floor walk's last height, VAR_14 the landing boxes out.
float gm_v(int n)
{
    return WorkModuleF(0, 0x0f000300 + n);
}
int gm_vi(int n)
{
    return (int)(WorkModuleF(0, 0x0f000300 + n) + 0.5f);
}
void gm_vs(int n, float v)
{
    WorkModule(0, v + 0, 0x0f000300 + n);
}
int gm_pl_t() { return gm_vi(0); }
int gm_pl_mode() { return gm_vi(25); }
int gm_pl_tg() { return gm_vi(1); }
int gm_pl_k() { return gm_vi(3); }
float gm_pl_lr() { return gm_v(4); }
float gm_pl_x() { return gm_v(26); }
float gm_pl_y() { return gm_v(27); }

int gm_pl_article() { return 0x4; }        // his article list's index (tools/extra_kinds.json gigamac "platinum")
float gm_pl_ahead() { return 14.0f; }      // the stand's X ahead of him
int gm_pl_decide() { return 8; }           // gm_pl_t (= move frame) the special button is read: held -> the hold
// the stand's hit and the pull's first frame (move frames; v25: the user's "the pull on frame 26 for the tap", and the
// hold's after he is actionable (31): its build-up to gm_pl_hold_hit()). The stand's game script has its hit on the
// same frames (TapR / HoldR FRAME 26 / 39: the stand made on his frame 1, ACMD frame N on his move frame N, README v18;
// v24: 10 / 30, the pull from the frame after)
// v28.2 (the user: "make Platinum's hold version have less time before pulling"): the hold's hit / pull's first frame
// 58 -> 39 from the press (the stand's own frame, from its spawn on his frame 1: 57 -> 38, a third less; from the
// decision on frame 8: 50 -> 31 frames); still after he is actionable (31) and the tap's (26, its pull to 33). Must
// match tools/gigamac_down_special.py HOLD_HIT (the stand's HoldR script and motion)
int gm_pl_hold_hit() { return 39; }
int gm_pl_hit(int m)
{
    if (m == 0x2)
    {
        return gm_pl_hold_hit();
    }
    return 26;
}
// the frame its stand is gone by (+ 2 after its removal), then the move can be used again (gm_dl_ok). v28.3 (the user:
// "make Platinum fade away shortly after down special finishes the pull"): the stand fades gm_pl_fade_after() frames
// after the pull's last frame, over gm_pl_fade_n() frames, then removes itself (platinum.c pl_fade_out): the hit's
// frame + the pull's frames (VAR_31: tap gm_pl_tap_n() 8, hold 10 - 40) + 27: tap 61 (v28.2 58), hold 76 with the
// 10-frame pull, 106 with a 40-frame one (v28.2 139: 90 frames still out after the pull; v25 - v28.1 158; v24 42 / 66).
// Must match tools/gigamac_down_special.py FADE_AFTER / FADE_FRAMES (removal_frame + 3)
int gm_pl_fade_after() { return 10; }
int gm_pl_fade_n() { return 16; }
int gm_pl_len(int m)
{
    return gm_pl_hit(m) + gm_vi(31) + gm_pl_fade_after() + gm_pl_fade_n() + 0x1;
}
// v25: the stun (the stand's script: 10 x 0.4 + HitstunMul -17; v24: 28; the user: "slightly more stun than Giga
// Mac's recovery from doing the move but not enough to combo off of", the hold's the same): the tap's hit on 26 (no
// hitlag), the target actionable on 48, his 47 + 1; his fastest hit, the up special's (on his frame 49), can't land
// first (tools/gigamac_down_special.py HB_STUN)
float gm_pl_stun() { return 21.0f; }
// the area: the stand's hitbox (a capsule along its facing from gm_pl_z0() to gm_pl_z1(), gm_pl_cy() up, radius
// gm_pl_r()), + gm_pl_margin() for the fighter's body; a fighter's point gm_pl_body() above its feet
float gm_pl_z0() { return -12.0f; }
// v25: the tap's reach 1.5 x (the user's "make the tap down special range further"): 96 ahead (the hold's 64, v24's both);
// v28 the hold's 110 (the user: "please make the hold version have more range": its reach ahead of the stand, Z1 + the
// radius, 90 -> 136, 1.5 x; tools/gigamac_down_special.py HB_Z1)
float gm_pl_z1()
{
    if (gm_pl_mode() == 0x1)
    {
        return 96.0f;
    }
    return 110.0f;
}
float gm_pl_cy() { return 24.0f; }
float gm_pl_r() { return 26.0f; }
float gm_pl_margin() { return 2.0f; }
float gm_pl_body() { return 6.0f; }
float gm_pl_front() { return 12.0f; }      // the pull's point: this far ahead of the stand, at its feet
float gm_pl_tap_d() { return 30.0f; }      // the tap's pull: this far at most (v25: 2.14 x v24's 14, the user's "slightly over 2x")
int gm_pl_tap_n() { return 8; }            // ... over this many frames (v24: 6)
int gm_pl_hold_n() { return 10; }          // the hold's pull: to the point in this many frames
float gm_pl_ftol() { return 3.0f; }        // v28: a grounded target's feet this near his floor: on his floor
// v28.2 (the user: "make the held down special hit from anywhere in front of Giga Mac", "Except for far below him"):
// the hold takes every fighter whose X is ahead of his (by the way he faces when the pull comes out, his place then;
// level with him or behind: not), at any distance, unless its feet are more than gm_ds_below_max() under his; the
// existing exclusions kept (gm_pl_other: present, not KO'd; gm_pl_ledge). Its pull to the point takes
// gm_pl_hold_n() frames, or longer for a far one: at most gm_ds_pull_speed() a frame (the v28 hold's own at its reach's
// end, 124 in 10) for the farthest, and gm_ds_pull_max() frames at most (VAR_31: the stand reads it)
float gm_ds_below_max() { return 40.0f; }
float gm_ds_pull_speed() { return 12.5f; }
int gm_ds_pull_max() { return 40; }
// v28.2 (the user: "make Giga Mac Platinum follow Giga Mac"): the stand's place (VAR_26 / 27) eases each frame
// gm_pl_follow_k() of the way to its spawn offset from him (gm_pl_ahead() along its facing then, VAR_4: kept when he
// turns; his feet' height), never more than gm_pl_lag_max() x that offset (21) from him
float gm_pl_follow_k() { return 0.4f; }
float gm_pl_lag_max() { return 1.5f; }
int gm_pl_nv_dmg() { return 2; }           // New_Var 2: his damage % last frame (gm_pl_was_hit)

float gm_pl_abs(float x)
{
    if (x < 0)
    {
        return -x;
    }
    return x;
}

// at the ledge: the ledge statuses (catch to the ledge jumps, a tether's hang) or the situation 1
int gm_pl_ledge(int s)
{
    int st;
    st = (int)WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
    if (st >= 0x72 && st <= 0x7a || st == 0xf3 || st == 0xf4 || st == 0x108)
    {
        return 0x1;
    }
    return WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x16) == 1.0f;
}

// a fighter that can be pulled: present, not him (his own place), not KO'd
int gm_pl_other(int s)
{
    int st;
    if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0.0f)
    {
        return 0;
    }
    if (WorkModuleF(0, 0x0f000020 + 0x4 * s) == PostureModuleF(0x1) && WorkModuleF(0, 0x0f000021 + 0x4 * s) == PostureModuleF(0x2))
    {
        return 0;
    }
    st = (int)WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x2);
    return st != 0xb1 && st != 0xb2;
}

// in the area: the fighter's point within gm_pl_r() + gm_pl_margin() of the capsule's segment
int gm_pl_in(int s)
{
    float ax;
    float bx;
    float cy;
    float px;
    float py;
    float lo;
    float hi;
    float dx;
    float dy;
    float r;
    ax = gm_pl_x() + gm_pl_lr() * gm_pl_z0();
    bx = gm_pl_x() + gm_pl_lr() * gm_pl_z1();
    cy = gm_pl_y() + gm_pl_cy();
    px = WorkModuleF(0, 0x0f000020 + 0x4 * s);
    py = WorkModuleF(0, 0x0f000021 + 0x4 * s) + gm_pl_body();
    lo = ax;
    hi = bx;
    if (bx < ax)
    {
        lo = bx;
        hi = ax;
    }
    dx = 0.0f;
    if (px < lo)
    {
        dx = lo - px;
    }
    else if (px > hi)
    {
        dx = px - hi;
    }
    dy = py - cy;
    r = gm_pl_r() + gm_pl_margin();
    return dx * dx + dy * dy <= r * r;
}

int gm_pl_bit(int s)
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

// v24: the stand finds him by these alone (no KIND test: tools/gigamac_down_special.py pl_find_owner): 73 in his
// VAR_24 (Cementoss's codes are type 1 - 5 + 256 x seq: never 73) and 7349 in VAR_29, so another fighter's VAR_24
// (Mewtwo's angle, Greninja's clone X, any float) can't pass for his. Nothing of his reads VAR_24 / 29 (the stand
// clears both when it takes them)
float gm_pl_code() { return 73.0f; }
float gm_pl_check() { return 7349.0f; }

// the down special's ground move, move frame 1: the stand's place and his facing in VAR_25 - 27 for the article, its
// spawn code in VAR_24 (taken by the article: fighters/gigamac/weapons/platinum.c), the article made
void gm_pl_spawn()
{
    float lr;
    lr = PostureModuleF(0);
    gm_vs(4, lr);
    gm_vs(26, PostureModuleF(0x1) + lr * gm_pl_ahead());  // VAR_26 / 27: the place
    gm_vs(27, PostureModuleF(0x2));
    gm_vs(0, 1.0f);
    gm_vs(25, 0.0f);                             // VAR_25: the mode (0 undecided, 1 tap, 2 hold)
    gm_vs(1, 0.0f);
    gm_vs(2, 0.0f);
    gm_vs(3, 0.0f);
    gm_vs(5, 0.0f);
    gm_vs(29, gm_pl_check());                    // v24: VAR_29: its check (set before the code)
    gm_vs(24, gm_pl_code());                     // VAR_24: the spawn code (v24: 73, v23: 1)
    gm_vs(28, 0.0f);                             // v24: VAR_28: the stand's report (3: it found him and plays its motion)
    gm_vs(31, (float)gm_pl_tap_n());             // v28.2: VAR_31: the pull's frames (the hold's set by its search)
    ArticleModule(0x2710, gm_pl_article());
}

// v28.2: the stand eases toward its place by him (above)
void gm_pl_follow()
{
    float hx;
    float hy;
    float x;
    float y;
    float dx;
    float dy;
    float d;
    float m;
    hx = PostureModuleF(0x1);
    hy = PostureModuleF(0x2);
    x = gm_pl_x();
    y = gm_pl_y();
    x = x + (hx + gm_pl_lr() * gm_pl_ahead() - x) * gm_pl_follow_k();
    y = y + (hy - y) * gm_pl_follow_k();
    dx = x - hx;
    dy = y - hy;
    d = MathF(0, dx * dx + dy * dy);
    m = gm_pl_ahead() * gm_pl_lag_max();
    if (d > m)
    {
        x = hx + dx * m / d;
        y = hy + dy * m / d;
    }
    gm_vs(26, x);
    gm_vs(27, y);
}

// v28.2 (the user: "make Platinum disappear when Giga Mac is hit"): a hit on him, seen on his first frame after it
// connects (func_82 runs first in his frame, hitlag too: the hit's own frame is the one before, after his MSC): his
// damage % up since last frame (any hit that does damage: through armour, a pummel, a throw), a capture / thrown
// status (a grab: his own 0x3F - 0x44, the command grabs' 0xB8 - 0xC1, 0xDF, 0xEC - 0xEF, 0xF6, 0xF7, 0x100, 0x114,
// 0x124), a damage reaction (0x45 - 0x48, 0x13A), a hit on the side special's guard point (the guard cave's flag
// 0x21000010, gm_ss_guard on), a KO (0xB1 / 0xB2). Not a shield's hit (no damage, GuardDamage) nor a hit that doesn't
// connect (intangible / invincible: no damage)
int gm_pl_hit_status(int st)
{
    if (st >= 0x3f && st <= 0x48 || st >= 0xb8 && st <= 0xc1 || st >= 0xec && st <= 0xef)
    {
        return 0x1;
    }
    if (st == 0xdf || st == 0xf6 || st == 0xf7 || st == 0x100 || st == 0x114 || st == 0x124 || st == 0x13a)
    {
        return 0x1;
    }
    return st == 0xb1 || st == 0xb2;
}

// his damage % up since last frame (kept every frame: New_Var 2)
int gm_pl_dmg_up()
{
    float d;
    float d0;
    d = WorkModuleF(0, 0x0f000117);              // SELF_DAMAGE
    d0 = gm_nv(gm_pl_nv_dmg());
    gm_nvs(gm_pl_nv_dmg(), d);
    return d > d0 + 0.05f;
}

// the rest (read only while a stand is out)
int gm_pl_was_hit()
{
    // his status: his MSC's (global4) or the exe's (SELF_STATUS 0x0f0000a2: set by the hit / grab before his MSC
    // knows it)
    if (gm_pl_hit_status(global4) || gm_pl_hit_status((int)WorkModuleF(0, 0x0f0000a2)))
    {
        return 0x1;
    }
    if (gm_ss_guard && WorkModule(0x10, 0x21000010))
    {
        return 0x1;
    }
    return 0;
}

// v28.2: the stand told to go (VAR_28 9: its vanish, platinum.c pl_vanish: its hit and wind gone at once, a flash and
// a quick shrink), the pull stopped (a target taken off its floor put on the floor under it or let fall: its
// collision back), his own fallback hit removed, his state cleared (the move usable again)
void gm_pl_vanish()
{
    int s;
    int tg;
    tg = gm_pl_tg();
    s = 0;
    while (s < 0x8)
    {
        if ((tg & gm_pl_bit(s)) && gm_pl_lift(s) && gm_pl_other(s))
        {
            gm_pl_settle(s);
        }
        s += 1;
    }
    if (gm_vi(5))
    {
        AttackModule(0x2718, 0x4);
    }
    gm_vs(28, 9.0f);
    gm_pl_reset();
}

// v24 (the user: "Giga Mac Platinum doesn't appear on V23": opponents pulled, never stunned; the stun is only the
// stand's game script's hit): a safety net while the cause is looked for. The stand writes 3 into his VAR_28 on the
// frame it finds him and sets its motion (fighters/gigamac/weapons/platinum.c, tools/gigamac_down_special.py); with
// no report by its hit frame (10 tap / 30 hold, he still in 0x155) he makes its hit himself: the stand's capsule in his
// own frame (the stand stands gm_pl_ahead() in front of him, facing his way; the world numbers of its script's hit:
// tools/gigamac_down_special.py HB_Y / HB_Z0 / HB_Z1 / HB_R, the same in v24 at the stand's new scale), 2 %, 361,
// BKB 10, id 4, removed 2 frames later; HitstunMul / Hitbox_KB_Limit aren't in the MSC hitbox, so the frame after
// the hit the targets in hitstun get the script's stun (gm_pl_stun(); v24: 28). With the report, nothing of his own (the
// stand's hit only: no double hit).
int gm_pl_own() { return gm_v(28) < 2.5f; }
void gm_pl_own_box()
{
    gm_dl_box(0x4, 2.0f, 361, 0, 10, gm_pl_r(), gm_pl_cy(), gm_pl_ahead() + gm_pl_z0(), gm_pl_cy(),
              gm_pl_ahead() + gm_pl_z1(), 0x3, 0x3);
}
// v24: the hold's hit frame (30) is the ground move's last: with no report he stays in 0x155 until his own hit is
// removed (the hit frame + 2), so it isn't cleared by the change to Wait before it can land
int gm_pl_own_wait()
{
    int m;
    m = gm_pl_mode();
    return m == 0x1 && gm_pl_own() && gm_pl_t() > 0 && gm_pl_t() < gm_pl_hit(m) + 0x2;
}
// v25: the fallback for the tap alone, and only in the ground move (VAR_8 0: not a slam in the air while a stand is
// out): the hold's hit now comes after he can act (frame 39; v25 - v28.1 58), and the stand is confirmed in game (the user: "The
// hitbox works for tap/hold and it pulls/stuns opponents")
int gm_pl_own_tap(int m)
{
    return m == 0x1 && gm_pl_own();
}

// v28: slot s stands (situation ground) on a floor other than his: its feet more than gm_pl_ftol() above or under the
// stand's (his floor's) height
int gm_pl_other_floor(int s)
{
    if (WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x16) != 0.0f)
    {
        return 0;
    }
    return gm_pl_abs(WorkModuleF(0, 0x0f000021 + 0x4 * s) - gm_pl_y()) > gm_pl_ftol();
}

int gm_pl_lift(int s)
{
    return (gm_vi(2) & gm_pl_bit(s)) != 0;
}

// v28: the pull's last frame for a target taken off its floor (VAR_2): put on the floor under it at the point's height
// (gm_dl_probe: a line test from 6 over to 10 under; its ground collision back, 1) or, with none there, let fall (its
// situation and collision the air's: 2 / 5). Through the pull its collision is none (0: it passes through floors, as a
// grabbed fighter does; position variables' GROUND, written every pull frame)
void gm_pl_settle(int s)
{
    float x;
    x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
    if (gm_dl_probe(x, gm_pl_y()))
    {
        WorkModule(0, gm_v(13), 0x0f000021 + 0x4 * s);
        WorkModule(0, 1.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);
    }
    else
    {
        WorkModule(0, 2.0f, 0x0f000100 + 0x20 * (s + 0x3) + 0x16);
        WorkModule(0, 5.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);
    }
}

// the targets, the frame before the stand's hit. v25 (the user: "Opponents pulled in by down special in tumble are
// knocked back rather than pulled in a weak hurt state"; their choice: the weak flinch): no status of ours on anyone.
// v23 / v24 wrote DamageFly (0x47) on the first pull frame to the ones in hitstun or tumble (VAR_2); entering
// DamageFly starts the damage kinetic from the fighter's damage speed, for them still the earlier launch's (the
// stand's own hit, Hitbox_Hold mode 2, zeroes only the speed its own hit gives, and lands after the write: the write
// is at once, the hit known after the frame's collision), and status_trail v2 (exe step 11) no longer turns the hit's
// own reaction into a written damage status: they flew off at that speed, the pull's 2.3 a frame lost to it. Now every
// target takes the stand's hit alone: knockback 10 (Hitbox_KB_Limit 10 / 10, under the tumble's 80: the weak flinch,
// Damage 0x45 on the ground / 0x46 in the air, the hit's own), its launch 0 (Hitbox_Hold 2: the damage energy given
// 0, the earlier launch's speed gone), gm_pl_stun() frames of stun (HitstunMul), and the same pull as any
// v28 (the user: "the pull doesn't work on opponents on platforms above Giga Mac"): VAR_2 the targets standing on
// another floor than his (gm_pl_other_floor: a platform above, or under him when he stands on one). Until v27 a grounded
// target was pulled along X alone (gm_pl_move: "X only on the ground"), so one on a platform above stayed on it, slid
// along it toward the point over him (or held at its edge by its ground correction): no pull toward him. Now these are
// pulled as an airborne one is, X and Y, through the floors (gm_pl_lift)
void gm_pl_select()
{
    int s;
    int tg;
    int lf;
    int n;
    float dx;
    float dy;
    float d;
    float far;
    s = 0;
    tg = 0;
    lf = 0;
    far = 0.0f;
    while (s < 0x8)
    {
        if (gm_pl_other(s) && !gm_pl_ledge(s) && gm_pl_catch(s))
        {
            tg = tg | gm_pl_bit(s);
            if (gm_pl_mode() == 0x2)
            {
                dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - (gm_pl_x() + gm_pl_lr() * gm_pl_front());
                dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - gm_pl_y();
                d = MathF(0, dx * dx + dy * dy);
                if (d > far)
                {
                    far = d;
                }
            }
            if (gm_pl_other_floor(s))
            {
                lf = lf | gm_pl_bit(s);
            }
        }
        s += 1;
    }
    gm_vs(1, (float)tg);
    gm_vs(2, (float)lf);
    if (gm_pl_mode() == 0x2)                     // v28.2: the hold's pull frames (a far one: at most the speed cap)
    {
        n = (int)(far / gm_ds_pull_speed() + 0.999f);
        if (n < gm_pl_hold_n())
        {
            n = gm_pl_hold_n();
        }
        if (n > gm_ds_pull_max())
        {
            n = gm_ds_pull_max();
        }
        gm_vs(31, (float)n);
    }
}

// v28.2: who the pull takes: tapped, the stand's area (gm_pl_in: its hitbox's capsule); held, anything ahead of him
// (gm_pl_ahead_of)
int gm_pl_catch(int s)
{
    if (gm_pl_mode() == 0x2)
    {
        return gm_pl_ahead_of(s);
    }
    return gm_pl_in(s);
}

// v28.2: slot s's X ahead of his along his facing now (level or behind: not), its feet not more than gm_ds_below_max()
// under his
int gm_pl_ahead_of(int s)
{
    float dx;
    dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - PostureModuleF(0x1);
    if (PostureModuleF(0) * dx <= 0.0f)
    {
        return 0;
    }
    return WorkModuleF(0, 0x0f000021 + 0x4 * s) >= PostureModuleF(0x2) - gm_ds_below_max();
}

// a pull frame on slot s: toward the point (tap: gm_pl_tap_d() / gm_pl_tap_n() a frame at most; hold: the rest of the
// way over the frames left), X only on the ground; facing him. v28: one taken off another floor (gm_pl_lift) moves in X
// as a grounded one (the tap's step on X) and in Y the rest of the way to the point's height over the frames left (it
// ends at his floor's height, tap or hold), its collision none while it does
void gm_pl_move(int s, int left)
{
    float px;
    float py;
    float x;
    float y;
    float dx;
    float dy;
    float d;
    float step;
    float k;
    int ground;
    px = gm_pl_x() + gm_pl_lr() * gm_pl_front();
    py = gm_pl_y();
    x = WorkModuleF(0, 0x0f000020 + 0x4 * s);
    y = WorkModuleF(0, 0x0f000021 + 0x4 * s);
    ground = WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x16) == 0.0f;
    if (gm_pl_lift(s))
    {
        ground = 0x1;                            // v28: X as on the ground, Y below
    }
    dx = px - x;
    dy = py - y;
    if (ground)
    {
        dy = 0.0f;
    }
    if (gm_pl_mode() == 0x2)
    {
        k = 1.0f / (float)left;
        dx = dx * k;
        dy = dy * k;
    }
    else
    {
        d = MathF(0, dx * dx + dy * dy);
        step = gm_pl_tap_d() / (float)gm_pl_tap_n();
        if (d > step)
        {
            dx = dx * step / d;
            dy = dy * step / d;
        }
    }
    WorkModule(0, x + dx, 0x0f000020 + 0x4 * s);
    if (!ground)
    {
        WorkModule(0, y + dy, 0x0f000021 + 0x4 * s);
    }
    if (gm_pl_lift(s))
    {
        WorkModule(0, 0.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);      // its collision none (GROUND 0)
        WorkModule(0, y + (py - y) / (float)left, 0x0f000021 + 0x4 * s);
    }
    if (gm_pl_x() >= x + dx)                     // v25: toward the stand (v24: him; the hold's pull comes after he can move)
    {
        WorkModule(0, (float)(s + 0x1), 0x0f0003ce);     // SLOT_FACE: + right (toward it)
    }
    else
    {
        WorkModule(0, (float)(-(s + 0x1)), 0x0f0003ce);
    }
}

// v28.4 (the user: "remove the sound effects from grounded down special ... just make it his down smash voiceline and a
// common wind sound effect"): the common bank's wind (snd_se_common_C_tornado, label 0x15E of snd_se_joucyu: the
// resident common bank's only wind, a looped whoosh) from the pull's first frame (the hit's, the first wave) to
// gm_pl_wind_tail() frames after its last (the last wave's dust still out), stopped with the stand (its end, his hit or
// KO: gm_pl_reset). Played by him (a fighter plays the common bank, as gm_uh_wave's 0x120); the stand plays nothing
int gm_pl_wind_se() { return 0x15e; }
int gm_pl_wind_tail() { return 0xc; }
void gm_pl_reset()
{
    if (gm_pl_t() > 0)
    {
        SoundModule(0x2714, gm_pl_wind_se());
    }
    gm_vs(5, 0.0f);
    gm_vs(0, 0.0f);
    gm_vs(25, 0.0f);
    gm_vs(1, 0.0f);
    gm_vs(2, 0.0f);
    gm_vs(3, 0.0f);
}

// per frame (func_82), whatever his status: the hold / tap decision, the targets, the pull, the lockout's end
void gm_pl_update()
{
    int s;
    int n;
    int h;
    int st;
    int t;
    int m;
    int k;
    int tg;
    t = gm_pl_t();
    k = gm_pl_dmg_up();                         // v28.2 (every frame: his damage last frame kept)
    if (t <= 0)
    {
        return;
    }
    if (!k)
    {
        k = gm_pl_was_hit();
    }
    st = (int)WorkModuleF(0, 0x0f0000a2);
    if (st == 0xb1 || st == 0xb2)
    {
        gm_pl_vanish();                         // KO'd: the stand is gone with him (v28.2: its vanish)
        return;
    }
    if (k)
    {
        gm_pl_vanish();                         // v28.2: he is hit: the stand goes at once
        return;
    }
    t += 1;
    gm_vs(0, (float)t);
    gm_pl_follow();                             // v28.2: it follows him
    m = gm_pl_mode();
    if (m == 0 && t >= gm_pl_decide())
    {
        m = 0x1;
        if (global4 == 0x155 && global18 == 0 && ControlModule(0x2712, 0x1))
        {
            m = 0x2;
        }
        gm_vs(25, (float)m);
    }
    if (m == 0)
    {
        return;
    }
    h = gm_pl_hit(m);
    if (t == h - 0x1 && m == 0x1 || t == h && m == 0x2)    // v28.2: the hold's search on its pull's first frame
    {
        gm_pl_select();
    }
    if (gm_pl_own_tap(m) && global4 == 0x155 && gm_vi(8) == 0 && t == h)   // v24: no stand report: his own hit
    {
        gm_pl_own_box();
        gm_vs(5, 1.0f);                          // v25: VAR_5 his own hit made (removed 2 frames later)
    }
    if (t == h + 0x2 && gm_vi(5))
    {
        AttackModule(0x2718, 0x4);
        gm_vs(5, 0.0f);
    }
    if (gm_pl_own_tap(m) && t == h + 0x1)        // v24: the stun for the targets (as the script's HitstunMul; v25: 21,
                                                 // less the frame gone)
    {
        s = 0;
        while (s < 0x8)
        {
            if ((gm_pl_tg() & gm_pl_bit(s)) && WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0.5f)   // in hitstun
            {
                WorkModule(0, gm_pl_stun() - 1.0f, 0x0f000058 + 0x8 * s);
            }
            s += 1;
        }
    }
    n = gm_pl_tap_n();
    if (m == 0x2)
    {
        n = gm_vi(31);                          // v28.2: gm_pl_hold_n() or more (a far target)
    }
    if (t == h)
    {
        SoundModule(0x2710, gm_pl_wind_se());     // v28.4: the pull's wind (its first wave)
    }
    if (t == h + n + gm_pl_wind_tail())
    {
        SoundModule(0x2714, gm_pl_wind_se());
    }
    k = gm_pl_k();
    tg = gm_pl_tg();
    if (t >= h && k < n && tg)                   // v25: from the hit's frame (v24: the frame after)
    {
        s = 0;
        while (s < 0x8)
        {
            if (tg & gm_pl_bit(s))
            {
                if (!gm_pl_other(s) || gm_pl_ledge(s))
                {
                    tg = tg & (0xff - gm_pl_bit(s));    // gone, or caught the ledge: let go
                }
                else
                {
                    gm_pl_move(s, n - k);
                    if (k + 0x1 >= n && gm_pl_lift(s))
                    {
                        gm_pl_settle(s);                // v28: on the floor under it, or falling
                    }
                }
            }
            s += 1;
        }
        gm_vs(1, (float)tg);
        gm_vs(3, (float)(k + 0x1));
    }
    if (t >= gm_pl_len(m))
    {
        gm_pl_reset();
    }
}

// the entry points' test: on the ground only while no stand is out
int gm_dl_ok()
{
    if (global18 == 0 && gm_pl_t() > 0)
    {
        return 0;
    }
    return 0x1;
}

// ---- the status (0x155: pre func_2309, main func_2310, loop func_2311, end func_2312)
// VAR_8 the phase: 0 the ground move, 1 the slam's startup, 2 the slam's fall (body hit out), 3 the landing; VAR_9 frames
// in the status (1 on its main's frame); VAR_10 the landing's frames; VAR_11 1 while the landing hit is out; VAR_12 the
// slam's X speed
int gm_dl_ph() { return gm_vi(8); }

float gm_dl_rate() { return 2.25f; }         // SpecialLw (63 frames: its end read at frame 62) in 30
// v25 (the user: "The tap version has too little startup for both Giga Mac and Giga Mac Platinum"): tapped, after the
// decision (frame 8) his stance (SpecialLw's frames 16 - 20: still within 0.05 a frame) is held at gm_dl_slow() to the
// stand's hit (frame 26: motion frame 20, as v24's hit on 10 was), then 2.25 again: Wait asked for on frame 46,
// actionable on 47 (v24's 21 frames after the hit kept: 10 -> 31). Held: 2.25 throughout (actionable on 31)
float gm_dl_slow() { return 0.25f; }
// v28.3 (the user: "make the shockwave only happen after he does the punch in midair. The falling hitbox should also
// be timed to the punch"): the punch = SpecialAirLw's motion frame 19 (his right fist fully out ahead: the swing
// passes him on 18, behind him through 17), move frame 20 (v23 - v28.2: 18, motion 17, the fist still behind him). The
// body hit and the fall from it; a landing before it (no punch yet) has no shockwave: LandingFallSpecial
// gm_dl_early_lag() frames (gm_dl_loop; v23 - v28.2: the slam's landing, its shockwave effect and quake, no hit)
int gm_dl_start() { return 20; }            // the slam's startup: the body hit from this move frame
float gm_dl_early_lag() { return 40.0f; }    // v28.3: a landing before the punch: LandingFallSpecial this long (the
//                                              slam's landing's own 40)
float gm_dl_keep() { return 0.6f; }         // the X speed kept into the slam
float gm_dl_drag() { return 0.985f; }       // ... a frame (the fall: some momentum)
float gm_dl_hop() { return 1.4f; }          // the startup's hop
float gm_dl_hop_g() { return 0.15f; }       // ... its gravity
float gm_dl_fall_g() { return 0.35f; }      // the fall's gravity
float gm_dl_fall_max() { return 5.0f; }     // ... its speed at most
float gm_dl_slam_end() { return 26.0f; }    // the slam animation's last frame (held for the fall)
int gm_dl_land_hit() { return 2; }          // the landing hit's frames
// the body hit (ids 0 ahead / 1 behind: FacingRestrict 3 / 4, both away from him): 12 %, 45 degrees, KBG 75, BKB 70
// v28.3 (the user: "give Giga Mac's air down special more knockback (at least a bit more than enough to send into
// tumble)"): BKB 70 (v23 - v28.2: 45): knockback at 0 % 91.0 on Bowser (weight 135), 92.4 on Mario (98) (v28.2: 66.0 /
// 67.4): tumble (over 80) at every percent; damage, angle and KBG kept
float gm_dl_dmg() { return 12.0f; }
int gm_dl_ang() { return 45; }
int gm_dl_kbg() { return 75; }
int gm_dl_bkb() { return 70; }
// the landing hit (ids 2 ahead / 3 behind: FacingRestrict 3 / 4 with 120 degrees: up and back toward him), grounded
// fighters only (Ground/Air 1), 2 up from his feet (radius 4: his own floor)
float gm_dl_ldmg() { return 6.0f; }
int gm_dl_lang() { return 120; }
int gm_dl_lkbg() { return 30; }
int gm_dl_lbkb() { return 85; }              // v28.3: 85 (v23 - v28.2: 60): knockback at 0 % 91.3 on Bowser, 91.4 on
//                                              Mario (v28.2: 66.3 / 66.4): tumble at every percent

void gm_dl_box(int id, float dmg, int ang, int kbg, int bkb, float r, float y, float z, float y2, float z2, int ga, int fr)
{
    AttackModule(0x272c, id, 0, 0, dmg, ang, kbg, 0, bkb, r, 0.0f, y, z, 0, 0.0f, 1.0f, 1.0f, 0x1, 0, 0, 0x2, 0x1, ga,
                 0x1, 0x4, 0x3f, 0, 0xf, 0, 0x1, 0, 0, 0, 0, 0, fr, 0, 0, 0, 0, 0, 0.0f, y2, z2);
}

void gm_dl_body()
{
    gm_dl_box(0, gm_dl_dmg(), gm_dl_ang(), gm_dl_kbg(), gm_dl_bkb(), 9.0f, 4.0f, 4.0f, 20.0f, 4.0f, 0x3, 0x3);
    gm_dl_box(0x1, gm_dl_dmg(), gm_dl_ang(), gm_dl_kbg(), gm_dl_bkb(), 9.0f, 4.0f, -4.0f, 20.0f, -4.0f, 0x3, 0x4);
}

// v25 (the user: "make it hit the entire floor he's standing on regardless of distance, it should just not hit
// platforms or other ground he is not landing on"): every opponent standing (situation 0, not at the ledge) on the floor
// he lands on, at any distance along it, gets its own box on the landing frame (ids gm_dl_lid(n), 2 frames: a normal
// hitbox of his: his damage, hitlag, effects; intangibility, invincibility and shields as any hit: a shield takes it,
// 6 % of shield and its pushback); v23's two flat boxes (26 ahead / behind, 2 up) are gone. Toward him as v23's: 120
// degrees with FacingRestrict 3 for one ahead of him, 4 behind (each box its own). The same floor (gm_dl_same_floor):
// walked from his feet to the opponent's X in gm_dl_step() steps, a stage line test (tools/line_test_cave.py, LINE_*:
// world, passable platforms included) down through each step from gm_dl_up() over the last floor height to
// gm_dl_down() under it must meet a floor (normal Y >= 0.6), and the floor under the opponent must be within
// gm_dl_ftol() of its feet: a gap, a wall, another ground or a platform over or under the floor ends the walk
float gm_dl_scale() { return 1.09f; }       // his model scale (the box's offsets and sizes are x it)
float gm_dl_step() { return 6.0f; }
float gm_dl_up() { return 6.0f; }
float gm_dl_down() { return 10.0f; }
float gm_dl_ftol() { return 3.0f; }
int gm_dl_walk_max() { return 200; }        // steps (1200 units: past any stage)
float gm_dl_lsize() { return 7.0f; }        // the box's radius (world), on the opponent
float gm_dl_lbody() { return 7.0f; }        // ... this far over its feet

// the box ids, in turn: 2 / 3 (v23's), 0 / 1 (the slam's, gone at the landing), 5, 6, then 4 (the stand's fallback
// hit, only ever out in the ground move)
int gm_dl_lid(int n)
{
    if (n < 0x2)
    {
        return n + 0x2;
    }
    if (n < 0x4)
    {
        return n - 0x2;
    }
    if (n < 0x6)
    {
        return n + 0x1;
    }
    return 0x4;
}

// the floor under x near y (a ray from y + gm_dl_up() to y - gm_dl_down()): 1 (its height in VAR_13) or 0
int gm_dl_probe(float x, float y)
{
    WorkModule(0, x + 0.0f, 0x0f0003d0);
    WorkModule(0, y + gm_dl_up(), 0x0f0003d1);
    WorkModule(0, x + 0.0f, 0x0f0003d2);
    WorkModule(0, y - gm_dl_down(), 0x0f0003d3);
    WorkModule(0, 1.0f, 0x0f0003d4);        // LINE_TEST: Space 1 (world) + 2 x Floors 0 (the platforms too)
    if (WorkModuleF(0, 0x0f0003d4) == 0.0f || WorkModuleF(0, 0x0f0003d8) != 1.0f)
    {
        return 0;
    }
    gm_vs(13, WorkModuleF(0, 0x0f0003d7));
    return 0x1;
}

int gm_dl_same_floor(float x, float y)
{
    float cx;
    float cy;
    float dir;
    int n;
    cx = PostureModuleF(0x1);
    cy = PostureModuleF(0x2);
    dir = 1.0f;
    if (x < cx)
    {
        dir = -1.0f;
    }
    n = 0;
    while (gm_pl_abs(x - cx) > gm_dl_step())
    {
        n += 1;
        if (n > gm_dl_walk_max())
        {
            return 0;
        }
        cx = cx + dir * gm_dl_step();
        if (!gm_dl_probe(cx, cy))
        {
            return 0;
        }
        cy = gm_v(13);
    }
    if (!gm_dl_probe(x, cy))
    {
        return 0;
    }
    return gm_pl_abs(gm_v(13) - y) <= gm_dl_ftol();
}

void gm_dl_land()
{
    int s;
    int n;
    int fr;
    float hx;
    float hy;
    float lr;
    float tx;
    float ty;
    float z;
    float y;
    hx = PostureModuleF(0x1);
    hy = PostureModuleF(0x2);
    lr = PostureModuleF(0);
    n = 0;
    s = 0;
    while (s < 0x8)
    {
        if (n < 0x7 && gm_pl_other(s) && WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + 0x16) == 0.0f &&
            !gm_pl_ledge(s))
        {
            tx = WorkModuleF(0, 0x0f000020 + 0x4 * s);
            ty = WorkModuleF(0, 0x0f000021 + 0x4 * s);
            if (gm_dl_same_floor(tx, ty))
            {
                z = (tx - hx) * lr;
                fr = 0x3;
                if (z < 0)
                {
                    fr = 0x4;
                }
                z = z / gm_dl_scale();
                y = (ty - hy + gm_dl_lbody()) / gm_dl_scale();
                gm_dl_box(gm_dl_lid(n), gm_dl_ldmg(), gm_dl_lang(), gm_dl_lkbg(), gm_dl_lbkb(),
                          gm_dl_lsize() / gm_dl_scale(), y, z, y, z, 0x1, fr);
                n += 1;
            }
        }
        s += 1;
    }
    gm_vs(14, (float)n);                        // VAR_14: the landing boxes out
    gm_vs(11, 1.0f);
}

// the slam's kinetics, every frame: no air control, no motion movement, his X on energy 3 (the X cap off), the hop's /
// the fall's gravity
void gm_dl_kin()
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xc, 0);
    KineticModule(0x11, 0x2, 0, 0);
    KineticModule(0xc, 0x2);
    KineticModule(0x11, 0x3, gm_v(12), 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xb, 0x1);
    if (gm_dl_ph() == 0x1)
    {
        KineticModule(0xf, 0x1, -gm_dl_hop_g());
        KineticModule(0x15, 0x1, gm_dl_fall_max());
    }
    else
    {
        KineticModule(0xf, 0x1, -gm_dl_fall_g());
        KineticModule(0x15, 0x1, gm_dl_fall_max());
    }
}

void gm_dl_begin()
{
    gm_vs(9, 1.0f);
    gm_vs(10, 0.0f);
    gm_vs(11, 0.0f);
    if (global18 == 0)
    {
        gm_vs(8, 0.0f);
        GroundModule(0x2710, 0x2);
        KineticModule(0, 0xf);
        func_22(0x285, 0, gm_dl_rate());
        gm_pl_spawn();
        return;
    }
    gm_vs(8, 1.0f);
    GroundModule(0x2710, 0x5);
    gm_vs(12, KineticModuleF(0, 0x1) * gm_dl_keep());
    WorkModule(0x2710, 0x20000044);              // the air X cap off (energy 3 is his X)
    func_22(0x28d, 0, 1.0f);
    KineticModule(0x11, 0x1, gm_dl_hop());
    gm_dl_kin();
}

void gm_dl_landing()
{
    AttackModule(0x2718, 0);
    AttackModule(0x2718, 0x1);
    GroundModule(0x2710, 0x2);
    KineticModule(0, 0xf);
    KineticModule(0x11, 0x3, 0, 0);
    func_22(0x289, 0, 1.0f);
    if (gm_dl_ph() == 0x2)
    {
        gm_dl_land();
    }
    gm_vs(8, 3.0f);
    gm_vs(10, 0.0f);
}

// 1: the status changed
int gm_dl_loop()
{
    int ph;
    int t;
    int lt;
    int n;
    t = gm_vi(9) + 0x1;
    gm_vs(9, (float)t);
    ph = gm_dl_ph();
    if (ph == 0)
    {
        if (global18 != 0)
        {
            func_16(0xe, 0);
            return 0x1;
        }
        if (gm_pl_mode() == 0x1)                // v25: the tap's held stance
        {
            if (t > gm_pl_decide() && t <= gm_pl_hit(0x1))
            {
                MotionModule(0x4, gm_dl_slow());
            }
            else
            {
                MotionModule(0x4, gm_dl_rate());
            }
        }
        if (MotionModule(0x2712) && !gm_pl_own_wait())   // v24: held for the stand-less hold's own hit
        {
            func_16(0, 0);
            return 0x1;
        }
        return 0;
    }
    if (ph == 0x3)
    {
        lt = gm_vi(10) + 0x1;
        gm_vs(10, (float)lt);
        if (gm_vi(11) && lt >= gm_dl_land_hit())
        {
            n = 0;
            while (n < gm_vi(14))
            {
                AttackModule(0x2718, gm_dl_lid(n));
                n += 1;
            }
            gm_vs(11, 0.0f);
        }
        if (global18 != 0)
        {
            func_16(0xe, 0);
            return 0x1;
        }
        if (MotionModule(0x2712))
        {
            func_16(0, 0);
            return 0x1;
        }
        return 0;
    }
    if (global18 == 0)
    {
        if (ph == 0x1)                           // v28.3: landed before the punch: no shockwave, LandingFallSpecial
        {
            WorkModule(0, gm_dl_early_lag(), 0);
            func_16(0x19, 0);
            return 0x1;
        }
        gm_dl_landing();
        return 0;
    }
    if (ph == 0x1 && t >= gm_dl_start())
    {
        ph = 0x2;
        gm_vs(8, 2.0f);
        gm_dl_body();
    }
    if (ph == 0x2)
    {
        gm_vs(12, gm_v(12) * gm_dl_drag());
        if (MotionModuleF(0x1) >= gm_dl_slam_end())
        {
            MotionModule(0x4, 0.0f);            // the slam's last pose held for the fall
        }
    }
    gm_dl_kin();
    return 0;
}

// any way out of the status: his own air control, gravity and X cap back (the roll-off's own lift keeps the cap off)
void gm_dl_end()
{
    if (gm_dl_ph() == 0)
    {
        return;
    }
    KineticModule(0xb, 0x2);
    KineticModule(0xf, 0x1, -WorkModuleF(0, 0x3000018));
    KineticModule(0x15, 0x1, WorkModuleF(0, 0x3000019));
    if (global64 == 0)
    {
        WorkModule(0x2711, 0x20000044);
    }
    gm_vs(8, 0.0f);
}
