#!/usr/bin/env python3
"""Cementoss v2's articles' MSC (fighters/cementoss/README.md "v2"): fighters/cementoss/weapons/{cemball, cempillar, cemwall,
cemslab}.c, then compiled to OUT/script/msc/<article>/<article>.mscsb.

  python3 tools/cementoss_articles_msc.py [--compile FIGHTER_DIR]

Their framework is the moon article's (vanilla moon.mscsb, decompiled: the head of fighters/gekkouga/weapons/
parabeetle.c, the Parabeetle's own code left out): one status that does nothing (the ball: 4, its hit method asks for
status 3: tools/extra_kinds.json on_hit), and the article itself run every frame (global14 = cem_frame, hitstop
included). Each finds its owner (the nearest Cementoss with a spawn code waiting in his VAR_24), takes the code and its
point / parameter (VAR_25 - 27), and from then on reads his VAR_31 (the wall control and the newest of each type) and
writes his VAR_28 - 30 (a ball's request for its pillar / slab); the protocol: fighters/cementoss/cementoss.c "Cementoss
v2". The blocks' collision is the executable's (tools/cementoss_cave.c, CEM_* variables), reshaped every frame from
the same length the model is drawn at (ModelModule 7 on the variant's BaseN / TipN: tools/cementoss_build.py blocks).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'fighters', 'cementoss', 'weapons')
FRAMEWORK = os.path.join(ROOT, 'fighters', 'gekkouga', 'weapons', 'parabeetle.c')

COMMON = r'''
// ===================================================================
// Cementoss's cement article (tools/cementoss_articles_msc.py)
// ===================================================================
int cm_on;              // 1 once started (its owner and code known)
int cm_wait;            // frames waited for its code
int cm_slot;            // its owner's player slot (0 - 7)
int cm_type;            // 1 alpha ball, 2 gamma ball, 3 pillar, 4 slab, 5 wall section
int cm_level;           // 1 - 9
int cm_seq;             // its count (wall: the wall's) in its type, mod cm_seq_mod()
int cm_t;               // frames alive
int cm_phase;           // 0 growing / flying, 1 standing, 2 crumbling
int cm_pt;              // frames in the phase
int cm_surf;            // pillar / slab: the surface it grew from; wall: its direction
int cm_id;              // wall section: its id
int cm_live;            // the collision made (CEM_OP read 1 / 2 once)
float cm_x;             // its start (world)
float cm_y;
float cm_z;
float cm_len;           // its length now
float cm_full;          // its length when grown
float cm_crumble_from;

int cm_life() { return 1800; }          // frames standing (pillar / slab 30 s; the wall's own: 50 s)
int cm_crumble_frames() { return 20; }  // its end: back to nothing in this many frames
int cm_wait_max() { return 30; }

float cm_shared(int k)
{
    return WorkModuleF(0, 0x0f000340 + 8 * cm_slot + k);
}

void cm_share(int k, float v)
{
    WorkModule(0, v + 0, 0x0f000340 + 8 * cm_slot + k);
}

float cm_slot_pos(int s, int n)
{
    return WorkModuleF(0, 0x0f000020 + 4 * s + n);
}

int cm_slot_kind(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 5);
}

int cm_slot_status(int s)
{
    return (int)WorkModuleF(0, 0x0f0000a0 + 8 * (s + 3) + 2);
}

float cm_abs(float x)
{
    if (x < 0)
    {
        return -x;
    }
    return x;
}

// its owner: the nearest Cementoss (kind 0x48) with a spawn code waiting (the article is made at his body)
int cm_find_owner()
{
    int s;
    int best;
    float bd;
    float d;
    float dx;
    float dy;
    best = -1;
    bd = 0;
    s = 0;
    while (s < 8)
    {
        if (cm_slot_kind(s) == 0x48 && WorkModuleF(0, 0x0f000340 + 8 * s) > 0.5f)
        {
            dx = cm_slot_pos(s, 0) - PostureModuleF(0x1);
            dy = cm_slot_pos(s, 1) - PostureModuleF(0x2);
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

// its code: type + 16 x level + 256 x seq; its point and parameter (VAR_25 - 27); the code cleared (taken)
int cm_take()
{
    int c;
    cm_slot = cm_find_owner();
    if (cm_slot < 0)
    {
        return 0;
    }
    c = (int)(cm_shared(0) + 0.5f);
    cm_type = c % 16;
    cm_level = (c / 16) % 16;
    cm_seq = c / 256;
    cm_x = cm_shared(1);
    cm_y = cm_shared(2);
    cm_surf = (int)(cm_shared(3) + 0.5f);
    cm_share(0, 0);
    if (cm_level < 1)
    {
        cm_level = 1;
    }
    if (cm_level > 9)
    {
        cm_level = 9;
    }
    return 1;
}

int cm_tier()                           // 0 levels 1-3, 1 levels 4-8, 2 level 9: MHUR's L1 / L2 / L3
{
    if (cm_level >= 9)
    {
        return 2;
    }
    if (cm_level >= 4)
    {
        return 1;
    }
    return 0;
}

float cm_size()                         // size+ at levels 4 and 9
{
    return 1.0f + 0.15f * (float)cm_tier();
}

// the owner gone (KO / respawn) or no longer a Cementoss
int cm_owner_gone()
{
    int st;
    st = cm_slot_status(cm_slot);
    return cm_slot_kind(cm_slot) != 0x48 || st == 0xb1 || st == 0xb2;
}

// the newest of its type in his VAR_31 (128 x wall + 8192 x pillar + 524288 x slab): older than its cap -> crumbles
int cm_newest(int type)
{
    int c;
    c = (int)(cm_shared(7) + 0.5f);
    if (type == 5)
    {
        return (c / 128) % 64;
    }
    if (type == 3)
    {
        return (c / 8192) % 64;
    }
    return (c / 524288) % 16;
}

int cm_too_old(int type, int cap, int mod)
{
    int age;
    age = (cm_newest(type) - cm_seq % mod + mod) % mod;
    return age >= cap;
}

// the hitbox (its ACMD: Extra_Special_Hitbox, Damage = VAR_0, Size = VAR_1 |FOLLOW): size 0 = off
void cm_hit(float dmg, float size)
{
    WorkModule(0, dmg, 0x0f000300);
    WorkModule(0, size, 0x0f000301);
}

// the collision (tools/cementoss_cave.c): a solid box (1) or a passable platform's line along its top (2), 0 removed.
// Returns the cave's answer: 1 live, 2 held (a fighter in the way: the box kept), 3 refused, 0 none
int cm_box(float x0, float y0, float x1, float y1, int op)
{
    int st;
    WorkModule(0, x0, 0x0f0003db);
    WorkModule(0, y0, 0x0f0003dc);
    WorkModule(0, x1, 0x0f0003dd);
    WorkModule(0, y1, 0x0f0003de);
    WorkModule(0, (float)op + 0, 0x0f0003df);
    st = (int)(WorkModuleF(0, 0x0f0003df) + 0.5f);
    if (st == 1 || st == 2)
    {
        cm_live = 1;
    }
    return st;
}

void cm_box_off()
{
    if (cm_live)
    {
        WorkModule(0, 0, 0x0f0003df);
        cm_live = 0;
    }
}

void cm_remove()
{
    cm_box_off();
    cm_hit(0, 0);
    BattleObject(0x9);
}

// the model: the variant's motion (0 / 1 / 2: L1 / L2 / L3, the other variants hidden) and its length: TipN / BaseN
// moved along its +Z (ModelModule 7: weapons name joints 0x7D0 + bone, tools/cementoss_build.py blocks)
void cm_model(float tip, float base)
{
    ModelModule(0x7, 0x7d1 + 2 * cm_tier(), 0, 0, tip);
    ModelModule(0x7, 0x7d2 + 2 * cm_tier(), 0, 0, -base);
}

void cm_still()
{
    KineticModule(0x11, 0, 0, 0);
    KineticModule(0xf, 0, 0, 0);
    WorkModule(0x7, 9999, 0x10000004);  // the fireball's life count (its base's): never runs out
}

// facing and turn: d 1 right (+X), 2 left, 3 up, 4 down, 5 into the screen, 6 out of it: its model's +Z that way
// (weapon models lie along +Z; the facing turns +Z to his side, 0x2717 pitches it: Sephiroth's snake runs)
float cm_zsign() { return 1.0f; }       // the Z turns' sign (unconfirmed in game: flip if a Z section is mirrored)

void cm_turn(int d)
{
    if (d == 2)
    {
        PostureModule(0, -1.0f);
        PostureModule(0x2717, 0, 0, 0);
    }
    else if (d == 3)
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, -90.0f, 0, 0);
    }
    else if (d == 4)
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 90.0f, 0, 0);
    }
    else if (d == 5)
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 0, 90.0f * cm_zsign(), 0);
    }
    else if (d == 6)
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 0, -90.0f * cm_zsign(), 0);
    }
    else
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 0, 0, 0);
    }
}

void cm_place(float x, float y, float z)
{
    PostureModule(0x3, x, y, z);
}

float cm_ease(float u)                  // 0 - 1, fast then easing in
{
    if (u >= 1.0f)
    {
        return 1.0f;
    }
    if (u <= 0)
    {
        return 0;
    }
    return 1.0f - (1.0f - u) * (1.0f - u);
}

// the article each frame: started from its code, then its own cm_run
void cem_frame()
{
    cm_still();
    if (cm_on == 0)
    {
        if (WorkModuleF(0, 0x0f000340) < -1.0f)
        {
            return;                         // (never: keeps the function referenced the same way)
        }
        if (cm_take() == 0)
        {
            VisibilityModule(0x2710, 0);
            cm_wait += 1;
            if (cm_wait > cm_wait_max())
            {
                cm_remove();
            }
            return;
        }
        cm_on = 1;
        cm_t = 0;
        cm_phase = 0;
        cm_pt = 0;
        cm_live = 0;
        cm_len = 0;
        MotionModule(0x1, cm_tier(), 0, 0.0f);
        VisibilityModule(0x2710, 1);
        cm_start();
    }
    if (cm_owner_gone())
    {
        cm_remove();
        return;
    }
    if (StopModule(0x1))
    {
        return;
    }
    cm_t += 1;
    cm_pt += 1;
    cm_run();
}
'''

BALL = r'''
// ---- the cement ball (alpha / gamma): flies along its aim; where it meets the stage it asks its owner for a pillar
// (alpha) / slab (gamma) there; one that hits a fighter (status 3: its hit method) asks for it under him (alpha: the
// floor under the ball) / where it hit (gamma). Life 2 s (MHUR's).
float cm_vx;
float cm_vy;
float cm_rx;            // the request's point
float cm_ry;
int cm_rsurf;
int cb_life() { return 120; }
float cb_speed()
{
    if (cm_type == 1)
    {
        return 3.2f;
    }
    return 2.6f;
}

float cb_damage()                       // MHUR / 7.5: alpha 40 .. 60, gamma 44 .. 60
{
    if (cm_type == 1)
    {
        return cb_alpha_dmg(cm_level) / 7.5f;
    }
    return (42.0f + 2.0f * (float)cm_level) / 7.5f;
}

float cb_alpha_dmg(int lv)
{
    if (lv <= 4)
    {
        return 37.0f + 3.0f * (float)lv;
    }
    if (lv <= 6)
    {
        return 41.0f + 2.0f * (float)lv;
    }
    if (lv <= 8)
    {
        return 41.0f + 2.0f * (float)lv;
    }
    return 60.0f;
}

void cm_start()
{
    float a;
    a = (float)cm_surf * 0.0174533f;    // its parameter: the aim, screen degrees
    cm_vx = cb_speed() * MathF(0x4, a);
    cm_vy = cb_speed() * MathF(0x5, a);
    cm_z = 0;
    if (cm_vx < 0)
    {
        cm_turn(2);
    }
    else
    {
        cm_turn(1);
    }
    cm_place(cm_x, cm_y, 0);
    cm_hit(cb_damage(), 3.0f * cm_size());
}

// the stage between here and the next step (LINE_* variables, world space); passable platforms only when falling
int cb_meet()
{
    WorkModule(0, cm_x, 0x0f0003d0);
    WorkModule(0, cm_y, 0x0f0003d1);
    WorkModule(0, cm_x + cm_vx, 0x0f0003d2);
    WorkModule(0, cm_y + cm_vy, 0x0f0003d3);
    if (cm_vy > 0)
    {
        WorkModule(0, 3.0f, 0x0f0003d4);
    }
    else
    {
        WorkModule(0, 1.0f, 0x0f0003d4);
    }
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f)
    {
        return 0;
    }
    cm_rx = WorkModuleF(0, 0x0f0003d6);
    cm_ry = WorkModuleF(0, 0x0f0003d7);
    cm_rsurf = cb_surface((int)(WorkModuleF(0, 0x0f0003d8) + 0.5f), WorkModuleF(0, 0x0f0003d9));
    return 1;
}

int cb_surface(int kind, float nx)      // LINE_KIND 1 floor, 2 wall, 3 ceiling -> 1 floor, 2 / 3 wall facing right /
{                                       // left, 4 ceiling
    if (kind == 1)
    {
        return 1;
    }
    if (kind == 3)
    {
        return 4;
    }
    if (nx > 0)
    {
        return 2;
    }
    return 3;
}

// its request, when his VAR_28 is free (else it waits, invisible, a few frames)
int cb_request()
{
    if (cm_shared(4) > 0.5f)
    {
        return 0;
    }
    cm_share(5, cm_rx);
    cm_share(6, cm_ry);
    cm_share(4, (float)(cm_type + 2 + 16 * cm_level + 256 * cm_rsurf));
    return 1;
}

// hit a fighter: alpha's pillar from the floor under it (60 down), gamma's slab where it is (no surface)
void cb_hit_fighter()
{
    cm_rx = cm_x;
    cm_ry = cm_y;
    cm_rsurf = 0;
    if (cm_type != 1)
    {
        return;
    }
    WorkModule(0, cm_x, 0x0f0003d0);
    WorkModule(0, cm_y, 0x0f0003d1);
    WorkModule(0, cm_x, 0x0f0003d2);
    WorkModule(0, cm_y - 60.0f, 0x0f0003d3);
    WorkModule(0, 3.0f, 0x0f0003d4);
    if (WorkModuleF(0, 0x0f0003d4) > 0.5f)
    {
        cm_ry = WorkModuleF(0, 0x0f0003d7);
        cm_rsurf = 1;
    }
    else
    {
        cm_rsurf = -1;                  // nothing under it: no pillar
    }
}

void cm_run()
{
    if (cm_phase == 1)                  // met: asking (invisible, no hitbox)
    {
        if (cm_rsurf < 0 || cb_request() || cm_pt > 8)
        {
            cm_remove();
        }
        return;
    }
    if (StatusModule(0) == 3)           // its hitbox met a fighter / a shield
    {
        cb_hit_fighter();
        cm_phase = 1;
        cm_pt = 0;
        cm_hit(0, 0);
        VisibilityModule(0x2710, 0);
        return;
    }
    if (cm_t >= cb_life())
    {
        cm_remove();
        return;
    }
    if (cb_meet())
    {
        cm_x = cm_rx;
        cm_y = cm_ry;
        cm_place(cm_x, cm_y, 0);
        cm_phase = 1;
        cm_pt = 0;
        cm_hit(0, 0);
        VisibilityModule(0x2710, 0);
        return;
    }
    cm_x = cm_x + cm_vx;
    cm_y = cm_y + cm_vy;
    cm_place(cm_x, cm_y, 0);
}
'''

PILLAR = r'''
// ---- the pillar (alpha): rises from the surface the ball met (a floor up, a ceiling down, a wall sideways), its
// collision a solid box of the same length every frame; a fighter on top rides it; it stands cm_life() frames, then
// crumbles; the 8th newest and older crumble at once (at most 7 alive).
int cp_rise() { return 18; }            // frames to full height
int cp_cap() { return 7; }
float cp_height() { return 42.0f; }     // at level 1 (x the size: 1 / 1.15 / 1.3)
float cp_width() { return 9.0f; }
float cp_top_safe() { return 50.0f; }   // its top stays this far under the top blast line (a rider is not KO'd riding)

float cp_damage()                       // MHUR 60 63 66 70 72 74 76 78 80 / 7.5
{
    if (cm_level <= 3)
    {
        return (57.0f + 3.0f * (float)cm_level) / 7.5f;
    }
    if (cm_level == 4)
    {
        return 70.0f / 7.5f;
    }
    return (62.0f + 2.0f * (float)cm_level) / 7.5f;
}

int cp_dir()                            // its growth: 3 up (floor / under a fighter), 4 down (ceiling), 1 / 2 sideways
{
    if (cm_surf == 4)
    {
        return 4;
    }
    if (cm_surf == 2)
    {
        return 1;
    }
    if (cm_surf == 3)
    {
        return 2;
    }
    return 3;
}

void cm_start()
{
    float top;
    cm_full = cp_height() * cm_size();
    if (cp_dir() == 3)
    {
        top = StageData(0x2) - cp_top_safe();
        if (cm_y + cm_full > top)
        {
            cm_full = top - cm_y;
        }
        if (cm_full < 4.0f)
        {
            cm_full = 4.0f;
        }
    }
    cm_turn(cp_dir());
    cm_len = 0.3f;
    cp_apply();
}

// its box and model at cm_len (the origin at its tip: the hitbox rides the top)
int cp_apply()
{
    float w;
    float tx;
    float ty;
    int d;
    int st;
    w = cp_width() * cm_size() * 0.5f;
    d = cp_dir();
    tx = cm_x;
    ty = cm_y;
    if (d == 3)
    {
        ty = cm_y + cm_len;
        st = cm_box(cm_x - w, cm_y, cm_x + w, ty, 1);
    }
    else if (d == 4)
    {
        ty = cm_y - cm_len;
        st = cm_box(cm_x - w, ty, cm_x + w, cm_y, 1);
    }
    else if (d == 1)
    {
        tx = cm_x + cm_len;
        st = cm_box(cm_x, cm_y - w, tx, cm_y + w, 1);
    }
    else
    {
        tx = cm_x - cm_len;
        st = cm_box(tx, cm_y - w, cm_x, cm_y + w, 1);
    }
    cm_place(tx, ty, 0);
    cm_model(0, cm_len);
    return st;
}

void cm_run()
{
    float before;
    int st;
    if (cm_phase == 0)
    {
        before = cm_len;
        cm_len = cm_full * cm_ease((float)cm_pt / (float)cp_rise());
        if (cm_len < 0.3f)
        {
            cm_len = 0.3f;
        }
        cm_hit(cp_damage(), 0.6f * cp_width() * cm_size());
        st = cp_apply();
        if (st == 2)
        {
            cm_len = before;            // a fighter in the way: it waits (model and collision together)
            cm_pt -= 1;
            cp_apply();
        }
        if (cm_pt >= cp_rise() && st != 2)
        {
            cm_phase = 1;
            cm_pt = 0;
            cm_hit(0, 0);
        }
        return;
    }
    if (cm_phase == 1)
    {
        cp_apply();                     // every frame (the collision's heartbeat)
        if (cm_pt >= cm_life() || cm_too_old(3, cp_cap(), 64))
        {
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
        }
        return;
    }
    cm_len = cm_crumble_from * (1.0f - (float)cm_pt / (float)cm_crumble_frames());
    if (cm_pt >= cm_crumble_frames() || cm_len < 0.3f)
    {
        cm_remove();
        return;
    }
    cp_apply();
}
'''

SLAB = r'''
// ---- the slab (gamma): a platform (drop-through) spreading where the ball met: from a wall out (a shelf), on a floor /
// under a ceiling / in the air both ways; its collision the line along its top, the same length every frame; stands
// cm_life() frames, then shrinks away; the 4th newest and older go at once (at most 3 alive).
int cs_spread() { return 15; }
int cs_cap() { return 3; }
float cs_length() { return 32.0f; }     // at level 1 (x the size)
float cs_thick() { return 3.0f; }

float cs_damage()                       // MHUR 73 77 81 85 88 91 94 97 100 / 7.5
{
    if (cm_level <= 4)
    {
        return (69.0f + 4.0f * (float)cm_level) / 7.5f;
    }
    return (73.0f + 3.0f * (float)cm_level) / 7.5f;
}

// its top's Y and the side it spreads to (0 both ways, 1 right, -1 left)
float cs_top()
{
    if (cm_surf == 1)
    {
        return cm_y + cs_thick();       // lying on the floor
    }
    if (cm_surf == 4)
    {
        return cm_y - 0.5f;             // under the ceiling
    }
    return cm_y + cs_thick() * 0.5f;
}

float cs_side()
{
    if (cm_surf == 2)
    {
        return 1.0f;
    }
    if (cm_surf == 3)
    {
        return -1.0f;
    }
    return 0;
}

void cm_start()
{
    cm_full = cs_length() * cm_size();
    cm_turn(1);
    cm_len = 0.5f;
    cs_apply();
}

void cs_apply()
{
    float a;
    float b;
    float s;
    s = cs_side();
    if (s > 0)
    {
        a = cm_x;
        b = cm_x + cm_len;
    }
    else if (s < 0)
    {
        a = cm_x - cm_len;
        b = cm_x;
    }
    else
    {
        a = cm_x - cm_len * 0.5f;
        b = cm_x + cm_len * 0.5f;
    }
    cm_box(a, cs_top() - cs_thick(), b, cs_top(), 2);
    cm_place((a + b) * 0.5f, cs_top(), 0);
    cm_model((b - a) * 0.5f, (b - a) * 0.5f);
}

void cm_run()
{
    if (cm_phase == 0)
    {
        cm_len = cm_full * cm_ease((float)cm_pt / (float)cs_spread());
        if (cm_len < 0.5f)
        {
            cm_len = 0.5f;
        }
        cm_hit(cs_damage(), 0.5f * cm_len + 2.0f);
        cs_apply();
        if (cm_pt >= cs_spread())
        {
            cm_phase = 1;
            cm_pt = 0;
            cm_hit(0, 0);
        }
        return;
    }
    if (cm_phase == 1)
    {
        cs_apply();
        if (cm_pt >= cm_life() || cm_too_old(4, cs_cap(), 16))
        {
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
        }
        return;
    }
    cm_len = cm_crumble_from * (1.0f - (float)cm_pt / (float)cm_crumble_frames());
    if (cm_pt >= cm_crumble_frames() || cm_len < 0.5f)
    {
        cm_remove();
        return;
    }
    cs_apply();
}
'''

WALL = r'''
// ---- a wall section (beta): from its start (VAR_25 / 26, its depth in VAR_27) it grows in its direction while its
// owner's VAR_31 says it is the growing one (its id) and grows this frame (64), cw_speed() a frame (his tip moves the
// same); its collision: on the stage plane, a solid box where it lies on it (an X run at Z 0), or a Z run's thickness
// where it crosses Z 0. Stands 50 s, then crumbles; walls older than the 3 newest crumble at once.
int cw_cap() { return 3; }
int cw_life() { return 3000; }
float cw_speed() { return 2.5f; }       // = cem_b_speed() (cementoss.c)
float cw_height() { return 18.0f; }     // at level 1 (x the size)
float cw_thick() { return 3.2f; }

float cw_damage()                       // MHUR 125 135 145 155 160 165 170 175 180 / 7.5
{
    if (cm_level <= 4)
    {
        return (115.0f + 10.0f * (float)cm_level) / 7.5f;
    }
    return (135.0f + 5.0f * (float)cm_level) / 7.5f;
}

int cw_dir()                            // 1 right, 2 left, 3 in, 4 out
{
    return cm_surf % 8;
}

float cw_dx()
{
    if (cw_dir() == 1)
    {
        return 1.0f;
    }
    if (cw_dir() == 2)
    {
        return -1.0f;
    }
    return 0;
}

float cw_dz()
{
    if (cw_dir() == 3)
    {
        return -1.0f;
    }
    if (cw_dir() == 4)
    {
        return 1.0f;
    }
    return 0;
}

void cm_start()
{
    cm_id = (cm_surf / 8) % 64;
    cm_z = (float)(cm_surf / 512) * 0.5f - 100.0f;
    if (cw_dir() == 2)
    {
        cm_turn(2);
    }
    else if (cw_dir() == 3)
    {
        cm_turn(5);
    }
    else if (cw_dir() == 4)
    {
        cm_turn(6);
    }
    else
    {
        cm_turn(1);
    }
    cm_len = 0.3f;
    cw_apply();
}

int cw_growing()
{
    int c;
    c = (int)(cm_shared(7) + 0.5f) % 128;
    return c % 64 == cm_id && c / 64 == 1;
}

void cw_apply()
{
    float tx;
    float tz;
    float h;
    float t;
    float x0;
    float x1;
    h = cw_height() * cm_size();
    t = cw_thick() * cm_size() * 0.5f;
    tx = cm_x + cw_dx() * cm_len;
    tz = cm_z + cw_dz() * cm_len;
    cm_place(tx, cm_y, tz);
    cm_model(0, cm_len);
    if (cw_dz() == 0)
    {
        if (cm_abs(cm_z) < t)           // an X run on the stage plane: its whole length
        {
            x0 = cm_x;
            x1 = tx;
            if (x1 < x0)
            {
                x0 = tx;
                x1 = cm_x;
            }
            cm_box(x0 - t, cm_y, x1 + t, cm_y + h, 1);
            return;
        }
    }
    else if (cm_z * tz <= 0 || cm_abs(cm_z) < t || cm_abs(tz) < t)
    {
        cm_box(cm_x - t, cm_y, cm_x + t, cm_y + h, 1);  // a Z run crossing the plane: its thickness there
        return;
    }
    cm_box_off();                       // off the plane: nothing to stand on or bump into
}

void cm_run()
{
    float before;
    if (cm_phase == 0)
    {
        before = cm_len;
        if (cw_growing())
        {
            cm_len = cm_len + cw_speed();
            cm_hit(cw_damage(), 0.5f * cw_height() * cm_size());
        }
        else
        {
            cm_hit(0, 0);
            if (cm_pt > 2)
            {
                cm_phase = 1;           // no longer the growing one: done
                cm_pt = 0;
            }
        }
        cw_apply();
        if (WorkModuleF(0, 0x0f0003df) > 1.5f && WorkModuleF(0, 0x0f0003df) < 2.5f)
        {
            cm_len = before;            // a fighter in the way: held (his tip runs on: the next section meets it)
            cw_apply();
        }
        if (cw_growing())
        {
            cm_pt = 0;
        }
        return;
    }
    if (cm_phase == 1)
    {
        cm_hit(0, 0);
        cw_apply();
        if (cm_t >= cw_life() || cm_too_old(5, cw_cap(), 64))
        {
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
        }
        return;
    }
    cm_len = cm_crumble_from * (1.0f - (float)cm_pt / (float)cm_crumble_frames());
    if (cm_pt >= cm_crumble_frames() || cm_len < 0.3f)
    {
        cm_remove();
        return;
    }
    cw_apply();
}
'''

ARTICLES = {'cemball': ('0x1A5', BALL, 4), 'cempillar': ('0x1A6', PILLAR, 1), 'cemwall': ('0x1A7', WALL, 1),
            'cemslab': ('0x1A8', SLAB, 1)}


def framework(statuses):
    """the moon article's framework (parabeetle.c's head, the Parabeetle's own lines replaced)"""
    src = open(FRAMEWORK).read()
    head = src[:src.index('// ===================================================================')]
    head = head[head.index('int global0;'):]
    head = head.replace('    global14 = pb_frame; // the Parabeetle: every frame, hitstop included (below)',
                        '    global14 = cem_frame; // the article: every frame, hitstop included')
    assert 'cem_frame' in head and 'pb_' not in head
    if statuses > 1:
        head = head.replace('    global7 = 0x1;', '    global7 = 0x%x;' % statuses)
        regs = ''.join('    sv_set_mem(0x1, 0, 0x%x, func_45);\n    sv_set_mem(0x1, 0x1, 0x%x, func_46);\n'
                       '    sv_set_mem(0x1, 0x2, 0x%x, func_48);\n' % (k, k, k) for k in range(1, statuses))
        old = '    sv_set_mem(0x1, 0x2, 0, func_48);\n'
        assert old in head
        head = head.replace(old, old + regs)
    return head


def generate():
    out = {}
    for name, (kind, own, statuses) in ARTICLES.items():
        text = ('// Cementoss: his %s (weapon kind %s, a copy of Mario\'s fireball: tools/extra_kinds.json). Generated by '
                'tools/cementoss_articles_msc.py: edit it there.\n' % (name, kind)) + framework(statuses) + COMMON + own
        if name == 'cemwall':
            text = text.replace('int cm_life() { return 1800; }', 'int cm_life() { return 3000; }')
        out[name] = text
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    srcs = generate()
    for name, text in srcs.items():
        open(os.path.join(OUT, name + '.c'), 'w').write(text)
    if '--compile' in sys.argv:
        fdir = sys.argv[sys.argv.index('--compile') + 1]
        for name in srcs:
            d = os.path.join(fdir, 'script', 'msc', name)
            os.makedirs(d, exist_ok=True)
            out = os.path.join(d, name + '.mscsb')
            subprocess.run([sys.executable, os.path.join(HERE, 'msclang', 'msclang.py'), '-x',
                            os.path.join(HERE, 'mscinfo.xml'), os.path.join(OUT, name + '.c'), '-o', out], check=True)
            print('%s: %d bytes' % (out, os.path.getsize(out)))


if __name__ == '__main__':
    main()
