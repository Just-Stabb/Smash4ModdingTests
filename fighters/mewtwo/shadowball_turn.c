// Mewtwo's up air shadow balls, each at its own angle (fighters/mewtwo/README.md "Task 1").
// Compiled after the user's shadowball.mscsb decompiled (tools/mewtwo_build.py msc): its status 2 (the shot, func_57)
// calls sb_start() first and runs sb_loop() as its per-frame loop instead of func_58 (which sb_loop still calls).
//
// The up air (game.bin attackairhi) writes each ball's angle into Mewtwo's VAR_24 (SET_FLOAT, degrees along his
// facing: 0 forward, 90 up; 0 itself means "none", so straight ahead is 360) just before it makes and shoots the ball.
// The ball, in its first frames of status 2, takes it: the nearest Mewtwo (kind 0x33) whose shared VAR_24
// (SLOTn_SHARED_0) holds an angle; the angle is cleared there (taken). Then every frame of its flight the ball's
// movement (KineticModule energy 0, set by the game's shoot along the facing) is turned to that angle at the same
// speed: (cos a x lr, sin a) x |speed|, lr its facing (a reflected ball, facing turned, flies mirrored).
// A ball with no angle (the neutral special's) is left as the game shoots it. Balls are pooled: reset on every shot.
float sb_angle;                         // degrees along the facing (0 = none taken)
int sb_age;                             // frames in status 2 (an angle is taken only in the first SB_TAKE_FRAMES)

int sb_slot_kind(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 5);
}

float sb_slot_pos(int s, int n)
{
    return WorkModuleF(0, 0x0f000020 + 4 * s + n);
}

// the nearest Mewtwo with an angle waiting in his VAR_24 (player slot 0 - 7), -1 none
int sb_find_owner()
{
    int s;
    int best;
    float bd;
    float d;
    float dx;
    float dy;
    float v;
    best = -1;
    bd = 0;
    s = 0;
    while (s < 8)
    {
        v = WorkModuleF(0, 0x0f000340 + 8 * s);
        if (sb_slot_kind(s) == 0x33 && (v > 0.5f || v < -0.5f))
        {
            dx = sb_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = sb_slot_pos(s, 1) - PostureModuleF(0x2);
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

void sb_take()
{
    int s;
    s = sb_find_owner();
    if (s < 0)
    {
        return;
    }
    sb_angle = WorkModuleF(0, 0x0f000340 + 8 * s);
    WorkModule(0, 0.0f, 0x0f000340 + 8 * s);
}

// the movement turned to sb_angle, its speed kept
void sb_turn()
{
    float vx;
    float vy;
    float sp;
    float a;
    if (sb_angle == 0)
    {
        if (sb_age < 2)
        {
            sb_take();
        }
        if (sb_angle == 0)
        {
            return;
        }
    }
    vx = KineticModuleF(0xa, 0);
    vy = KineticModuleF(0xb, 0);
    sp = MathF(0x0, vx * vx + vy * vy);
    if (sp <= 0)
    {
        return;
    }
    a = sb_angle * 0.017453292f;
    KineticModule(0x11, 0, MathF(0x4, a) * sp * PostureModuleF(0), MathF(0x5, a) * sp);
}

void sb_start()
{
    sb_angle = 0;
    sb_age = 0;
    sb_turn();
}

void sb_loop()
{
    sb_age += 1;
    sb_turn();
    func_58();
}
