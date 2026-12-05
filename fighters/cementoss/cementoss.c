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

void func_16(int arg0, int arg1)
{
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
                func_16(0x155, 0x1);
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
            cem_ftilt_jab(); // Cementoss: no forward tilt, the jab (was func_16(0x28, 0x1))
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
        if (func_50())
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
                func_16(0x155, 0x1);
                return 0x1;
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
        if (WorkModule(0x15, 0x1e000061) && cem_bounce_dair() == 0)
        {
            func_16(0x34, 0x1);
            return 0x1;
        }
    }
    return 0;
}

// Cementoss v3.4.5 (the user: "down air's bounce doesn't allow Cementoss to act out of it except with a double jump.
// Please allow him to use anything aside from down air out of the bounce"): in the bounce (its JumpAerial, cem_v30 bit
// 4) every action is his (v3.0 - v3.4.4 turned the aerial / special / footstool groups off in it) but the down air:
// an aerial whose stick (or C-stick) is down is left out until he leaves that JumpAerial (another action, or its end
// into Fall)
int cem_bounce_dair()
{
    return cem_v30_get(4) && global4 == 0xc && ControlModule(0x10) == 0x5;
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

// v3.3.6 (the user's list: "back throw's mid-throw hits from Incineroar's Ultimate ThrowB, on the held opponent only, with
// the release re-fitted to Ultimate's launch"): Ultimate's game_throwb hits at frame 28 with a catch-only ATTACK (14 %,
// AttackModule::set_catch_only_all: the held fighter alone; disable_hitlag: no hitstop), then throws at 30 (ATK_HIT_ABS:
// 0 %, 47, KBG 340 / BKB 57). Smash 4 has no catch-only hitbox (a NoGrabRelease one hits bystanders too), so v3.0 -
// v3.3.5 folded the 14 % into the throw (KBG 43 / BKB 110 for the same launch). Now, every frame (his per-frame hook):
// in Throw (0x3E) with the back throw (motion 0x79), on its frame 28, the fighter in Thrown (0x44) nearest him (within
// 40: the one he holds, at his ThrowN) takes the 14 % (its DAMAGE variable, the position variables' slot block: the
// counter updates); the throw at 30 is Ultimate's own again (game.bin, tools/cementoss_borrow.py GAO_HIT), on a percent
// that holds the 14: Ultimate's launch. Its look and sound at 28 as before (sys_crown, the slam, rumble, quake).
// Stateless (his 128 globals): the frame read each frame, the motion stepping 1 a frame (its throw_weight bit unset)
float cem_throwb_at() { return 28.0f; }
float cem_throwb_dmg() { return 14.0f; }

void cem_throwb_hit(float f)
{
    int s;
    int best;
    float bd;
    float dx;
    float dy;
    if (global4 != 0x3e || MotionModule(0x7) != 0x79 || f < cem_throwb_at() || f >= cem_throwb_at() + 1.0f)
    {
        return;
    }
    best = -1;
    bd = 1600.0f;
    s = 0;
    while (s < 8)
    {
        if ((int)(WorkModuleF(0, 0x0f0000ba + 8 * s) + 0.5f) == 0x44 && WorkModuleF(0, 0x0f000023 + 4 * s) != 0)
        {
            dx = WorkModuleF(0, 0x0f000020 + 4 * s) - WorkModuleF(0, 0x0f000000);
            dy = WorkModuleF(0, 0x0f000021 + 4 * s) - WorkModuleF(0, 0x0f000001);
            if (dx * dx + dy * dy < bd)
            {
                bd = dx * dx + dy * dy;
                best = s;
            }
        }
        s += 1;
    }
    if (best >= 0)
    {
        WorkModule(0, WorkModuleF(0, 0x0f000177 + 0x20 * best) + cem_throwb_dmg(), 0x0f000177 + 0x20 * best);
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
    rolloff_hold_update(); // roll-off: the air speed cap off while the stick holds the way he moves (universal mechanics)
    cem_fair_update();     // Cementoss: the forward air's tracking
    cem_v2_frame();        // Cementoss v2: the magazines, his HUD, his articles' mail
    cem_jab_frame();       // Cementoss v2.5: his jab chain (bugs 32 / 36)
    cem_jab_move();        // Cementoss v2.7: the jab's momentum (MHUR's root motion), off an edge as a roll-off
    cem_lift();            // Cementoss v2.5: onto a block growing up under him (bug 33)
    cem_jsq_frame();       // Cementoss v2.5: forward air kept from the jumpsquat (bug 39)
    cem_wr_frame();        // Cementoss v2.6: into the wall run; a wall jump's momentum
    cem_v30_frame();       // Cementoss v3.0: the pummels' turn, the down air bounce's state
    cem_throwb_hit(MotionModuleF(0x1));    // Cementoss v3.3.6: the back throw's mid-throw hit (the held fighter)
    cem_u_frame();         // Cementoss v3.1: the stairs' cooldown and its HUD word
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
    var1 = arg0;
    if (global51 != 0xffffffff)
    {
        if (var1 >= global51 && var1 < global52)
        {
            var1 += WorkModule(0x6, 0x10000048);
        }
        else if (var1 >= global52 && var1 < global53)
        {
            var1 += WorkModule(0x6, 0x10000049);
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
    sv_set_mem(0x1, 0, 0x13, cem_crawl_pre_f);  // Cementoss v2.1: his crawl speeds, then the game's (func_595)
    sv_set_mem(0x1, 0, 0x14, cem_crawl_pre_b);  // (func_596)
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
    sv_set_mem(0x1, 0x2, 0x25, cem_jab_end);    // Cementoss v2.7: a jab carried off an edge (was func_320: empty)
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
    sv_set_mem(0x1, 0x3, 0x13, cem_crawl_init); // Cementoss v2.1: his crawl speeds, then the game's (func_626)
    sv_set_mem(0x1, 0x3, 0x14, cem_crawl_init);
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
}

void func_117()
{
    sv_set_mem(0x1, 0x4, 0x1, func_767);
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
    // Cementoss v2.7: the jab moved by an energy (kinetic 0x6, the roll-off's; his MSC sets it from MHUR's root motion:
    // cem_jab_move) and free to slide off an edge (ground correction 1) instead of Mario's (0xF motion, 0x9)
    StatusModule(0x5, 0, 0x6, 0x1, 0, 0x1, 2.0f, 0x40, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0, 0x1, 0);
    return 0;
}

int func_245()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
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
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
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
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, var0, 0, 0x2, 0x40);
    if (global48 < -0.12f && PostureModuleF(0) == 1.0f || global48 > 0.12f && PostureModuleF(0) == -1.0f)
    {
        PostureModule(0x2710); // reverse facing direction (universal: reverse tilts) (universal mechanics)
    }
    return 0;
}

int func_248()
{
    StatusModule(0x5, 0, 0xf, 0x9, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x10a2, 0, 0x2, 0x40);
    if (global48 < -0.12f && PostureModuleF(0) == 1.0f || global48 > 0.12f && PostureModuleF(0) == -1.0f)
    {
        PostureModule(0x2710); // reverse facing direction (universal: reverse tilts) (universal mechanics)
    }
    return 0;
}

int func_249()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0x180, 0);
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
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200b2, 0, 0, 0);
}

int func_252()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200b2, 0, 0x40, 0);
    return 0;
}

int func_253()
{
    StatusModule(0x5, 0, 0x6, 0x2, 0, 0x1, 0, 0, 0, 0);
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
    StatusModule(0x5, 0, 0x6, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200c2, 0, 0, 0);
    return 0;
}

int func_256()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200c2, 0, 0x40, 0);
    return 0;
}

int func_257()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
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
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, arg0, arg1, arg2, 0x9c0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x200d2, 0, 0, 0);
    return 0;
}

int func_260()
{
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0x4, 0x4, 0x1c1, 0x860);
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
    else if (ComboModule(0) < WorkModule(0x6, 0x13000107) && WorkModule(0x10, 0x21000012) == 0x1)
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
    var1 = ComboModule(0);
    var2 = WorkModule(0x6, 0x13000106);
    if (var1 == 0x1)
    {
        func_22(FighterUtil(0x1e), 0, 1.0f);
        if (global1 != 0x34)
        {
            BattleObject(0xd, 0x2, 0x1, 0x1);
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
    if (WorkModule(0x6, 0x13000108) != 0)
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
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (global18 == 0x2)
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
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
    {
        return;
    }
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x13000109) && WorkModule(0x10, 0x21000010) == 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_276();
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
    if (global18 == 0x2)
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
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2)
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
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0)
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
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x1300010a) && global38 & 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_292();
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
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
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2)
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
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0)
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
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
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
    var0 = WorkModule(0x10, 0x2100001b);
    if (global18 == 0x2)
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
    if (global18 == 0x2)
    {
        func_16(0xe, 0);
        return 0x1;
    }
    else if (global18 == 0)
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
    if (StatusModule(0x6) == 0x1 || ComboModule(0) < WorkModule(0x6, 0x1300010b) && global38 & 0x1 && WorkModule(0x10, 0x2100000d) == 0x1)
    {
        func_308();
    }
    if (CancelModule(0x2713) == 0x1 && func_39() != 0)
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

void func_310()
{
    int var0;
    var0 = 0x68;
    var0 = func_311();
    func_22(var0, 0, 1.0f);
    WorkModule(0x7, var0, 0x11000002);
}

int func_311()
{
    int var0;
    int var1;
    if (cem_fair_jsq == 2)              // Cementoss v2.5 (bug 39): a forward air kept from the jumpsquat
    {
        cem_fair_jsq = 0;
        cem_fair_gnd = 0;
        BattleObject(0xd, 0x2, 0xf);
        return 0x69;
    }
    cem_fair_gnd = 0;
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
    if (cem_fair_stay())                // Cementoss v2.5 (bug 40): forward air goes on on the ground until MHUR's landing
    {
        return 0;
    }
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
    if (cem_dair_frame())  // Cementoss v3.0: the down air's sweetspot bounce
    {
        return;
    }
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
    rolloff_slid_off();
    func_383();
}

void func_382()
{
    rolloff_slid_off();
    func_383();
}

// roll-off: slid off an edge (into Fall, or an attack buffered off the edge) -> no air speed cap (universal
// mechanics). Cementoss v2.7: the rolls' ends' code, shared with his jab's end (cem_jab_end)
void rolloff_slid_off()
{
    if (global6 == 0xe || StatusModule(0x1) == 0x2)
    {
        WorkModule(0x13, 0x1, 0x20000044);
        global63 = 1; // roll-off: the speed carried off x rolloff_air_speed_mult(), once (rolloff_fall_speed)
        global64 = 1; // roll-off: the cap stays off while the stick holds the way he moves (rolloff_hold_update)
        rolloff_dir = 0; // roll-off: that way, from his movement once he's off (rolloff_hold_update)
    }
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
    StatusModule(0x5, 0, 0xf, 0x2, 0, 0x1, 0, 0, 0, 0);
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
    if (WorkModule(0x15, 0x1e000099))
    {
        func_16(0xb, 0);
        return;
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (global18 == 0x2)
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000064))
    {
        if (global24 & 0x4000)
        {
            if (global18 == 0 && cem_can_u())   // Cementoss v3.1: off its cooldown only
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
    if (cem_v30_get(2))     // Cementoss v3.0: the down air's bounce (Greninja's: his JumpAerial back motion), his
    {                       // double jump kept. v3.4.5: everything but the down air out of it (cem_bounce_dair)
        cem_v30_set(2, 0);
        cem_v30_set(4, 1);
        func_496(0x1e, 0x1);
    }
    else
    {
        cem_v30_set(4, 0);  // v3.4.5: a jump out of the bounce (a new JumpAerial) is no longer the bounce
        func_496(0, 0);
    }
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
    func_502();
    rolloff_fall_speed(); // roll-off: speed carried off the ledge x rolloff_air_speed_mult() (universal mechanics)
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
    if (WorkModule(0x10, 0x2100000e) == 0)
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
                cem_ftilt_jab(); // Cementoss: no forward tilt, the jab (was func_16(0x28, 0x1))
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
    if (cem_wr_try())                   // Cementoss v2.6.1: the wall run before Smash's wall stop
    {
        return 0x1;
    }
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
                    func_16(0x155, 0x1);
                    return 0x1;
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
    // Cementoss v2.2 (the user: MHUR's emotes don't lock him): his taunts are actionable from their first frame: the
    // ground transitions (walk, dash, jump, attacks, specials, shield, grab, dodges: the Wait status's func_39) on
    if (global18 == 0)
    {
        func_38();
        // v2.3 (the user's bug 18: a taunt froze the game on its first frame): the taunt's own button is still down on
        // its first frame, and func_39's taunt transitions (func_52) went straight back into the taunt, whose main runs
        // this loop again at once: an endless re-entry. The three taunt transitions stay off inside a taunt.
        WorkModule(0x1b, 0x1e000039);
        WorkModule(0x1b, 0x1e00003a);
        WorkModule(0x1b, 0x1e00003b);
        if (func_39() != 0)
        {
            return;
        }
    }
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
    StatusModule(0x5, 0, 0xe, 0x3, 0, 0x1, arg0, arg1, arg2, 0);
    StatusModule(0x2713, 0x1, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0x8000000);
    return 0;
}

int func_699()
{
    StatusModule(0x5, 0, 0xf, 0x3, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0, 0x1, 0, 0, 0, 0x1000010, 0, 0);
    return 0;
}

int func_700()
{
    StatusModule(0x5, 0, 0x1b, 0x3, 0, 0x1, 0, 0, 0, 0);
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
                    cem_ftilt_jab(); // Cementoss: no forward tilt, the jab (was func_16(0x28, 0x1))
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
    if (var1)
    {
        KineticModule(0, 0x46);
    }
    else
    {
        KineticModule(0, 0xe);
    }
    func_762(var0, 0x12, 0x1000007, 1.0f, 0x1000008, 0);
    if (var1)
    {
        var2 = WorkModuleF(0, 0x1000007);
        if (func_13(var2) < 1.0f)
        {
            var3 = WorkModuleF(0, 0x200021d);
            WorkModule(0, PostureModuleF(0) * var3 + 0, 0x1000007);
        }
    }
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
    var1 = WorkModuleF(0, 0x1000007);
    func_774(var1, var0, WorkModuleF(0, 0x3000009), WorkModuleF(0, 0x300000a), WorkModuleF(0, 0x200000f), 0x1000007, 1.0f, 0);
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

void func_768()
{
    CameraModule(0x1);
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
    if (cem_tech_try())                 // Cementoss v2: the air tech (Jump in tumble)
    {
        return 0x1;
    }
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
    func_22(cem_pummel_motion(), 0, 1.0f);   // Cementoss v3.0: Peach's jab 1 / jab 2 in turn (was 0x76)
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
                    func_16(0x155, 0x1);
                    return;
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
    global28 = cem_can_a;   // Cementoss v2: a special only with a magazine shot
    global25 = cem_can_b;
    global27 = cem_can_g;
    global26 = cem_can_u;   // Cementoss v3.1: the up special only off its cooldown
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
    global7 = 0x159;
    func_2240();
    func_2243();
    func_2244();
    func_2245();
    func_2246();
    func_2247();
    func_2248();
    func_2241();
    func_2249();
}

void func_2243()
{
    sv_set_mem(0x1, 0, 0x152, func_2250);
    sv_set_mem(0x1, 0, 0x153, func_2251);
    sv_set_mem(0x1, 0, 0x155, func_2252);
    sv_set_mem(0x1, 0, 0x154, func_2286);
    sv_set_mem(0x1, 0, 0x156, func_2255);
    sv_set_mem(0x1, 0, 0x157, func_2253);
    sv_set_mem(0x1, 0, 0x158, cem_wr_pre);     // Cementoss v2.6: the wall run (was F.L.U.D.D.'s shot, func_2254)
}

void func_2244()
{
    sv_set_mem(0x1, 0x1, 0x152, cem_a_main);    // Cementoss v2: alpha (was Mario's fireball, func_2256)
    sv_set_mem(0x1, 0x1, 0x153, cem_b_main);    // beta (was the cape, func_2259)
    sv_set_mem(0x1, 0x1, 0x155, cem_g_main);    // gamma (was F.L.U.D.D.'s start, func_2265)
    sv_set_mem(0x1, 0x1, 0x154, cem_u_main);    // Cementoss v3.1: the cement stairs (was Super Jump Punch, func_2287)
    sv_set_mem(0x1, 0x1, 0x156, func_2276);
    sv_set_mem(0x1, 0x1, 0x157, cem_tech_main); // Cementoss v2: the air tech (was F.L.U.D.D.'s charge, unused since v2)
    sv_set_mem(0x1, 0x1, 0x158, cem_wr_main);  // Cementoss v2.6: the wall run (func_2272)
}

void func_2245()
{
    sv_set_mem(0x1, 0x2, 0x152, cem_end);       // Cementoss v2 (Mario's: func_2279, func_2280, func_2282 the pump)
    sv_set_mem(0x1, 0x2, 0x153, cem_end);
    sv_set_mem(0x1, 0x2, 0x155, cem_end);
    sv_set_mem(0x1, 0x2, 0x154, cem_u_end);     // Cementoss v3.1 (func_2289)
    sv_set_mem(0x1, 0x2, 0x156, func_2285);
    sv_set_mem(0x1, 0x2, 0x157, cem_tech_end);
    sv_set_mem(0x1, 0x2, 0x158, cem_wr_end);   // Cementoss v2.6 (func_2284)
    sv_set_mem(0x1, 0x2, 0x14d, func_2290);
}

void func_2246()
{
    sv_set_mem(0x1, 0x3, 0x153, cem_nop);       // Cementoss v2: the cape's air stall gone (func_2262)
    sv_set_mem(0x1, 0x3, 0x158, cem_nop);      // Cementoss v2.6 (func_2275: F.L.U.D.D.'s push back)
}

void func_2247()
{
    sv_set_mem(0x1, 0x4, 0x153, cem_nop);       // ... and its air speeds (func_2264)
}

void func_2248()
{
    sv_set_mem(0x1, 0x6, 0x153, cem_nop);       // ... and its mantle article (func_2281)
}

void func_2249()
{
    global51 = 0x211;
    global52 = 0x219;
    global53 = 0x221;
    global54 = 0x229;
    global55 = 0x249;
}

int func_2250()
{
    func_69();
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x11192, 0x1000, 0x80, 0x1000);
    return 0;
}

int func_2251()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1412, 0x1000, 0x200, 0x1000);
    return 0;
}

int func_2252()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0, 0x400, 0x1000);
    return 0;
}

int func_2253()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0, 0x400, 0);
    return 0;
}

int func_2254()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1000004b);
    var1 = 0x10001;
    if (0x1 == var0)
    {
        var1 = 0x11432;
    }
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, var1, 0, 0x400, 0);
    return 0;
}

int func_2255()
{
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0, 0, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1442, 0x1003e2, 0, 0);
    return 0;
}

void func_2256()
{
    func_78(func_2257);
}

void func_2257()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2258();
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
    if (MotionModule(0x2712))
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
}

void func_2258()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x9);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x211);
        }
        else
        {
            func_22(0x211, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
    else
    {
        KineticModule(0, 0);
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x215);
        }
        else
        {
            func_22(0x215, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

void func_2259()
{
    func_33();
    func_78(func_2260);
}

void func_2260()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2261();
    }
    if (func_56())
    {
        return 0x1;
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
    if (MotionModule(0x2712))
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
}

void func_2261()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x9);
        func_100(0);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x219);
        }
        else
        {
            func_22(0x219, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
    else
    {
        GroundModule(0x2710, 0x5);
        func_100(0x4);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x21d);
            func_2263();
        }
        else
        {
            func_22(0x21d, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

void func_2262()
{
    int var0;
    var0 = MotionModule(0x7);
    if (var0 != 0x219 && var0 != 0x21a && var0 != 0x21b && var0 != 0x21c)
    {
        WorkModule(0x2711, 0x2100000f);
    }
    else
    {
        WorkModule(0x2710, 0x2100000f);
    }
    if (StatusModule(0x1) == 0x2)
    {
        func_2263();
    }
    else
    {
        
    }
}

void func_2263()
{
    float var0;
    float var1;
    var0 = KineticModuleF(0, 0x1);
    var1 = KineticModuleF(0x1, 0x1);
    var0 /= WorkModuleF(0, 0x6000000);
    KineticModule(0xe, 0x3, 0x6, var0, 0, 0, 0, 0);
    KineticModule(0x10, 0x3, WorkModuleF(0, 0x6000001), 0);
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x1, 0, 0, var1, 0, 0, 0);
    KineticModule(0xb, 0x1);
    sys_35(0x1, 0x2);
    sys_35(0x1, 0);
}

void func_2264()
{
    float var0;
    float var1;
    float var2;
    float var3;
    if (StatusModule(0x1) == 0x2)
    {
        KineticModule(0xb, 0x1);
        if (WorkModule(0x2712, 0x2100000e) == 0x1)
        {
            if (WorkModule(0x2712, 0x2100000f) == 0)
            {
                WorkModule(0x2710, 0x2100000f);
                var0 = KineticModuleF(0xb, 0x1);
                if (WorkModule(0x2712, 0x20000078) == 0)
                {
                    WorkModule(0x2710, 0x20000078);
                    var0 = WorkModuleF(0, 0x6000002);
                }
                else
                {
                    var0 = 0;
                }
                KineticModule(0x11, 0x1, var0);
            }
            var1 = -WorkModuleF(0, 0x6000003);
            var2 = WorkModuleF(0, 0x6000004);
            KineticModule(0xf, 0x1, var1);
            KineticModule(0x14, 0x1, var2);
        }
        else
        {
            var1 = -WorkModuleF(0, 0x3000018);
            var3 = WorkModuleF(0, 0x3000019);
            KineticModule(0xf, 0x1, var1);
            KineticModule(0x14, 0x1, var3);
        }
    }
}

void func_2265()
{
    int var0;
    if (ArticleModule(0, 0x2) == 0)
    {
        ArticleModule(0x2710, 0x2);
    }
    ArticleModule(0x2713, 0x2, 0);
    WorkModule(0x7, 0xffffffff, 0x10000084);
    var0 = 0 + WorkModule(0x6, 0x1000004b);
    ArticleModule(0x2715, 0x2, var0, 0);
    func_78(func_2266);
}

void func_2266()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2267();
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
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x6, 0x10000083) >= WorkModule(0x6, 0x18000000))
        {
            func_16(0x158, 0);
            return;
        }
    }
    if (MotionModule(0x2712))
    {
        func_16(0x157, 0);
        return;
    }
}

void func_2267()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x2);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x229);
        }
        else
        {
            func_22(0x229, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
    else
    {
        KineticModule(0, 0xa);
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x239);
        }
        else
        {
            func_22(0x239, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

void func_2268()
{
    int var0;
    ControlModule(0x271f);
    var0 = 0x4 + WorkModule(0x6, 0x1000004b);
    ArticleModule(0x2715, 0x2, var0, 0);
    if (!StopModule(0x1))
    {
        func_2271();
    }
    global16 = func_2271;
    func_78(func_2269);
}

void func_2269()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2270();
    }
    if (global38 & 0x4)
    {
        func_16(0x158, 0x1);
        return;
    }
    if (global18 == 0x2)
    {
        if (global38 & 0x40)
        {
            func_16(0xe, 0x1);
            return;
        }
        if (WorkModule(0x6, 0x10000083) >= WorkModule(0x6, 0x18000000))
        {
            func_16(0xe, 0);
            return;
        }
    }
    if (global18 == 0)
    {
        if (global38 & 0x40)
        {
            func_16(0, 0x1);
            return;
        }
        if (WorkModule(0x6, 0x10000083) >= WorkModule(0x6, 0x18000000))
        {
            func_16(0, 0);
            return;
        }
    }
    if (global31 & 0x4000)
    {
        if (global18 == 0)
        {
            func_16(0x20, 0x1);
            return;
        }
    }
    if (global31 & 0x8000)
    {
        if (global18 == 0)
        {
            func_16(0x21, 0x1);
            return;
        }
    }
}

void func_2270()
{
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x2);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x22d);
        }
        else
        {
            func_22(0x22d, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x16, 0x1e00009a);
        WorkModule(0x17, 0x1e00009b);
    }
    else
    {
        KineticModule(0, 0xa);
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x23d);
        }
        else
        {
            func_22(0x23d, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x16, 0x1e00009b);
        WorkModule(0x17, 0x1e00009a);
    }
}

void func_2271()
{
    if (WorkModule(0x6, 0x10000083) < WorkModule(0x6, 0x18000000))
    {
        WorkModule(0x9, 0x10000083);
        if (WorkModule(0x6, 0x10000083) >= WorkModule(0x6, 0x18000000))
        {
            BattleObject(0x3e9);
            BattleObject(0x3ea);
            BattleObject(0x75);
        }
    }
}

void func_2272()
{
    int var0;
    if (WorkModule(0x6, 0x10000083) < WorkModule(0x6, 0x18000001))
    {
        WorkModule(0x7, 0x231, 0x11000002);
        WorkModule(0x7, 0x241, 0x11000003);
        var0 = 0x8 + WorkModule(0x6, 0x1000004b);
        ArticleModule(0x2715, 0x2, var0, 0);
    }
    else
    {
        WorkModule(0x7, 0x235, 0x11000002);
        WorkModule(0x7, 0x245, 0x11000003);
        var0 = 0xc + WorkModule(0x6, 0x1000004b);
        ArticleModule(0x2715, 0x2, var0, 0);
    }
    ArticleModule(0x2713, 0x2, 0x1);
    func_78(func_2273);
}

void func_2273()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2274();
    }
    if (WorkModule(0x15, 0x1e000000))
    {
        if (CancelModule(0x2713) == 0x1 && func_39() != 0)
        {
            return;
        }
        if (MotionModule(0x2712))
        {
            func_16(0, 0);
            return;
        }
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (CancelModule(0x2713) == 0x1 && func_41() != 0)
        {
            return;
        }
        if (MotionModule(0x2712))
        {
            func_16(0xe, 0);
            return;
        }
    }
}

void func_2274()
{
    int var0;
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x2);
        var0 = WorkModule(0x6, 0x11000002);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(var0);
        }
        else
        {
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x16, 0x1e000000);
        WorkModule(0x17, 0x1e000002);
    }
    else
    {
        KineticModule(0, 0);
        GroundModule(0x2710, 0x5);
        var0 = WorkModule(0x6, 0x11000003);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(var0);
        }
        else
        {
            func_22(var0, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
        WorkModule(0x16, 0x1e000002);
        WorkModule(0x17, 0x1e000000);
    }
}

void func_2275()
{
    float var0;
    float var1;
    float var2;
    float var3;
    var0 = (float)WorkModule(0x6, 0x10000083);
    var1 = (float)WorkModule(0x6, 0x18000000);
    var2 = var0 / var1;
    BattleObject(0x3e8, var2);
    var3 = var0 * WorkModuleF(0, 0x8000002);
    KineticModule(0x2710, -var3, 0, 0);
}

void func_2276()
{
    BattleObject(0x25);
    AreaModule(0x2710, 0);
    WorkModule(0x16, 0x1e000000);
    WorkModule(0x16, 0x1e000002);
    func_78(func_2277);
}

void func_2277()
{
    if (StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        func_2278();
    }
    if (WorkModule(0x15, 0x1e000000))
    {
        if (MotionModule(0x2712))
        {
            if (global18 == 0)
            {
                func_16(0, 0);
            }
        }
    }
    if (WorkModule(0x15, 0x1e000002))
    {
        if (MotionModule(0x2712))
        {
            if (global18 == 0x2)
            {
                func_16(0xe, 0);
            }
        }
    }
}

void func_2278()
{
    if (global18 == 0)
    {
        KineticModule(0, 0xf);
        GroundModule(0x2710, 0x1);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x249);
        }
        else
        {
            func_22(0x249, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
    else
    {
        KineticModule(0, 0x11);
        GroundModule(0x2710, 0x5);
        if (WorkModule(0x2712, 0x2100000d))
        {
            func_23(0x24a);
        }
        else
        {
            func_22(0x24a, 0, 1.0f);
            WorkModule(0x2710, 0x2100000d);
        }
    }
}

void func_2279()
{
    
}

void func_2280()
{
    
}

void func_2281()
{
    ArticleModule(0x2712, 0x1);
}

void func_2282()
{
    int var0;
    var0 = global6;
    if (var0 != 0x157)
    {
        if (var0 != 0x158)
        {
            ArticleModule(0x2713, 0x2, 0);
            WorkModule(0x7, WorkModule(0x6, 0x18000003), 0x10000084);
        }
        if (var0 == 0x158)
        {
            EffectModule(0x2727, 0x1a);
        }
    }
}

void func_2283()
{
    int var0;
    var0 = global6;
    if (var0 != 0x158)
    {
        ArticleModule(0x2713, 0x2, 0);
        WorkModule(0x7, WorkModule(0x6, 0x18000003), 0x10000084);
    }
    if (var0 == 0 || var0 == 0xe)
    {
        if (WorkModule(0x6, 0x10000083) >= WorkModule(0x6, 0x18000000))
        {
            EffectModule(0x2726, 0x1a);
        }
    }
    else if (var0 == 0x158)
    {
        EffectModule(0x2727, 0x1a);
    }
    else if (var0 == 0x20 || var0 == 0x21)
    {
        
    }
    else
    {
        WorkModule(0x7, 0, 0x10000083);
    }
}

void func_2284()
{
    WorkModule(0x7, 0, 0x10000083);
    WorkModule(0x7, WorkModule(0x6, 0x18000003), 0x10000084);
    ArticleModule(0x2713, 0x2, 0);
}

void func_2285()
{
    ArticleModule(0x2719, 0x3);
    BattleObject(0x26);
    func_111();
}

int func_2286()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1000004a);
    var1 = 0x1422;
    if (0x1 == var0)
    {
        var1 = 0;
    }
    StatusModule(0x5, 0xffffffff, 0x32, 0x7, 0x4, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, var1, 0, 0x100, 0x1000);
    return 0;
}

void func_2287()
{
    int var0;
    WorkModule(0x7, 0x221, 0x11000002);
    WorkModule(0x7, 0x225, 0x11000003);
    WorkModule(0, WorkModuleF(0, 0x7000000), 0x1000006);
    WorkModule(0, WorkModuleF(0, 0x7000001), 0x1000007);
    WorkModule(0, WorkModuleF(0, 0x7000002), 0x1000008);
    WorkModule(0, WorkModuleF(0, 0x7000007), 0x100000d);
    WorkModule(0, WorkModuleF(0, 0x7000009), 0x100000a);
    WorkModule(0, WorkModuleF(0, 0x7000008), 0x1000009);
    WorkModule(0, WorkModuleF(0, 0x700000a), 0x100000b);
    WorkModule(0, WorkModuleF(0, 0x7000005), 0x100000c);
    WorkModule(0x7, WorkModule(0x6, 0x17000006), 0x11000005);
    var0 = WorkModule(0x6, 0x1000004a) + 0x8;
    if (var0 == 0x8 || var0 == 0x9)
    {
        WorkModule(0x2710, 0x21000011);
    }
    WorkModule(0, WorkModuleF(0, 0x7000003) + 0, 0x100000e);
    WorkModule(0, WorkModuleF(0, 0x7000004) + 0, 0x100000f);
    printf("parameter test landing frame: %d pass mul: %f air pass mul: %f", WorkModule(0x6, 0x17000006), WorkModuleF(0, 0x7000007), WorkModuleF(0, 0x700000a));
    printf("stick x: %f dir stick x: %f dir mul: %f", WorkModuleF(0, 0x7000000), WorkModuleF(0, 0x7000001), WorkModuleF(0, 0x7000002));
    printf("fall x mul: %f accel y: %f", WorkModuleF(0, 0x7000005), WorkModuleF(0, 0x7000009));
    WorkModule(0x7, 0x10, 0x11000004);
    func_2292();
    func_78(func_2288);
}

void func_2288()
{
    func_2293();
}

void func_2289()
{
    
}

void func_2290()
{
    EffectModule(0x2733, 0x1e, 0x1);
    func_691();
}

void func_2291()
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

void func_2292()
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
        func_2291();
    }
    global16 = func_2291;
}

void func_2293()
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
// rolloff_start_frame(), 0 at frame 27); kinetic 0x6 so the animation doesn't move Cementoss.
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
// Cementoss v1 (fighters/cementoss/README.md): Mario's MSC + the universal mechanics + these.
// ===================================================================

// ---- No forward tilt: a forward-tilt input does the jab (the user). Every place Mario's MSC went into AttackS3 (0x28:
// standing, the squat's and the walk's ground checks) goes into the jab (Attack11, 0x25) instead; the stick held back
// turns him first, as the forward tilt's own back input did.
// ---- v2.5 (the user's bugs 32 / 36: jab 2 / 3 unusable in game): his own chain, not Mario's combo flags. Every frame
// (the per-frame hook: cem_v2_frame) in Attack (0x25): which jab it is from its motion (0x50 / 0x51 / 0x52: func_269's),
// a fresh attack press (ControlModule 0x2710: pressed this frame) from the jab's 2nd frame to the end of MHUR's input
// span (ANS_AttackComboInputSpan: jab 1 to 33.4, jab 2 to 28.0) is remembered, and at MHUR's chain frame
// (AN_AttackComboChain: jab 1 28.4, jab 2 23.1 -> 28 / 23) the next jab starts there and then: the combo count put to
// this jab's (ComboModule reset, then counted up) and func_269 run (it counts one more and plays that jab's motion,
// clearing the hitboxes and the status flags, as Mario's own chain does). The ACMD sets no combo flag any more, so
// Mario's own chaining (a press while 0x2100000D is on, or held through a hit) never fires. A press after the span
// does nothing until the IASA (44 / 36: Smash's own cancel, a new jab)
int cem_jab_m;
int cem_jab_bits;       // v2.6.1 (the 128-global limit): 1 a press kept, 2 the jab's first frame, 4 the button held last
                        // frame (a press = held now, not then: whatever "trigger" means); v3.4.4: 8 the chain has a
                        // landed hit (cem_jab_hold)
int cem_jab_get(int b)
{
    return (cem_jab_bits / b) % 2;
}

void cem_jab_set(int b, int v)
{
    cem_jab_bits = cem_jab_bits - cem_jab_get(b) * b + v * b;
}
int cem_jab_debug() { return 0; }       // 1 in the jab debug build (cementoss_v2_5_jabdebug): a sound when a press is
                                        // kept (Special_L01) and when the chain fires (Special_L02)

int cem_jab_n()                         // the jab playing: 1 / 2 / 3
{
    int m;
    m = MotionModule(0x7);
    if (m == 0x52)
    {
        return 3;
    }
    if (m == 0x51)
    {
        return 2;
    }
    return 1;
}

int cem_jab_span(int n)                 // MHUR's ANS_AttackComboInputSpan end (Smash frames 33.4 / 28.0)
{
    if (n <= 1)
    {
        return 33;
    }
    return 28;
}

int cem_jab_chain(int n)                // MHUR's AN_AttackComboChain (28.4 / 23.1)
{
    if (n <= 1)
    {
        return 28;
    }
    return 23;
}

// v3.3 (the user: "move him much more forward"): jab 1's travel x cem_jab1_travel() (about 15 -> 37 units), its speed
// cap cem_jab1_max_speed(); jabs 2 / 3 unchanged
float cem_jab1_travel() { return 2.5f; }
float cem_jab1_max_speed() { return 3.0f; }

float cem_jab_travel(int n)
{
    if (n == 1)
    {
        return cem_jab1_travel();
    }
    return 1.0f;
}

// ---- v2.7: the jab's momentum (MHUR's root motion: the montages move him by the clip's Root; his Smash motions have
// none) and its edge (the user: "edge cancellable and retain their momentum, similar to how our rolloff works").
// Every frame of a jab his energy 3 speed (the Attack status's kinetic type is now the roll's 0x6) is the root
// motion's travel that frame, along his facing; ground correction 1 lets it slide off an edge, where Attack's own loop
// (func_270: in the air -> Fall) ends it and the speed carries into Fall as a roll-off's does; its end (cem_jab_end)
// then takes the roll-off's marks (rolloff_slid_off: the air speed cap off while the stick holds his way,
// rolloff_air_speed_mult() once in Fall)
void cem_jab_move()
{
    float f;
    int n;
    if (global4 != 0x25 || global18 != 0)
    {
        return;
    }
    n = cem_jab_n();
    f = MotionModuleF(0x1);
    if (f < 1.0f)
    {
        f = 1.0f;
    }
    cem_drop_launch();                  // v3.4.3
    KineticModule(0x11, 0x3, PostureModuleF(0) * cem_jab_fwd(cem_jab_travel(n) * ((cem_jab_d(n, f) -
                                                         cem_jab_d(n, f - 1.0f)) +
                                                         PostureModuleF(0) * cem_jab_chase(n, f)), n), 0);
}

// v2.9 (the user: "make the jab clamp speed down past a certain extent and give it tracking in front of Cementoss so
// that he can't pass the opponent"): his forward speed from a jab (the root motion + the chase) at most
// cem_jab_max_speed(); and never past the opponent in front (the nearest in front within 652.4, cem_fair_find): he
// stops where his front meets theirs (cem_jab_stop(): his half width 8 + theirs ~4, well inside the jab's 22.2 reach)
float cem_jab_max_speed() { return 1.5f; }
float cem_jab_stop() { return 12.0f; }
float cem_jab_fwd(float v, int n)       // v: forward (along his facing); capped, then cut at the opponent in front
{
    int s;
    float lim;
    float cap;
    cap = cem_jab_max_speed();
    if (n == 1)
    {
        cap = cem_jab1_max_speed();
    }
    if (v > cap)
    {
        v = cap;
    }
    s = cem_fair_find();
    if (s && v > 0)
    {
        s = s - 1;
        lim = (WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000)) * PostureModuleF(0) -
              cem_jab_stop();
        if (lim < 0)
        {
            lim = 0;
        }
        if (v > lim)
        {
            v = lim;
        }
    }
    return v;
}

// ---- v2.7 (phase 2, MHUR.exe READ): the jabs' ANS_AttackChase. Its NotifyBegin (0x143db47e0) hands the notify's
// fields to UCharacterAttackComponent::StartChase (0x143deb410); the character's handler (0x143d5c9a0) sets the move
// speed when _enableSetSpeed (default true: the class constructor 0x143d97f40) through 0x143e80d60: from _initialSpeed
// (default 0) to _lastSpeed linearly over _speedSpan (acceleration (last - initial) / span, clamped); each tick
// (0x143d498a0) the move's direction is turned toward the target at _turnRate (1.0: straight at it each frame,
// 0x143a752c0) and the chase ends (0x143deb820) when within _endDistance (the jabs' 0) or past the target; its end
// (0x143d5c860) with _clearSpeedAsEnd (default true) runs the inertia (0x143e691f0): the speed x _inertiaRate (1.0)
// falling linearly to 0 over _inertiaSpan. The jabs: _lastSpeed 1000 cm/s (2.175 a frame), _speedSpan 0.2 s (12
// frames), _inertiaSpan 0.1 s (6), windows Smash frames 2 - 14 / 2 - 11.4 / 2 - 12. The target: the Melee BP's (as the
// forward air's: the nearest in front within MHUR's 652.4, cem_fair_find); none: no chase (the end check passes at
// once). On the ground, across only; his turning toward it (the notify's turn) left out: a target in front only.
// State in cem_jab_bits / 8 (the 128-global limit): 0 not looked yet, 1 - 8 the target's slot + 1, 9 none, 10 + 10 x
// the frame it ended at
float cem_jab_cv() { return 2.175f; }   // _lastSpeed 1000 cm/s
float cem_jab_cspan() { return 12.0f; } // _speedSpan 0.2 s
float cem_jab_cin() { return 6.0f; }    // _inertiaSpan 0.1 s
float cem_jab_cend(int n)               // the window's end (Smash frame)
{
    if (n == 2)
    {
        return 11.4f;
    }
    if (n == 3)
    {
        return 12.0f;
    }
    return 14.0f;
}

float cem_jab_cs(float f)               // the chase speed at frame f (0 -> 2.175 over 12 frames from frame 2)
{
    float u;
    u = (f - 2.0f) / cem_jab_cspan();
    if (u < 0)
    {
        u = 0;
    }
    if (u > 1.0f)
    {
        u = 1.0f;
    }
    return cem_jab_cv() * u;
}

void cem_jab_cset(int v)
{
    cem_jab_bits = cem_jab_bits % 8 + 8 * v;
}

float cem_jab_chase(int n, float f)     // his chase speed this frame, signed (world X)
{
    int st;
    int s;
    float dx;
    float v;
    float fe;
    st = cem_jab_bits / 8;
    if (f < 2.0f)
    {
        cem_jab_cset(0);
        return 0;
    }
    if (st == 0)
    {
        st = cem_fair_find();
        if (st == 0)
        {
            st = 9;
        }
        cem_jab_cset(st);
    }
    if (st == 9)
    {
        return 0;
    }
    if (st >= 10)                       // ended: the inertia
    {
        fe = (float)(st - 10) * 0.1f;
        v = cem_jab_cs(fe) * (1.0f - (f - fe) / cem_jab_cin());
        if (v < 0)
        {
            return 0;
        }
        return PostureModuleF(0) * v;
    }
    s = st - 1;
    dx = 0;
    if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0)
    {
        dx = (WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000)) * PostureModuleF(0);
    }
    if (dx <= cem_jab_stop() || f > cem_jab_cend(n))    // there (v2.9: his front at theirs) / gone / the window's end
    {
        cem_jab_cset(10 + (int)(f * 10.0f));
        return PostureModuleF(0) * cem_jab_cs(f);
    }
    return PostureModuleF(0) * cem_jab_cs(f);  // (MHUR's step isn't cut at the target: it ends the frame after it)
}

void cem_jab_end()
{
    rolloff_slid_off();
}

// ---- generated: tools/cementoss_jab_root.py (MHUR's jab root motion: units forward by Smash frame f) ----
float cem_jab_d(int n, float f)
{
    if (n == 1)                        // at001_Attack1: 16.0 units in all
    {
        if (f <= 6.80f)
        {
            return 0.000f + (0.539f) * (f - 0.00f) / 6.80f;
        }
        if (f <= 8.80f)
        {
            return 0.539f + (1.409f) * (f - 6.80f) / 2.00f;
        }
        if (f <= 10.80f)
        {
            return 1.948f + (1.969f) * (f - 8.80f) / 2.00f;
        }
        if (f <= 12.40f)
        {
            return 3.917f + (2.218f) * (f - 10.80f) / 1.60f;
        }
        if (f <= 14.00f)
        {
            return 6.135f + (2.824f) * (f - 12.40f) / 1.60f;
        }
        if (f <= 15.60f)
        {
            return 8.959f + (1.912f) * (f - 14.00f) / 1.60f;
        }
        if (f <= 17.20f)
        {
            return 10.871f + (0.332f) * (f - 15.60f) / 1.60f;
        }
        if (f <= 18.80f)
        {
            return 11.203f + (0.125f) * (f - 17.20f) / 1.60f;
        }
        if (f <= 47.60f)
        {
            return 11.328f + (0.032f) * (f - 18.80f) / 28.80f;
        }
        if (f <= 49.20f)
        {
            return 11.360f + (0.024f) * (f - 47.60f) / 1.60f;
        }
        if (f <= 50.80f)
        {
            return 11.384f + (0.033f) * (f - 49.20f) / 1.60f;
        }
        if (f <= 52.40f)
        {
            return 11.417f + (0.043f) * (f - 50.80f) / 1.60f;
        }
        if (f <= 54.00f)
        {
            return 11.460f + (0.056f) * (f - 52.40f) / 1.60f;
        }
        if (f <= 55.60f)
        {
            return 11.516f + (0.070f) * (f - 54.00f) / 1.60f;
        }
        if (f <= 57.20f)
        {
            return 11.586f + (0.085f) * (f - 55.60f) / 1.60f;
        }
        if (f <= 58.80f)
        {
            return 11.671f + (0.164f) * (f - 57.20f) / 1.60f;
        }
        if (f <= 60.40f)
        {
            return 11.835f + (0.288f) * (f - 58.80f) / 1.60f;
        }
        if (f <= 62.00f)
        {
            return 12.123f + (0.386f) * (f - 60.40f) / 1.60f;
        }
        if (f <= 63.60f)
        {
            return 12.509f + (0.457f) * (f - 62.00f) / 1.60f;
        }
        if (f <= 65.20f)
        {
            return 12.966f + (0.502f) * (f - 63.60f) / 1.60f;
        }
        if (f <= 66.80f)
        {
            return 13.468f + (0.521f) * (f - 65.20f) / 1.60f;
        }
        if (f <= 68.40f)
        {
            return 13.989f + (0.513f) * (f - 66.80f) / 1.60f;
        }
        if (f <= 70.00f)
        {
            return 14.502f + (0.478f) * (f - 68.40f) / 1.60f;
        }
        if (f <= 71.60f)
        {
            return 14.980f + (0.418f) * (f - 70.00f) / 1.60f;
        }
        if (f <= 73.20f)
        {
            return 15.398f + (0.332f) * (f - 71.60f) / 1.60f;
        }
        if (f <= 75.20f)
        {
            return 15.730f + (0.218f) * (f - 73.20f) / 2.00f;
        }
        if (f <= 77.20f)
        {
            return 15.948f + (0.078f) * (f - 75.20f) / 2.00f;
        }
        if (f <= 85.20f)
        {
            return 16.026f + (0.000f) * (f - 77.20f) / 8.00f;
        }
        return 16.026f;
    }
    if (n == 2)                        // at002_Attack2: 17.2 units in all
    {
        if (f <= 6.71f)
        {
            return 0.000f + (0.736f) * (f - 0.00f) / 6.71f;
        }
        if (f <= 7.88f)
        {
            return 0.736f + (1.633f) * (f - 6.71f) / 1.17f;
        }
        if (f <= 9.06f)
        {
            return 2.369f + (3.021f) * (f - 7.88f) / 1.18f;
        }
        if (f <= 10.23f)
        {
            return 5.390f + (3.020f) * (f - 9.06f) / 1.17f;
        }
        if (f <= 11.41f)
        {
            return 8.410f + (4.344f) * (f - 10.23f) / 1.18f;
        }
        if (f <= 12.59f)
        {
            return 12.754f + (2.939f) * (f - 11.41f) / 1.18f;
        }
        if (f <= 13.76f)
        {
            return 15.693f + (-0.460f) * (f - 12.59f) / 1.17f;
        }
        if (f <= 14.94f)
        {
            return 15.233f + (-0.516f) * (f - 13.76f) / 1.18f;
        }
        if (f <= 16.12f)
        {
            return 14.717f + (-0.109f) * (f - 14.94f) / 1.18f;
        }
        if (f <= 17.29f)
        {
            return 14.608f + (-0.100f) * (f - 16.12f) / 1.17f;
        }
        if (f <= 18.47f)
        {
            return 14.508f + (-0.091f) * (f - 17.29f) / 1.18f;
        }
        if (f <= 19.65f)
        {
            return 14.417f + (-0.081f) * (f - 18.47f) / 1.18f;
        }
        if (f <= 20.82f)
        {
            return 14.336f + (-0.073f) * (f - 19.65f) / 1.17f;
        }
        if (f <= 22.00f)
        {
            return 14.263f + (-0.065f) * (f - 20.82f) / 1.18f;
        }
        if (f <= 23.18f)
        {
            return 14.198f + (-0.055f) * (f - 22.00f) / 1.18f;
        }
        if (f <= 24.35f)
        {
            return 14.143f + (-0.047f) * (f - 23.18f) / 1.17f;
        }
        if (f <= 25.53f)
        {
            return 14.096f + (-0.038f) * (f - 24.35f) / 1.18f;
        }
        if (f <= 26.71f)
        {
            return 14.058f + (-0.029f) * (f - 25.53f) / 1.18f;
        }
        if (f <= 27.88f)
        {
            return 14.029f + (-0.021f) * (f - 26.71f) / 1.17f;
        }
        if (f <= 32.59f)
        {
            return 14.008f + (0.083f) * (f - 27.88f) / 4.71f;
        }
        if (f <= 33.76f)
        {
            return 14.091f + (0.119f) * (f - 32.59f) / 1.17f;
        }
        if (f <= 34.94f)
        {
            return 14.210f + (0.160f) * (f - 33.76f) / 1.18f;
        }
        if (f <= 36.12f)
        {
            return 14.370f + (0.197f) * (f - 34.94f) / 1.18f;
        }
        if (f <= 37.29f)
        {
            return 14.567f + (0.231f) * (f - 36.12f) / 1.17f;
        }
        if (f <= 38.47f)
        {
            return 14.798f + (0.259f) * (f - 37.29f) / 1.18f;
        }
        if (f <= 39.65f)
        {
            return 15.057f + (0.285f) * (f - 38.47f) / 1.18f;
        }
        if (f <= 40.82f)
        {
            return 15.342f + (0.306f) * (f - 39.65f) / 1.17f;
        }
        if (f <= 42.00f)
        {
            return 15.648f + (0.324f) * (f - 40.82f) / 1.18f;
        }
        if (f <= 43.18f)
        {
            return 15.972f + (0.306f) * (f - 42.00f) / 1.18f;
        }
        if (f <= 44.35f)
        {
            return 16.278f + (0.257f) * (f - 43.18f) / 1.17f;
        }
        if (f <= 45.53f)
        {
            return 16.535f + (0.212f) * (f - 44.35f) / 1.18f;
        }
        if (f <= 46.71f)
        {
            return 16.747f + (0.171f) * (f - 45.53f) / 1.18f;
        }
        if (f <= 47.88f)
        {
            return 16.918f + (0.135f) * (f - 46.71f) / 1.17f;
        }
        if (f <= 49.88f)
        {
            return 17.053f + (0.101f) * (f - 47.88f) / 2.00f;
        }
        if (f <= 51.88f)
        {
            return 17.154f + (0.073f) * (f - 49.88f) / 2.00f;
        }
        if (f <= 53.88f)
        {
            return 17.227f + (0.046f) * (f - 51.88f) / 2.00f;
        }
        if (f <= 55.88f)
        {
            return 17.273f + (0.026f) * (f - 53.88f) / 2.00f;
        }
        if (f <= 63.88f)
        {
            return 17.299f + (-0.035f) * (f - 55.88f) / 8.00f;
        }
        if (f <= 65.88f)
        {
            return 17.264f + (-0.023f) * (f - 63.88f) / 2.00f;
        }
        if (f <= 67.88f)
        {
            return 17.241f + (-0.022f) * (f - 65.88f) / 2.00f;
        }
        if (f <= 71.88f)
        {
            return 17.219f + (-0.022f) * (f - 67.88f) / 4.00f;
        }
        return 17.197f;
    }
    if (n == 3)                        // at003_Attack3: 16.1 units in all
    {
        if (f <= 2.00f)
        {
            return 0.000f + (-0.260f) * (f - 0.00f) / 2.00f;
        }
        if (f <= 3.11f)
        {
            return -0.260f + (-0.240f) * (f - 2.00f) / 1.11f;
        }
        if (f <= 4.22f)
        {
            return -0.500f + (-0.197f) * (f - 3.11f) / 1.11f;
        }
        if (f <= 5.33f)
        {
            return -0.697f + (-0.133f) * (f - 4.22f) / 1.11f;
        }
        if (f <= 6.44f)
        {
            return -0.830f + (-0.050f) * (f - 5.33f) / 1.11f;
        }
        if (f <= 7.55f)
        {
            return -0.880f + (1.140f) * (f - 6.44f) / 1.11f;
        }
        if (f <= 8.67f)
        {
            return 0.260f + (2.717f) * (f - 7.55f) / 1.12f;
        }
        if (f <= 9.78f)
        {
            return 2.977f + (3.243f) * (f - 8.67f) / 1.11f;
        }
        if (f <= 10.89f)
        {
            return 6.220f + (2.717f) * (f - 9.78f) / 1.11f;
        }
        if (f <= 12.00f)
        {
            return 8.937f + (1.139f) * (f - 10.89f) / 1.11f;
        }
        if (f <= 47.55f)
        {
            return 10.076f + (0.085f) * (f - 12.00f) / 35.55f;
        }
        if (f <= 48.67f)
        {
            return 10.161f + (0.235f) * (f - 47.55f) / 1.12f;
        }
        if (f <= 49.78f)
        {
            return 10.396f + (0.357f) * (f - 48.67f) / 1.11f;
        }
        if (f <= 50.89f)
        {
            return 10.753f + (0.448f) * (f - 49.78f) / 1.11f;
        }
        if (f <= 52.00f)
        {
            return 11.201f + (0.511f) * (f - 50.89f) / 1.11f;
        }
        if (f <= 53.11f)
        {
            return 11.712f + (0.544f) * (f - 52.00f) / 1.11f;
        }
        if (f <= 54.22f)
        {
            return 12.256f + (0.548f) * (f - 53.11f) / 1.11f;
        }
        if (f <= 55.33f)
        {
            return 12.804f + (0.523f) * (f - 54.22f) / 1.11f;
        }
        if (f <= 56.44f)
        {
            return 13.327f + (0.469f) * (f - 55.33f) / 1.11f;
        }
        if (f <= 57.55f)
        {
            return 13.796f + (0.385f) * (f - 56.44f) / 1.11f;
        }
        if (f <= 58.67f)
        {
            return 14.181f + (0.337f) * (f - 57.55f) / 1.12f;
        }
        if (f <= 59.78f)
        {
            return 14.518f + (0.335f) * (f - 58.67f) / 1.11f;
        }
        if (f <= 60.89f)
        {
            return 14.853f + (0.320f) * (f - 59.78f) / 1.11f;
        }
        if (f <= 62.00f)
        {
            return 15.173f + (0.292f) * (f - 60.89f) / 1.11f;
        }
        if (f <= 64.00f)
        {
            return 15.465f + (0.249f) * (f - 62.00f) / 2.00f;
        }
        if (f <= 66.00f)
        {
            return 15.714f + (0.195f) * (f - 64.00f) / 2.00f;
        }
        if (f <= 68.00f)
        {
            return 15.909f + (0.127f) * (f - 66.00f) / 2.00f;
        }
        if (f <= 70.00f)
        {
            return 16.036f + (0.045f) * (f - 68.00f) / 2.00f;
        }
        return 16.081f;
    }
    return 0;
}
// ---- end of the generated jab root motion ----

void cem_jab_next(int n)                // jab n + 1 now
{
    int k;
    ComboModule(0x2);
    k = 0;
    while (k < n)
    {
        ComboModule(0x1, 0);
        k += 1;
    }
    func_269();
}

// v3.3.6 (the user's list: "the jab holds airborne opponents like Supamario's sf_hold"; fighters/supamario/README.md
// "Soaring Fist: the weak punches always reach the last"): every frame of the jab (not from jab 3's launcher on), the
// fighter his attack last hit (position variables' target 2: the newest hit of this attack, else the fighter whose
// last attacker he is), in hitstun in the air (Damage 0x46, DamageFly 0x47 / 0x48, DamageFall 0x4C) in front of him,
// is kept in the jab's hit sphere (MHUR's ANS_Attack on TransN: radius 11.74, 13.05 up, 10.44 ahead: build JAB_ROOT):
// its feet cem_jab_lane_lo() - cem_jab_lane_hi() over his feet (a body ~16 tall then crosses the sphere's middle),
// cem_jab_near() - cem_jab_far() ahead (the hits' own push kept inside that). sf_hold's SF_PULL 1: put there every
// frame it is out of the band (a frame's fall at most), never moved inside it. Grounded hitstun (0x45) is the ground
// hold's (Hitbox_Hold mode 1, v2.9); one behind him (a cross-up) is left alone. Stateless (his 128 globals)
// v3.4.4 (the user: "his forward tilt/jab forces opponents to stay in place even if the hit doesn't connect"): two
// causes. (1) Target 2 ("the last fighter hit": 0x0F000050 - 57) falls back, when the attack has no hit record, to
// any fighter whose last attacker is him (the game's KO credit: never cleared), so a jab or forward tilt that hit
// nobody pulled in and held an opponent he had hit earlier with anything (a ball, a pillar, the forward air) who was
// still tumbling in front of him. (2) The band was sized for v3.4.1's jab sphere (reach 21 on his plane); v3.4.2's
// hitboxes reach 19 at hand height and less higher up, so a victim held at the band's far edge (18 ahead) sat out of
// jab 2's reach: held there while the next hit missed. Now: target 12 (ATKHIT_*, 0x0F0002C8 - 2FF: the current
// attack's own hit records, no fallback) is the fighter held, only while his jab chain has a landed hit (cem_jab_bits
// 8: set by AttackModule 0x2727 kind 2, a hurtbox hit of this jab: func_269 clears the bits at each jab's start; let
// go when a jab's hitboxes end without a hit, cem_jab_live_end()), and the band is inside every jab hit's v3.4.2
// hitboxes (a body 3.5 round from 3 to 13 over its feet: tools/cementoss_msc_test.py jab_hold_tests): 4 - 12 up, 6 - 13
// ahead. The hitboxes themselves are v3.4.2's (unchanged)
float cem_jab_lane_lo() { return 4.0f; }
float cem_jab_lane_hi() { return 12.0f; }
float cem_jab_near() { return 6.0f; }
float cem_jab_far() { return 13.0f; }          // v3.4.4: was 18 (v3.4.1's sphere)
float cem_jab_release() { return 22.0f; }      // jab 3's launcher (its frame 23): let go just before it

float cem_jab_live_end(int n)                  // v3.4.4: a frame past each jab's hitboxes (Remove_All at 18 / 14 / 15:
{                                              // jab 3's first hit), its hit read by then
    if (n <= 1)
    {
        return 19.0f;
    }
    if (n == 2)
    {
        return 15.0f;
    }
    return 16.0f;
}

void cem_jab_hold(int n, float f)
{
    int st;
    float oy;
    float ox;
    if (AttackModule(0x2727, 0x2))
    {
        cem_jab_set(8, 1);              // v3.4.4: this jab hit a fighter (its hurtbox): the hold is live
    }
    else if (f >= cem_jab_live_end(n))
    {
        cem_jab_set(8, 0);              // its hitboxes are over and it hit nobody: let go
    }
    if (cem_jab_get(8) == 0)
    {
        return;
    }
    if (n >= 3 && f >= cem_jab_release())
    {
        return;
    }
    if (WorkModuleF(0, 0x0f0002c8) <= 0)
    {
        return;                         // the fighter this attack hit: no hitstun left (or nobody: target 12)
    }
    st = (int)(WorkModuleF(0, 0x0f0002d2) + 0.5f);
    if (st != 0x46 && st != 0x47 && st != 0x48 && st != 0x4c)
    {
        return;
    }
    ox = WorkModuleF(0, 0x0f0002cd);
    oy = WorkModuleF(0, 0x0f0002ce);
    if (ox < -2.0f || ox > cem_jab_far() + 30.0f || oy < -40.0f || oy > cem_jab_lane_hi() + 30.0f)
    {
        return;                         // behind him, or far out of the jab's reach: not his jab's
    }
    if (oy < cem_jab_lane_lo())
    {
        WorkModule(0, cem_jab_lane_lo(), 0x0f0002ce);
    }
    else if (oy > cem_jab_lane_hi())
    {
        WorkModule(0, cem_jab_lane_hi(), 0x0f0002ce);
    }
    if (ox < cem_jab_near())
    {
        WorkModule(0, cem_jab_near(), 0x0f0002cd);
    }
    else if (ox > cem_jab_far())
    {
        WorkModule(0, cem_jab_far(), 0x0f0002cd);
    }
}

void cem_jab_frame()
{
    int n;
    int m;
    float f;
    int press;
    press = ControlModule(0x2710, 0) || ControlModule(0x2712, 0) && cem_jab_get(4) == 0;
    cem_jab_set(4, ControlModule(0x2712, 0));
    if (global4 != 0x25)
    {
        cem_jab_set(1, 0);
        cem_jab_set(8, 0);              // v3.4.4: the hold's landed hit is this chain's only
        cem_jab_m = 0;
        return;
    }
    m = MotionModule(0x7);
    if (m != cem_jab_m)                 // a new jab (its first frame: the press that started it isn't a new one)
    {
        cem_jab_m = m;
        cem_jab_set(1, 0);
        cem_jab_set(2, 1);
    }
    n = cem_jab_n();
    f = MotionModuleF(0x1);
    if (cem_jab_get(2) == 0 && n < 3 && press && f <= (float)cem_jab_span(n) && cem_jab_get(1) == 0)
    {
        cem_jab_set(1, 1);
        if (cem_jab_debug())
        {
            cem_sound(cem_se_g_hold());
        }
    }
    cem_jab_set(2, 0);
    // at the chain frame; or (a fallback) when its motion is ending before it
    if (cem_jab_get(1) && n < 3 && (f >= (float)cem_jab_chain(n) || MotionModule(0x2712)))
    {
        cem_jab_set(1, 0);
        if (cem_jab_debug())
        {
            cem_sound(cem_se_g_shot());
        }
        cem_jab_next(n);
        cem_jab_m = MotionModule(0x7);
        cem_jab_set(2, 1);
    }
    cem_jab_hold(cem_jab_n(), MotionModuleF(0x1));     // v3.3.6
}

// ---- v2.5 (the user's bug 33: alpha / gamma at his feet on the ground left him where he stood): a grounded fighter
// is held on the line he stands on by his ground correction every frame, so the cave's carry (it writes his position)
// was undone at once (its test only sees the write). A block's top line appearing above his feet isn't his line: he
// stays on the stage floor inside the block. So when a floor line (a block's top) is above his feet, he is put in the
// air on it (the game's own situation change, MSC StatusModule(2): func_20(2), air ground correction 5, as Mario's
// func_102 does), and lands on that line the next frame; standing on it, its vertex moves carry him (the
// Parabeetle's way, docs/runtime-collision.md)
int cem_rs;             // v2.6.1: 2 x the frames until a slab of his has pushed up (+ 8)
float cem_sl_x;         // v2.6.1: that slab's point (where its ball met a floor)
float cem_sl_y;

int cem_sl_t() { return (cem_rs / 2) % 100; }

float cem_lift_reach()                  // a top this far above his feet at most (a block grows < 4 a frame); v2.6.1
{                                       // (the user: "the gamma floor doesn't move Cementoss up at all": the slab is
                                        // 6.5 thick): over a slab of his pushing up on his floor, its thickness + 1.5
    if (cem_sl_t() > 0 && cem_sl_t() <= 20 && cem_abs(WorkModuleF(0, 0x0f000001) - cem_sl_y) < 2.0f &&
        cem_abs(WorkModuleF(0, 0x0f000000) - cem_sl_x) <= 32.65f + 1.0f)
    {
        return 8.0f;
    }
    return 6.0f;
}

// v2.6.1 (the user: "riding a pillar upwards from the ground keeps Cementoss airborne until he does an attack or
// jumps"): the lift put him in the air on the rising top, and the cave's safety pass put his feet back 0.05 above it
// every frame (the top rising into him from below each frame: no landing the game sees; after a jump the same when he
// comes back down onto a top still rising). Now, in the air, not going up (0.5 a frame at most), in a state that lands
// (Wait / walk / dash / run on the lift's frame, Jump, Fall, his specials; not an aerial, a hit, the air tech or the
// wall run), with a floor line within 0.3 under his feet (never one above them: a platform he drops through), he is
// put on the ground there: the ground situation and correction, his fall stopped, a light landing (LandingLight 0x17)
// out of Jump / Fall; his specials switch to their ground strips themselves
void cem_ride_land()
{
    float x;
    float y;
    if (global18 != 0x2)
    {
        return;
    }
    if (global4 > 0x8 && global4 != 0xb && global4 != 0xc && global4 != 0xe && global4 != 0xf &&
        (global4 < 0x152 || global4 > 0x155))
    {
        return;
    }
    if (func_91() > 0.5f)
    {
        return;
    }
    x = WorkModuleF(0, 0x0f000000);
    y = WorkModuleF(0, 0x0f000001);
    WorkModule(0, x, 0x0f0003d0);
    WorkModule(0, y + 0.02f, 0x0f0003d1);
    WorkModule(0, x, 0x0f0003d2);
    WorkModule(0, y - 0.3f, 0x0f0003d3);
    WorkModule(0, 3.0f, 0x0f0003d4);    // solid lines only (v3.4.2: Line_Test's Floors 1 leaves passable ones out)
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f || WorkModuleF(0, 0x0f0003d8) != 1.0f)
    {
        return;
    }
    PostureModule(0x3, x, WorkModuleF(0, 0x0f0003d7), 0);
    func_20(0);
    GroundModule(0x2710, 0x1);
    cem_drop_launch();                  // v3.4.3
    KineticModule(0x11, 0x1, 0);
    if (global4 == 0xb || global4 == 0xc || global4 == 0xe || global4 == 0xf)
    {
        func_16(0x17, 0);
    }
}

void cem_lift()
{
    float x;
    float y;
    float ty;
    if (cem_sl_t() > 0)
    {
        cem_rs -= 2;
    }
    cem_ride_land();
    if (global18 != 0)
    {
        return;
    }
    x = WorkModuleF(0, 0x0f000000);
    y = WorkModuleF(0, 0x0f000001);
    WorkModule(0, x, 0x0f0003d0);
    WorkModule(0, y + cem_lift_reach(), 0x0f0003d1);
    WorkModule(0, x, 0x0f0003d2);
    WorkModule(0, y + 0.15f, 0x0f0003d3);
    WorkModule(0, 3.0f, 0x0f0003d4);    // world space, solid lines only (v3.4.2: the comment said drop-through tops
                                        // too, but Floors 1 leaves them out, as wanted: no lift onto a platform)
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f || WorkModuleF(0, 0x0f0003d8) != 1.0f)
    {
        return;
    }
    ty = WorkModuleF(0, 0x0f0003d7);
    if (ty <= y + 0.15f)
    {
        return;
    }
    func_20(0x2);
    GroundModule(0x2710, 0x5);
    PostureModule(0x3, x, ty + 0.2f, 0);
    cem_drop_launch();                  // v3.4.3
    if (KineticModuleF(0xb, 0x1) < 0)
    {
        KineticModule(0x11, 0x1, 0);
    }
}

// ---- v2.5 (the user's bug 40): forward air lands only from MHUR's AN_SetEnableAttackLanding (at011 0.833 s: Smash frame
// 35.6 -> 36, where the ACMD's landing flag 0x2100000D goes off too). Before it, touching the ground keeps him in the
// forward air: on the ground (its motion going on, ground correction 1: he slides off an edge into the air again, where
// it goes on as before), his speed across braked to 0.8 a frame (no endless slide); from 36 the landing as usual
int cem_fair_gnd;       // 1 while the forward air is on the ground
float cem_fair_land() { return 36.0f; }
float cem_fair_brake() { return 0.8f; }

int cem_fair_slot;      // 0 none, else the target's player slot + 1
float cem_fair_first() { return 13.0f; }   // v3.3.2 (cem_fair_aim): attackairf's first hitbox frame (its FRAME 13)

int cem_fair_stay()
{
    if (global4 != 0x34 || WorkModule(0x6, 0x11000002) != 0x69)
    {
        return 0;
    }
    if (global18 != 0)
    {
        if (cem_fair_gnd)               // off an edge: the air again
        {
            cem_fair_gnd = 0;
            KineticModule(0, 0);
            GroundModule(0x2710, 0x5);
        }
        if (cem_fair_hov && (cem_fair_slot == 0 || MotionModuleF(0x1) > cem_fair_first()))
        {
            cem_drop_launch();                  // v3.4.3
            KineticModule(0x11, 0x1, 0);        // v3.3: hovering: no fall (v3.3.2: it follows a target's height
        }                                       // until the first active frame, then holds that height)
        return 0;
    }
    if (MotionModuleF(0x1) >= cem_fair_land() && cem_fair_hov == 0)
    {
        return 0;                       // landing as usual
    }
    if (cem_fair_gnd == 0)
    {
        cem_fair_gnd = 1;
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x1);
        KineticModule(0xe, 0x3, 0x6, KineticModuleF(0xa, 0x3) + KineticModuleF(0xa, 0x2), 0, 0, 0, 0);
        KineticModule(0xe, 0x2, 0, 0, 0, 0, 0, 0);
        KineticModule(0xe, 0x1, 0, 0, 0, 0, 0, 0);
    }
    cem_drop_launch();                  // v3.4.3
    KineticModule(0x11, 0x3, KineticModuleF(0xa, 0x3) * cem_fair_brake(), 0);
    if (MotionModule(0x2712) == 0x1)
    {
        func_16(0, 0);                  // (its motion ended on the ground first: Wait)
    }
    return 1;
}

// ---- v2.5 (the user's bug 39): forward air buffered in the jumpsquat, as MHUR's air melee (a jump then the attack
// button gives air melee 1 as soon as he is off the ground): an attack press during JumpSquat (0xA) the game reads as
// forward air (v2.6.1; was: any with the stick not up) is kept; on his first frame of Jump (0xB) in the
// air, AttackAir (0x34) with the forward air (func_311 gives 0x69 once). Any other status in between drops it
int cem_fair_jsq;       // 1 kept in the jumpsquat, 2 the next AttackAir's motion forced to the forward air; v3.3: 3 + 4
                        // x the attack's frame it was pressed on: kept from a ground attack
// ---- v3.3 (the user): forward air "bufferable out of any grounded attack ... remembered, but only a few frames before
// the end": a forward-air input (the attack button / C-stick with the game's aerial choice forward, ControlModule 0x10
// = 2, and a jump: the jump button held or the stick up, tap jump) during a ground attack (statuses 0x25 - 0x33) is kept
// while it is no more than cem_fair_buf() frames old; when the attack reaches its cancel window (CancelModule 0x2713) or
// its motion ends, a kept one comes out: the forward air at once, cem_fair_lift() off the ground, hovering. And a
// forward air started within cem_fair_low() of the ground hovers too: no fall (its vertical speed held at 0) and no
// landing lag (on the ground it goes on to its end, then Wait); after it he falls / stands as usual
int cem_fair_buf() { return 8; }
float cem_fair_low() { return 6.0f; }
float cem_fair_lift() { return 2.0f; }
int cem_fair_hov;       // 1 while the forward air hovers

int cem_wr_lt(float x0, float y0, float x1, float y1)      // the stage's solid lines between two points (world)
{
    WorkModule(0, x0, 0x0f0003d0);
    WorkModule(0, y0, 0x0f0003d1);
    WorkModule(0, x1, 0x0f0003d2);
    WorkModule(0, y1, 0x0f0003d3);
    WorkModule(0, 3.0f, 0x0f0003d4);    // v3.4.2: solid only, as meant (1: every line, platforms too)
    return WorkModuleF(0, 0x0f0003d4) > 0.5f;
}

// v3.4.5 (the user: "running up walls is still broken and doesn't work"; his clip: dashing into his own pillar on
// Pokemon Stadium 2, stopped at its face, never up it): the wall run's own probes (the wall ahead at the start, the
// face along / round it each frame) are every line again (Line_Test mode 1), as through v3.4.1, the last version the
// user ran up walls with; v3.4.2 made them solid only (mode 3, the game's 0x02D4E724 with mask 0x102000), the only
// change to the start since. A drop-through platform met first is a floor (never a wall facing him): no run, as then
int cem_wr_lta(float x0, float y0, float x1, float y1)
{
    WorkModule(0, x0, 0x0f0003d0);
    WorkModule(0, y0, 0x0f0003d1);
    WorkModule(0, x1, 0x0f0003d2);
    WorkModule(0, y1, 0x0f0003d3);
    WorkModule(0, 1.0f, 0x0f0003d4);
    return WorkModuleF(0, 0x0f0003d4) > 0.5f;
}

int cem_fair_input()
{
    if (ControlModule(0x2710, 0) == 0 || ControlModule(0x10) != 0x2)
    {
        return 0;
    }
    return ControlModule(0x2712, 0x2) || WorkModuleF(0, 0x0f000111) > 0.7f;
}

int cem_fair_near_ground()
{
    float x;
    float y;
    x = WorkModuleF(0, 0x0f000000);
    y = WorkModuleF(0, 0x0f000001);
    return cem_wr_lt(x, y + 0.5f, x, y - cem_fair_low());
}

// v3.3.2 (the user: "make it so a buffered forward air can happen from standing, crouching or dashing"): the forward-air
// input (attack with the game's aerial choice forward, with jump held or the stick up) in Wait (0), Walk (1), Dash (3),
// Run (4), Squat (0x11) or SquatWait (0x12) is the low hovering forward air at once
int cem_fair_from_ground()
{
    return global4 == 0 || global4 == 0x1 || global4 == 0x3 || global4 == 0x4 || global4 == 0x11 || global4 == 0x12;
}

void cem_fair_buffer()
{
    float x;
    float y;
    int f;
    f = (int)MotionModuleF(0x1);
    if (cem_fair_input())
    {
        cem_fair_jsq = 3 + 4 * f;
    }
    if (cem_fair_jsq % 4 == 3 && f - cem_fair_jsq / 4 > cem_fair_buf())
    {
        cem_fair_jsq = 0;               // too old: forgotten
    }
    if (cem_fair_jsq % 4 == 3 && (CancelModule(0x2713) == 0x1 || MotionModule(0x2712) == 0x1 || cem_fair_from_ground()))
    {
        cem_fair_jsq = 2;
        cem_fair_hov = 1;
        x = WorkModuleF(0, 0x0f000000);
        y = WorkModuleF(0, 0x0f000001);
        func_20(0x2);
        GroundModule(0x2710, 0x5);
        PostureModule(0x3, x, y + cem_fair_lift(), 0);
        func_16(0x34, 0);
    }
}

void cem_jsq_frame()
{
    if (global4 != 0x34)
    {
        cem_fair_hov = 0;
    }
    else if (cem_fair_hov == 0 && MotionModuleF(0x1) < 1.0f && WorkModule(0x6, 0x11000002) == 0x69 && global18 == 0x2 &&
             cem_fair_near_ground())
    {
        cem_fair_hov = 1;               // a forward air started low: it hovers
    }
    if (global18 == 0 && global4 >= 0x25 && global4 <= 0x33)
    {
        cem_fair_buffer();
        return;
    }
    if (global18 == 0 && cem_fair_from_ground() && cem_fair_input())
    {
        cem_fair_jsq = 3 + 4 * (int)MotionModuleF(0x1);    // v3.3.2: out at once (as the buffer's release)
        cem_fair_buffer();
        return;
    }
    if (cem_fair_jsq % 4 == 3)
    {
        cem_fair_jsq = 0;
    }
    if (global4 == 0xa)
    {
        if (ControlModule(0x2710, 0) && ControlModule(0x10) == 0x2)
        {
            cem_fair_jsq = 1;           // v2.6.1 (the user: "pressing jump and attack facing right still gives forward
        }                               // air"): only when the game's own aerial choice (ControlModule 0x10, func_311's:
                                        // 1 neutral, 2 forward, 3 back, 4 up, 5 down; stick or C-stick, his facing)
                                        // is forward air; any other press is left to the game's own buffer
        return;
    }
    if (global4 == 0xb && cem_fair_jsq == 1)
    {
        if (global18 == 0x2)
        {
            cem_fair_jsq = 2;
            func_16(0x34, 0);
        }
        return;
    }
    if (global4 != 0x34 && global4 != 0xb && cem_fair_jsq != 2)
    {
        cem_fair_jsq = 0;
    }
}

// ---- v2.6: the WALL RUN (design.md "Wall run": the user; MHUR's wall dash, BP_ActionWallDash). Dashing or running
// (Dash 0x3 / Run 0x4) holding the way he runs into a wall carries him on up it, following the surface like Pikachu's
// Thunder Jolt: up walls and steep slopes, round convex edges, over the top onto the floor above (there: Run again);
// never along a ceiling; 7 s at most (the user). Status 0x158 (F.L.U.D.D.'s shot, free since v2): in the air, no stage
// collision (ground correction 0) and no kinetic energy: his MSC places him on the surface every frame with the
// stage line test (LINE_*), from his feet point P on it and its normal N (into the air), moving cem_wr_v() along the
// tangent T = facing x (N.y, -N.x):
//   1. a surface ahead (a concave corner: the wall at the floor's end, a steeper face): a ray from P + N along T;
//   2. else the surface under the next point Q = P + T v: a ray from Q + 3N to Q - 3N;
//   3. else round a convex edge: a ray from Q - 3N back along -T (the top of a wall: the floor above);
//   4. else he runs off it: Fall with the run's velocity.
// MHUR (BP_ActionWallDash): the dash's speeds (BP_SetSpeedEasy(_actionDash_InitialSpeed, _LastSpeed, _AccelSpan):
// ParamDB ActionParamTable Ch101 Dash 800 -> 1000 cm/s over 4 s: 1.74 -> 2.175 a frame over 240 frames), gravity
// off, the run animation (his co010_RunFront: the user; MHUR plays its dash loop) turned to the surface, and only a
// jump (AirJumpBegin) or another wall dash may follow it (its BP_IsEnableShiftAction): no attacks / specials on it.
// The jump off it: his regular jump (Jump 0xB, his MHUR jump motion: the user) carrying the run's velocity T v plus
// MHUR's wall jump (BP_ActionWallJump: along the wall's normal WallJumpInitialSpeed 600 cm/s = 1.305 a frame, up
// WallJumpHeight 250 cm = 32.6 risen: 2.38 a frame under his gravity), the air speed cap off while the stick holds
// the way he goes (the roll-off's: global64). Letting go of the stick drops him off; a hit ends it (the status goes).
// The model turned in the stage plane (v3.3.3: the posture rotation, PostureModule(4, tilt, 0, 0); v2.6.1 - v3.3.2 used
// ModelModule(1, 0, ...), which turned it out of the plane), drawn at his feet (ModelModule(7, 0, ...)).
// v2.6's own state (the 128-global limit) lives in other statuses' globals (none of them runs meanwhile): P in
// cem_wx / cem_wy (beta's), N in cem_tdx / cem_tdy (the tech's), the speed in cem_aim; the jump's velocity in
// cem_wz / cem_wfy with cem_wseg -1 (beta's) until the Jump status takes it
int cem_wr_max() { return 420; }        // 7 s (the user)
float cem_wr_v0() { return 1.74f; }     // MHUR Dash 800 cm/s
float cem_wr_v1() { return 2.175f; }    // ... 1000 cm/s
float cem_wr_span() { return 240.0f; }  // ... over DashAccelSpan 4 s
float cem_wr_push() { return 1.305f; }  // WallJumpInitialSpeed 600 cm/s, along the normal
float cem_wr_rise() { return 2.384f; }  // WallJumpHeight 250 cm (32.6) under his gravity (fighter_param 0x18 0.08715)
float cem_wr_sign() { return 1.0f; }    // the tilt's sign (v3.3.3: PostureModule(4)'s X, + forward)
float cem_wr_floor() { return 0.4995f; } // a floor: a normal's Y from cos 60 (Ch000 ActionParam.json MovableFloorDegrees
                                        // 60; a wall: MovableWallDegrees_Max / Min +-30 from upright)


// v3.4.2 (the user: "Running up walls should only allow Cementoss to reach the top of the structure if he has enough
// space to fit by (he can run between smaller than character spaced gaps right now)"): nothing checked room for his
// body. His body on the surface: from his feet along N to his height, cem_wr_body_h() (his ECB's top in his run and
// dash, A02Run / A02Dash: HeadN + 1.5 at most 19.19 / 19.44 over TransN: fighter_param ECB bones 0x13 HeadN, 0x15 /
// 0xF shoulders, 0x9 / 0x5 knees, 0x3 hip), cem_wr_body_w() either side of his feet along T (his run's ECB 1.9 - 4.6
// ahead, 3.1 - 6.1 behind TransN). Each new place on the surface is taken only when the stage's solid lines (cement
// blocks too) leave that room: three line tests along N from 0.5 off the surface to his height, at his feet and his
// width either side (cem_wr_fits). No room (the top of a structure under a ceiling closer than his height, a gap
// between blocks narrower than him, a wall closer than his height behind him): he drops off where he is, his last
// place, pushed off its surface (cem_wr_off: Fall), and never reaches it
float cem_wr_body_h() { return 19.4f; }
float cem_wr_body_w() { return 4.5f; }

int cem_wr_fits(float px, float py, float nx, float ny, float lr)
{
    float tx;
    float ty;
    int k;
    float u;
    float d;
    tx = lr * ny;
    ty = -lr * nx;
    k = -1;
    while (k <= 1)
    {
        u = (float)k * cem_wr_body_w();
        d = 0.5f;
        while (d < cem_wr_body_h() && cem_wr_lt(px + tx * u + nx * d, py + ty * u + ny * d,
                                                 px + tx * u + nx * cem_wr_body_h(), py + ty * u + ny * cem_wr_body_h()))
        {
            // v3.4.5: a line facing along his run (its normal within 60 degrees of T: the floor he runs off at the
            // wall's foot, met by the ray at his feet when it rises a hair away from the wall, the ground behind him)
            // is behind him, never in his way: the test goes on past it
            if (WorkModuleF(0, 0x0f0003d9) * tx + WorkModuleF(0, 0x0f0003da) * ty < 0.5f)
            {
                return 0;
            }
            d = (WorkModuleF(0, 0x0f0003d6) - px - tx * u) * nx + (WorkModuleF(0, 0x0f0003d7) - py - ty * u) * ny + 0.1f;
        }
        k += 1;
    }
    return 1;
}

void cem_wr_take()                      // P and N from the last line test
{
    cem_wx = WorkModuleF(0, 0x0f0003d6);
    cem_wy = WorkModuleF(0, 0x0f0003d7);
    cem_tdx = WorkModuleF(0, 0x0f0003d9);
    cem_tdy = WorkModuleF(0, 0x0f0003da);
}

// v2.6.1 (the user's in-game test: he lay tilted into the wall, not running up it): the pitch is right (the fighter
// ModelModule's rotate: vt +0x13C 0x02E607A8, degrees x 0.0174533 -> set_node_rotate 0x02C64188 on TransN, replacing
// its rotation), but his run motion moves TransN along its +Z (the run's travel over its loop: 29), which, with no
// motion kinetics here, slid the model 0 - 29 forward of his position: into the wall. So TransN's translation is held at
// 0 too (op 7: vt +0x144 0x02E60828), and both overrides come off at the end (op 2: vt +0x14C 0x02E608B0 ->
// 0x02C643F4, which removes the joint's override entry: one a call)
// v3.3.2 (the user's clip: "running in the wrong axis in the center of the stage"): joint 0 is not a bone override.
// MotionModuleImpl's override pass (0x02C5FF98) skips node 0 (0x02C6006C: lhz node, beq), and the game's own use of
// op 7 on joint 0 is the Star KO (func_223 here, every fighter's: ModelModule(7, 0, StageData(4 / 5 / 6) of the
// background point)): it places the whole model at that WORLD point. v2.6.1's ModelModule(7, 0, 0, 0, 0) drew his
// body at the stage's origin (Smashville's floor centre) every frame of the run, turned, while he went up the pillar.
// Now op 7 is given his feet P (the point just set), so the model is drawn where he is, turned about his feet, and
// his run's own TransN travel is still left out
// v3.3.3 (the user, after v3.3.2: "The wall running is once again on the wrong axis"; his screenshot: drawn at the
// pillar, but leaning back with his legs toward the camera): joint 0's rotate override (ModelModule op 1 on TransN,
// v2.6.1's turn) is no bone rotation either: node 0 is skipped by the override pass like its translate, and what it
// did with the angle was a turn about a horizontal axis out of the stage plane. The whole body is now turned the
// way the game turns a whole object in the stage plane: the posture's rotation, PostureModule(4, x, y, z) (degrees,
// relative to the facing, +X tilting it forward: the Star KO's own call (func_223), proven in game on articles
// (Squirtle's water, PostureModule(4, -aim, 0, 0)) and fighters (Supamario's Rotation_Set, Greninja's clones)). The
// tilt is atan2(N.x x lr, N.y): -90 up a wall in front of him (his head away from it, his front up it), both facings.
// Op 7 on joint 0 keeps his drawn root at his feet (v3.3.2). Upright again: the rotation zeroed (nothing else zeroes
// it: Supamario's lesson), the override removed
void cem_wr_pitch(float deg, float x, float y)
{
    PostureModule(0x4, deg * cem_wr_sign(), 0, 0);
    ModelModule(0x7, 0, x, y, PostureModuleF(0x3));
}

void cem_wr_upright()
{
    PostureModule(0x4, 0, 0, 0);
    ModelModule(0x2, 0);
    ModelModule(0x2, 0);
}

// v2.6.1 (the user: a dash started next to a wall did Smash's wall stop): Dash / Run's own loop (func_715 / func_717)
// runs func_641 after this hook and asked for StopWall (0x69) when touching a wall at speed, over this hook's request:
// func_641 now asks cem_wr_try first. Also from the dash's turn (0x7) and the run's (0x8)
int cem_wr_try()
{
    float lr;
    float x;
    float y;
    if (global4 != 0x3 && global4 != 0x4 && global4 != 0x7 && global4 != 0x8 || global18 != 0)
    {
        return 0;
    }
    lr = PostureModuleF(0);
    if (WorkModuleF(0, 0x0f000260) * lr < 0.6f)
    {
        return 0;
    }
    x = WorkModuleF(0, 0x0f000000);
    y = WorkModuleF(0, 0x0f000001);
    if (cem_wr_lta(x - lr * 2.0f, y + 4.0f, x + lr * 8.0f, y + 4.0f) == 0)
    {
        return 0;                       // (from 2 behind his position: one touching the wall is caught too)
    }
    if (WorkModuleF(0, 0x0f0003d9) * lr > -0.5f || WorkModuleF(0, 0x0f0003da) >= cem_wr_floor() ||
        WorkModuleF(0, 0x0f0003da) <= -cem_wr_floor())
    {
        return 0;                       // not a wall facing him (MHUR: within 30 degrees of upright)
    }
    // v3.4.5: P and N taken BEFORE the room check. v3.4.2 - v3.4.4 read them after it, from cem_wr_fits' own line
    // tests: with room (its three rays meeting nothing) the game's Line_Test leaves the last ray's end in LINE_HIT_X
    // (19.4 back from the face) and 0 in LINE_NX / NY (tools/line_test_cave.py ltc_none), so every start put his feet
    // 19.4 back from the wall, unturned, with no surface: the run's first frame met nothing and dropped him (Fall,
    // speed 0) where he stood; holding on, he dashed back into the face and was put back again, over and over (the
    // user's v3.4.3 "forces Cementoss down immediately", his v3.4.4 clip). The test harnesses' Line_Test left a miss's
    // variables alone, which hid it (now as the game: tools/cementoss_wallrun_test.py)
    x = WorkModuleF(0, 0x0f0003d6);
    cem_tdx = WorkModuleF(0, 0x0f0003d9);
    cem_tdy = WorkModuleF(0, 0x0f0003da);
    if (cem_wr_fits(x, y, cem_tdx, cem_tdy, lr) == 0)
    {
        return 0;                       // v3.4.2: no room for him on it (a block closer behind him than his height)
    }
    cem_wx = x;
    cem_wy = y;
    func_16(0x158, 0);
    return 1;
}

// into it: in Dash / Run on the ground, the stick held his way, a wall (a face toward him, not a floor) just ahead
void cem_wr_frame()
{
    float lr;
    float x;
    float y;
    if (global4 == 0xb && cem_wseg == -1)
    {
        cem_wseg = 0;                   // a wall jump's first frame: its velocity (the run's + MHUR's push / rise)
        cem_set_speed(cem_wz, cem_wfy);
        WorkModule(0x13, 0x1, 0x20000044);
        global64 = 1;                   // the air speed cap off while the stick holds his way (the roll-off's)
        rolloff_dir = 0;
        return;
    }
    if (cem_wseg == -1 && global4 != 0x158 && global4 != 0xb)
    {
        cem_wseg = 0;                   // (its jump never came: dropped)
    }
    cem_wr_try();
}

int cem_wr_pre()
{
    StatusModule(0x5, 0x2, 0x32, 0, 0, 0x1, 0, 0, 0, 0);
    StatusModule(0x2713, 0, 0x1, 0, 0, 0, 0x1, 0, 0x400, 0);
    return 0;
}

void cem_wr_main()
{
    cem_t = 0;
    cem_ph = 0;
    cem_aim = cem_wr_v0();
    KineticModule(0, 0);
    GroundModule(0x2710, 0);
    KineticModule(0xc, 0x1);
    cem_set_speed(0, 0);
    MotionModule(0x1, 0x12, 0, 1.0f);
    cem_wr_place();
    func_78(cem_wr_loop);
}

void cem_wr_place()                     // his feet at P, his body turned to N
{
    float x;
    float y;
    x = cem_wx + cem_tdx * 0.05f;
    y = cem_wy + cem_tdy * 0.05f;
    WorkModule(0, x, 0x0f000000);
    WorkModule(0, y, 0x0f000001);
    cem_wr_pitch(MathF(0x1, cem_tdx * PostureModuleF(0), cem_tdy) * 57.29578f, x, y);
}

void cem_wr_end()
{
    cem_wr_upright();
    KineticModule(0xb, 0x1);
}

void cem_wr_off(int status, float vx, float vy)       // off it: upright, air physics, his velocity, that status
{
    cem_wr_upright();
    KineticModule(0, 0);
    GroundModule(0x2710, 0x5);
    KineticModule(0xb, 0x1);
    cem_set_speed(vx, vy);
    func_16(status, 0);
}

int cem_wr_loop()
{
    float lr;
    float tx;
    float ty;
    float qx;
    float qy;
    float v;
    float ox;
    float oy;
    float sx;
    float sy;
    cem_t += 1;
    lr = PostureModuleF(0);
    v = cem_aim;
    tx = lr * cem_tdy;
    ty = -lr * cem_tdx;
    if (global24 & 0x200000 || global24 & 0x100000 && ControlModule(0x271c))
    {
        // the jump: his regular jump with the run's velocity plus MHUR's wall jump push / rise
        cem_wz = tx * v + cem_tdx * cem_wr_push();
        cem_wfy = ty * v + cem_tdy * cem_wr_push() + cem_wr_rise();
        cem_wseg = -1;
        cem_wr_upright();
        KineticModule(0xb, 0x1);
        GroundModule(0x2710, 0x5);
        func_16(0xb, 0);
        return 0;
    }
    if (cem_t > cem_wr_max() || WorkModuleF(0, 0x0f000260) * lr < 0.2f && cem_stick_y() < 0.2f)
    {
        cem_wr_off(0xe, tx * v + cem_tdx * 0.5f, ty * v + cem_tdy * 0.5f);    // 7 s up / let go: off it
        return 0;
    }
    cem_aim = cem_wr_v0() + (cem_wr_v1() - cem_wr_v0()) * cem_min_f((float)cem_t / cem_wr_span(), 1.0f);
    sx = cem_wx;                        // v3.4.2: his last place (P, N), kept for a drop off it (no room ahead)
    sy = cem_wy;
    ox = cem_tdx;
    oy = cem_tdy;
    if (cem_wr_lta(cem_wx + cem_tdx, cem_wy + cem_tdy, cem_wx + cem_tdx + tx * (v + 1.0f), cem_wy + cem_tdy + ty * (v + 1.0f)))
    {
        cem_wr_take();                  // 1. a face ahead (a concave corner)
    }
    else
    {
        qx = cem_wx + tx * v;
        qy = cem_wy + ty * v;
        if (cem_wr_lta(qx + cem_tdx * 3.0f, qy + cem_tdy * 3.0f, qx - cem_tdx * 3.0f, qy - cem_tdy * 3.0f))
        {
            cem_wr_take();              // 2. on along it
        }
        else if (cem_wr_lta(qx - cem_tdx * 3.0f, qy - cem_tdy * 3.0f, qx - cem_tdx * 3.0f - tx * (v + 3.0f),
                           qy - cem_tdy * 3.0f - ty * (v + 3.0f)))
        {
            cem_wr_take();              // 3. round a convex edge
        }
        else
        {
            cem_wr_off(0xe, tx * v, ty * v);                // 4. run off it
            return 0;
        }
    }
    if (cem_tdy <= -cem_wr_floor())
    {
        cem_wr_off(0xe, 0, 0);          // a ceiling (overhanging more than 30 degrees): never along one
        return 0;
    }
    if (cem_wr_fits(cem_wx, cem_wy, cem_tdx, cem_tdy, lr) == 0)
    {
        cem_wx = sx;                    // v3.4.2: no room for him there: off his last place, pushed off its surface
        cem_wy = sy;
        cem_tdx = ox;
        cem_tdy = oy;
        cem_wr_off(0xe, ox * cem_wr_push(), oy * cem_wr_push());
        return 0;
    }
    cem_wr_place();
    if (cem_tdy >= cem_wr_floor())
    {
        cem_wr_upright();                // a floor (over the top, or a slope he could walk): running on
        GroundModule(0x2710, 0x1);
        func_16(0x4, 0);
        return 0;
    }
    if (MotionModule(0x2712))
    {
        MotionModule(0x1, 0x12, 0, 1.0f);   // the run loops
    }
    return 0;
}

float cem_min_f(float a, float b)
{
    if (a < b)
    {
        return a;
    }
    return b;
}

void cem_ftilt_jab()
{
    if ((global48 < -0.12f && PostureModuleF(0) == 1.0f) || (global48 > 0.12f && PostureModuleF(0) == -1.0f))
    {
        PostureModule(0x2710); // reverse facing direction
    }
    func_16(0x25, 0x1);
}

// ---- Forward air (MHUR air melee 1) tracking (the user): at its start an opponent inside MHUR's range in front of him
// is homed in on quickly for the first few frames only; then he keeps the speed the tracking gave him (no air control,
// no air speed cap) until the move ends, then normal air control.
// Every frame from the per-frame hook (func_82) while in AttackAir (0x34) with the forward air's motion (0x69, the
// int 0x11000002 func_310 sets):
//   frame <= cem_fair_detect(): the nearest opponent (a player slot's place, not his own) in front of him (along his
//     facing, any height) within cem_fair_reach() (feet to feet: v2.5, MHUR's range, below) is the target (cem_fair_slot);
//   frames cem_fair_detect() - cem_fair_home() with a target (v2.5: MHUR's ANS_AttackChase, below): his speed set
//     toward the target's feet (its live place); across in energy 3 (energy 2, the stick's, zeroed), up / down in energy 1
//     (gravity's, which carries on from that speed afterwards);
//   after that, until the move ends: energy 2 zeroed every frame (no air control) and the air speed cap off (flag
//     0x20000044) so the across speed carries; out of the move the cap back (unless a roll-off holds it off,
//     global64) and the state cleared.
// Nothing happens when nobody is in the area (Mario's air control as usual).
// v2.5 (the user: MHUR's range): BP_Ch101_ActionAttack_Melee's target is EAttackLaunchTarget::NEAREST_AIMING_CHARACTER
// with _rangeAngleDegreeForNagara 180 (both launch types; no _attackTargetSetting of its own): the nearest character
// in his aim's range, the front half. The aim's range: MHUR's aiming assist distance, 5000 cm (DB Character/Ch101/
// ActionParam.json エイミング アシスト有効距離; ParamDB ActionParamTable AssistableDistance) x 0.13048 = 652.4: anyone
// in front of him (above / below too) within it. The Melee's own target distance default (AttackTargetSetting
// _distance, which the Special sets to 3200) is native and wasn't read
float cem_fair_reach() { return 51.0f; }   // v3.3 (the user's screenshot: Smashville, DK beside him ~260 px at 1265
                                           // px wide, his 23.5 units ~119 px tall: ~51 units): an opponent within this
                                           // ahead AND within this above / below, in front only (was MHUR's 652.4
                                           // circle)
// v2.7 (MHUR.exe READ; the user's choice (b): "the speed being added"): at011_AttackAir1's ANS_AttackChase has
// _enableSetSpeed false, so the chase sets no speed (its handler 0x143d5c9a0 sets it only with it: its 1500 cm/s is
// unused); the air melee's begin (BP_Ch101_ActionAttack_Melee BP_OnBeginActionAttackAir) runs BP_InheritSpeed(all):
// the movement's five speed channels, saved and zeroed as the attack began (0x143e79fa0), come back as they were
// (0x143e73c30): his MHUR momentum (a forward jump's 800 -> 700 cm/s over 1 s, an air jump's 1400 -> 1600: ParamDB
// ActionParamTable Ch101 JumpForward / AirJumpForward); with a target (ActionMain turns the chase flag on when one is
// found) the chase tick (0x143d498a0) turns channels 1 and 5 toward it on the horizontal plane (_targetDirectionTo2D)
// at _turnRate 1 (0x143a752c0: straight at it every frame) from its begin (clip 0.033 s -> Smash frame 2) to its end
// (0.333 s -> 15); its end clears nothing (_clearSpeedAsEnd false). In Smash (the user's (b)): through frames 2 - 15
// his horizontal speed is the bigger of what he carries (Smash's) and MHUR's movement speed for what came before
// (cem_jmp: a forward jump / an air jump and the frames since it), pointed at the target (never past it across), or
// his own way with none; up / down left to gravity; after it the speed is kept, the air speed cap off while the stick
// holds that way (the roll-off's global64 / rolloff_hold_update)
float cem_fair_detect(){ return 2.0f; }    // the chase's begin (Smash frame 2): the target looked for up to it
float cem_fair_min_speed() { return 3.0f; } // v2.9 (the user: "snap to the opponent faster"): toward a target at least
float cem_fair_stop() { return 12.0f; }    // v2.9: the approach stops here (centre to centre: his front at theirs)
float cem_fair_home()  { return 15.0f; }   // the chase's end (Smash frame 15)
// v3.3.2 (the user: "make the tracking speed of forward air adjust to the opponent by distance according to when forward
// air's first active frame is"): toward a target, each chase frame his velocity is what is left to the point where its
// hitbox meets the target, over the frames left to the first active frame: he gets there on that frame, near or far
// (v2.9's 3.0 floor and MHUR's jump momentum no longer used toward a target)
// v3.4.2 (the user: forward air's hitboxes "much larger than the visual"): its first frame's hitbox now follows his
// hand's glow (tools/cementoss_v342.py FAIR: 15 up, 6.5 ahead on his plane, radius 7.5; was TransN (10.44, 12.4),
// radius 10.44, and a second one to 39.8 ahead): the chase aims at it the same way
float cem_fair_aim_x() { return 10.25f; }  // the target's middle this far in front of his position: the first hitbox's
                                            // centre (6.5 ahead) + half its size (7.5); v3.4.1: 17.6
float cem_fair_aim_y() { return -7.0f; }   // his feet this far over the target's feet: its middle (8 up) on the
                                            // hitbox's height (15 up); v3.4.1: -2.44
float cem_fair_vx;      // the horizontal speed he carried into the window (its size)
int cem_fair_on;        // 1 while the forward air's window runs (or its speed's hold)
int cem_fair_cap;       // 1 when cem_fair took the air speed cap off
int cem_jmp;            // v2.7: the jump this airtime: 1000 x (1 forward jump right, 2 left, 3 air jump right, 4 left)
                        // + the frames since it (0 none)

// v2.7: MHUR's horizontal movement speed now for the jump he made (ParamDB ActionParamTable Ch101: JumpForward
// 800 -> 700 cm/s over 1 s; AirJumpForward 1400 -> 1600 over 0.01 s), units a frame; 0 none
float cem_jmp_speed()
{
    int k;
    float t;
    k = cem_jmp / 1000;
    t = (float)(cem_jmp % 1000);
    if (k == 1 || k == 2)
    {
        if (t > 60.0f)
        {
            t = 60.0f;
        }
        return 1.74f - 0.2175f * t / 60.0f;
    }
    if (k == 3 || k == 4)
    {
        if (t >= 1.0f)
        {
            return 3.48f;
        }
        return 3.04f;
    }
    return 0;
}

float cem_jmp_dir()                     // its way on screen (1 right, -1 left)
{
    if (cem_jmp / 1000 == 2 || cem_jmp / 1000 == 4)
    {
        return -1.0f;
    }
    return 1.0f;
}

// every frame: a Jump (0xB) started with the stick held sideways is a forward jump (MHUR's JumpForward), a
// JumpAerial (0xC) an air jump; counted while in the air, cleared on the ground
void cem_jmp_track()
{
    float sx;
    if (global18 != 0x2 && global4 != 0xb && global4 != 0xc && global4 != 0xa)
    {
        cem_jmp = 0;
        return;
    }
    if ((global4 == 0xb || global4 == 0xc) && MotionModuleF(0x1) < 1.0f)
    {
        sx = WorkModuleF(0, 0x0f000260);
        if (global4 == 0xc)
        {
            cem_jmp = 3000;
            if (sx < -0.3f || sx > -0.3f && sx < 0.3f && PostureModuleF(0) < 0)
            {
                cem_jmp = 4000;
            }
            return;
        }
        if (sx > 0.3f)
        {
            cem_jmp = 1000;
        }
        else if (sx < -0.3f)
        {
            cem_jmp = 2000;
        }
        else
        {
            cem_jmp = 0;                // a straight-up jump: no forward speed in MHUR (JumpVertical)
        }
        return;
    }
    if (cem_jmp > 0 && cem_jmp % 1000 < 999)
    {
        cem_jmp += 1;
    }
}

float cem_abs(float v)
{
    if (v < 0)
    {
        return -v;
    }
    return v;
}

float cem_sqrt(float v)
{
    float g;
    int i;
    if (v <= 0)
    {
        return 0;
    }
    g = v;
    if (g < 1.0f)
    {
        g = 1.0f;
    }
    i = 0;
    while (i < 0xc)
    {
        g = (g + v / g) * 0.5f;
        i += 1;
    }
    return g;
}

// v2.2 (the user: the forward air only moved him down, the air tech didn't move him): set his air speed through the
// energies' reset (KineticModule op 0xE, the game's own way: Mario's cape, func_2263, sets energy 3 so; the jump sets
// gravity's 1 so); v2's op 0x11 on energy 3 did nothing in the air. Across: the stop energy (3, type 6); up / down:
// gravity's (1); air control's (2) zeroed.
// v3.4.3 (the user: "most speed types out of hitstun don't work"): a launch's speed is kinetic energy 4's (the damage
// energy: the damage statuses' kinetic types 0x20 - 0x25 reset it, 0x02E7C2A0 / 0x02E7BF2C). Every kinetic type change
// turns energy 4 on again (the setter's 0x02E7F8D4 disables every energy, then always enables 4 and 6) without clearing
// it; op 0x11 / op 0xE on energies 1 - 3 never reach it; and outside hitstun it decays at only fighter_param_common
// 0x2000122 (0.051) a frame (the stop-class update 0x02E84348, damage types 1 - 3). So every speed he set after a hit
// had what was left of the launch added (a 3.0 launch: 2.0 still there 20 frames on, 40 more frames to fade). Smash's
// own statuses that set their own speed drop it with its clear-speed (op 0x7: the energy's vt +0x24): Mario's tech
// (func_811), the jump out of tumble (func_861: statuses 0xC / 0xD / 0x154), the landing (func_385). The same here:
// before every speed his moves set (tools/cementoss_kinetic_test.py runs it on the game's own kinetic code). Fighters
// only: op 7 asserts for a non-fighter (0x02C5174C: the object id's category), so never in the articles' MSC
void cem_drop_launch()
{
    KineticModule(0x7, 0x4);
}

void cem_set_speed(float vx, float vy)
{
    cem_drop_launch();                  // v3.4.3: the launch's leftover not added to it
    KineticModule(0xb, 0x3);
    KineticModule(0xe, 0x3, 0x6, vx, 0, 0, 0, 0);
    KineticModule(0xe, 0x2, 0, 0, 0, 0, 0, 0);
    KineticModule(0xe, 0x1, 0, 0, vy, 0, 0, 0);
}

// the opponent in the area in front of him nearest to him (its slot + 1), 0 none
int cem_fair_find()
{
    float x;
    float y;
    float lr;
    float dx;
    float dy;
    float d;
    float best;
    int s;
    int k;
    x = WorkModuleF(0, 0x0f000000);
    y = WorkModuleF(0, 0x0f000001);
    lr = PostureModuleF(0);
    k = 0;
    best = 0;
    s = 0;
    while (s < 0x8)
    {
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) != 0)
        {
            dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - x;
            dy = WorkModuleF(0, 0x0f000021 + 0x4 * s) - y;
            if (cem_abs(dx) >= 0.01f || cem_abs(dy) >= 0.01f)       // not his own place
            {
                if (dx * lr >= 0 && dx * lr <= cem_fair_reach() && cem_abs(dy) <= cem_fair_reach())
                {
                    d = dx * dx + dy * dy;
                    if (k == 0 || d < best)
                    {
                        best = d;
                        k = s + 0x1;
                    }
                }
            }
        }
        s += 1;
    }
    return k;
}

void cem_fair_end()
{
    if (cem_fair_cap)
    {
        if (global64 == 0)
        {
            WorkModule(0x14, 0x20000044);   // the air speed cap back (a roll-off's hold keeps its own)
        }
        cem_fair_cap = 0;
    }
    cem_fair_on = 0;
    cem_fair_slot = 0;
    cem_fair_vx = 0;
}

// v2.9 (the user: "he can't pass the opponent"): after the chase window his kept speed toward the target is cut where
// his front would pass theirs (12 apart), for the rest of the forward air
void cem_fair_hold_front()
{
    int s;
    float dx;
    float vx;
    if (cem_fair_slot == 0)
    {
        return;
    }
    s = cem_fair_slot - 0x1;
    if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0)
    {
        return;
    }
    dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000);
    vx = KineticModuleF(0xa, 0x3);
    if (dx > 0 && vx > 0 && vx > dx - cem_fair_stop())
    {
        vx = dx - cem_fair_stop();
        if (vx < 0)
        {
            vx = 0;
        }
        cem_drop_launch();              // v3.4.3
        KineticModule(0x11, 0x3, vx, KineticModuleF(0xb, 0x3));
    }
    else if (dx < 0 && vx < 0 && vx < dx + cem_fair_stop())
    {
        vx = dx + cem_fair_stop();
        if (vx > 0)
        {
            vx = 0;
        }
        cem_drop_launch();              // v3.4.3
        KineticModule(0x11, 0x3, vx, KineticModuleF(0xb, 0x3));
    }
}

// v3.3.2: toward the target, the rest of the way over the frames left to the first active frame, both axes; never back
// away from it along his facing (a target nearer than the reach: no approach across, only the height)
void cem_fair_aim(float f)
{
    int s;
    float lr;
    float n;
    float vx;
    float vy;
    s = cem_fair_slot - 0x1;
    lr = PostureModuleF(0);
    if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0 ||
        (WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000)) * lr <= 0)
    {
        cem_fair_slot = 0;
        return;
    }
    n = cem_fair_first() - f;
    if (n < 1.0f)
    {
        n = 1.0f;
    }
    vx = (WorkModuleF(0, 0x0f000020 + 0x4 * s) - lr * cem_fair_aim_x() - WorkModuleF(0, 0x0f000000)) / n;
    vy = (WorkModuleF(0, 0x0f000021 + 0x4 * s) + cem_fair_aim_y() - WorkModuleF(0, 0x0f000001)) / n;
    if (vx * lr < 0)
    {
        vx = 0;
    }
    cem_drop_launch();                                          // v3.4.3
    KineticModule(0x11, 0x2, 0, KineticModuleF(0xb, 0x2));     // no air control in the window
    cem_set_speed(vx, vy);
}

void cem_fair_update()
{
    float f;
    float lr;
    float dx;
    float v;
    float vx;
    float m;
    int s;
    cem_jmp_track();
    if (global4 != 0x34 || WorkModule(0x6, 0x11000002) != 0x69 || StatusModule(0x1) != 0x2)
    {
        if (cem_fair_on)
        {
            cem_fair_end();
        }
        return;
    }
    f = MotionModuleF(0x1);
    if (f < 1.0f && cem_fair_on)
    {
        cem_fair_end();                     // a new forward air
    }
    if (cem_fair_on == 0)
    {
        if (f < cem_fair_detect() || f >= cem_fair_detect() + 1.0f)
        {
            return;                         // the window's first frame decides it
        }
        cem_fair_slot = cem_fair_find();
        vx = KineticModuleF(0xa, 0x3) + KineticModuleF(0xa, 0x2);
        cem_fair_vx = cem_abs(vx);
        if (cem_fair_slot == 0 && (cem_jmp_speed() <= cem_fair_vx || cem_fair_hov))
        {
            return;                         // no target, no MHUR momentum bigger than his own: as it is (v3.3.2: a
        }                                   // hovering one with no target: his own air drift, its height held)
        cem_fair_on = 0x1;
        if (WorkModule(0x10, 0x20000044) == 0)
        {
            WorkModule(0x13, 0x1, 0x20000044);  // no air speed cap: the speed carries
            cem_fair_cap = 0x1;
        }
    }
    if (cem_fair_slot && f <= cem_fair_first())
    {
        cem_fair_aim(f);                    // v3.3.2: there on the first active frame
        return;
    }
    if (cem_fair_slot && f > cem_fair_first())
    {
        s = cem_fair_slot - 0x1;
        dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000);
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0 || dx * PostureModuleF(0) <= 0)
        {
            cem_fair_slot = 0;              // passed (behind him) or gone: the tracking ends
        }
        if (cem_fair_cap)
        {
            cem_fair_cap = 0;
            global64 = 1;
            rolloff_dir = 0;
        }
        return;                             // after it: his velocity kept (no clamp)
    }
    if (f > cem_fair_home())                // after the window: nothing cleared; the cap to the roll-off's hold
    {
        if (cem_fair_cap)
        {
            cem_fair_cap = 0;
            global64 = 1;
            rolloff_dir = 0;
        }
        return;                             // v3.3.1 (the user): no clamp at the target (v2.9's hold at its front gone)
    }
    cem_drop_launch();                                          // v3.4.3
    KineticModule(0x11, 0x2, 0, KineticModuleF(0xb, 0x2));     // no air control in the window
    lr = PostureModuleF(0);
    v = cem_fair_vx;                        // what he carries, or MHUR's movement speed if that's bigger
    m = cem_jmp_speed();
    if (m > v)
    {
        v = m;
    }
    if (cem_fair_slot && v < cem_fair_min_speed())
    {
        v = cem_fair_min_speed();           // v2.9 (the user: "reach them sooner"): toward a target at least this
    }
    vx = KineticModuleF(0xa, 0x3) + KineticModuleF(0xa, 0x2);
    if (cem_fair_slot)
    {
        s = cem_fair_slot - 0x1;
        if (WorkModuleF(0, 0x0f000023 + 0x4 * s) == 0)
        {
            cem_fair_slot = 0;              // the target is gone: on as it goes
        }
    }
    if (cem_fair_slot)
    {
        // v3.3.1 (the user: "forward air doesn't clamp its speed after reaching an opponent"): straight at it across
        // (_turnRate 1, 2D) at his full speed while it is in front of him; once he has passed it (it isn't in front)
        // the tracking ends and he carries his speed (v2.9 slowed him to stop at its front, 12 apart; never turns back)
        dx = WorkModuleF(0, 0x0f000020 + 0x4 * s) - WorkModuleF(0, 0x0f000000);
        if (dx * lr <= 0)
        {
            cem_fair_slot = 0;
            cem_fair_vx = v;                // his speed as it is (the chase's), kept on
        }
    }
    if (cem_fair_slot)
    {
        if (dx > 0)
        {
            vx = v;
        }
        else
        {
            vx = -v;
        }
    }
    else if (vx > 0.01f)
    {
        vx = v;
    }
    else if (vx < -0.01f)
    {
        vx = -v;
    }
    else
    {
        vx = v * cem_jmp_dir();
    }
    cem_set_speed(vx, KineticModuleF(0xb, 0x1));
}

// =====================================================================================================================
// Cementoss v2 (fighters/cementoss/README.md "v2"): his three specials, as designed (fighters/cementoss/design.md).
//   neutral special (status 0x152) = alpha, Pillar Split: held, aimed; a cement ball that becomes a pillar
//   side special    (status 0x153) = beta, Load-Bearing Wall: slam, held and steered (X along the stage, Z in / out)
//   down special    (status 0x155) = gamma, Structural Slab: held, aimed; a cement ball that becomes a slab (a platform)
// Each spends a magazine shot (cem_use); the shots reload one at a time after a delay, an emptied magazine takes the
// longer penalty reload (cem_tick). v2.8 (the user: "we're cutting the level-up gimmick"): every special stays at
// MHUR's level 1 for good: the values below are level 1's (the per-level table: README). His articles (tools/extra_kinds.json): 5 cemball, 6 cempillar, 7 cemwall,
// 8 cemslab (fighters/cementoss/weapons/*.c). They talk through his shared variables VAR_24 - VAR_31 (any object reads /
// writes them as SLOTn_SHARED_k):
//   VAR_24 spawn code (0: free): type (1 alpha ball, 2 gamma ball, 3 pillar, 4 slab, 5 wall section)
//          + 256 x seq (that type's count); the article reads it in its first frame and clears it
//   VAR_25 / VAR_26 the spawn point (world X / Y); VAR_27 its parameter (ball: the aim, screen degrees; pillar / slab:
//          the surface (0 none, 1 floor, 2 wall facing right, 3 wall facing left, 4 ceiling); wall section: direction
//          (1 right, 2 left, 3 in, 4 out) + 8 x section id + 512 x (2 z + 200))
//   VAR_28 a ball's request (0: free): type (3 pillar / 4 slab) + 256 x (surface + 16 x its flight, v3.3.4); VAR_29 /
//   VAR_30 its point
//   VAR_31 his attack's damage to cement (v2.3; 0 - 127, bit 6 included: v2's wall control is gone) and the newest of
//          each type
//          + 128 x (wall seq % 64) + 8192 x (pillar seq % 64) + 524288 x (slab seq % 16): an article older than its
//          type's cap (cem_cap_*) crumbles
// The HUD: CEM_HUD_A / B / G (0x0F0003E2 - 0x3E4, tools/cementoss_cave.c) every frame.
int cem_sh_a;
int cem_sh_b;
int cem_sh_g;
int cem_tm_a;
int cem_tm_b;
int cem_tm_g;
int cem_ph_a;
int cem_ph_b;
int cem_ph_g;
int cem_ready;          // the magazines set up (first frame / after a KO)
int cem_ph;             // the special's phase
int cem_t;              // frames in it
float cem_aim;          // the aim, degrees along his facing (90 up, -90 down)
int cem_fired;
int cem_seq_p;
int cem_seq_w;
int cem_seq_s;
int cem_pend;           // a spawn waiting for VAR_24 to be free: its code (0 none) ...
int cem_pend_art;       // ... its article
float cem_pend_x;
float cem_pend_y;
float cem_pend_p;
float cem_wx;           // beta: the wall's tip (world X, its depth Z), its base Y
float cem_wz;
float cem_wy;
int cem_wdir;           // the growing section's direction (1 right, 2 left, 3 in, 4 out), 0: none
int cem_wseg;           // its id (1 - 63)
int cem_wturn;          // 1 once it has turned into Z (it may then pass behind its start)
int cem_wfirst;         // the first section's X direction
int cem_wgrow;          // 1: the tip moved this frame

// ---------------------------------------------------------------- the magazines' values (level 1's: v2.8)
int cem_max(int k)              // shots: alpha 5, beta 1, gamma 2
{
    if (k == 0)
    {
        return 5;
    }
    if (k == 1)
    {
        return 1;
    }
    return 2;
}

int cem_reload(int k)           // frames a shot: alpha 2.5 s, beta 4 s, gamma 9 s
{
    if (k == 0)
    {
        return 150;
    }
    if (k == 1)
    {
        return 240;
    }
    return 540;
}

int cem_delay(int k)            // before the first reload: alpha 1 s, beta / gamma 1.5 s
{
    if (k == 0)
    {
        return 60;
    }
    return 90;
}

int cem_penalty(int k)          // the emptied magazine's reload: alpha 8.5 s, beta 4 s, gamma 12 s
{
    if (k == 0)
    {
        return 510;
    }
    if (k == 1)
    {
        return 240;
    }
    return 720;
}

int cem_pdelay(int k)           // before it: alpha 2 s, beta / gamma 3 s
{
    if (k == 0)
    {
        return 120;
    }
    return 180;
}

// ---------------------------------------------------------------- the magazines
int cem_shots(int k)
{
    if (k == 0)
    {
        return cem_sh_a;
    }
    if (k == 1)
    {
        return cem_sh_b;
    }
    return cem_sh_g;
}

int cem_timer(int k)
{
    if (k == 0)
    {
        return cem_tm_a;
    }
    if (k == 1)
    {
        return cem_tm_b;
    }
    return cem_tm_g;
}

int cem_phase(int k)            // 0 full / waiting, 1 delay, 2 reloading, 3 penalty delay, 4 penalty reload
{
    if (k == 0)
    {
        return cem_ph_a;
    }
    if (k == 1)
    {
        return cem_ph_b;
    }
    return cem_ph_g;
}

void cem_set(int k, int shots, int timer, int phase)
{
    if (k == 0)
    {
        cem_sh_a = shots;
        cem_tm_a = timer;
        cem_ph_a = phase;
    }
    else if (k == 1)
    {
        cem_sh_b = shots;
        cem_tm_b = timer;
        cem_ph_b = phase;
    }
    else
    {
        cem_sh_g = shots;
        cem_tm_g = timer;
        cem_ph_g = phase;
    }
}

void cem_fill()
{
    cem_set(0, cem_max(0), 0, 0);
    cem_set(1, cem_max(1), 0, 0);
    cem_set(2, cem_max(2), 0, 0);
}

int cem_has(int k)
{
    return cem_shots(k) > 0;
}

// a shot spent: the last one -> the penalty; else the reload starts (it goes on if it already runs)
void cem_use(int k)
{
    int s;
    s = cem_shots(k) - 1;
    if (s <= 0)
    {
        cem_set(k, 0, cem_pdelay(k), 3);
        return;
    }
    if (cem_phase(k) == 0)
    {
        cem_set(k, s, cem_delay(k), 1);
        return;
    }
    cem_set(k, s, cem_timer(k), cem_phase(k));
}

void cem_tick(int k)
{
    int s;
    int tm;
    int ph;
    s = cem_shots(k);
    tm = cem_timer(k);
    ph = cem_phase(k);
    if (ph == 0)
    {
        cem_set(k, s, tm, ph);
        return;
    }
    tm -= 1;
    if (tm > 0)
    {
        cem_set(k, s, tm, ph);
        return;
    }
    if (ph == 1)
    {
        cem_set(k, s, cem_reload(k), 2);
    }
    else if (ph == 2)
    {
        s += 1;
        if (s >= cem_max(k))
        {
            cem_set(k, cem_max(k), 0, 0);
        }
        else
        {
            cem_set(k, s, cem_reload(k), 2);
        }
    }
    else if (ph == 3)
    {
        cem_set(k, 0, cem_penalty(k), 4);
    }
    else
    {
        cem_set(k, cem_max(k), 0, 0);
    }
}

// the HUD word: shots + 8 x max + 64 x reload left (0 - 100) + 6464 x penalty (v2.8: no level; the executable reads
// level 1 from a 0)
int cem_hud_word(int k)
{
    int ph;
    int left;
    ph = cem_phase(k);
    left = 0;
    if (ph == 1 || ph == 3)
    {
        left = 100;
    }
    else if (ph == 2)
    {
        left = (cem_timer(k) * 100 + cem_reload(k) - 1) / cem_reload(k);
    }
    else if (ph == 4)
    {
        left = (cem_timer(k) * 100 + cem_penalty(k) - 1) / cem_penalty(k);
    }
    if (left > 100)
    {
        left = 100;
    }
    return cem_shots(k) + 8 * cem_max(k) + 64 * left + 6464 * (ph >= 3);
}

// the special inputs' checks (Mario's func_72 hooks: global28 N, global25 S, global27 Lw): only with a shot
int cem_can_a()
{
    return cem_has(0);
}

int cem_can_b()
{
    return cem_has(1);
}

int cem_can_g()
{
    return cem_has(2);
}

// ---------------------------------------------------------------- shared variables / articles
float cem_var(int n)
{
    return WorkModuleF(0, 0x0f000300 + n);
}

void cem_set_var(int n, float v)
{
    WorkModule(0, v + 0, 0x0f000300 + n);
}

// sounds (tools/cementoss_sound.py: MHUR's SeCh101 / VoCh101 audio in Mario's special tones of his own banks):
// SE 0x0002LLLL (Mario's se row 2, label LL), voice 0x005ELLLL (row 94)
int cem_se_a_shot() { return 0x20036; }    // Special_N01 <- SeCh101_AttackUnique1Shot
int cem_se_pillar() { return 0x20037; }    // Special_N02 <- AttackUnique1Wall_0
int cem_se_wall() { return 0x2003b; }      // Special_S01 <- AttackUnique1Wall_1
int cem_se_dive() { return 0x2003c; }      // Special_S02 <- AttackUnique1Shotb
int cem_se_slam() { return 0x2003d; }      // Special_S03 <- AttackUnique1WallCrash_0
int cem_se_g_hold() { return 0x20031; }    // Special_L01 <- AttackUnique3Charge
int cem_se_g_shot() { return 0x20032; }    // Special_L02 <- AttackUnique3Shot2
int cem_se_slab() { return 0x20033; }      // Special_L03 <- AttackUnique1Wall_2
// v2.2 / v2.4 (the user: MHUR's random voice pools; bug 29: each special its own lines): each special rolls among its
// MHUR skill cue's six lines (tools/cementoss_sound.py: VoCh101_AttackUnique<N>S_0 - 2 at labels 0x40 - 0x48, M_0 at
// 046 - 048, M_1 / M_2 at 0x4C - 0x51); beta in the air its AttackUniqueAir2S_0 - 2 / M_0 (0x49 - 0x4B, 049)
int cem_pick(int k, int a, int b, int c, int d, int e, int f)
{
    if (k == 0)
    {
        return a;
    }
    if (k == 1)
    {
        return b;
    }
    if (k == 2)
    {
        return c;
    }
    if (k == 3)
    {
        return d;
    }
    if (k == 4)
    {
        return e;
    }
    return f;
}

// v2.4 (MHUR's executable / ACB, VoCh101: the skill cues are SwitchSelectors on Selector_VisualLevel picking the S / M
// / L line set by the skill's visual level, each set a RandomNoRepeat). v3.2 (the user): the MAX-level set, L, always
// (gameplay stays level 1): AttackUnique1 / 2 / 3 L on the ground, AttackUniqueAir1 / 2 / 3 L in the air (alpha and
// gamma used their ground lines in the air before). Never the same line twice in a row (RandomNoRepeat), each cue its
// own. Labels: tools/cementoss_sound.py SKILL_POOLS.
int cem_vc_prev;        // each cue's last line (1 - 3, 0 none), a base-4 digit each: alpha, beta, gamma, their air ones
                        // (the 128-global limit)

int cem_pow4(int k)
{
    int p;
    p = 1;
    while (k > 0)
    {
        p = p * 4;
        k = k - 1;
    }
    return p;
}

int cem_vc_line(int k, int a, int b, int c)     // one of a / b / c at random, never cue k's last one
{
    int u;
    int last;
    int i;
    u = cem_pow4(k);
    last = (cem_vc_prev / u) % 4;
    i = randi(0, 3);
    if (i + 1 == last)
    {
        i = (i + 1 + randi(0, 2)) % 3;
    }
    cem_vc_prev = cem_vc_prev + (i + 1 - last) * u;
    return 0x5e0000 + cem_pick(i, a, b, c, a, a, a);
}

int cem_vc_a()
{
    if (global18 == 0x2)
    {
        return cem_vc_line(3, 0x48, 0x49, 0x4a);    // AttackUniqueAir1L_0 - 2
    }
    return cem_vc_line(0, 0x2e, 0x40, 0x41);        // AttackUnique1L_0 - 2
}

int cem_vc_b()
{
    return cem_vc_line(1, 0x2f, 0x42, 0x43);        // AttackUnique2L_0 - 2
}

int cem_vc_g()
{
    if (global18 == 0x2)
    {
        return cem_vc_line(5, 0x4b, 0x4c, 0x4d);    // AttackUniqueAir3L_0 - 2
    }
    return cem_vc_line(2, 0x30, 0x44, 0x45);        // AttackUnique3L_0 - 2
}

int cem_vc_b_air()
{
    return cem_vc_line(4, 0x31, 0x46, 0x47);        // AttackUniqueAir2L_0 - 2
}

int cem_vc_u()                                      // the stairs' start (v3.3, the user): one of MHUR's low-level (S)
{                                                   // skill lines at random, never the last one again (labels 0x4E -
    int last;                                       // 0x52: Unique1 / 2 / 3 S, UniqueAir1 / 3 S); its last pick in
    int i;                                          // cem_vc_prev's 7th base-4 digit and up (4096 x (pick + 1))
    last = cem_vc_prev / 4096;
    i = randi(0, 5);
    if (i + 1 == last)
    {
        i = (i + 1 + randi(0, 4)) % 5;
    }
    cem_vc_prev = cem_vc_prev % 4096 + 4096 * (i + 1);
    return 0x5e004e + i;
}

void cem_sound(int id)
{
    SoundModule(0x2710, id);
}

void cem_spawn_try()
{
    if (cem_pend == 0 || cem_var(24) > 0.5f)
    {
        return;
    }
    cem_set_var(25, cem_pend_x);
    cem_set_var(26, cem_pend_y);
    cem_set_var(27, cem_pend_p);
    cem_set_var(24, (float)cem_pend);
    ArticleModule(0x2710, cem_pend_art);
    cem_pend = 0;
}

// an article made now if VAR_24 is free, else on the next free frame (one waits; a newer one replaces it)
void cem_spawn(int art, int code, float x, float y, float p)
{
    cem_pend = code;
    cem_pend_art = art;
    cem_pend_x = x;
    cem_pend_y = y;
    cem_pend_p = p;
    cem_spawn_try();
}

// v2.3 (the user's bug 19): his own attack's damage to his cement: his body scripts write a hitbox's damage (x the
// cement multiplier: the jabs x2) to his VAR_23 while it is out (tools/cementoss_build.py cement_marks); cleared on a
// status change (a script cut short); passed to his cement in VAR_31's low 7 bits (0 none, 1 - 127 %)
int cem_atk_status;
int cem_attack_word()
{
    float d;
    if (global4 != cem_atk_status)
    {
        cem_atk_status = global4;
        WorkModule(0, 0, 0x0f000317);
    }
    d = WorkModuleF(0, 0x0f000317);
    if (d < 0.5f)
    {
        return 0;
    }
    if (d > 127.0f)
    {
        return 127;
    }
    return (int)(d + 0.5f);
}

void cem_ctl()
{
    int w;
    w = cem_attack_word();
    cem_set_var(31, (float)(w + 128 * (cem_seq_w % 64) + 8192 * (cem_seq_p % 64) + 524288 * (cem_seq_s % 16)));
}

// a ball's request (VAR_28): its pillar / slab
void cem_requests()
{
    int c;
    int type;
    int surf;
    c = (int)(cem_var(28) + 0.5f);
    if (c <= 0 || cem_pend != 0)
    {
        return;
    }
    type = c % 16;
    surf = c / 256;
    if (type == 3)
    {
        cem_seq_p += 1;
        cem_spawn(6, 3 + 256 * (cem_seq_p % 64), cem_var(29), cem_var(30), (float)surf);
        cem_sound(cem_se_pillar());
    }
    else if (type == 4)
    {
        cem_seq_s += 1;
        cem_spawn(8, 4 + 256 * (cem_seq_s % 16), cem_var(29), cem_var(30), (float)surf);
        if (surf % 16 == 1)             // v2.6.1: on a floor: its push-up (cemslab.c: spread, wait, push) + 8 frames
                                        // (v3.3.4: surf + 16 x its ball's flight, cemball cb_way)
        {
            cem_rs = 2 * (15 + 30 + 6 + 8);
            cem_sl_x = cem_var(29);
            cem_sl_y = cem_var(30);
        }
        cem_sound(cem_se_slab());
    }
    cem_set_var(28, 0);
}

// every frame (the per-frame hook): the magazines, the HUD, the articles' mail
void cem_v2_frame()
{
    if (cem_ready == 0 || global4 == 0xb1 || global4 == 0xb2)
    {
        cem_fill();                     // full at the start and at every KO / respawn
        cem_ready = 1;
        cem_wdir = 0;
        cem_pend = 0;
    }
    cem_tick(0);
    cem_tick(1);
    cem_tick(2);
    WorkModule(0, (float)cem_hud_word(0), 0x0f0003e2);
    WorkModule(0, (float)cem_hud_word(1), 0x0f0003e3);
    WorkModule(0, (float)cem_hud_word(2), 0x0f0003e4);
    if (global4 != 0x153)
    {
        cem_wdir = 0;                   // the wall stops growing out of beta
        cem_wgrow = 0;
    }
    cem_requests();
    cem_spawn_try();
    cem_ctl();
    cem_tech_reset();
}

// ---------------------------------------------------------------- aiming
float cem_stick_x()                     // along his facing
{
    return WorkModuleF(0, 0x0f000260) * PostureModuleF(0);
}

float cem_stick_y()
{
    return WorkModuleF(0, 0x0f000111);
}

// the aim from the stick (degrees along his facing, -90 down to 90 up); the stick held back turns him round
void cem_read_aim()
{
    float x;
    float y;
    x = cem_stick_x();
    y = cem_stick_y();
    if (x * x + y * y < 0.0625f)
    {
        return;                         // neutral: the aim kept
    }
    if (x < 0)
    {
        x = 0;                          // v2.2 (the user): never behind him, no turn: a back input aims straight up /
                                        // down, or keeps the aim when level
        if (cem_abs(y) < 0.25f)
        {
            return;
        }
    }
    cem_aim = MathF(0x1, y, x) * 57.29578f;
    if (cem_aim > 90.0f)
    {
        cem_aim = 90.0f;
    }
    if (cem_aim < -90.0f)
    {
        cem_aim = -90.0f;
    }
}

float cem_aimf()                        // v2.2: the aim as a fractional variant index, 0 straight down - 12 straight up
{
    return (cem_aim + 90.0f) / 15.0f;
}

int cem_min_i(int a, int b)
{
    if (a < b)
    {
        return a;
    }
    return b;
}

int cem_step()                          // the strip's variant: 13 steps of 15 degrees, 0 straight down - 12 straight up
{
    int k;
    k = (int)((cem_aim + 90.0f) / 15.0f + 0.5f);
    if (k < 0)
    {
        k = 0;
    }
    if (k > 12)
    {
        k = 12;
    }
    return k;
}

// a strip's frame on the ground / in the air (the two slots), the motion changed only when the slot does
void cem_strip(int ground, int air, float f)
{
    int slot;
    slot = ground;
    if (global18 == 0x2)
    {
        slot = air;
    }
    if (MotionModule(0x7) != slot)
    {
        MotionModule(0x1, slot, f, 0.0f);
    }
    MotionModule(0x2713, f);
}

// the kinetic / ground set-up for his situation (Mario's specials' way)
void cem_situation()
{
    cem_drop_launch();                  // v3.4.3: no launch carried into his specials (their start / a landing in them)
    if (global18 == 0)
    {
        KineticModule(0, 0x6);
        GroundModule(0x2710, 0x9);
    }
    else
    {
        KineticModule(0, 0);
        GroundModule(0x2710, 0x5);
    }
}

int cem_situation_changed()
{
    return StatusModule(0x6) == 0x1 || global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0;
}

void cem_finish()
{
    if (global18 == 0)
    {
        func_16(0, 0);
    }
    else
    {
        func_16(0xe, 0);
    }
}

// the ball's spawn point: his hand, out along the aim (his facing; the shoulder line 16 up, the arm 12)
// v2.6.1 (the user: "they spawn too far away from Cementoss' hand and move far too fast"): a ball appears at his
// throwing palm as his motion has it on the throw frame (alpha: the right hand; gamma: between both palms, where MHUR's
// AN_ProjectileNotify puts it too: socket chest + 50 cm forward), per aim step, ground or air: the generated table
// below (tools/cementoss_hand_table.py). Was a guess: 12 / 13 along the aim from 16 / 13 above his feet
// ---- generated: tools/cementoss_hand_table.py (his throwing palm at the throw, per aim step) ----
float cem_hand_k(int kind, int k, int axis)
{
    if (kind == 0)                     // D00SpecialNShot
    {
        if (axis == 0)
        {
            if (k == 0) { return 7.34f; }
            if (k == 1) { return 5.79f; }
            if (k == 2) { return 4.04f; }
            if (k == 3) { return 2.18f; }
            if (k == 4) { return 0.33f; }
            if (k == 5) { return -1.43f; }
            if (k == 6) { return -2.98f; }
            if (k == 7) { return -4.26f; }
            if (k == 8) { return -5.20f; }
            if (k == 9) { return -5.75f; }
            if (k == 10) { return -5.91f; }
            if (k == 11) { return -5.68f; }
            return -5.11f;
        }
        if (axis == 1)
        {
            if (k == 0) { return 19.48f; }
            if (k == 1) { return 20.48f; }
            if (k == 2) { return 21.12f; }
            if (k == 3) { return 21.37f; }
            if (k == 4) { return 21.19f; }
            if (k == 5) { return 20.62f; }
            if (k == 6) { return 19.69f; }
            if (k == 7) { return 18.45f; }
            if (k == 8) { return 17.00f; }
            if (k == 9) { return 15.42f; }
            if (k == 10) { return 13.81f; }
            if (k == 11) { return 12.28f; }
            return 10.92f;
        }
    }
    if (kind == 1)                     // D00SpecialAirNShot
    {
        if (axis == 0)
        {
            if (k == 0) { return 7.34f; }
            if (k == 1) { return 5.79f; }
            if (k == 2) { return 4.04f; }
            if (k == 3) { return 2.18f; }
            if (k == 4) { return 0.33f; }
            if (k == 5) { return -1.43f; }
            if (k == 6) { return -2.98f; }
            if (k == 7) { return -4.26f; }
            if (k == 8) { return -5.20f; }
            if (k == 9) { return -5.75f; }
            if (k == 10) { return -5.91f; }
            if (k == 11) { return -5.68f; }
            return -5.11f;
        }
        if (axis == 1)
        {
            if (k == 0) { return 20.33f; }
            if (k == 1) { return 21.33f; }
            if (k == 2) { return 21.97f; }
            if (k == 3) { return 22.22f; }
            if (k == 4) { return 22.04f; }
            if (k == 5) { return 21.47f; }
            if (k == 6) { return 20.54f; }
            if (k == 7) { return 19.30f; }
            if (k == 8) { return 17.85f; }
            if (k == 9) { return 16.27f; }
            if (k == 10) { return 14.66f; }
            if (k == 11) { return 13.13f; }
            return 11.77f;
        }
    }
    if (kind == 2)                     // D03SpecialLwLight
    {
        if (axis == 0)
        {
            if (k == 0) { return 3.33f; }
            if (k == 1) { return 4.68f; }
            if (k == 2) { return 5.85f; }
            if (k == 3) { return 6.77f; }
            if (k == 4) { return 7.33f; }
            if (k == 5) { return 7.50f; }
            if (k == 6) { return 7.24f; }
            if (k == 7) { return 6.55f; }
            if (k == 8) { return 5.45f; }
            if (k == 9) { return 4.01f; }
            if (k == 10) { return 2.30f; }
            if (k == 11) { return 0.41f; }
            return -1.54f;
        }
        if (axis == 1)
        {
            if (k == 0) { return 5.55f; }
            if (k == 1) { return 6.15f; }
            if (k == 2) { return 7.12f; }
            if (k == 3) { return 8.42f; }
            if (k == 4) { return 9.96f; }
            if (k == 5) { return 11.66f; }
            if (k == 6) { return 13.40f; }
            if (k == 7) { return 15.07f; }
            if (k == 8) { return 16.57f; }
            if (k == 9) { return 17.80f; }
            if (k == 10) { return 18.68f; }
            if (k == 11) { return 19.16f; }
            return 19.19f;
        }
    }
    if (kind == 3)                     // D03SpecialAirLwLight
    {
        if (axis == 0)
        {
            if (k == 0) { return 3.53f; }
            if (k == 1) { return 4.83f; }
            if (k == 2) { return 5.92f; }
            if (k == 3) { return 6.71f; }
            if (k == 4) { return 7.13f; }
            if (k == 5) { return 7.14f; }
            if (k == 6) { return 6.71f; }
            if (k == 7) { return 5.85f; }
            if (k == 8) { return 4.61f; }
            if (k == 9) { return 3.05f; }
            if (k == 10) { return 1.25f; }
            if (k == 11) { return -0.68f; }
            return -2.64f;
        }
        if (axis == 1)
        {
            if (k == 0) { return 8.13f; }
            if (k == 1) { return 8.91f; }
            if (k == 2) { return 10.05f; }
            if (k == 3) { return 11.48f; }
            if (k == 4) { return 13.12f; }
            if (k == 5) { return 14.87f; }
            if (k == 6) { return 16.62f; }
            if (k == 7) { return 18.26f; }
            if (k == 8) { return 19.69f; }
            if (k == 9) { return 20.81f; }
            if (k == 10) { return 21.56f; }
            if (k == 11) { return 21.89f; }
            return 21.77f;
        }
    }
    return 0;
}
// ---- end of the generated hand table ----

float cem_hand_d(int kind, int axis)
{
    float a;
    int k;
    a = cem_aimf();
    if (a < 0)
    {
        a = 0;
    }
    if (a > 12.0f)
    {
        a = 12.0f;
    }
    k = (int)a;
    if (k >= 12)
    {
        return cem_hand_k(kind, 12, axis);
    }
    return cem_hand_k(kind, k, axis) + (cem_hand_k(kind, k + 1, axis) - cem_hand_k(kind, k, axis)) * (a - (float)k);
}

float cem_hand_x(int gamma)             // world X of the palm (kind: alpha 0 / 1, gamma 2 / 3; air the odd one)
{
    int kind;
    kind = 2 * gamma;
    if (global18 == 0x2)
    {
        kind += 1;
    }
    return WorkModuleF(0, 0x0f000000) + PostureModuleF(0) * cem_hand_d(kind, 0);
}

float cem_hand_y(int gamma)
{
    int kind;
    kind = 2 * gamma;
    if (global18 == 0x2)
    {
        kind += 1;
    }
    return WorkModuleF(0, 0x0f000001) + cem_hand_d(kind, 1);
}

float cem_screen_aim()                  // the aim on screen (0 right, 90 up, 180 left)
{
    if (PostureModuleF(0) < 0)
    {
        return 180.0f - cem_aim;
    }
    return cem_aim;
}

// ---------------------------------------------------------------- alpha: Pillar Split (0x152)
// v2.2 timings: MHUR's own (tools/cementoss_mhur_timing.py: the montages' time stretch, 60 fps; checked against
// fighters/cementoss/mhur_timing.json by tools/cementoss_msc_test.py). Strips interleaved (frame t x 13 + aim index,
// fractional: the game's in-between of two frames blends two neighbouring aims, so the aim follows the stick smoothly)
int cem_nv() { return 13; }             // the aims: 13, 15 degrees apart, from straight down
int cem_a_shot_len() { return 44; }     // the shot strip's length (ab001 2 - 24, MHUR time: 0.044 - 0.778 s)
int cem_a_fire() { return 1; }          // the throw: MHUR's BP_ProjectileNotify2 (ab001 0.1 s -> 1.3 frames in)
int cem_a_hold_max() { return 180; }    // held at most 3 s

int cem_a_loop()
{
    float f;
    if (cem_situation_changed())
    {
        cem_situation();
    }
    cem_t += 1;
    if (cem_ph == 0)
    {
        cem_read_aim();
        cem_strip(0x211, 0x215, cem_aimf());
        if (ControlModule(0x2712, 0x1) == 0 || cem_t >= cem_a_hold_max())
        {
            cem_ph = 1;                 // released: the shot
            cem_t = 0;
        }
        return 0;
    }
    f = (float)(cem_nv() * cem_min_i(cem_t, cem_a_shot_len() - 1)) + cem_aimf();
    cem_strip(0x212, 0x216, f);
    if (cem_t >= cem_a_fire() && cem_fired == 0)
    {
        cem_fired = 1;
        cem_use(0);
        cem_sound(cem_se_a_shot());
        cem_sound(cem_vc_a());
        cem_spawn(5, 1, cem_hand_x(0), cem_hand_y(0), cem_screen_aim());
    }
    if (cem_t >= cem_a_shot_len() - 1)
    {
        cem_finish();
    }
    return 0;
}


void cem_a_main()
{
    cem_ph = 0;
    cem_t = 0;
    cem_fired = 0;
    cem_aim = 0;
    cem_situation();
    cem_read_aim();
    cem_strip(0x211, 0x215, cem_aimf());
    func_78(cem_a_loop);
}

// ---------------------------------------------------------------- gamma: Structural Slab (0x155)
// v2.5 (the user): holdable up to 1 s. A tap (the button let go during the start) plays MHUR's sa040 / sa050 straight
// through (v2.4: MHUR's BP_ActionAttack_Unique3 fires at once), the aim the stick's when it was let go, the ball at the
// montage's AN_ProjectileNotify (clip 0.733 s at its x2 time stretch: Smash frame 24); held past the start, the
// arms-forward part loops while the stick aims (front half only, the arms following), and the fling (the ball on its
// 1st frame: the notify's point) comes on the release or when the second is up. Kept from the user's design: pushed a
// little away from the aim, a slight air stall until the throw, his momentum kept x 1.1; its ball forms its slab on
// an opponent. The strips: the start (clip 0 - 0.167 s), the arms-forward part (0.167 - 0.733 s), the fling (0.733 s -
// AN_AttackEnd 1.5 s)
int cem_g_start_len() { return 6; }     // sa040 / sa050 0 - 0.167 s (x2 time stretch: 5 frames + 1)
int cem_g_hold_len() { return 20; }     // the arms-forward strip's frames (clip 5 - 22): its loop while held
int cem_g_shot_len() { return 47; }     // the fling strip's (22 - 45: to MHUR's AN_AttackEnd 1.5 s)
int cem_g_fire_at() { return 24; }      // a tap: MHUR's AN_ProjectileNotify (sa040 / sa050 0.733 s -> Smash frame 23.9)
int cem_g_hold_max() { return 60; }     // held at most 1 s (the user), from the press
float cem_g_push() { return 1.2f; }     // pushed away from the aim at the fling (units a frame)
float cem_g_mult() { return 1.1f; }     // his momentum kept, x this
float cem_g_fall() { return 0.6f; }     // the air stall: fall speed at most this until the throw
// v3.3 (the user): at the fling in the air his speed is saved and zeroed (gravity's fall too), held at 0 for
// cem_g_stall_frames() frames (a stall), then given back x cem_g_mult(), its upward part only (a fall doesn't come back),
// with the push away from the aim. Saved in the status's own floats 0x1000006 / 7; the frames left in cem_g_tap / 2
int cem_g_stall_frames() { return 4; }
int cem_g_tap;          // 1: let go during the start (straight through); + 2 x the stall's frames left
int cem_g_t0;           // the frame before the fling's 1st

int cem_g_loop()
{
    float f;
    float a;
    float vx;
    float vy;
    int mid;
    if (cem_situation_changed())
    {
        cem_situation();
    }
    cem_t += 1;
    mid = cem_g_fire_at() - cem_g_start_len();     // the arms-forward part straight through: 18 frames
    if (cem_ph == 0)                                // the start (arms out)
    {
        if (cem_g_tap % 2 == 0 && ControlModule(0x2712, 0x1))
        {
            cem_read_aim();
        }
        else
        {
            cem_g_tap = 1;                          // let go: the aim stays as it was then
        }
        cem_strip(0x229, 0x239, (float)cem_t);
        cem_g_stall();
        if (cem_t < cem_g_start_len())
        {
            return 0;
        }
        cem_ph = 1;
        if (cem_g_tap % 2)
        {
            cem_ph = 3;
        }
        return 0;
    }
    if (cem_ph == 1)                                // the hold: the stick aims, the arms-forward part loops
    {
        if (ControlModule(0x2712, 0x1))
        {
            cem_read_aim();                         // (the release frame keeps the aim it had while held)
        }
        cem_g_stall();
        f = (float)(cem_nv() * ((cem_t - cem_g_start_len()) % cem_g_hold_len())) + cem_aimf();
        cem_strip(0x22d, 0x23d, f);
        if (ControlModule(0x2712, 0x1) == 0 || cem_t >= cem_g_hold_max())
        {
            cem_ph = 2;                             // let go / the second up: the fling from the next frame
            cem_g_t0 = cem_t;
        }
        return 0;
    }
    if (cem_ph == 3)                                // a tap: the arms-forward part once, at MHUR's timing
    {
        if (cem_t < cem_g_fire_at())
        {
            f = (float)((cem_t - cem_g_start_len()) * (cem_g_hold_len() - 1)) / (float)(mid - 1);
            cem_strip(0x22d, 0x23d, (float)(cem_nv() * cem_min_i((int)f, cem_g_hold_len() - 1)) + cem_aimf());
            cem_g_stall();
            return 0;
        }
        cem_ph = 2;
        cem_g_t0 = cem_t - 1;
    }
    f = (float)(cem_nv() * cem_min_i(cem_t - cem_g_t0, cem_g_shot_len() - 1)) + cem_aimf();
    cem_strip(0x231, 0x241, f);
    if (cem_fired == 0)
    {
        cem_fired = 1;
        cem_use(2);
        cem_sound(cem_se_g_shot());
        cem_sound(cem_vc_g());
        cem_spawn(5, 2, cem_hand_x(1), cem_hand_y(1), cem_screen_aim());
        // pushed away from the aim, his momentum kept and multiplied a little (the design)
        a = cem_screen_aim() * 0.0174533f;
        if (global18 == 0x2)
        {
            WorkModule(0, KineticModuleF(0xa, 0x3) + KineticModuleF(0xa, 0x2), 0x1000006);
            WorkModule(0, KineticModuleF(0xb, 0x1), 0x1000007);
            cem_set_speed(0, 0);
            cem_g_tap = cem_g_tap % 2 + 2 * cem_g_stall_frames();
        }
        else
        {
            vx = -cem_g_push() * MathF(0x4, a);
            cem_drop_launch();          // v3.4.3
            KineticModule(0xe, 0x3, 0x6, vx, 0, 0, 0, 0);
        }
    }
    else if (cem_g_tap >= 2)
    {
        cem_g_tap -= 2;
        if (global18 != 0x2)
        {
            cem_g_tap = cem_g_tap % 2;              // landed in the stall: nothing to give back
        }
        else if (cem_g_tap >= 2)
        {
            cem_set_speed(0, 0);                    // the stall
        }
        else
        {
            a = cem_screen_aim() * 0.0174533f;
            vx = WorkModuleF(0, 0x1000006) * cem_g_mult() - cem_g_push() * MathF(0x4, a);
            vy = WorkModuleF(0, 0x1000007);
            if (vy < 0)
            {
                vy = 0;
            }
            vy = vy * cem_g_mult() - cem_g_push() * MathF(0x5, a);
            cem_set_speed(vx, vy);
        }
    }
    if (cem_t - cem_g_t0 >= cem_g_shot_len() - 1)
    {
        cem_finish();
    }
    return 0;
}


void cem_g_stall()
{
    if (global18 == 0x2 && KineticModuleF(0xb, 0x1) < -cem_g_fall())
    {
        cem_drop_launch();              // v3.4.3
        KineticModule(0x11, 0x1, -cem_g_fall());
    }
}

void cem_g_main()
{
    cem_ph = 0;
    cem_g_tap = 0;
    cem_g_t0 = 0;
    cem_t = 0;
    cem_fired = 0;
    cem_aim = 0;
    cem_situation();
    cem_read_aim();
    if (global18 == 0x2)
    {
        MotionModule(0x1, 0x239, 0, 1.0f);
    }
    else
    {
        MotionModule(0x1, 0x229, 0, 1.0f);
    }
    cem_sound(cem_se_g_hold());
    func_78(cem_g_loop);
}

// ---------------------------------------------------------------- beta: Load-Bearing Wall (0x153)
// Ground: 0 the slam (sa000, 0x219) -> 1 the hold (sa001 loop, 0x21A) -> 2 the rise (sa002, 0x21B). Air: 10 the flip
// (sa010, 0x21D) -> 11 the dive (sa011 loop, 0x21E) until he lands -> 12 the landing slam (sa012, 0x21F) -> 1 -> 2;
// 13 the air ending (sa013, 0x220) when the dive never lands. The wall starts at the slam, in front of his hands, on
// the ground he stands on; while held (cem_b_hold_max) its tip grows cem_b_speed a frame, the stick steering it:
// along his facing / back along the stage (X), up = into the screen, down = out of it (Z). No straight reversal; on its
// first line (before any Z turn) never back behind its start; on the stage plane it goes around his body (in, along,
// back out), not through it; never past cem_b_depth in Z; it stops at a ledge (no floor under the next step).
// v2.2 timings: MHUR's own (tools/cementoss_mhur_timing.py; the montages' time stretch at 60 fps)
int cem_b_slam() { return 23; }         // sa000: AN_ProjectileNotify (WrappedUnique2) at 0.733 s -> frame 23
int cem_b_start_len() { return 33; }    // sa000 0 - 1.0 s (x2 stretch)
int cem_b_hold_len() { return 59; }     // sa001's loop (1.0 s, eased into its start: loop_blend)
int cem_b_end_len() { return 14; }      // sa002 to AN_AttackEnd (0.63 s, x3 stretch)
int cem_b_flip_len() { return 11; }     // sa010 (0.233 s)
int cem_b_dive_len() { return 15; }     // sa011's loop (0.267 s)
int cem_b_dive_max() { return 90; }     // the dive never lands: the air ending (a guess)
int cem_b_land_slam() { return 25; }    // sa012: AN_ProjectileNotify (WrappedUnique2) at 0.6 s -> frame 25
int cem_b_land_len() { return 38; }     // sa012 (0.9 s, x1.5 stretch)
int cem_b_air_end_len() { return 16; }  // sa013 (0.5 s, x2 stretch)
// v2.5: MHUR's DB (Projectile/Generator/Ch101/Shot.json "Unique2": 数 4 / 6 / 8, 発射間隔 0.1 s, 開始距離 300 cm,
// 生成距離間隔 295 cm, 生成検知+Z / -Z 300 / -700 (-1000 / -1350) cm; Character/Ch101/AttackParam.json Attack_Unique2
// 硬直時間 0.4 / 0.45 / 0.5 s), the wall at 30 % of MHUR's size (the user, bug 34: 60 % of v2.4's half)
int cem_b_hold_max()                    // the hold: until every section is placed (数 x 発射間隔: 24 / 36 / 48 frames;
{                                       // MHUR's 硬直時間 0.4 s = 24 at L1; 0.45 / 0.5 s at L4 / L9 are shorter: MHUR
    return cem_b_count() * cem_b_step();        // places the rest during the rise)
}
int cem_b_step() { return 6; }          // 発射間隔 0.1 s
float cem_b_scale() { return 0.625f; }  // v2.7 (the user): the wall at the pillars' share of MHUR's size (was 0.3)
float cem_b_cm(float cm) { return cm * 0.13048f * cem_b_scale(); }
float cem_b_reach() { return cem_b_cm(300.0f) - 0.5f * cem_b_w(); }    // 開始距離 300 cm to the first section's centre
                                                            // (24.46; was 11.74), less half its cell (cem_b_begin adds it)
float cem_b_body() { return 8.0f; }     // his body: half its width on the stage plane
float cem_b_dive_v() { return 3.2f; }   // the dive's fall speed (a guess)

// v2.2 (the user's bugs 10 / 11 / 13): the wall is built as sections (MHUR's columns, wall_01: cemwall.c), one at a
// time while held, each next to the last on a grid of its own width: along the stage (X) or in / out of the screen
// (Z, one row each way). The stick picks the next one's way (neutral: on the same way); holding forward goes on
// forward. Never back onto itself (a reversal is ignored), never back behind the first one on the stage line unless it
// has been into Z, never through him (around him, into the screen), never past a ledge.
float cem_b_size() { return 1.0f; }    // v2.3: one size at every level (MHUR's Projectile children)
int cem_left()                          // 1 facing left
{
    if (PostureModuleF(0) < 0)
    {
        return 1;
    }
    return 0;
}

// v3.3 (the user: "about 60% of the horizontal distance for each segment, but ... more segments, as if he was at level
// 9"): each section x cem_b_seg() along the wall (cemwall.c cw_seg, the model too), their spacing and the corners' shift
// with it (the overlap and the joined corners kept); level 9's count, 8 (MHUR's 数 L9) and so its hold, 48 frames
float cem_b_seg() { return 0.6f; }
float cem_b_w() { return cem_b_cm(295.0f) * cem_b_size() * cem_b_seg(); }    // the sections' spacing (生成距離間隔 295 cm: 24.06,
                                                        // was 11.55; a section is 26.91 wide: they overlap a little,
                                                        // as MHUR's)
int cem_b_count()                       // v2.5: sections a wall (数): 4 (level 1's); v3.3: 8 (level 9's)
{
    return 8;
}
float cem_b_down()                      // how far down the next section looks for its ground (生成検知-Z 700 cm: level 1's)
{
    return cem_b_cm(700.0f);            // 57.07
}
float cem_wfy;          // v2.5: the ground the last floor test found (the next section stands on it)
int cem_wcells3;
int cem_wix;            // the last section's cell (X, Z), from the first one's
int cem_wiz;
float cem_wx0;          // the first section's X
int cem_wcells;         // the cells taken (3 x 9 bits a word: (ix + 16) + 32 x (iz + 1) + 1, 0 none)
int cem_wcells2;

float cem_b_dx(int dir)
{
    if (dir == 1)
    {
        return 1.0f;
    }
    if (dir == 2)
    {
        return -1.0f;
    }
    return 0;
}

int cem_b_dz(int dir)                   // in = away from the camera (-Z)
{
    if (dir == 3)
    {
        return -1;
    }
    if (dir == 4)
    {
        return 1;
    }
    return 0;
}

int cem_b_opposite(int a, int b)
{
    return a == 1 && b == 2 || a == 2 && b == 1 || a == 3 && b == 4 || a == 4 && b == 3;
}

int cem_b_cell(int ix, int iz)
{
    return (ix + 16) + 32 * (iz + 1) + 1;
}

int cem_b_taken(int ix, int iz)
{
    int c;
    int k;
    int w;
    c = cem_b_cell(ix, iz);
    k = 0;
    while (k < 9)
    {
        w = cem_wcells;
        if (k >= 6)
        {
            w = cem_wcells3;
        }
        else if (k >= 3)
        {
            w = cem_wcells2;
        }
        if ((w / cem_pow512(k % 3)) % 128 == c)
        {
            return 1;
        }
        k += 1;
    }
    return 0;
}

// v3.3.2: 10 bits a section (was 9): its cell (7 bits) + 128 x (its direction - 1) + 512 x 1 when drawn shifted back
// toward its corner (cem_wturn when placed): what its footprint needs (cem_b_inside)
int cem_pow512(int k)
{
    if (k == 0)
    {
        return 1;
    }
    if (k == 1)
    {
        return 1024;
    }
    return 1048576;
}

void cem_b_take(int ix, int iz)
{
    int k;
    int c;
    k = cem_wseg - 1;                   // the section's index (0 - 8)
    c = cem_b_cell(ix, iz) + 128 * (cem_wdir - 1) + 512 * cem_wturn;
    if (k < 3)
    {
        cem_wcells += c * cem_pow512(k);
    }
    else if (k < 6)
    {
        cem_wcells2 += c * cem_pow512(k - 3);
    }
    else if (k < 9)
    {
        cem_wcells3 += c * cem_pow512(k - 6);
    }
}


// v3.1.1 (the user: "Beta's wall into the Z axis and sometimes X look like they do not connect"): a section in a run
// in / out of the screen is drawn turned along it (cemwall's variant 1), so a run in Z meets as a run along the stage
// does (26.9 long, 24.06 apart: 2.85 of overlap). At a corner the turned section (15.1 deep: SM_ef_Ch101_wall_00's
// 184.5 cm) left 3.08 open between its end and the other run's side (the grid is 24.06 a cell, a section reaches
// 26.91 / 2 along its run and 15.05 / 2 across it). MHUR's generator moves the corner (RIGHT / LEFT offset the point by
// half the block's thickness and half a step: mhur_exe_values.md 5); here every run after the first is drawn
// cem_b_corner() back toward the corner it began at (the whole run, so its own sections keep their overlap): each
// corner then overlaps by 1.4. Only the drawing (and so its collision, where it crosses the stage plane) moves: the
// cells, the floor tests and the steering stay on the grid. MHUR's joining section (two points over 230 cm apart) is
// not used: the corners close without it and the article cap (16 cemwall, in the executable) has no room for one
// v3.3.2: with v3.3's x 0.6 sections (16.15 long on a 14.44 grid, still 15.05 deep) a corner is closed without the
// shift (the turned run's end reaches 1.16 into the corner section's side) and v3.3's 2.7 pushed every run after a
// corner 3.8 into it: the shift is now what makes a corner overlap as much as a run's join (1.71), 0.55, and none
// when the corner already overlaps that much (v3.1.1's full-size sections: 4.5 then)
float cem_b_corner()
{
    float c0;
    c0 = 0.5f * cem_b_depth_w() + 0.5f * cem_b_len() - cem_b_w();
    if (c0 >= cem_b_join())
    {
        return 0;
    }
    return cem_b_join() - c0;
}

// v3.3.2 (the user: "Side special's walls can spawn inside of each other now"): a section's footprint on the stage
// (X, Z), as cemwall draws it: cem_b_len() along its run, cem_b_depth_w() across it, its centre on its cell, shifted
// cem_b_corner() back along its own way in a run after a corner. A new section may overlap another by at most a join
// (cem_b_join(): its predecessor along the run, a corner's, two rows side by side touch by less): one overlapping any
// placed section by more than that on both axes would be inside it, and its cell counts as taken (the next choice:
// the same way, into the screen, or it waits)
float cem_b_len() { return cem_b_cm(330.0f) * cem_b_size() * cem_b_seg(); }  // 16.15 (SM_ef_Ch101_wall_00 330 cm)
float cem_b_depth_w() { return cem_b_cm(184.5f) * cem_b_size(); }            // 15.05 (its 184.5 cm: not x 0.6)
float cem_b_join() { return cem_b_len() - cem_b_w(); }                        // 1.71: two sections of a run
float cem_b_fx(int dir, int ix, int sh)         // a section's footprint centre (X)
{
    return cem_wx0 + (float)ix * cem_b_w() - cem_b_dx(dir) * cem_b_corner() * (float)sh;
}
float cem_b_fz(int dir, int iz, int sh)         // ... (Z)
{
    return (float)iz * cem_b_w() - (float)cem_b_dz(dir) * cem_b_corner() * (float)sh;
}
float cem_b_hx(int dir)                         // its half extent along X
{
    if (dir == 3 || dir == 4)
    {
        return 0.5f * cem_b_depth_w();
    }
    return 0.5f * cem_b_len();
}
float cem_b_hz(int dir)
{
    if (dir == 3 || dir == 4)
    {
        return 0.5f * cem_b_len();
    }
    return 0.5f * cem_b_depth_w();
}
int cem_b_inside(int dir, int ix, int iz, int sh)
{
    int k;
    int w;
    int c;
    int odir;
    int osh;
    int oix;
    int oiz;
    float ox;
    float oz;
    float lim;
    lim = cem_b_join() + 0.1f;
    k = 0;
    while (k < cem_wseg && k < 9)
    {
        w = cem_wcells;
        if (k >= 6)
        {
            w = cem_wcells3;
        }
        else if (k >= 3)
        {
            w = cem_wcells2;
        }
        c = (w / cem_pow512(k % 3)) % 1024;
        oix = (c % 128 - 1) % 32 - 16;
        oiz = (c % 128 - 1) / 32 - 1;
        odir = (c / 128) % 4 + 1;
        osh = c / 512;
        ox = cem_b_hx(dir) + cem_b_hx(odir) - cem_abs(cem_b_fx(dir, ix, sh) - cem_b_fx(odir, oix, osh));
        oz = cem_b_hz(dir) + cem_b_hz(odir) - cem_abs(cem_b_fz(dir, iz, sh) - cem_b_fz(odir, oiz, osh));
        if (ox > lim && oz > lim)
        {
            return 1;
        }
        k += 1;
    }
    return 0;
}

// a section at cell (ix, iz)
void cem_b_section(int dir, int ix, int iz)
{
    float sh;
    cem_wseg += 1;
    cem_wdir = dir;
    cem_wix = ix;
    cem_wiz = iz;
    cem_wx = cem_wx0 + (float)ix * cem_b_w();
    cem_wz = (float)iz * cem_b_w();
    if (cem_wseg > 1)
    {
        cem_wy = cem_wfy;               // v2.5: on the ground its floor test found (MHUR's ground search)
    }
    cem_b_take(ix, iz);
    sh = 0;
    if (cem_wturn)
    {
        sh = cem_b_corner();            // v3.1.1: a run after a corner (the first run, along the stage, has none)
    }
    cem_spawn(7, 5 + 256 * (cem_seq_w % 64), cem_wx - cem_b_dx(dir) * sh, cem_wy,
              (float)(dir + 8 * cem_wseg + 512 * (int)(2.0f * (cem_wz - (float)cem_b_dz(dir) * sh) + 200.5f) +
                      524288 * cem_left()));     // v3.3: his facing (the section's launch way)
}

// the wall begins at the slam: its first section in front of him
void cem_b_begin()
{
    float lr;
    lr = PostureModuleF(0);
    cem_use(1);
    cem_sound(cem_se_wall());
    cem_seq_w += 1;
    cem_wseg = 0;
    cem_wturn = 0;
    cem_wcells = 0;
    cem_wcells2 = 0;
    cem_wcells3 = 0;
    cem_wy = WorkModuleF(0, 0x0f000001);
    cem_wx0 = WorkModuleF(0, 0x0f000000) + lr * (cem_b_reach() + 0.5f * cem_b_w());
    cem_wfirst = cem_b_xdir(lr);
    cem_b_section(cem_wfirst, 0, 0);
}

int cem_b_xdir(float d)                 // the X direction toward d (1 right, 2 left)
{
    if (d > 0)
    {
        return 1;
    }
    return 2;
}

// the stick's direction (0: neutral)
int cem_b_wanted()
{
    float x;
    float y;
    x = WorkModuleF(0, 0x0f000260);
    y = cem_stick_y();
    if (cem_abs(x) >= cem_abs(y))
    {
        if (x > 0.5f)
        {
            return 1;
        }
        if (x < -0.5f)
        {
            return 2;
        }
        return 0;
    }
    if (y > 0.5f)
    {
        return 3;
    }
    if (y < -0.5f)
    {
        return 4;
    }
    return 0;
}

// is there floor under X (a line test down from his base Y). v3.3.5 (the user: "make cement formable over platforms"):
// the probe from 24.46 over his base took solid lines only (its comment said platforms counted), so a wall on a
// drop-through platform had no floor; now a second probe, drop-through lines in, from just over his base down (never a
// platform over his feet: the high start is for steps of solid ground), and the higher floor of the two
int cem_b_floor(float x)
{
    int f;
    f = 0;
    WorkModule(0, x, 0x0f0003d0);
    WorkModule(0, cem_wy + cem_b_cm(300.0f), 0x0f0003d1);  // MHUR's 生成検知+Z 300 cm (24.46) / -Z (cem_b_down)
    WorkModule(0, x, 0x0f0003d2);
    WorkModule(0, cem_wy - cem_b_down(), 0x0f0003d3);
    WorkModule(0, 3.0f, 0x0f0003d4);    // world space, solid lines (v3.4.2: was 1, every line: platforms over him too)
    if (WorkModuleF(0, 0x0f0003d4) > 0.5f && WorkModuleF(0, 0x0f0003d8) == 1.0f)
    {
        cem_wfy = WorkModuleF(0, 0x0f0003d7);
        f = 1;                          // (else no ground, a ledge, or a wall / ceiling met first)
    }
    WorkModule(0, x, 0x0f0003d0);
    WorkModule(0, cem_wy + 0.5f, 0x0f0003d1);
    WorkModule(0, x, 0x0f0003d2);
    WorkModule(0, cem_wy - cem_b_down(), 0x0f0003d3);
    WorkModule(0, 1.0f, 0x0f0003d4);    // world space, drop-through platforms counted (v3.4.2: was 3, solid only)
    if (WorkModuleF(0, 0x0f0003d4) > 0.5f && WorkModuleF(0, 0x0f0003d8) == 1.0f)
    {
        if (f == 0 || WorkModuleF(0, 0x0f0003d7) > cem_wfy)
        {
            cem_wfy = WorkModuleF(0, 0x0f0003d7);
            f = 1;
        }
    }
    return f;
}

// can the next section go `dir` from the last one: 1 yes (cem_nix / cem_niz set)
int cem_nix;
int cem_niz;
int cem_b_can(int dir)
{
    int ix;
    int iz;
    int sh;
    float x;
    if (dir == 0 || cem_b_opposite(dir, cem_wdir))
    {
        return 0;
    }
    if ((dir == 1 || dir == 2) && dir != cem_wfirst && cem_wturn == 0)
    {
        return 0;                       // back behind its start on the stage line: only after a Z turn
    }
    ix = cem_wix + (int)cem_b_dx(dir);
    iz = cem_wiz + cem_b_dz(dir);
    if (iz < -1 || iz > 1 || cem_b_taken(ix, iz))
    {
        return 0;
    }
    sh = cem_wturn;
    if (dir == 3 || dir == 4)
    {
        sh = 1;                         // a turn into Z: drawn shifted as a run after a corner
    }
    if (cem_b_inside(dir, ix, iz, sh))
    {
        return 0;                       // v3.3.2: it would be drawn inside a section already there
    }
    x = cem_wx0 + (float)ix * cem_b_w();
    if (iz == 0 && cem_abs(x - WorkModuleF(0, 0x0f000000)) < 0.5f * cem_b_w() + cem_b_body())
    {
        return 0;                       // through him: no (around him instead: cem_b_grow)
    }
    if (cem_b_floor(x) == 0)
    {
        return 0;                       // a ledge
    }
    cem_nix = ix;
    cem_niz = iz;
    return 1;
}

// one step: the next section the way the stick says (else on the same way; else around him into the screen)
void cem_b_grow()
{
    int want;
    cem_wgrow = 0;
    if (cem_wdir == 0 || cem_wseg >= cem_b_count())
    {
        return;
    }
    want = cem_b_wanted();
    if (want != 0 && cem_b_can(want))
    {
        if (want == 3 || want == 4)
        {
            cem_wturn = 1;
        }
        cem_b_section(want, cem_nix, cem_niz);
    }
    else if (cem_b_can(cem_wdir))
    {
        cem_b_section(cem_wdir, cem_nix, cem_niz);
    }
    else if (cem_wiz == 0 && cem_b_can(3))
    {
        cem_wturn = 1;                  // blocked on the stage line (him, a ledge): into the screen
        cem_b_section(3, cem_nix, cem_niz);
    }
    else
    {
        return;                         // nowhere to go this step (the depth, a ledge, him): it waits
    }
    cem_wgrow = 1;
}

void cem_b_motion(int slot)
{
    MotionModule(0x1, slot, 0, 1.0f);
}

int cem_b_loop()
{
    if (cem_situation_changed())
    {
        cem_situation();
        if (global18 == 0 && cem_ph == 11)
        {
            cem_ph = 12;                // landed from the dive: the landing slam
            cem_t = 0;
            cem_sound(cem_se_slam());
            cem_b_motion(0x21f);
            return 0;
        }
        if (global18 == 0x2 && cem_ph <= 2 && cem_ph != 12)
        {
            cem_wdir = 0;               // pushed off the ground: the wall stops, he falls
            cem_finish();
            return 0;
        }
    }
    cem_t += 1;
    if (cem_ph == 0)                    // the slam
    {
        if (cem_t == cem_b_slam())
        {
            cem_b_begin();
        }
        if (cem_t > cem_b_slam() && (cem_t - cem_b_slam()) % cem_b_step() == 0)
        {
            cem_b_grow();
        }
        if (cem_t >= cem_b_start_len())
        {
            cem_ph = 1;
            cem_t = 0;
            cem_b_motion(0x21a);
        }
        return 0;
    }
    if (cem_ph == 12)                   // the landing slam
    {
        if (cem_t == cem_b_land_slam())
        {
            cem_b_begin();
        }
        if (cem_t > cem_b_land_slam() && (cem_t - cem_b_land_slam()) % cem_b_step() == 0)
        {
            cem_b_grow();
        }
        if (cem_t >= cem_b_land_len())
        {
            cem_ph = 1;
            cem_t = 0;
            cem_b_motion(0x21a);
        }
        return 0;
    }
    if (cem_ph == 1)                    // the hold: a section every cem_b_step frames while held, cem_b_hold_max at most
    {
        if (cem_t % cem_b_step() == 0 && ControlModule(0x2712, 0x1))
        {
            cem_b_grow();
        }
        if (cem_t % cem_b_hold_len() == 0)
        {
            cem_b_motion(0x21a);        // the loop restarted
        }
        if (cem_wdir == 0 || cem_t >= cem_b_hold_max() || cem_wseg >= cem_b_count() ||
            ControlModule(0x2712, 0x1) == 0)
        {
            cem_wdir = 0;
            cem_wgrow = 0;
            cem_ph = 2;
            cem_t = 0;
            cem_b_motion(0x21b);
        }
        return 0;
    }
    if (cem_ph == 2)                    // the rise
    {
        if (cem_t >= cem_b_end_len())
        {
            cem_finish();
        }
        return 0;
    }
    if (cem_ph == 10)                   // the flip into the dive
    {
        cem_drop_launch();              // v3.4.3
        KineticModule(0x11, 0x1, 0.4f);
        if (cem_t >= cem_b_flip_len())
        {
            cem_ph = 11;
            cem_t = 0;
            cem_b_motion(0x21e);
            cem_sound(cem_se_dive());
        }
        return 0;
    }
    if (cem_ph == 11)                   // the dive, until he lands
    {
        cem_drop_launch();              // v3.4.3
        KineticModule(0x11, 0x1, -cem_b_dive_v());
        if (cem_t % cem_b_dive_len() == 0)
        {
            cem_b_motion(0x21e);
        }
        if (cem_t >= cem_b_dive_max())
        {
            cem_ph = 13;
            cem_t = 0;
            cem_b_motion(0x220);
        }
        return 0;
    }
    if (cem_t >= cem_b_air_end_len())   // 13: the air ending
    {
        cem_finish();
    }
    return 0;
}

void cem_b_main()
{
    cem_t = 0;
    cem_wdir = 0;
    cem_wgrow = 0;
    cem_situation();
    if (global18 == 0x2)
    {
        cem_ph = 10;
        cem_b_motion(0x21d);
        cem_sound(cem_vc_b_air());
    }
    else
    {
        cem_ph = 0;
        cem_b_motion(0x219);
        cem_sound(cem_vc_b());
    }
    func_78(cem_b_loop);
}

// a special's end (status key 2): nothing left growing
void cem_end()
{
    cem_wdir = 0;
    cem_wgrow = 0;
}

void cem_nop()
{
}

// ---------------------------------------------------------------- the air tech (MHUR's co055_PassiveAir; the user)
// Jump pressed while tumbling (DamageFall 0x4C: hitstun over; SELF_HITSTUN 0x0F000040 <= 0) does the tech instead of a
// double jump (his jumps untouched): status 0x157 (F.L.U.D.D.'s charge status, free since v2), motion 0x22A
// (FitMarioBodyMainF05PassiveAir, tools/cementoss_cave.py MOTIONS). Intangible its first cem_tech_xlu() frames, only in
// the tech (leaving it ends it: cem_tech_end), his speed x
// cem_tech_slow() at once (gravity as normal), then along the stick held at its start (8 ways, neutral none): a shift of
// cem_tech_shift_v() x cem_tech_shift_frames() and a small push (cem_tech_keep()) kept; actions from cem_tech_act() (or
// its end), once per airborne stint (v3.4.3, the user: "once per airtime, reset on landing or grabbing ledge": back
// only on the ground or at a ledge, no longer when he is hit; cem_tech_reset).
int cem_tech_used;
int cem_tech_xlu() { return 10; }        // intangible the flip's first 10 frames, only in the tech (cem_tech_end clears it)
// v2.4: MHUR's numbers where they fit the user's rules (MHUR's executable, BP_ActionDamageAirRecover: BP_SetSpeedEasy
// 800 -> 200 cm/s, BP_ActionDelay(0.4) then BP_EndDamage): actionable at 0.4 s, the push 800 cm/s (1.74 units a frame)
// easing to 200 (0.435) kept. The user's own (kept): Jump in tumble only, along the stick (not MHUR's facing), the
// speed cut x0.3, intangible only in the flip; MHUR's +200 cm/s vertical pop is left out (the user's neutral: no move)
int cem_tech_act() { return 24; }       // MHUR 0.4 s
int cem_tech_len() { return 25; }       // co055 0-13 at 60 fps
float cem_tech_slow() { return 0.3f; }
int cem_tech_shift_frames() { return 8; }     // the user: a small move along the held direction ...
float cem_tech_shift_v() { return 1.305f; }   // ... at MHUR's 800 cm/s (1.74 = 1.305 + 0.435) its first 8 frames ...
float cem_tech_keep() { return 0.435f; }      // ... then MHUR's 200 cm/s that way, kept (gravity / friction as normal)
float cem_tdx;
float cem_tdy;

// v3.4.3 (the user: "make Cementoss' tech once per airtime, reset on landing or grabbing ledge"): back only while he is
// on the ground (situation 0: any ground status, a landing, a ground tech, a hit taken standing, a meteor that puts him
// on the floor) or at a ledge (situation 1, or a ledge status 0x72 CliffCatchMove - 0x7A CliffJumpQuick2: the same
// range as the cave's CLIFF_KINDS, tools/acmd_ext_cave.py). v2 - v3.4.2 also gave it back at every hit (Damage 0x45 -
// DamageFlyReflect 0x4B): a hit in the air no longer does (a bounce off the ground that never makes him grounded
// neither: the airtime goes on)
int cem_tech_back()
{
    return StatusModule(0x1) != 0x2 || global4 >= 0x72 && global4 <= 0x7a;
}

void cem_tech_reset()
{
    if (cem_tech_back())
    {
        cem_tech_used = 0;
    }
}

int cem_tech_try()
{
    if (global18 != 0x2 || cem_tech_used != 0 || WorkModuleF(0, 0x0f000040) > 0)
    {
        return 0;
    }
    if (global24 & 0x200000 || global24 & 0x100000 && ControlModule(0x271c))
    {
        cem_tech_used = 1;
        func_16(0x157, 0x1);
        return 0x1;
    }
    return 0;
}

int cem_tech_loop()
{
    cem_t += 1;
    cem_drop_launch();                  // v2.5: no knockback comes back while it shifts (v3.4.3: its whole length, not
                                        // only the shift's 8 frames: the push kept with no launch added)
    if (cem_t == cem_tech_shift_frames() + 1 && (cem_tdx != 0 || cem_tdy != 0))
    {
        // the shift over: the small push stays (cem_tech_keep())
        cem_set_speed(WorkModuleF(0, 0x0f000332) - cem_tech_shift_v() * cem_tdx,
                      WorkModuleF(0, 0x0f000333) - cem_tech_shift_v() * cem_tdy);
    }
    if (global18 == 0)
    {
        func_16(0x17, 0);               // landed: a light landing
        return 0x1;
    }
    if (cem_t >= cem_tech_act() && func_56())
    {
        return 0x1;
    }
    if (cem_t >= cem_tech_len())
    {
        func_16(0xe, 0);
        return 0x1;
    }
    return 0;
}

// ---- v2.1: the crawl (the user: MHUR's crouching walk). fighter_param 0x11B squat_walk_enable = 1 turns on the game's
// own SquatF / SquatB (statuses 0x13 / 0x14: SquatWait func_601 -> func_619 / func_621 on the crawl inputs; func_626 /
// func_627 / func_632: the speed toward the stick's rate x the max, the motion's rate from it, MOTION_LOOP moving him
// by the animation's TransN). The max speeds are instance floats 0x16 (forward) / 0x17 (back), which a crawler's own
// native set-up fills from its vl (Greninja's 0.7 / 0.5) and nothing fills for Mario's kind: set here, before the
// statuses read them. MHUR's crouching move rate: 0.6 x his walk speed (fighter_param 0x3 walk_speed_max, 1.1: 0.66)
float cem_crawl_rate() { return 0.6f; }

void cem_crawl_speeds()
{
    WorkModule(0, WorkModuleF(0, 0x3000003) * cem_crawl_rate(), 0x16);
    WorkModule(0, WorkModuleF(0, 0x3000003) * cem_crawl_rate(), 0x17);
}

int cem_crawl_pre_f()
{
    cem_crawl_speeds();
    return func_595();
}

int cem_crawl_pre_b()
{
    cem_crawl_speeds();
    return func_596();
}

void cem_crawl_init()
{
    cem_crawl_speeds();
    func_626();
}

// leaving the tech: no intangibility carried into what he does next (the user)
void cem_tech_end()
{
    HitModule(0x2, 0);
    HitModule(0x2710, 0);
}

// the tech's direction: the stick on the frame it starts (screen; neutral: none), a unit vector
void cem_tech_dir()
{
    float x;
    float y;
    float n;
    x = WorkModuleF(0, 0x0f000260);
    y = cem_stick_y();
    n = x * x + y * y;
    cem_tdx = 0;
    cem_tdy = 0;
    if (n < 0.0625f)
    {
        return;
    }
    n = cem_sqrt(n);
    cem_tdx = x / n;
    cem_tdy = y / n;
}

void cem_tech_main()
{
    float vx;
    float vy;
    vx = WorkModuleF(0, 0x0f000332) * cem_tech_slow();    // his speed (SPEED_X / SPEED_Y: every energy), cut
    vy = WorkModuleF(0, 0x0f000333) * cem_tech_slow();
    cem_t = 0;
    cem_tech_dir();
    KineticModule(0, 0);
    GroundModule(0x2710, 0x5);
    // the held direction: a shift (cem_tech_shift_v() a frame for cem_tech_shift_frames()) plus the small push kept
    // v2.5 (the user's bug 38: the knockback kept going in game): a launch's speed is kinetic energy 4's (the hit's
    // handler gives it there: 0x02C5474C, type 1, and turns it on), which op 0x11 can't reach and op 0xC (v2.2 - v2.4)
    // only switches off until the game turns it on again; its own clear-speed (op 0x7, its vt +0x24) is what Smash's
    // own tech does (Mario's func_801 path: KineticModule(0x7, 0x4)): cleared here (and 5's), the user's x0.3 of his
    // speed kept on energy 3 / gravity, the push added there (tools/cementoss_tech_kinetic_test.py runs these ops
    // through the game's handlers)
    KineticModule(0x7, 0x4);
    KineticModule(0x7, 0x5);
    cem_set_speed(vx + (cem_tech_shift_v() + cem_tech_keep()) * cem_tdx,
                  vy + (cem_tech_shift_v() + cem_tech_keep()) * cem_tdy);
    HitModule(0x2, cem_tech_xlu());
    MotionModule(0x1, 0x22a, 0, 1.0f);
    func_78(cem_tech_loop);
}

// ===================================================================
// ---- v3.0 (the user): nine normals from other fighters (fighters/cementoss/README.md "v3.0"; their motions and scripts
// tools/cementoss_borrow.py). Two need MSC:
// - the pummel alternates Peach's jab 1 and jab 2: CatchAttack (0x3B) plays motion 0x76 (CatchAttack: jab 1) or 0x5B
//   (Mario's angled-down forward tilt slot, which nothing of his plays: he has no forward tilt) in turn, from jab 1 at
//   every new grab (CatchPull 0x36); each ends with its motion (38 frames, Peach's jab animation), back to CatchWait
// - the down air (Sonic's up air turned head up) bounces him on its sweetspot only (v3.4.4: on any hit of a fighter's
//   hurtbox, the link hits too, except the chop's sourspot alone: cem_dair_frame). The chop (Smash frame 14, after its
//   Hit_Reset) has the legs as the sweetspot (6 %, hitlag x1.3) and the feet the sourspot (4 %, x0.8); Smash 4's
//   hitlag floor((damage x 0.3846 + 5) x multiplier) gives him 9 frames of hitstop on the sweetspot and 5 on the
//   sourspot, so his own hitstop tells them apart (Smash 4 has no per-hitbox "did it hit"): once the chop has hit a
//   fighter (AttackModule 0x2727 kinds 2: a hurtbox, not a shield) the AttackAir loop (it runs in hitstop: Greninja's
//   counts in it too) counts his hitstop frames, and when it ends, 7 or more = the sweetspot: Greninja's bounce
//   (ControlModule 0x271F, JumpAerial with his back aerial jump's motion, aerials / specials / footstool off in it),
//   his double jump not used up. A shield hit doesn't bounce. (v3.4.5: nothing is turned off in it but the down air:
//   cem_bounce_dair; the bounce is the sweetspot's / link hits' and never the sourspot's alone: cem11's CEM_HITID read
//   per Part until cem18, so every chop hit read as id 0)
int cem_v30;            // v3.0 (the 128-global limit): 1 the next pummel is jab 2's, 2 a bounce owed to the JumpAerial it
                        // goes into, 4 in the bounce's JumpAerial, 8 x n: the down air's bounce state (v3.3.1 - v3.4.4:
                        // 0 idle, 2 a link hit landed, 40 a bounce owed at the hitstop's end, 1 the sourspot alone,
                        // 63 done); v3.1: 512 x the up special's cooldown frames left
int cem_v30_get(int b)
{
    return (cem_v30 / b) % 2;
}

void cem_v30_set(int b, int v)
{
    cem_v30 = cem_v30 - cem_v30_get(b) * b + v * b;
}

int cem_v30_n()
{
    return (cem_v30 / 8) % 64;
}

void cem_v30_setn(int n)
{
    cem_v30 = cem_v30 % 8 + 8 * n + 512 * (cem_v30 / 512);
}

float cem_dair_chop() { return 14.0f; }     // the chop's first frame (Sonic's second hit; its Hit_Reset)
int cem_dair_sweet() { return 40; }         // v3.3.1: the count's mark for a sweetspot hit (v3.3: 11 hitstop frames)
int cem_dair_sweet_ids() { return 16; }     // v3.3.1: the sweetspot's hitbox ids 0 - 3 (the legs): CEM_HITID mod 16

int cem_pummel_motion()
{
    int m;
    m = 0x76;
    if (cem_v30_get(1))
    {
        m = 0x5b;
    }
    cem_v30_set(1, 1 - cem_v30_get(1));
    return m;
}

// the AttackAir loop (func_319), every frame, hitstop too: 1 when it bounced him
// v3.4.4 (the user: "Cementoss' down air bounce seems to only happen when he only hits the sweetspot of down air rather
// than only not happening if he hits the sourspot"): v3.4.2 threw the link hits' hit away (it cleared the "hit since"
// bits up to the chop so that the chop's hit is its own), so a down air whose link hits connected and whose chop
// missed never bounced. Now any hit on a fighter's hurtbox bounces him, once, except a chop hit that is the sourspot
// alone. The state (cem_v30_n): 0 nothing yet, cem_dair_linked() a link hit has landed (frames 10 - 12, read before the
// bits are cleared each frame up to the chop), cem_dair_sweet() a bounce owed when his hitstop ends, 1 the sourspot
// alone (no bounce), 63 done. When it fires:
// - the chop hits (frames 14 - 15): when its hitstop ends, as v3.0 - v3.4.3 (the chop decides: its sweetspot, or no id
//   read, bounces; the sourspot alone doesn't, even after a link hit: the rule as the user wrote it);
// - the link hits connected, the chop missed: at cem_dair_late(), the first frame after the chop's window (its
//   Remove_All_Hitboxes at 16) with its hit read, so the chop always has its chance first.
// A shield hit sets no hurtbox bit: never a bounce
int cem_dair_linked() { return 2; }
float cem_dair_late() { return 17.0f; }    // v3.4.4: the chop's window over (frames 14 - 15) and its last hit read

int cem_dair_frame()
{
    int n;
    int ids;
    if (MotionModule(0x7) != 0x6c)
    {
        return 0;
    }
    n = cem_v30_n();
    if (n == 63)
    {
        return 0;
    }
    if (n == 0 || n == cem_dair_linked())
    {
        // v3.4.2 (the user: "Down air still doesn't cause a bounce when hitting the opponent with the sweetspot"): the
        // cause. 0x2727 reads the attack's "hit since" kinds (AttackModule +0xC8: docs/native-notes.md), which only
        // AttackModule 0x2724 clears; ACMD's Hit_Reset at the chop doesn't. The link hits (frames 10 - 12) hit the
        // opponent first in every normal down air, so at the chop's first frame it was already set: the check ran on
        // the link hits (no sweetspot id in CEM_HITID after the Hit_Reset, or v3.3's link hitstop), marked the down air
        // done (63) and the chop's own hit was never looked at. Now the flag is cleared every frame up to the chop
        // (frames 0 - 13: no hitbox is out on 13), so it is the chop's alone. v3.4.4: read first (a link hit on a
        // hurtbox: remembered), then cleared
        if (MotionModuleF(0x1) < cem_dair_chop() - 0.5f)
        {
            if (AttackModule(0x2727, 0x2))
            {
                cem_v30_setn(cem_dair_linked());
            }
            AttackModule(0x2724);
            return 0;
        }
        if (AttackModule(0x2727, 0x2))
        {
            // v3.3.1: which hitbox hit, from the game's hit logs (cem11's CEM_HITID: the sum of 2^id of the ids that
            // hit a hurtbox). v3.4.2: the sourspot alone (ids 4 / 5 only: a multiple of 16, not 0) is the one hit that
            // doesn't bounce; a sweetspot id, or no id read at all (0), bounces
            n = cem_dair_sweet();
            ids = (int)(WorkModuleF(0, 0x0f0003e7) + 0.5f);
            if (ids != 0 && ids % cem_dair_sweet_ids() == 0)
            {
                n = 1;
            }
        }
        else if (n == cem_dair_linked() && MotionModuleF(0x1) >= cem_dair_late() - 0.5f)
        {
            n = cem_dair_sweet();           // v3.4.4: the link hits landed, the chop missed: the bounce now
        }
        else
        {
            return 0;
        }
    }
    if (StopModule(0x1))
    {
        cem_v30_setn(n);
        return 0;
    }
    cem_v30_setn(63);                       // the hitstop is over: once a down air
    if (n == cem_dair_sweet())
    {
        cem_v30_set(2, 1);
        ControlModule(0x271f);
        func_16(0xc, 0);
        return 1;
    }
    return 0;
}

// the per-frame hook (func_82)
void cem_v30_frame()
{
    if (global4 == 0x36)
    {
        cem_v30_set(1, 0);                  // a new grab: its first pummel is jab 1's
    }
    if (global4 != 0x34)
    {
        cem_v30_setn(0);                    // the next down air counts afresh
    }
    if (cem_v30_get(4) && global4 != 0xc)
    {
        cem_v30_set(4, 0);                  // out of the bounce (v3.4.5: no terms were turned off: none to restore)
    }
}

// ===================================================================
// ---- v3.1 (the user): up special = cement stairs (fighters/cementoss/design.md; README "v3.1"). Status 0x154.
// - Start: MHUR's special action (sp000_SpecialAction0, its montage x2 speed: motion 0x221 ground / 0x225 air, 49
//   frames) from frame 0, the stairs made at once (its projectile notify is at 0): a cemslab article with code 6 (the
//   stairs' own mode in cemslab.c), its base under his feet, rising cem_u_angle() degrees his way.
// - Held through the start (to MHUR's AN_ReturnToNormal, frame cem_u_start()): the ride. His walk (WalkFast, rate 1)
//   while the stairs' belt carries him (and everyone else standing on them: the executable's ramp belt, cem9) at
//   cem_stairs_push() a frame along them; off the stairs (still at their foot) his own ground speed takes him on. Stick
//   up / down: up / down the stairs (he turns to face the way; the belt reverses). The stairs build while held, at the
//   belt's speed, cem_u_build_max() frames at most.
// - Released in the start: cem_u_more() more frames of building (a few steps), then it ends at the start's cancel.
// - The end: on the ground cem_u_lag() frames, then Wait; in the air Fall (not special fall: the user's "act out of it
//   quickly"). The stairs stop (no belt), stay cem_stairs_stay() frames, then crumble (cemslab.c).
// - Cooldown cem_u_cool() frames (14 s) from the move's end (status end); up special does nothing while it runs. On his
//   HUD's 4th entry (CEM_HUD_U, 0x0F0003E5: 64 x the part left).
// State: cem_ph (0 start, 1 ride, 2 end), cem_t (frames in the move), cem_u (packed below), cem_v30 / 512 (cooldown).
// The stairs article reads his VAR_27 every frame: 100 + 1 (building) + 2 x direction (1 up, 2 down); 100 alone =
// stopped (values under 100 are a spawn's parameter: ignored)
int cem_u;              // v3.1: frames of building + 256 x (1 released) + 512 x direction (1 up, 2 down) + 2048 x
                        // (1 the stairs rise to the left)
                        // + 4096 x (1 turned in the start, v3.3) + 8192 x (1 the stairs he rides descend, v3.3.1)
                        // + 16384 x (his stairs' generation 0 - 7: down in the ride makes new ones, v3.3.1)
                        // + 131072 x (frames the new stairs' code has waited, 0 - 7)
                        // + 1048576 x (1: v3.3.3, new stairs asked for: the old ones told to stop this frame, the
                        // new ones spawned the next)
                        // + 2097152 x (1: v3.4.4, the last new stairs weren't made: not asked again until the stick
                        // changes way) + 4194304 x (v3.4.4: frames his feet have stood still in the walk, 0 - 15; his
                        // last feet height in cem_aim, the aim's float, unused in this move)
int cem_u_start() { return 24; }        // AN_ReturnToNormal 0.778 s clip -> real 0.406 s (x2 from 0.033 s) -> 24
// v3.3.3 (the user: "make the stairs spawn slightly slower and make up special slower so that there's more time to
// pick the initial direction"; then: "I mean the frame that the stairs begin spawning initially, not the travel or
// spawn rate"): the stance. The first step spawns on frame cem_u_spawn_at() (was 0), the start's motion played slower to
// fit (its 24 frames to AN_ReturnToNormal over 24 + 14), the ride from cem_u_ride_at(). The build and ride speeds are
// v3.3.2's. Before the first step the stick picks: back turns him (and the stairs he will make), up / down rising /
// descending; from the first step on the way is locked (cem_u_ride_stick)
int cem_u_spawn_at() { return 14; }
int cem_u_ride_at() { return cem_u_start() + cem_u_spawn_at(); }
float cem_u_start_rate() { return (float)cem_u_start() / (float)cem_u_ride_at(); }
int cem_u_len() { return 49; }          // the montage's whole: 0.817 s real
int cem_u_build_max() { return 120; }   // 2 s (the user's default)
int cem_u_more() { return 15; }         // released in the start: three steps' building
int cem_u_lag() { return 5; }           // the ground end lag (the user's default)
int cem_u_cool() { return 840; }        // 14 s
float cem_u_angle() { return 40.0f; }
float cem_stairs_push() { return 1.1f; }  // the belt (and his ride, and the building): his walk speed a frame, along
                                          // the stairs (cemslab.c cs_belt() is the same number)
float cem_u_air_drop() { return 0.5f; }   // in the air the stairs pass this far under his feet

int cem_u_get(int unit, int mod)
{
    return (cem_u / unit) % mod;
}

void cem_u_set(int unit, int mod, int v)
{
    cem_u = cem_u - cem_u_get(unit, mod) * unit + v * unit;
}

int cem_u_cooldown()
{
    return cem_v30 / 512;
}

void cem_u_set_cooldown(int n)
{
    cem_v30 = cem_v30 % 512 + 512 * n;
}

int cem_can_u()
{
    return cem_u_cooldown() <= 0;
}

// the per-frame hook: the cooldown counts down outside the move; the HUD word
void cem_u_frame()
{
    int c;
    c = cem_u_cooldown();
    if (c > 0 && global4 != 0x154)
    {
        c -= 1;
        cem_u_set_cooldown(c);
    }
    if (global4 == 0xb1 || global4 == 0xb2)
    {
        cem_u_set_cooldown(0);          // a KO / respawn: ready again
        c = 0;
    }
    WorkModule(0, (float)(64 * ((c * 100 + cem_u_cool() - 1) / cem_u_cool())), 0x0f0003e5);
}

float cem_u_cos() { return 0.76604444f; }
float cem_u_sin() { return 0.64278761f; }

// the stairs' state for the article (VAR_27)
void cem_u_tell(int building, int dir)
{
    if (cem_pend != 0 || cem_var(24) > 0.5f)
    {
        return;                         // the stairs' code not taken yet: VAR_27 is still its spawn parameter
    }
    cem_set_var(27, (float)(100 + building + 2 * dir + 16 * cem_u_get(4096, 2) + 32 * cem_u_get(16384, 8)));
}

// v3.3.1 (the user: "doesn't create stairs diagonally down while ... walking down the stairs"): stick down in the ride on
// rising stairs: NEW descending stairs from his feet, his way, built ahead of him as he rides them down (a cemslab code
// 6 + 256 x generation, parameter 1 / 2 + 4 descending + 8 made on stairs: its free length probed from under his feet,
// below the stairs he stands on); the old ones read the new generation in VAR_27 and stop (stand, then crumble). The
// executable (cem11) puts him from the old stairs onto the newer ones. Not made (the article cap: 3 slabs and these
// stairs alive) within cem_u_new_wait() frames: the code withdrawn, he walks down the old ones as before
int cem_u_new_wait() { return 6; }

// v3.3.3 (the user: "Up special's stairs going down only works properly with down diagonal input. If done in almost
// any other way Cementoss gets stuck"; his clip: the new stairs built from where he pressed, he left on the old ones
// walking in place). v3.3.1 spawned the new stairs at once, and the old ones learn of them only when his VAR_27 carries
// the new generation, which waits for the spawn's code to be taken (VAR_27 is the spawn's parameter meanwhile): the old
// stairs' belt carried him on up for those frames, so when the new stairs' floor appeared at the point he pressed, his
// feet were already above / past its top, out of the executable's hand-over window (feet 1.5 over the new line at
// most): never put on them, and the old stairs stopped under him (no belt, his walk energy off: walking in place). Now
// the hand-over is in two steps: the frame he asks, the new generation goes out at once (cem_u_new_ask: VAR_27, the old
// stairs stop that frame, no belt), and the next frame the new stairs are spawned at his feet as they are then (he no
// longer moves), their top at his feet: on them from their first frame
// v3.4.4: down: 1 new descending stairs (down / back on rising ones), 0 new rising stairs (up / forward / neutral on
// descending ones: the user's "Holding no direction is also supposed to make Cementoss walk up the stairs" and "When
// holding down, the stairs are supposed to start spawning downward")
void cem_u_new_ask(int down)
{
    int gen;
    gen = (cem_u_get(16384, 8) + 1) % 8;
    cem_u_set(16384, 8, gen);
    cem_u_set(8192, 2, down);
    cem_u_set(1048576, 2, 1);
}

void cem_u_new_stairs()
{
    int gen;
    int p;
    gen = cem_u_get(16384, 8);
    cem_u_set(1048576, 2, 0);
    cem_u_set(131072, 8, 1);
    p = 1 + 4 * cem_u_get(8192, 2) + 8;          // made on his stairs; his way (the first stairs' way, the ride's)
    if (cem_u_slr() < 0)
    {
        p += 1;
    }
    cem_spawn(8, 6 + 256 * gen, PostureModuleF(0x1), PostureModuleF(0x2), (float)p);
}

void cem_u_new_check()                  // the new stairs' code taken, or withdrawn after cem_u_new_wait() frames
{
    int w;
    w = cem_u_get(131072, 8);
    if (w == 0)
    {
        return;
    }
    if (cem_pend == 0 && cem_var(24) < 0.5f)
    {
        cem_u_set(131072, 8, 0);        // taken
        return;
    }
    if (w >= cem_u_new_wait())
    {
        cem_pend = 0;
        cem_set_var(24, 0);
        cem_u_set(131072, 8, 0);
        cem_u_set(8192, 2, 1 - cem_u_get(8192, 2));     // v3.4.4: back on the stairs he was on (either way)
        cem_u_set(16384, 8, (cem_u_get(16384, 8) + 7) % 8);
        cem_u_set(2097152, 2, 1);       // v3.4.4: not made: he walks the old ones until the stick changes way
        return;
    }
    cem_u_set(131072, 8, w + 1);
}

// v3.3 (the user's playtest): "should be able to be turned on startup": the stick held back during the start (before
// the ride) turns him round once and the stairs with him (VAR_27 + 16); "can't be angled down": held down at the start,
// the stairs descend from his feet (spawned with + 4) and he walks down them; cem_u 4096: turned
float cem_u_turn_x() { return -0.5f; }   // the stick back past this (his way) turns him
float cem_u_down_y() { return -0.5f; }   // the stick down past this at the start: descending stairs

int cem_u_down()                        // 1: descending stairs (held down at the start)
{
    if (cem_u_get(512, 4) == 2 && cem_ph == 0)
    {
        return 1;
    }
    return 0;
}

// v3.3.3 (the user: "Doing up special while holding the opposite direction should make Cementoss face that direction,
// as well as the stairs"): the turn is his facing AND his model (PostureModule(0x2710) is reverse_lr alone, vt +0x84:
// the hits and moves face the new way, the model doesn't turn until update_rot_y_lr, PostureModule(2): v3.1 - v3.3.2
// turned the stairs and his facing, never his model). Any time before the first step (the stick held back at the start
// too: from cem_u_main, as a B-reverse), each time the stick is back past cem_u_turn_x() of his way; and up / down there
// pick rising / descending. From the first step on: nothing (the way locked)
void cem_u_turn_round()
{
    cem_u_set(2048, 2, 1 - cem_u_get(2048, 2));
    PostureModule(0x2710);              // his facing
    PostureModule(0x2);                 // his model with it
}

void cem_u_turn_check()
{
    float sy;
    if (cem_ph != 0 || cem_t >= cem_u_spawn_at())
    {
        return;
    }
    if (WorkModuleF(0, 0x0f000260) * PostureModuleF(0) < cem_u_turn_x())
    {
        cem_u_turn_round();
    }
    sy = WorkModuleF(0, 0x0f000111);
    if (sy < cem_u_down_y())
    {
        cem_u_set(512, 4, 2);
    }
    else if (sy > -cem_u_down_y())
    {
        cem_u_set(512, 4, 1);
    }
}

// v3.3.3: the stairs made (frame cem_u_spawn_at()): under his feet (in the air cem_u_air_drop() under them), his way,
// rising / descending as picked. v3.4.2 (the user: "Up special still doesn't force Cementoss onto the stairs, they often
// spawn away from him rather than attaching him to the start where he walks up/down on command from"): in the air
// v3.3.3 - v3.4.1 started them 4 behind him and kept his fall on (gravity, the stick's drift) through the 24 frames to
// the ride: he fell / drifted off them before they took him. Now their start is at his feet in the air too (0.5 under
// them), he hangs where he is from the start of the move until he is put on them (cem_u_main), and he is put on them
// as soon as they are there (cem_u_attach)
void cem_u_spawn_first()
{
    float lr;
    float x;
    float y;
    if (cem_u_get(512, 4) == 2)
    {
        cem_u_set(8192, 2, 1);          // v3.3.1: the stairs he rides descend
    }
    lr = PostureModuleF(0);
    x = PostureModuleF(0x1);
    y = PostureModuleF(0x2);
    if (global18 != 0)
    {
        y -= cem_u_air_drop();
    }
    cem_set_speed(0, 0);                // v3.4.2: he stays at their start
    if (lr > 0)
    {
        cem_spawn(8, 6, x, y, (float)(1 + 4 * cem_u_down()));
    }
    else
    {
        cem_spawn(8, 6, x, y, (float)(2 + 4 * cem_u_down()));
    }
}

void cem_u_main()
{
    cem_ph = 0;
    cem_t = 0;
    cem_u = 512;                        // up the stairs
    if (PostureModuleF(0) < 0)
    {
        cem_u_set(2048, 2, 1);
    }
    cem_u_turn_check();                 // v3.3.3: held back / down from the start (a B-reverse): at once
    cem_situation();
    if (global18 == 0)
    {
        MotionModule(0x1, 0x221, 0, cem_u_start_rate());
        cem_set_speed(0, 0);            // v3.4.2: no slide off their start (a dash's / run's speed)
    }
    else
    {
        MotionModule(0x1, 0x225, 0, cem_u_start_rate());
        cem_drop_launch();              // v3.4.3 (cem_set_speed's own too)
        KineticModule(0x11, 0x3, 0, 0);
        cem_set_speed(0, 0);
        KineticModule(0xc, 0x1);        // v3.4.2: no fall, no drift until he is on the stairs (cem_u_attach)
        KineticModule(0xc, 0x3);
    }
    cem_sound(cem_vc_u());              // v3.2: his voice as the stairs start
    func_78(cem_u_loop);
}

// his own walk is needed only to step onto the stairs from their foot (the belt carries only who stands on them): going
// up while his feet are less than 1 along the stairs from their base (cem_pend_x: the spawn's point, his last article)
float cem_u_slr()
{
    if (cem_u_get(2048, 2))
    {
        return -1.0f;
    }
    return 1.0f;
}

int cem_u_own_walk()
{
    // (v3.4.4: his first stairs only: new stairs made in the ride start at his feet, the executable puts him on them)
    return cem_u_get(512, 4) == 1 && cem_u_get(16384, 8) == 0 && (PostureModuleF(0x1) - cem_pend_x) * cem_u_slr() < 1.0f;
}

// v3.3.2 (the user: "holding forward makes Cementoss walk faster than the stairs are created"): his control energy (3:
// the stick's walk) is off in the ride, so the stick adds nothing on top of the belt (it carries him at the building's
// speed); on only for his own step onto the stairs at their foot (cem_u_own_walk), at the belt's speed
void cem_u_ride_speed()
{
    float v;
    if (cem_u_own_walk())
    {
        v = cem_stairs_push() * cem_u_cos() * PostureModuleF(0);
        cem_drop_launch();              // v3.4.3
        KineticModule(0xb, 0x3);
        KineticModule(0x11, 0x3, v, 0);
        return;
    }
    cem_drop_launch();                  // v3.4.3
    KineticModule(0x11, 0x3, 0, 0);
    KineticModule(0xc, 0x3);
}

// v3.3.2 (the user: "make facing / opposite of facing direction count as up / down"): in the ride the stick his way
// (his facing as the ride began: the way his stairs rise, cem_u 2048, a turn in the start included) is up, the other
// way down (stick up / down as before; the bigger of the two axes). Fixed in the world for the whole ride: on new
// descending stairs (down: they go on his way) holding back keeps him going down, forward takes him back up
float cem_u_rise_lr()                   // (the way his first stairs rise, his way as the ride began: fixed for the
{                                       // whole ride, so a turn never flips what a held stick means)
    return cem_u_slr();
}

// v3.3.3 (the user: "make the stairs ignore horizontal input after being made", then "Forward input should do the same
// thing as up input and vice versa", back = down, and "Diagonals should prefer the facing direction input"): in the
// ride forward (his way, fixed for the ride) is up and back is down; any stick with a horizontal part past
// cem_u_hdead() goes by that part (forward-down = up, back-up = down), else by its vertical part; the stick never turns
// him nor walks him (his speed is the ride's alone). Returns -1 / 1 by the horizontal part, else the stick's Y
float cem_u_hdead() { return 0.3f; }

float cem_u_ride_stick()
{
    float a;
    a = WorkModuleF(0, 0x0f000260) * cem_u_rise_lr();
    if (a > cem_u_hdead())
    {
        return 1.0f;
    }
    if (a < -cem_u_hdead())
    {
        return -1.0f;
    }
    return WorkModuleF(0, 0x0f000111);
}

// v3.4.2: put on the stairs as soon as they are there (their code taken, cem_u_attach_after() frames after the first
// step; at most cem_u_attach_wait()): his feet cem_u_attach_d() along them from their start (rising; descending from
// the ground: at their top, where he stands), on the ground (in the air: StatusModule 2, the ground situation), his
// fall back on, no speed: from then on the stick moves him (the ride)
int cem_u_attach_after() { return 2; }
int cem_u_attach_wait() { return 8; }
float cem_u_attach_d() { return 1.5f; }

void cem_u_attach()
{
    float d;
    float lr;
    cem_ph = 1;
    lr = cem_u_slr();
    d = cem_u_attach_d();
    if (cem_u_get(8192, 2))
    {
        if (global18 == 0)
        {
            d = 0;
        }
        PostureModule(0x3, cem_pend_x + lr * d * cem_u_cos(), cem_pend_y - d * cem_u_sin() + 0.05f, 0);
    }
    else
    {
        PostureModule(0x3, cem_pend_x + lr * d * cem_u_cos(), cem_pend_y + d * cem_u_sin() + 0.05f, 0);
    }
    if (global18 != 0)
    {
        StatusModule(0x2, 0);           // onto the stairs under him (the game puts him back in the air if they aren't)
        cem_situation();
    }
    KineticModule(0xb, 0x1);
    cem_set_speed(0, 0);
}

// v3.4.2: his motion in the ride follows the stick: his walk while it moves him, else his wait (the start's strip
// played out to AN_ReturnToNormal first); changed only when that changes
void cem_u_ride_motion(int dir)
{
    int m;
    m = MotionModule(0x7);
    if (dir == 1 || dir == 2)
    {
        if (m != 0xc)
        {
            MotionModule(0x1, 0xc, 0, 1.0f);
        }
        return;
    }
    if ((m == 0x221 || m == 0x225) && MotionModuleF(0x1) < (float)cem_u_start())
    {
        return;
    }
    if (m != 0)
    {
        MotionModule(0x1, 0, 0, 1.0f);
    }
}

int cem_u_loop()
{
    int b;
    int dir;
    int want;
    float sy;
    if (StopModule(0x1))
    {
        return 0;
    }
    cem_t += 1;
    cem_u_turn_check();
    if (cem_ph == 0 && cem_t == cem_u_spawn_at())
    {
        cem_u_spawn_first();            // v3.3.3: the first step, the way locked from here
    }
    b = cem_u_get(1, 256);
    dir = cem_u_get(512, 4);
    if (ControlModule(0x2712, 0x1) == 0 && cem_u_get(256, 2) == 0)
    {
        cem_u_set(256, 2, 1);           // released
        if (cem_ph == 0)
        {
            cem_u_set(1, 256, cem_u_build_max() - cem_u_more() < b ? b : cem_u_build_max() - cem_u_more());
            b = cem_u_get(1, 256);
        }
    }
    if (cem_ph == 0)
    {
        if (cem_t < cem_u_spawn_at())
        {
            return 0;                   // v3.3.3: the stance (no stairs yet)
        }
        if (b < cem_u_build_max())
        {
            b += 1;
            cem_u_set(1, 256, b);
        }
        cem_u_tell(b < cem_u_build_max(), 3);   // v3.4.2: his, held still (no belt; not "stopped")
        if (cem_u_get(256, 2))
        {
            KineticModule(0xb, 0x1);    // released before he was on them: his fall back; the last steps build, then
            if (cem_t >= cem_u_ride_at() && b >= cem_u_build_max())    // the end (v3.4.1's)
            {
                cem_u_finish();
                return 0x1;
            }
            return 0;
        }
        if (cem_t >= cem_u_spawn_at() + cem_u_attach_after() &&
            (cem_pend == 0 && cem_var(24) < 0.5f || cem_t >= cem_u_spawn_at() + cem_u_attach_wait()))
        {
            cem_u_attach();             // v3.4.2: on them at once (was: 24 frames later, at cem_u_ride_at())
            cem_u_ride_motion(0);
        }
        return 0;
    }
    if (cem_ph == 1)
    {
        if (cem_u_get(256, 2) || global18 != 0)
        {
            cem_u_finish();             // released, or off the stairs into the air
            return 0x1;
        }
        sy = cem_u_ride_stick();
        cem_u_new_check();
        // v3.4.4 (the user: "Holding no direction is also supposed to make Cementoss walk up the stairs", "When holding
        // down, the stairs are supposed to start spawning downward", back as down): the stick's way (cem_u_ride_stick:
        // forward = up, back = down, a diagonal by its horizontal part, v3.3.3's) is up unless it is down / back past
        // 0.5. Up on rising stairs, down on descending ones: he walks them (the belt) as they build ahead of him. The
        // other way: new stairs that way from his feet (the old ones stop there: their part ahead of him taken back,
        // cemslab st_run; the new ones take him: the executable's hand-over), whenever the old ones' code is taken
        // (else he keeps walking his way a frame). New stairs not made (the article cap): he walks the stairs he is on
        // the stick's way, not asked again until the stick turns back. v3.4.2's stand (dir 3, neutral) is gone
        want = 1;
        if (sy < -0.5f)
        {
            want = 2;
        }
        if (cem_u_get(1048576, 2))
        {
            cem_u_new_stairs();         // v3.3.3: the old stairs stopped last frame: the new ones at his feet now
        }
        else if (cem_u_get(131072, 8) == 0 && want != 1 + cem_u_get(8192, 2) && cem_u_get(2097152, 2) == 0 &&
                 cem_pend == 0 && cem_var(24) < 0.5f)
        {
            dir = want;                 // new stairs his way: descending (down / back) or rising (else)
            cem_u_set(512, 4, dir);
            cem_u_new_ask(want - 1);
            b = 0;                      // built for cem_u_build_max() frames more
            cem_u_set(1, 256, b);
        }
        else
        {
            if (want == 1 + cem_u_get(8192, 2))
            {
                cem_u_set(2097152, 2, 0);       // the stick his stairs' way again: a new turn may be asked
            }
            dir = want;
            if (cem_u_get(131072, 8) == 0 && cem_u_get(2097152, 2) == 0 && want != 1 + cem_u_get(8192, 2))
            {
                dir = 3 - want;                 // (the old stairs' code not taken yet: on his way a frame more)
            }
            cem_u_set(512, 4, dir);
        }
        // v3.4.4: walking, his feet still for 12 frames (at the stairs' end: their top once built, their foot on the
        // floor): the ride is over (his wait on the ground; v3.4.3 left him walking in place there until let go)
        if ((dir == 1 || dir == 2) && cem_u_get(131072, 8) == 0 && cem_u_get(1048576, 2) == 0 &&
            PostureModuleF(0x2) - cem_aim < 0.05f && cem_aim - PostureModuleF(0x2) < 0.05f)
        {
            if (cem_u_get(4194304, 16) >= 11)
            {
                cem_u_finish();
                return 0x1;
            }
            cem_u_set(4194304, 16, cem_u_get(4194304, 16) + 1);
        }
        else
        {
            cem_u_set(4194304, 16, 0);
        }
        cem_aim = PostureModuleF(0x2);
        if (b < cem_u_build_max())
        {
            b += 1;
            cem_u_set(1, 256, b);
        }
        cem_u_tell(b < cem_u_build_max(), dir);
        cem_u_ride_speed();
        cem_u_ride_motion(dir);
        return 0;
    }
    if (cem_t >= cem_u_lag())
    {
        func_16(0, 0);                  // Wait
        return 0x1;
    }
    return 0;
}

// the move ends: the stairs stop; in the air Fall, on the ground cem_u_lag() frames of his wait first
void cem_u_finish()
{
    cem_u_tell(0, 0);
    cem_drop_launch();                  // v3.4.3
    KineticModule(0x11, 0x3, 0, 0);
    KineticModule(0xb, 0x1);            // v3.4.2: his fall back (off while he hung at the stairs' start)
    KineticModule(0xb, 0x3);
    if (global18 != 0)
    {
        func_16(0xe, 0);
        return;
    }
    cem_ph = 2;
    cem_t = 0;
    MotionModule(0x1, 0, 0, 1.0f);      // Wait1's motion for the lag
}

void cem_u_end()
{
    cem_u_tell(0, 0);
    KineticModule(0xb, 0x1);            // v3.4.2: (a hit / a ledge in the start: his fall back)
    KineticModule(0xb, 0x3);
    cem_u_set_cooldown(cem_u_cool());
}
