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
    global7 = 0x32;
    func_44();
    yy_register(); // Yuya's Luma: every status the pinned idle (fighters/yuya/README.md)
    func_42();
    global21 = 0;
    yy_slot = -1;
    yy_hl_m = -1;
    yy_last_yf = -1.0f;
    global14 = yy_frame; // the pin, every frame (and his hit record per move: yy_hit_log_new)
}

void func_44()
{
    sv_set_mem(0x1, 0, 0, func_48);
    sv_set_mem(0x1, 0x1, 0, func_49);
    sv_set_mem(0x1, 0x2, 0, func_51);
    sv_set_mem(0x1, 0, 0x1, func_52);
    sv_set_mem(0x1, 0x1, 0x1, func_53);
    sv_set_mem(0x1, 0x2, 0x1, func_55);
    sv_set_mem(0x1, 0, 0x2, func_56);
    sv_set_mem(0x1, 0x1, 0x2, func_57);
    sv_set_mem(0x1, 0x2, 0x2, func_59);
    sv_set_mem(0x1, 0, 0x3, func_60);
    sv_set_mem(0x1, 0x1, 0x3, func_61);
    sv_set_mem(0x1, 0x2, 0x3, func_63);
    sv_set_mem(0x1, 0, 0x4, func_64);
    sv_set_mem(0x1, 0x1, 0x4, func_65);
    sv_set_mem(0x1, 0x2, 0x4, func_67);
    sv_set_mem(0x1, 0, 0x5, func_68);
    sv_set_mem(0x1, 0x1, 0x5, func_69);
    sv_set_mem(0x1, 0x2, 0x5, func_71);
    sv_set_mem(0x1, 0, 0x6, func_76);
    sv_set_mem(0x1, 0x1, 0x6, func_77);
    sv_set_mem(0x1, 0x2, 0x6, func_80);
    sv_set_mem(0x1, 0, 0x7, func_83);
    sv_set_mem(0x1, 0x1, 0x7, func_84);
    sv_set_mem(0x1, 0x2, 0x7, func_87);
    sv_set_mem(0x1, 0, 0x8, func_88);
    sv_set_mem(0x1, 0x1, 0x8, func_89);
    sv_set_mem(0x1, 0x2, 0x8, func_91);
    sv_set_mem(0x1, 0, 0x9, func_92);
    sv_set_mem(0x1, 0x1, 0x9, func_93);
    sv_set_mem(0x1, 0x2, 0x9, func_95);
    sv_set_mem(0x1, 0, 0xa, func_96);
    sv_set_mem(0x1, 0x1, 0xa, func_97);
    sv_set_mem(0x1, 0x2, 0xa, func_99);
    sv_set_mem(0x1, 0, 0xb, func_102);
    sv_set_mem(0x1, 0x1, 0xb, func_103);
    sv_set_mem(0x1, 0x2, 0xb, func_105);
    sv_set_mem(0x1, 0, 0xc, func_106);
    sv_set_mem(0x1, 0x1, 0xc, func_107);
    sv_set_mem(0x1, 0x2, 0xc, func_109);
    sv_set_mem(0x1, 0, 0xd, func_110);
    sv_set_mem(0x1, 0x1, 0xd, func_111);
    sv_set_mem(0x1, 0x2, 0xd, func_113);
    sv_set_mem(0x1, 0, 0xe, func_114);
    sv_set_mem(0x1, 0x1, 0xe, func_115);
    sv_set_mem(0x1, 0x2, 0xe, func_117);
    sv_set_mem(0x1, 0, 0xf, func_134);
    sv_set_mem(0x1, 0x1, 0xf, func_135);
    sv_set_mem(0x1, 0x2, 0xf, func_137);
    sv_set_mem(0x1, 0, 0x10, func_139);
    sv_set_mem(0x1, 0x1, 0x10, func_140);
    sv_set_mem(0x1, 0x2, 0x10, func_142);
    sv_set_mem(0x1, 0, 0x11, func_144);
    sv_set_mem(0x1, 0x1, 0x11, func_145);
    sv_set_mem(0x1, 0x2, 0x11, func_147);
    sv_set_mem(0x1, 0, 0x12, func_148);
    sv_set_mem(0x1, 0x1, 0x12, func_149);
    sv_set_mem(0x1, 0x2, 0x12, func_151);
    sv_set_mem(0x1, 0, 0x13, func_152);
    sv_set_mem(0x1, 0x1, 0x13, func_153);
    sv_set_mem(0x1, 0x2, 0x13, func_155);
    sv_set_mem(0x1, 0, 0x14, func_156);
    sv_set_mem(0x1, 0x1, 0x14, func_157);
    sv_set_mem(0x1, 0x2, 0x14, func_159);
    sv_set_mem(0x1, 0, 0x15, func_160);
    sv_set_mem(0x1, 0x1, 0x15, func_161);
    sv_set_mem(0x1, 0x2, 0x15, func_163);
    sv_set_mem(0x1, 0, 0x16, func_167);
    sv_set_mem(0x1, 0x1, 0x16, func_168);
    sv_set_mem(0x1, 0x2, 0x16, func_170);
    sv_set_mem(0x1, 0, 0x17, func_171);
    sv_set_mem(0x1, 0x1, 0x17, func_172);
    sv_set_mem(0x1, 0x2, 0x17, func_174);
    sv_set_mem(0x1, 0, 0x18, func_175);
    sv_set_mem(0x1, 0x1, 0x18, func_176);
    sv_set_mem(0x1, 0x2, 0x18, func_178);
    sv_set_mem(0x1, 0, 0x19, func_179);
    sv_set_mem(0x1, 0x1, 0x19, func_180);
    sv_set_mem(0x1, 0x2, 0x19, func_182);
    sv_set_mem(0x1, 0, 0x1a, func_183);
    sv_set_mem(0x1, 0x1, 0x1a, func_184);
    sv_set_mem(0x1, 0x2, 0x1a, func_186);
    sv_set_mem(0x1, 0, 0x1b, func_187);
    sv_set_mem(0x1, 0x1, 0x1b, func_188);
    sv_set_mem(0x1, 0x2, 0x1b, func_190);
    sv_set_mem(0x1, 0, 0x1c, func_195);
    sv_set_mem(0x1, 0x1, 0x1c, func_196);
    sv_set_mem(0x1, 0x2, 0x1c, func_199);
    sv_set_mem(0x1, 0, 0x1d, func_200);
    sv_set_mem(0x1, 0x1, 0x1d, func_201);
    sv_set_mem(0x1, 0x2, 0x1d, func_203);
    sv_set_mem(0x1, 0, 0x1e, func_210);
    sv_set_mem(0x1, 0x1, 0x1e, func_211);
    sv_set_mem(0x1, 0x2, 0x1e, func_214);
    sv_set_mem(0x1, 0, 0x1f, func_219);
    sv_set_mem(0x1, 0x1, 0x1f, func_220);
    sv_set_mem(0x1, 0x2, 0x1f, func_222);
    sv_set_mem(0x1, 0, 0x20, func_215);
    sv_set_mem(0x1, 0x1, 0x20, func_216);
    sv_set_mem(0x1, 0x2, 0x20, func_218);
    sv_set_mem(0x1, 0, 0x21, func_223);
    sv_set_mem(0x1, 0x1, 0x21, func_224);
    sv_set_mem(0x1, 0x2, 0x21, func_226);
    sv_set_mem(0x1, 0, 0x22, func_227);
    sv_set_mem(0x1, 0x1, 0x22, func_228);
    sv_set_mem(0x1, 0x2, 0x22, func_230);
    sv_set_mem(0x1, 0, 0x23, func_206);
    sv_set_mem(0x1, 0x1, 0x23, func_207);
    sv_set_mem(0x1, 0x2, 0x23, func_209);
    sv_set_mem(0x1, 0, 0x24, func_231);
    sv_set_mem(0x1, 0x1, 0x24, func_232);
    sv_set_mem(0x1, 0x2, 0x24, func_234);
    sv_set_mem(0x1, 0, 0x25, func_235);
    sv_set_mem(0x1, 0x1, 0x25, func_236);
    sv_set_mem(0x1, 0x2, 0x25, func_238);
    sv_set_mem(0x1, 0, 0x26, func_239);
    sv_set_mem(0x1, 0x1, 0x26, func_240);
    sv_set_mem(0x1, 0x2, 0x26, func_242);
    sv_set_mem(0x1, 0, 0x27, func_243);
    sv_set_mem(0x1, 0x1, 0x27, func_244);
    sv_set_mem(0x1, 0x2, 0x27, func_246);
    sv_set_mem(0x1, 0, 0x28, func_247);
    sv_set_mem(0x1, 0x1, 0x28, func_248);
    sv_set_mem(0x1, 0x2, 0x28, func_250);
    sv_set_mem(0x1, 0, 0x29, func_251);
    sv_set_mem(0x1, 0x1, 0x29, func_252);
    sv_set_mem(0x1, 0x2, 0x29, func_254);
    sv_set_mem(0x1, 0, 0x2a, func_255);
    sv_set_mem(0x1, 0x1, 0x2a, func_256);
    sv_set_mem(0x1, 0x2, 0x2a, func_259);
    sv_set_mem(0x1, 0, 0x2b, func_261);
    sv_set_mem(0x1, 0x1, 0x2b, func_262);
    sv_set_mem(0x1, 0x2, 0x2b, func_264);
    sv_set_mem(0x1, 0, 0x2c, func_265);
    sv_set_mem(0x1, 0x1, 0x2c, func_266);
    sv_set_mem(0x1, 0x2, 0x2c, func_268);
    sv_set_mem(0x1, 0, 0x2d, func_269);
    sv_set_mem(0x1, 0x1, 0x2d, func_270);
    sv_set_mem(0x1, 0x2, 0x2d, func_272);
    sv_set_mem(0x1, 0, 0x2e, func_273);
    sv_set_mem(0x1, 0x1, 0x2e, func_274);
    sv_set_mem(0x1, 0x2, 0x2e, func_276);
    sv_set_mem(0x1, 0, 0x2f, func_277);
    sv_set_mem(0x1, 0x1, 0x2f, func_278);
    sv_set_mem(0x1, 0x2, 0x2f, func_280);
    sv_set_mem(0x1, 0, 0x30, func_281);
    sv_set_mem(0x1, 0x1, 0x30, func_282);
    sv_set_mem(0x1, 0x2, 0x30, func_284);
    sv_set_mem(0x1, 0, 0x31, func_285);
    sv_set_mem(0x1, 0x1, 0x31, func_286);
    sv_set_mem(0x1, 0x2, 0x31, func_288);
    sv_set_mem(0x1, 0x3, 0xf, func_128);
    sv_set_mem(0x1, 0x3, 0x10, func_128);
    sv_set_mem(0x1, 0x3, 0x11, func_128);
    sv_set_mem(0x1, 0x3, 0x12, func_131);
    sv_set_mem(0x1, 0x3, 0x13, func_132);
    sv_set_mem(0x1, 0x4, 0xf, func_129);
    sv_set_mem(0x1, 0x4, 0x10, func_129);
    sv_set_mem(0x1, 0x4, 0x11, func_129);
    sv_set_mem(0x1, 0x4, 0x12, func_133);
    sv_set_mem(0x1, 0x4, 0x13, func_133);
    sv_set_mem(0x1, 0x6, 0xf, func_130);
    sv_set_mem(0x1, 0x6, 0x10, func_130);
    sv_set_mem(0x1, 0x6, 0x11, func_130);
    sv_set_mem(0x1, 0x6, 0x12, func_130);
    sv_set_mem(0x1, 0x6, 0x13, func_130);
    sv_set_mem(0x1, 0x6, 0x14, func_130);
}

void func_45()
{
    int var0;
    if (WorkModule(0x10, 0x20000004))
    {
        if (global18 == 0x2)
        {
            var0 = 0x21;
        }
        else
        {
            var0 = 0x1c;
        }
        WorkModule(0x2710, 0x2000000b);
    }
    else
    {
        var0 = 0x16;
    }
    func_18(var0, 0);
}

void func_46()
{
    PostureModule(0x1);
    PostureModule(0x2);
}

int func_47(int arg0)
{
    if (PostureModuleF(0) != WorkModuleF(0, arg0))
    {
        PostureModule(0x1);
        PostureModule(0x2);
        return 0x1;
    }
    return 0;
}

int func_48()
{
    StatusModule(0x5, 0x2, 0x23, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_49()
{
    float var0;
    var0 = PostureModuleF(0);
    if (-1.0f == var0)
    {
        func_24(0x77, 0, 1.0f);
    }
    else
    {
        func_24(0x78, 0, 1.0f);
    }
    callFunc3(func_50);
}

void func_50()
{
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_51()
{
    
}

int func_52()
{
    StatusModule(0x5, 0x5, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_53()
{
    int var0;
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    if (WorkModule(0x10, 0x20000014) == 0)
    {
        var0 = 0;
        if (global5 == 0x3)
        {
            var0 = WorkModule(0x6, 0x14000007);
        }
        WorkModule(0x7, var0, 0x11000003);
    }
    callFunc3(func_54);
}

void func_54()
{
    if (WorkModule(0x10, 0x20000014))
    {
        WorkModule(0x7, 0, 0x11000003);
    }
    else
    {
        WorkModule(0xa, 0x11000003);
        if (WorkModule(0x6, 0x11000003) < 0)
        {
            func_18(0x2, 0);
            return 0x1;
        }
    }
    if (WorkModule(0x10, 0x20000018))
    {
        CameraModule(0x2717, 0);
        WorkModule(0x2711, 0x20000018);
    }
}

void func_55()
{
    BattleObject(0x3e8);
}

int func_56()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_57()
{
    BattleObject(0x3ef);
    AreaModule(0x2710, 0x1);
    CameraModule(0x2717, 0x1);
    VisibilityModule(0x2710, 0x1);
    if (WorkModule(0x10, 0x20000019))
    {
        HitModule(0x2710, 0x3);
    }
    WorkModule(0x2710, 0x2000000c);
    func_24(0x1, 0, 1.0f);
    callFunc3(func_58);
}

void func_58()
{
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_59()
{
    
}

int func_60()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_61()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    float var5;
    float var6;
    WorkModule(0x2711, 0x20000004);
    WorkModule(0x2711, 0x20000005);
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    if (WorkModule(0x10, 0x20000015))
    {
        var0 = PostureModuleF(0x1);
        var1 = PostureModuleF(0x2);
        var2 = PostureModuleF(0x3);
        var3 = 0.20000000298023224f;
        var4 = EffectModule(0x1e, var0, var1, var2, var3);
        var5 = EffectModuleF(0, var0, var1, var2, var3);
        var6 = 1.0f;
        if (var4 == 0x1)
        {
            var6 = 1.2000000476837158f;
        }
        SoundModule(0x2710, 0x4a40055);
        // voices pass: Luma's KO cry (Chico_Sad, vc row 0x4A5 label 0x66) taken out: that label is Yuya's air
        // Stand-on line now
        // (tools/yuya_asbr_voice.py), and Highway Star doesn't speak from here
        // effects pass: Luma's KO effect (Rosalina's bank id 0x3270012) taken out: nothing of Luma's on Highway Star
        MotionModule(0x4, 0);
        WorkModule(0x2710, 0x20000018);
    }
    else if (WorkModule(0x10, 0x20000017))
    {
        MotionModule(0x4, 0);
        WorkModule(0x2710, 0x20000018);
    }
    else
    {
        func_24(0x2, 0, 1.0f);
        WorkModule(0x2711, 0x20000018);
    }
    callFunc3(func_62);
}

void func_62()
{
    if (StatusModule(0x6) == 0)
    {
        func_18(0x1, 0);
        return 0x1;
    }
}

void func_63()
{
    BattleObject(0x3ed);
}

int func_64()
{
    StatusModule(0x5, 0x5, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_65()
{
    BattleObject(0x3e9);
    VisibilityModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    func_24(0, 0, 1.0f);
    callFunc3(func_66);
}

void func_66()
{
    float var0;
    var0 = WorkModuleF(0, 0x1000001) + WorkModuleF(0, 0x400000b);
    if (var0 >= WorkModuleF(0, 0x7))
    {
        PostureModule(0x2714, WorkModuleF(0, 0x4), WorkModuleF(0, 0x5), PostureModuleF(0x3));
        func_45();
        return 0x1;
    }
    WorkModule(0, var0 + 0, 0x1000001);
    BattleObject(0x3ea);
}

void func_67()
{
    if (global6 != 0xffffffff)
    {
        if (global6 != 0x5)
        {
            BattleObject(0x3eb);
        }
        VisibilityModule(0x2710, 0x1);
        HitModule(0x2710, 0);
    }
}

int func_68()
{
    StatusModule(0x5, 0x2, 0x20, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_69()
{
    AreaModule(0x2710, 0);
    VisibilityModule(0x2710, 0);
    HitModule(0x2710, 0x3);
    callFunc3(func_70);
}

void func_70()
{
    int var0;
    int var1;
    float var2;
    if (WorkModule(0x10, 0x21000002) == 0)
    {
        var0 = WorkModule(0x6, 0x1000000f);
        var1 = 0xffffffff;
        if (WorkModule(0x10, 0x2000001d))
        {
            var1 = 0x24;
        }
        else if (var0 == 0x1ad || var0 == 0x1ae)
        {
            var1 = 0x1e;
        }
        else if (var0 == 0x1af || var0 == 0x1b0)
        {
            var1 = 0x20;
        }
        else if (var0 == 0x1b1)
        {
            var1 = 0x22;
        }
        else if (var0 == 0x1b2)
        {
            var1 = 0x23;
        }
        else if (var0 == 0x1b3)
        {
            EffectModule(0xa, 0, 0x1, 0x1);
            if (SoundModule(0x271e, 0x4a40053))
            {
                SoundModule(0x2714, 0x4a40053);
            }
        }
        if (var1 != 0xffffffff)
        {
            func_24(var1, 0, 1.0f);
            VisibilityModule(0x2710, 0x1);
            WorkModule(0x2710, 0x21000002);
        }
    }
    else
    {
        if (WorkModule(0x10, 0x2000001d))
        {
            var2 = 0.5f;
        }
        else
        {
            var2 = 1.0f;
        }
        PostureModule(0x2715, WorkModuleF(0, 0x4) * var2, WorkModuleF(0, 0x5) * var2, WorkModuleF(0, 0x6) * var2);
        PostureModule(0x2717, WorkModuleF(0, 0xc), WorkModuleF(0, 0xd), WorkModuleF(0, 0xe));
        PostureModule(0, WorkModuleF(0, 0x1));
        PostureModule(0x2);
        if (MotionModule(0x2712))
        {
            var1 = MotionModule(0x7);
            if (!WorkModule(0x10, 0x2000001d))
            {
                var1 = var1 + 0x1;
            }
            func_24(var1, 0, 1.0f);
        }
    }
}

void func_71()
{
    
}

int func_72(int arg0)
{
    float var1;
    if (WorkModule(0x10, 0x20000005))
    {
        if (WorkModule(0x10, 0x20000004))
        {
            if (func_194())
            {
                return 0x1;
            }
        }
        else
        {
            var1 = 0.5f;
            if (arg0 == 0 || WorkModule(0x10, 0x2000000a) || WorkModule(0x6, 0x11000003) == WorkModule(0x6, 0x1000000f))
            {
                var1 = 500.0f;
            }
            if (func_165(var1))
            {
                return 0x1;
            }
        }
    }
    return 0;
}

void func_73(int arg0, int arg1)
{
    if (WorkModule(0x10, 0x20000004) == 0 && WorkModuleF(0, 0x4000015) <= WorkModuleF(0, 0x7))
    {
        arg0 = 0x23;
    }
    if (arg1 == 0x1 || arg0 != KineticModule(0x18))
    {
        KineticModule(0, arg0);
    }
}

int func_74()
{
    int var0;
    int var1;
    int var2;
    var0 = 0;
    var1 = WorkModule(0x6, 0x1000000d);
    var2 = WorkModule(0x6, 0x11000004);
    if (var2 == 0)
    {
        if (var1 != 0x2b && var1 != 0x2c && var1 != 0x2d)
        {
            var0 = 0x1;
        }
    }
    else if (var2 == 0x1)
    {
        if (var1 != 0x31 && var1 != 0x32 && var1 != 0x33)
        {
            var0 = 0x1;
        }
    }
    else if (var1 != 0x2e && var1 != 0x2f && var1 != 0x30)
    {
        var0 = 0x1;
    }
    if (var0)
    {
        func_45();
        return 0x1;
    }
    return 0;
}

int func_75()
{
    int var0;
    int var1;
    int var2;
    if (WorkModule(0x10, 0x20000009) == 0)
    {
        return 0;
    }
    var0 = WorkModule(0x6, 0x11000001);
    if (WorkModule(0x10, 0x20000004))
    {
        var1 = global18;
    }
    else
    {
        var1 = WorkModule(0x6, 0x1000000e);
    }
    var2 = 0xffffffff;
    if (var1 == 0)
    {
        if (var0 & 0x4)
        {
            WorkModule(0x7, 0x1, 0x11000002);
            var2 = 0xb;
        }
        else if (var0 & 0x8)
        {
            WorkModule(0x7, 0x2, 0x11000002);
            var2 = 0xb;
        }
        else if (var0 & 0x2)
        {
            WorkModule(0x7, 0, 0x11000002);
            var2 = 0xb;
        }
        else if (var0 & 0x1)
        {
            var2 = 0x6;
        }
    }
    else if (var0 & 0x1)
    {
        var2 = 0xa;
    }
    if (var2 != 0xffffffff)
    {
        WorkModule(0x2710, 0x2000000a);
        func_18(var2, 0x1);
        return 0x1;
    }
    return 0;
}

int func_76()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_77()
{
    int var0;
    int var1;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
        func_47(0xb);
    }
    var1 = func_81();
    func_24(var1, 0, 1.0f);
    func_73(0x21, 0x1);
    func_82(var1);
    if (WorkModule(0x10, 0x2000000a))
    {
        if (!StopModule(0x1))
        {
            func_79();
        }
        global16 = func_79;
    }
    callFunc3(func_78);
}

void func_78()
{
    int var0;
    int var1;
    int var2;
    if (WorkModule(0x10, 0x2000000a))
    {
        if (WorkModule(0x10, 0x21000003) && WorkModule(0x6, 0x11000004) >= WorkModule(0x6, 0x13000056))
        {
            func_18(0x7, 0);
            return 0x1;
        }
        if (WorkModule(0x10, 0x21000004))
        {
            var0 = MotionModule(0x7);
            if (var0 == 0x8)
            {
                var1 = 0x9;
            }
            else if (var0 == 0x9)
            {
                var1 = 0xa;
            }
            else
            {
                var1 = 0x8;
            }
            func_24(var1, 0, 1.0f);
            func_73(0x21, 0);
            func_82(var1);
            WorkModule(0x2711, 0x21000002);
            WorkModule(0x2711, 0x21000003);
            WorkModule(0x2711, 0x21000004);
            return 0;
        }
    }
    else
    {
        var2 = WorkModule(0x6, 0x10000010);
        if (var2 != 0xffffffff)
        {
            var0 = MotionModule(0x7);
            var1 = 0xffffffff;
            if (var0 == 0x8)
            {
                if (var2 == 0x51)
                {
                    var1 = 0x9;
                }
            }
            else if (var0 == 0x9)
            {
                if (var2 == 0x52)
                {
                    var1 = 0xa;
                }
                else if (var2 == 0x53 || var2 == 0x54)
                {
                    WorkModule(0x7, 0xffffffff, 0x10000010);
                    func_18(0x7, 0);
                    return 0x1;
                }
            }
            else if (var0 == 0xa)
            {
                if (var2 == 0x50)
                {
                    var1 = 0x8;
                }
            }
            if (var1 != 0xffffffff)
            {
                func_24(var1, 0, 1.0f);
                func_73(0x21, 0);
                func_82(var1);
                WorkModule(0x7, 0xffffffff, 0x10000010);
                WorkModule(0x7, var2, 0x11000003);
                return 0;
            }
        }
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
    if (func_72(0x1))
    {
        return 0x1;
    }
}

void func_79()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000000);
    if (ControlModule(0x2710, 0) || ControlModule(0x2711, 0))
    {
        WorkModule(0x9, 0x11000004);
    }
    if (var0 & 0x1 && WorkModule(0x10, 0x21000002) == 0x1)
    {
        WorkModule(0x2710, 0x21000004);
    }
}

void func_80()
{
    
}

int func_81()
{
    int var0;
    var0 = WorkModule(0x6, 0x10000010);
    if (var0 == 0x51)
    {
        return 0x9;
    }
    else if (var0 == 0x52)
    {
        return 0xa;
    }
    WorkModule(0x7, var0, 0x11000003);
    return 0x8;
}

void func_82(int arg0)
{
    int var1;
    if (arg0 == 0x8)
    {
        var1 = 0x1;
    }
    else if (arg0 == 0x9)
    {
        var1 = 0x2;
    }
    else
    {
        var1 = 0x3;
    }
    if (WorkModule(0x6, 0x1000000d) != 0x56 && WorkModule(0x6, 0x1000000d) != 0x87)
    {
        BattleObject(0x3f0, var1, WorkModule(0x10, 0x2000000a));
    }
}

int func_83()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_84()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
        func_47(0xb);
    }
    func_24(0xb, 0, 1.0f);
    BattleObject(0x3f0, 0x4, WorkModule(0x10, 0x2000000a));
    if (WorkModule(0x10, 0x2000000a))
    {
        if (!StopModule(0x1))
        {
            func_86();
        }
        global16 = func_86;
    }
    callFunc3(func_85);
}

void func_85()
{
    int var0;
    if (WorkModule(0x10, 0x2000000a))
    {
        if (WorkModule(0x10, 0x21000002))
        {
            func_18(0x8, 0);
            return 0x1;
        }
        if (MotionModule(0xb))
        {
            WorkModule(0x2710, 0x21000005);
        }
    }
    else if (WorkModule(0x6, 0x11000004) > 0)
    {
        var0 = WorkModule(0x6, 0x1000000f);
        if (var0 != 0x53 && var0 != 0x54)
        {
            func_18(0x8, 0);
            return 0x1;
        }
    }
    else if (MotionModule(0xb))
    {
        WorkModule(0x9, 0x11000004);
    }
}

void func_86()
{
    int var0;
    var0 = WorkModule(0x6, 0x11000000);
    if (var0 & 0x1 || var0 & 0x2)
    {
        WorkModule(0x2710, 0x21000004);
    }
    if (WorkModule(0x10, 0x21000005))
    {
        if (WorkModule(0x10, 0x21000003))
        {
            WorkModule(0x2711, 0x21000003);
            if (WorkModule(0x10, 0x21000004))
            {
                WorkModule(0x2711, 0x21000004);
            }
            else if (ControlModule(0x2713, 0))
            {
                WorkModule(0x2710, 0x21000002);
            }
        }
    }
}

void func_87()
{
    
}

int func_88()
{
    StatusModule(0x5, 0xffffffff, 0xffffffff, 0x7, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_89()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    func_24(0xc, 0, 1.0f);
    WorkModule(0x7, 0x55, 0x11000003);
    callFunc3(func_90);
}

void func_90()
{
    if (func_72(0x1))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_91()
{
    
}

int func_92()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_93()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    func_47(0xb);
    func_24(0xd, 0, 1.0f);
    func_73(0x21, 0x1);
    BattleObject(0x3f0, 0x5, 0);
    WorkModule(0x7, 0x56, 0x11000003);
    callFunc3(func_94);
}

void func_94()
{
    if (func_72(0x1))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_95()
{
    
}

int func_96()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_97()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    var0 = WorkModule(0x10, 0x20000004);
    if (WorkModule(0x10, 0x2000000a))
    {
        var1 = func_101();
    }
    else
    {
        var1 = func_100();
        if (var0)
        {
            if (var1 == 0xf || var1 == 0x10)
            {
                func_47(0xb);
            }
        }
        else
        {
            func_47(0xb);
        }
    }
    func_24(var1, 0, 1.0f);
    if (var0)
    {
        if (var1 == 0xe || var1 == 0xf || var1 == 0x10)
        {
            var2 = 0x2;
        }
        else
        {
            var2 = 0x21;
        }
        func_73(var2, 0x1);
    }
    else
    {
        var3 = 0;
        var3 = !var3;
        GroundModule(0x2713, var3);
        func_73(0x22, 0x1);
    }
    if (var1 == 0xe)
    {
        var4 = 0xe;
    }
    else if (var1 == 0xf)
    {
        var4 = 0xf;
    }
    else if (var1 == 0x10)
    {
        var4 = 0x12;
    }
    else if (var1 == 0x11)
    {
        var4 = 0x13;
    }
    else if (var1 == 0x12)
    {
        var4 = 0x14;
    }
    BattleObject(0x3f0, var4, WorkModule(0x10, 0x2000000a));
    callFunc3(func_98);
}

void func_98()
{
    if (func_72(0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_99()
{
    
}

int func_100()
{
    int var0;
    int var1;
    var0 = WorkModule(0x6, 0x1000000f);
    if (var0 == 0x68)
    {
        var1 = 0xe;
    }
    else if (var0 == 0x69)
    {
        var1 = 0xf;
    }
    else if (var0 == 0x6a)
    {
        var1 = 0x10;
    }
    else if (var0 == 0x6b)
    {
        var1 = 0x11;
    }
    else
    {
        var1 = 0x12;
    }
    return var1;
}

int func_101()
{
    float var0;
    float var1;
    float var2;
    float var3;
    int var4;
    float var5;
    float var6;
    var0 = ControlModuleF(0);
    var1 = ControlModuleF(0x1);
    var2 = func_15(var0);
    var3 = func_15(var1);
    if (var2 < WorkModuleF(0, 0x2000040) && var3 < WorkModuleF(0, 0x2000041))
    {
        var4 = 0xe;
    }
    else if (ControlModule(0x271d) == 0x1)
    {
        var5 = PostureModuleF(0);
        if (var6 >= 0)
        {
            var4 = 0xf;
        }
        else
        {
            var4 = 0x10;
        }
    }
    else if (var1 >= 0)
    {
        var4 = 0x11;
    }
    else
    {
        var4 = 0x12;
    }
    return var4;
}

int func_102()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0x4, 0, 0);
    return 0;
}

void func_103()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    if (WorkModule(0x10, 0x2000000a))
    {
        var0 = WorkModule(0x6, 0x11000002);
        func_35();
    }
    else
    {
        var1 = WorkModule(0x6, 0x1000000f);
        if (var1 == 0x58)
        {
            var0 = 0;
        }
        else if (var1 == 0x5c)
        {
            var0 = 0x1;
        }
        else if (var1 == 0x5d)
        {
            var0 = 0x2;
        }
        WorkModule(0x7, var1, 0x11000003);
        if (WorkModule(0x10, 0x20000004))
        {
            func_47(0xb);
        }
        else
        {
            func_35();
        }
    }
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var2 = 0;
        var2 = !var2;
        GroundModule(0x2713, var2);
    }
    if (var0 == 0)
    {
        var3 = 0x13;
        if (WorkModule(0x10, 0x20000004))
        {
            var4 = 0x2;
        }
        else
        {
            var4 = 0x21;
        }
        var5 = 0x6;
    }
    else if (var0 == 0x1)
    {
        var3 = 0x14;
        var4 = 0x2;
        var5 = 0x9;
    }
    else if (var0 == 0x2)
    {
        var3 = 0x15;
        var4 = 0x21;
        var5 = 0xa;
    }
    func_24(var3, 0, 1.0f);
    func_73(var4, 0x1);
    BattleObject(0x3f0, var5, WorkModule(0x10, 0x2000000a));
    callFunc3(func_104);
}

void func_104()
{
    if (func_72(0x1))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_105()
{
    
}

int func_106()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_107()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    int var6;
    var0 = WorkModule(0x10, 0x20000004);
    var1 = WorkModule(0x6, 0x1000000d);
    if (var1 == 0x2b || var1 == 0x2c)
    {
        var2 = 0x17;
        var3 = 0;
        var4 = 0xb;
    }
    else if (var1 == 0x31 || var1 == 0x32)
    {
        var2 = 0x1a;
        var3 = 0x1;
        var4 = 0xc;
    }
    else
    {
        var2 = 0x1c;
        var3 = 0x2;
        var4 = 0xd;
    }
    WorkModule(0x7, var3, 0x11000004);
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var5 = 0;
        var5 = !var5;
        GroundModule(0x2713, var5);
    }
    if (var0 == 0 || var3 == 0)
    {
        func_47(0x1);
    }
    if (var0 == 0x1 && (var3 == 0 || var3 == 0x2))
    {
        var6 = 0x2;
    }
    else
    {
        var6 = 0x21;
    }
    func_24(var2, 0, 1.0f);
    KineticModule(0, var6);
    BattleObject(0x3f0, var4, 0);
    callFunc3(func_108);
}

void func_108()
{
    if (WorkModule(0x6, 0x11000004) == 0)
    {
        func_47(0x1);
    }
    if (WorkModule(0x10, 0x21000002))
    {
        func_18(0xd, 0);
        return 0x1;
    }
    if (func_74())
    {
        return 0x1;
    }
}

void func_109()
{
    if (global6 == 0xd || global6 == 0xe)
    {
        WorkModule(0, MotionModuleF(0x1) + 0, 0x1000001);
    }
}

int func_110()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0x10, 0xe, 0);
    return 0;
}

void func_111()
{
    int var0;
    int var1;
    int var2;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    var1 = WorkModule(0x6, 0x11000004);
    if (var1 == 0)
    {
        var2 = 0x19;
    }
    else if (var1 == 0x1)
    {
        var2 = 0x1b;
    }
    else
    {
        var2 = 0x1d;
    }
    func_24(var2, 0, 1.0f);
    callFunc3(func_112);
}

void func_112()
{
    if (WorkModule(0x6, 0x11000004) == 0)
    {
        func_47(0x1);
    }
    if (func_74())
    {
        return 0x1;
    }
}

void func_113()
{
    
}

int func_114()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0x10, 0xe, 0);
    return 0;
}

void func_115()
{
    int var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    var0 = WorkModule(0x10, 0x20000004);
    if (var0 == 0)
    {
        var1 = 0;
        var1 = !var1;
        GroundModule(0x2713, var1);
    }
    AttackModule(0x2728, WorkModuleF(0, 0x1000002));
    AttackModule(0x272e, WorkModuleF(0, 0x1000003));
    var2 = WorkModule(0x6, 0x1000000f);
    if (var2 == 0x5e)
    {
        var3 = 0x16;
    }
    else if (var2 == 0x61)
    {
        var3 = 0x18;
    }
    else if (var2 == 0x5f)
    {
        var3 = 0x17;
    }
    else if (var2 == 0x63)
    {
        var3 = 0x1a;
    }
    else
    {
        var3 = 0x1c;
    }
    var4 = WorkModule(0x6, 0x11000004);
    if (var0 && (var4 == 0 || var4 == 0x2))
    {
        var5 = 0x2;
    }
    else
    {
        var5 = 0x21;
    }
    func_28(var3, WorkModuleF(0, 0x1000001), 1.0f);
    KineticModule(0, var5);
    WorkModule(0x7, var2, 0x11000003);
    callFunc3(func_116);
}

void func_116()
{
    if (func_72(0x1))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_117()
{
    AttackModule(0x272e, 1.0f);
}

int func_118()
{
    if (WorkModule(0x10, 0x20000016))
    {
        func_18(0x3, 0);
        return 0x1;
    }
    return 0;
}

int func_119()
{
    if (StopModule(0) == 0x1 || WorkModule(0x6, 0x11000004) > 0)
    {
        return 0x1;
    }
    return 0;
}

void func_120(int arg0, int arg1)
{
    float var2;
    float var3;
    float var4;
    var2 = 1.0f;
    if (arg1 == 0x1)
    {
        var3 = DamageModuleF(0x1);
        if (var3 > 0)
        {
            var4 = (float)MotionModule(0, arg0);
            var2 = var4 / var3;
        }
    }
    func_24(arg0, 0, var2);
}

int func_121()
{
    if (!func_119() && global18 == 0)
    {
        if (func_118() == 0x1)
        {
            return 0x1;
        }
        func_18(0x15, 0);
        return 0x1;
    }
    return 0;
}

void func_122()
{
    int var0;
    float var1;
    float var2;
    int var3;
    var0 = (int)DamageModuleF(0x1);
    var1 = DamageModuleF(0x2);
    var2 = DamageModuleF(0x3);
    var3 = StatusModule(0);
    if (var3 != 0x12 && var3 != 0x13)
    {
        if (var0 > 0)
        {
            WorkModule(0x2711, 0x21000002);
            WorkModule(0x7, var0, 0x10000011);
        }
        else
        {
            WorkModule(0x2710, 0x21000002);
            WorkModule(0x7, 0, 0x10000011);
        }
    }
}

int func_123()
{
    int var0;
    float var1;
    float var2;
    var0 = StopModule(0x1) || SlowModule(0x2);
    if (var0 == 0)
    {
        if (func_119() == 0)
        {
            if (WorkModule(0x10, 0x21000006) == 0)
            {
                var1 = KineticModuleF(0xb, 0);
                var2 = (float)WorkModule(0x6, 0x11000003);
                if (var1 < -1.0f || var2 >= (float)0x3)
                {
                    if (func_121())
                    {
                        return 0x1;
                    }
                    WorkModule(0x2710, 0x21000006);
                }
            }
            else if (func_121())
            {
                return 0x1;
            }
        }
    }
    return 0;
}

int func_124()
{
    float var0;
    float var1;
    float var2;
    if ((global18 == 0x2 || global4 == 0xf) && WorkModule(0x6, 0x10000012) <= 0xf && WorkModule(0x6, 0x11000006) <= 0)
    {
        var0 = KineticModuleF(0xa, 0);
        var1 = KineticModuleF(0xb, 0);
        var2 = 1.0f;
        if (GroundModule(0x2722, 0x2) == 0x1 && -var0 > var2 && WorkModule(0x6, 0x11000005) != 0x2)
        {
            WorkModule(0x7, 0x2, 0x11000005);
            func_18(0x12, 0);
            return 0x1;
        }
        if (GroundModule(0x2722, 0x4) == 0x1 && var0 > var2 && WorkModule(0x6, 0x11000005) != 0x1)
        {
            WorkModule(0x7, 0x1, 0x11000005);
            func_18(0x12, 0);
            return 0x1;
        }
        if (global4 != 0xf && global4 != 0x13)
        {
            if (GroundModule(0x2722, 0x1) == 0x1 && var1 > var2 && WorkModule(0x6, 0x11000005) != 0x1)
            {
                WorkModule(0x7, 0x3, 0x11000005);
                func_18(0x13, 0);
                return 0x1;
            }
        }
    }
    return 0;
}

void func_125()
{
    int var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    var0 = GroundModule(0xa);
    if (var0 != 0)
    {
        if (var0 & 0x8)
        {
            var1 = GroundModuleF(0x3, 0x8);
            var2 = GroundModuleF(0x4, 0x8);
            var3 = GroundModuleF(0x5, 0x8);
            var4 = GroundModuleF(0x6, 0x8);
        }
        else if (var0 & 0x1)
        {
            var1 = GroundModuleF(0x3, 0x1);
            var2 = GroundModuleF(0x4, 0x1);
            var3 = GroundModuleF(0x5, 0x1);
            var4 = GroundModuleF(0x6, 0x1);
        }
        else if (var0 & 0x2)
        {
            var1 = GroundModuleF(0x3, 0x2);
            var2 = GroundModuleF(0x4, 0x2);
            var3 = GroundModuleF(0x5, 0x2);
            var4 = GroundModuleF(0x6, 0x2);
        }
        else if (var0 & 0x4)
        {
            var1 = GroundModuleF(0x3, 0x4);
            var2 = GroundModuleF(0x4, 0x4);
            var3 = GroundModuleF(0x5, 0x4);
            var4 = GroundModuleF(0x6, 0x4);
        }
        var5 = MathF(0x1, -var3, var4);
        EffectModule(0x3, 0x1000008, var1, var2, 0, 0, 0, var5, 1.0f, 0, 0xffffffff);
    }
}

void func_126()
{
    WorkModule(0, PostureModuleF(0x1) + 0, 0x1000001);
    WorkModule(0, PostureModuleF(0x2) + 0, 0x1000002);
}

void func_127()
{
    float var0;
    int var1;
    int var2;
    int var3;
    int var4;
    int var5;
    float var6;
    int var7;
    float var8;
    float var9;
    float var10;
    var0 = KineticModuleF(0x3, 0);
    var1 = WorkModule(0x6, 0x10000014);
    var2 = 0;
    if (var1 != WorkModule(0x6, 0x11000008))
    {
        var2 = 0x1;
    }
    var3 = StopModule(0x1) || SlowModule(0x2);
    var4 = 0;
    if (var3 == 0 && var0 >= WorkModuleF(0, 0x2000107))
    {
        if (WorkModule(0x10, 0x21000007) == 0)
        {
            var5 = WorkModule(0x6, 0x11000007);
            var6 = MathF(0x3, PostureModuleF(0x1) - WorkModuleF(0, 0x1000001), PostureModuleF(0x2) - WorkModuleF(0, 0x1000002), 0);
            if (var5 >= WorkModule(0x6, 0x12000108) && var6 >= WorkModuleF(0, 0x2000109))
            {
                var4 = 0x1;
                WorkModule(0x2710, 0x21000007);
            }
        }
        else
        {
            var4 = 0x1;
        }
        if (var4 == 0x1 && WorkModule(0x10, 0x20000016) == 0)
        {
            var4 = 0;
        }
        WorkModule(0x9, 0x11000007);
    }
    else
    {
        WorkModule(0x7, 0, 0x11000007);
    }
    var7 = WorkModule(0x6, 0x11000009);
    if (var4 == 0)
    {
        if (var7 != 0)
        {
            EffectModule(0x6, var7, 0x12);
            var7 = 0;
        }
    }
    else
    {
        if (var7 != 0 && var2 == 0x1)
        {
            EffectModule(0x6, var7, 0);
            var7 = 0;
        }
        if (var7 == 0)
        {
            var7 = 0;                   // effects pass: Luma's flyroll aura (0x3270013) taken out
        }
    }
    WorkModule(0x7, var7, 0x11000009);
    if (var7 != 0)
    {
        var8 = KineticModuleF(0, 0xffffffff);
        var9 = KineticModuleF(0x1, 0xffffffff);
        var10 = MathF(0x1, var9, var8) * (float)0xb4 / M_PI;
        if (var7 != 0)
        {
            EffectModule(0x18, var7, 0, 90.0f, var10);
        }
        WorkModule(0x7, var1, 0x11000008);
    }
    else
    {
        WorkModule(0x7, 0xffffffff, 0x11000008);
    }
}

void func_128()
{
    int var0;
    int var1;
    int var2;
    if (global4 == 0xf || global4 == 0x10)
    {
        var0 = 0x3;
        var1 = 0x1;
    }
    else
    {
        var0 = 0x4;
        var1 = 0;
    }
    var2 = DamageModule(0x7);
    if (var2 != 0x3 && var2 != 0x14)
    {
        func_120(var0, var1);
        func_122();
    }
    else
    {
        WorkModule(0x2710, 0x21000004);
        WorkModule(0x7, DamageModule(0x8), 0x11000004);
        func_120(var0, 0x1);
        if (KineticModule(0x4, 0x1))
        {
            WorkModule(0x2710, 0x21000005);
        }
        else
        {
            WorkModule(0x2711, 0x21000005);
        }
        KineticModule(0xc, 0x1);
        KineticModule(0xc, 0);
        StatusModule(0x2712, 0x1);
    }
    func_126();
}

void func_129()
{
    int var0;
    if (WorkModule(0x10, 0x21000004))
    {
        var0 = WorkModule(0x6, 0x11000004);
        if (var0 > 0)
        {
            var0--;
            WorkModule(0x7, var0, 0x11000004);
        }
        if (var0 <= 0)
        {
            WorkModule(0x2711, 0x21000004);
            KineticModule(0xb, 0);
            if (WorkModule(0x10, 0x21000005))
            {
                KineticModule(0xb, 0x1);
            }
            StatusModule(0x2712, 0);
            func_122();
        }
    }
    else
    {
        if (WorkModule(0x10, 0x21000002) == 0)
        {
            if (WorkModule(0x6, 0x10000011) <= 0)
            {
                WorkModule(0x2710, 0x21000002);
            }
        }
        WorkModule(0x9, 0x11000003);
        if (global4 == 0x11 || global4 == 0x12 || global4 == 0x13)
        {
            func_127();
        }
    }
}

void func_130()
{
    
}

void func_131()
{
    float var0;
    float var1;
    float var2;
    func_122();
    var0 = KineticModuleF(0xa, 0);
    var1 = KineticModuleF(0xb, 0);
    var2 = 0;
    if (WorkModule(0x6, 0x11000005) == 0x2)
    {
        var2 = -1.0f;
    }
    else
    {
        var2 = 1.0f;
    }
    if (PostureModuleF(0) * var2 > 0)
    {
        func_120(0x4, 0);
        PostureModule(0, var2);
        PostureModule(0x2);
    }
    else
    {
        func_120(0x4, 0);
    }
    WorkModule(0x7, 0x3, 0x11000006);
    HitModule(0x2, 0xf);
    func_125();
}

void func_132()
{
    float var0;
    func_122();
    var0 = KineticModuleF(0xa, 0);
    func_120(0x4, 0);
    WorkModule(0x7, 0x3, 0x11000006);
    WorkModule(0x7, 0, 0x10000012);
    HitModule(0x2, 0xf);
    func_125();
}

void func_133()
{
    int var0;
    func_129();
    var0 = WorkModule(0x6, 0x11000006);
    if (var0 > 0)
    {
        var0 -= 0x1;
        WorkModule(0x7, var0, 0x11000006);
    }
}

int func_134()
{
    StatusModule(0x5, 0, 0x29, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_135()
{
    if (!StopModule(0x1))
    {
        func_138();
    }
    global16 = func_138;
    callFunc3(func_136);
}

void func_136()
{
    if (WorkModule(0x10, 0x21000002) == 0x1 && MotionModule(0x2712))
    {
        if (WorkModule(0x10, 0x20000004) == 0x1 && global18 == 0x2)
        {
            func_18(0x21, 0);
            return;
        }
        if (global18 == 0)
        {
            func_45();
            return 0x1;
        }
    }
    if (func_124())
    {
        return 0x1;
    }
    if (global18 == 0x2)
    {
        func_18(0x14, 0);
        return;
    }
}

void func_137()
{
    
}

void func_138()
{
    if (WorkModule(0x10, 0x21000002) == 0x1 && WorkModule(0x10, 0x21000003) == 0)
    {
        WorkModule(0x2710, 0x21000003);
    }
}

int func_139()
{
    StatusModule(0x5, 0x2, 0x2a, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_140()
{
    if (!StopModule(0x1))
    {
        func_143();
    }
    global16 = func_143;
    callFunc3(func_141);
}

void func_141()
{
    int var0;
    if (WorkModule(0x10, 0x21000002) == 0x1 && MotionModule(0x2712) == 0x1)
    {
        if (WorkModule(0x10, 0x20000004))
        {
            var0 = 0x21;
        }
        else
        {
            var0 = 0x16;
        }
        func_18(var0, 0);
        return 0x1;
    }
    if (global18 == 0 && KineticModuleF(0x3, 0) >= 5.0f && !func_119() && WorkModule(0x10, 0x21000002) == 0x1)
    {
        func_18(0x15, 0);
        return 0x1;
    }
    if (global18 == 0 && !func_119() && WorkModule(0x10, 0x21000002) == 0x1)
    {
        if (WorkModule(0x10, 0x20000004))
        {
            var0 = 0x22;
        }
        else
        {
            var0 = 0x16;
        }
        func_18(var0, 0);
        return 0x1;
    }
}

void func_142()
{
    
}

void func_143()
{
    if (!(StopModule(0) == 0x1 || WorkModule(0x6, 0x11000004) > 0))
    {
        if (WorkModule(0x10, 0x21000002) == 0x1 && WorkModule(0x10, 0x21000003) == 0)
        {
            WorkModule(0x2710, 0x21000003);
        }
    }
}

int func_144()
{
    StatusModule(0x5, 0x2, 0x2b, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_145()
{
    callFunc3(func_146);
}

void func_146()
{
    if (MotionModule(0x2712) && WorkModule(0x10, 0x21000002))
    {
        if (func_118() == 0x1)
        {
            return 0x1;
        }
        func_18(0x14, 0);
        return 0x1;
    }
    if (func_123())
    {
        return 0x1;
    }
    if (func_124())
    {
        return 0x1;
    }
}

void func_147()
{
    
}

int func_148()
{
    StatusModule(0x5, 0x2, 0x2c, 0x5, 0, 0x1, 0x4, 0x28, 0, 0);
    return 0;
}

void func_149()
{
    WorkModule(0x9, 0x10000012);
    callFunc3(func_150);
}

void func_150()
{
    func_146();
}

void func_151()
{
    
}

int func_152()
{
    StatusModule(0x5, 0x2, 0x2d, 0x5, 0, 0x1, 0x4, 0x28, 0, 0);
    return 0;
}

void func_153()
{
    WorkModule(0x9, 0x10000012);
    callFunc3(func_154);
}

void func_154()
{
    func_146();
}

void func_155()
{
    
}

int func_156()
{
    StatusModule(0x5, 0x2, 0x28, 0x5, 0, 0x1, 0, 0, 0, 0x100);
    return 0;
}

void func_157()
{
    func_120(0x11, 0);
    callFunc3(func_158);
}

void func_158()
{
    if (global18 == 0)
    {
        func_18(0x15, 0);
        return 0x1;
    }
}

void func_159()
{
    
}

int func_160()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_161()
{
    func_24(0x5, 0, 1.0f);
    callFunc3(func_162);
}

void func_162()
{
    int var0;
    if (!GroundModule(0x2722, 0x8))
    {
        if (WorkModule(0x10, 0x20000004))
        {
            var0 = 0x21;
        }
        else
        {
            var0 = 0x16;
        }
        func_18(var0, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_163()
{
    
}

int func_164()
{
    if (WorkModule(0x10, 0x2000001a))
    {
        func_18(0x1b, 0);
        return 0x1;
    }
    if (WorkModule(0x10, 0x20000006))
    {
        func_18(0x19, 0);
        return 0x1;
    }
    if (WorkModule(0x10, 0x20000007) && WorkModule(0x10, 0x20000010))
    {
        func_18(0x1a, 0);
        return 0x1;
    }
    return 0;
}

int func_165(float arg0)
{
    if (func_164())
    {
        return 0x1;
    }
    if (WorkModuleF(0, 0x7) >= arg0)
    {
        func_18(0x16, 0);
        return 0x1;
    }
    return 0;
}

int func_166()
{
    int var0;
    var0 = WorkModule(0x6, 0x1000000d);
    if (var0 == 0x1 || var0 == 0x99 || var0 == 0x9b || var0 == 0x13 || var0 == 0x14)
    {
        return 0x26;
    }
    else if (var0 == 0x3)
    {
        return 0x28;
    }
    else if (var0 == 0x4)
    {
        return 0x29;
    }
    else if (var0 == 0x2)
    {
        return 0x27;
    }
    else if (var0 == 0x5)
    {
        return 0x2a;
    }
    else if (var0 == 0xa)
    {
        return 0x30;
    }
    else if (var0 == 0xb || var0 == 0xc)
    {
        return 0x2f;
    }
    else if (var0 == 0x16)
    {
        return 0x31;
    }
    else if (var0 == 0x17 || var0 == 0x18 || var0 == 0xa2 || var0 == 0xd9)
    {
        return 0x32;
    }
    else if (var0 == 0x35 || var0 == 0x37 || var0 == 0x39)
    {
        return 0x34;
    }
    else if (var0 == 0x10 || var0 == 0x15b)
    {
        return 0x6;
    }
    else if (var0 == 0x19)
    {
        return 0x7;
    }
    return 0xffffffff;
}

int func_167()
{
    StatusModule(0x5, 0x2, 0x23, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_168()
{
    int var0;
    var0 = 0;
    var0 = !var0;
    GroundModule(0x2713, var0);
    callFunc3(func_169);
}

void func_169()
{
    int var0;
    int var1;
    int var2;
    float var3;
    float var4;
    float var5;
    int var6;
    float var7;
    float var8;
    float var9;
    int var10;
    float var11;
    float var12;
    int var13;
    float var14;
    float var15;
    if (func_164())
    {
        return 0x1;
    }
    if (func_75())
    {
        return 0x1;
    }
    var0 = MotionModule(0x7);
    if (var0 != 0x30 || MotionModule(0x2712))
    {
        var2 = WorkModule(0x10, 0x20000010);
        if (var2)
        {
            if (WorkModule(0x10, 0x20000012))
            {
                SoundModule(0x2710, 0x4a40054);
                WorkModule(0x2711, 0x20000012);
            }
            var1 = func_166();
        }
        else
        {
            var1 = 0xffffffff;
        }
        if (var0 != var1 && (var1 == 0x31 || var1 == 0x32 || var1 == 0x7) && WorkModule(0x10, 0x20000008) == 0)
        {
            var1 = 0xffffffff;
        }
        if (var1 != 0x30 && var1 != 0x31 && var1 != 0x32 && var1 != 0x7)
        {
            var3 = PostureModuleF(0);
            var4 = WorkModuleF(0, 0x1);
            var5 = var3 * var4;
            if (var2 == 0x1 && var5 < 0)
            {
                var6 = WorkModule(0x6, 0x1000000f);
                if (var6 == 0x10)
                {
                    WorkModule(0x7, 0x2b, 0x11000002);
                    func_18(0x17, 0);
                    return 0x1;
                }
                if (var6 == 0x16)
                {
                    WorkModule(0x7, 0x2c, 0x11000002);
                    func_18(0x17, 0);
                    return 0x1;
                }
            }
            var7 = WorkModuleF(0, 0x4);
            if (var3 < 0 && var7 > 0 || var3 > 0 && var7 < 0)
            {
                var8 = WorkModuleF(0, 0x2);
                if (var4 * var8 > 0 && var5 < 0 && (var8 < -0.20000000298023224f || 0.20000000298023224f < var8))
                {
                    var9 = 1.0f;
                }
                else
                {
                    var9 = WorkModuleF(0, 0x4000014);
                }
                if (WorkModuleF(0, 0x7) > var9)
                {
                    WorkModule(0x7, 0x2d, 0x11000002);
                    func_18(0x17, 0);
                    return 0x1;
                }
            }
        }
        var10 = 0;
        if (var1 != 0xffffffff || WorkModuleF(0, 0x2) != 0 || WorkModuleF(0, 0x3) != 0)
        {
            var10 = 0x1;
        }
        else
        {
            if (WorkModule(0x10, 0x21000002))
            {
                var11 = 1.5f;
            }
            else
            {
                var11 = 5.0f;
            }
            var12 = WorkModuleF(0, 0x7);
            if (var12 > var11)
            {
                var10 = 0x1;
            }
        }
        if (var10 == 0x1)
        {
            var13 = 0;
            if (var1 == 0xffffffff || var1 == 0x2f)
            {
                if (var0 == 0x2f || var0 == 0x2e)
                {
                    var9 = 0.10000000149011612f;
                }
                else
                {
                    var9 = 0.5f;
                }
                var14 = WorkModuleF(0, 0x5);
                if (var14 < -var9)
                {
                    var1 = 0x2e;
                }
                else if (var14 > var9 && var1 == 0x2f)
                {
                    
                }
                else
                {
                    var7 = WorkModuleF(0, 0x4);
                    if (var9 != 0.5f && -var9 < var7 && var7 < var9)
                    {
                        var1 = var0;
                    }
                    else
                    {
                        var15 = KineticModuleF(0x3, 0);
                        if (var15 <= WorkModuleF(0, 0x4000013))
                        {
                            var1 = 0x26;
                        }
                        else
                        {
                            var1 = 0x29;
                        }
                    }
                }
            }
            else if (var0 == var1 && WorkModule(0x10, 0x20000008) && MotionModule(0x24) == 0)
            {
                var13 = 0x1;
            }
            if (var0 != var1 || var13 == 0x1)
            {
                if (var0 == 0x26 && var1 == 0x29 || var0 == 0x29 && var1 == 0x26)
                {
                    func_25(var1);
                }
                else
                {
                    func_24(var1, 0, 1.0f);
                }
            }
            WorkModule(0x2710, 0x21000002);
        }
        else
        {
            if (PostureModuleF(0) != WorkModuleF(0, 0x1))
            {
                WorkModule(0x7, 0x2d, 0x11000002);
                func_18(0x17, 0);
                return 0x1;
            }
            if (WorkModule(0x6, 0x1000000d) == 0x1c)
            {
                func_18(0x18, 0);
                return 0x1;
            }
            if (WorkModule(0x10, 0x21000002) || StatusModule(0x6))
            {
                if (var0 == 0x2b || var0 == 0x2c || var0 == 0x2d)
                {
                    var0 = 0x25;
                }
                else
                {
                    var0 = 0x24;
                }
                func_24(var0, 0, 1.0f);
                WorkModule(0x2711, 0x21000002);
            }
            else if (MotionModule(0x2712))
            {
                func_24(0x24, 0, 1.0f);
            }
        }
    }
}

void func_170()
{
    
}

int func_171()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0x4, 0, 0);
    return 0;
}

void func_172()
{
    int var0;
    int var1;
    int var2;
    var0 = 0;
    var0 = !var0;
    GroundModule(0x2713, var0);
    if (WorkModule(0x10, 0x2000000c))
    {
        var1 = 0x2d;
    }
    else
    {
        var1 = WorkModule(0x6, 0x11000002);
    }
    if (var1 != 0x2d)
    {
        var2 = 0x22;
    }
    else
    {
        var2 = 0x23;
    }
    func_24(var1, 0, 1.0f);
    KineticModule(0, var2);
    callFunc3(func_173);
}

void func_173()
{
    if (func_164())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_174()
{
    func_46();
}

int func_175()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_176()
{
    func_24(0x33, 0, 1.0f);
    callFunc3(func_177);
}

void func_177()
{
    if (WorkModule(0x6, 0x1000000d) != 0x1c)
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_178()
{
    
}

int func_179()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_180()
{
    func_24(0x3b, 0, 1.0f);
    callFunc3(func_181);
}

void func_181()
{
    if (func_75())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_182()
{
    
}

int func_183()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_184()
{
    int var0;
    if (WorkModule(0x10, 0x20000007))
    {
        var0 = 0x23;
        if (WorkModule(0x10, 0x20000007) && WorkModule(0x10, 0x20000010))
        {
            WorkModule(0x2710, 0x21000000);
        }
    }
    else
    {
        var0 = 0x2;
    }
    KineticModule(0, var0);
    func_24(0x3c, 0, 1.0f);
    callFunc3(func_185);
}

void func_185()
{
    if (func_75())
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_186()
{
    
}

int func_187()
{
    StatusModule(0x5, 0x2, 0x2, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_188()
{
    int var0;
    int var1;
    var1 = WorkModule(0x6, 0x1000000f);
    if (var1 == 0x1a7)
    {
        var0 = 0x35;
    }
    else if (var1 == 0x1a8)
    {
        var0 = 0x36;
    }
    else if (var1 == 0x1a9)
    {
        var0 = 0x37;
    }
    else if (var1 == 0x1aa)
    {
        var0 = 0x38;
    }
    else if (var1 == 0x1ab)
    {
        var0 = 0x39;
    }
    else
    {
        var0 = 0x3a;
    }
    func_24(var0, 0, 1.0f);
    callFunc3(func_189);
}

void func_189()
{
    if (MotionModule(0x2712))
    {
        func_18(0x16, 0);
        return 0x1;
    }
}

void func_190()
{
    
}

int func_191(int arg0, int arg1, int arg2, int arg3)
{
    int var4;
    if (!WorkModule(0x10, 0x20000004))
    {
        func_18(0x16, 0);
        return 0x1;
    }
    if (func_75())
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        if (arg0 == 0x1)
        {
            var4 = WorkModule(0x6, 0x1000000d);
            if (var4 == 0x1c)
            {
                if (global4 != 0x24 && global6 != 0x24)
                {
                    func_18(0x24, 0);
                    return 0x1;
                }
            }
            else if (WorkModule(0x10, 0x2000001a))
            {
                func_18(0x27, 0);
                return 0x1;
            }
            else if (WorkModule(0x10, 0x20000006))
            {
                if (global4 != 0x25 && global6 != 0x25)
                {
                    func_18(0x25, 0);
                    return 0x1;
                }
            }
        }
    }
    else if (global18 == 0x2)
    {
        if (arg1 == 0x1)
        {
            func_18(0x21, 0);
            return 0x1;
        }
    }
    if (arg2 || arg3)
    {
        return func_193(arg2);
    }
    return 0;
}

int func_192(int arg0)
{
    float var1;
    int var2;
    float var3;
    float var4;
    if (!WorkModule(0x10, 0x2000000d))
    {
        var1 = WorkModuleF(0, 0x4000019);
        if (WorkModule(0x10, 0x2000000f) == 0 && WorkModule(0x6, 0x10000013) < WorkModule(0x6, 0x14000026))
        {
            if (WorkModuleF(0, 0x5) >= var1)
            {
                return 0x20;
            }
            else
            {
                var2 = WorkModule(0x6, 0x1000000c);
                if (0 < var2 && var2 <= WorkModule(0x6, 0x1400001d))
                {
                    return 0x20;
                }
            }
        }
        if (global18 == 0)
        {
            if (GroundModule(0x2715) && WorkModuleF(0, 0x5) <= -var1 && WorkModuleF(0, 0x3) <= 0)
            {
                return 0x21;
            }
        }
    }
    if (global18 == 0 && arg0)
    {
        var3 = WorkModuleF(0, 0x4);
        if (-2.0f < var3 && var3 < 2.0f)
        {
            if (global4 != 0x1c)
            {
                return 0x1c;
            }
        }
        else
        {
            var4 = PostureModuleF(0);
            if (var3 > 0 && var4 < 0 || var3 < 0 && var4 > 0)
            {
                return 0x23;
            }
            if (global4 != 0x1d)
            {
                return 0x1d;
            }
        }
    }
    return 0xffffffff;
}

int func_193(int arg0)
{
    int var1;
    var1 = func_192(arg0);
    if (var1 != 0xffffffff)
    {
        func_18(var1, 0);
        return 0x1;
    }
    return 0;
}

int func_194()
{
    if (func_191(0x1, 0, 0, 0))
    {
        return 0x1;
    }
    return 0;
}

int func_195()
{
    int var0;
    if (global18 == 0x2)
    {
        StatusModule(0x2711, 0x21);
        return 0x1;
    }
    if (WorkModule(0x10, 0x2000000b))
    {
        var0 = func_192(!WorkModule(0x10, 0x21000001));
        if (global5 != var0 && var0 != 0xffffffff && var0 != 0x1c)
        {
            StatusModule(0x2711, var0);
            return 0x1;
        }
    }
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0x2, 0, 0, 0);
    return 0;
}

void func_196()
{
    int var0;
    int var1;
    var0 = 0x1;
    var0 = !var0;
    GroundModule(0x2713, var0);
    WorkModule(0x7, 0, 0x10000013);
    WorkModule(0x2711, 0x2000000e);
    var1 = MotionModule(0x7);
    if (var1 == 0x43 || var1 == 0x44)
    {
        var1 = 0x3e;
    }
    else
    {
        var1 = 0x3d;
    }
    func_24(var1, 0, 1.0f);
    if (WorkModule(0x10, 0x21000001))
    {
        WorkModule(0x7, WorkModule(0x6, 0x14000033), 0x11000003);
        WorkModule(0, WorkModuleF(0, 0x7) + 0, 0x1000001);
    }
    if (!StopModule(0x1))
    {
        func_198();
    }
    global16 = func_198;
    callFunc3(func_197);
}

void func_197()
{
    int var0;
    int var1;
    int var2;
    float var3;
    if (WorkModule(0x10, 0x2000000b) || WorkModule(0x10, 0x2000000e))
    {
        var0 = 0x1;
    }
    else
    {
        var0 = 0;
    }
    var1 = var0;
    if (WorkModule(0x10, 0x21000001))
    {
        var2 = WorkModule(0x6, 0x11000003);
        var3 = func_15(WorkModuleF(0, 0x1000001) - WorkModuleF(0, 0x7));
        if (var2 <= 0 || var3 > WorkModuleF(0, 0x1000001))
        {
            WorkModule(0x2711, 0x21000001);
        }
        else if (PostureModuleF(0) * WorkModuleF(0, 0x4) > 0)
        {
            var0 = 0;
        }
    }
    if (func_191(0x1, 0x1, var0, var1))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (BattleObject(0x3ee))
        {
            return 0;
        }
        else
        {
            func_24(0x3d, 0, 1.0f);
        }
    }
}

void func_198()
{
    WorkModule(0xa, 0x11000003);
}

void func_199()
{
    
}

int func_200()
{
    StatusModule(0x5, 0, 0xffffffff, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_201()
{
    WorkModule(0x7, 0, 0x10000013);
    KineticModule(0, 0x26);
    KineticModule(0x8, 0x1, 1.0f, 0, 1.0f);
    KineticModule(0xc, 0x1);
    callFunc3(func_202);
}

void func_202()
{
    int var0;
    int var1;
    int var2;
    float var3;
    float var4;
    float var5;
    float var6;
    if (global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0)
    {
        if (global18 == 0x2)
        {
            GroundModule(0x2710, 0x5);
            KineticModule(0xb, 0x1);
            WorkModule(0x7, WorkModule(0x6, 0x1400002f), 0x11000003);
        }
        else
        {
            GroundModule(0x2710, 0x1);
            KineticModule(0x8, 0x1, 1.0f, 0, 1.0f);
            KineticModule(0xc, 0x1);
        }
    }
    var0 = 0x1;
    if (global18 == 0x2)
    {
        var1 = WorkModule(0x6, 0x11000003);
        if (var1 > 0)
        {
            var1 = var1 - 0x1;
            WorkModule(0x7, var1, 0x11000003);
            var0 = 0;
        }
    }
    if (func_191(0x1, var0, 0, 0))
    {
        return 0x1;
    }
    if (func_193(0x1))
    {
        return 0x1;
    }
    var2 = MotionModule(0x7);
    var3 = KineticModuleF(0xa, 0);
    var4 = func_15(var3);
    var5 = KineticModuleF(0x6, 0);
    if (var4 / var5 > 0.5f)
    {
        var6 = KineticModuleF(0xa, 0x3);
        if (var6 < -0.0010000000474974513f || 0.0010000000474974513f < var6)
        {
            if (var3 * var6 < 0 && var4 < func_15(var6))
            {
                WorkModule(0x2710, 0x21000001);
                func_18(0x1c, 0);
                return 0x1;
            }
        }
    }
    if (func_204(var2, var4))
    {
        return 0x1;
    }
    func_205(var4, var2);
}

void func_203()
{
    
}

int func_204(int arg0, float arg1)
{
    int var2;
    float var3;
    int var4;
    float var5;
    float var6;
    if (arg0 == 0x3f || arg0 == 0x41)
    {
        var2 = 0xffffffff;
        if (arg1 >= WorkModuleF(0, 0x4000024))
        {
            if (arg0 == 0x41)
            {
                var2 = 0x42;
            }
            else
            {
                var2 = 0x40;
            }
        }
        var3 = WorkModuleF(0, 0x4000025);
        var4 = (int)(arg1 / var3);
        var5 = (float)var4;
        var6 = var5 * (arg1 - var3 + arg1 - var3 * var5) * 0.5f;
        if (func_15(WorkModuleF(0, 0x4)) <= var6)
        {
            WorkModule(0x7, var4 + 0x1, 0x11000004);
            WorkModule(0x7, var2, 0x11000005);
            func_18(0x1e, 0);
            return 0x1;
        }
    }
    return 0;
}

void func_205(float arg0, int arg1)
{
    int var2;
    if (arg0 >= WorkModuleF(0, 0x400001e))
    {
        var2 = 0x41;
    }
    else
    {
        var2 = 0x3f;
    }
    if (arg1 != var2)
    {
        if (arg1 == 0x3f && var2 == 0x41 || arg1 == 0x41 && var2 == 0x3f)
        {
            func_25(var2);
        }
        else
        {
            func_24(var2, 0, 1.0f);
        }
    }
}

int func_206()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_207()
{
    int var0;
    WorkModule(0x7, 0, 0x10000013);
    if (MotionModule(0x7) == 0x41)
    {
        var0 = 0x44;
    }
    else
    {
        var0 = 0x43;
    }
    func_24(var0, 0, 1.0f);
    callFunc3(func_208);
}

void func_208()
{
    int var0;
    if (func_191(0, 0x1, 0, 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        if (WorkModule(0x10, 0x2000000e))
        {
            var0 = 0x1d;
        }
        else
        {
            var0 = 0x1c;
        }
        func_18(var0, 0);
        return 0x1;
    }
}

void func_209()
{
    func_46();
}

int func_210()
{
    StatusModule(0x5, 0, 0x25, 0x2, 0, 0x1, 0, 0x70, 0, 0);
    return 0;
}

void func_211()
{
    int var0;
    float var1;
    float var2;
    float var3;
    var0 = WorkModule(0x6, 0x11000005);
    if (var0 != 0xffffffff)
    {
        var1 = (float)WorkModule(0x6, 0x11000004);
        var2 = (float)MotionModule(0, var0);
        var3 = var2 / var1;
        func_24(var0, 0, var3);
    }
    if (!StopModule(0x1))
    {
        func_213();
    }
    global16 = func_213;
    callFunc3(func_212);
}

void func_212()
{
    float var0;
    var0 = KineticModuleF(0xa, 0x3);
    if (var0 < -0.0010000000474974513f || 0.0010000000474974513f < var0)
    {
        WorkModule(0x2710, 0x21000001);
    }
    if (WorkModule(0x6, 0x11000004) <= 0)
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_213()
{
    if (StatusModule(0x6) == 0)
    {
        WorkModule(0xa, 0x11000004);
    }
}

void func_214()
{
    
}

int func_215()
{
    StatusModule(0x5, 0xffffffff, 0x25, 0x7, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_216()
{
    float var0;
    float var1;
    var0 = WorkModuleF(0, 0x4);
    if (-5.0f > var0 || var0 > 5.0f)
    {
        if (var0 < 0)
        {
            var1 = -1.0f;
        }
        else
        {
            var1 = 1.0f;
        }
        WorkModule(0, var1 + 0, 0x1000001);
        func_47(0x1000001);
    }
    func_24(0x47, 0, 1.0f);
    callFunc3(func_217);
}

void func_217()
{
    if (MotionModule(0x2712))
    {
        func_18(0x1f, 0);
        return 0x1;
    }
}

void func_218()
{
    
}

int func_219()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_220()
{
    KineticModule(0, 0x27);
    func_24(0x46, 0, 1.0f);
    callFunc3(func_221);
}

void func_221()
{
    if (func_191(0x1, 0, 0x1, 0x1))
    {
        return 0x1;
    }
    if (global18 == 0)
    {
        func_18(0x22, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x21, 0);
        return 0x1;
    }
}

void func_222()
{
    
}

int func_223()
{
    StatusModule(0x5, 0x2, 0x28, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_224()
{
    int var0;
    if (global5 == 0x2f)
    {
        var0 = 0x6;
    }
    else
    {
        var0 = 0x45;
    }
    func_24(var0, 0, 1.0f);
    callFunc3(func_225);
}

void func_225()
{
    if (func_191(0x1, 0, 0x1, 0x1))
    {
        return 0x1;
    }
    if (StatusModule(0x6) == 0 && global18 == 0)
    {
        func_18(0x22, 0);
        return 0x1;
    }
}

void func_226()
{
    
}

int func_227()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_228()
{
    int var0;
    if (MotionModule(0x7) == 0x6)
    {
        var0 = 0x7;
    }
    else
    {
        var0 = 0x48;
    }
    func_24(var0, 0, 1.0f);
    callFunc3(func_229);
}

void func_229()
{
    if (global18 == 0x2)
    {
        func_18(0x21, 0);
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_230()
{
    
}

int func_231()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_232()
{
    func_24(0x49, 0, 1.0f);
    callFunc3(func_233);
}

void func_233()
{
    if (func_191(0, 0x1, 0, 0))
    {
        return 0x1;
    }
    if (WorkModule(0x6, 0x1000000d) != 0x1c)
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_234()
{
    
}

int func_235()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_236()
{
    func_24(0x50, 0, 1.0f);
    callFunc3(func_237);
}

void func_237()
{
    if (func_191(0, 0x1, 0, 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_238()
{
    
}

int func_239()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_240()
{
    func_24(0x51, 0, 1.0f);
    callFunc3(func_241);
}

void func_241()
{
    if (func_191(0, 0x1, 0, 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_242()
{
    
}

int func_243()
{
    StatusModule(0x5, 0, 0x2, 0x1, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_244()
{
    int var0;
    int var1;
    var1 = WorkModule(0x6, 0x1000000f);
    if (var1 == 0x1a7)
    {
        var0 = 0x4a;
    }
    else if (var1 == 0x1a8)
    {
        var0 = 0x4b;
    }
    else if (var1 == 0x1a9)
    {
        var0 = 0x4c;
    }
    else if (var1 == 0x1aa)
    {
        var0 = 0x4d;
    }
    else if (var1 == 0x1ab)
    {
        var0 = 0x4e;
    }
    else
    {
        var0 = 0x4f;
    }
    func_24(var0, 0, 1.0f);
    callFunc3(func_245);
}

void func_245()
{
    if (func_191(0, 0x1, 0, 0))
    {
        return 0x1;
    }
    if (MotionModule(0x2712))
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_246()
{
    
}

int func_247()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_248()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0x23;
    }
    else
    {
        var0 = 0x2;
    }
    KineticModule(0, var0);
    func_24(0x52 + WorkModule(0x6, 0x10000007), 0, 1.0f);
    callFunc3(func_249);
}

void func_249()
{
    func_47(0x1);
}

void func_250()
{
    
}

int func_251()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0x1, 0, 0, 0x6, 0);
    return 0;
}

void func_252()
{
    func_24(0x56 + WorkModule(0x6, 0x10000007), 0, WorkModuleF(0, 0x1000002));
    callFunc3(func_253);
}

void func_253()
{
    func_47(0x1);
}

void func_254()
{
    
}

int func_255()
{
    StatusModule(0x5, 0x2, 0x2f, 0x5, 0, 0, 0, 0, 0x6, 0);
    return 0;
}

void func_256()
{
    float var0;
    float var1;
    float var2;
    float var3;
    float var4;
    float var5;
    float var6;
    int var7;
    var0 = WorkModuleF(0, 0x1000001);
    var1 = WorkModuleF(0, 0x500000b);
    var2 = WorkModuleF(0, 0x500000c);
    AttackModule(0x2728, var1 + (var2 - var1) * var0);
    var3 = WorkModuleF(0, 0x500000d);
    var4 = WorkModuleF(0, 0x500000e);
    AttackModule(0x272e, var3 + (var4 - var3) * var0);
    var5 = WorkModuleF(0, 0x5000005);
    var6 = WorkModuleF(0, 0x5000006);
    var7 = (int)(var5 + (var6 - var5) * var0);
    WorkModule(0x7, var7, 0x10000004);
    WorkModule(0x7, var7, 0x10000003);
    PostureModule(0, WorkModuleF(0, 0x8));
    PostureModule(0x2);
    if (var0 >= 1.0f)
    {
        HitModule(0x2710, 0x1);
    }
    BattleObject(0x3f0, 0x19, 0);
    func_24(0x5a + WorkModule(0x6, 0x10000007), 0, 1.0f);
    if (!StopModule(0x1))
    {
        func_258();
    }
    global16 = func_258;
    WorkModule(0x2710, 0x20000004);
    WorkModule(0x2710, 0x2000000b);
    WorkModule(0x7, 0, 0x10000013);
    WorkModule(0x2711, 0x2000000f);
    WorkModule(0x2711, 0x2000000d);
    callFunc3(func_257);
}

void func_257()
{
    int var0;
    int var1;
    int var2;
    float var3;
    float var4;
    float var5;
    float var6;
    var0 = 0;
    var1 = WorkModule(0x6, 0x10000004);
    if (var1 <= 0)
    {
        var0 = 0x1;
    }
    if (WorkModule(0x6, 0x10000003) - var1 >= WorkModule(0x6, 0x1500000f))
    {
        var2 = GroundModule(0xa);
        if (var2 != 0)
        {
            var3 = WorkModuleF(0, 0x5000010);
            var4 = PostureModuleF(0);
            if (var2 & 0x2 && func_260(0x2, var3, var4) || var2 & 0x4 && func_260(0x4, var3, var4) || var2 & 0x8 && func_260(0x8, var3, var4) || var2 & 0x1 && func_260(0x1, var3, var4) || var2 & 0x10 && func_260(0x10, var3, var4) || var2 & 0x20 && func_260(0x20, var3, var4) || var2 & 0x40 && func_260(0x40, var3, var4) || var2 & 0x80 && func_260(0x80, var3, var4))
            {
                WorkModule(0x2710, 0x21000002);
                var0 = 0x1;
            }
        }
    }
    if (WorkModule(0x10, 0x21000002))
    {
        BattleObject(0x3ec);
        WorkModule(0x2711, 0x21000002);
    }
    if (var0)
    {
        func_18(0x2b, 0);
        return 0x1;
    }
    if (WorkModule(0x10, 0x21000003))
    {
        WorkModule(0x2711, 0x21000003);
        var5 = WorkModuleF(0, 0x5000011);
        KineticModule(0x1, var5, var5, var5);
        var6 = WorkModuleF(0, 0x5000012);
        AttackModule(0x2728, AttackModuleF(0x2) * var6);
    }
}

void func_258()
{
    WorkModule(0xa, 0x10000004);
}

void func_259()
{
    AttackModule(0x272e, 1.0f);
}

int func_260(int arg0, float arg1, float arg2)
{
    float var3;
    float var4;
    float var5;
    var3 = GroundModuleF(0x5, arg0);
    var4 = GroundModuleF(0x6, arg0);
    var5 = MathF(0x1, var3, var4) * (float)0xb4 / M_PI * arg2 * -1.0f;
    if (var5 <= arg1 + 0.5f)
    {
        return 0;
    }
    return 0x1;
}

int func_261()
{
    StatusModule(0x5, 0x2, 0xffffffff, 0x5, 0, 0, 0, 0, 0x6, 0);
    return 0;
}

void func_262()
{
    func_24(0x5e + WorkModule(0x6, 0x10000007), 0, 1.0f);
    callFunc3(func_263);
}

void func_263()
{
    if (MotionModule(0x2712))
    {
        func_18(0x1c, 0);
        return 0x1;
    }
}

void func_264()
{
    
}

int func_265()
{
    StatusModule(0x5, 0xffffffff, 0x2, 0x7, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_266()
{
    float var0;
    func_24(0x62 + WorkModule(0x6, 0x10000008), 0, 1.0f);
    var0 = WorkModuleF(0, 0x8);
    if (var0 != 0)
    {
        if (var0 < 0)
        {
            var0 = -1.0f;
        }
        else if (var0 > 0)
        {
            var0 = 1.0f;
        }
        PostureModule(0, var0);
        PostureModule(0x2);
    }
    WorkModule(0x7, randi(0, 0x2), 0x11000003);
    WorkModule(0x7, 0, 0x11000005);
    if (ArticleModule(0x1, 0) >= WorkModule(0x6, 0x16000002))
    {
        WorkModule(0x2710, 0x21000004);
    }
    BattleObject(0x3f0, 0x41, 0);
    callFunc3(func_267);
}

void func_267()
{
    int var0;
    if (WorkModule(0x6, 0x1000000d) == 0x153 && !WorkModule(0x10, 0x21000005))
    {
        func_47(0x1);
    }
    var0 = MotionModule(0x2712);
    if (WorkModule(0x6, 0x10000008) != 0)
    {
        if (WorkModule(0x10, 0x21000002) == 0x1 && WorkModule(0x10, 0x21000004) == 0)
        {
            if (WorkModule(0x6, 0x11000004) < 0x3)
            {
                WorkModule(0xa, 0x11000005);
                if (WorkModule(0x6, 0x11000005) <= 0)
                {
                    ArticleModule(0x2718, 0);
                    WorkModule(0x9, 0x11000004);
                    WorkModule(0x7, WorkModule(0x6, 0x16000000), 0x11000005);
                }
            }
        }
        if (WorkModule(0x10, 0x21000003))
        {
            var0 = 0x1;
        }
    }
    if (var0)
    {
        func_45();
        return 0x1;
    }
}

void func_268()
{
    
}

int func_269()
{
    StatusModule(0x5, 0x2, 0x21, 0x5, 0, 0x1, 0, 0x74, 0x1e, 0);
    return 0;
}

void func_270()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    func_47(0x8);
    func_24(0x66 + WorkModule(0x6, 0x10000009), 0, 1.0f);
    WorkModule(0x7, 0xffffffff, 0x11000004);
    BattleObject(0x3f0, 0x42, 0);
    callFunc3(func_271);
}

void func_271()
{
    if (MotionModule(0x2712))
    {
        func_18(0x2e, 0);
        return 0x1;
    }
}

void func_272()
{
    
}

int func_273()
{
    StatusModule(0x5, 0x2, 0x30, 0x5, 0, 0x1, 0, 0x74, 0x1e, 0);
    return 0;
}

void func_274()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    func_24(0x6a + WorkModule(0x6, 0x10000009), 0, 1.0f);
    callFunc3(func_275);
}

void func_275()
{
    int var0;
    if (MotionModule(0x2712))
    {
        func_18(0x2f, 0);
        return 0x1;
    }
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        if (WorkModule(0x6, 0x11000005) == 0x15a)
        {
            var0 = WorkModule(0x6, 0x11000004);
            if (var0 <= WorkModule(0x6, 0x11000003))
            {
                func_18(0x16, 0);
                return 0x1;
            }
        }
        WorkModule(0x9, 0x11000003);
    }
}

void func_276()
{
    PostureModule(0x4, 0, 0, 0);
}

int func_277()
{
    StatusModule(0x5, 0x2, 0x31, 0x5, 0, 0x1, 0, 0x74, 0x1e, 0);
    return 0;
}

void func_278()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0;
        var0 = !var0;
        GroundModule(0x2713, var0);
    }
    func_24(0x6e + WorkModule(0x6, 0x10000009), 0, 1.0f);
    callFunc3(func_279);
}

void func_279()
{
    int var0;
    int var1;
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        if (WorkModule(0x6, 0x11000005) == 0x15b)
        {
            var0 = WorkModule(0x6, 0x11000004);
            if (var0 <= WorkModule(0x6, 0x11000003))
            {
                var1 = WorkModule(0x6, 0x11000006);
                if (var1 == 0x72 || var1 == 0x19)
                {
                    func_18(0x16, 0);
                    return 0x1;
                }
            }
        }
        WorkModule(0x9, 0x11000003);
    }
}

void func_280()
{
    
}

int func_281()
{
    StatusModule(0x5, 0xffffffff, 0xffffffff, 0x7, 0, 0x1, 0, 0, 0, 0);
    return 0;
}

void func_282()
{
    int var0;
    if (WorkModule(0x10, 0x20000004) == 0)
    {
        var0 = 0x23;
    }
    else
    {
        var0 = 0x2;
    }
    KineticModule(0, var0);
    func_24(0x72 + WorkModule(0x6, 0x1000000a), 0, 1.0f);
    BattleObject(0x3f0, 0x43, 0);
    callFunc3(func_283);
}

void func_283()
{
    if (WorkModule(0x10, 0x20000005))
    {
        if (WorkModule(0x10, 0x20000004))
        {
            if (func_194())
            {
                return 0x1;
            }
        }
        else if (WorkModule(0x6, 0x1000000d) != 0x155)
        {
            if (func_165(0))
            {
                return 0x1;
            }
        }
    }
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
}

void func_284()
{
    
}

int func_285()
{
    StatusModule(0x5, 0xffffffff, 0x2, 0x7, 0, 0, 0, 0, 0, 0);
    return 0;
}

void func_286()
{
    func_24(0x76, 0, 1.0f);
    BattleObject(0x3f0, 0x44, 0);
    callFunc3(func_287);
}

void func_287()
{
    if (MotionModule(0x2712))
    {
        func_45();
        return 0x1;
    }
    if (WorkModule(0x10, 0x20000004) && (global19 == 0 && global18 == 0x2 || global19 != 0 && global18 == 0))
    {
        if (global18 == 0)
        {
            GroundModule(0x2710, 0x1);
        }
        else
        {
            GroundModule(0x2710, 0x5);
        }
    }
}

void func_288()
{
    
}

// ---------------------------------------------------------------------------------------------------------------
// Yuya's Luma (weapon kind 0x1AB), phase 1: Highway Star pinned to Yuya (fighters/yuya/README.md). Every one of the
// 50 statuses is the same pinned idle (yy_pre / yy_main / yy_end, set over Rosalina's in func_44); the pin itself
// runs every frame, hitlag included, from the status system's per-frame hook (global14 = yy_pin):
// - his owner: the Yuya (kind 0x4A) that made him (VAR_26 = 1, claimed: 2), else the nearest Yuya; his slot is kept;
// - position = Yuya's + (yy_offset_fwd() along Yuya's facing, yy_offset_up()), Yuya's facing; no gravity, no ground
//   correction, no AI, no catching up (kinetic type 2 and ground correction 0, as Rosalina's hidden-return status 4);
//   while Yuya is dead (0xB1 / 0x14C) he stays where he was (not into the blast zone);
// - shown only while Yuya's Stand is on (VAR_24) and Yuya isn't hidden (VAR_25): VisibilityModule;
// - no hurtbox ever (HitModule 0x2710, 3: phase 1); no hitboxes while hidden (AttackModule 0x2719 every frame), his
//   paired motion's while shown (yy_follow: the hitboxes phase);
// - never KO'd, no respawn timer: none of Rosalina's KO / dead-wait / rebirth statuses run (they are yy_main too).
// ---------------------------------------------------------------------------------------------------------------

int yy_slot;                 // Yuya's player slot (0 - 7), -1: not found yet
int yy_motion;               // the idle he plays: FitRosettaTicoMainA00FreeWait1 (motion 0x3D)

// Phase 4: Highway Star's place is ASBR's (docs/asbr-stand-code.md "Placement", "STAND_OFFSET_SET"): every frame he
// snaps to Yuya's position + the live STAND_MODE offset: its first value along Yuya's facing, its third up (ASBR
// units: x 0.1 as the model, x Yuya's size: yy_scale(), VAR_29 = SLOTn_SHARED_5, fighter_param 44 x his posture
// scale). The offset's second value (sideways, ASBR's depth) can't be a depth here: Smash 4's hit tests run in 3D
// (sphere / capsule distances with z) and every fighter is at z 0, so a depth offset would make his hits miss. Phase 4
// dropped it; the phase 4 fix turns it into distance in front (yy_flatten_depth: sqrt(forward^2 + sideways^2), his
// distance from Yuya as in ASBR) and adds ASBR's own travel (FOLLOW_OFF + FWDVELOCITY + GOBACK: yy_trav).
// The fourth value (1.1, probably his scale in ASBR) is not used (open).
// The live offset: Highway Star's preset (40, 50, 10) (constructor 0xDD828), each move's ME_STAND_OFFSET_SET /
// ME_STAND_OFFSET_RESET (tools/asbr_prm.py 0x9C / 0x9D) at its frames, blended linearly over its frames (the blend's
// curve is open in ASBR). Their anm frames (30 fps) are the slot's game frames through its baked rates
// (yuya_motions.json: game frame = sum of 2 / rate over the anm frames before it), Yuya's frame (VAR_28):
//   0x254 StandOnAttackDash   4hws01 SPA_S_15 anm 2 SET (50, 30, -10) blend 4    -> game 4.44 - 13.33
//   0x258 StandOnAttackLw4    4fgm01 ATK_S_2H anm 7 SET (80, 50, 10) blend 0     -> game 9.33 (at once)
//                                            anm 13 RESET blend 3                 -> game 19.33 - 23.33
//   0x259 StandOnAttackAirF   4hws01 ATK_S_8M anm 0 SET (50, 50, -40) blend 5    -> game 0 - 10
//   0x261 / 0x262 StandOnSpecial(Air)Hi 4hws01 SPA_S_11 anm 6 SET (50, 0, 20) blend 4 -> game 10.08 - 16.81
//                                            anm 35 RESET blend 9                 -> game 52.73 - 63.51
//   every other motion: the preset (each entry's End RESET with blend -1 = at once).
// Stand off (hidden) he keeps the preset too (NO_STAND_MODE's values were not read in ASBR).
float yy_last_yf;            // Yuya's frame last frame (-1: none)

float yy_pick(int c, float f, float u)
{
    if (c == 0)
    {
        return f;
    }
    return u;
}

float yy_lerp(float a, float b, float t)
{
    if (t < 0)
    {
        t = 0;
    }
    if (t > 1.0f)
    {
        t = 1.0f;
    }
    return a + (b - a) * t;
}

float yy_pick3(int c, float f, float u, float d)
{
    if (c == 0)
    {
        return f;
    }
    if (c == 0x1)
    {
        return u;
    }
    return d;
}

// field f of his own vl block (fighter_param_vl_yuya.bin group 17 entry 0; Smash Forge: Group [17] > Entry [0] > f):
// the game gives a Luma article's WorkModule category 4 this block (README "Editing Yuya / Highway Star's params")
float yy_vl(int f)
{
    return WorkModuleF(0, 0x4000000 + f);
}

// component c (0 forward, 1 up, 2 sideways: ASBR's depth) of the live STAND_MODE offset for Yuya's motion ym at his
// frame yf, ASBR units
float yy_live(int ym, float yf, int c)
{
    float base;
    float t;
    base = yy_pick3(c, yy_vl(0), yy_vl(1), yy_vl(2));   // vl group 17 fields 0 - 2 (40, 10, 50)
    if (ym == 0x254)
    {
        t = yy_pick3(c, yy_vl(3), yy_vl(4), yy_vl(11));   // fields 3, 4, 11 (50, -10, 30)
        return yy_lerp(base, t, (yf - 4.44f) / 8.89f);
    }
    if (ym == 0x258)
    {
        t = yy_pick3(c, yy_vl(12), yy_vl(19), yy_vl(20));   // fields 12, 19, 20 (80, 10, 50)
        if (yf < 9.33f)
        {
            return base;
        }
        if (yf < 19.33f)
        {
            return t;
        }
        return yy_lerp(t, base, (yf - 19.33f) / 4.0f);
    }
    if (ym == 0x259)
    {
        t = yy_pick3(c, yy_vl(21), yy_vl(26), yy_vl(27));   // fields 21, 26, 27 (50, -40, 50)
        return yy_lerp(base, t, yf / 10.0f);
    }
    if (ym == 0x25d || ym == 0x25e)
    {
        // phase 4: the command grab (4hws01 SPA_S_13 = spa_08_str): ME_FWDVELOCITY (15, 5) M from anm 10 to 16 = 90
        // forward (anm frames x 15; the 5 is its duration), GOBACK at anm 35 over 5 anm frames; game frames through
        // the slot's rates (0-15 x1.15, 16-18 x1.0, 19+ x1.25): 17.39 - 27.83 out, 53.83 - 60.08 back
        if (c != 0)
        {
            return base;
        }
        if (yf < 53.83f)
        {
            return yy_lerp(base, base + yy_n_travel(), (yf - 17.39f) / 10.44f);
        }
        return yy_lerp(base + yy_n_travel(), base, (yf - 53.83f) / 6.25f);
    }
    if (ym == 0x261 || ym == 0x262)
    {
        t = yy_pick3(c, yy_vl(30), yy_vl(36), 0);   // fields 30, 36 (50, 20)
        if (yf < 52.73f)
        {
            return yy_lerp(base, t, (yf - 10.08f) / 6.73f);
        }
        return yy_lerp(t, base, (yf - 52.73f) / 10.78f);
    }
    return base;
}

// Phase 4 fix: the moves where ASBR sends Highway Star off on his own (ME_STAND_FOLLOW_OFF, then ME_FWDVELOCITY_SET:
// op 6, handler 0x301AF8: +0x38 the speed, cm per 1/30 s, +0x3C the anm frames it is re-forced; integrated in real
// time, 0x4194C: v / 2 cm a 60 fps frame; the Stand is airborne, no brake, so a speed holds until the next set),
// then ME_STAND_FOLLOW_ON + ME_STAND_GOBACK n (back to his place over 2n frames, eased: (frames left / 2n) ^ 3.32 of
// the way still to go). Here as extra forward distance (ASBR units) on Yuya's frame yf (his game frames through
// Highway Star's baked rates, yuya_motions.json); q: the side special's charge (0 - 1: ASBR's L - H strengths).
// Yuya's own moves don't carry him far in these, so the distance is kept from Yuya's place (ASBR's is from where Highway
// Star was when he let go of him: the same while Yuya stands, the dash attack stops him).
float yy_v(float yf, float f0, float f1, float v)
{
    if (yf <= f0)
    {
        return 0;
    }
    if (yf >= f1)
    {
        return v * 0.5f * (f1 - f0);
    }
    return v * 0.5f * (yf - f0);
}

// the way still to go of a GOBACK that started at g0 and lasts n frames
float yy_goback(float yf, float g0, float n)
{
    float r;
    if (yf <= g0)
    {
        return 1.0f;
    }
    if (yf >= g0 + n)
    {
        return 0;
    }
    r = (g0 + n - yf) / n;
    return r * r * r * MathF(0, MathF(0, r));  // r ^ 3.25 (ASBR's 3.32: no pow in MSC)
}

// the distance out (no GOBACK)
float yy_trav_out(int ym, float yf, float q)
{
    if (ym == 0x255)
    {
        // StandOnAttackS3S: ATK_S_5M, follow off anm 0, v 30 anm 2 - 6 (game 3 - 9): 90
        return yy_v(yf, 3.0f, 9.0f, yy_vl(54));   // vl group 17 field 54 (30)
    }
    if (ym == 0x257)
    {
        // StandOnAttackS4S: ATK_S_5H, v 25 anm 4 - 8 (game 5.33 - 11.33): 75
        return yy_v(yf, 5.333f, 11.333f, yy_vl(13));   // field 13 (25)
    }
    if (ym == 0x254)
    {
        // StandOnAttackDash: SPA_S_15, follow off anm 5, v 15 / 70 / 40 / 10 / 0 at anm 6 / 8 / 10 / 15 / 20 (game
        // 13.33 / 17.78 / 21.11 / 27.78 / 37.11): 330
        // fields 14 - 17 (15, 70, 40, 10)
        return yy_v(yf, 13.333f, 17.778f, yy_vl(14)) + yy_v(yf, 17.778f, 21.111f, yy_vl(15))
               + yy_v(yf, 21.111f, 27.778f, yy_vl(16)) + yy_v(yf, 27.778f, 37.111f, yy_vl(17));
    }
    if (ym == 0x25f || ym == 0x260)
    {
        // StandOnSpecial(Air)S: SPA_S_10, follow off anm 1, v L 5 / M 20 / H 35 from anm 4 (game 6.4) up to its GOBACK
        // (anm 32, game 51.43): L 112.6, H 788 (the charge picks the speed: L - H)
        return yy_v(yf, 6.4f, 51.429f, yy_vl(18) + yy_vl(31) * q);   // fields 18, 31 (5, 30)
    }
    if (ym == 0x263 || ym == 0x264)
    {
        // StandOnSpecial(Air)Lw: SPA_S_12 (M), v 5 / 10 / 12 / 0 at anm 2 / 4 / 5 / 10 (game 5 / 10 / 12.5 / 24.5): 97
        // fields 32 - 34 (5, 10, 12)
        return yy_v(yf, 5.0f, 10.0f, yy_vl(32)) + yy_v(yf, 10.0f, 12.5f, yy_vl(33))
               + yy_v(yf, 12.5f, 24.5f, yy_vl(34));
    }
    return 0;
}

// the GOBACKs: ATK_S_5M 6 at anm 12 (game 14.33), ATK_S_5H 7 at anm 18 (game 26), SPA_S_10 6 at anm 32 (game 51.43),
// SPA_S_12 6 at anm 22 (game 50.89); SPA_S_15 has none (FOLLOW_ON at its end: back at once). yy_gb_move: the move
// (the air / ground pair as one), 0 none; yy_gb_g0: its GOBACK's start (Yuya's game frame); yy_gb_len: its 2n frames
int yy_gb_move(int ym)
{
    if (ym == 0x255 || ym == 0x257)
    {
        return ym;
    }
    if (ym == 0x25f || ym == 0x260)
    {
        return 0x25f;
    }
    if (ym == 0x263 || ym == 0x264)
    {
        return 0x263;
    }
    return 0;
}

float yy_gb_g0(int mv)
{
    if (mv == 0x255)
    {
        return 14.333f;
    }
    if (mv == 0x257)
    {
        return 26.0f;
    }
    if (mv == 0x25f)
    {
        return 51.429f;
    }
    return 50.89f;
}

float yy_gb_len(int mv)
{
    if (mv == 0x257)
    {
        return 14.0f;
    }
    return 12.0f;
}

float yy_trav(int ym, float yf, float q)
{
    float d;
    int mv;
    d = yy_trav_out(ym, yf, q);
    mv = yy_gb_move(ym);
    if (mv)
    {
        return d * yy_goback(yf, yy_gb_g0(mv), yy_gb_len(mv));
    }
    return d;
}

// open decision: 1 ASBR's sideways (depth) offset is turned into distance in front (his place at the same distance
// from Yuya as in ASBR: (40, 50) -> 64); 0 dropped (phase 4: 40)
int yy_flatten_depth()
{
    return WorkModule(0x6, 0x1400002f);   // vl group 17 field 47 (1)
}

// his distance in front of Yuya (ASBR units) for Yuya's motion ym (the charge in its fraction) at his frame yf
float yy_place_fwd(float ymq, float yf)
{
    int ym;
    float f;
    float d;
    ym = (int)ymq;
    f = yy_live(ym, yf, 0);
    if (yy_flatten_depth())
    {
        d = yy_live(ym, yf, 0x2);
        f = MathF(0, f * f + d * d);
    }
    if (ym == 0x269)
    {
        return (f + yy_trav(ym, yf, ymq - (float)ym)) * yy_bair_side(yf);
    }
    return f + yy_trav(ym, yf, ymq - (float)ym);
}

// borrowed moves: Highway Star's back air (Yuya's StandOnAttackAirB 0x269, Ganondorf's forward air turned round,
// tools/yuya_borrow.py MOVES 'tico_bair'): his motion turns him round over frames 0 - 5 and back over 44 - 56; he goes
// round behind Yuya on the same frames (his distance in front x 1 -> -1 -> 1, eased as the turn), so the chop lands
// behind Yuya, not on him. (He passes through Yuya's place on the way: no depth to go round him in.)
float yy_bair_side(float yf)
{
    float t;
    if (yf <= 0)
    {
        return 1.0f;
    }
    if (yf < 5.0f)
    {
        t = yf / 5.0f;
        return 1.0f - 2.0f * t * t * (3.0f - 2.0f * t);
    }
    if (yf <= 44.0f)
    {
        return -1.0f;
    }
    if (yf < 56.0f)
    {
        t = (yf - 44.0f) / 12.0f;
        return -1.0f + 2.0f * t * t * (3.0f - 2.0f * t);
    }
    return 1.0f;
}

// bug 1216 G7: through the dash attack's follow-up (Yuya's StandOnAttackDashHit 0x266) he stays where his lunge took
// him (ASBR's SPA_S_16: no FOLLOW_ON, no offset until its end; the Stand goes at its anm 13): the dash attack's place
// on its last frame Yuya played (yy_dh_yf)
float yy_dh_yf;

float yy_offset_fwd()
{
    if ((int)yy_shared(yy_slot, 3) == 0x266)
    {
        return yy_place_fwd((float)0x254, yy_dh_yf) * 0.1f * yy_scale();
    }
    return yy_place_fwd(yy_shared(yy_slot, 3), yy_shared(yy_slot, 4)) * 0.1f * yy_scale();
}

float yy_offset_up()
{
    if ((int)yy_shared(yy_slot, 3) == 0x266)
    {
        return yy_live(0x254, yy_dh_yf, 0x1) * 0.1f * yy_scale();
    }
    return yy_live((int)yy_shared(yy_slot, 3), yy_shared(yy_slot, 4), 0x1) * 0.1f * yy_scale();
}

float yy_slot_pos(int s, int n)
{
    return WorkModuleF(0, 0x0f000020 + 4 * s + n);
}

int yy_slot_kind(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 5);
}

int yy_slot_status(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 2);
}

float yy_shared(int s, int k)
{
    return WorkModuleF(0, 0x0f000340 + 8 * s + k);
}

void yy_share(int s, int k, float v)
{
    WorkModule(0, v + 0, 0x0f000340 + 8 * s + k);
}

// Yuya's size (his VAR_29: fighter_param 44 x his posture scale, yuya.c yy_publish); 1 before he has published it.
// An article is drawn at its own scale (1), not its owner's fighter_param one: Highway Star takes Yuya's as his
// posture scale (his model, and his hitboxes' radii with it); offsets from Yuya are x this too
float yy_scale()
{
    float k;
    if (yy_slot < 0 || yy_slot > 7)
    {
        return 1.0f;
    }
    k = yy_shared(yy_slot, 5);
    if (k <= 0)
    {
        return 1.0f;
    }
    return k;
}

void yy_apply_scale()
{
    if (PostureModuleF(0x7) != yy_scale())
    {
        PostureModule(0x2713, yy_scale());
    }
}

// the Yuya that made him (claim 1 = made, not claimed yet), nearest first; else the nearest Yuya
int yy_find_owner()
{
    int s;
    int best;
    int claimed;
    float bd;
    float d;
    float dx;
    float dy;
    best = -1;
    claimed = 0;
    bd = 0;
    s = 0;
    while (s < 8)
    {
        if (yy_slot_kind(s) == 0x4a)
        {
            dx = yy_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = yy_slot_pos(s, 1) - PostureModuleF(0x2);
            d = dx * dx + dy * dy;
            if (yy_shared(s, 2) > 0.5f && yy_shared(s, 2) < 1.5f)
            {
                if (claimed == 0 || d < bd)
                {
                    best = s;
                    bd = d;
                    claimed = 0x1;
                }
            }
            else if (claimed == 0 && (best < 0 || d < bd))
            {
                best = s;
                bd = d;
            }
        }
        s += 1;
    }
    if (best >= 0 && claimed)
    {
        yy_share(best, 2, 2.0f);
    }
    return best;
}

// ---------------------------------------------------------------------------------------------------------------
// Effects (fighters/yuya/README.md "Effects (first build)"): ASBR's common Stand effects on Highway Star, from his
// visibility (every show / hide of phases 2 and 4 goes through yy_vis). Shown after hidden: the Stand-on flash
// (0x34A002A, ecmn_stand_start00) where he is and the gold aura (0x34A002D, EffYuyaStandAura, following his RotN:
// ASBR's t0) at his size; hidden after shown: the Stand-off flash (0x34A002B) and the aura ended. The flashes are
// world-placed (EffectModule 0x3, as Luma's own KO effect after hiding him: a following effect is hidden with him).
// The aura model is 401 frames (one period of its scroll): renewed every 400 (0x190) frames while he is shown, and
// at once when it is gone while he is shown (Training's Reset keeping Yuya's VARs: the game's clear-all kills every
// effect, the aura with them, while Highway Star stays shown). Gone: EffectModule(0x1A, handle) is the effect
// system's is_exist (MSC case 0x02C2E64C -> vt +0x15C -> 0x0334C78C: the handle matches its record's live handle
// word, which the record reset 0x0334CDB4 zeroes on every kill); the handle is EffectModule(0x30), the last request's
// (vt +0x2FC: the module's +0x14, set by the following request vt +0x64). Effects are simulated state, so this is
// as deterministic (rollback-safe) as the effect itself.
// ---------------------------------------------------------------------------------------------------------------
int yy_fx_vis;              // shown on the last yy_vis (0 / 1)
int yy_fx_t;                // frames since the aura was made
int yy_fx_h;                // the aura's effect handle

// at his spine1's height (ASBR plays the Stand flashes on spine1: his bind 12.76 units over TransN)
void yy_fx_flash(int id)
{
    EffectModule(0x3, id, PostureModuleF(0x1), PostureModuleF(0x2) + 12.76f * yy_scale(), PostureModuleF(0x3), 0, 0,
                 0, yy_scale(), 0, 0xffffffff);
}

// ---------------------------------------------------------------------------------------------------------------
// ASBR's own effects of Highway Star (fighters/yuya/README.md "Effects from ASBR's data"), from yy_vis every frame:
// - the Stand-on onomatopoeia (0x34A003D, gion_stand_on01: STY_S_IN's ME_GION_BEGIN STAND_ON, offset (100, 0) px,
//   scale 1.6) with the on flash, world-placed (its letters face the camera: rotation 0);
// - the foot flames (0x34A0039, 4hws01_eff_aura02 moved by 4hws01_eff_spa_bullet00_lp) while ASBR runs that loop:
//   his HsAttackDashHit (motion 149, spa_09_hit) and the Stand-off side / down special's runner (Yuya's mode 12, the
//   Stand off: he is hidden, so the effect sync is cleared and his effects shown, as the Greninja skeleton's carrier);
//   a one-loop (28-frame) one-shot model made again every 28 frames, so it ends by itself within a loop when the calls
//   stop (a mode that skips yy_vis);
// - the move aura (0x34A003A, 4hws01_eff_aura01 at 0.25) on his LLegJ / RLegJ (0x7D3 / 0x7D5, position only) while he
//   is shown in HsSpecialNHit (motion 148, spa_08_hit) or Yuya's forward throw (his motion 0x78, atk_6nage_hit),
//   renewed every 400 frames (its 401-frame model) or when gone.
// Both are killed at once when he is hidden or shown (the Stand on / off, a hit) and when no longer wanted. Plain
// globals and effect state, no RNG: deterministic.
// ---------------------------------------------------------------------------------------------------------------
int yy_ff_t;                // the foot flames: frames since made (0: none)
int yy_ma_t;                // the move aura: frames since made (0: none)
int yy_ma_h;                // its (left leg's) effect handle

void yy_fx_gion_on()
{
    EffectModule(0x3, 0x34a003d, PostureModuleF(0x1) + 5.8f * PostureModuleF(0) * yy_scale(),
                 PostureModuleF(0x2) + 12.76f * yy_scale(), PostureModuleF(0x3), 0, 0, 0, 1.6f * yy_scale(), 0,
                 0xffffffff);
}

void yy_fx_moves_off()
{
    if (yy_ff_t)
    {
        EffectModule(0x2723, 0x34a0039, 0x1, 0x1);
        EffectModule(0x26, 0x1);
    }
    if (yy_ma_t)
    {
        EffectModule(0x2723, 0x34a003a, 0x1, 0x1);
    }
    yy_ff_t = 0;
    yy_ma_t = 0;
}

void yy_fx_moves(int on)
{
    int hm;
    float md;
    if (yy_slot < 0 || yy_slot > 7)
    {
        yy_fx_moves_off();
        return;
    }
    hm = MotionModule(0x7);
    md = yy_shared(yy_slot, 7);
    if ((on && hm == 0x95) || (on == 0 && md > 11.5f && md < 12.5f && yy_shared(yy_slot, 0) < 0.5f))
    {
        if (yy_ff_t == 0 || yy_ff_t >= 0x1c)
        {
            EffectModule(0x2723, 0x34a0039, 0x1, 0x1);
            EffectModule(0x26, 0);
            EffectModule(0x1c, 0x1);
            EffectModule(0x2712, 0x34a0039, 0x7d0, 0, 0, 0, 0, 0, 0, yy_scale(), 0);
            yy_ff_t = 0;
        }
        yy_ff_t += 0x1;
    }
    else if (yy_ff_t)
    {
        EffectModule(0x2723, 0x34a0039, 0x1, 0x1);
        EffectModule(0x26, 0x1);
        yy_ff_t = 0;
    }
    if (on && (hm == 0x94 || (int)WorkModuleF(0, 0x0f0000a0 + 8 * (yy_slot + 3) + 3) == 0x78))
    {
        if (yy_ma_t == 0 || yy_ma_t >= 0x190 || EffectModule(0x1a, yy_ma_h) == 0)
        {
            EffectModule(0x2723, 0x34a003a, 0x1, 0x1);
            EffectModule(0x2717, 0x34a003a, 0x7d3, 0, 0, 0, 0, 0, 0, yy_scale(), 0);
            yy_ma_h = EffectModule(0x30);
            EffectModule(0x2717, 0x34a003a, 0x7d5, 0, 0, 0, 0, 0, 0, yy_scale(), 0);
            yy_ma_t = 0;
        }
        yy_ma_t += 0x1;
    }
    else if (yy_ma_t)
    {
        EffectModule(0x2723, 0x34a003a, 0x1, 0x1);
        yy_ma_t = 0;
    }
}

void yy_fx_aura()
{
    EffectModule(0x2723, 0x34a002d, 0x1, 0x1);
    // joint 0x7D0 + his jtb entry (one table, entry n = bone n): 0x7D1 RotN (ASBR's t0); the first build's 0x7D2 was
    // HipN, whose +Y points down in his stances (the aura upside down)
    EffectModule(0x2712, 0x34a002d, 0x7d1, 0, 0, 0, 0, 0, 0, yy_scale(), 0);
    yy_fx_h = EffectModule(0x30);
    yy_fx_t = 0;
}

void yy_vis(int on)
{
    VisibilityModule(0x2710, on);
    if (on)
    {
        if (yy_fx_vis == 0)
        {
            yy_fx_moves_off();
            yy_fx_flash(0x34a002a);
            yy_fx_gion_on();
            yy_fx_aura();
        }
        else
        {
            yy_fx_t += 0x1;
            if (yy_fx_t >= 0x190 || EffectModule(0x1a, yy_fx_h) == 0)
            {
                yy_fx_aura();
            }
        }
        yy_fx_vis = 0x1;
        yy_fx_moves(0x1);
        return;
    }
    if (yy_fx_vis)
    {
        yy_fx_moves_off();
        yy_fx_flash(0x34a002b);
        EffectModule(0x2723, 0x34a002d, 0x1, 0x1);
    }
    yy_fx_vis = 0;
    yy_fx_moves(0);
}

// ---------------------------------------------------------------------------------------------------------------
// Bug 1216 (the user: "ASBR does a glide on all moves that move the stand ... most of them don't glide back. Don't put
// it on every move"): the moves whose ASBR data sends Highway Star out and brings him back with ME_STAND_GOBACK
// (yy_gb_move: StandOnAttackS3S, StandOnAttackS4S, StandOnSpecial(Air)S, StandOnSpecial(Air)Lw) glide him back even
// when the move ends early (a chain, its cancel frame, a hit, a jump), before its GOBACK has started too: from where he
// is that frame, over the move's own GOBACK length (2n frames), eased as yy_goback ((frames left / 2n) ^ 3.25), to
// where he belongs now (Yuya + his live offset: a moving target, in world units). Yuya turning mid-glide mirrors its
// start about Yuya's X. INFERRED: ASBR's data has the GOBACK only at its own frame; what ASBR does when such a move is
// cut was not read (README). Every other move still snaps. The glide ends at once (a snap) on the Stand toggled, Highway
// Star hidden, a mode (yy_modes: they keep priority), another owner, Yuya dead / respawning, and Yuya's place jumping
// more than yy_gb_jump() in a frame (Training's reset). Plain globals, no RNG: deterministic (rollback-safe).
// ---------------------------------------------------------------------------------------------------------------
int yy_gb_t;                // frames of the glide left (0: none)
int yy_gb_n;                // its length
float yy_gb_x;              // where it started (world)
float yy_gb_y;
float yy_gb_lr;             // Yuya's facing (the start's, mirrored with him)
int yy_gb_pm;               // last frame's Yuya motion (-1: none to compare with)
float yy_gb_pf;             // ... his frame
float yy_gb_px;             // ... his place
float yy_gb_py;
float yy_gb_on;             // ... his Stand flag
int yy_gb_slot;             // ... his slot

float yy_gb_jump()
{
    return 20.0f;
}

float yy_gb_abs(float v)
{
    if (v < 0)
    {
        return -v;
    }
    return v;
}

void yy_gb_reset()
{
    yy_gb_t = 0;
    yy_gb_pm = -1;
}

// every frame he is placed and shown (yy_pin): the glide's weight this frame (0: at his place; 1: at its start)
float yy_gb_step(float lr)
{
    int ym;
    int mv;
    float yf;
    float yx;
    float yy;
    float on;
    float r;
    ym = (int)yy_shared(yy_slot, 3);
    yf = yy_shared(yy_slot, 4);
    yx = yy_slot_pos(yy_slot, 0);
    yy = yy_slot_pos(yy_slot, 1);
    on = yy_shared(yy_slot, 0);
    if (yy_gb_pm >= 0 && (yy_gb_slot != yy_slot || yy_gb_on != on
        || yy_gb_abs(yx - yy_gb_px) + yy_gb_abs(yy - yy_gb_py) > yy_gb_jump()))
    {
        yy_gb_reset();
    }
    if (yy_gb_pm >= 0)
    {
        mv = yy_gb_move(yy_gb_pm);
        if (mv && yy_gb_pf < yy_gb_g0(mv) + yy_gb_len(mv) && (yy_gb_move(ym) != mv || yf < yy_gb_pf - 0.5f))
        {
            yy_gb_n = (int)(yy_gb_len(mv) + 0.5f);
            yy_gb_t = yy_gb_n;
            yy_gb_x = PostureModuleF(0x1);
            yy_gb_y = PostureModuleF(0x2);
            yy_gb_lr = lr;
        }
    }
    yy_gb_pm = ym;
    yy_gb_pf = yf;
    yy_gb_px = yx;
    yy_gb_py = yy;
    yy_gb_on = on;
    yy_gb_slot = yy_slot;
    if (yy_gb_t <= 0)
    {
        return 0;
    }
    if (lr != yy_gb_lr)
    {
        yy_gb_x = yx + yx - yy_gb_x;
        yy_gb_lr = lr;
    }
    yy_gb_t -= 0x1;
    r = (float)yy_gb_t / (float)yy_gb_n;
    return r * r * r * MathF(0, MathF(0, r));
}

// Report 2026-12-19 ("hit effects even when not hitting an opponent"): the effect scripts' hit polls
// (tools/yuya_fx.py hitfx: Hit_Check(0, since the move started, a hurtbox)) read his AttackModule's "has hit since
// the start" record (+0xC8: AttackModule(0x2727), docs/native-notes.md "What an attack connected with"). A fighter's
// status change starts it again; Highway Star plays every move in one status (yy_register: every status the pinned
// idle), so after his first hit it stayed set and every later window played its hit effect on its first polled frame,
// on him, whiff or not. It is started again here when his motion changes or starts over (his frame back more than 3),
// after the frame's motion changes (the per-frame hook's end): the old move's hits are in, the new one's come after.
// His own reads (AttackModule(0x2726): this frame's) are not this record.
int yy_hl_m;                // his motion at the last check (-1: none yet)
float yy_hl_f;              // ... and its frame

void yy_hit_log_new()
{
    int m;
    float f;
    m = MotionModule(0x7);
    f = MotionModuleF(0x1);
    if (m != yy_hl_m || f + 3.0f < yy_hl_f)
    {
        AttackModule(0x2724);
    }
    yy_hl_m = m;
    yy_hl_f = f;
}

// Report 2026-12-19 ("make Stand on side special not have gravity for Highway Star after being released"): ASBR's
// SPA_S_10 (StandOnSpecial(Air)S, Yuya's 0x25F / 0x260) sends him off on his own at anm 1 (ME_STAND_FOLLOW_OFF; game
// 1.6, the move's 1.6 game frames an anm frame: anm 4 = game 6.4) at a forward speed only (ME_FWDVELOCITY_SET: the
// Stand is airborne, no gravity, yy_trav_out), until ME_STAND_GOBACK at anm 32 (game 51.43, 12 frames). His place
// was Yuya's + the offsets every frame, so in the air he fell with Yuya. From the release he keeps the place Yuya let
// him go from (x along the facing he had then, y level); over the GOBACK he glides from there back to Yuya's (eased as
// the GOBACK's distance: yy_goback), then follows him again.
int yy_sr_on;               // 1: released (the anchor below is set)
float yy_sr_ax;             // Yuya's x when he let go
float yy_sr_ay;             // his own y then (Yuya's + the up offset)
float yy_sr_lr;             // Yuya's facing then

float yy_sr_f0()
{
    return 1.6f;            // ME_STAND_FOLLOW_OFF anm 1 (game)
}

// the side special's way back still to go (1 before its GOBACK, 0 at its end); -1: not in the side special's release
float yy_sr_r()
{
    int ym;
    float yf;
    if (yy_slot < 0 || yy_shared(yy_slot, 0) < 0.5f || yy_shared(yy_slot, 1) > 0.5f)
    {
        return -1.0f;
    }
    ym = (int)yy_shared(yy_slot, 3);
    yf = yy_shared(yy_slot, 4);
    if ((ym != 0x25f && ym != 0x260) || yf < yy_sr_f0() || yf >= yy_gb_g0(0x25f) + yy_gb_len(0x25f))
    {
        return -1.0f;
    }
    return yy_goback(yf, yy_gb_g0(0x25f), yy_gb_len(0x25f));
}

// his x this frame: tx, where following Yuya puts him (Yuya's x + the forward offset x lr)
float yy_sr_x(float tx, float lr)
{
    float r;
    float ax;
    r = yy_sr_r();
    if (r < 0)
    {
        yy_sr_on = 0;
        return tx;
    }
    if (yy_sr_on == 0)
    {
        yy_sr_on = 0x1;
        yy_sr_ax = yy_slot_pos(yy_slot, 0);
        yy_sr_ay = yy_slot_pos(yy_slot, 1) + yy_offset_up();
        yy_sr_lr = lr;
    }
    ax = yy_sr_ax + yy_offset_fwd() * yy_sr_lr;
    return tx + (ax - tx) * r;
}

// his y this frame: ty, where following Yuya puts him (after yy_sr_x this frame)
float yy_sr_y(float ty)
{
    float r;
    if (yy_sr_on == 0)
    {
        return ty;
    }
    r = yy_sr_r();
    if (r < 0)
    {
        return ty;
    }
    return ty + (yy_sr_ay - ty) * r;
}

// The down special's runner's footsteps (fighters/yuya/README.md "ASBR sound effects"): ASBR's 4fgm_skl_spa01_bullet
// plays S_4fgm_walk (its common battle bank's, tools/yuya_asbr_sound.py: row 0x4A4 label 0x27, Rosalina's silent
// Special_H04) in its search actions (0: running, 7: lost) with repeat 0 / interval 10: taken as "again every 10 skill
// ticks" (a tick is 1/30 s: yuya_followups_acmd.py), so every yy_fd_walk_every() frames while the runner runs on the
// ground, the one before stopped first (one at a time). A one-shot, stopped by yy_snd_guard (which runs after the
// runner, yy_frame) on the first frame the runner doesn't step on the ground: its leap, the catch, its end, a mode
// cut short, a reset (no PLAY_STATUS sound: his status never ends). Presentation only.
int yy_fd_walk_every()
{
    return 20;
}

void yy_fd_walk_stop()
{
    if (SoundModule(0x271e, 0x4a40027))
    {
        SoundModule(0x2714, 0x4a40027);
    }
}

void yy_fd_walk()
{
    yy_fd_sndon = 0x2;
    if (yy_fd_snd <= 0)
    {
        yy_fd_walk_stop();
        SoundModule(0x2710, 0x4a40027);
        yy_fd_snd = yy_fd_walk_every();
    }
    yy_fd_snd -= 0x1;
}

// the per-frame hook (global14)
// report 2026-12-19 ("Neutral special causes an infinitely whirling Luma sound"): Luma's rapid jab loop
// snd_se_Chico_Attack100 (0x04A4004B), which his Attack100 sound script (motion 0xB, the Stand-off neutral's low
// carrier) started as PLAY_STATUS: stopped by the game only at a status end, and his status never ends (yy_register).
// tools/yuya_hs_sound.py takes it out of his sound.bin; this stops one an older sound.bin (or a session from before)
// left playing, on every frame he runs (the Stand toggled, hits, a Training reset alike): as Luma's own code stops
// his sounds (0x271E is it playing, 0x2714 stop: docs/native-notes.md "SoundModule (MSC)"). Presentation only.
void yy_snd_guard()
{
    if (SoundModule(0x271e, 0x4a4004b))
    {
        SoundModule(0x2714, 0x4a4004b);
    }
    if (yy_fd_sndon > 0)
    {
        yy_fd_sndon -= 0x1;
        if (yy_fd_sndon == 0)
        {
            yy_fd_walk_stop();              // no step on the ground this frame (leap, catch, end, cut short): silent
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Report 2026-12-19 ("Highway Star glows magenta after hitting an opponent with a normal attack until hitting them
// again"; README "Highway Star's magenta glow"): Luma's native per-frame code (vtable +0x7C 0x031E5EA0 -> 0x031E5C80)
// keeps one twinkle effect on joint 0x7D2: TwinkleFree 0x3270016, TwinkleAttack 0x3270003 (the magenta flare, one
// every 8 frames), Warp 0x3270015, from Rosalina's own bank, which base_effects loads with Yuya. Each ON_FLAG
// 0x20000011 in an effect script flips it between free and attack, so a move cut between its pair of flags leaves the
// magenta on until another one is cut. His effect.bin no longer sets the flag (tools/yuya_hs_twinkle.py); this kills
// whatever the native code still asks for (its first state, a status change), on his own EffectModule only (a real
// Rosalina's Luma is another object). Presentation only, no RNG.
// ---------------------------------------------------------------------------------------------------------------
void yy_twinkle_off()
{
    EffectModule(0x2723, 0x3270016, 0x1, 0x1);
    EffectModule(0x2723, 0x3270003, 0x1, 0x1);
    EffectModule(0x2723, 0x3270015, 0x1, 0x1);
}

// ---------------------------------------------------------------------------------------------------------------
// Report 2026-12-19 ("if an attack is cancelled in some way (ex. landing during an aerial) the hitbox doesn't go
// away"): he plays every move in one status, so nothing ends a move's hitboxes but its own script; when Yuya's move
// ends early (a landing, a hit, a grab, a ledge, a chain, a jump, shield, any status change) his motion changes and
// the old script's live hitboxes stayed out. One rule: whenever his motion is switched to follow Yuya's, the outgoing
// move's hitboxes go first (AttackModule 0x2719, before the new script runs, so its own first-frame boxes stay; the
// hit records start again with them, and yy_hit_log_new's 0x2724 after the change). Kept on purpose: an air / ground
// switch of one special (yy_same_move: the move goes on), and the moves he finishes alone (yy_modes: Stand Rush's
// split, the up special's flight, the footprints, which never come here).
// ---------------------------------------------------------------------------------------------------------------
int yy_same_move(int a, int b)
{
    if ((a == 0x8d && b == 0x8e) || (a == 0x8e && b == 0x8d))
    {
        return 0x1;                         // StandOnSpecial(Air)N: HsSpecialAirN / HsSpecialN
    }
    if ((a == 0x8f && b == 0x62) || (a == 0x62 && b == 0x8f))
    {
        return 0x1;                         // StandOnSpecial(Air)S: HsSpecialAirS / SpecialS
    }
    if ((a == 0x92 && b == 0x6a) || (a == 0x6a && b == 0x92))
    {
        return 0x1;                         // StandOnSpecial(Air)Hi: HsSpecialAirHi / SpecialHi
    }
    if ((a == 0x93 && b == 0x72) || (a == 0x72 && b == 0x93))
    {
        return 0x1;                         // StandOnSpecial(Air)Lw: HsSpecialAirLw / SpecialLw
    }
    return 0;
}

// Request 2026-12-19 (1219p, "Highway Star doesn't do an autocombo", "normals and aerials also aren't special
// cancellable"): his chain / autocombo reports go through Yuya's VAR_26 only once it holds the claim (2: yuya.c
// yy_chain_share writes it only past 1.5, yy_chain_report reports only from 2 on), and he claimed it only once, in
// yy_find_owner, when he had no owner. In game it read 0 (the diag build's "yv s=0" lines: v26 = 0 in every one, before
// any reset), so neither ever reached Yuya (the dash attack's follow-up, whose report doesn't look at the claim, did).
// He puts the claim back every frame he has an owner: below 1.5 (0: lost, 1: made, not claimed) -> 2; the chain's and
// the follow-up's bits (2 and up) stay as they are.
void yy_claim_keep()
{
    if (yy_shared(yy_slot, 2) < 1.5f)
    {
        yy_share(yy_slot, 2, 2.0f);
    }
}

// Request 2026-12-19 (1219p, "effects and hitboxes don't spawn if it cancelled into the move beforehand via IASA (Ex.
// Up air -> Up air)"): a Stand-on move cancelled into itself is the same paired motion again, so yy_follow saw his
// motion already playing and only put its frame back on Yuya's: the motion never started again, so its game and
// effect scripts didn't either (their frames had passed) and the move came out with no hitboxes or effects. A drop of
// Yuya's frame to the start (below 3, from more than 3 above it) on a Stand-on attack (0x253 - 0x269, none loops) is the
// move starting again: the old move's hitboxes go, REACTION_MUL back to 1, and the motion starts again on Yuya's frame
// (a change to the motion it is in runs its scripts from the start: docs/ultimate-port-guide.md, Lucario's Spirit
// Bomb). Hitlag and the smash charge hold the frame; they never drop it.
int yy_restart_due(int ym, float yf)
{
    if (ym < 0x253 || ym > 0x269)
    {
        return 0;
    }
    if (yy_last_yf >= 0 && yf < 3.0f && yf + 3.0f < yy_last_yf)
    {
        return 0x1;
    }
    return 0;
}

void yy_restart(int hm, float yf, float rate)
{
    AttackModule(0x2719);
    AttackModule(0x272e, 1.0f);
    MotionModule(0x1, hm, yf, rate);
}

void yy_cut(int hm)
{
    int m;
    m = MotionModule(0x7);
    if (m == hm || yy_same_move(m, hm))
    {
        return;
    }
    AttackModule(0x2719);
}

void yy_frame()
{
    yy_pin();
    yy_lk_frame();                          // the Stand-on side special's / forward air's link (README "Stand-on tuning")
    yy_lw_guard_frame();                    // the Stand-on down special's shield stun
    yy_hit_log_new();
    yy_snd_guard();
    yy_twinkle_off();
}

void yy_pin()
{
    int st;
    float lr;
    float tx;
    float ty;
    float f;
    yy_motion = 0x3d;
    if (yy_slot < 0 || yy_slot > 7 || yy_slot_kind(yy_slot) != 0x4a)
    {
        yy_slot = yy_find_owner();
    }
    HitModule(0x2710, 0x3);
    if (yy_slot < 0)
    {
        yy_gb_reset();
        yy_vis(0);
        AttackModule(0x2719);
        return;
    }
    yy_claim_keep();
    yy_apply_scale();
    if (yy_modes())
    {
        yy_gb_reset();
        return;                             // phase 4: a split / the up special's travel holds him (yy_modes)
    }
    st = yy_slot_status(yy_slot);
    if (st != 0xb1 && st != 0x14c)
    {
        lr = yy_slot_pos(yy_slot, 3);
        if (lr == 0)
        {
            lr = 1.0f;
        }
        tx = yy_slot_pos(yy_slot, 0) + yy_offset_fwd() * lr;
        ty = yy_slot_pos(yy_slot, 1) + yy_offset_up();
        f = 0;
        if (st != 0xb2 && yy_shared(yy_slot, 0) > 0.5f && yy_shared(yy_slot, 1) < 0.5f)
        {
            f = yy_gb_step(lr);             // bug 1216: a GOBACK move cut short: the rest of his glide back
        }
        else
        {
            yy_gb_reset();
        }
        tx = yy_sr_x(tx, lr);
        ty = yy_sr_y(ty);
        PostureModule(0x2714, tx + (yy_gb_x - tx) * f, ty + (yy_gb_y - ty) * f, yy_slot_pos(yy_slot, 2));
        if (PostureModuleF(0) != lr)
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
    }
    else
    {
        yy_gb_reset();
    }
    if (yy_shared(yy_slot, 0) > 0.5f && yy_shared(yy_slot, 1) < 0.5f)
    {
        yy_vis(0x1);
        yy_follow();                        // shown: his paired motion on Yuya's frame, his hitboxes live
        return;
    }
    if (yy_fp_neutral() || yy_off_up())
    {
        return;                             // Stand off: the neutral's footprints / the up special
    }
    yy_vis(0);
    AttackModule(0x2719);
    if (MotionModule(0x7) != yy_motion || MotionModule(0x2712))
    {
        func_24(yy_motion, 0, 1.0f);
    }
}

// phase 4 fix: the smash charge's shake on Highway Star (Luma's weapon has no expression script, and a weapon's
// PhysicsModule isn't a fighter's): while Yuya's Stand-on smash (0x257 / 0x258) stands still (its charge hold, hitlag)
// he is put yy_shake_amp() x Yuya's size to one side, then the other, every frame (an approximation of the fighter's
// shake: its size is ours)
int yy_shake_t;

float yy_shake_amp()
{
    return yy_vl(44);   // vl group 17 field 44 (0.3)
}

void yy_charge_shake(int ym)
{
    float j;
    if (ym != 0x257 && ym != 0x258 && ym != 0x268)
    {
        return;
    }
    yy_shake_t += 0x1;
    j = yy_shake_amp() * yy_scale();
    if (yy_shake_t % 0x2)
    {
        j = -j;
    }
    PostureModule(0x2714, PostureModuleF(0x1) + j, PostureModuleF(0x2), yy_slot_pos(yy_slot, 2));
}

// up special, Stand on (bug 1216 G6): before the launch Highway Star's pair (D02SpecialHi / HsSpecialAirHi) never goes
// past this frame: its hit is on FRAME 26 (tico game specialhi / hsspecialairhi), Yuya's pose holds on 25 while he
// charges (yuya.c yy_hi_hold_f), and the rate-1 follow, a frame ahead of Yuya's, ran into the hit during the hold.
// Request 2026-12-19 (README "Stand-on tuning"): the hit is on FRAME 19 now (the held pose's frame 20, before the
// slide: yy_tv_hold_f), so the pair stands on 18 (25 before).
// Request 2026-12-19 (1219p, "keep the current pose for Highway Star as the charge pose for Stand on Up special, but
// make it continue the animation after the release"): the pair stands on 20, the pose he held in the flight, while
// Yuya charges; its hit (FRAME 19) is only made once he is launched (his VAR_4 = 1: yy_hi_live; the scripts' hit is
// in Float_Var_Compare(VAR_4 > 0.5), tools/yuya_1219p_acmd.py) and its sword trail starts on 21, not 20 (the launch's
// change to frame 20 runs both, the charge's pose on 20 neither)
float yy_hi_pre_last()
{
    return 20.0f;
}

// ... his VAR_4: 1 from the launch (yy_launch), 0 whenever he follows Yuya (yy_follow)
void yy_hi_live(float v)
{
    WorkModule(0, v + 0, 0x0f000304);
}

// bug 1216 G9, the cancel chain (yuya.c yy_chain_*): his side. Yuya's VAR_26 (SLOTn_SHARED_2: 2 claimed) + 4 while
// Yuya's move is a chained normal: his VAR_3 = yy_chain_kb() then (0 otherwise), which his paired attacks' game scripts
// test (tools/yuya_chain_acmd.py: VAR_3 > 0 -> REACTION_MUL = VAR_3, else 1); a hit of his (hurtbox or shield) adds 1
// there (3 / 7), Yuya's chain opens on it (Yuya puts 2 / 6 back on his next status). yy_chain_kb: yuya.c's value (the
// test checks they are the same)
float yy_chain_kb()
{
    return 0.6f;
}

// The autocombo (yuya.c yy_ac_*, README "Autocombo"): Yuya's VAR_26 + 128 while his move is an autocombo tilt / smash:
// his VAR_3 = yy_ac_kb(), his damage x yy_ac_dmg() (POWER_MUL_5TH, power_mul), his paired motion at yy_ac_rate()
// (Yuya's own rate then). Damage and rate yuya.c's (the test checks they are the same); his knockback cut smaller
// than Yuya's 0.5: Yuya's own steps also get x 2.4 hitstun (LASTHIT_HITSTUN_MUL, tools/yuya_autocombo_acmd.py), which
// counts fighters' hits only, so Highway Star's keep enough hitstun from the knockback itself (0.75: his down tilt
// 24+ frames of hitstun before the smash's 7, his forward smash 19+ before the side special's first hit on 16)
float yy_ac_dmg()
{
    return 0.4f;
}

float yy_ac_kb()
{
    return 0.75f;
}

float yy_ac_rate()
{
    return 1.5f;
}

// Yuya's move is an autocombo tilt / smash (VAR_26 + 128)
int yy_ac_on()
{
    if (yy_slot < 0 || yy_slot > 7)
    {
        return 0;
    }
    return (int)(yy_shared(yy_slot, 2) + 0.5f) / 0x80 % 0x2;
}

// his move's hit kinds this frame (his own AttackModule, the same class as a fighter's: 0x2726 mask 2 a hurtbox, 4 a
// shield; docs/native-notes.md "What an attack connected with"): 0x100 a hurtbox, 0x200 a shield (Yuya's VAR_26 bits,
// yuya.c yy_hit_kinds, one reader for his chain and his autocombo)
int yy_hit_kinds()
{
    int h;
    h = 0;
    if (AttackModule(0x2726, 0x2))
    {
        h = 0x100;
    }
    if (AttackModule(0x2726, 0x4))
    {
        h = h | 0x200;
    }
    return h;
}

void yy_chain_report()
{
    int k;
    int c;
    int h;
    float mul;
    k = (int)(yy_shared(yy_slot, 2) + 0.5f);
    c = k % 0x8;
    mul = 1.0f;
    if (k / 0x80 % 0x2)
    {
        WorkModule(0, yy_ac_kb(), 0x0f000303);
        mul = yy_ac_dmg();
    }
    else if (c >= 0x6)
    {
        WorkModule(0, yy_chain_kb(), 0x0f000303);
    }
    else
    {
        WorkModule(0, 0.0f, 0x0f000303);
    }
    if (WorkModuleF(0, 0x0f0003fa) != mul)
    {
        WorkModule(0, mul, 0x0f0003fa);     // POWER_MUL_5TH: the autocombo's damage, 1 otherwise
    }
    if (c >= 0x2)
    {
        h = yy_hit_kinds();
        if (h)
        {
            if (c == 0x2 || c == 0x6)
            {
                k += 0x1;                   // his hit (a hurtbox or a shield): Yuya's chain opens
            }
            k = k | h;                      // ... and its kinds, kept for the move (Yuya's autocombo: a hurtbox only)
            if ((float)k != yy_shared(yy_slot, 2))
            {
                yy_share(yy_slot, 2, (float)k);
            }
        }
    }
    yy_dh_report(k);
}

// bug 1216 G7, the dash attack's follow-up (yuya.c yy_dh_*): his lunge (Yuya's StandOnAttackDash, 0x254) hitting a
// fighter starts it. AttackModule(0x2726, 2): his attack hit a hurtbox this frame; then, for yy_dh_look() frames, the
// fighter it hit: the nearest one (not Yuya, not on his team) within yy_dh_reach() x Yuya's size of him that is in a
// damage status (0x45 - 0x4C) or has hitstun / hitstop (an invincible fighter registers the hit too: Lucario's Spirit Bomb v1.2). Its slot
// goes to Yuya in VAR_26: + 8 x (slot + 1) (the chain's own values stay in VAR_26 % 8)
int yy_dh_c;                // frames since his lunge hit a hurtbox (0 not yet; past yy_dh_look(): done)

int yy_dh_look()
{
    return 8;
}

float yy_dh_reach()
{
    return 40.0f;
}

int yy_dh_victim()
{
    int s;
    int st;
    int tm;
    int best;
    float bd;
    float d;
    float dx;
    float dy;
    float r;
    best = -1;
    bd = 0;
    r = yy_dh_reach() * yy_scale();
    tm = yy_slot_team(yy_slot);
    s = 0;
    while (s < 8)
    {
        if (s != yy_slot && yy_slot_kind(s) >= 0 && yy_slot_pos(s, 3) != 0 && (tm < 0 || yy_slot_team(s) != tm))
        {
            st = yy_slot_status(s);
            if ((st >= 0x45 && st <= 0x4c) || WorkModuleF(0, 0x0f000058 + 8 * s) > 0.5f
                || WorkModuleF(0, 0x0f00005b + 8 * s) > 0.5f)
            {
                dx = yy_slot_pos(s, 0) - PostureModuleF(0x1);
                dy = yy_slot_pos(s, 1) - PostureModuleF(0x2);
                d = dx * dx + dy * dy;
                if (d < r * r && (best < 0 || d < bd))
                {
                    best = s;
                    bd = d;
                }
            }
        }
        s += 1;
    }
    return best;
}

void yy_dh_report(int k)
{
    int v;
    if ((int)yy_shared(yy_slot, 3) != 0x254)
    {
        yy_dh_c = 0;
        return;
    }
    yy_dh_yf = yy_shared(yy_slot, 4);
    if (k % 0x80 >= 0x8 || yy_dh_c > yy_dh_look())
    {
        return;
    }
    if (yy_dh_c == 0 && AttackModule(0x2726, 0x2) == 0)
    {
        return;
    }
    yy_dh_c += 0x1;
    v = yy_dh_victim();
    if (v >= 0)
    {
        yy_share(yy_slot, 2, (float)(k + 0x8 * (v + 0x1)));
        yy_dh_c = 0x100;
    }
}

// the frame cap of a paired motion (yy_hi_pre_last: the Stand-on up special's before its launch); -1 none
float yy_pre_cap(int hm)
{
    if (hm == 0x6a || hm == 0x92)
    {
        return yy_hi_pre_last();
    }
    return -1.0f;
}

// ... kept: at the cap he stands on it (rate 0), so the next frame's step never reaches the hit
void yy_pre_clamp(float cap)
{
    if (cap > 0 && MotionModuleF(0x1) > cap - 0.001f)
    {
        MotionModule(0x2713, cap);
        MotionModule(0x4, 0);
    }
}

// Request 2026-12-19 (1219p, "make Stand On side special's multihit segment slightly longer in duration"): the side
// special's (his SpecialS / HsSpecialAirS, Yuya's 0x25F / 0x260) rapid hits are on frames 16 - 35 and its finisher on
// 38 (tico game specials / hsspecialairs); from 16 to 38 Yuya's motion and his run at yy_s_mh_rate() (yuya.c's: the
// test checks they are the same), so the same 10 hits take 27.5 frames, not 22. His travel is on Yuya's frame
// (yy_trav), so it goes the same way, slower, with them.
float yy_s_mh_from()
{
    return 16.0f;
}

float yy_s_mh_to()
{
    return 38.0f;
}

float yy_s_mh_rate(float f)
{
    if (f > yy_s_mh_from() - 0.001f && f < yy_s_mh_to())
    {
        return 0.8f;
    }
    return 1.0f;
}

// Hitboxes phase: Yuya's motion (SLOTn_SHARED_3, after his Stand-on map) and frame (SLOTn_SHARED_4) pick and time his
// own. A paired motion starts on Yuya's frame and runs at rate 1 beside his; it is put back on Yuya's frame when the
// two drift more than a frame apart (hitlag on one side). A motion with no pair: the idle.
void yy_follow()
{
    int ym;
    int hm;
    float yf;
    float yr;
    float cap;
    float rate;
    yy_hi_live(0);                          // 1219p: the up special's hit only from its launch (yy_hi_pre_last)
    ym = (int)yy_shared(yy_slot, 3);
    yf = yy_shared(yy_slot, 4);
    yr = yy_shared(yy_slot, 3) - (float)ym;  // phase 4: Yuya's smash charge (his AttackModule power - 1) in the fraction
    if (ym != 0x257 && ym != 0x258 && ym != 0x268)
    {
        yr = 0;                             // (the side special's fraction is its charge: his travel, yy_trav)
    }
    AttackModule(0x2728, 1.0f + yr);        // his hits take Yuya's charge (Luma's come natively; HS's statuses are MSC)
    yy_chain_report();                      // bug 1216 G9
    hm = yy_hs_motion(ym);
    if (hm < 0)
    {
        yy_last_yf = -1.0f;
        if (MotionModule(0x7) != yy_motion || MotionModule(0x2712))
        {
            yy_cut(yy_motion);              // the move cut short: its hitboxes with it
            func_24(yy_motion, 0, 1.0f);
        }
        return;
    }
    cap = yy_pre_cap(hm);
    if (cap > 0 && yf > cap)
    {
        yf = cap;
    }
    rate = 1.0f;
    if (yy_ac_on())
    {
        rate = yy_ac_rate();                // an autocombo tilt / smash: Yuya's motion is faster, his with it
    }
    if (ym == 0x25f || ym == 0x260)
    {
        rate = yy_s_mh_rate(yf);            // 1219p: the side special's multihit, as Yuya's
    }
    if (MotionModule(0x7) != hm)
    {
        yy_cut(hm);                         // the move cut short (or another started): its hitboxes with it
        AttackModule(0x272e, 1.0f);         // REACTION_MUL back to 1: a chained normal's script sets its own (G9)
        MotionModule(0x1, hm, yf, rate);
        yy_last_yf = yf;
        yy_pre_clamp(cap);
        return;
    }
    if (yy_restart_due(ym, yf))
    {
        yy_restart(hm, yf, rate);           // 1219p: the same move again (IASA into itself): its scripts from the start
        yy_last_yf = yf;
        yy_pre_clamp(cap);
        return;
    }
    // phase 4: Yuya's frame standing still (a smash attack's charge hold, hitlag): Highway Star holds that frame too
    if (yf - yy_last_yf < 0.01f && yy_last_yf - yf < 0.01f)
    {
        yy_charge_shake(ym);
        MotionModule(0x4, 0);
        if (MotionModuleF(0x1) - yf > 0.5f || yf - MotionModuleF(0x1) > 0.5f)
        {
            MotionModule(0x2713, yf);
        }
    }
    else
    {
        MotionModule(0x4, rate);
        if (MotionModuleF(0x1) - yf > 1.5f || yf - MotionModuleF(0x1) > 1.5f)
        {
            MotionModule(0x2713, yf);
        }
    }
    yy_last_yf = yf;
    yy_pre_clamp(cap);
}

// a Stand-on attack (Yuya's StandOn motions 0x253 - 0x264, the follow-ups 0x265 / 0x266: exe step yuya_motions2, the
// borrowed moves' 0x267 - 0x269: exe step yuya_motions3), shown (phase 2: it set offset 0; phase 4: no longer used for
// the place, which is ASBR's live offset for every motion)
int yy_attacking()
{
    int ym;
    if (yy_slot < 0 || yy_shared(yy_slot, 0) < 0.5f || yy_shared(yy_slot, 1) > 0.5f)
    {
        return 0;
    }
    ym = (int)yy_shared(yy_slot, 3);
    if (ym >= 0x253 && ym <= 0x269)
    {
        return 0x1;
    }
    return 0;
}

// Yuya's motion -> Highway Star's (fighters/yuya motions' yuya_motions.json "tico": each Highway Star motion and the
// Yuya motions it goes with; 121 - 147 the motions exe step yuya_motions appended, 148 - 149 yuya_motions2); -1: none (his idle)
int yy_hs_motion(int m)
{
    if (m == 0x0)
    {
        return 0x24;    // A00Wait1 -> A00Wait1
    }
    if (m == 0x5)
    {
        return 0x79;    // A00WaitItem -> A00HsWaitItem
    }
    if (m == 0xa)
    {
        return 0x7c;    // A01WalkSlow -> A01HsWalkSlow
    }
    if (m == 0xb)
    {
        return 0x7b;    // A01WalkMiddle -> A01HsWalkMiddle
    }
    if (m == 0xc)
    {
        return 0x7a;    // A01WalkFast -> A01HsWalkFast
    }
    if (m == 0x10)
    {
        return 0x2b;    // A01Turn -> A01Turn
    }
    if (m == 0x11)
    {
        return 0x28;    // A02Dash -> A02Dash
    }
    if (m == 0x12)
    {
        return 0x29;    // A02Run -> A02Run
    }
    if (m == 0x16)
    {
        return 0x2c;    // A02TurnRun -> A02TurnRun
    }
    if (m == 0x18)
    {
        return 0x30;    // A03JumpSquat -> A03JumpSquat
    }
    if (m == 0x19)
    {
        return 0x7f;    // A03JumpF -> A03HsJumpF
    }
    if (m == 0x1a)
    {
        return 0x7f;    // A03JumpF -> A03HsJumpF
    }
    if (m == 0x1b)
    {
        return 0x7e;    // A03JumpB -> A03HsJumpB
    }
    if (m == 0x1c)
    {
        return 0x7e;    // A03JumpB -> A03HsJumpB
    }
    if (m == 0x1d)
    {
        return 0x7d;    // A03JumpAerialF -> A03HsJumpAerialF
    }
    if (m == 0x24)
    {
        return 0x80;    // A04Fall -> A04HsFall
    }
    if (m == 0x25)
    {
        return 0x85;    // A04FallF -> A04HsFallF
    }
    if (m == 0x26)
    {
        return 0x84;    // A04FallB -> A04HsFallB
    }
    if (m == 0x27)
    {
        return 0x81;    // A04FallAerial -> A04HsFallAerial
    }
    if (m == 0x28)
    {
        return 0x83;    // A04FallAerialF -> A04HsFallAerialF
    }
    if (m == 0x29)
    {
        return 0x82;    // A04FallAerialB -> A04HsFallAerialB
    }
    if (m == 0x33)
    {
        return 0x86;    // A05Squat -> A05HsSquat
    }
    if (m == 0x34)
    {
        return 0x88;    // A05SquatWait -> A05HsSquatWait
    }
    if (m == 0x39)
    {
        return 0x87;    // A05SquatRv -> A05HsSquatRv
    }
    if (m == 0x3a)
    {
        return 0x32;    // A05LandingLight -> A05LandingLight
    }
    if (m == 0x3b)
    {
        return 0x31;    // A05LandingHeavy -> A05LandingHeavy
    }
    if (m == 0x47)
    {
        return 0x8a;    // B00GuardOn -> B00HsGuardOn
    }
    if (m == 0x48)
    {
        return 0x89;    // B00Guard -> B00HsGuard
    }
    if (m == 0x4c)
    {
        return 0x8c;    // B02EscapeF -> B02HsEscapeF
    }
    if (m == 0x4d)
    {
        return 0x8b;    // B02EscapeB -> B02HsEscapeB
    }
    if (m == 0x19b)
    {
        return 0x80;    // A04Fall -> A04HsFall
    }
    if (m == 0x23d)
    {
        return 0x91;    // D02SpecialHi -> D02HsOffSpecialHi
    }
    if (m == 0x23e)
    {
        return 0x91;    // D02SpecialHi -> D02HsOffSpecialHi
    }
    if (m == 0x23f)
    {
        return 0x91;    // D02SpecialHi -> D02HsOffSpecialHi
    }
    if (m == 0x240)
    {
        return 0x91;    // D02SpecialHi -> D02HsOffSpecialHi
    }
    if (m == 0x253)
    {
        return 0x8;    // C00StandOnAttack11 -> C00Attack11
    }
    if (m == 0x254)
    {
        return 0xd;    // C00StandOnAttackDash -> C00AttackDash
    }
    if (m == 0x255)
    {
        return 0x13;    // C01StandOnAttackS3S -> C01AttackS3S
    }
    if (m == 0x256)
    {
        return 0x15;    // C02StandOnAttackLw3 -> C02AttackLw3
    }
    if (m == 0x257)
    {
        return 0x17;    // C03StandOnAttackS4S -> C03AttackS4S
    }
    if (m == 0x258)
    {
        return 0x1c;    // C04StandOnAttackLw4 -> C04AttackLw4
    }
    if (m == 0x259)
    {
        return 0xf;    // C05StandOnAttackAirF -> C05AttackAirF
    }
    if (m == 0x25a)
    {
        return 0x11;    // C05StandOnAttackAirHi -> C05AttackAirHi (borrowed: Zero Suit Samus's up air)
    }
    if (m == 0x25b)
    {
        return 0x12;    // C05StandOnAttackAirLw -> C05AttackAirLw
    }
    if (m == 0x25c)
    {
        return 0xe;    // C05StandOnAttackAirN -> C05AttackAirN
    }
    if (m == 0x25d)
    {
        return 0x8d;    // D00StandOnSpecialAirN -> D00HsSpecialAirN
    }
    if (m == 0x25e)
    {
        return 0x8e;    // D00StandOnSpecialN -> D00HsSpecialN
    }
    if (m == 0x25f)
    {
        return 0x8f;    // D01StandOnSpecialAirS -> D01HsSpecialAirS
    }
    if (m == 0x260)
    {
        return 0x62;    // D01StandOnSpecialS -> D01SpecialS
    }
    if (m == 0x261)
    {
        return 0x92;    // D02StandOnSpecialAirHi -> D02HsSpecialAirHi
    }
    if (m == 0x262)
    {
        return 0x6a;    // D02StandOnSpecialHi -> D02SpecialHi
    }
    if (m == 0x263)
    {
        return 0x93;    // D03StandOnSpecialAirLw -> D03HsSpecialAirLw
    }
    if (m == 0x264)
    {
        return 0x72;    // D03StandOnSpecialLw -> D03SpecialLw
    }
    if (m == 0x265)
    {
        return 0x94;    // D00StandOnSpecialNHit -> D00HsSpecialNHit (bug 1216 G1; exe step yuya_motions2)
    }
    if (m == 0x267)
    {
        return 0x14;    // C02StandOnAttackHi3 -> C02AttackHi3 (borrowed: Peach's up tilt; exe step yuya_motions3)
    }
    if (m == 0x268)
    {
        return 0x1a;    // C04StandOnAttackHi4 -> C04AttackHi4 (borrowed: Ganondorf's up smash)
    }
    if (m == 0x269)
    {
        return 0x16;    // C05StandOnAttackAirB -> C03AttackS4Hi (borrowed: Ganondorf's forward air turned round;
    }                   // Luma's AttackAirB 0x10 is the side special's footprint carrier)
    if (m == 0x266)
    {
        return 0x95;    // C00StandOnAttackDashHit -> C00HsAttackDashHit (bug 1216 G7)
    }
    return -1;
}

int yy_pre()
{
    StatusModule(0x5, 0x5, 0x2, 0, 0, 0, 0, 0, 0, 0);
    return 0;
}

void yy_main()
{
    func_24(0x3d, 0, 1.0f);
    yy_pin();
    callFunc3(yy_loop);
}

void yy_loop()
{
    return 0;
}

void yy_end()
{
}

// every status: the pinned idle (Rosalina's own, registered before, are replaced)
void yy_register()
{
    int s;
    s = 0;
    while (s < 0x32)
    {
        sv_set_mem(0x1, 0, s, yy_pre);
        sv_set_mem(0x1, 0x1, s, yy_main);
        sv_set_mem(0x1, 0x2, s, yy_end);
        sv_set_mem(0x1, 0x3, s, 0);
        sv_set_mem(0x1, 0x4, s, 0);
        sv_set_mem(0x1, 0x6, s, 0);
        s += 1;
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Phase 4: the Stand-on specials, Highway Star's side (yuya.c "Phase 4: the Stand-on specials": the modes in Yuya's
// VAR_31 = SLOTn_SHARED_7, their data in VAR_28 / VAR_30 = SHARED_4 / 6).
// - Stand Rush (mode 1, Yuya's shield in the side / down special's window): he stays where he is and plays his attack
//   on alone (his motion at rate 1, its own hitboxes, power 1), with a hurtbox; its end -> mode 2 (Yuya: Stand off).
// - Up special (mode 3 Yuya's launch, VAR_28 / VAR_30 the travel vector): he flies it at yy_tv_speed() a frame with
//   the up special's paired motion (from its hit frame 27, its 17 frames stretched over the flight), a hurtbox and
//   its hitboxes. A floor met going down: he slides along it with the distance left. A wall: a floor within reach
//   over it is a ledge. A solid floor's edge crossed going over it, or slid off: a ledge. A ledge -> mode 5 (the
//   stage on its right) / 7 (left) with its point in VAR_28 / VAR_30; the distance used up, a ceiling, a wall with
//   no ledge in reach, a wall met sliding -> mode 6. Modes 5 - 7 he holds where he is until Yuya ends the mode.
// - Hit while away (a status change: every one of his statuses is the pinned idle, so a hit is the only way one
//   changes; or his damage going up): VAR_30 = the damage he took, mode 9 -> Yuya takes that damage, Stand off.
// The line tests are the stage line test's variables (tools/line_test_cave.py; LINE_TEST 1 every line, 3 solid only).
// ---------------------------------------------------------------------------------------------------------------

int yy_sp_on;               // a split (mode 1 / 2) running
float yy_sp_ym;             // Yuya's motion (+ charge) at its start: his own travel goes on (yy_trav_out)
float yy_sp_f0;             // his frame at its start
float yy_sp_lr;
int yy_sp_st;               // his status at its start (a change = a hit)
int yy_sp_m;                // his motion at its start (another = his attack ended)
float yy_sp_x;              // where he stays
float yy_sp_y;
float yy_sp_z;
float yy_sp_dmg;            // his damage at its start
int yy_tv_on;               // the up special's travel running (mode 4 - 8)
int yy_tv_off;              // ... the Stand-off up special's (no flight back: mode 6 at its end)
int yy_tv_fx;               // its hit effect played (yy_tv_hit_fx)
int yy_tv_st;
int yy_tv_slide;            // 1: sliding along a floor
int yy_tv_t;                // its frames
float yy_tv_x;              // where he is
float yy_tv_y;
float yy_tv_z;
float yy_tv_dx;             // his way (unit)
float yy_tv_dy;
float yy_tv_left;           // the distance left
float yy_tv_sdir;           // sliding: -1 left, 1 right
float yy_tv_dmg;
// Request 2026-12-19 (1219p, "make it so Stand off up special isn't cancelled by leaving an edge and continues on its
// path"): a Stand-off flight from the ground ended at the first ledge he came to (flying over the stage's end:
// yy_box_ledge; sliding off a floor's end: yy_ledge / a platform's end: yy_tv_end), and Yuya, on the ground (no pull
// from there: yuya.c yy_hi_loop), ended the move with it, the hits not out yet. 1: this is one (Stand off, Yuya on the
// ground at the launch: his SITUATION, position variable 0x16, 0): no ledges; off a floor's end he flies on along the
// floor's way with what is left, and only a wall (or the distance, or his frames) ends it. A flight from the air is the
// recovery: its ledge pull is kept.
int yy_tv_gnd;
float yy_tv_rate;          // 1219p: the Stand-on flight's motion rate (yy_tv_rate_of, yy_tv_pose)
float yy_lt_x;              // the last line test's point
float yy_lt_y;
int yy_lt_kind;             // ... its line's kind (1 floor, 2 wall, 3 ceiling)

// forward travel of the command grab (ASBR units, M strength: spa_08_str's FWDVELOCITY 15 x 6 anm frames)
float yy_n_travel()
{
    return yy_vl(52);   // vl group 17 field 52 (90)
}

// up special: his travel speed (units a frame, x Yuya's size), ASBR's SPA_S_11 ME_FWDVELOCITY_SET L 20 / M 30 / H 40 cm
// per 1/30 s (v / 2 cm = v / 20 units a 60 fps frame: L 1, M 1.5, H 2), by the charge: the distance's place between
// yuya.c's yy_hi_dist_min() and yy_hi_dist_max() (the same values here) picks it from yy_tv_speed_l() (uncharged) to
// yy_tv_speed_h() (full). Phase 4 had 4 (open then): too fast (the user); the phase 4 fix 1 (L) - 2 (H): "extremely
// slow" (bug 1216 G2). Now 1.5 - 3: the uncharged flight is ASBR's M one (M's 33 units at M's 1.5: 22 frames, SPA_S_11's
// anm 13 - 24), the full charge's 139.3 in 46 frames (a stand-in: ASBR has no charge). Request 2026-12-19 (README
// "Stand-on tuning"): Stand on 40 (27 frames at 1.5) - 110 (37 frames at 3), charged over 40 frames (was 33 - 139.3
// over 60); Stand off unchanged (yy_tvo_dmax).
float yy_tv_sp;             // this travel's speed (yy_launch)

float yy_tv_dmin()
{
    return WorkModuleF(0, 0x8000006);   // Yuya's vl group 16 field 6 (yuya.c yy_hi_dist_min, 40; was 33)
}

float yy_tv_dmax()
{
    return WorkModuleF(0, 0x8000008);   // Yuya's vl group 16 field 8 (yy_hi_dist_max: Stand on, 110; was 139.297)
}

// Stand off: the longest travel (yuya.c yy_hio_dist_max; field 8's old value, now the Stand-on one's)
float yy_tvo_dmax()
{
    return 139.297f;
}

float yy_tv_speed_l()
{
    return yy_vl(35);   // vl group 17 field 35 (1.5; bug 1216 G2, was 1.0)
}

float yy_tv_speed_h()
{
    return yy_vl(37);   // vl group 17 field 37 (3.0; bug 1216 G2, was 2.0)
}

float yy_tv_speed_of(float l)
{
    return yy_lerp(yy_tv_speed_l(), yy_tv_speed_h(), (l - yy_tv_dmin()) / (yy_tv_dmax() - yy_tv_dmin())) * yy_scale();
}

float yy_tv_speed()
{
    return yy_tv_sp;
}

// up special: Highway Star's ledge box (x his size, yy_scale()), from his position (feet): forward along his way (his
// facing when he goes straight up / down) to yy_tv_box_front(), behind to yy_tv_box_back(), from yy_tv_box_low() to
// yy_tv_box_high() over his feet. Base: Yuya's own ledge-grab box (Rosalina's fighter_param_vl group 7 entry 0:
// x 0, y 9, w 15, h 14, the Sm4sh_params "Ledge_grabbox" sheet), as Fall / the specials check it (cliff check kind 4:
// mode 2, 0.6 w behind; docs/native-notes.md "Ledge boxes"): front 15, behind 9, top 23. Its bottom is taken down
// from 9 to 4 under his feet (a fighter's box sits at his hands; Highway Star is the one flying to the ledge, a ledge
// at his own height or just under him is in reach). Phase 4 had a point (his feet) and 25 over a wall he touched.
float yy_tv_box_front()
{
    return yy_vl(41);   // vl group 17 field 41 (15)
}

float yy_tv_box_back()
{
    return yy_vl(42);   // vl group 17 field 42 (9)
}

float yy_tv_box_low()
{
    return -4.0f;
}

float yy_tv_box_high()
{
    return yy_vl(43);   // vl group 17 field 43 (23)
}

// the box's probes: one every this much (x his size)
float yy_tv_box_step()
{
    return 2.5f;
}

// safety: the travel's frames at most
int yy_tv_max()
{
    return 0x78;
}

// a line test in world space (all: passable platforms counted); its point / kind in yy_lt_*
int yy_lt(float x0, float y0, float x1, float y1, int all)
{
    WorkModule(0, x0, 0x0f0003d0);
    WorkModule(0, y0, 0x0f0003d1);
    WorkModule(0, x1, 0x0f0003d2);
    WorkModule(0, y1, 0x0f0003d3);
    if (all)
    {
        WorkModule(0, 1.0f, 0x0f0003d4);
    }
    else
    {
        WorkModule(0, 3.0f, 0x0f0003d4);
    }
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f)
    {
        return 0;
    }
    yy_lt_x = WorkModuleF(0, 0x0f0003d6);
    yy_lt_y = WorkModuleF(0, 0x0f0003d7);
    yy_lt_kind = (int)WorkModuleF(0, 0x0f0003d8);
    return 0x1;
}

float yy_sgn(float v)
{
    if (v < 0)
    {
        return -1.0f;
    }
    return 1.0f;
}

// 1: the mode holds him (the pin's follow is skipped)
int yy_modes()
{
    float md;
    md = yy_shared(yy_slot, 7);
    if (md > 0.5f && md < 2.5f)
    {
        yy_tv_on = 0;
        yy_split(md);
        return 0x1;
    }
    yy_sp_on = 0;
    if (md > 2.5f && md < 8.5f)
    {
        yy_travel(md);
        return 0x1;
    }
    yy_tv_on = 0;
    if (md > 10.5f)
    {
        if (yy_shared(yy_slot, 0) > 0.5f)
        {
            yy_fp_clean();                  // the Stand on (Yuya's VAR_31 not yet 0): the footprints over at once
            return 0;
        }
        yy_fp(md);                          // Stand off: the side / down special's footprints
        return 0x1;
    }
    if (yy_fp_md != 0 && yy_shared(yy_slot, 0) > 0.5f)
    {
        yy_fp_clean();                      // the Stand on with footprints out (a mode, the neutral's carrier)
    }
    yy_fp_md = 0;
    if (md > 8.5f)
    {
        HitModule(0x2710, 0x3);             // hit: he waits where he is for Yuya's Stand off
        AttackModule(0x2719);
        return 0x1;
    }
    return 0;
}

// hit while away: 1 (mode 9, VAR_30 = the damage he took)
int yy_hit(int st, float dmg)
{
    float d;
    d = DamageModuleF(0) - dmg;
    if (StatusModule(0) != st || d > 0.01f)
    {
        if (d < 0)
        {
            d = 0;
        }
        yy_share(yy_slot, 6, d);
        yy_share(yy_slot, 7, 9.0f);
        HitModule(0x2710, 0x3);
        AttackModule(0x2719);
        return 0x1;
    }
    return 0;
}

// his travel since the split started (world units)
float yy_sp_trav(float f)
{
    int ym;
    float q;
    ym = (int)yy_sp_ym;
    q = yy_sp_ym - (float)ym;
    if (f < yy_sp_f0)
    {
        f = yy_sp_f0;
    }
    return (yy_trav_out(ym, f, q) - yy_trav_out(ym, yy_sp_f0, q)) * 0.1f * yy_scale();
}

void yy_split(float md)
{
    if (yy_sp_on == 0)
    {
        yy_sp_on = 0x1;
        yy_sp_x = PostureModuleF(0x1);
        yy_sp_y = PostureModuleF(0x2);
        yy_sp_z = yy_slot_pos(yy_slot, 2);
        yy_sp_st = StatusModule(0);
        yy_sp_m = MotionModule(0x7);
        yy_sp_dmg = DamageModuleF(0);
        yy_sp_ym = yy_shared(yy_slot, 3);
        yy_sp_f0 = MotionModuleF(0x1);
        yy_sp_lr = PostureModuleF(0);
    }
    // phase 4 fix: his ASBR travel goes on alone on his own frame (side special: on at its speed to its GOBACK frame)
    PostureModule(0x2714, yy_sp_x + yy_sp_lr * yy_sp_trav(MotionModuleF(0x1)), yy_sp_y, yy_sp_z);
    yy_vis(0x1);
    if (md > 1.5f)
    {
        HitModule(0x2710, 0x3);             // his attack has ended: he waits for Yuya's Stand off
        AttackModule(0x2719);
        return;
    }
    if (yy_hit(yy_sp_st, yy_sp_dmg))
    {
        return;
    }
    HitModule(0x2710, 0);
    AttackModule(0x2728, 1.0f);
    MotionModule(0x4, 1.0f);
    if (yy_sp_m == 0x62 || yy_sp_m == 0x8f)
    {
        MotionModule(0x4, yy_s_mh_rate(MotionModuleF(0x1)));   // 1219p: the side special's multihit (yy_follow's)
    }
    if (MotionModule(0x2712) || MotionModule(0x7) != yy_sp_m)
    {
        yy_share(yy_slot, 7, 2.0f);
        HitModule(0x2710, 0x3);
        AttackModule(0x2719);
    }
}

// mode 3: his flight starts where he is (Yuya has turned to his aim)
void yy_launch()
{
    float dx;
    float dy;
    float l;
    int hm;
    dx = yy_shared(yy_slot, 4);
    dy = yy_shared(yy_slot, 6);
    l = MathF(0, dx * dx + dy * dy);
    if (l < 0.01f)
    {
        dx = 0;
        dy = 1.0f;
        l = 1.0f;
    }
    yy_tv_dx = dx / l;
    yy_tv_dy = dy / l;
    yy_tv_left = l;
    yy_tv_sp = yy_tv_speed_of(l);
    if (yy_off_hi((int)yy_shared(yy_slot, 3)))
    {
        yy_tv_sp = yy_tvo_speed_of(l);      // Stand off: SPA_04's speeds
    }
    yy_tv_x = PostureModuleF(0x1);
    yy_tv_y = PostureModuleF(0x2);
    yy_tv_z = yy_slot_pos(yy_slot, 2);
    yy_tv_st = StatusModule(0);
    yy_tv_dmg = DamageModuleF(0);
    yy_tv_slide = 0;
    yy_tv_t = 0;
    yy_tv_on = 0x1;
    yy_tv_off = yy_off_hi((int)yy_shared(yy_slot, 3));
    yy_tv_gnd = 0;
    if (yy_tv_off && yy_slot_q(yy_slot, 0x16) < 0.5f)
    {
        yy_tv_gnd = 0x1;                    // 1219p: from the ground, Stand off: no ledges (yy_fly / yy_slide)
    }
    yy_tv_fx = 0;
    yy_hc_mask = 0;
    if ((yy_tv_dx > 0.05f || yy_tv_dx < -0.05f) && PostureModuleF(0) != yy_sgn(yy_tv_dx))
    {
        PostureModule(0x1);
        PostureModule(0x2);
    }
    // bug 1216 G2: the flight's motion plays at rate 1 (ASBR's clip speed over its FWDVELOCITY anm frames: SPA_S_11
    // 1.0 over anm 14 - 24, SPA_04 1.0 over anm 3 - 20); phase 4 stretched its hit frames over the flight (17 / n,
    // 23 / n: 0.24 - 0.6). It stands on yy_tv_hold_f() / yy_tvo_hold_f() for the rest of the flight (yy_tv_pose).
    hm = yy_hs_motion((int)yy_shared(yy_slot, 3));
    if (hm >= 0)
    {
        if (hm == 0x91)
        {
            MotionModule(0x1, hm, 34.0f, 1.0f);    // Stand off: SPA_04's three hits (game 35 / 45 / 55)
        }
        else
        {
            // 1219p: from the charge's pose (frame 20) and its hit (FRAME 19, live from here: yy_hi_live) the motion
            // plays on through the flight, at yy_tv_rate: its dive (22 - 44) over the flight, held on
            // yy_tv_fly_last() (43.5, the hit still live) if the flight goes on longer (yy_tv_pose)
            yy_hi_live(1.0f);
            yy_tv_rate = yy_tv_rate_of(yy_tv_left / yy_tv_sp);
            MotionModule(0x1, hm, yy_tv_hold_f(), yy_tv_rate);
        }
    }
    AttackModule(0x2728, 1.0f);
    yy_share(yy_slot, 7, 4.0f);
}

// a ledge at (x, y), the stage on side sd (1 right, -1 left): mode 5 / 7
void yy_ledge(float x, float y, float sd)
{
    yy_share(yy_slot, 4, x);
    yy_share(yy_slot, 6, y);
    if (sd > 0)
    {
        yy_share(yy_slot, 7, 5.0f);
    }
    else
    {
        yy_share(yy_slot, 7, 7.0f);
    }
    AttackModule(0x2719);
}

void yy_tv_end()
{
    yy_share(yy_slot, 7, 6.0f);
    if (yy_tv_off == 0)
    {
        yy_share(yy_slot, 7, 8.0f);         // Stand on: he flies back to Yuya first (yy_ur_step), then mode 6
    }
    AttackModule(0x2719);
}

// a floor's edge x at height y, between x0 (off it) and x1 (over it): the solid wall under its top; x1 when none
float yy_edge(float x0, float x1, float y)
{
    if (yy_lt(x0, y - 0.5f, x1, y - 0.5f, 0))
    {
        return yy_lt_x;
    }
    return x1;
}

// one probe of the ledge box: a solid line test down at x from top to bot: 1 a floor (its height in yy_pb_y), 2 another
// line (a wall / the stage's underside: not open), 0 nothing (open air)
float yy_pb_y;

int yy_probe(float x, float top, float bot)
{
    if (yy_lt(x, top, x, bot, 0))
    {
        if (yy_lt_kind == 0x1)
        {
            yy_pb_y = yy_lt_y;
            return 0x1;
        }
        return 0x2;
    }
    return 0;
}

// a ledge between xe (open) and xf (a floor at fy): the floor's end, the stage on side s; 1 when Highway Star at (x, y)
// reaches it from outside the stage (an L path: level from his feet to 1 off the ledge, then up / down to just over it,
// both clear: no ledge through the stage)
float yy_bx_x;
float yy_bx_y;
float yy_bx_s;
float yy_bx_d;

void yy_box_cand(float x, float y, float xe, float xf, float fy, float s, float top, float bot)
{
    float m;
    float ox;
    float d;
    int i;
    i = 0;
    while (i < 0x4)
    {
        m = (xe + xf) * 0.5f;
        if (yy_probe(m, top, bot) == 0x1 && yy_pb_y > fy - 2.0f && yy_pb_y < fy + 2.0f)
        {
            xf = m;
        }
        else
        {
            xe = m;
        }
        i += 0x1;
    }
    if (yy_lt(xe, fy - 0.5f, xf, fy - 0.5f, 0))
    {
        xf = yy_lt_x;                       // the wall under its top: the exact edge
    }
    ox = xf - s;
    if (yy_lt(x, y, ox, y, 0) || yy_lt(ox, y, ox, fy + 1.0f, 0))
    {
        return;                             // the stage between them: not from here
    }
    d = (xf - x) * (xf - x) + (fy - y) * (fy - y);
    if (d < yy_bx_d)
    {
        yy_bx_d = d;
        yy_bx_x = xf;
        yy_bx_y = fy;
        yy_bx_s = s;
    }
}

// the ledge box at (x, y), way sd (1 right, -1 left): the nearest ledge in it -> mode 5 / 7 (1). A ledge is the end of a
// solid floor inside the box with open air beside it, reached from outside the stage; none while he is over a floor
// (the floor under his own feet in the box: he is above the stage, not at its side)
int yy_box_ledge(float x, float y, float sd)
{
    float sc;
    float xl;
    float xr;
    float top;
    float bot;
    float st;
    float cx;
    float px;
    float pfy;
    int n;
    int i;
    int k;
    int pk;
    sc = yy_scale();
    if (sd > 0)
    {
        xl = x - yy_tv_box_back() * sc;
        xr = x + yy_tv_box_front() * sc;
    }
    else
    {
        xl = x - yy_tv_box_front() * sc;
        xr = x + yy_tv_box_back() * sc;
    }
    top = y + yy_tv_box_high() * sc;
    bot = y + yy_tv_box_low() * sc;
    if (yy_probe(x, top, bot) == 0x1 && yy_pb_y < y + 1.0f)
    {
        return 0;
    }
    n = (int)((xr - xl) / (yy_tv_box_step() * sc)) + 0x1;
    st = (xr - xl) / (float)n;
    yy_bx_d = 1000000.0f;
    i = 0;
    pk = 0x2;
    px = xl;
    pfy = 0;
    while (i <= n)
    {
        cx = xl + st * (float)i;
        k = yy_probe(cx, top, bot);
        if (k == 0x1 && pk == 0)
        {
            yy_box_cand(x, y, px, cx, yy_pb_y, 1.0f, top, bot);
        }
        else if (k == 0 && pk == 0x1)
        {
            yy_box_cand(x, y, cx, px, pfy, -1.0f, top, bot);
        }
        if (k == 0x1)
        {
            pfy = yy_pb_y;
        }
        pk = k;
        px = cx;
        i += 0x1;
    }
    if (yy_bx_d > 999999.0f)
    {
        return 0;
    }
    yy_ledge(yy_bx_x, yy_bx_y, yy_bx_s);
    return 0x1;
}

// his way's side: along x, or his facing when he goes (nearly) straight up / down
float yy_tv_side()
{
    if (yy_tv_dx > 0.05f || yy_tv_dx < -0.05f)
    {
        return yy_sgn(yy_tv_dx);
    }
    return PostureModuleF(0);
}

void yy_fly(float sp)
{
    float nx;
    float ny;
    int all;
    nx = yy_tv_x + yy_tv_dx * sp;
    ny = yy_tv_y + yy_tv_dy * sp;
    all = 0;
    if (yy_tv_dy < -0.2f)
    {
        all = 0x1;                          // going down he lands on platforms too
    }
    if (yy_lt(yy_tv_x, yy_tv_y, nx, ny, all))
    {
        yy_tv_left = yy_tv_left - MathF(0, (yy_lt_x - yy_tv_x) * (yy_lt_x - yy_tv_x) + (yy_lt_y - yy_tv_y) * (yy_lt_y - yy_tv_y));
        yy_tv_x = yy_lt_x;
        yy_tv_y = yy_lt_y;
        if (yy_lt_kind == 0x1)
        {
            yy_tv_sdir = yy_tv_side();
            yy_tv_slide = 0x1;              // aimed at the ground: he slides on with what is left
            return;
        }
        // a wall / the stage's underside: the ledge box from just off it, else his end
        if (yy_tv_gnd == 0 && yy_box_ledge(yy_tv_x - yy_tv_dx * 0.5f, yy_tv_y - yy_tv_dy * 0.5f, yy_tv_side()))
        {
            return;
        }
        yy_tv_end();
        return;
    }
    yy_tv_x = nx;
    yy_tv_y = ny;
    yy_tv_left = yy_tv_left - sp;
    if (yy_tv_gnd == 0)
    {
        yy_box_ledge(yy_tv_x, yy_tv_y, yy_tv_side());   // (1219p: not from the ground, Stand off: yy_tv_gnd)
    }
}

void yy_slide(float sp)
{
    float nx;
    float lx;
    nx = yy_tv_x + yy_tv_sdir * sp;
    if (yy_lt(yy_tv_x, yy_tv_y + 1.0f, nx, yy_tv_y + 1.0f, 0) && yy_lt_kind == 0x2)
    {
        yy_tv_x = yy_lt_x - yy_tv_sdir * 0.5f;
        yy_tv_end();                        // a wall ahead stops him
        return;
    }
    if (yy_lt(nx, yy_tv_y + 3.0f, nx, yy_tv_y - 6.0f, 0x1) && yy_lt_kind == 0x1)
    {
        yy_tv_x = nx;
        yy_tv_y = yy_lt_y;
        yy_tv_left = yy_tv_left - sp;
        return;
    }
    if (yy_tv_gnd)
    {
        yy_tv_slide = 0;                    // 1219p: off the floor's end he flies on, level, the way he slid
        yy_tv_dx = yy_tv_sdir;
        yy_tv_dy = 0;
        yy_tv_x = nx;
        yy_tv_left = yy_tv_left - sp;
        return;
    }
    // off the floor's end: a solid floor's is a ledge (the stage behind him); a platform's has none
    if (yy_lt(yy_tv_x, yy_tv_y + 1.0f, yy_tv_x, yy_tv_y - 1.0f, 0))
    {
        lx = yy_edge(nx, yy_tv_x, yy_tv_y);
        yy_tv_x = lx;
        yy_ledge(lx, yy_tv_y, -yy_tv_sdir);
        return;
    }
    yy_tv_end();
}

// ---- up special, Stand off: the three hits link (report 2026-12-19; README "Up special (Stand off): hitlag and the
// carry")
// The user, after yuya_followups_1218: "Up special doesn't connect into its other hits". The causes: (1) his flight
// (yy_travel, run every frame from the pin, hitlag included) went on through his hitlag while his ACMD, his motion and
// the victim stood still: hit 1's ~7 frames of hitlag put him 8 - 16 units ahead of the frozen victim, and ate 8 - 16
// of the flight's distance, so (2) the uncharged flight (23.5 at 1 x 1.15 a frame: 20.4 frames) ended before motion
// frame 54 and hit 3 never came out; (3) angle 367 only gives the victim the hitbox's movement over the frame it hits
// (0 on a hitbox's first frame) and eases it in (docs/native-notes.md "Special angles 365 - 367", read from the code,
// unconfirmed), so it never matched him. Now: in his hitlag he stands still (yy_travel: StopModule(0x1), as Rosalina's
// own Luma and weapons/flash.c), the flight hovers at its end until hit 3's window is over (yy_hc_wait), and the hits
// carry their victims (yy_hc_carry: tools/vec_target.py's method, Sephiroth's up tilt, test 151, which the user
// confirmed): a fighter in hitstop / hitstun near hit 1's or hit 2's place is marked, and each frame out of hitlag it is
// moved a 1 / (frames left) part of the way to the next hit's place, so it is there on that hit's first frame.
int yy_hc_mask;             // the fighters the hits carry (a bit a player slot)

// HsOffSpecialHi's hits (tico game.bin after tools/yuya_upb_link_acmd.py; bone 0x7D1 = TransN, his feet): their first
// motion frame (each live 2 frames), their place (forward along his facing, up; x his size) and the end of hit 3's window
float yy_hc_hit_f(int n)
{
    if (n == 0)
    {
        return 34.0f;
    }
    if (n == 0x1)
    {
        return 44.0f;
    }
    return 54.0f;
}

float yy_hc_fwd(int n)
{
    if (n == 0)
    {
        return 7.5f;
    }
    if (n == 0x1)
    {
        return 7.0f;
    }
    return 5.5f;
}

float yy_hc_up(int n)
{
    if (n == 0)
    {
        return 12.0f;
    }
    if (n == 0x1)
    {
        return 12.0f;
    }
    return 15.5f;
}

float yy_hc_end_f()
{
    return 56.0f;
}

// a fighter's middle over its feet: the carried one's feet go this much under the hit's place (vec_target.py CENTRE)
float yy_hc_centre()
{
    return 8.0f;
}

// the marking box around the hit's place (x his size): half its width, from under his feet to over them
float yy_hc_box_x()
{
    return 15.0f;
}

float yy_hc_box_lo()
{
    return -10.0f;
}

float yy_hc_box_hi()
{
    return 26.0f;
}

float yy_hc_abs(float v)
{
    if (v < 0)
    {
        return -v;
    }
    return v;
}

// the Stand-off up special's flight (HsOffSpecialHi), before the end of hit 3's window
int yy_hc_on()
{
    if (MotionModule(0x7) == 0x91 && MotionModuleF(0x1) < yy_hc_end_f())
    {
        return 0x1;
    }
    return 0;
}

// 1: the flight waits at its end for hit 3 (its distance used up before motion frame 56)
int yy_hc_wait()
{
    return yy_hc_on();
}

int yy_hc_struck(int s)
{
    if (WorkModuleF(0, 0x0f00005b + 0x8 * s) > 0.5f || WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0.5f)
    {
        return 0x1;
    }
    return 0;
}

// on hit 1's and hit 2's frames (and the one after: a hit on a window's last frame): mark each fighter (not Yuya, not
// on his team) in hitstop or hitstun in the box around that hit's place
void yy_hc_mark()
{
    float f;
    float sc;
    float dx;
    float dy;
    int n;
    int s;
    int bit;
    int tm;
    f = MotionModuleF(0x1);
    n = -1;
    if (f >= yy_hc_hit_f(0) && f < yy_hc_hit_f(0) + 3.0f)
    {
        n = 0;
    }
    if (f >= yy_hc_hit_f(0x1) && f < yy_hc_hit_f(0x1) + 3.0f)
    {
        n = 0x1;
    }
    if (n < 0)
    {
        return;
    }
    sc = yy_scale();
    tm = yy_slot_team(yy_slot);
    s = 0;
    bit = 0x1;
    while (s < 0x8)
    {
        if (s != yy_slot && yy_slot_kind(s) >= 0 && yy_slot_pos(s, 3) != 0 && (tm < 0 || yy_slot_team(s) != tm)
            && yy_hc_struck(s) && (yy_hc_mask / bit) % 0x2 == 0)
        {
            dx = yy_slot_pos(s, 0) - (PostureModuleF(0x1) + PostureModuleF(0) * yy_hc_fwd(n) * sc);
            dy = yy_slot_pos(s, 1) - PostureModuleF(0x2);
            if (yy_hc_abs(dx) < yy_hc_box_x() * sc && dy > yy_hc_box_lo() * sc && dy < yy_hc_box_hi() * sc)
            {
                yy_hc_mask = yy_hc_mask + bit;
            }
        }
        s += 1;
        bit = bit * 0x2;
    }
}

// out of his hitlag: each marked fighter still in hitstun (not in its own hitstop) a 1 / (frames left) part of the way
// to the next hit's place (on that hit's window: all the way), its stage collision the air's so a floor doesn't hold it
void yy_hc_carry()
{
    float f;
    float sc;
    float lr;
    float x;
    float y;
    float tx;
    float ty;
    float k;
    float fh;
    int n;
    int s;
    int bit;
    if (yy_hc_mask == 0)
    {
        return;
    }
    f = MotionModuleF(0x1);
    n = 0x2;
    if (f < yy_hc_hit_f(0x1) + 2.0f)
    {
        n = 0x1;
    }
    fh = yy_hc_hit_f(n);
    k = 1.0f;
    if (fh - f > 1.0f)
    {
        k = 1.0f / (fh - f);
    }
    sc = yy_scale();
    lr = PostureModuleF(0);
    tx = PostureModuleF(0x1) + lr * yy_hc_fwd(n) * sc;
    ty = PostureModuleF(0x2) + (yy_hc_up(n) - yy_hc_centre()) * sc;
    s = 0;
    bit = 0x1;
    while (s < 0x8)
    {
        if ((yy_hc_mask / bit) % 0x2 == 0x1 && WorkModuleF(0, 0x0f00005b + 0x8 * s) < 0.5f
            && WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0.5f)
        {
            x = yy_slot_pos(s, 0);
            y = yy_slot_pos(s, 1);
            WorkModule(0, x + (tx - x) * k, 0x0f000020 + 0x4 * s);
            WorkModule(0, y + (ty - y) * k, 0x0f000021 + 0x4 * s);
            WorkModule(0, 5.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);
        }
        s += 1;
        bit = bit * 0x2;
    }
}

void yy_travel(float md)
{
    float sp;
    yy_vis(0x1);
    if (md < 3.5f || yy_tv_on == 0)
    {
        if (md > 4.5f)
        {
            HitModule(0x2710, 0x3);         // a mode he did not start: hold
            AttackModule(0x2719);
            return;
        }
        yy_launch();
    }
    PostureModule(0x2714, yy_tv_x, yy_tv_y, yy_tv_z);
    if (md > 7.5f)
    {
        if (yy_hit(yy_tv_st, yy_tv_dmg))
        {
            return;
        }
        HitModule(0x2710, 0);
        AttackModule(0x2719);
        yy_ur_step();                       // Stand on: his way back to Yuya (a hurtbox, no hits)
        yy_tv_pose(yy_shared(yy_slot, 7));  // (back: mode 6's pose at once)
        return;
    }
    if (md > 4.5f)
    {
        HitModule(0x2710, 0x3);             // at his end / ledge: he waits for Yuya
        yy_tv_pose(md);
        return;
    }
    if (yy_hit(yy_tv_st, yy_tv_dmg))
    {
        return;
    }
    HitModule(0x2710, 0);
    if (yy_hc_on())
    {
        yy_hc_mark();
        if (StopModule(0x1))
        {
            return;                         // Stand off, his hitlag: he stands still with his hits and the victim
        }
    }
    yy_tv_t += 0x1;
    sp = yy_tv_speed();
    if (sp > yy_tv_left)
    {
        sp = yy_tv_left;
    }
    if (yy_tv_left > 0.001f)
    {
        if (yy_tv_slide)
        {
            yy_slide(sp);
        }
        else
        {
            yy_fly(sp);
        }
    }
    PostureModule(0x2714, yy_tv_x, yy_tv_y, yy_tv_z);
    yy_tv_hit_fx();
    if (yy_shared(yy_slot, 7) > 3.5f && yy_shared(yy_slot, 7) < 4.5f && yy_hc_on())
    {
        yy_hc_carry();
    }
    if (yy_shared(yy_slot, 7) > 3.5f && yy_shared(yy_slot, 7) < 4.5f && (yy_tv_left < 0.01f || yy_tv_t >= yy_tv_max())
        && (yy_hc_wait() == 0 || yy_tv_t >= yy_tv_max()))
    {
        yy_tv_end();
    }
    yy_tv_pose(yy_shared(yy_slot, 7));
}

// bug 1216 G2: the flight's pose. While he flies (mode 4) his motion stands on its last hit frame (Stand on: game 43,
// its 26% hit live until 44's Remove_All_Hitboxes; Stand off: 57, after SPA_04's third hit); at his end / ledge it
// plays on at rate 1 (the hit is cleared there: yy_tv_end / yy_ledge).
// Request 2026-12-19 ("make the pose Highway Star holds during Stand on up special earlier in the animation before the
// slide begins", README "Stand-on tuning"): Stand on, D02SpecialHi's dive along the floor (head 3.6 up, the left hand
// 11.3 ahead) runs from frame 22 to 44; he now holds frame 20 (crouched, head 7.8 up, before it) from the launch
// (hit FRAME 19), through the flight and his way back (mode 8); at a ledge (5 / 7) it plays on from yy_tv_rest_f() 44
// (the dive skipped)
float yy_tv_hold_f()
{
    return 20.0f;
}

float yy_tv_rest_f()
{
    return 44.0f;
}

float yy_tvo_hold_f()
{
    return 57.0f;
}

// Request 2026-12-19 (1219p): Stand on, the flight's motion plays on from yy_tv_hold_f() (20) to here at yy_tv_rate
// (the flight's frames: yy_tv_rate_of), the hit (removed on 44) live all the way; a longer flight (a slide, his frames'
// cap) holds this frame. His way back (mode 8): the rest of the motion at rate 1, its last frame held.

float yy_tv_fly_last()
{
    return 43.5f;
}

float yy_tv_rate_of(float n)
{
    float r;
    if (n < 1.0f)
    {
        return 1.0f;
    }
    r = (yy_tv_fly_last() - yy_tv_hold_f()) / n;
    if (r > 1.0f)
    {
        r = 1.0f;
    }
    return r;
}

void yy_tv_pose(float md)
{
    float last;
    if (md > 4.5f && (md < 7.5f || yy_tv_off))
    {
        if (yy_tv_off == 0 && MotionModuleF(0x1) < yy_tv_rest_f())
        {
            MotionModule(0x2713, yy_tv_rest_f());
        }
        MotionModule(0x4, 1.0f);
        return;
    }
    if (MotionModule(0x7) == 0x91)
    {
        last = yy_tvo_hold_f();
        if (MotionModuleF(0x1) > last - 0.001f)
        {
            MotionModule(0x2713, last);
            MotionModule(0x4, 0);
        }
        return;
    }
    if (md > 7.5f)
    {
        MotionModule(0x4, 1.0f);            // Stand on, his way back (1219p): the motion on to its end, held there
        if (MotionModule(0x2712))
        {
            MotionModule(0x4, 0);
        }
        return;
    }
    MotionModule(0x4, yy_tv_rate);
    last = yy_tv_fly_last();
    if (MotionModuleF(0x1) > last - 0.001f)
    {
        MotionModule(0x2713, last);
        MotionModule(0x4, 0);
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Request 2026-12-19 (README "Stand-on tuning"): the Stand-on up special "ha[s] to return to Yuya rather than
// teleporting back immediately". At the flight's end (yy_tv_end) or at a ledge Yuya can't be pulled to from the ground
// (yuya.c yy_hi_loop) he goes to mode 8: he flies back to Yuya's place (Yuya + his base STAND_MODE offset, vl group
// 17 fields 0 - 2: where yy_pin puts him once Yuya's next motion starts; Yuya's VAR_28 is the travel then, not his
// frame) at yy_ur_speed() a frame (x Yuya's size), facing his way, his hurtbox on (a hit there is a hit on Yuya:
// yy_hit), no hitboxes, his pose held (yy_tv_pose); there -> mode 6 (yuya.c ends the up special, he follows again).
// Yuya waits in the up special's end pose meanwhile (yy_hi_loop phase 2; yy_hi_travel_max() the safety). The Stand off
// is unchanged (his footprint flight is hidden: mode 6 at once).
// ---------------------------------------------------------------------------------------------------------------
float yy_ur_speed()
{
    return 4.0f;            // units a frame x Yuya's size (the flight's: 1.5 uncharged - 3 full)
}

void yy_ur_step()
{
    float lr;
    float tx;
    float ty;
    float dx;
    float dy;
    float l;
    float sp;
    lr = yy_slot_pos(yy_slot, 3);
    if (lr == 0)
    {
        lr = 1.0f;
    }
    tx = yy_slot_pos(yy_slot, 0) + yy_place_fwd(0, 0) * 0.1f * yy_scale() * lr;
    ty = yy_slot_pos(yy_slot, 1) + yy_live(0, 0, 0x1) * 0.1f * yy_scale();
    dx = tx - yy_tv_x;
    dy = ty - yy_tv_y;
    l = MathF(0, dx * dx + dy * dy);
    sp = yy_ur_speed() * yy_scale();
    yy_tv_z = yy_slot_pos(yy_slot, 2);
    if (l <= sp)
    {
        yy_tv_x = tx;
        yy_tv_y = ty;
        PostureModule(0x2714, yy_tv_x, yy_tv_y, yy_tv_z);
        if (PostureModuleF(0) != lr)
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
        yy_share(yy_slot, 7, 6.0f);         // back at Yuya: yuya.c ends the up special
        return;
    }
    yy_tv_x = yy_tv_x + dx / l * sp;
    yy_tv_y = yy_tv_y + dy / l * sp;
    PostureModule(0x2714, yy_tv_x, yy_tv_y, yy_tv_z);
    if ((dx > 0.5f || dx < -0.5f) && PostureModuleF(0) != yy_sgn(dx))
    {
        PostureModule(0x1);
        PostureModule(0x2);
    }
}

// the Stand-on up special's hit effect (0x34A0032, the effect script's polls of frames 27 - 45 before: his motion is
// now held on frame 20, where a script waits): once, on the flight's first hit on a hurtbox (AttackModule 0x2726 2,
// this frame's), size 0.5 x his size, drawn on the fighter hit (README "Hit effects on the victim", 1219o: the victim's
// body point nearest his hitbox, TransN + 6 up x his size: forward within 3.5 of the victim's place, 2 - 13 over its
// feet; the victim yy_tv_fx_victim: the nearest fighter in hitstop / hitstun, not Yuya or his team, within 30 x his
// size; nobody: the hitbox's centre). The polls' QUAKE(3) is not played (no MSC call for it found: open).
float yy_tv_clamp(float v, float lo, float hi)
{
    if (v < lo)
    {
        return lo;
    }
    if (v > hi)
    {
        return hi;
    }
    return v;
}

int yy_tv_fx_victim(float bx, float by)
{
    int s;
    int best;
    int tm;
    float d;
    float bd;
    float dx;
    float dy;
    best = -1;
    bd = 30.0f * yy_scale();
    tm = yy_slot_team(yy_slot);
    s = 0;
    while (s < 0x8)
    {
        if (s != yy_slot && yy_slot_kind(s) >= 0 && yy_slot_pos(s, 3) != 0 && (tm < 0 || yy_slot_team(s) != tm)
            && yy_hc_struck(s))
        {
            dx = yy_slot_pos(s, 0) - bx;
            dy = yy_slot_pos(s, 1) + 7.5f - by;
            d = MathF(0, dx * dx + dy * dy);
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

void yy_tv_hit_fx()
{
    float bx;
    float by;
    float vx;
    float vy;
    int s;
    if (yy_tv_off || yy_tv_fx || yy_shared(yy_slot, 7) < 3.5f || yy_shared(yy_slot, 7) > 4.5f)
    {
        return;
    }
    if (AttackModule(0x2726, 0x2))
    {
        yy_tv_fx = 0x1;
        bx = PostureModuleF(0x1);
        by = PostureModuleF(0x2) + 6.0f * yy_scale();
        s = yy_tv_fx_victim(bx, by);
        if (s >= 0)
        {
            vx = yy_slot_pos(s, 0);
            vy = yy_slot_pos(s, 1);
            bx = vx + yy_tv_clamp(bx - vx, -3.5f, 3.5f);
            by = vy + yy_tv_clamp(by - vy, 2.0f, 13.0f);
        }
        EffectModule(0x3, 0x34a0032, bx, by, PostureModuleF(0x3), 0, 0, 0, 0.5f * yy_scale(), 0, 0xffffffff);
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Request 2026-12-19 (README "Stand-on tuning"): the links into a Stand-on move's last hit, as yy_hc_* (the Stand-off
// up special: tools/vec_target.py's method).
// - side special (D01SpecialS 0x62 / D01HsSpecialAirS 0x8f): "the final hit only connects if it is Stand rushed,
//   please make the multihits connect into the attack better as it sometimes misses at higher charges". Highway Star
//   follows Yuya's frame (yy_follow); the rapid hits' hitlag froze his script while Yuya's frame ran on, so his travel
//   (yy_trav: farther with the charge) and the finisher's single frame (38) passed the frozen victim. The rapid hits
//   now have no hitlag (DisableHitlag, tools/yuya_standon_tuning_acmd.py), and a fighter they hit (in hitstun, in
//   the marking box) is moved each frame a yy_lk_k() part of the way to the boxes' place (his model's forward 7.0 /
//   up 11.2, x his size: FK of D01SpecialS's boxes on bone 0x7D7, motion frames 16 - 37: forward 6.3 - 8.1), its feet
//   yy_hc_centre() under it; on the ground only along x (the rapid hits are 361 at set knockback 37: a grounded victim
//   stays grounded). Till the finisher (frame 38).
// - forward air (C05AttackAirF 0xf): its first hit an autolink (367, set knockback): the victim carried to the second
//   hit's place (forward 7.1 / up 11.2, frame 18) as yy_hc_carry does (a 1 / (frames left) part a frame), in the air.
// The hit's victims only (marked on a frame his attack hit a hurtbox: AttackModule 0x2726 2), not Yuya or his team,
// none in its own hitstop.
// ---------------------------------------------------------------------------------------------------------------
int yy_lk_mask;             // the fighters carried (a bit a player slot)
int yy_lk_m;                // the motion they were marked in

// 1 side special, 2 forward air, 0 none
int yy_lk_kind(int m)
{
    if (m == 0x62 || m == 0x8f)
    {
        return 0x1;
    }
    if (m == 0xf)
    {
        return 0x2;
    }
    return 0;
}

// the hits' frames: the marking window's start, the next hit's (the finisher / hit 2) frame
float yy_lk_from(int k)
{
    if (k == 0x1)
    {
        return 16.0f;
    }
    return 10.0f;
}

float yy_lk_to(int k)
{
    if (k == 0x1)
    {
        return 38.0f;
    }
    return 18.0f;
}

// the place carried to: forward, up (the boxes' centre over his feet, his model's units: x his size, yy_scale)
float yy_lk_fwd(int k)
{
    if (k == 0x1)
    {
        return 7.0f;
    }
    return 7.1f;
}

float yy_lk_up(int k)
{
    return 11.2f;
}

// the side special's part of the way a frame (the boxes move with him: a pull, not a path)
float yy_lk_k()
{
    return 0.6f;
}

void yy_lk_frame()
{
    int m;
    int k;
    float f;
    float sc;
    float lr;
    float tx;
    float ty;
    float x;
    float y;
    float dx;
    float dy;
    float c;
    int s;
    int bit;
    int tm;
    int air;
    if (yy_slot < 0)
    {
        yy_lk_mask = 0;
        return;
    }
    m = MotionModule(0x7);
    k = yy_lk_kind(m);
    f = MotionModuleF(0x1);
    if (k == 0 || f < yy_lk_from(k) - 0.5f || f > yy_lk_to(k) - 0.001f)
    {
        yy_lk_mask = 0;                     // out of the window (the next hit's frame on): no carry
        yy_lk_m = m;
        return;
    }
    if (m != yy_lk_m)
    {
        yy_lk_mask = 0;                     // another move
        yy_lk_m = m;
    }
    sc = yy_scale();
    lr = PostureModuleF(0);
    tx = PostureModuleF(0x1) + lr * yy_lk_fwd(k) * sc;
    ty = PostureModuleF(0x2) + (yy_lk_up(k) - yy_hc_centre()) * sc;
    c = yy_lk_k();
    if (k == 0x2)
    {
        c = 1.0f;
        if (yy_lk_to(k) - f > 1.0f)
        {
            c = 1.0f / (yy_lk_to(k) - f);
        }
    }
    tm = yy_slot_team(yy_slot);
    s = 0;
    bit = 0x1;
    while (s < 0x8)
    {
        if ((yy_lk_mask / bit) % 0x2 == 0 && AttackModule(0x2726, 0x2) && s != yy_slot && yy_slot_kind(s) >= 0
            && yy_slot_pos(s, 3) != 0 && (tm < 0 || yy_slot_team(s) != tm) && yy_hc_struck(s))
        {
            dx = yy_slot_pos(s, 0) - tx;
            dy = yy_slot_pos(s, 1) - PostureModuleF(0x2);
            if (yy_hc_abs(dx) < yy_hc_box_x() * sc && dy > yy_hc_box_lo() * sc && dy < yy_hc_box_hi() * sc)
            {
                yy_lk_mask = yy_lk_mask + bit;
            }
        }
        if ((yy_lk_mask / bit) % 0x2 == 0x1 && WorkModuleF(0, 0x0f00005b + 0x8 * s) < 0.5f
            && WorkModuleF(0, 0x0f000058 + 0x8 * s) > 0.5f)
        {
            x = yy_slot_pos(s, 0);
            y = yy_slot_pos(s, 1);
            air = 0x1;
            if (k == 0x1 && WorkModuleF(0, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6) < 4.5f)
            {
                air = 0;                    // side special, a grounded victim: along the floor only
            }
            WorkModule(0, x + (tx - x) * c, 0x0f000020 + 0x4 * s);
            if (air)
            {
                WorkModule(0, y + (ty - y) * c, 0x0f000021 + 0x4 * s);
                WorkModule(0, 5.0f, 0x0f0000a0 + 0x8 * (s + 0x3) + 0x6);
            }
        }
        s += 1;
        bit = bit * 0x2;
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Request 2026-12-19 (README "Stand-on tuning"): the Stand-on down special (D03SpecialLw 0x72 / D03HsSpecialAirLw
// 0x93) "do[es] 2/5 shield and ha[s] high shieldstun". The shield damage is its script's (ShieldDamage 1: 20.2 of 50).
// Its shieldstun: a fighter it hit on the shield (AttackModule 0x2726 4 this frame; the fighter in GuardDamage 0x1E,
// in the marking box) gets yy_lw_stun() frames of shield stun instead of the common formula's 11 (16 %: int(16 x 0.58
// x 1.19 + 4) - 2): the position variables' q 7 (docs/position-variables.md: 1000 + n = n frames of shield stun left,
// WorkModule int 0x11000009, exe a9ff5d8f), written each frame of its hitstop and its first two frames out of it (the
// game may set its own on either), then let run. A mark ends when it leaves GuardDamage or after yy_lw_life() frames.
// ---------------------------------------------------------------------------------------------------------------
int yy_lw_mask;             // the fighters marked (a bit a player slot)
int yy_lw_out;              // frames since the (last) marked one's hitstop ended
int yy_lw_t;                // frames since the last mark

int yy_lw_stun()
{
    return 25;
}

int yy_lw_life()
{
    return 40;
}

void yy_lw_guard_frame()
{
    int m;
    int s;
    int bit;
    int tm;
    int hit;
    float sc;
    float dx;
    float dy;
    int outf;
    outf = 0;
    if (yy_slot < 0)
    {
        yy_lw_mask = 0;
        return;
    }
    m = MotionModule(0x7);
    hit = 0;
    if ((m == 0x72 || m == 0x93) && AttackModule(0x2726, 0x4))
    {
        hit = 0x1;
    }
    if (yy_lw_mask == 0 && hit == 0)
    {
        return;
    }
    yy_lw_t += 1;
    if (yy_lw_t > yy_lw_life())
    {
        yy_lw_mask = 0;
        return;
    }
    sc = yy_scale();
    tm = yy_slot_team(yy_slot);
    s = 0;
    bit = 0x1;
    while (s < 0x8)
    {
        if (hit && (yy_lw_mask / bit) % 0x2 == 0 && s != yy_slot && yy_slot_kind(s) >= 0 && yy_slot_pos(s, 3) != 0
            && (tm < 0 || yy_slot_team(s) != tm) && yy_slot_status(s) == 0x1e)
        {
            dx = yy_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = yy_slot_pos(s, 1) - PostureModuleF(0x2);
            if (yy_hc_abs(dx) < 25.0f * sc && dy > yy_hc_box_lo() * sc && dy < yy_hc_box_hi() * sc)
            {
                yy_lw_mask = yy_lw_mask + bit;
                yy_lw_out = 0;
                yy_lw_t = 0;
            }
        }
        if ((yy_lw_mask / bit) % 0x2 == 0x1)
        {
            if (yy_slot_status(s) != 0x1e)
            {
                yy_lw_mask = yy_lw_mask - bit;      // out of its shield stun (or the shield broke)
            }
            else if (WorkModuleF(0, 0x0f00005b + 0x8 * s) > 0.5f)
            {
                WorkModule(0, 1000.0f + (float)yy_lw_stun(), 0x0f0000a0 + 0x8 * (s + 0x3) + 0x7);
                yy_lw_out = 0;                      // its hitstop: topped up, the count from its end
            }
            else
            {
                WorkModule(0, 1000.0f + (float)(yy_lw_stun() - yy_lw_out), 0x0f0000a0 + 0x8 * (s + 0x3) + 0x7);
                outf = 0x1;
                if (yy_lw_out >= 1)
                {
                    yy_lw_mask = yy_lw_mask - bit;  // its second frame out: it runs from here
                }
            }
        }
        s += 1;
        bit = bit * 0x2;
    }
    if (outf)
    {
        yy_lw_out += 1;
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Stand-off footprints (yuya.c "The Stand-off specials"; README "Stand-off specials"). In Stand off Highway Star stays
// hidden (yy_vis 0: no flash, he is already hidden) and carries the footprints' hits: he is put where they are and
// plays one of Luma's attack slots no Highway Star move uses, its game script the footprints' hits on his bone 0
// (tools/yuya_specials_acmd.py: not reflectable / absorbable, shield damage 0), its effect script their prints
// (tools/yuya_fx.py; one-shot effects show while he is hidden: docs/native-notes.md "Effects follow the model's
// visibility"; flat, tilted toward the camera: yy_fp_turn). No hurtbox (the pin's HitModule 3).
// - neutral (Yuya's release motions 0x215 up / 0x21D forward / 0x225 low): attack12 / attack13 / attack100 (motions
//   9 / 10 / 11) on Yuya's frame, at Yuya's place + the charge (VAR_27's fraction) x yy_fn_dist() along the aim.
// - side (mode 11, VAR_28 / VAR_30 the place): on the ground under it (else there), Yuya's facing, attackairb (motion
//   16: five hits, 4fgm_skl_spa02_bullet) from its frame 0; at yy_fs_life() -> mode 19.
// - down (mode 12, VAR_28 / VAR_30 the start): the runner, below (4fgm_skl_spa01_bullet); caught -> mode 13 (VAR_30
//   the slot): he sits on the victim (Yuya drains: yuya.c yy_drain); fallen off -> mode 19 (no lifetime, range or
//   shield end: yy_fd_life / yy_fd_range / yy_fd_guard).
// - up special, Stand off (Yuya's 0x23D - 0x240 before the launch): shown, his rising chop (HsOffSpecialHi) on
//   Yuya's frame (yy_follow); the flight is the Stand-on one's (yy_travel) with SPA_04's speeds and hit frames.
// ---------------------------------------------------------------------------------------------------------------
float yy_fp_md;             // the footprint mode he set up (a new value from Yuya: a new one); 1 the neutral carrier
float yy_fp_x;
float yy_fp_y;
float yy_fs_x0;             // side: the walk's start (its place, on the ground under it), its end (yy_fs_walk ahead)
float yy_fs_y0;
float yy_fs_x1;
float yy_fs_gnd;            // ... 1: it started on the ground (held at a floor's end), 0 in the air (on the line)
int yy_pm_h0;               // the moving prints' handles (EffectModule op 3's; 0 none: yy_pm_*)
int yy_pm_h1;
int yy_pm_h2;
int yy_pm_k;                // ... the neutral / the side: the last volley made (-1 none yet)
float yy_fv_t0;             // ... the frame each slot's volley was made on (report 2026-12-19: yy_fv_*)
float yy_fv_t1;
float yy_fv_t2;
int yy_fs_landed;           // ... the side: the last volley landed (its prints left; -1 none yet)
float yy_fp_lr;
int yy_fd_t;                // the runner: frames
int yy_fd_air;              // ... 1 in the air (falling or leaping)
int yy_fd_leap;             // ... the leap's next frame (1 - yy_fd_leap_max(); 0: none)
int yy_fd_tr;               // ... frames since the last print
int yy_fd_lk;               // ... 1: the leap has reached its aim point and missed (no more aiming: on straight)
float yy_fd_vx;
float yy_fd_vy;
float yy_fd_dist;           // ... distance run
int yy_fd_snd;              // ... frames to its next footstep sound (yy_fd_walk)
int yy_fd_sndon;            // ... 2: stepped on the ground this frame (yy_snd_guard counts it down, stops the sound at 0)
float yy_fd_y0;             // ... its start's height (fallen this far under it: gone)
float yy_fd_py;             // ... the floor under it this frame (yy_fd_print_y)
int yy_fd_hit;              // ... 1: the arrival's box is out (yy_fd_strike; cleared by the cling's hold)

// ---- the values (README "Stand-off specials": each from ASBR's decrypted skill objects, data/spc 4fgm_skl_*.xml, the
// field named; or flagged a stand-in). Units: an ASBR skill object steps once per 1/30 s (a "tick": 2 Smash frames;
// its anm frames are 1/30 s too), its Velocity is cm a tick (README: why not a second), FRAME_ELAPSED n moves on
// after n + 1 ticks; cm x 0.1 = units, x his size (yy_scale()). So v cm a tick = v / 20 units a frame x his size.
// neutral: how much farther the footprints travel at full charge (units x his size; yuya.c yy_fn_dist, the same). A
// stand-in: ASBR's L / M / H (4fgm_skl_spa03_bullet_l / _m / _h) are three buttons, not a charge
float yy_fn_dist()
{
    return yy_vl(45);   // vl group 17 field 45 (40)
}

// neutral (report 2026-12-18): how far the footprints travel uncharged (units x his size), from the first hit to the
// last (yy_fn_path_from / _to: 16 frames): 12 + charge x yy_fn_dist(), so 0.75 a frame uncharged, 3.25 at full charge
// (x his size), every release from the same start. A stand-in: ASBR's spa03 bullets stand where they are spawned
// (actions 1 - 5 have no Velocity; their legs' kick is the effect's own animation, 4hws01_eff_foot03)
float yy_fn_len()
{
    return 12.0f;
}

// side: the stomps' motion runs this many frames: 4fgm_skl_spa02_bullet action 0 (appear) FRAME_ELAPSED 4 (5 ticks),
// actions 1 - 5 (the five hits) FRAME_ELAPSED 1 each (2 ticks): 15 ticks = 30 frames (yuya_specials_acmd.py
// SPA02_HITS on 10 / 14 / 18 / 22 / 26)
float yy_fs_life()
{
    return 30.0f;
}

// side (report 2026-12-18: "only side special is supposed to appear further from Yuya when charged"; the footprints
// must move): the stomps appear at their place (Yuya's yy_fs_dmin() - yy_fs_dmax() ahead by the charge: farther
// charged) and walk on from it, yy_fs_walk() ahead (x his size), along the ground, from the first stomp
// (yy_fs_path_from(): attackairb's hits on 9 / 13 / 17 / 21 / 25) to the last (yy_fs_path_end()): 1 a frame (x his
// size). Bug 1216 G3's walk came from in front of Yuya (6.4) to the place: the charge no longer showed in where they
// appear. ASBR's spa02 bullet stands where it is spawned (its stomps are a leg coming straight down): the walk and its
// length are stand-ins (the user's ask)
float yy_fs_walk()
{
    return 16.0f;
}

float yy_fs_path_from()
{
    return 9.0f;
}

float yy_fs_path_end()
{
    return 25.0f;
}

// the side's stomp k (0 - 4): its frame (attackairb, yuya_specials_acmd.py SPA02_HITS: 5 ticks, then 2 a hit)
float yy_fs_stomp_f(int k)
{
    return 9.0f + 4.0f * (float)k;
}

// down (4fgm_skl_spa01_bullet): its run, action 0 (SHA_S search) Velocity 30 cm a tick: 30 / 20 = 1.5 units a frame
// (x his size)
float yy_fd_speed()
{
    return yy_vl(46);   // vl group 17 field 46 (1.5)
}

// down: how fast it turns toward its target (x speed change a frame, x his size). A STAND-IN: action 0's
// Inductivity 2 (InductiveType 1, ViewingAngle 360) has no unit we could pin (the set's only other value is 0.8)
float yy_fd_turn()
{
    return yy_vl(48);   // vl group 17 field 48 (0.2)
}

// down: its lifetime (frames) and range (units run, x his size); 0 = none. Action 0 has no FRAME_ELAPSED or
// ANIMATION_END event (it runs until it reaches someone, a floor sends it back to it; jojowiki: "an indefinite amount of
// time"): it ends only on the catch, Yuya hit (OWNER_DAMAGED) or his next special / Stand (yuya.c)
int yy_fd_life()
{
    return WorkModule(0x6, 0x14000026);   // vl group 17 field 38 (0)
}

float yy_fd_range()
{
    return 0;
}

// down: the leap: CLOSE_TO_TARGET_HORIZONAL 150 (cm, any target: on the ground or in the air) -> action 1 (SHA_A):
// within this far sideways (units x his size)
float yy_fd_leap_x()
{
    return yy_vl(49);   // vl group 17 field 49 (15)
}

// ... action 1 Velocity 25 cm a tick: 1.25 units a frame (x his size), aimed once at its start (InductiveNoUpdate) at
// the target's spine (TargetCoordName spine: yy_fd_spine(), a stand-in for the body's middle) + InductiveOffset_Z 20 cm
// (yy_fd_aim_up: 2 units)
float yy_fd_leap_speed()
{
    return yy_vl(50);   // vl group 17 field 50 (1.25)
}

float yy_fd_spine()
{
    return 8.0f;
}

float yy_fd_aim_up()
{
    return 2.0f;
}

// ... for action 1's FRAME_ELAPSED 6: 7 ticks = 14 frames; then action 2 (ARROW): on along its way at Velocity 15 cm
// a tick (0.75 units a frame) with Gravity 2 cm a tick a tick (2 / 4 x 0.1 = 0.05 units a frame a frame, x his size;
// the runner's fall when sent in the air too), down to yy_fd_fall() (a STAND-IN: the skill gives no cap); a floor
// -> action 0 (it runs again)
int yy_fd_leap_max()
{
    return WorkModule(0x6, 0x14000027);   // vl group 17 field 39 (14)
}

float yy_fd_drop()
{
    return 0.75f;
}

float yy_fd_grav()
{
    return 0.05f;
}

float yy_fd_fall()
{
    return 2.5f;
}

// down: it catches a fighter it reaches within this far sideways, from his feet to this high (x his size): the
// skill's hitRadius 20 cm (2 units) around a STAND-IN body (3 sideways, 14 high: Smash has no ASBR capsule to test)
float yy_fd_reach()
{
    return yy_vl(53);   // vl group 17 field 53 (5)
}

float yy_fd_height()
{
    return 16.0f;
}

// down: a shield ends it (1) or not (0). Action 1's SkillAttack GuardImp true (and jojowiki: "Unblockable"): 0. (The
// GUARD events -> action 5 never fire on a GuardImp hit)
int yy_fd_guard()
{
    return WorkModule(0x6, 0x14000033);   // vl group 17 field 51 (0)
}

// down: a print every this many frames on the ground (the effect's own pace: 4hws01_eff_footprints01 loops 15 anm
// frames over its 6 prints, about 5 frames a print; 6); fallen this far under its start: gone (off the stage; ASBR
// has no pit). Both STAND-INS
int yy_fd_trail()
{
    return WorkModule(0x6, 0x14000028);   // vl group 17 field 40 (6)
}

float yy_fd_lost()
{
    return 80.0f;
}

// every Stand-off print lies flat, the ground plane turned yy_fp_tilt() degrees about the screen's X toward the camera
// (tools/yuya_fx.py FOOT_TILT: the same; the user's 20 - 30). His own effect scripts turn theirs by his VAR_0 - VAR_2
// (acmd_vars: YRot = VAR_0, ZRot = VAR_1 flat / VAR_2 the up kicks'), which need his facing: written here. The
// prints' mesh lies flat (toes +Z, sole +Y): XRot 90, YRot -tilt x lr, ZRot (90 + aim) x lr (R = Rz Ry Rx; flag 0
// adds 90 x lr to Y); world (MSC EffectModule 3, radians): (90, (90 - tilt) x lr, 90 x lr) degrees
float yy_fp_tilt()
{
    return 25.0f;
}

// the up kicks' prints (attack12) along their way: 46 degrees up (yuya_fx.py FOOT_AIM)
float yy_fp_up_aim()
{
    return 46.0f;
}

void yy_fp_turn(float lr)
{
    WorkModule(0, -yy_fp_tilt() * lr, 0x0f000300);
    WorkModule(0, 90.0f * lr, 0x0f000301);
    WorkModule(0, (90.0f + yy_fp_up_aim()) * lr, 0x0f000302);
}

// a flat print at (x, y, z) in the world, toes along lr (the runner's trail; yuya.c's drain print the same)
void yy_fp_print(int id, float x, float y, float z, float lr)
{
    EffectModule(0x3, id, x, y, z, 1.5708f, (90.0f - yy_fp_tilt()) * 0.0174533f * lr, 1.5708f * lr, yy_scale(), 0,
                 0xffffffff);
}

// ---- the moving prints (report 2026-12-18: "the feet projectiles ... not actually moving"). A print is a one-shot
// effect: its place is fixed by the request (ACMD Graphic_Effect2 on his bone, MSC op 3 in the world), so it never
// travelled with him, whatever his MSC did (docs/native-notes.md "EffectModule requests": only a following request,
// vt +0x64, is put on the bone again every frame, and following effects of his are hidden with him). Now the carriers'
// prints are world requests (op 3: it returns the handle) moved every frame by handle (op 0x17, the world place:
// Smash 4's own func_1764, Sephiroth's aim arrow / Shadow Flare / snaketip, in game), up to three at once
int yy_pm_get(int i)
{
    if (i == 0)
    {
        return yy_pm_h0;
    }
    if (i == 0x1)
    {
        return yy_pm_h1;
    }
    return yy_pm_h2;
}

void yy_pm_set(int i, int h)
{
    if (i == 0)
    {
        yy_pm_h0 = h;
    }
    if (i == 0x1)
    {
        yy_pm_h1 = h;
    }
    if (i == 0x2)
    {
        yy_pm_h2 = h;
    }
}

// none moved any more (the prints stay where they are and fade by themselves)
void yy_pm_drop()
{
    yy_pm_h0 = 0;
    yy_pm_h1 = 0;
    yy_pm_h2 = 0;
    yy_pm_k = -1;
    yy_fs_landed = -1;
}

// print i: a new one at (x, y), flat as yy_fp_print, its toes aim degrees from his way toward up (the up kicks':
// yy_fp_up_aim), facing lr; the one i was before is left where it is
void yy_pm_new(int i, int id, float x, float y, float aim, float lr)
{
    yy_pm_set(i, EffectModule(0x3, id, x, y, yy_slot_pos(yy_slot, 2), 1.5708f, (90.0f - yy_fp_tilt()) * 0.0174533f * lr,
                              (90.0f + aim) * 0.0174533f * lr, yy_scale(), 0, 0xffffffff));
}

// print i to (x, y) this frame; one that is over (its model's animation ended: op 0x1A) is forgotten
void yy_pm_move(int i, float x, float y)
{
    int h;
    h = yy_pm_get(i);
    if (h == 0)
    {
        return;
    }
    if (EffectModule(0x1a, h) == 0)
    {
        yy_pm_set(i, 0);
        return;
    }
    EffectModule(0x17, h, x, y, yy_slot_pos(yy_slot, 2));
}

// ---- the volleys (report 2026-12-19: "All of the footprints from neutral special and side special don't move as a
// group with layers of footprints, they just slide"; "side special releases feet sideways like unangled neutral special
// rather than a group of diagonally descending feet"). ASBR's footprint bullets (4fgm_skl_spa03_bullet_l / m / h, the
// neutral; spa02_bullet, the side) each play a volley, 4hws01_eff_foot03 / foot02: three bare feet in purple rings with
// streaks, layered (250 / 300 / 270 cm out), flying together along the bullet's axis onto its spot, 44 cm an ASBR
// frame. Here a volley is one model (EffYuyaFootmark the kick, EffYuyaFootStomp the stomp: yuya_fx.py write_volley,
// its lead foot at its origin, its way +Z) made at its way's start and moved (op 0x17) to its end over yy_fv_fly()
// frames, one after another (one a hit), three at once at most (slot k: volley k's, k - 3 past 2)
float yy_fv_fly()
{
    return 10.0f;                           // yuya_fx.py VOLLEY_FLY (ASBR 12: six ASBR frames; the side's last lands
}                                           // within its 30)

float yy_fv_get(int i)
{
    if (i == 0)
    {
        return yy_fv_t0;
    }
    if (i == 0x1)
    {
        return yy_fv_t1;
    }
    return yy_fv_t2;
}

void yy_fv_set(int i, float t)
{
    if (i == 0)
    {
        yy_fv_t0 = t;
    }
    if (i == 0x1)
    {
        yy_fv_t1 = t;
    }
    if (i == 0x2)
    {
        yy_fv_t2 = t;
    }
}

int yy_fv_slot(int k)
{
    if (k > 0x2)
    {
        return k - 0x3;
    }
    return k;
}

// how far along its way slot i's volley is on frame f (0 its start - 1 its end)
float yy_fv_q(int i, float f)
{
    float q;
    q = (f - yy_fv_get(i)) / yy_fv_fly();
    if (q < 0)
    {
        q = 0;
    }
    if (q > 1.0f)
    {
        q = 1.0f;
    }
    return q;
}

// slot i's volley on frame f: from (x0, y0) to (x1, y1)
void yy_fv_move(int i, float f, float x0, float y0, float x1, float y1)
{
    float q;
    q = yy_fv_q(i, f);
    yy_pm_move(i, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q);
}

// the neutral's prints on its kicks' line, from his place (his frame: c 0 forward, 1 up; x his size): the carriers'
// box centres (yuya_specials_acmd.py from 4fgm01prm SPA_05 / 06 / 07; the hits on his bone 0): up (attack12) boxes 0 /
// 2 / 4 of its five; forward (attack13) / low (attack100) the capsule's two ends
int yy_fn_np(int hm)
{
    if (hm == 0x9)
    {
        return 0x3;
    }
    return 0x2;
}

float yy_fn_pt(int hm, int i, int c)
{
    if (hm == 0x9)
    {
        if (c == 0)
        {
            return 4.0f + 7.0f * (float)i;
        }
        return 13.5f + 7.0f * (float)i;
    }
    if (c == 0)
    {
        return 7.83f + 16.34f * (float)i;
    }
    if (hm == 0xa)
    {
        return 12.0f;
    }
    return 6.0f;
}

float yy_slot_q(int s, int q)
{
    return WorkModuleF(0, 0x0f000100 + 0x20 * (s + 0x3) + q);
}

// the carrier's motion on Yuya's frame yf (as yy_follow: rate 1, back on his frame past 1.5 apart, held with it)
void yy_fp_follow(int hm, float yf)
{
    if (MotionModule(0x7) != hm)
    {
        yy_cut(hm);                         // as yy_follow: the outgoing motion's hitboxes go first
        MotionModule(0x1, hm, yf, 1.0f);
        yy_last_yf = yf;
        return;
    }
    if (yy_last_yf >= 0 && yf < 3.0f && yf + 3.0f < yy_last_yf)
    {
        yy_restart(hm, yf, 1.0f);           // 1219p: the neutral again at once (as yy_follow's yy_restart_due)
        yy_last_yf = yf;
        return;
    }
    if (yf - yy_last_yf < 0.01f && yy_last_yf - yf < 0.01f)
    {
        MotionModule(0x4, 0);
        if (MotionModuleF(0x1) - yf > 0.5f || yf - MotionModuleF(0x1) > 0.5f)
        {
            MotionModule(0x2713, yf);
        }
    }
    else
    {
        MotionModule(0x4, 1.0f);
        if (MotionModuleF(0x1) - yf > 1.5f || yf - MotionModuleF(0x1) > 1.5f)
        {
            MotionModule(0x2713, yf);
        }
    }
    yy_last_yf = yf;
}

// neutral (bug 1216 G5; report 2026-12-18): the footprints travel while they kick, not from a farther start: none of
// the way on the first hit's frame, all of it (yy_fn_len() + the charge x yy_fn_dist()) on the last's (the carriers'
// game scripts: attack12 / attack100 hits on 20 - 36, attack13 on 28 - 44, one every 4), so every release, charged or
// not, starts where an uncharged one does and the charge makes them go faster and farther in the same frames. Phase 4
// put the charge's distance on from frame 0 ("appears further away"); bug 1216 G5 left an uncharged release still.
float yy_fn_path_from(int hm)
{
    if (hm == 0xa)
    {
        return 28.0f;
    }
    return 20.0f;
}

float yy_fn_path_to(int hm)
{
    if (hm == 0xa)
    {
        return 44.0f;
    }
    return 36.0f;
}

// the neutral's volleys (report 2026-12-19): volley k (0 - 4) made on frame yy_fn_path_from() - 2 + 4k (one a hit:
// the carriers' hits every 4 frames from yy_fn_path_from()), at its way's start: the first box's place (the kicks'
// line's start, by his hand: yuya_specials_acmd.py's boxes) wherever it is charged; flown in yy_fv_fly() frames to the
// last box's place at the line's full length (yy_fn_len() + the charge x yy_fn_dist()): charged, the feet fly
// farther in the same frames (faster), at every angle; uncharged as far as the carrier's hits go
float yy_fn_vf(int hm, int k)
{
    return yy_fn_path_from(hm) - 2.0f + 4.0f * (float)k;
}

// the neutral's footprints (pin, hidden): 1 when carrying them
int yy_fp_neutral()
{
    float ymq;
    int ym;
    int hm;
    int i;
    float ux;
    float uy;
    float d;
    float lr;
    float p;
    float f;
    float x;
    float y;
    float sc;
    float aim;
    float x0;
    float y0;
    float x1;
    float y1;
    float full;
    if (yy_shared(yy_slot, 0) > 0.5f || yy_shared(yy_slot, 1) > 0.5f)
    {
        return 0;
    }
    ymq = yy_shared(yy_slot, 3);
    ym = (int)ymq;
    hm = -1;
    ux = 1.0f;
    uy = 0;
    if (ym == 0x215)
    {
        hm = 0x9;                           // up: attack12, along SPA_05's boxes (35, 35) cm a box: (0.695, 0.719)
        ux = 0.695f;
        uy = 0.719f;
    }
    if (ym == 0x21d)
    {
        hm = 0xa;                           // forward: attack13
    }
    if (ym == 0x225)
    {
        hm = 0xb;                           // low: attack100
    }
    if (hm < 0)
    {
        return 0;
    }
    f = yy_shared(yy_slot, 4);
    p = (f - yy_fn_path_from(hm)) / (yy_fn_path_to(hm) - yy_fn_path_from(hm));
    if (p < 0)
    {
        p = 0;
    }
    if (p > 1.0f)
    {
        p = 1.0f;
    }
    sc = yy_scale();
    full = (yy_fn_len() + (ymq - (float)ym) * yy_fn_dist()) * sc;
    d = full * p;
    lr = yy_slot_pos(yy_slot, 3);
    if (lr == 0)
    {
        lr = 1.0f;
    }
    yy_fp_turn(lr);
    if (MotionModule(0x7) != hm || f < yy_fn_vf(hm, 0))
    {
        yy_pm_drop();                       // a new release (or before its kicks): its volleys not made yet
    }
    yy_fp_md = 1.0f;                        // carrying (yy_modes: the Stand on cleans up after it)
    x = yy_slot_pos(yy_slot, 0) + lr * ux * d;
    y = yy_slot_pos(yy_slot, 1) + uy * d;
    PostureModule(0x2714, x, y, yy_slot_pos(yy_slot, 2));
    yy_vis(0);
    AttackModule(0x2728, 1.0f);
    yy_fp_follow(hm, f);
    aim = 0;
    if (hm == 0x9)
    {
        aim = yy_fp_up_aim();
    }
    // the way: the first box's place uncharged and unmoved to the last's at the line's full length
    x0 = yy_slot_pos(yy_slot, 0) + lr * yy_fn_pt(hm, 0, 0) * sc;
    y0 = yy_slot_pos(yy_slot, 1) + yy_fn_pt(hm, 0, 1) * sc;
    x1 = yy_slot_pos(yy_slot, 0) + lr * (ux * full + yy_fn_pt(hm, yy_fn_np(hm) - 0x1, 0) * sc);
    y1 = yy_slot_pos(yy_slot, 1) + uy * full + yy_fn_pt(hm, yy_fn_np(hm) - 0x1, 1) * sc;
    while (yy_pm_k < 0x4 && f >= yy_fn_vf(hm, yy_pm_k + 0x1))
    {
        yy_pm_k += 0x1;
        i = yy_fv_slot(yy_pm_k);
        yy_pm_new(i, 0x34a002e, x0, y0, aim, lr);
        yy_fv_set(i, yy_fn_vf(hm, yy_pm_k));
    }
    i = 0;
    while (i < 0x3)
    {
        yy_fv_move(i, f, x0, y0, x1, y1);
        i += 0x1;
    }
    return 0x1;
}

// Yuya's motion is the Stand-off up special's
int yy_off_hi(int ym)
{
    if (ym >= 0x23d && ym <= 0x240 && yy_shared(yy_slot, 0) < 0.5f)
    {
        return 0x1;
    }
    return 0;
}

// the Stand-off up special before its launch (pin, hidden): shown, his rising chop on Yuya's frame
int yy_off_up()
{
    if (yy_shared(yy_slot, 1) > 0.5f || yy_off_hi((int)yy_shared(yy_slot, 3)) == 0)
    {
        return 0;
    }
    yy_vis(0x1);
    yy_follow();
    return 0x1;
}

// up special, Stand off: ASBR SPA_04's ME_FWDVELOCITY_SET L 10 / M 20 / H 30 cm per 1/30 s (0.5 / 1 / 1.5 units a
// frame), yy_tvo_speed_l() uncharged to yy_tvo_speed_h() full (yuya.c yy_hio_dist_min() - yy_hi_dist_max()). Bug 1216
// G2: was L 0.5 - H 1.5 (23.5 uncharged in 47 frames); now M 1 (the uncharged 23.5 is M's distance: 23.5 frames, as
// ASBR's) - 2 (139.3 in 70 frames; a stand-in, no charge in ASBR)
float yy_tvo_speed_l()
{
    return 1.0f;
}

float yy_tvo_speed_h()
{
    return 2.0f;
}

float yy_tvo_speed_of(float l)
{
    float d0;
    d0 = WorkModuleF(0, 0x8000009);         // Yuya's vl group 16 field 9 (yuya.c yy_hio_dist_min, 23.5)
    return yy_lerp(yy_tvo_speed_l(), yy_tvo_speed_h(), (l - d0) / (yy_tvo_dmax() - d0)) * yy_scale();
}

// the Stand turned on with footprints out (any mode, the neutral's carrier: yy_fp_md not 0): their hits and every
// print of his (EffYuyaFootmark / EffYuyaFootSole, ACMD or MSC) gone at once; then his Stand-on self (yy_follow)
void yy_fp_clean()
{
    AttackModule(0x2719);
    EffectModule(0x2723, 0x34a002e, 0x1, 0x1);
    EffectModule(0x2723, 0x34a002f, 0x1, 0x1);
    EffectModule(0x2723, 0x34a003e, 0x1, 0x1);
    yy_fp_md = 0;
    yy_pm_drop();
}

// hold: hidden, no hits
void yy_fp_hold()
{
    yy_fd_hit = 0;
    yy_pm_drop();
    yy_vis(0);
    HitModule(0x2710, 0x3);
    AttackModule(0x2719);
}

void yy_fp_done()
{
    yy_share(yy_slot, 7, 19.0f);
    yy_fp_hold();
}

// the ground under (x, y): its height in yy_lt_y (1), none within reach (0)
int yy_fp_ground(float x, float y, float down)
{
    if (yy_lt(x, y + 3.0f, x, y - down, 0x1) && yy_lt_kind == 0x1)
    {
        return 0x1;
    }
    return 0;
}

void yy_fp(float md)
{
    PostureModule(0x2714, yy_fp_x, yy_fp_y, yy_slot_pos(yy_slot, 2));
    if (md > 18.5f)
    {
        yy_fp_hold();                       // done: Yuya ends the mode
        return;
    }
    if (md > 12.5f)
    {
        yy_fp_cling();
        return;
    }
    if (md != yy_fp_md)
    {
        yy_fp_md = md;                      // a new one: where Yuya sent it, his facing
        yy_fp_x = yy_shared(yy_slot, 4);
        yy_fp_y = yy_shared(yy_slot, 6);
        yy_fp_lr = yy_slot_pos(yy_slot, 3);
        if (yy_fp_lr == 0)
        {
            yy_fp_lr = 1.0f;
        }
        if (PostureModuleF(0) != yy_fp_lr)
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
        yy_fp_turn(yy_fp_lr);
        yy_pm_drop();
        if (md < 11.5f)
        {
            yy_fs_gnd = 0;
            if (yy_fp_ground(yy_fp_x, yy_fp_y, 40.0f))
            {
                yy_fp_y = yy_lt_y;          // the stomps on the ground under it (in the air: there)
                yy_fs_gnd = 1.0f;
            }
            yy_fs_x0 = yy_fp_x;             // they appear at their place (farther charged) and walk on from it
            yy_fs_y0 = yy_fp_y;
            yy_fs_x1 = yy_fp_x + yy_fp_lr * yy_fs_walk() * yy_scale();
            yy_fs_walk_to(0);
            MotionModule(0x1, 0x10, 0, 1.0f);
        }
        else
        {
            yy_fd_begin();
        }
        PostureModule(0x2714, yy_fp_x, yy_fp_y, yy_slot_pos(yy_slot, 2));
    }
    yy_vis(0);
    HitModule(0x2710, 0x3);
    if (md < 11.5f)
    {
        yy_fs_walk_to(MotionModuleF(0x1));
        PostureModule(0x2714, yy_fp_x, yy_fp_y, yy_slot_pos(yy_slot, 2));
        yy_fs_prints(MotionModuleF(0x1));
        AttackModule(0x2728, 1.0f);
        MotionModule(0x4, 1.0f);
        if (MotionModuleF(0x1) >= yy_fs_life() || MotionModule(0x7) != 0x10)
        {
            yy_fp_done();
        }
        return;
    }
    AttackModule(0x2719);
    yy_fd_step();
    PostureModule(0x2714, yy_fp_x, yy_fp_y, yy_slot_pos(yy_slot, 2));
}

// the side's walk on its frame f: from its place yy_fs_walk() on (x his size) between the first and the last stomp,
// on the ground under its way (a step down 6 / up 3 from where it is: it keeps to the floor it walks on); one that
// started on the ground is held at a floor's end (a wall's foot too: no floor ahead), one sent in the air goes on along
// the line
void yy_fs_walk_to(float f)
{
    float p;
    float x;
    p = (f - yy_fs_path_from()) / (yy_fs_path_end() - yy_fs_path_from());
    if (p > 1.0f)
    {
        p = 1.0f;
    }
    if (p < 0)
    {
        p = 0;
    }
    x = yy_fs_x0 + (yy_fs_x1 - yy_fs_x0) * p;
    if (yy_fs_gnd < 0.5f)
    {
        yy_fp_x = x;
        yy_fp_y = yy_fs_y0;
        return;
    }
    if (yy_fp_ground(x, yy_fp_y, 6.0f))
    {
        yy_fp_x = x;
        yy_fp_y = yy_lt_y;
    }
}

// the side's volleys on its frame f (report 2026-12-19): ASBR's spa02 bullet (RotPitch -20) brings its feet down
// onto its spot from 250 cm up its axis, 20 degrees off straight down from behind (as attackairb's boxes: up 15.82,
// back 5.76 from the ground: 20 degrees); volley k (0 - 4) made yy_fs_lead() frames before stomp k (its hit) at the
// way's top over the walk's spot, flown yy_fv_fly() frames onto the ground (its lead foot 7 cm up: ASBR's end), the
// way moving with the walk; on landing a sole pair left on the ground there (the steps)
float yy_fs_lead()
{
    return 6.0f;
}

float yy_fs_way()
{
    return 24.3f;                           // (250 - 7) cm: units x his size
}

void yy_fs_prints(float f)
{
    float sc;
    float ex;
    float ey;
    int i;
    sc = yy_scale();
    ex = yy_fp_x - yy_fp_lr * 1.08f * sc;  // the spot: the stomps' foot on the ground (hits 2 - 5's capsule's end)
    ey = yy_fp_y + 0.7f * sc;
    while (yy_pm_k < 0x4 && f >= yy_fs_stomp_f(yy_pm_k + 0x1) - yy_fs_lead())
    {
        yy_pm_k += 0x1;
        i = yy_fv_slot(yy_pm_k);
        yy_pm_new(i, 0x34a003e, ex - yy_fp_lr * 0.342f * yy_fs_way() * sc, ey + 0.94f * yy_fs_way() * sc, -70.0f,
                  yy_fp_lr);
        yy_fv_set(i, yy_fs_stomp_f(yy_pm_k) - yy_fs_lead());
    }
    i = 0;
    while (i < 0x3)
    {
        yy_fv_move(i, f, ex - yy_fp_lr * 0.342f * yy_fs_way() * sc, ey + 0.94f * yy_fs_way() * sc, ex, ey);
        i += 0x1;
    }
    while (yy_fs_landed < yy_pm_k && f >= yy_fs_stomp_f(yy_fs_landed + 0x1) - yy_fs_lead() + yy_fv_fly())
    {
        yy_fs_landed += 0x1;
        if (yy_fp_ground(ex, yy_fp_y, yy_fs_sole_reach() * sc))
        {
            yy_fp_print(0x34a002f, ex, yy_lt_y + 0.5f * sc, yy_slot_pos(yy_slot, 2), yy_fp_lr);
        }
    }
}

// report 2026-12-19 ("side special only does the flat foot effect if it touches a floor"): a landing's sole pair only
// where a ground ray from the stomp's spot (3 up, down this far, x his size) finds a floor, at the floor's height;
// none in the air, over a gap or off the stage (the walk sent in the air stays on its line, yy_fs_walk_to)
float yy_fs_sole_reach()
{
    return 4.0f;
}

// ---- the down special's runner
void yy_fd_begin()
{
    yy_fd_t = 0;
    yy_fd_leap = 0;
    yy_fd_lk = 0;
    yy_fd_tr = yy_fd_trail() - 0x1;         // its first print on its first step (report 2026-12-18: seen from the start)
    yy_fd_dist = 0;
    yy_fd_vx = yy_fp_lr * yy_fd_speed() * yy_scale();
    yy_fd_vy = 0;
    yy_fd_air = 0x1;
    yy_fd_hit = 0;
    if (yy_fp_ground(yy_fp_x, yy_fp_y, yy_fd_lost() * yy_scale()))
    {
        yy_fp_y = yy_lt_y;                  // report 2026-12-19: on the floor under its place at once (ASBR's action 0
        yy_fd_air = 0;                      // walks the ground: sent from the air or over a platform, it starts there)
    }
    yy_fd_y0 = yy_fp_y;
    yy_fd_snd = 0;                          // its first step sound on its first frame on the ground
    if (MotionModule(0x7) != yy_motion)
    {
        func_24(yy_motion, 0, 1.0f);        // no hits of his own: the catch is MSC's (cut-ok: hidden, cleared)
    }
}

// slot s's team (TEAM_OF, 0x0F000510 + 3 + s: tools/team_vars_cave.py, the TeamModule team id the game's own hit
// filter compares); -1 no fighter in it. In a team battle teammates share it; in free-for-all every fighter's differs
int yy_slot_team(int s)
{
    return (int)WorkModuleF(0, 0x0f000513 + s);
}

// its target: the nearest other fighter in the match (not KO'd, not on Yuya's team); -1 none
int yy_fd_target()
{
    int s;
    int best;
    int st;
    int tm;
    float bd;
    float d;
    best = -1;
    bd = 0;
    tm = yy_slot_team(yy_slot);
    s = 0;
    while (s < 0x8)
    {
        st = yy_slot_status(s);
        if (s != yy_slot && yy_slot_pos(s, 3) != 0 && st != 0xb1 && st != 0xb2 && st != 0x14c
            && (tm < 0 || yy_slot_team(s) != tm))
        {
            d = (yy_slot_pos(s, 0) - yy_fp_x) * (yy_slot_pos(s, 0) - yy_fp_x)
                + (yy_slot_pos(s, 1) - yy_fp_y) * (yy_slot_pos(s, 1) - yy_fp_y);
            if (best < 0 || d < bd)
            {
                best = s;
                bd = d;
            }
        }
        s += 0x1;
    }
    return best;
}

// reached s: 1 caught (mode 13), 2 blocked by a shield (gone: only if yy_fd_guard()), 0 not (out of reach,
// intangible / invincible)
int yy_fd_contact(int s)
{
    float sc;
    float dx;
    float dy;
    int st;
    sc = yy_scale();
    dx = yy_slot_pos(s, 0) - yy_fp_x;
    dy = yy_fp_y - yy_slot_pos(s, 1);
    if (dx > yy_fd_reach() * sc || dx < -yy_fd_reach() * sc || dy < -2.0f * sc || dy > yy_fd_height() * sc)
    {
        return 0;
    }
    st = yy_slot_status(s);
    if (yy_fd_guard() && st >= 0x1b && st <= 0x1e)
    {
        return 0x2;
    }
    if (yy_slot_q(s, 0x1b) > 0.5f || yy_slot_q(s, 0x1c) > 0.5f)
    {
        return 0;
    }
    yy_share(yy_slot, 6, (float)s);
    yy_share(yy_slot, 7, 13.0f);
    yy_fd_strike(s);
    return 0x1;
}

// its way toward the target: x speed turned by at most yy_fd_turn() a frame
void yy_fd_home(float tx)
{
    float want;
    float tn;
    tn = yy_fd_turn() * yy_scale();
    want = yy_sgn(tx - yy_fp_x) * yy_fd_speed() * yy_scale();
    if (yy_fd_vx < want - tn)
    {
        yy_fd_vx = yy_fd_vx + tn;
    }
    else if (yy_fd_vx > want + tn)
    {
        yy_fd_vx = yy_fd_vx - tn;
    }
    else
    {
        yy_fd_vx = want;
    }
}

// one frame in the air (falling, or a leap's homing step): lands on a floor (platforms too going down), stops at a
// wall / ceiling
void yy_fd_fly()
{
    float nx;
    float ny;
    nx = yy_fp_x + yy_fd_vx;
    ny = yy_fp_y + yy_fd_vy;
    if (yy_lt(yy_fp_x, yy_fp_y, nx, ny, yy_fd_vy < 0))
    {
        yy_fp_x = yy_lt_x;
        yy_fp_y = yy_lt_y;
        if (yy_lt_kind == 0x1 && yy_fd_vy <= 0)
        {
            yy_fd_air = 0;
            yy_fd_leap = 0;
            yy_fd_vy = 0;
            return;
        }
        yy_fd_leap = 0;
        yy_fd_vx = 0;
        if (yy_fd_vy > 0)
        {
            yy_fd_vy = 0;
        }
        return;
    }
    yy_fd_dist = yy_fd_dist + MathF(0, (nx - yy_fp_x) * (nx - yy_fp_x) + (ny - yy_fp_y) * (ny - yy_fp_y));
    yy_fp_x = nx;
    yy_fp_y = ny;
    yy_fd_trail_step();                     // bug 1216 G3: its prints go on in the air (the leap shows)
}

// a print every yy_fd_trail() frames of its way, on the ground and (bug 1216 G3) in the air. Report 2026-12-18: the
// newest runs with it (yy_fd_step: moved every frame, the runner's feet) until the next is made, which leaves it where
// it was: the trail
void yy_fd_trail_step()
{
    yy_fd_tr += 0x1;
    if (yy_fd_tr >= yy_fd_trail())
    {
        yy_fd_tr = 0;
        if (yy_fd_print_y())
        {
            yy_pm_new(0, 0x34a002f, yy_fp_x, yy_fd_py + 0.3f, 0, yy_sgn(yy_fd_vx));
        }
        else
        {
            yy_pm_h0 = 0;                   // none over a gap: the last one stays where it was left
        }
    }
}

// report 2026-12-19 ("please fix down special": its prints on the ground): where its print goes this frame, the
// floor under it (yy_fd_py; a ground ray down yy_fd_print_reach() x his size, platforms too): 1, or 0 none within
// reach (a leap over a gap, off the stage: no print). On the ground it is its own height
float yy_fd_print_reach()
{
    return 40.0f;
}

int yy_fd_print_y()
{
    if (yy_fd_air == 0)
    {
        yy_fd_py = yy_fp_y;
        return 0x1;
    }
    if (yy_fp_ground(yy_fp_x, yy_fp_y, yy_fd_print_reach() * yy_scale()))
    {
        yy_fd_py = yy_lt_y;
        return 0x1;
    }
    return 0;
}

// report 2026-12-19: the arrival is a hit. ASBR's action 1 SkillAttack (4fgm_skl_spa01_bullet): Amount 0, KnockBack 0,
// HitStop 0, DAMAGE_ID_SMALL_UC (a flinch), Strength Low, GuardImp (unblockable), hlthId 78 (the drain). Converted by
// tools/yuya_acmd.py's rule (convert(): x 0.4, at least 0.5 %; a stagger: 361, KBG 80 (L), BKB 30): one frame's box on
// the victim's body (bone 0 at his offset, a capsule from yy_fd_hit_y0() to _y1() over his feet, radius yy_fd_hit_r():
// yuya.c yy_dh_box's), unblockable, no hitlag, indirect, no native hit graphic: ASBR's burst (PtcYuyaHitL, 0x34A0030,
// ecmn_common_hit00) is drawn at his spine instead. Cleared the next frame (yy_fp_cling -> yy_fp_hold)
float yy_fd_hit_dmg()
{
    return 0.5f;
}

float yy_fd_hit_r()
{
    return 6.0f;
}

float yy_fd_hit_y0()
{
    return 4.0f;
}

float yy_fd_hit_y1()
{
    return 12.0f;
}

// caught: hidden, no hurtbox, as yy_fp_hold, but the arrival's box stays out this frame
void yy_fd_caught()
{
    yy_pm_drop();
    yy_vis(0);
    HitModule(0x2710, 0x3);
}

void yy_fd_strike(int s)
{
    float sc;
    float lr;
    float dx;
    float dy;
    sc = yy_scale();
    lr = PostureModuleF(0);
    if (lr == 0)
    {
        lr = 1.0f;
    }
    dx = (yy_slot_pos(s, 0) - yy_fp_x) * lr / sc;
    dy = (yy_slot_pos(s, 1) - yy_fp_y) / sc;
    AttackModule(0x2719);
    // id 0, part 0, bone 0; 361 KBG 80 BKB 30; effect normal, hitlag 0; SFX kick L; both; indirect; kick; every target;
    // Shieldable 0 (GuardImp), facing 0, DisableHitlag 1, NoGFX 1
    AttackModule(0x272c, 0, 0, 0, yy_fd_hit_dmg(), 0x169, 0x50, 0, 0x1e, yy_fd_hit_r() / sc, 0.0f,
        dy + yy_fd_hit_y0() / sc, dx, 0, 0.0f, 0.0f, 1.0f, 0, 0, 0, 0, 0x2, 0x3, 0, 0x6, 0x3f, 0, 0xf, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0x1, 0x1, 0, 0.0f, dy + yy_fd_hit_y1() / sc, dx);
    EffectModule(0x3, 0x34a0030, yy_slot_pos(s, 0), yy_slot_pos(s, 1) + yy_fd_spine() * sc, yy_slot_pos(s, 2), 0, 0,
                 0, sc, 0, 0xffffffff);
    yy_fd_hit = 0x1;
}

// down (bug 1216 G3: "doesn't jump"): the leap follows its target (aimed again every frame at its spine: a target
// that jumps or stands on a platform is reached; ASBR's action 1 is aimed once, InductiveNoUpdate) and lasts while the
// target is out of reach, ASBR's yy_fd_leap_max() frames at least, yy_fd_leap_far() at most (40 frames at 1.25: 50
// units x his size; a stand-in), then the drop
int yy_fd_leap_far()
{
    return 40;
}

// the leap's way toward s this frame (yy_fd_leap_speed() along it); its aim point within two frames' way, or passed
// sideways (an intangible target, one it can't touch): no more aiming, on straight (yy_fd_lk)
void yy_fd_aim(int s)
{
    float dx;
    float dy;
    float l;
    float sc;
    if (yy_fd_lk)
    {
        return;
    }
    sc = yy_scale();
    dx = yy_slot_pos(s, 0) - yy_fp_x;
    dy = yy_slot_pos(s, 1) + (yy_fd_spine() + yy_fd_aim_up()) * sc - yy_fp_y;
    l = MathF(0, dx * dx + dy * dy);
    if (yy_fd_leap > 0x1 && (l < 2.0f * yy_fd_leap_speed() * sc || dx * yy_fd_vx < 0))
    {
        yy_fd_lk = 0x1;
        return;
    }
    if (l < 0.01f)
    {
        l = 0.01f;
    }
    yy_fd_vx = dx / l * yy_fd_leap_speed() * sc;
    yy_fd_vy = dy / l * yy_fd_leap_speed() * sc;
}

// one frame on the ground: along the floor (platforms too), held at a wall or a floor's end
void yy_fd_run()
{
    float nx;
    nx = yy_fp_x + yy_fd_vx;
    if (yy_lt(yy_fp_x, yy_fp_y + 1.0f, nx, yy_fp_y + 1.0f, 0) && yy_lt_kind == 0x2)
    {
        return;                             // a wall
    }
    if (yy_fp_ground(nx, yy_fp_y, 6.0f))
    {
        yy_fd_dist = yy_fd_dist + yy_sgn(yy_fd_vx) * yy_fd_vx;
        yy_fp_x = nx;
        yy_fp_y = yy_lt_y;
        yy_fd_trail_step();
    }
}

void yy_fd_step()
{
    int s;
    int c;
    float sc;
    float tx;
    float dx;
    sc = yy_scale();
    yy_fd_t += 0x1;
    if (yy_fd_life() > 0 && yy_fd_t > yy_fd_life() || yy_fd_range() > 0 && yy_fd_dist > yy_fd_range() * sc
        || yy_fp_y < yy_fd_y0 - yy_fd_lost())
    {
        yy_fp_done();
        return;
    }
    s = yy_fd_target();
    if (s >= 0)
    {
        c = yy_fd_contact(s);
        if (c == 0x1)
        {
            yy_fd_caught();
            return;
        }
        if (c == 0x2)
        {
            yy_fp_done();                   // a shield: gone
            return;
        }
        tx = yy_slot_pos(s, 0);
        if (yy_fd_air == 0)
        {
            yy_fd_home(tx);
            dx = tx - yy_fp_x;
            if (dx < yy_fd_leap_x() * sc && dx > -yy_fd_leap_x() * sc)
            {
                yy_fd_air = 0x1;            // a target this close sideways: the leap
                yy_fd_leap = 0x1;
                yy_fd_lk = 0;
            }
        }
        if (yy_fd_leap > 0)
        {
            yy_fd_aim(s);                   // aimed at it every frame of the leap
        }
    }
    if (yy_fd_leap > yy_fd_leap_max() && (s < 0 || yy_fd_lk || yy_fd_leap > yy_fd_leap_far()))
    {
        yy_fd_leap = 0;                     // the leap is over: on its way at the drop's speed, falling
        yy_fd_vx = yy_fd_vx * yy_fd_drop() / yy_fd_leap_speed();
        yy_fd_vy = yy_fd_vy * yy_fd_drop() / yy_fd_leap_speed();
    }
    else if (yy_fd_leap > 0)
    {
        yy_fd_leap += 0x1;                  // its frames 1 - yy_fd_leap_max() at the leap's speed
    }
    if (yy_fd_air)
    {
        if (yy_fd_leap == 0)
        {
            yy_fd_vy = yy_fd_vy - yy_fd_grav() * sc;
            if (yy_fd_vy < -yy_fd_fall() * sc)
            {
                yy_fd_vy = -yy_fd_fall() * sc;
            }
        }
        yy_fd_fly();
    }
    else
    {
        yy_fd_walk();                       // its footsteps while it runs on the ground (ASBR's actions 0 / 7)
        yy_fd_run();
    }
    if (yy_fd_vx > 0.05f || yy_fd_vx < -0.05f)
    {
        if (PostureModuleF(0) != yy_sgn(yy_fd_vx))
        {
            PostureModule(0x1);
            PostureModule(0x2);
        }
    }
    if (yy_fd_print_y())
    {
        yy_pm_move(0, yy_fp_x, yy_fd_py + 0.3f);  // its newest print runs with it (report 2026-12-18), on the floor
    }                                       // under it (report 2026-12-19)
    // a catch this frame (after its move)
    if (s >= 0)
    {
        c = yy_fd_contact(s);
        if (c == 0x1)
        {
            yy_fd_caught();
        }
        if (c == 0x2)
        {
            yy_fp_done();
        }
    }
}

// mode 13: on the victim (VAR_30 his slot), hidden; Yuya drains and ends it
void yy_fp_cling()
{
    int s;
    s = (int)yy_shared(yy_slot, 6);
    yy_fp_hold();
    if (s < 0 || s > 0x7 || yy_slot_pos(s, 3) == 0)
    {
        return;
    }
    yy_fp_x = yy_slot_pos(s, 0);
    yy_fp_y = yy_slot_pos(s, 1) + yy_fd_spine() * yy_scale();
    PostureModule(0x2714, yy_fp_x, yy_fp_y, yy_slot_pos(s, 2));
}
