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
int cm_seq;             // its count (wall: the wall's) in its type, mod cm_seq_mod()
int cm_t;               // frames alive
int cm_phase;           // 0 growing / flying, 1 standing, 2 crumbling
int cm_pt;              // frames in the phase
int cm_surf;            // pillar / slab: the surface it grew from; wall: its direction
int cm_way;             // v3.3.4: a pillar's / slab's ball's flight (CEM_PLACE's way 1 - 16; 0 none)
int cm_blk;             // v3.4.5: a pillar's / slab's ball met another block's face (its surface is that block)
int cm_id;              // wall section: its id
int cm_live;            // the collision made (CEM_OP read 1 / 2 once)
float cm_x;             // its start (world)
float cm_y;
float cm_z;
float cm_len;           // its length now
float cm_full;          // its length when grown
float cm_crumble_from;

int cm_life() { return 1800; }          // frames standing (pillar / slab 30 s; the wall's own: 50 s)
int cm_broken;          // v2.5 (bug 37): broken (its health gone): its collision gone at once, a quick crumble
int cm_crumble_frames()                 // its end: back to nothing in this many frames
{
    if (cm_broken)
    {
        return 8;
    }
    return 20;
}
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

// an owner: a Cementoss (kind 0x48), or a Kirby (kind 8) with Cementoss's copy, who marks it in his VAR_31 with
// 8388608 (2^23, above every field cm_newest reads: fighters/kirby/kirby.c "Copy: Cementoss"); 0 while he has it no more
int cm_owner_ok(int s)
{
    int k;
    k = cm_slot_kind(s);
    if (k == 0x48)
    {
        return 1;
    }
    return k == 0x8 && WorkModuleF(0, 0x0f000340 + 8 * s + 7) >= 8388608.0f;
}

// its owner: the nearest Cementoss (kind 0x48, or a Kirby with his copy) with a spawn code waiting (the article is made
// at his body)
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
        if (cm_owner_ok(s) && WorkModuleF(0, 0x0f000340 + 8 * s) > 0.5f)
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

// its code: type + 256 x seq (v2.8: no level); its point and parameter (VAR_25 - 27); the code cleared (taken)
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
    cm_seq = c / 256;
    cm_x = cm_shared(1);
    cm_y = cm_shared(2);
    cm_surf = (int)(cm_shared(3) + 0.5f);
    if (cm_type == 3 || cm_type == 4)
    {
        cm_way = (cm_surf / 16) % 32;   // v3.3.4: its ball's flight (cemball cb_way) over the surface
        cm_blk = cm_surf / 512;         // v3.4.5: its ball met a block's face
        cm_surf = cm_surf % 16;
    }
    cm_share(0, 0);
    return 1;
}


float cm_size()                         // v2.3: one size at every level (MHUR's _L1 - _L3 Projectile children change none)
{
    return 1.0f;
}

// the owner gone (KO / respawn) or no longer a Cementoss (a Kirby: his copy lost)
int cm_owner_gone()
{
    int st;
    st = cm_slot_status(cm_slot);
    return cm_owner_ok(cm_slot) == 0 || st == 0xb1 || st == 0xb2;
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

// v2.2 (the user's bugs 4 / 5: no hitbox ever came out): v2's ACMD hitbox waited for FRAME 1 of a motion played at
// rate 0. Now its MSC makes it every frame it is live: AttackModule op 0x272C (Extended_Special_Hitbox's own path: ID 0,
// Part 0, bone 0), a capsule from (0, y0, z0) to (0, y1, z1) in its own frame (Y its growth, Z its facing); remade
// each frame the same Part keeps its hit record (one hit a fighter). v2.3: Clang 0 (the user: cement attacks never
// damage cement: they don't clank with a block's detector). MHUR's DamageParamTable (group Ch101) gives the
// damage (DamageValue / 7.5) and the kind: DamageType 1 (alpha's ball) no flinch, 2 (gamma's ball, jabs) a flinch, 3
// (the pillar, wall, slab) a launch, its HitPower the strength, DirectionType the way (4 up: the structures' 柱
// rows; 1 the attacker's facing: the wall; 3 the projectile's way).
void cm_hitbox(float dmg, int angle, int kbg, int bkb, float size, float y0, float z0, float y1, float z1, int nf)
{
    cm_hitbox_id(0, dmg, angle, kbg, bkb, size, y0, z0, y1, z1, nf);
}

void cm_hitbox_id(int id, float dmg, int angle, int kbg, int bkb, float size, float y0, float z0, float y1, float z1,
    int nf)
{
    cm_hitbox_full(id, dmg, angle, kbg, bkb, size, y0, z0, y1, z1, nf, 0);
}

// v3.3: facing: the hitbox's Facing Restriction (0 away from the hitbox's centre; 3 always along the attacker's facing,
// the article's own: its owner's when it was made)
void cm_hitbox_full(int id, float dmg, int angle, int kbg, int bkb, float size, float y0, float z0, float y1, float z1,
    int nf, int facing)
{
    AttackModule(0x272c, id, 0, 0, dmg, angle, kbg, 0, bkb, size, 0.0f, y0, z0, 0, 0.0f, 1.0f, 1.0f, 0, 0, 0, 0x1,
        0x1, 0x3, 0x2, 0x1, 0x3f, 0, 0xf, 0, 0x1, 0, 0, 0, 0, 0, facing, 0, 0, 0, 0, nf, 0.0f, y1, z1);
}

int cm_kbg(float power)                 // a launch (DamageType 3): KBG from MHUR's HitPower (1.0 -> 85)
{
    return (int)(60.0f + 25.0f * power);
}

void cm_hit_off()
{
    AttackModule(0x2719);
}

// v2.2 (the user's bug 12: unbreakable): its health (cm_hp, % of damage at level 1, x the size); at 0 it breaks (crumbles
// at once)
float cm_hp;
float cm_hp_scale() { return 0.5f; }   // v3.3 (the user: "less health"): every block's health and crack health x this
float cm_crack_frac() { return 0.6667f; }  // v3.3.1 (the user: "show cracking earlier"): cracked at 2/3 of its health
                                           // left, every block (MHUR's: 1/3 pillar / wall, 1/2 slab)
int cm_shake;           // frames of the hit shake left

// v3.3.4 (cem14; the user: "It seems like the cement blocks aren't breakable to opponents"): its hits come from the
// executable's pass over the game's own attack collision (tools/cementoss_cave.c cem_hitpass): every attack hitbox and
// projectile that meets its box, once a hitbox Part (one hit an attack, as the game's own hit logs), by its damage:
// CEM_DMG (0x0F0003E9: other fighters' attacks and projectiles; a teammate's with friendly fire off, his own projectiles
// and blocks never: the game's own team test) and CEM_DMG_OWN (0x0F0003EA: his own attacks, x cm_own_mult(): v2.3's
// "his moves x 2", MHUR's DurableBullet _selfAttackDamageMul). Gone: v2.2's detector hitbox (its clanks never fired in
// game, and an opponent's attack could clank with it), v2.3's guess at his attacks (his VAR_31 word near his hands) and
// v2.4's at an opponent's (an attack status near it). The pass leaves no hit record: a hit on a block is never a hit on
// him (no hitlag, no hit effect: the block shakes)
float cm_own_mult() { return 2.0f; }

void cm_hits()
{
    float d;
    WorkModule(0, (float)cm_slot, 0x0f0003e9);      // its owner (the team test's side)
    d = WorkModuleF(0, 0x0f0003e9) + cm_own_mult() * WorkModuleF(0, 0x0f0003ea);
    if (d > 0)
    {
        cm_hp -= d;
        cm_shake = 8;
    }
}

// ---- v3.3.6 (the user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on"): a block
// turned in the stage plane about its base (cm_x, cm_y) by the slope of the surface under its base: a pillar grows
// along the surface's normal (its base flush), a wall section stands square to the slope, a slab lies along it. Its
// boxes are still worked out upright ("local": as if the surface were level, about the same base); the executable turns
// them (cem16: CEM_TILT 0x0F0003F3 degrees + counter-clockwise, CEM_PIVX / CEM_PIVY 0x0F0003F4 / 5 the base): its
// collision, the line kinds, the safety pass, the hits, the balls' sweep, the placement, the platform's line. The model is
// placed at its turned point and turned by the posture's rotation (PostureModule(4, -tilt x facing, 0, 0): + tilts it
// forward, as his wall run's); its support probes and its growth's free length go along its turned faces / way
float cm_tilt;          // its angle (degrees, + counter-clockwise; 0 upright: every path as before)
float cm_tc;            // its cos / sin
float cm_ts;
int cm_base;            // the way to the surface it grew from (cm_pl_read's: 1 under, 2 / 3 left / right, 4 over; 0 none)
float cm_max_tilt() { return 45.0f; }   // its lines keep their roles (cem16: the top a floor up to 45 degrees; the YI pipe)

void cm_tilt_set(float deg)
{
    cm_tilt = deg;
    cm_tc = MathF(0x4, deg * 0.0174533f);
    cm_ts = MathF(0x5, deg * 0.0174533f);
}

// a local point (upright about its base) in the world, and a local direction
float cm_wx(float x, float y)
{
    if (cm_tilt == 0)
    {
        return x;
    }
    return cm_x + cm_tc * (x - cm_x) - cm_ts * (y - cm_y);
}

float cm_wy(float x, float y)
{
    if (cm_tilt == 0)
    {
        return y;
    }
    return cm_y + cm_ts * (x - cm_x) + cm_tc * (y - cm_y);
}

float cm_dx(float x, float y)
{
    if (cm_tilt == 0)
    {
        return x;
    }
    return cm_tc * x - cm_ts * y;
}

float cm_dy(float x, float y)
{
    if (cm_tilt == 0)
    {
        return y;
    }
    return cm_ts * x + cm_tc * y;
}

void cm_tl_write()                      // its tilt and base to the executable (before its box / full size / placement)
{
    if (cm_tilt == 0)
    {
        return;
    }
    WorkModule(0, cm_tilt, 0x0f0003f3);
    WorkModule(0, cm_x, 0x0f0003f4);
    WorkModule(0, cm_y, 0x0f0003f5);
}

// v3.3.4 (cem14; the user: "throwing a pillar projectile into a pillar while another one is forming results in a 2nd
// pillar being made inside of the first one"): a block's full size (its box grown, cm_b*) never overlaps another
// block's: the executable (CEM_PLACE 0x0F0003EE) moves it out of theirs through the face its ball came from (cm_way),
// else along its growth (base), or refuses it (0: it isn't made); then it is its full size (CEM_FINAL 0x0F0003ED)
float cm_bx0;
float cm_by0;
float cm_bx1;
float cm_by1;

void cm_box_write(float x0, float y0, float x1, float y1)
{
    WorkModule(0, x0, 0x0f0003db);
    WorkModule(0, y0, 0x0f0003dc);
    WorkModule(0, x1, 0x0f0003dd);
    WorkModule(0, y1, 0x0f0003de);
}

// v3.4.4 (the user: "blocks that are thrown under each other teleport to the top rather than growing where it's
// thrown"; "The neutral special in the clip was thrown directly at the floor under Cementoss"; "The same bug applies to
// down special too"): CEM_PLACE moves an overlapping block out "through the face its ball came from", taking the other
// block's face whose LINE is nearest back along the ball's way, whether or not that way back crosses the block. A ball
// thrown straight down at the floor beside a standing pillar: back along its way is straight up, the only face line met
// is the pillar's top, so the new pillar (its width over the old one's side) was put on that top: at its height, off
// the floor the ball hit. The same for any block of his (pillar, slab: the down special, wall section) and any way
// that doesn't cross the other block (a ball falling steeply away from a tall one was moved across to its far side).
// Now the two cases are told apart by where the ball met its surface (its base's middle on it):
// - inside another block's full size (cm_place_in): the ball met that block (a pillar still growing: its full top is
//   above the ball's contact; the stacking v3.3.4 made on purpose): CEM_PLACE as before, out through the face its ball
//   came from (onto its full top from above);
// - outside every other block's full size: the ball met the floor / wall / ceiling it hit, beside or under the other
//   block, and only the new block's body overlaps: it stays on that surface, moved along it (cm_place_slide: each way
//   along the surface asked, the smaller move taken), flush with the other block's side. No room either way: not made
// (as a placement that still overlaps after 6 moves). The executable is unchanged (cem16). (v3.4.5: no slide: cm_place_full)
float cm_px0;           // v3.4.4: the box as its ball asked for it
float cm_py0;
float cm_px1;
float cm_py1;

int cm_place_ask(int base, int k, int fam)  // CEM_PLACE for the box asked (cm_p*), way k: its answer, cm_b* as placed
{
    int r;
    cm_tl_write();                      // v3.3.6: its tilt and base first
    cm_box_write(cm_px0, cm_py0, cm_px1, cm_py1);
    WorkModule(0, (float)fam, 0x0f0003ed);         // its family (beta: its use; the others none)
    WorkModule(0, (float)(base + 8 * k), 0x0f0003ee);
    r = (int)(WorkModuleF(0, 0x0f0003ee) + 0.5f);
    cm_bx0 = cm_px0;
    cm_by0 = cm_py0;
    cm_bx1 = cm_px1;
    cm_by1 = cm_py1;
    if (r == 2)
    {
        cm_bx0 = WorkModuleF(0, 0x0f0003db);
        cm_by0 = WorkModuleF(0, 0x0f0003dc);
        cm_bx1 = WorkModuleF(0, 0x0f0003dd);
        cm_by1 = WorkModuleF(0, 0x0f0003de);
    }
    return r;
}

// 1: the middle of its base (on the surface its ball met) is inside another block's full size: a 0.5 wide, 1 deep box
// there, into the block's growth, asked of CEM_PLACE with no way (its answer 1: nothing there). CEM_PLACE's overlap
// test keeps 0.25 of slack on each side, so the 0.5 across overlaps just when the base's middle is within the other
// block's side faces, and a base on (or less than 0.25 into) another block's face is outside it. (v3.4.5: only the
// middle, not the whole base: a block flush against the face the ball met, e.g. a slab bridging off a pillar's side,
// would otherwise count, and the block would be moved out past it.) The probe registers itself as the full size; the
// ask that follows (cm_place_ask) replaces it
int cm_place_in(int base, int fam)
{
    float cx;
    float cy;
    int r;
    cx = (cm_px0 + cm_px1) * 0.5f;
    cy = (cm_py0 + cm_py1) * 0.5f;
    cm_tl_write();
    if (base == 3)
    {
        cm_box_write(cx - 0.25f, cm_py0, cx + 0.25f, cm_py0 + 1.0f);
    }
    else if (base == 4)
    {
        cm_box_write(cx - 0.25f, cm_py1 - 1.0f, cx + 0.25f, cm_py1);
    }
    else if (base == 1)
    {
        cm_box_write(cm_px0, cy - 0.25f, cm_px0 + 1.0f, cy + 0.25f);
    }
    else
    {
        cm_box_write(cm_px1 - 1.0f, cy - 0.25f, cm_px1, cy + 0.25f);
    }
    WorkModule(0, (float)fam, 0x0f0003ed);
    WorkModule(0, (float)base, 0x0f0003ee);
    r = (int)(WorkModuleF(0, 0x0f0003ee) + 0.5f);
    return r != 1;
}

// a pillar (upright) whose growth meets another block straight ahead (a 0.5 wide column along its middle, from its base
// to its full length, overlaps one: a block over the floor it was thrown at): it grows from where its ball met the
// surface, its length up to that block's near face (CEM_PLACE asked with the column and its growth's way: the column is
// moved back until its far end is on that face), if that leaves it at least 4 long (cp_length's least); cm_cap keeps
// its length there when cp_length sweeps it again. 1: trimmed (cm_p* the trimmed box)
float cm_cap;           // v3.4.4: a pillar's longest (0: no limit)
int cm_place_trim(int base, int fam)
{
    float cx;
    float cy;
    float cap;
    int k;
    if (cm_type != 3 || cm_tilt != 0)
    {
        return 0;
    }
    cx = (cm_px0 + cm_px1) * 0.5f;
    cy = (cm_py0 + cm_py1) * 0.5f;
    cm_tl_write();
    k = 13;                             // its growth's way: base 3 up, 4 down, 1 right, 2 left
    if (base == 3)
    {
        cm_box_write(cx - 0.25f, cm_py0, cx + 0.25f, cm_py1);
    }
    else if (base == 4)
    {
        cm_box_write(cx - 0.25f, cm_py0, cx + 0.25f, cm_py1);
        k = 5;
    }
    else if (base == 1)
    {
        cm_box_write(cm_px0, cy - 0.25f, cm_px1, cy + 0.25f);
        k = 9;
    }
    else
    {
        cm_box_write(cm_px0, cy - 0.25f, cm_px1, cy + 0.25f);
        k = 1;
    }
    WorkModule(0, (float)fam, 0x0f0003ed);
    WorkModule(0, (float)(base + 8 * k), 0x0f0003ee);
    if ((int)(WorkModuleF(0, 0x0f0003ee) + 0.5f) != 2)
    {
        return 0;                       // nothing ahead (1), or no way out (3)
    }
    if (base == 3)
    {
        cap = WorkModuleF(0, 0x0f0003de) - cm_py0;
    }
    else if (base == 4)
    {
        cap = cm_py1 - WorkModuleF(0, 0x0f0003dc);
    }
    else if (base == 1)
    {
        cap = WorkModuleF(0, 0x0f0003dd) - cm_px0;
    }
    else
    {
        cap = cm_px1 - WorkModuleF(0, 0x0f0003db);
    }
    if (cap < 4.0f)
    {
        cap = 4.0f;                     // v3.4.5: 4 at the least, overlapping the block ahead (v3.4.4: not trimmed)
    }
    if (base == 3)
    {
        cm_py1 = cm_py0 + cap;
    }
    else if (base == 4)
    {
        cm_py0 = cm_py1 - cap;
    }
    else if (base == 1)
    {
        cm_px1 = cm_px0 + cap;
    }
    else
    {
        cm_px0 = cm_px1 - cap;
    }
    cm_cap = cap;
    return 1;
}

// v3.4.5 (the user: "the Cement block fix didn't seem to work for them teleporting vertically"; "if there isn't room for
// a block, it should still be made but not warp"; "it's ok if it 'traps fighters' as long as they get pushed out of
// it"): v3.4.4 still moved a block whose base was inside another block's full size (cm_place_in) out through the face its
// ball came from (CEM_PLACE: onto that block's top), and slid one that only overlapped along its surface (as far as it
// took: under a slab bridging off a pillar, both ways blocked for a long way, it went across or, with no room, wasn't
// made). Now a block is made where its ball met the surface it hit, always:
// - stacked only on what the ball hit: its ball met a block's face (cm_blk: CEM_SWEEP's contact) and its base is
//   inside that block's full size (a block still growing toward its full size: the v3.3.4 stacking): CEM_PLACE asked
//   with the way straight into that face (cm_place_back; v3.4.4 used the ball's own way, which from a slanting ball moved
//   it sideways), taken only when the move is straight out along its growth (0.5 across at most); anything else (no way
//   out): made where the ball met it;
// - a pillar with a block straight ahead (cm_place_trim): its length limited to that block's near face, 4 at the least
//   (shorter: 4 long, overlapping it);
// - otherwise as asked, overlapping another block if it does (no slide, no refusal): its full size registered as it is
//   (CEM_FINAL), the cave's safety pass pushes fighters out of it
int cm_place_straight(int base)         // 1: the box CEM_PLACE gave (cm_b*) is the asked one (cm_p*) moved straight out
{
    float mx;
    float my;
    float a;
    float o;
    mx = (cm_bx0 + cm_bx1 - cm_px0 - cm_px1) * 0.5f;
    my = (cm_by0 + cm_by1 - cm_py0 - cm_py1) * 0.5f;
    a = mx * cm_dx(1.0f, 0) + my * cm_dy(1.0f, 0);     // along its local X (tilted with it)
    o = mx * cm_dx(0, 1.0f) + my * cm_dy(0, 1.0f);     // along its local Y
    if (base == 1 || base == 2)
    {
        a = o;                          // a wall's surface runs along its local Y; out along its local X
        o = mx * cm_dx(1.0f, 0) + my * cm_dy(1.0f, 0);
    }
    if (base == 4 || base == 2)
    {
        o = -o;                         // its growth's way: base 3 / 1 +, 4 / 2 -
    }
    return cm_abs(a) <= 0.5f && o >= -0.05f;
}

int cm_place_back(int base)             // the way into the face its base is on (CEM_PLACE moves it back out along its growth)
{
    if (base == 3)
    {
        return 5;                       // grows up: as a ball falling straight down (out through a top)
    }
    if (base == 4)
    {
        return 13;                      // grows down: straight up (out through an underside)
    }
    if (base == 1)
    {
        return 1;                       // grows right: straight left (out through a right side)
    }
    return 9;                           // grows left: straight right (out through a left side)
}

int cm_place_full(int base, int fam)
{
    cm_px0 = cm_bx0;
    cm_py0 = cm_by0;
    cm_px1 = cm_bx1;
    cm_py1 = cm_by1;
    if (cm_blk != 0 && cm_way != 0 && base >= 1 && base <= 4 && cm_place_in(base, fam))
    {
        if (cm_place_ask(base, cm_place_back(base), fam) == 2 && cm_place_straight(base))
        {
            return 1;                   // onto the full face of the block its ball met (CEM_PLACE registered it)
        }
    }
    cm_place_trim(base, fam);           // a pillar with a block straight ahead: limited to it (4 at the least)
    cm_bx0 = cm_px0;
    cm_by0 = cm_py0;
    cm_bx1 = cm_px1;
    cm_by1 = cm_py1;
    cm_final(fam);                      // where its ball met the surface: its full size as it is
    return 1;
}

void cm_final(int fam)                  // cm_b* is its full size (kept while it lives)
{
    cm_tl_write();
    cm_box_write(cm_bx0, cm_by0, cm_bx1, cm_by1);
    WorkModule(0, (float)fam, 0x0f0003ed);
}

// the hit shake: its model nudged a little each frame for cm_shake frames
float cm_shake_x()
{
    if (cm_shake <= 0)
    {
        return 0;
    }
    cm_shake -= 1;
    if (cm_shake % 2)
    {
        return 0.6f;
    }
    return -0.6f;
}

// ---- v2.7 (the user: "make it so pillars and walls in the air have to touch some type of ground or they break";
// "that's how it works in MHUR"): MHUR's projectile DB gives a block a delay to vanish once the surface it was set on is
// gone (設置先が存在しない時に消えるまでのディレイ / 設置先の壁が..., read for every bullet: MHUR.exe 0x143caeb3a /
// 0x143caebca) but sets it only for gamma's slab (1.0 / 1.2 s), and the slab is exempt here (the user's exception:
// it never breaks for want of ground and counts as ground). The rest is the coordinator's rule, directional so that a
// cluster of blocks can't hold itself up: a pillar / wall section is supported while
//   - something is under it (a probe down out of its bottom meets stage, a slab or another block), or
//   - a probe out of a side or its top meets stage collision or a slab: not a pillar / wall block (one of those
//     counts only from below: "below" makes no cycle, so a floating cluster loses its lowest block first, then the
//     rest, a check at a time; a chain on the ground holds).
// What a side / top probe met: a slab or a stage platform if a drop-through line is near (line tests with and without
// passable lines, 21 up / down through it: a slab is 19.5 thick at most); else a block if it is a closed box no deeper
// than a block along the probe (a probe back from 95 past the contact meets its far face; the longest block is 94),
// else stage (a stage piece thinner than 95 across reads as a block: not counted from the side).
// Line tests either way: each block's collision is its box inset by cm_inset() (cm_box), and its probes start
// cm_inset() / 2 inside its nominal face: outside its own collision, so they never meet it, one-sided or two-sided,
// while something touching its face (at the nominal face) is met. 3 probes a face (0.15 / 0.5 / 0.85 along it), 1.5
// out. Checked when its growth ends, then every 6 frames; unsupported, it breaks (its collision gone at once, the quick
// crumble). A beta wall's sections each stand on their own (each MHUR section is its own bullet set on its own ground).
// A slab touching a side between the probes: a sweep along the side 0.3 out (cm_supported's last part)
float cm_inset() { return 0.02f; }
float cm_hx;            // the last probe's contact (world)
float cm_hy;

// v3.4.2: Line_Test's mode is Space + 2 x Floors, and Floors 1 LEAVES OUT the passable (drop-through) lines
// (tools/line_test_cave.py: `all` = !(mode & 2); on the game's code: tools/cementoss_cave_test.py). v2.4 - v3.4.1 had
// it the other way round everywhere: falling balls went through platforms and slab tops, support probes meant to see
// them missed them (a pillar on a slab broke as it finished growing: the quick shrinking crumble), and sweeps meant for
// solid lines stopped at platforms. Every call now names what it wants
float cm_lt_all() { return 1.0f; }      // world space, every line: passable platforms / slab tops counted
float cm_lt_solid() { return 3.0f; }    // world space, solid lines only

int cm_probe(float x0, float y0, float x1, float y1, int pass)
{
    WorkModule(0, x0, 0x0f0003d0);
    WorkModule(0, y0, 0x0f0003d1);
    WorkModule(0, x1, 0x0f0003d2);
    WorkModule(0, y1, 0x0f0003d3);
    if (pass)
    {
        WorkModule(0, cm_lt_all(), 0x0f0003d4);     // passable platforms counted
    }
    else
    {
        WorkModule(0, cm_lt_solid(), 0x0f0003d4);   // solid lines only
    }
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f)
    {
        return 0;
    }
    cm_hx = WorkModuleF(0, 0x0f0003d6);
    cm_hy = WorkModuleF(0, 0x0f0003d7);
    return 1;
}

// the slope at its base: a line test from 2 out of its surface (the way out of it: cx, cy) to 4 into it; the angle
// from that way to the line's normal (under 1.5 degrees: level; at most cm_max_tilt(); a normal not facing that way, a
// corner or nothing met: level)
float cm_tilt_of(float cx, float cy)
{
    float nx;
    float ny;
    float a;
    if (cm_probe(cm_x + cx * 2.0f, cm_y + cy * 2.0f, cm_x - cx * 4.0f, cm_y - cy * 4.0f, 1) == 0)
    {
        return 0;
    }
    nx = WorkModuleF(0, 0x0f0003d9);
    ny = WorkModuleF(0, 0x0f0003da);
    if (nx * cx + ny * cy < 0.5f)
    {
        return 0;
    }
    a = MathF(0x1, cx * ny - cy * nx, cx * nx + cy * ny) * 57.29578f;
    if (cm_abs(a) < 1.5f)
    {
        return 0;
    }
    if (a > cm_max_tilt())
    {
        return cm_max_tilt();
    }
    if (a < -cm_max_tilt())
    {
        return -cm_max_tilt();
    }
    return a;
}

int cm_probe_l(float x0, float y0, float x1, float y1, int pass)    // a probe given upright about its base
{
    return cm_probe(cm_wx(x0, y0), cm_wy(x0, y0), cm_wx(x1, y1), cm_wy(x1, y1), pass);
}

// a drop-through line within 21 above / below (x, y): a slab's top or a stage platform
int cm_passable_near(float x, float y)
{
    float y3;
    if (cm_probe(x, y + 21.0f, x, y - 21.0f, 1) == 0)
    {
        return 0;
    }
    y3 = cm_hy;
    if (cm_probe(x, y + 21.0f, x, y - 21.0f, 0) == 0)
    {
        return 1;
    }
    return y3 > cm_hy + 0.01f;
}

// what a probe out of a side / the top (direction dx, dy) met at the contact: 1 support (stage or a slab), 0 a block
int cm_side_support(float dx_, float dy_)
{
    float px;
    float py;
    float dx;
    float dy;
    dx = cm_dx(dx_, dy_);               // v3.3.6: its turned way
    dy = cm_dy(dx_, dy_);
    px = cm_hx;
    py = cm_hy;
    if (cm_passable_near(px + dx * 0.5f, py + dy * 0.5f))
    {
        return 1;
    }
    if (cm_probe(px + dx * 95.0f, py + dy * 95.0f, px + dx * 0.1f, py + dy * 0.1f, 0))
    {
        return 0;                       // a closed box no deeper than a block: a pillar / wall
    }
    return 1;
}

int cm_supported(float x0, float y0, float x1, float y1)
{
    int k;
    float u;
    float px;
    float py;
    float e;
    e = cm_inset() * 0.5f;
    k = 0;
    while (k < 3)
    {
        u = 0.15f + 0.35f * (float)k;   // 0.15, 0.5, 0.85 along each face
        px = x0 + (x1 - x0) * u;
        py = y0 + (y1 - y0) * u;
        if (cm_probe_l(px, y0 + e, px, y0 - 1.5f, 1))
        {
            return 1;                   // under it: anything
        }
        // v3.3.6: the face on the surface it grew from (cm_base: a sideways pillar out of a block's side, one under a
        // block's underside) is held by anything there, a block too (the older one: no cycle)
        if (cm_probe_l(px, y1 - e, px, y1 + 1.5f, 1) && (cm_base == 4 || cm_side_support(0, 1.0f)))
        {
            return 1;
        }
        if (cm_probe_l(x0 + e, py, x0 - 1.5f, py, 1) && (cm_base == 2 || cm_side_support(-1.0f, 0)))
        {
            return 1;
        }
        if (cm_probe_l(x1 - e, py, x1 + 1.5f, py, 1) && (cm_base == 3 || cm_side_support(1.0f, 0)))
        {
            return 1;
        }
        k += 1;
    }
    // a slab / platform touching a face between the probes (a slab is only 6.5 thick): a sweep along each side and the
    // top, 0.3 outside it; what it meets counts only if a drop-through line is there (a slab / a platform)
    if (cm_probe_l(x0 - e - 0.3f, y0 + e, x0 - e - 0.3f, y1 - e, 1) &&
        cm_passable_near(cm_hx + cm_dx(-0.5f, 0), cm_hy + cm_dy(-0.5f, 0)) ||
        cm_probe_l(x1 + e + 0.3f, y0 + e, x1 + e + 0.3f, y1 - e, 1) &&
        cm_passable_near(cm_hx + cm_dx(0.5f, 0), cm_hy + cm_dy(0.5f, 0)) ||
        cm_probe_l(x0 + e, y1 + e + 0.3f, x1 - e, y1 + e + 0.3f, 1) &&
        cm_passable_near(cm_hx + cm_dx(0, 0.5f), cm_hy + cm_dy(0, 0.5f)))
    {
        return 1;
    }
    return 0;
}

int cm_pl;              // v3.3.5: 0 looking for its surface's line, 1 on it, 2 that line just went, 3 gone (checked)
int cm_support_check()                  // in its standing phase: 1 when it has to break now
{
    float e;
    if (cm_live == 0 || cm_pt % 6 != 1 && cm_pl != 2)
    {
        return 0;
    }
    if (cm_pl == 2)
    {
        cm_pl = 3;                      // v3.3.5: its surface's line went: checked at once
    }
    e = cm_inset();                     // its nominal box: the collision (read back) less the inset
    if (cm_supported(WorkModuleF(0, 0x0f0003db) - e, WorkModuleF(0, 0x0f0003dc) - e, WorkModuleF(0, 0x0f0003dd) + e,
                     WorkModuleF(0, 0x0f0003de) + e))
    {
        return 0;
    }
    cm_broken = 1;
    cm_box_off();
    return 1;
}

// ---- v3.3.5 (the user: "make cement formable over platforms and follow the platform", "If the platform disappears,
// the block should break as if it wasn't on the ground", "The gamma slabs should still be the exception to the ground
// rule"): a block on a line (a platform, a moving floor, a wall, another block) moves with it. Each frame it reads the
// executable's CEM_PLAT (0x0F0003F0: the line at its base face, found by the game's own line query, drop-through lines
// in: tools/cementoss_cave.c "v3.3.5"), and moves its start and its full size by that line's move since the last read
// (CEM_PDX / CEM_PDY 0x0F0003F1 / 2); its collision follows by the vertex moves, which carry its riders. way: 1 a floor
// under it, 2 / 3 a wall at its left / right face, 4 a ceiling over it. Nothing found (0): the way written again, looked
// for each frame. Its line gone (2): cm_pl 2, and the article decides (a pillar / wall section: its support check at
// once, cm_support_check; the stairs: they crumble; a slab: it stays where it is, still ground)
float cm_pdx;
float cm_pdy;
int cm_pl_read(int way)
{
    int st;
    cm_pdx = 0;
    cm_pdy = 0;
    if (way == 0 || cm_pl >= 2 || cm_broken)
    {
        return 0;
    }
    if (cm_pl == 0)
    {
        WorkModule(0, (float)way + 0, 0x0f0003f0);
    }
    st = (int)(WorkModuleF(0, 0x0f0003f0) + 0.5f);
    if (st == 2)
    {
        cm_pl = 2;
        return 2;
    }
    if (st == 0)
    {
        cm_pl = 0;
        return 0;
    }
    cm_pl = 1;
    cm_pdx = WorkModuleF(0, 0x0f0003f1);
    cm_pdy = WorkModuleF(0, 0x0f0003f2);
    cm_x += cm_pdx;
    cm_y += cm_pdy;
    cm_bx0 += cm_pdx;
    cm_bx1 += cm_pdx;
    cm_by0 += cm_pdy;
    cm_by1 += cm_pdy;
    return 1;
}

int cm_damaged()
{
    if (cm_hp <= 0)
    {
        cm_broken = 1;
        cm_box_off();
        return 1;
    }
    return 0;
}

// the collision (tools/cementoss_cave.c): a solid box (1) or a passable platform's line along its top (2), 0 removed.
// Returns the cave's answer: 1 live, 2 held (a fighter in the way: the box kept), 3 refused, 0 none
int cm_box(float x0, float y0, float x1, float y1, int op)
{
    int st;
    if (cm_broken)
    {
        return 0;                       // broken: no collision while it crumbles
    }
    cm_tl_write();                      // v3.3.6: its tilt and base (carried: its base moved)
    WorkModule(0, x0 + cm_inset(), 0x0f0003db);     // v2.7: the collision inset a little (cm_supported's probes)
    WorkModule(0, y0 + cm_inset(), 0x0f0003dc);
    WorkModule(0, x1 - cm_inset(), 0x0f0003dd);
    WorkModule(0, y1 - cm_inset(), 0x0f0003de);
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
    cm_hit_off();
    BattleObject(0x9);
}

// the model: the variant's motion (0 / 1 / 2: L1 / L2 / L3, the other variants hidden) and its length (ModelModule 7:
// weapons name joints 0x7D0 + bone, tools/cementoss_build.py blocks): a rising block's Tip up its Y (v2.2: MHUR's
// mesh at his scale, its base at the origin), the slab's Tip / Base along +Z / -Z
// v2.5 (MHUR's DB: Any ひび割れ体力): at its crack health MHUR swaps in the block's _Crack mesh; here the cracked copy
// of its variant (cementoss_build.py: wall / slab 3 - 5, pillar 8 - 15), the intact one scaled to nothing
float cm_crack_hp;
int cm_cracked()
{
    return cm_hp <= cm_crack_hp;
}

void cm_scale(int v, float s)           // variant v's Tip / Base scaled (0: hidden)
{
    ModelModule(0, 0x7d1 + 2 * v, s, s, s);
    ModelModule(0, 0x7d2 + 2 * v, s, s, s);
}

int cm_var3()                           // a wall's / slab's variant: 0, or its cracked copy (3) (v2.8: level 1's only)
{
    if (cm_cracked())
    {
        cm_scale(0, 0);
        cm_scale(3, 1.0f);
        return 3;
    }
    cm_scale(3, 0);
    cm_scale(0, 1.0f);
    return 0;
}

void cm_model(float tip, float base)
{
    int v;
    v = cm_var3();
    ModelModule(0x7, 0x7d1 + 2 * v, 0, 0, tip);
    ModelModule(0x7, 0x7d2 + 2 * v, 0, 0, -base);
}

void cm_model_up(float len)
{
    int v;
    v = cm_var3();
    ModelModule(0x7, 0x7d1 + 2 * v, 0, len, 0);
    ModelModule(0x7, 0x7d2 + 2 * v, 0, 0, 0);
}

// a rising block's turn (v2.2: its growth is its +Y): 3 up (none), 4 down (ceiling: 180 about X), 1 / 2 sideways
// (a wall: +Y turned onto its facing, +90 about X; the facing toward the growth)
void cm_turn_up(int d)
{
    if (d == 4)
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 180.0f, 0, 0);
    }
    else if (d == 1 || d == 2)
    {
        if (d == 1)
        {
            PostureModule(0, 1.0f);
        }
        else
        {
            PostureModule(0, -1.0f);
        }
        PostureModule(0x2717, 90.0f, 0, 0);
    }
    else
    {
        PostureModule(0, 1.0f);
        PostureModule(0x2717, 0, 0, 0);
    }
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

// v3.3.2 (the user's clip: down in the stairs ride, the new descending stairs drawn far ahead at his height): a facing
// set here (PostureModule 0: set_lr) doesn't turn the model by itself; the game turns it on update_rot_y_lr (MSC
// PostureModule(2), vanilla weapons' func_35 after 0x271C). An article takes its owner's facing as it is made, so only
// one facing the other way was drawn wrong: descending stairs (their model rises back toward him) and stairs turned in
// his start were drawn unturned, rising away from their foot (st_place puts the foot ahead / below)
void cm_turn(int d)
{
    if (d == 2)
    {
        PostureModule(0, -1.0f);
        PostureModule(0x2);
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
        PostureModule(0x2);
        PostureModule(0x2717, 0, 0, 0);
    }
}

void cm_place(float x, float y, float z)
{
    if (cm_tilt != 0)                   // v3.3.6: its point turned about its base, the model turned with it
    {
        PostureModule(0x3, cm_wx(x, y) + cm_shake_x(), cm_wy(x, y), z);
        PostureModule(0x4, -cm_tilt * PostureModuleF(0), 0, 0);
        return;
    }
    PostureModule(0x3, x + cm_shake_x(), y, z);
}

// v2.4 (MHUR's executable, ACement 0x1441b17a0 / ARiseCement 0x1442a5d90: a sweep from the base along the growth, cut
// short where it is blocked): the free length from (x, y) along (dx, dy) up to len (the stage's solid lines: a ceiling
// or the wall across; passable platforms don't stop it)
float cm_free(float x, float y, float dx, float dy, float len)
{
    WorkModule(0, x + dx, 0x0f0003d0);
    WorkModule(0, y + dy, 0x0f0003d1);
    WorkModule(0, x + dx * len, 0x0f0003d2);
    WorkModule(0, y + dy * len, 0x0f0003d3);
    WorkModule(0, cm_lt_solid(), 0x0f0003d4);    // v3.4.2: solid only, as meant (was every line)
    if (WorkModuleF(0, 0x0f0003d4) < 0.5f)
    {
        return len;
    }
    if (WorkModuleF(0, 0x0f0003d5) + 1.0f < 4.0f)
    {
        return 4.0f;
    }
    return WorkModuleF(0, 0x0f0003d5) + 1.0f;
}

float cm_lin(float u)
{
    if (u >= 1.0f)
    {
        return 1.0f;
    }
    if (u <= 0)
    {
        return 0;
    }
    return u;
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
        cm_broken = 0;
        cm_t = 0;
        cm_phase = 0;
        cm_pt = 0;
        cm_live = 0;
        cm_len = 0;
        MotionModule(0x1, 0, 0, 0.0f);       // v2.8: level 1's variant only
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
int cm_rblk;            // v3.4.5: its contact is a block's face (CEM_SWEEP's): its request's 512
float cm_sx;            // v2.6.1: its last step (world): its hitbox stretches back along it
float cm_sy;
int cm_touch;           // v2.6.1: 1 on the frame it has reached the surface it met (its hitbox there, the block next)
int cb_life() { return 120; }           // v2.5: 寿命 2 s (DB Unique1_Shot / Unique3_Shot.json); alpha's pierces (the user,
                                        // bug 30) until a surface, the blast zone or this

// v2.5: MHUR's DB (Projectile/Bullet/Ch101/Unique1_Shot.json / Unique3_Shot.json): gravity 変化後重力 from 重力変化時刻
// (none before), its scale 0.1 -> 1 over スケール XYZ 開始から終了への到達時間 (its hit and its model)
int cb_gt()                             // 重力変化時刻 0.1 / 0.3 s
{
    if (cm_type == 1)
    {
        return 6;
    }
    return 18;
}

// v2.9 (the user: "make the projectiles slightly lob / have gravity"): MHUR's gravity x the speed multiplier squared
// (v2.6.1: ~0.0027 / 0.0022, from 0.1 / 0.3 s) made way for a visible lob: cem_ball_gravity() from the first step, no
// fall-speed cap, and the aim tilted up by cem_ball_lob_deg() (cm_start)
// v3.4.2 (the user: "make neutral special's cement projectile lob sooner"): alpha's (neutral special's) arc starts at
// once: aimed 15 degrees over the stick (was 6) under 0.12 a frame (was 0.03; both from its first step, as before), so
// it tops out ~9 frames out and comes down from there (v3.4.1: a near-flat line for its first ~30 frames). Its speed
// is kept (4.35 a frame): the aim reads as before at short range. Gamma's (down special's) is v3.4.1's
float cem_ball_gravity()
{
    if (cm_type == 1)
    {
        return 0.12f;
    }
    return 0.03f;
}

float cem_ball_lob_deg()
{
    if (cm_type == 1)
    {
        return 15.0f;
    }
    return 6.0f;
}

float cb_g() { return cem_ball_gravity(); }

// v3.4.2 (the user: "reduce its size some"): the ball (its model and its hitbox alike) x this
float cem_ball_size() { return 0.75f; }
float cem_ball_draw_r() { return 7.2f; }    // the ball model's radius at scale 1 (cementoss_build.py BALL_RADIUS)

float cb_scale()                        // 0.1 -> 1 over 0.1 / 0.05 s (推移タイプ Sub)
{
    float u;
    if (cm_type == 1)
    {
        u = (float)cm_t / 6.0f;
    }
    else
    {
        u = (float)cm_t / 3.0f;
    }
    return (0.1f + 0.9f * cm_ease(u)) * cem_ball_size();     // v3.4.2: x cem_ball_size()
}

float cb_draw_r() { return cem_ball_draw_r() * cb_scale(); }    // v3.4.2: its drawn radius now

int cb_out()                            // past a blast line (StageData 0 left, 1 right, 2 top, 3 bottom)
{
    return cm_x < StageData(0) || cm_x > StageData(0x1) || cm_y > StageData(0x2) || cm_y < StageData(0x3);
}
// v2.6.1 (the user: "they ... move far too fast"): MHUR's speeds x this (the user's change from MHUR: Smash's camera
// and distances are smaller); gravity x its square (cb_g), its start time kept in seconds. 0.25: alpha 4.35, gamma 7.07
// units a frame (a fast Smash projectile: a laser's range)
float cem_ball_speed_mult() { return 0.25f; }

float cb_speed()                        // v2.5: 基本速度 8000 / 13000 cm/s (DB) -> 17.4 / 28.27 a frame (x the multiplier)
{
    if (cm_type == 1)
    {
        return 17.4f * cem_ball_speed_mult();
    }
    return 28.27f * cem_ball_speed_mult();
}

float cb_damage()                       // MHUR / 7.5 at level 1 (v2.8): alpha 40, gamma 44
{
    if (cm_type == 1)
    {
        return 40.0f / 7.5f;
    }
    return 44.0f / 7.5f;
}


void cm_start()
{
    float a;
    float e;
    float w;
    float sx;
    a = (float)cm_surf * 0.0174533f;    // its parameter: the aim, screen degrees
    // v2.9: the lob: its elevation over the horizontal (e) raised cem_ball_lob_deg() (no further than straight up), the
    // raise faded out from 30 degrees below the horizontal to straight down (shots at his feet / straight down as before)
    sx = 1.0f;
    if (MathF(0x4, a) < 0)
    {
        sx = -1.0f;
    }
    e = MathF(0x1, MathF(0x5, a), MathF(0x4, a) * sx);
    w = (e + 1.5708f) / 1.0472f;        // 0 at -90, 1 at -30 degrees
    if (w > 1.0f)
    {
        w = 1.0f;
    }
    if (w < 0)
    {
        w = 0;
    }
    e = e + cem_ball_lob_deg() * 0.0174533f * w;
    if (e > 1.5708f)
    {
        e = 1.5708f;
    }
    cm_vx = sx * cb_speed() * MathF(0x4, e);
    cm_vy = cb_speed() * MathF(0x5, e);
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
}

// its hitbox while it flies: alpha's (個性1_LevelN: DamageType 1) no flinch, no knockback; gamma's (個性3_LevelN:
// DamageType 2, HitPower 0.2) a light flinch along its flight (361). v2.6.1 (the user: gamma "seems to expand on the
// ground before the projectile can hit an opponent from below"): a step (gamma 28.3, alpha 17.4) is longer than the
// ball is wide (25 / 16.7), so it stepped over part of its path; a second capsule (ID 1, the same Part: one hit record)
// now runs from where it is back to where it was, the whole path swept (its own frame: Y up, Z its facing)
void cb_hitbox()
{
    float bz;
    bz = -cm_abs(cm_sx);
    if (cm_type == 1)
    {
        cm_hitbox(cb_damage(), 0, 0, 0, cb_radius(), 0, 0, 0, 0, 1);
        cm_hitbox_id(1, cb_damage(), 0, 0, 0, cb_radius(), 0, 0, -cm_sy, bz, 1);
    }
    else
    {
        cm_hitbox(cb_damage(), 361, 30, 20, cb_radius(), -cb_half(), 0, cb_half(), 0, 0);
        cm_hitbox_id(1, cb_damage(), 361, 30, 20, cb_radius(), 0, 0, -cm_sy, bz, 0);
    }
}

float cb_radius()                       // v2.4: MHUR's hit capsules (BPB_CementShot / BPB_Cement3Shot h1): alpha r 64 cm,
{                                       // gamma r 96 cm (8.35 / 12.5)
    if (cm_type == 1)
    {
        return 8.35f * cb_scale();
    }
    return 12.5f * cb_scale();
}

float cb_half()                         // gamma's capsule: half-height 144 cm (its straight part +-48 cm = 6.3)
{
    if (cm_type == 1)
    {
        return 0;
    }
    return 6.3f * cb_scale();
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

// its flight (CEM_PLACE's way for its block: 1 + its angle from -180 degrees in 22.5-degree steps; 0 not moving)
int cb_way()
{
    int k;
    if (cm_vx == 0 && cm_vy == 0)
    {
        return 0;
    }
    k = (int)((MathF(0x1, cm_vy, cm_vx) + 3.14159265f) / 0.39269908f + 0.5f);
    return 1 + k % 16;
}

// v3.4.2 (the user: the cement "spawning ... away from its center"; "it should be easy for the player to aim and create
// cement where they'd like"): v2.4 - v3.4.1 met the stage with one ray from the ball's centre, so a ball coming down at a
// shallow angle was drawn into the floor for a while (its centre still above it) and its block was made where the
// centre got to: ~r / tan(angle) past where it visibly landed (23 units at 20 degrees with v3.4.1's ball). Now its step
// is cast from its centre and from the leading points of its drawn circle (ahead, below / above, and between: cb_cast);
// the first contact stops it there, drawn touching the surface, and its block is asked for at the foot of its centre on
// that surface (a floor: straight under the ball; a wall: level with it). Each ray: the stage's lines (passable ones
// only falling) and the live blocks (CEM_SWEEP 0x0F0003EF, v3.3.4: a block grown over it is met at the face it came in
// through; slabs' drop-through tops only falling; its own entry freed after: CEM_OP 0)
float cb_best;          // the nearest contact this step (a fraction of the step; 2 none)
float cb_cx;            // the ball's centre there
float cb_cy;

int cb_falling() { return cm_vy < 0; }

void cb_take(float f, float hx, float hy, float nx, float ny, int surf, float ox, float oy)
{
    float u;
    if (f >= cb_best || f < -0.05f)
    {
        return;
    }
    if (f < 0)
    {
        f = 0;
    }
    cb_best = f;
    cb_cx = cm_x + f * cm_vx;
    cb_cy = cm_y + f * cm_vy;
    // the foot of its centre on the surface's line: the point met moved along the line (T = (-ny, nx)) by -(o . T)
    u = ox * ny - oy * nx;
    if (u > cb_draw_r())
    {
        u = cb_draw_r();
    }
    if (u < -cb_draw_r())
    {
        u = -cb_draw_r();
    }
    cm_rx = hx - ny * u;
    cm_ry = hy + nx * u;
    cm_rsurf = surf % 8;
    cm_rblk = surf / 8;
}

void cb_cast(float ox, float oy)
{
    float x0;
    float y0;
    float hx;
    float hy;
    float nx;
    float ny;
    int r;
    x0 = cm_x + ox;
    y0 = cm_y + oy;
    WorkModule(0, x0, 0x0f0003d0);
    WorkModule(0, y0, 0x0f0003d1);
    WorkModule(0, x0 + cm_vx, 0x0f0003d2);
    WorkModule(0, y0 + cm_vy, 0x0f0003d3);
    if (cb_falling())                   // v2.4: platforms met falling only (v3.4.2: the modes the right way round)
    {
        WorkModule(0, cm_lt_all(), 0x0f0003d4);
    }
    else
    {
        WorkModule(0, cm_lt_solid(), 0x0f0003d4);
    }
    if (WorkModuleF(0, 0x0f0003d4) > 0.5f)
    {
        hx = WorkModuleF(0, 0x0f0003d6);
        hy = WorkModuleF(0, 0x0f0003d7);
        nx = WorkModuleF(0, 0x0f0003d9);
        cb_take(((hx - x0) * cm_vx + (hy - y0) * cm_vy) / (cm_vx * cm_vx + cm_vy * cm_vy), hx, hy, nx,
                WorkModuleF(0, 0x0f0003da), cb_surface((int)(WorkModuleF(0, 0x0f0003d8) + 0.5f), nx), ox, oy);
    }
    cm_box_write(x0, y0, x0 + cm_vx, y0 + cm_vy);
    if (cb_falling())
    {
        WorkModule(0, 3.0f, 0x0f0003ef);    // CEM_SWEEP's own modes: 3 slabs' tops too (falling), 1 not
    }
    else
    {
        WorkModule(0, 1.0f, 0x0f0003ef);
    }
    r = (int)(WorkModuleF(0, 0x0f0003ef) + 0.5f);
    if (r >= 11)
    {
        nx = WorkModuleF(0, 0x0f0003dd);
        ny = 0;                         // its normal's Y from the kind (a tilted block's within its tilt)
        if (r == 11)
        {
            ny = 1.0f - 0.5f * nx * nx;
        }
        if (r == 13)
        {
            ny = 0.5f * nx * nx - 1.0f;
        }
        // v3.4.5: a block's face (8 over its surface: cm_rblk). Its collision lines are on its box, so the line test
        // above met the same face at the same point (a grown block): the face is the block's within 0.02 of a step
        if (WorkModuleF(0, 0x0f0003de) < cb_best + 0.02f && WorkModuleF(0, 0x0f0003de) >= cb_best)
        {
            cb_best = WorkModuleF(0, 0x0f0003de) + 0.0001f;
        }
        cb_take(WorkModuleF(0, 0x0f0003de), WorkModuleF(0, 0x0f0003db), WorkModuleF(0, 0x0f0003dc), nx, ny,
                cb_surface(r - 10, nx) + 8, ox, oy);
    }
    WorkModule(0, 0, 0x0f0003df);
}

int cb_meet()
{
    float r;
    float sx;
    float sy;
    r = cb_draw_r();
    sx = 1.0f;
    if (cm_vx < 0)
    {
        sx = -1.0f;
    }
    sy = 1.0f;
    if (cm_vy < 0)
    {
        sy = -1.0f;
    }
    cb_best = 2.0f;
    cb_cast(0, 0);
    cb_cast(0, sy * r);
    if (cm_vx != 0)
    {
        cb_cast(sx * r, 0);
        cb_cast(sx * r * 0.7071f, sy * r * 0.7071f);
    }
    return cb_best <= 1.0f;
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
    cm_share(4, (float)(cm_type + 2 + 256 * (cm_rsurf + 16 * cb_way() + 512 * cm_rblk)));     // v3.3.4: its flight
                                        // over the surface (v3.4.5: + 512 when it met a block's face)
    return 1;
}

// hit a fighter: alpha's pillar from the floor under it (60 down), gamma's slab where it is (no surface; v2.6.1: on the
// surface it had reached, if it hit as it got there)
void cb_hit_fighter()
{
    if (cm_touch)                       // v3.4.2: on the surface it had reached: its foot there (cb_meet's), not the
    {                                   // ball's centre (now drawn touching it)
        return;
    }
    cm_rx = cm_x;
    cm_ry = cm_y;
    cm_rsurf = 0;
    cm_rblk = 0;
    if (cm_type != 1)
    {
        return;
    }
    WorkModule(0, cm_x, 0x0f0003d0);
    WorkModule(0, cm_y, 0x0f0003d1);
    WorkModule(0, cm_x, 0x0f0003d2);
    WorkModule(0, cm_y - 60.0f, 0x0f0003d3);
    WorkModule(0, cm_lt_all(), 0x0f0003d4);         // v3.4.2: platforms counted, as meant (was solid only)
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
    if (StatusModule(0) == 3 && cm_type != 1)   // its hitbox met a fighter / a shield (alpha's pierces: v2.4, bug 30;
                                                // each fighter once: its hit record)
    {
        cb_hit_fighter();
        cm_phase = 1;
        cm_pt = 0;
        cm_hit_off();
        VisibilityModule(0x2710, 0);
        return;
    }
    if (cm_t <= 1)                      // v2.6.1: its first frame where it was made (his palm): drawn and hitting there,
    {                                   // no step before (it was a whole step out on its first drawn frame)
        cm_sx = 0;
        cm_sy = 0;
        cm_place(cm_x, cm_y, 0);
        ModelModule(0, 0x7d1, cb_scale(), cb_scale(), cb_scale());
        cb_hitbox();
        return;
    }
    if (cm_touch)                       // v2.6.1: it reached the surface last frame and hit no one on the way: its block
    {
        cm_phase = 1;
        cm_pt = 0;
        cm_hit_off();
        VisibilityModule(0x2710, 0);
        return;
    }
    if (cm_t >= cb_life() || cb_out())
    {
        cm_remove();
        return;
    }
    if (cb_meet())                      // v2.6.1: was the block at once, from a frame before it got there (the line
    {                                   // test looks a step ahead): now it goes there, its hitbox swept along that
        cm_sx = cb_cx - cm_x;           // last part, and the block the frame after unless it hit someone (gamma:
        cm_sy = cb_cy - cm_y;           // the slab is then made where it hit, on that surface); v3.4.2: the ball
        cm_x = cb_cx;                   // drawn touching the surface, its block asked for at its foot (cm_rx / ry)
        cm_y = cb_cy;
        cm_place(cm_x, cm_y, 0);
        cm_touch = 1;
        cb_hitbox();
        return;
    }
    cm_sx = cm_vx;
    cm_sy = cm_vy;
    cm_x = cm_x + cm_vx;
    cm_y = cm_y + cm_vy;
    cm_vy = cm_vy - cb_g();             // v2.9: from the first step
    cm_place(cm_x, cm_y, 0);
    ModelModule(0, 0x7d1, cb_scale(), cb_scale(), cb_scale());
    cb_hitbox();
}
'''

PILLAR = r'''
// ---- the pillar (alpha, v2.3: MHUR's BPB_Cement, SM_ef_Ch101_wall_01 at his scale: 24.8 wide, 24.5 deep, 64.9 tall): rises from the surface the ball met (a floor up, a ceiling down, a wall sideways), its
// collision a solid box of the same length every frame; growth never stops for a fighter (the cave pushes him out /
// carries him on top); its hitbox (個性1(柱)_LevelN: 60 - 80 / 7.5, a launch the way it grows) only while it grows;
// standing: its health (breakable); it stands cm_life() frames, then crumbles; at most 7 (the oldest crumbles).
// v2.5: MHUR's DB (Projectile/Bullet/Ch101/Unique1.json; L4 = levels 4 - 8, L9 = 9) and Unique1_Shot.json's
// LevelScale; health in Smash %: MHUR's / 7.5 (as its damage)
int cp_rise() { return 60; }            // スケール Z 開始から終了への到達時間 1 s (L1; 推移タイプ Sub)
int cp_hit_end() { return 30; }         // h1 終了時間 0.5 s (L1): its hitbox from its start
int cp_cap() { return 3; }              // Any 最大設置数 3
// sizes: MHUR's at 62.5 % (the user, bug 34: a little more than v2.4's half)
float cp_height() { return 46.97f; }    // 576 cm (MHUR's executable, ACement 0x1441b17a0) x LevelScale 1, at 62.5 %
float cp_width() { return 30.99f; }     // SM_ef_Ch101_wall_01's 190 cm x スケール XY 2 (L1), at 62.5 %
float cp_xy() { return 1.0f; }          // (the lying variant at L1's size)
float cp_top_safe() { return 50.0f; }   // its top stays this far under the top blast line (a rider is not KO'd riding)
float cp_hp() { return cm_hp_scale() * 300.0f / 7.5f; } // Any 体力 300 (L1) -> / 7.5
float cp_crack() { return cp_hp() * cm_crack_frac(); }  // v3.3.1 (MHUR: Any ひび割れ体力 100 of 300)

float cp_damage() { return 60.0f / 7.5f; }  // MHUR ParamDB DamageParamTable 個性1(柱)_Level1: 60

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

int cp_angle()                          // the launch: the way it grows (MHUR DirectionType 4 / its growth)
{
    if (cp_dir() == 4)
    {
        return 270;
    }
    if (cp_dir() == 3)
    {
        return 90;
    }
    if (cp_zs() > 0)
    {
        return 0;                       // sideways: along its made facing ...
    }
    return 180;                         // ... or against it (out of the wall either way)
}

// its growth's way out of its surface (upright): 3 up, 4 down, 1 / 2 sideways
float cp_cx()
{
    if (cp_dir() == 1)
    {
        return 1.0f;
    }
    if (cp_dir() == 2)
    {
        return -1.0f;
    }
    return 0;
}

float cp_cy()
{
    if (cp_dir() == 3)
    {
        return 1.0f;
    }
    if (cp_dir() == 4)
    {
        return -1.0f;
    }
    return 0;
}

int cp_way()                            // v3.3.5: its surface's way from it (cm_pl_read)
{
    if (cp_dir() == 3)
    {
        return 1;
    }
    if (cp_dir() == 4)
    {
        return 4;
    }
    if (cp_dir() == 1)
    {
        return 2;
    }
    return 3;
}

// its full length from its base (cm_x, cm_y): cut short by what is in its way (MHUR's sweep), under the top blast line
// (v3.3.6: along its turned way)
void cp_length()
{
    float top;
    cm_full = cp_height() * cm_size();
    cm_full = cm_free(cm_x, cm_y, cm_dx(cp_cx(), cp_cy()), cm_dy(cp_cx(), cp_cy()), cm_full);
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
    if (cm_cap > 0 && cm_full > cm_cap)
    {
        cm_full = cm_cap;               // v3.4.4: grown from where its ball met the floor, up to a block over it
    }
}

void cp_full_box()                      // its full size (cm_b*) from its base and length
{
    float w;
    int d;
    w = cp_width() * cm_size() * 0.5f;
    d = cp_dir();
    cm_bx0 = cm_x - w;
    cm_bx1 = cm_x + w;
    cm_by0 = cm_y - w;
    cm_by1 = cm_y + w;
    if (d == 3)
    {
        cm_by0 = cm_y;
        cm_by1 = cm_y + cm_full;
    }
    else if (d == 4)
    {
        cm_by0 = cm_y - cm_full;
        cm_by1 = cm_y;
    }
    else if (d == 1)
    {
        cm_bx0 = cm_x;
        cm_bx1 = cm_x + cm_full;
    }
    else
    {
        cm_bx0 = cm_x - cm_full;
        cm_bx1 = cm_x;
    }
}

// v3.3.6 (the v3.3.4 quirk: a sideways pillar out of a block's side low down sat partly in the floor, and broke when its
// growth ended: its support probes started inside the floor and its base side, against a block, didn't count): an
// upright sideways pillar is lifted out of the floor under it (line tests down through its lower half near its base,
// mid-length and near its tip: its bottom 0.05 over the highest floor met), and the face on its surface counts as
// support (cm_base: cm_supported)
void cp_lift()
{
    float w;
    float lift;
    float x;
    int k;
    w = cp_width() * cm_size() * 0.5f;
    lift = 0;
    k = 0;
    while (k < 3)
    {
        x = cm_x + cp_cx() * cp_height() * cm_size() * (0.05f + 0.45f * (float)k);
        if (cm_probe(x, cm_y, x, cm_y - w - 0.5f, 1) && cm_hy + 0.05f - (cm_y - w) > lift)
        {
            lift = cm_hy + 0.05f - (cm_y - w);
        }
        k += 1;
    }
    cm_y += lift;
}

void cm_start()
{
    int d;
    cm_hp = cp_hp();
    cm_crack_hp = cp_crack();
    cm_base = cp_way();                 // v3.3.6: the face on its surface holds it
    cm_tilt_set(cm_tilt_of(cp_cx(), cp_cy()));  // v3.3.6: along its surface's normal
    if (cm_tilt == 0 && (cp_dir() == 1 || cp_dir() == 2))
    {
        cp_lift();
    }
    cp_length();
    // v3.3.4 (cem14): out of every other block's full size (its ball's way), else not made; moved: its base on the face
    // it was moved to, its length swept again from there
    cp_full_box();
    if (cm_place_full(cp_dir(), 0) == 0)
    {
        cm_broken = 1;                  // refused: gone at once (no collision, nothing drawn)
        cm_phase = 2;
        cm_crumble_from = 0;
        cm_len = 0;
        VisibilityModule(0x2710, 0);
        return;
    }
    d = cp_dir();
    if (d == 3 || d == 4)
    {
        cm_x = (cm_bx0 + cm_bx1) * 0.5f;
        cm_y = cm_by0;
        if (d == 4)
        {
            cm_y = cm_by1;
        }
    }
    else
    {
        cm_y = (cm_by0 + cm_by1) * 0.5f;
        cm_x = cm_bx0;
        if (d == 2)
        {
            cm_x = cm_bx1;
        }
    }
    cp_length();
    cp_full_box();
    cm_final(0);
    cp_face();
    cm_len = 0.3f;
    cp_apply();
}

// v2.4 (the user's bug 27: on a wall / ceiling it grew into it): no 0x2717 turns (they did nothing in game) and no
// facing change (an article's model keeps the facing it was made with: port_check W9, Sephiroth test 127). Up: the
// standing variant; a ceiling: the standing variant drawn downward (its Tip below its base); a wall: the lying variant
// (motion 3, Tip3N along its +Z, which is the facing it was made with: cp_zs() the sign that points out of the wall)
float cm_lr0;
void cp_face()
{
    int d;
    d = cp_dir();
    cm_lr0 = PostureModuleF(0);
    if (cm_lr0 == 0)
    {
        cm_lr0 = 1.0f;
    }
    if (d == 1 || d == 2)
    {
        MotionModule(0x1, 0x3, 0, 0.0f);
    }
}

float cp_zs()                           // model +Z (its made facing) toward the growth: +1 / -1
{
    if (cp_dir() == 2)
    {
        return -cm_lr0;
    }
    return cm_lr0;
}

// v2.4 (the user's bug 31: its near side didn't draw): each way has its own variant, never a Tip moved the other way
// (that mirrors the mesh, which then draws inside out): up the standing variant (tier v), down from a ceiling its turned
// copy (v + 4, cementoss_build.py turn 'x'), out of a wall the lying one along +Z (3) or its turned copy along -Z (7).
// Motion v shows v and v + 4; the one not used is scaled to nothing (ModelModule 0), its Tip / Base left at the origin
void cp_show(int v, float s)
{
    ModelModule(0, 0x7d1 + 2 * v, s, s, s);
    ModelModule(0, 0x7d2 + 2 * v, s, s, s);
}

int cp_var()                            // the variant drawn
{
    int d;
    d = cp_dir();
    if (d == 1 || d == 2)
    {
        if (cp_zs() > 0)
        {
            return 3;
        }
        return 7;
    }
    if (d == 4)
    {
        return 4;
    }
    return 0;
}

int cp_other()                          // its motion's other variant
{
    int v;
    v = cp_var();
    if (v >= 4)
    {
        return v - 4;
    }
    return v + 4;
}

// its model at cm_len along its growth; v2.5: cracked (+ 8) at its crack health; a lying one at its tier's size
void cp_model()
{
    int v;
    float s;
    v = cp_var();
    s = 1.0f;
    if (v == 3 || v == 7)
    {
        s = cp_xy();
    }
    cp_show(cp_other(), 0);
    cp_show(cp_other() + 8, 0);
    if (cm_cracked())
    {
        cp_show(v, 0);
        v = v + 8;
    }
    else
    {
        cp_show(v + 8, 0);
    }
    cp_show(v, s);
    if (v % 8 == 3 || v % 8 == 7)
    {
        ModelModule(0x7, 0x7d1 + 2 * v, 0, 0, cm_len * cp_zs());
    }
    else if (v % 8 >= 4)
    {
        ModelModule(0x7, 0x7d1 + 2 * v, 0, -cm_len, 0);
    }
    else
    {
        ModelModule(0x7, 0x7d1 + 2 * v, 0, cm_len, 0);
    }
    ModelModule(0x7, 0x7d2 + 2 * v, 0, 0, 0);
}

// its hitbox capsule's end in its own frame (Y up, Z its facing)
float cp_hy()
{
    if (cp_dir() == 3)
    {
        return cm_len;
    }
    if (cp_dir() == 4)
    {
        return -cm_len;
    }
    return 0;
}

float cp_hz()
{
    if (cp_dir() == 1 || cp_dir() == 2)
    {
        return cm_len * cp_zs();
    }
    return 0;
}

// its box and model at cm_len (its origin at its base, on the surface)
int cp_apply()
{
    float w;
    int d;
    int st;
    w = cp_width() * cm_size() * 0.5f;
    d = cp_dir();
    if (d == 3)
    {
        st = cm_box(cm_x - w, cm_y, cm_x + w, cm_y + cm_len, 1);
    }
    else if (d == 4)
    {
        st = cm_box(cm_x - w, cm_y - cm_len, cm_x + w, cm_y, 1);
    }
    else if (d == 1)
    {
        st = cm_box(cm_x, cm_y - w, cm_x + cm_len, cm_y + w, 1);
    }
    else
    {
        st = cm_box(cm_x - cm_len, cm_y - w, cm_x, cm_y + w, 1);
    }
    cm_place(cm_x, cm_y, 0);
    cp_model();
    return st;
}

void cm_run()
{
    cm_pl_read(cp_way());               // v3.3.5: carried by its surface
    if (cm_phase == 0)
    {
        cm_len = cm_full * cm_ease((float)cm_pt / (float)cp_rise());
        if (cm_len < 0.3f)
        {
            cm_len = 0.3f;
        }
        cp_apply();
        cm_hits();                      // v3.3.4: hit while it grows too
        if (cm_damaged())
        {
            cm_hit_off();
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
            return;
        }
        if (cm_pt < cp_hit_end())       // v2.5: its hit lasts MHUR's h1 終了時間 (the rise goes on after it)
        {
            cm_hitbox(cp_damage(), cp_angle(), cm_kbg(1.5f), 40, cp_width() * cm_size() * 0.5f, 0, 0, cp_hy(), cp_hz(),
                      0);
        }
        else if (cm_pt == cp_hit_end())
        {
            cm_hit_off();
        }
        if (cm_pt >= cp_rise())
        {
            cm_phase = 1;
            cm_pt = 0;
            cm_hit_off();
        }
        return;
    }
    if (cm_phase == 1)
    {
        cp_apply();                     // every frame (the collision's heartbeat)
        cm_hits();
        if (cm_pt >= cm_life() || cm_too_old(3, cp_cap(), 64) || cm_damaged() || cm_support_check())
        {
            cm_hit_off();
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
// v2.5: MHUR's DB (Projectile/Bullet/Ch101/Unique3.json Any; L4 = levels 4 - 8, L9 = 9): a warning (the slab spreads,
// nothing solid, no hit: 警告メッシュ補間時間 0.25 s), a wait (補間終了後待ち時間 0.5 / 0.45 / 0.4 s), then the push-up
// (突き上げ補間時間 0.1 s: it rises 0.7 of its thickness into place, solid from its start, its hitbox only then); without a
// surface (made on an opponent) it goes 1 s later (設置先が存在しない時に消えるまでのディレイ 1.0)
int cs_spread() { return 15; }          // 警告メッシュ補間時間 0.25 s
int cs_wait() { return 30; }            // 補間終了後待ち時間 0.5 s (L1)
int cs_push() { return 6; }             // 突き上げ補間時間 0.1 s
int cs_cap() { return 3; }              // 最大設置数 3
int cs_alone() { return 60; }           // 設置先が存在しない時に消えるまでのディレイ 1.0 s
float cs_length() { return 65.3f; }     // the user's L1 size (SM_ef_Ch101_wall_02's 500 cm at his scale)
float cs_thick() { return 6.5f; }       // its 50 cm (L1)
float cs_hp() { return cm_hp_scale() * 200.0f / 7.5f; } // 体力 200 (L1) -> / 7.5
float cs_crack() { return cs_hp() * cm_crack_frac(); }  // v3.3.1 (MHUR: ひび割れ体力 100 of 200)
float cs_rise;          // the push-up's offset below its place (its thickness -> 0)
int cs_solid;           // its collision on (from the push-up)

float cs_damage() { return 73.0f / 7.5f; }  // MHUR 個性3(柱)_Level1: 73 / 7.5

// v3.3.3 (the user: "When the slab forms, it will sometimes disappear immediately if its center wasn't on solid
// ground"): the only vanish it has besides its life, its cap and its health is MHUR's "no surface" delay (cs_alone:
// 1 s once it stands), taken by a slab made with no surface (cm_surf 0): its ball hit a fighter or a shield on the way
// (cemball cb_hit_fighter: the slab is made where the ball was, its centre in the air whenever the opponent stood near
// a ledge or the ball came in low). Now a slab with no surface stays when any part of it rests on a surface: at the
// end of its wait (before its own collision exists, so the probes only meet the stage and other blocks), probes down
// through it at its contact point and cs_rest_n() points along its length, from just over its top to cs_rest_gap()
// under its bottom (platforms counted), and out of both its ends at mid-thickness; any hit keeps it (cs_rest)
int cs_rest;            // 1: it rests on something (kept as a slab on a surface)
int cs_rest_n() { return 7; }
float cs_rest_gap() { return 3.0f; }

int cs_rests(float a, float b)
{
    int k;
    float x;
    float t;
    float y;
    t = cs_top();
    if (cm_probe(cm_x, t + 0.5f, cm_x, t - cs_thick() - cs_rest_gap(), 1))
    {
        return 1;                       // its contact point
    }
    k = 0;
    while (k < cs_rest_n())
    {
        x = a + (b - a) * (float)k / (float)(cs_rest_n() - 1);
        if (cm_probe(x, t + 0.5f, x, t - cs_thick() - cs_rest_gap(), 1))
        {
            return 1;
        }
        k += 1;
    }
    y = t - cs_thick() * 0.5f;
    if (cm_probe((a + b) * 0.5f, y, a - 1.0f, y, 1) || cm_probe((a + b) * 0.5f, y, b + 1.0f, y, 1))
    {
        return 1;                       // an end against a wall / a block
    }
    return 0;
}

// its extent along the stage now (cs_apply's)
float cs_a()
{
    if (cs_side() > 0)
    {
        return cm_x;
    }
    if (cs_side() < 0)
    {
        return cm_x - cm_len;
    }
    return cm_x - cm_len * 0.5f;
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

// v3.3.4 (cem14): its full size (cm_b*), the side on its surface (CEM_PLACE's base: 3 its bottom on a floor, 4 its top
// under a ceiling, 1 / 2 its left / right end on a wall, 5 none: in the air), and its place back from a moved box
void cs_full_box()
{
    float s;
    s = cs_side();
    cm_bx0 = cm_x - cm_full * 0.5f;
    if (s > 0)
    {
        cm_bx0 = cm_x;
    }
    else if (s < 0)
    {
        cm_bx0 = cm_x - cm_full;
    }
    cm_bx1 = cm_bx0 + cm_full;
    cm_by1 = cs_top();
    cm_by0 = cm_by1 - cs_thick();
}

int cs_base()
{
    if (cm_surf == 1)
    {
        return 3;
    }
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
    return 5;
}

void cs_from_box()
{
    float s;
    s = cs_side();
    cm_x = (cm_bx0 + cm_bx1) * 0.5f;
    if (s > 0)
    {
        cm_x = cm_bx0;
    }
    else if (s < 0)
    {
        cm_x = cm_bx1;
    }
    cm_y = cm_by1 - cs_thick() * 0.5f;
    if (cm_surf == 1)
    {
        cm_y = cm_by1 - cs_thick();
    }
    else if (cm_surf == 4)
    {
        cm_y = cm_by1 + 0.5f;
    }
}


// ---- v3.1 (the user): the cement stairs, his up special's (cementoss.c "v3.1"): code 6, its base (VAR_25 / 26) under
// his feet, VAR_27 1 rising to the right / 2 to the left (its facing). Motion 1 (the slab's L2 slot, unused since the
// level cut) shows its steps (cementoss_build.py STAIRS: st_steps() blocks of MHUR's slab mesh along a 40-degree line,
// each on its own bone, Step<k>N = joint 0x7D0 + 13 + k), the slab's variants hidden. Its collision: the executable's
// ramp (CEM_OP 4, cem9), one floor line from the base along the stairs, as long as they are built; its belt (CEM_BELT)
// carries everyone standing on it. Each frame it reads his VAR_27: 100 + 1 (building) + 2 x direction (1 up, 2 down);
// 100 = stopped (his move over or let go). Building: cs_belt() a frame along the line (his walk speed), up to st_max()
// and never into a wall / ceiling (the free length along it). Once stopped: no belt, it stands st_stay() frames, then
// crumbles (its steps gone top down, its collision off at once). Breakable (its detector, his and others' attacks) as
// the slab; no support rule (it stands in the air where he built it).
int st_steps() { return 24; }
float st_ds() { return 5.5f; }          // a step along the line: 24 x 5.5 = 132 = 120 frames of building at 1.1
float st_max() { return 132.0f; }
float cs_belt() { return 1.1f; }        // = cementoss.c cem_stairs_push(): his walk speed a frame, along the stairs
int st_stay() { return 330; }           // v3.3.3: 5.5 s (the user: "adjust the stair despawn time to 5.5s"; was 3 s)
float st_cos() { return 0.76604444f; }  // 40 degrees
float st_sin() { return 0.64278761f; }
int st_state;           // 1 building + 2 x direction (his VAR_27 - 100, the last one read; v3.3: + 16 turned round)
int st_shown;           // steps shown now (v3.3: unused, they are set every frame)
float st_lr;            // its model's facing (the way it rises)
// v3.3 (the user's playtest): (1) "the stairs spawn all at once": its steps' scales were set only when the count
// changed, and the motion puts every bone's own scale back each frame: now set every frame; (2) "turned on startup":
// his VAR_27 + 16 turns it round (once, while it is still being started); (3) "can't be angled down": spawned with
// VAR_27 + 4 (held down at the start) it DESCENDS from his feet: its model (rising, as ever) faces back toward him with
// its foot st_full below / ahead of his feet, its steps shown from the top (his feet) down as they are built, its floor
// line from the built part's lower end up to his feet
int st_down;            // 1 descending
int st_on_stairs;       // v3.3.1: 1 made on his stairs (down in the ride: new descending stairs from his feet)
int st_turned;          // 1 once turned round
float st_top_x;         // descending: the top (his feet when it was made)
float st_top_y;
float st_full;          // descending: its whole length (to the floor / st_max), the model's foot that far down
int st_newer;           // v3.4.4: frames his VAR_27 has carried a newer generation (his new stairs asked for)

// v3.4.4 (the user: "This is what happens when holding up + forward", "The stairs also don't move with Cementoss unless
// odd inputs are used"): built at his walk speed from where he was put on them (1.5 along), the stairs' head stayed
// just ahead of his feet the whole ride: he walked at their edge, and a stick forward (the native ground step: a
// ground status steered off a line's end walks off it) took him off it. While building, the head is now kept at least
// st_lead() ahead of his feet (along the line, his x read from his slot), the rest of the building as before
float st_lead() { return 8.0f; }
float st_catch_up() { return 3.3f; }     // the most a frame builds to reach the lead (3 x his walk's 1.1)
int st_newer_wait() { return 9; }        // his new stairs' code taken, or withdrawn (cementoss.c cem_u_new_wait 6)

float st_his_along()                    // his feet along the built part, from its start (descending: its top)
{
    float hx;
    hx = cm_slot_pos(cm_slot, 0);
    if (st_down)
    {
        return (st_top_x - hx) / (st_lr * st_cos());
    }
    return (hx - cm_x) * st_lr / st_cos();
}

int st_steps_for(float len)             // a step shows once 30 % of it is built
{
    int n;
    n = (int)(len / st_ds() + 0.7f);
    if (n > st_steps())
    {
        return st_steps();
    }
    return n;
}

void st_steps_show(int n)               // steps 0 .. n - 1 shown (descending: the top n), the rest scaled to nothing
{
    int k;
    int lo;
    int hi;
    lo = 0;
    hi = n;
    if (st_down)
    {
        hi = st_steps_for(st_full);
        lo = hi - n;
    }
    k = 0;
    while (k < st_steps())
    {
        if (k >= lo && k < hi)
        {
            ModelModule(0, 0x7d0 + 13 + k, 1.0f, 1.0f, 1.0f);
        }
        else
        {
            ModelModule(0, 0x7d0 + 13 + k, 0, 0, 0);
        }
        k += 1;
    }
    st_shown = n;
}


void st_face()                          // its model turned the way it rises; descending: its full length found
{
    if (st_lr < 0)
    {
        cm_turn(2);
    }
    else
    {
        cm_turn(1);
    }
    if (st_down)
    {
        // v3.3.1: made on his stairs (down in the ride: + 8) the probe starts under his feet (above them it would
        // meet the stairs he stands on, rising ahead)
        st_full = cm_free(st_top_x, st_top_y + 0.5f - 1.0f * (float)st_on_stairs, -st_lr * st_cos(), -st_sin(), st_max());
        if (WorkModuleF(0, 0x0f0003d4) > 0.5f)
        {
            // v3.4.4: a floor met: its foot ON that floor (the probe's start 1 along and 0.5 over / under his feet taken
            // off). cm_free's least 4 (a pillar's) put a flight that met a floor close under him 4 long into it: he
            // walked down into the floor, to its end there, and stood (v3.4.3: walking in place)
            st_full = WorkModuleF(0, 0x0f0003d5) + 1.0f - (0.5f - (float)st_on_stairs) / st_sin();
            if (st_full < 0.5f)
            {
                st_full = 0.5f;
            }
        }
        cm_full = st_full;
    }
}

float st_lo_x()                         // the built part's lower end
{
    if (st_down)
    {
        return st_top_x - st_lr * cm_len * st_cos();
    }
    return cm_x;
}

float st_lo_y()
{
    if (st_down)
    {
        return st_top_y - cm_len * st_sin();
    }
    return cm_y;
}

float st_hi_x()                         // and its upper end
{
    if (st_down)
    {
        return st_top_x;
    }
    return cm_x + st_lr * cm_len * st_cos();
}

float st_hi_y()
{
    if (st_down)
    {
        return st_top_y;
    }
    return cm_y + cm_len * st_sin();
}

void st_place()                         // the model: at its foot (descending: st_full below his feet)
{
    if (st_down)
    {
        cm_place(st_top_x - st_lr * st_full * st_cos(), st_top_y - st_full * st_sin(), 0);
        return;
    }
    cm_place(cm_x, cm_y, 0);
}

void st_start()
{
    st_lr = 1.0f;
    if (cm_surf % 4 == 2)
    {
        st_lr = -1.0f;
    }
    st_down = (cm_surf / 4) % 2;
    st_on_stairs = (cm_surf / 8) % 2;
    st_turned = 0;
    st_newer = 0;
    if (cm_seq % 8 != 0)
    {
        st_turned = 1;                  // v3.3.1: stairs made in the ride never take his start's turn
    }
    st_top_x = cm_x;
    st_top_y = cm_y;
    cm_full = st_max();
    if (st_down)
    {
        st_lr = -st_lr;                 // descending his way: the model rises back toward him
    }
    st_face();
    MotionModule(0x1, 0x1, 0, 0.0f);    // the stairs' motion: its steps shown, the slab's variants hidden
    cm_hp = cs_hp();
    cm_crack_hp = 0;
    cm_len = 0;
    st_state = 1;
    st_shown = -1;
    st_steps_show(0);
    st_place();
}

// the ramp line from the built part's lower end up to its upper end, its belt by the state (+ up, - down)
void st_ramp(float belt)
{
    if (cm_broken || cm_len < 0.5f)
    {
        cm_box_off();
        return;
    }
    WorkModule(0, st_lo_x(), 0x0f0003db);
    WorkModule(0, st_lo_y(), 0x0f0003dc);
    WorkModule(0, st_hi_x(), 0x0f0003dd);
    WorkModule(0, st_hi_y(), 0x0f0003de);
    WorkModule(0, belt, 0x0f0003e6);
    WorkModule(0, 4.0f, 0x0f0003df);
    if ((int)(WorkModuleF(0, 0x0f0003df) + 0.5f) == 1)
    {
        cm_live = 1;
    }
}

float st_belt()
{
    if ((st_state % 16) / 2 == 1)
    {
        return cs_belt();
    }
    if ((st_state % 16) / 2 == 2)
    {
        return -cs_belt();
    }
    return 0;
}

void st_run()
{
    int v;
    float f;
    float nl;
    v = (int)(cm_shared(3) + 0.5f);
    if (v >= 100 && cm_phase == 0)
    {
        st_state = v - 100;             // under 100: another article's parameter (a spawn of his): kept as it was
        if ((st_state / 32) % 8 != cm_seq % 8)
        {
            // v3.3.1: newer stairs of his (a turn in the ride): these stop. v3.4.4 (the user: "Holding special+up then
            // down immediately causes the downward stairs to spawn right below the current stairs which forces
            // Cementoss to fall in place until the stairs disappears"; "Holding up then pressing backwards seems to
            // move the stairs down"): their part ahead of his feet (the lead) taken back at once, so the new stairs
            // start at their head, under his feet; held (no belt, no building) while his new stairs are made, and
            // stopped for good only once his VAR_27 has carried the newer generation st_newer_wait() frames (v3.3.1:
            // at once, so new stairs that were never made (the article cap; his code withdrawn, the generation put
            // back) left him on stopped stairs, walking in place until they crumbled)
            st_state = 0;
            st_newer += 1;
            f = st_his_along() + 0.5f;
            if (f < cm_len)
            {
                cm_len = f;
                if (cm_len < 0)
                {
                    cm_len = 0;
                }
            }
            if (st_newer < st_newer_wait())
            {
                st_state = 32 * (cm_seq % 8) + 6;   // held: his, still (direction 3: no belt), not "stopped"
            }
        }
        else
        {
            st_newer = 0;
        }
    }
    if (cm_slot_status(cm_slot) != 0x154 && cm_t > 2)
    {
        st_state = 0;                   // his up special over (by any route: hit, KO, a ledge): stopped
    }
    // v3.3.1 (the user: "up special while holding the opposite direction doesn't make the stairs appear in that
    // direction"): v3.3 turned only while under 12 built (his start lets him turn for 24 frames: 26 built), and kept its
    // base where it was: in the air 4 behind his first facing, so 4 AHEAD of him once turned, nothing under him. Now
    // any time in his start, and its base mirrored about his x (on the ground it is at his feet: unchanged)
    if (cm_phase == 0 && st_state / 16 % 2 == 1 && st_turned == 0)
    {
        st_turned = 1;                  // v3.3: turned round in his start: the other way
        cm_x = 2.0f * cm_slot_pos(cm_slot, 0) - cm_x;
        st_top_x = cm_x;
        st_lr = -st_lr;
        cm_len = 0;
        cm_full = st_max();
        st_face();
    }
    if (cm_phase == 0)
    {
        if (st_state % 2 && cm_len < cm_full)
        {
            nl = cm_len + cs_belt() * (1.0f + (float)st_on_stairs);  // v3.3.1: made on his stairs (no start to build
                                                             // in): twice as fast, ahead of him as he rides them down
            if (nl < st_his_along() + st_lead() && cm_slot_status(cm_slot) == 0x154)
            {
                nl = st_his_along() + st_lead();        // v3.4.4: the head st_lead() ahead of his feet, reached at
                if (nl > cm_len + st_catch_up())        // st_catch_up() a frame at most (built, not popped out)
                {
                    nl = cm_len + st_catch_up();
                }
            }
            f = cm_full;
            if (st_down == 0)
            {
                f = cm_free(cm_x, cm_y + 0.5f, st_lr * st_cos(), st_sin(), nl);   // (v3.4.4: as far as it builds)
            }
            cm_len = nl;
            if (cm_len > f)
            {
                cm_len = f;
                cm_full = f;            // a wall / ceiling in the way: it stops there
            }
            if (cm_len > cm_full)
            {
                cm_len = cm_full;
            }
        }
        st_steps_show(st_steps_for(cm_len));
        st_ramp(st_belt());
        st_place();
        if (st_state % 16 == 0 && cm_t > 1)
        {
            cm_phase = 1;               // stopped: it stands
            cm_pt = 0;
        }
    }
    else if (cm_phase == 1)
    {
        st_steps_show(st_steps_for(cm_len));
        st_ramp(0);
        st_place();
        if (cm_pt >= st_stay())
        {
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
            cm_hit_off();
            cm_box_off();
        }
    }
    else
    {
        cm_box_off();
        cm_len = cm_crumble_from * (1.0f - (float)cm_pt / (float)cm_crumble_frames());
        st_steps_show(st_steps_for(cm_len));
        st_place();
        if (cm_pt >= cm_crumble_frames() || cm_len < 0.5f)
        {
            cm_remove();
        }
        return;
    }
    cm_hits();                          // v3.3.4: the band under its line (the executable's pass)
    if (cm_damaged())
    {
        cm_hit_off();
        cm_phase = 2;
        cm_pt = 0;
        cm_crumble_from = cm_len;
    }
}

// v3.3.6: the slope of its surface (a floor's / a ceiling's: it lies along it; a wall's: a shelf square to it), from the
// way out of it; none in the air (made on an opponent)
float cs_tilt()
{
    if (cm_surf == 1)
    {
        return cm_tilt_of(0, 1.0f);
    }
    if (cm_surf == 4)
    {
        return cm_tilt_of(0, -1.0f);
    }
    if (cm_surf == 2)
    {
        return cm_tilt_of(1.0f, 0);
    }
    if (cm_surf == 3)
    {
        return cm_tilt_of(-1.0f, 0);
    }
    return 0;
}

void cm_start()
{
    if (cm_type == 6)
    {
        st_start();                     // v3.1: his up special's stairs
        return;
    }
    cm_tilt_set(cs_tilt());             // v3.3.6: along its surface
    cm_full = cs_length() * cm_size();
    cm_hp = cs_hp();
    cm_crack_hp = cs_crack();
    // v3.3.4 (cem14): out of every other block's full size (its ball's way), else not made
    cs_full_box();
    if (cm_place_full(cs_base(), 0) == 0)
    {
        cm_broken = 1;                  // refused: gone at once
        cm_phase = 2;
        cm_crumble_from = 0;
        cm_len = 0;
        VisibilityModule(0x2710, 0);
        return;
    }
    cs_from_box();
    cs_full_box();
    cm_final(0);
    cm_turn(1);
    cm_len = 0.5f;
    cs_rise = cs_thick() * 0.7f;        // the warning shows its top part (on a floor: a sliver above it)
    cs_solid = 0;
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
    if (cs_solid)
    {
        cm_box(a, cs_top() - cs_thick(), b, cs_top(), 3);   // v2.4 (bug 25): solid sides / underside, a drop-through top
    }
    else
    {
        cm_tl_write();                  // v3.3.6: its base (carried by a platform: moved)
        WorkModule(0, a, 0x0f0003db);   // v3.3.4: no collision yet: its entry (its full size) kept alive
    }
    cm_place((a + b) * 0.5f, cs_top() - cs_rise, 0);
    cm_model((b - a) * 0.5f, (b - a) * 0.5f);
}

int cs_way()                            // v3.3.5: its surface's way (cm_pl_read): a floor 1, a wall 2 / 3, a ceiling 4
{
    if (cm_surf % 16 > 4)
    {
        return 0;
    }
    return cm_surf % 16;                // (0: made in the air, on an opponent: none)
}

void cm_run()
{
    if (cm_type == 6)
    {
        // v3.3.5: the stairs ride the line under them (their higher end first: his feet); it gone, they crumble
        if (cm_pl_read(1) == 2 && cm_phase < 2)
        {
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
            cm_hit_off();
            cm_box_off();
        }
        st_top_x += cm_pdx;
        st_top_y += cm_pdy;
        st_run();
        return;
    }
    cm_pl_read(cs_way());               // v3.3.5: carried by its surface; it gone, the slab stays (still ground)
    if (cm_phase == 0)                  // the warning: it spreads (its thickness below its place), nothing solid
    {
        cm_len = cm_full * cm_ease((float)cm_pt / (float)cs_spread());
        if (cm_len < 0.5f)
        {
            cm_len = 0.5f;
        }
        cs_apply();
        if (cm_pt >= cs_spread())
        {
            cm_phase = 3;
            cm_pt = 0;
        }
        return;
    }
    if (cm_phase == 3)                  // the wait
    {
        cs_apply();
        if (cm_pt >= cs_wait())
        {
            cm_phase = 4;
            cm_pt = 0;
            if (cm_surf == 0)
            {
                cs_rest = cs_rests(cs_a(), cs_a() + cm_len);    // v3.3.3: before its own collision is made
            }
            cs_solid = 1;               // solid from the push-up's start (a fighter on it is carried onto its top)
        }
        return;
    }
    if (cm_phase == 4)                  // the push-up
    {
        cs_rise = cs_thick() * 0.7f * (1.0f - (float)cm_pt / (float)cs_push());
        if (cs_rise < 0)
        {
            cs_rise = 0;
        }
        cs_apply();
        cm_hits();                      // v3.3.4: solid from the push-up: hit from then
        // 個性3(柱)_LevelN (73 - 100 / 7.5): a launch up (DirectionType 4), along its whole length as it pushes up
        cm_hitbox(cs_damage(), 90, cm_kbg(1.2f), 40, cs_thick() * cm_size(), -cs_thick() * 0.5f, -cm_len * 0.5f,
                  -cs_thick() * 0.5f, cm_len * 0.5f, 0);
        if (cm_pt >= cs_push())
        {
            cm_phase = 1;
            cm_pt = 0;
            cm_hit_off();
        }
        return;
    }
    if (cm_phase == 1)
    {
        cs_apply();
        cm_hits();
        if (cm_pt >= cm_life() || cm_too_old(4, cs_cap(), 16) || cm_damaged() ||
            cm_surf == 0 && cs_rest == 0 && cm_pt >= cs_alone())
        {
            cm_hit_off();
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
// ---- a wall section (beta, v2.2: the user's bugs 10 / 11 / 13): one of MHUR's columns (SM_ef_Ch101_wall_01 at his
// scale: 24.8 wide on the stage, 24.5 deep, 64.9 tall, x the size) placed by its owner where the steered wall's next
// section goes (VAR_25 / 26 its base, VAR_27 its depth Z and facing), next to the previous one (never jutting, never
// moving): it rises there (its hitbox 個性2_LevelN 125 - 180 / 7.5, a launch forward: MHUR's DirectionType 1), its
// collision a solid box only on the stage plane (Z 0: a section in / out of the screen has none); stands 50 s, then
// crumbles; breakable; walls older than the 3 newest crumble at once.
int cw_cap() { return 1; }      // v3.3: one wall at a time (was 3): 8 sections a wall now, and the executable's 16
                                // cemwall cap holds one standing wall + the last one's 8 crumbling
int cw_life() { return 3000; }
// v2.5: MHUR's DB (Projectile/Bullet/Ch101/Unique2.json Any; L4 = levels 4 - 8, L9 = 9)
int cw_rise() { return 9; }             // (最大スケール 0.75 - 初期スケール 0.01) / 伸びる速度 5 a second: 0.148 s (L1)
// v2.7 (the user: "adjust the size of the beta walls to match the other blocks"): the wall at the pillars' fraction of
// MHUR's real size, 62.5 % (was 30 %), from MHUR's own dimensions: a section's height ARiseCement's 533 cm x 最大スケール
// 0.75 / 1 / 1.4 (DB Unique2 L1 / L4 / L9; v2.5 had taken L1's as 1), its width SM_ef_Ch101_wall_00's 330 cm (the
// mesh, its own at every level); x 0.13048 x 0.625. Before / after: height 20.88 / 27.84 / 38.97 -> 32.60 / 43.47 /
// 60.85, width 12.96 -> 26.91
float cw_scale() { return 0.625f; }     // the share of MHUR's size (the pillars': bug 34)
float cw_height()
{
    return 533.0f * 0.75f * 0.13048f * cw_scale();     // 最大スケール 0.75 (L1): 32.60
}
float cw_seg() { return 0.6f; }         // v3.3 (the user): a section 60 % as wide (cementoss.c cem_b_seg)
float cw_width() { return 330.0f * 0.13048f * cw_scale() * cw_seg(); }
// v3.1.1 (the user: "Beta's wall into the Z axis and sometimes X look like they do not connect"): a section in a run
// in / out of the screen (its direction 3 / 4) is turned along its run (the model's variant 1 / 4, motion 1: L1's
// section turned a quarter about Y, cementoss_build.py turn 'q'), so its 26.9 length lies along the run and its 15.1
// depth (SM_ef_Ch101_wall_00's 184.5 cm) across the stage; v3.1 drew every section along the stage, so a run in Z
// was 15.1-deep sections 24.06 apart (9-unit gaps). Its collision (only where it crosses the stage plane) and its
// hitbox / detectors are its depth wide then
float cw_depth() { return 184.5f * 0.13048f * cw_scale(); }
int cw_vb;              // its model variant: 0 along the stage, 1 turned (in / out of the screen)
// v3.3.6: a section on a slope stands square to it (cm_tilt); one in a run along the stage is stretched along the slope
// by 1 / cos(tilt) (its model's width too: ModelModule 0 on its bones' Z, the run's way): sections 14.43 apart across X
// are 14.43 / cos apart along the slope, so the joins stay closed (their 1.71 overlap kept, x 1 / cos)
float cw_stretch()
{
    if (cw_vb == 0 && cm_tilt != 0)
    {
        return 1.0f / cm_tc;
    }
    return 1.0f;
}
float cw_half()         // half its extent along the stage (X)
{
    if (cw_vb == 1)
    {
        return cw_depth() * cm_size() * 0.5f;
    }
    return cw_width() * cm_size() * 0.5f * cw_stretch();
}
// v3.1.1 ("sometimes X"): a section on a slope or by a step in the floor stood on the ground under its centre, its
// downhill end floating. Its model now reaches cw_sink below its base: down to the lower ground under its two ends
// (a probe each, from 6 above its base to 10 below; an end over nothing, a ledge, doesn't count) and 1 more into it.
// Only the model: its collision keeps its base (the support probes start there) and its top stays where it was
float cw_sink;
float cw_ground_sink()
{
    float lo;
    float x;
    int k;
    if (cm_tilt != 0)
    {
        return 1.0f;                    // v3.3.6: square to the slope, its base flush: 1 into it
    }
    lo = cm_y;
    k = 0;
    while (k < 2)
    {
        x = cm_x - cw_half() + 2.0f * cw_half() * (float)k;
        if (cm_probe(x, cm_y + 6.0f, x, cm_y - 10.0f, 1) && cm_hy < lo)
        {
            lo = cm_hy;
        }
        k += 1;
    }
    return 1.0f + cm_y - lo;
}

void cw_model(float len)                // cm_model_up on its own variant (cw_vb, or the cracked copy cw_vb + 3)
{
    int v;
    v = cw_vb;
    if (cm_cracked())
    {
        cm_scale(cw_vb, 0);
        v = cw_vb + 3;
    }
    else
    {
        cm_scale(cw_vb + 3, 0);
    }
    cm_scale(v, 1.0f);
    if (cw_stretch() != 1.0f)           // v3.3.6: stretched along the slope (its bones' Z: the run along the stage)
    {
        ModelModule(0, 0x7d1 + 2 * v, 1.0f, 1.0f, cw_stretch());
        ModelModule(0, 0x7d2 + 2 * v, 1.0f, 1.0f, cw_stretch());
    }
    ModelModule(0x7, 0x7d1 + 2 * v, 0, len, 0);
    ModelModule(0x7, 0x7d2 + 2 * v, 0, 0, 0);
}
float cw_hp() { return cm_hp_scale() * 400.0f / 7.5f; } // 体力 400 (L1) -> / 7.5
float cw_crack() { return cw_hp() * cm_crack_frac(); }  // v3.3.1 (MHUR: ひび割れ体力 133 of 400)

float cw_damage() { return 125.0f / 7.5f; }  // MHUR ParamDB DamageParamTable 個性2_Level1: 125
// v3.3 (the user: KO "around 118%", "always hits in the direction Cementoss is facing"): KBG / BKB for a KO on Mario
// (weight 98, gravity 0.087) at 118 % from mid-Battlefield (blast zones 224 / 200), no DI (Smash 4's knockback and
// launch decay: tools/supamario_sf_build.py ko_percent); was KBG 90 (cm_kbg(1.2)) / BKB 40: 90 %. Facing Restriction 3:
// always launched along his facing at the time (the section's own, set from his when it was made), whichever side of
// the section the opponent is on
int cw_kbg() { return 76; }
int cw_bkb() { return 34; }

// v3.3.2 (the user: "make it so side special's walls can't hit the same opponent multiple times in the same use"): every
// section of one use (its owner's slot, the use's number cm_seq) is in one hit group of the executable's (cem12
// CEM_HITGROUP, 0x0F0003E8): a fighter one section has hit (or whose shield it hit) is never hit by another section of
// that use; the next use is another group
int cw_group()
{
    return 1 + cm_slot + 8 * (cm_seq % 64);
}

float cw_lr()                           // its facing: its owner's when it was made (v3.3: his VAR_27 bit 2^19; v2.2 -
{                                       // v3.2 took the run's way, so a run into the screen faced right)
    if ((cm_surf / 524288) % 2 == 1)
    {
        return -1.0f;
    }
    return 1.0f;
}

int cw_on_plane()                       // where it crosses the stage plane (its collision)
{
    return cw_vb == 0 && cm_abs(cm_z) < 0.5f || cw_vb == 1 && cm_abs(cm_z) < cw_width() * cm_size() * 0.5f;
}

void cm_start()
{
    cm_z = (float)((cm_surf / 512) % 1024 - 200) * 0.5f;
    cm_base = 1;                        // v3.3.6: on the floor under it
    cm_tilt_set(cm_tilt_of(0, 1.0f));   // v3.3.6: square to the slope under its base
    cm_full = cw_height() * cm_size();
    if (cm_abs(cm_z) < 0.5f)
    {
        cm_full = cm_free(cm_x, cm_y, cm_dx(0, 1.0f), cm_dy(0, 1.0f), cm_full);     // clamped by a ceiling (MHUR's probe)
    }
    cm_hp = cw_hp();
    cm_crack_hp = cw_crack();
    PostureModule(0, cw_lr());
    PostureModule(0x2717, 0, 0, 0);
    cw_vb = 0;
    if (cm_surf % 8 == 3 || cm_surf % 8 == 4)
    {
        cw_vb = 1;                      // v3.1.1: a run in / out of the screen: turned along it (motion 1)
        MotionModule(0x1, 0x1, 0, 0.0f);
    }
    // v3.3.4 (cem14): a section on the stage plane: out of every other block's full size (not its own wall's: its use is
    // its family), up onto it, else not made. v3.4.5: made where it stands, overlapping another block if it does (a
    // section beside a pillar was lifted onto its top or not made: no hitbox where he put the wall); its full size
    // registered as it is (cm_place_full)
    if (cw_on_plane())
    {
        cm_bx0 = cm_x - cw_half();
        cm_bx1 = cm_x + cw_half();
        cm_by0 = cm_y;
        cm_by1 = cm_y + cm_full;
        if (cm_place_full(3, cw_group()) == 0)
        {
            cm_broken = 1;
            cm_phase = 2;
            cm_crumble_from = 0;
            cm_len = 0;
            VisibilityModule(0x2710, 0);
            return;
        }
        if (cm_by0 > cm_y + 0.01f || cm_abs((cm_bx0 + cm_bx1) * 0.5f - cm_x) > 0.01f)
        {
            if (cm_tilt != 0)
            {
                cm_x = (cm_bx0 + cm_bx1) * 0.5f;    // v3.3.6: a tilted one is moved along its turned growth
            }
            cm_y = cm_by0;
            cm_full = cm_free(cm_x, cm_y, cm_dx(0, 1.0f), cm_dy(0, 1.0f), cw_height() * cm_size());
            cm_by1 = cm_y + cm_full;
        }
        cm_final(cw_group());
    }
    cw_sink = cw_ground_sink();
    cm_len = 0.3f;
    cw_apply();
}


void cw_apply()
{
    float w;
    w = cw_half();
    if (cw_on_plane())
    {
        cm_box(cm_x - w, cm_y, cm_x + w, cm_y + cm_len, 1);     // where it crosses the stage plane
    }
    cm_place(cm_x, cm_y - cw_sink, cm_z);   // v3.1.1: the model from cw_sink below its base, its top kept
    cw_model(cm_len + cw_sink);
}

void cm_run()
{
    cm_pl_read(cw_on_plane());          // v3.3.5: a section on the stage plane carried by the floor under it
    if (cm_phase == 0)
    {
        cm_len = cm_full * cm_lin((float)cm_pt / (float)cw_rise());     // MHUR: linear (Tick 0x1442c2b40)
        if (cm_len < 0.3f)
        {
            cm_len = 0.3f;
        }
        cw_apply();
        cm_hitbox_full(0, cw_damage(), 40, cw_kbg(), cw_bkb(), cw_half(), cw_sink, 0, cw_sink + cm_len, 0, 0, 3);
        WorkModule(0, (float)cw_group(), 0x0f0003e8);  // v3.3.2: one hit a fighter for the whole use (CEM_HITGROUP)
        cm_hits();                      // v3.3.4: hit while it rises too
        if (cm_damaged())
        {
            cm_hit_off();
            WorkModule(0, 0, 0x0f0003e8);
            cm_phase = 2;
            cm_pt = 0;
            cm_crumble_from = cm_len;
            return;
        }
        if (cm_pt >= cw_rise())
        {
            cm_phase = 1;
            cm_pt = 0;
            cm_hit_off();
            WorkModule(0, 0, 0x0f0003e8);   // out of the group (its hits stay the group's)
        }
        return;
    }
    if (cm_phase == 1)
    {
        cw_apply();
        cm_hits();
        if (cm_pt >= cw_life() || cm_too_old(5, cw_cap(), 64) || cm_damaged() || cm_support_check())
        {
            cm_hit_off();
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
