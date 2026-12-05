// Cementoss's executable cave (tools/cementoss_cave.py builds it: clang --target=powerpc -mcpu=750, linked at CAVE).
// fighters/cementoss/README.md "v2"; the research: docs/runtime-collision.md.
//
// 1. CEMENT COLLISION: stage collision made, grown and removed during a match with the game's own ground manager
//    ([0x102F7DB4], the programmatic maker Mario Maker's blocks use). Any object's MSC / ACMD drives it with the
//    user_entry variables 0x0F0003DB - 0x0F0003E1 (CEM_*: hooked after Line_Test's 0x3D0 - 0x3DA), one table entry per
//    object (keyed by its WorkModule):
//      CEM_X0 / CEM_Y0 / CEM_X1 / CEM_Y1 (0x3DB - 0x3DE): the box, world coordinates (left, bottom, right, top).
//          Write: the box asked for. Read: the box the collision has now.
//      CEM_OP (0x3DF): write 1 = a solid box (Mario Maker's block: floor top, walls both sides, ceiling under),
//          2 = a passable platform (one drop-through line along the top), 0 = remove. A write of 1 / 2 makes the
//          collision the first time (if the pools have room: a full pool is a crash in the game's own code) and
//          moves its vertices to the box every time after (one vertex move each, so riders are carried).
//          Read: 0 none, 1 live (the box as asked), 2 live and a fighter was pushed out of it this frame (v2.2:
//          growth never stops for a fighter; v2's "held"), 3 refused (no room, or CEM_MAX boxes alive).
//          v3.1 (cem9): 4 = a ramp: one floor line (not drop-through) between (X0, Y0) and (X1, Y1) as written (not
//          sorted into a box), at any slope; made left to right so its normal points up.
//      CEM_BELT (0x3E6, v3.1 cem9): a ramp's belt speed, units a frame along it (+ toward (X1, Y1)): each CEM_OP 4
//          write moves its line by the game's own vertex moves so that riders are carried that far (cem_move_belt).
//      CEM_FREE (0x3E0): read: how many more boxes fit now (the pools' free room past a margin, the table's).
//      CEM_LIVE (0x3E1): read: boxes alive (all objects).
//    The safety pass (solid boxes): every live fighter's position (feet) against the new box; one standing on top
//    rides it (the vertex moves carry him); one the box grows into (a side, the bottom, a new box) is pushed out:
//    onto the top when he is near it, else out of the nearer side (v2.2; v2 stopped the growth at him).
//    An entry no object has touched for CEM_TIMEOUT frames is removed (its object is gone, by any route); a write
//    after that makes it again. The table is cleared at every ground manager init (each stage).
//    The pools (the stage's computed slack: 22 grounds / handles, 184 lines, 206 vertices) get CEM_RESERVE more
//    (tools/cementoss_cave.py's immediates).
//    v3.3.4 (cem14): the blocks are hit by attacks (cem_hitpass, from the hook on the battle step's collision pair
//    pass 0x02FF5118: every attack hitbox and projectile in the collision manager's attack list against every live
//    block, once a hitbox Part a block), CEM_DMG / CEM_DMG_OWN / CEM_HIT_X / CEM_HIT_Y (0x3E9 - 0x3EC); a block's
//    full size (CEM_FINAL 0x3ED) and its placement out of the others' (CEM_PLACE 0x3EE); a ball's sweep through the
//    live boxes (CEM_SWEEP 0x3EF: a start inside a growing box meets the face it came in through).
//    v3.3.5 (cem15): a block carried by the line it stands on (CEM_PLAT / CEM_PDX / CEM_PDY 0x3F0 - 0x3F2: a moving
//    platform's, a wall's, another block's move each frame; 2 when that line's ground goes); its code and tables in the
//    cave's second region (CAVE2 / BSS2, 0x04C00000 - 0x04C10000: docs/runtime-collision.md sections 7 and 9).
//    v3.3.6 (cem16): sloped cement (CEM_TILT / CEM_PIVX / CEM_PIVY 0x3F3 - 0x3F5): a block turned about its pivot, its
//    box still written upright; collision, line kinds and every test in its own frame (docs/runtime-collision.md 10).
// 2. THE SKILL HUD (cem_panel): see the second half.

typedef unsigned int u32;
typedef int s32;
typedef short s16;
typedef signed char s8;
typedef unsigned short u16;
typedef unsigned char u8;

#define W32(a) (*(volatile u32 *)(a))
#define WF(a) (*(volatile float *)(a))
#define W16(a) (*(volatile u16 *)(a))
#define W8(a) (*(volatile u8 *)(a))

// ---------------------------------------------------------------------------------------------------------- game
#define MGR_PTR 0x102F7DB4u           // the ground manager
#define FIGHTERS 0x1035184Cu          // [[FIGHTERS]]: +0 entries (0x76B0 each, live: byte +0x1E >= 4), +8 count
#define F_ENTRY 0x76B0u
typedef u32 (*create_t)(u32 mgr, s32 layer, const float *verts, u32 n, const float *normals, const float *pos2,
                        const u32 *attrs, const u32 *mats, u32 reg);
typedef void (*vmove_t)(u32 ground, u32 i, const float *xy);
typedef void (*recalc_t)(u32 ground);
typedef void (*remove_t)(u32 mgr, u32 *handle);
typedef u32 (*acc_of_t)(u32 wm);
#define G_CREATE ((create_t)0x02D49F2Cu)
#define G_VMOVE ((vmove_t)0x02D5D668u)
#define G_VSET ((vmove_t)0x02D5D5F0u)      // v3.1: the same, a teleport (previous = current = xy: carries nobody)
#define G_RECALC ((recalc_t)0x02D5C3F4u)
#define G_REMOVE ((remove_t)0x02D4A27Cu)
#define LAYER_SRC 0x100D3078u          // the article maker's area-bit -> layer table (0x02AC2C10: its copy 0x1049636C)

// the acmd_ext cave's WorkModule -> accessor cache (tools/cementoss_cave.py writes its address here)
u32 cem_acc_of __attribute__((section(".data"))) = 0;    // set by the builder (a .data word: in the cave, not .bss)

// ---------------------------------------------------------------------------------------------------------- table
#define CEM_N 48
#define CEM_MAX 40                     // boxes alive at once (every owner)
#define CEM_TIMEOUT 20                 // frames without an op: its object is gone
#define MARGIN_G 8                     // pool room left for everything else (grounds / handles)
#define MARGIN_L 32                    // lines
#define MARGIN_V 40                    // vertices
#define K_SOLID 1
#define K_PASS 2
#define K_SLAB 3          // v2.3+ (bug 25): a solid box whose top is drop-through (gamma's slab)
#define K_RAMP 4          // v3.1 (cem9): one sloped floor line from (X0, Y0) to (X1, Y1) as written (his up special's
                          // stairs): not drop-through (his stick down walks down them), made left to right (its normal
                          // up), grown by moving its vertices
#define ST_NONE 0
#define ST_LIVE 1
#define ST_HELD 2
#define ST_REFUSED 3
#define MAT_ROCK 1                     // the lines' surface kind (CollisionAttribute rows: 1 rock)

typedef struct {
    u32 wm;            // its object's WorkModule (0 = free)
    u32 handle;        // the game's handle (0 = no collision)
    u32 ground;
    u32 kind;
    float req[4];      // asked: x0 y0 x1 y1
    float box[4];      // applied
    u32 seen;          // cem_frame at its last op
    u32 status;
    float belt;        // v3.1 (cem9): a ramp's belt speed (CEM_BELT: units a frame along it, + toward (X1, Y1))
    u32 born;          // v3.3.1 (cem11): its collision's creation count (cem_born: newer is larger)
} cem_ent;
u32 cem_born = 0;

cem_ent cem_tab[CEM_N];
// v3.3.4 (cem14): each entry's damage taken and full size (20 bytes an entry: the .bss's 6 KB hold it)
typedef struct {
    float dmg, own;    // damage taken since its MSC last read it: others' attacks, its owner's own
    s16 fin[4];        // its full size (CEM_FINAL): x0 y0 x1 y1, in eighths of a unit
    u8 fam;            // its family (CEM_FINAL's value mod 256: beta's sections of one use share one; 0 none)
    u8 owner;          // its owner's player slot + 1 (CEM_DMG's write; 0 unknown)
    u8 has_fin;
    u8 res;            // CEM_PLACE's / CEM_SWEEP's answer (its read)
} cem_x;
cem_x cem_xt[CEM_N];
float cem_hit_pt[2];   // the latest hit's point (any block's: its MSC puts it into its own box)
void cem_pl_clear(int i);
// v3.3.5 (cem15): the cave's second region (CAVE2 / BSS2: tools/cementoss_cave.py, docs/runtime-collision.md section 7)
#define CAVE2 __attribute__((section(".text.cave2"), noinline))
#define BSS2 __attribute__((section(".bss.cave2")))

// ==================================================================================== v3.3.6 (cem16): sloped cement
// The user: "Pillars, walls, and slabs should all follow the slope of whatever it is made on". A block's angle in the
// stage plane (CEM_TILT 0x3F3, degrees, + counter-clockwise) about its pivot (CEM_PIVX / CEM_PIVY 0x3F4 / 0x3F5, world:
// its base point on the surface). Its box (CEM_X0 - CEM_Y1, its full size, CEM_PLACE's box) is still written upright
// ("local": the box it would be with no tilt, about the same pivot); the cave turns it about the pivot: its collision's
// vertices and normals (each line keeping its floor / wall / ceiling role up to 45 degrees), and every test on it
// (the safety pass, the carry, putting fighters on its top, the hit pass, the balls' sweep, the full-size placement,
// the platform's line) is run in the box's own frame (the point turned back about the pivot). A translation (CEM_PLACE's
// move, a platform's carry) moves the local box and the pivot alike. Tilt 0 (never written): every path as cem15's
#define TL_PI 3.14159265f
typedef struct {
    float c, s;         // cos / sin of the tilt
    float px, py;       // the pivot (world)
    float deg;          // the tilt as written
    u32 on;             // 1: tilted (a non-zero tilt written)
} cem_tl;
BSS2 cem_tl cem_tlt[CEM_N];

// sin / cos (no libm): the angle brought into [-pi/2, pi/2] (sin(pi - a) = sin a, cos(pi - a) = -cos a), then Taylor
// to x^11 / x^10 (error under 1e-6 there)
CAVE2 static void tl_sincos(float deg, float *sn, float *cs)
{
    float a, a2, sgn = 1.0f;
    if (!(deg > -720.0f && deg < 720.0f))
        deg = 0.0f;                                     // (the write's guard: never a long loop)
    while (deg > 180.0f)
        deg -= 360.0f;
    while (deg < -180.0f)
        deg += 360.0f;
    if (deg > 90.0f) {
        deg = 180.0f - deg;
        sgn = -1.0f;
    } else if (deg < -90.0f) {
        deg = -180.0f - deg;
        sgn = -1.0f;
    }
    a = deg * (TL_PI / 180.0f);
    a2 = a * a;
    *sn = a * (1.0f - a2 / 6.0f * (1.0f - a2 / 20.0f * (1.0f - a2 / 42.0f * (1.0f - a2 / 72.0f * (1.0f - a2 / 110.0f)))));
    *cs = sgn * (1.0f - a2 / 2.0f * (1.0f - a2 / 12.0f * (1.0f - a2 / 30.0f * (1.0f - a2 / 56.0f * (1.0f - a2 / 90.0f)))));
}

CAVE2 static cem_tl *tl_get(const cem_ent *e)
{
    cem_tl *t = &cem_tlt[e - cem_tab];
    return t->on ? t : 0;
}

// a world point into the box's own frame (turned back about the pivot), and back
CAVE2 static void tl_loc(const cem_tl *t, float *x, float *y)
{
    float dx = *x - t->px, dy = *y - t->py;
    *x = t->px + t->c * dx + t->s * dy;
    *y = t->py - t->s * dx + t->c * dy;
}

CAVE2 static void tl_wld(const cem_tl *t, float *x, float *y)
{
    float dx = *x - t->px, dy = *y - t->py;
    *x = t->px + t->c * dx - t->s * dy;
    *y = t->py + t->s * dx + t->c * dy;
}

CAVE2 static void tl_dir(const cem_tl *t, float *x, float *y)  // a direction turned with the box
{
    float dx = *x, dy = *y;
    *x = t->c * dx - t->s * dy;
    *y = t->s * dx + t->c * dy;
}

// a line's attribute from its (turned) normal: floor (up within 45 degrees), ceiling, else a wall (0x200 facing left,
// 0x100 right). Up to 45 degrees of tilt every line keeps its role (the top a floor, the sides walls, the bottom a
// ceiling: the YI pipe's 45-degree slope makes a tie); past it, by its turned normal
CAVE2 static u32 tl_attr(float nx, float ny)
{
    float ax = nx < 0.0f ? -nx : nx;
    if (ny >= ax)
        return 0x800;
    if (-ny >= ax)
        return 0x400;
    return nx < 0.0f ? 0x200 : 0x100;
}

// the box's vertices (cem_verts's) turned about the pivot
CAVE2 static void tl_verts(const cem_ent *e, float *v, int n)
{
    cem_tl *t = tl_get(e);
    int i;
    if (!t)
        return;
    for (i = 0; i < n; i++)
        tl_wld(t, &v[2 * i], &v[2 * i + 1]);
}

// at creation: the vertices, the normals and the attributes turned (a slab's top keeps its drop-through bit, a passable
// platform its own attribute)
CAVE2 static void tl_make(const cem_ent *e, u32 kind, float *v, int nv, float *normals, u32 *attrs)
{
    cem_tl *t = tl_get(e);
    int i, nl = nv - 1;
    if (!t || kind == K_RAMP)
        return;
    tl_verts(e, v, nv);
    for (i = 0; i < nl; i++) {
        tl_dir(t, &normals[2 * i], &normals[2 * i + 1]);
        if (kind != K_PASS && (t->deg > 45.5f || t->deg < -45.5f))     // up to 45 degrees each line keeps its role
            attrs[i] = tl_attr(normals[2 * i], normals[2 * i + 1]) | (kind == K_SLAB && i == 1 ? 0x2000 : 0);
    }
}

// the world X range of a turned box's top line (cem_ground's) and its depth under it
CAVE2 static void tl_range(const cem_ent *e, const float *b, float *x0, float *x1, float *lo)
{
    cem_tl *t = tl_get(e);
    float ax = b[0], ay = b[3], bx = b[2], by = b[3];
    if (!t)
        return;
    tl_wld(t, &ax, &ay);
    tl_wld(t, &bx, &by);
    *x0 = ax < bx ? ax : bx;
    *x1 = ax < bx ? bx : ax;
    *lo -= (t->s < 0.0f ? -t->s : t->s) * (b[2] - b[0]);
}

// a fighter's posture moved to (lx, ly) in the box's frame: world (both words) when tilted, else the word(s) asked
// (1 X, 2 Y: an upright box writes only those, as before)
CAVE2 static void tl_put(u32 pm, const cem_tl *t, float lx, float ly, int which)
{
    if (t) {
        tl_wld(t, &lx, &ly);
        WF(pm + 0x10) = lx;
        WF(pm + 0x14) = ly;
        return;
    }
    if (which & 1)
        WF(pm + 0x10) = lx;
    if (which & 2)
        WF(pm + 0x14) = ly;
}
__attribute__((minsize, noinline)) static void cem_x_clear(int i)
{
    cem_x *x = &cem_xt[i];
    x->dmg = x->own = 0.0f;
    x->fin[0] = x->fin[1] = x->fin[2] = x->fin[3] = 0;
    x->fam = x->owner = x->has_fin = x->res = 0;
    cem_pl_clear(i);                    // v3.3.5: its platform
}
float cem_hud_var(u32 wm, u32 idx, u32 write, float val);
u32 cem_frame = 0;
u32 cem_live = 0;
// counters (tests, a future diag): 0 creates, 1 refusals, 2 removes, 3 timeouts, 4 carries (v2.3), 5 pushes, 6 resets,
// 7 bad handles, 8 fighters put onto a cement line (v3.3.1, cem11: cem_ground)
u32 cem_count[12];

// the safety pass's sizes (world units; a fighter's position is his feet)
static const float MX = 4.0f;          // side margin: a side stops this far from his feet
static const float HEAD = 16.0f;       // his body above his feet (a box bottom growing down stops over it)
static const float RIDE = 2.5f;        // on top: his feet this close above the old top or higher
static const float PUSH_TOP = 10.0f;   // inside: put on the top when his feet are this close under it
static const float MIN_SIZE = 0.25f;   // never a zero-length line


static cem_ent *cem_find(u32 wm, int make)
{
    int i;
    cem_ent *fr = 0;
    for (i = 0; i < CEM_N; i++) {
        if (cem_tab[i].wm == wm)
            return &cem_tab[i];
        if (!fr && cem_tab[i].wm == 0)
            fr = &cem_tab[i];
    }
    if (!make || !fr)
        return 0;
    fr->wm = wm;
    fr->handle = fr->ground = fr->kind = 0;
    fr->status = ST_NONE;
    fr->req[0] = fr->req[1] = fr->req[2] = fr->req[3] = 0.0f;
    fr->box[0] = fr->box[1] = fr->box[2] = fr->box[3] = 0.0f;
    fr->seen = cem_frame;
    fr->belt = 0.0f;
    fr->born = 0;
    cem_x_clear(fr - cem_tab);
    return fr;
}

// the handle still ours (not freed, not reused by a new stage's ground)
static int cem_valid(cem_ent *e)
{
    u32 h = e->handle;
    if (!h || W16(h + 0x160) == 0xFFFF || W32(h) != e->ground || !e->ground)
        return 0;
    if (W16(e->ground + 0x70) == 0xFFFF || W32(e->ground + 0xC) != h)
        return 0;
    return 1;
}

// room for one more box of this kind (a full pool is a null write in the game's own code: checked first)
static int cem_room(u32 mgr, u32 kind, int n)
{
    s32 g = (s32)W32(mgr + 0xC) - (s32)W32(mgr + 0x10);
    s32 l = (s32)W32(mgr + 0x28) - (s32)W32(mgr + 0x2C);
    s32 v = (s32)W32(mgr + 0x40) - (s32)W32(mgr + 0x44);
    s32 h = (s32)W32(mgr + 0x78) - (s32)W32(mgr + 0x7C);
    s32 nl = kind != K_PASS && kind != K_RAMP ? 4 : 1, nv = kind != K_PASS && kind != K_RAMP ? 5 : 2;
    return g >= MARGIN_G + n && h >= MARGIN_G + n && l >= MARGIN_L + nl * n && v >= MARGIN_V + nv * n;
}

static int cem_free_boxes(void)
{
    u32 mgr = W32(MGR_PTR);
    int n = 0;
    if (!mgr)
        return 0;
    while (n < CEM_MAX - (int)cem_live && cem_room(mgr, K_SOLID, n + 1))
        n++;
    return n;
}

// the layer the article maker would use for this object ([mgr +0x19C] 0: the last; else by its area)
static s32 cem_layer(u32 mgr, u32 wm)
{
    u32 acc, gm, obj, area, idx;
    if (!W8(mgr + 0x19C) || !cem_acc_of)
        return -1;
    acc = ((acc_of_t)cem_acc_of)(wm);
    if (!acc || !(gm = W32(acc + 0x2C)) || !(obj = W32(gm + 0x18)))
        return -1;
    area = W32(obj + 0x244);
    if (!area)
        return -1;
    idx = ((area & (0u - area)) * 0x04653ADFu) >> 27;     // the lowest set bit's index (de Bruijn, as the game)
    return (s32)W32(LAYER_SRC + 4 * idx);
}

// the 5 vertices of a box (Mario Maker's order: top-left, bottom-left, bottom-right, top-right, top-left again) or
// the 2 of a platform line
static int cem_verts(u32 kind, const float *b, float *v)
{
    if (kind == K_PASS) {
        v[0] = b[0]; v[1] = b[3];
        v[2] = b[2]; v[3] = b[3];
        return 2;
    }
    if (kind == K_RAMP) {                   // v3.1: the two points, the left one first (the up normal)
        int sw = b[2] < b[0];
        v[0] = sw ? b[2] : b[0]; v[1] = sw ? b[3] : b[1];
        v[2] = sw ? b[0] : b[2]; v[3] = sw ? b[1] : b[3];
        return 2;
    }
    // v2.5 (the user's bug 35: the slab's left end couldn't be rolled off, its right end could): the top is the middle
    // line, both its ends shared with a side (Mario Maker's order made it the last line: its right end shared with
    // the right side, its left end the closing copy of vertex 0, joined to nothing): left side up, top, right side
    // down, bottom (its closing copy at the bottom-left, where nobody stands)
    v[0] = b[0]; v[1] = b[1];
    v[2] = b[0]; v[3] = b[3];
    v[4] = b[2]; v[5] = b[3];
    v[6] = b[2]; v[7] = b[1];
    v[8] = b[0]; v[9] = b[1];
    return 5;
}

static void cem_norm(float *b)
{
    float t;
    if (b[0] > b[2]) { t = b[0]; b[0] = b[2]; b[2] = t; }
    if (b[1] > b[3]) { t = b[1]; b[1] = b[3]; b[3] = t; }
    if (b[2] - b[0] < MIN_SIZE)
        b[2] = b[0] + MIN_SIZE;
    if (b[3] - b[1] < MIN_SIZE)
        b[3] = b[1] + MIN_SIZE;
}

// v3.1: a ramp never shorter than MIN_SIZE (its tip moved out along its slope, else to the right)
static void cem_ramp_len(float *b)
{
    float dx = b[2] - b[0], dy = b[3] - b[1];
    if (dx * dx + dy * dy >= MIN_SIZE * MIN_SIZE)
        return;
    b[2] = b[0] + MIN_SIZE;
    b[3] = b[1];
}

// the unit normal of the line v[0..1] -> v[2..3] (left to right), turned up: (-dy, dx) / length, by Newton's square root
static void cem_ramp_normal(const float *v, float *n)
{
    float dx = v[2] - v[0], dy = v[3] - v[1], l2 = dx * dx + dy * dy, r = 1.0f;
    int k;
    if (l2 <= 0.0f) {
        n[0] = 0.0f; n[1] = 1.0f;
        return;
    }
    r = l2 > 1.0f ? l2 : 1.0f;
    for (k = 0; k < 24; k++)
        r = 0.5f * (r + l2 / r);                    // sqrt(l2)
    n[0] = -dy / r;
    n[1] = dx / r;
}

static u32 cem_posture(u32 ent)
{
    u32 acc = W32(ent + 0xC);
    return acc ? W32(acc + 0x18) : 0;
}

// v2.3 (the user's bug 20): a passable platform (gamma's slab) made / grown with a fighter's feet in its thickness:
// his feet put on its top (he rides it, as on a pillar fired at his feet). Returns 1 when it carried someone.
CAVE2 static int cem_carry(float *n, const cem_tl *t)     // v3.3.6: t the box's tilt (0 upright)
{
    u32 tab, ents, cnt, i, ent, pm;
    int carried = 0;
    float fx, fy;
    if (!W32(FIGHTERS) || !(tab = W32(W32(FIGHTERS))))
        return 0;
    ents = W32(tab);
    cnt = W32(tab + 8);
    if (!ents || cnt > 8)
        return 0;
    for (i = 0; i < cnt; i++) {
        ent = ents + F_ENTRY * i;
        if (W8(ent + 0x1E) < 4 || !(pm = cem_posture(ent)))
            continue;
        fx = WF(pm + 0x10);
        fy = WF(pm + 0x14);
        if (t)
            tl_loc(t, &fx, &fy);                        // v3.3.6: in the box's own frame
        if (fx >= n[0] && fx <= n[2] && fy >= n[1] - RIDE && fy < n[3]) {
            tl_put(pm, t, fx, n[3] + 0.05f, 2);
            cem_count[4]++;
            carried = 1;
        }
    }
    return carried;
}

// the safety pass (v2.2: growth never stops for a fighter, the user's bug 8): n the box asked for, o the box now (live)
// or 0. A fighter on its top rides it (the game carries him on the moving top); one the box grows into (a side, the
// bottom, or a new box starting in him) is pushed out: onto the top when his feet are within PUSH_TOP of it, else out of
// the nearer side (or under a box growing down onto him). Returns 1 when it pushed someone.
CAVE2 static int cem_safety(float *n, const float *o, const cem_tl *t)    // v3.3.6: t the box's tilt (0 upright)
{
    u32 tab, ents, cnt, i, ent, pm;
    int pushed = 0;
    float fx, fy;
    if (!W32(FIGHTERS) || !(tab = W32(W32(FIGHTERS))))
        return 0;
    ents = W32(tab);
    cnt = W32(tab + 8);
    if (!ents || cnt > 8)
        return 0;
    for (i = 0; i < cnt; i++) {
        ent = ents + F_ENTRY * i;
        if (W8(ent + 0x1E) < 4 || !(pm = cem_posture(ent)))
            continue;
        fx = WF(pm + 0x10);
        fy = WF(pm + 0x14);
        if (t)
            tl_loc(t, &fx, &fy);                        // v3.3.6: in the box's own frame
        if (!(fx > n[0] - MX && fx < n[2] + MX && fy > n[1] - HEAD && fy < n[3] + 0.05f))
            continue;                                   // not where the new box is
        if (fx >= (o ? o[0] : n[0]) && fx <= (o ? o[2] : n[2]) && fy >= n[1] - RIDE) {
            // v2.3 / v2.4 (the user's bugs 20 / 24: ride it up, on the ground too): over the block's footprint (as it
            // was: one its side grows into is pushed instead), his feet
            // anywhere from its base up to its top: carried on the top as it grows, every frame (a grounded fighter is
            // put back on the stage floor by the game each frame: v2.3 then saw him inside and pushed him aside)
            // v3.3.1 (cem11; the user: "the pillar still leaves him airborne until doing an action"): only feet under
            // the top are lifted. cem10 lifted feet up to 0.05 above it too: anyone standing on it (the game keeps
            // feet 0.01 above a floor) was lifted 0.04 off it every frame of the block's life, so an airborne one
            // never landed (a fall pose on the top until he jumped)
            if (fy < n[3] - 0.02f) {
                tl_put(pm, t, fx, n[3] + 0.05f, 2);
                cem_count[4]++;
                pushed = 1;
            }
            continue;
        }
        if (fy >= n[3] - 0.5f)
            continue;                                   // beside it, above its top: untouched
        // v3.3.2 (cem12; the user's clip: his wall run up a standing pillar): beside a live box whose side by him
        // didn't move this frame, untouched. cem11 put anyone within MX of a side MX out of it every frame of the
        // box's life, growing or not: the wall run (his feet on the side, set every frame by his MSC) was put 4
        // off the face every frame, and anyone standing against a pillar was shoved 4 away
        if (o && ((fx > o[2] && n[2] <= o[2]) || (fx < o[0] && n[0] >= o[0])))
            continue;
        if (o && n[1] < o[1] && fy <= o[1] && !(fx > o[0] && fx < o[2] && fy > o[1])) {
            tl_put(pm, t, fx, n[1] - HEAD - 0.1f, 2);   // the bottom grows down onto him: under it
        } else if (fx >= n[0] && fx <= n[2] && n[3] - fy <= PUSH_TOP) {
            tl_put(pm, t, fx, n[3] + 0.1f, 2);          // inside, near the top: onto it (then carried)
        } else if (fx - n[0] < n[2] - fx) {
            tl_put(pm, t, n[0] - MX, fy, 1);            // beside it / inside lower down: out of the nearer side
        } else {
            tl_put(pm, t, n[2] + MX, fy, 1);
        }
        cem_count[5]++;
        pushed = 1;
    }
    return pushed;
}

// v3.3.1 (cem11, the user: "cement made under Cementoss: he and opponents don't move up them", "on the floor the stairs
// don't take him off the ground he was on"). A grounded fighter's GroundCollisionObject (GroundModule [acc +0x2C] +0x18)
// keeps the floor line it stands on in its ground contact slot (+0x30 the line, +0x34 / +0x38 the contact point; slot k
// of 8 at +0x10 k is touch bit 1 << k: get_ground_normal 0x02D64ABC reads slot 3 for mask 8; +0x238 1 / 3 grounded,
// 2 airborne: set_correct 0x02C3645C), and its collision step (0x02D62E84, from the ground manager's object pass
// 0x02D4996C) keeps it on that line, only following that line's own ground: a new box's top appearing at / around his
// feet, or a ramp from his feet, is never stepped onto, so moving his posture onto it (cem_safety / cem_carry) was
// undone every frame. Read and run on the game's own step (cementoss_cave_test.py "grounded"): with his contact line
// set to the new line (and his collision position onto it) the step keeps him on it from then on, and its vertex moves
// carry him (the same carry as anyone who landed on it).
static u32 cem_gco(u32 ent)
{
    u32 acc = W32(ent + 0xC), gm;
    if (!acc || !(gm = W32(acc + 0x2C)))
        return 0;
    return W32(gm + 0x18);
}

// the line's height at x (its current vertices; x past an end: that end's), 0 if it is vertical
static int cem_line_y(u32 line, float x, float *y)
{
    u32 a = W32(line + 0x40), b = W32(line + 0x44);
    float x0, y0, x1, y1;
    if (!a || !b)
        return 0;
    x0 = WF(a + 8); y0 = WF(a + 0xC); x1 = WF(b + 8); y1 = WF(b + 0xC);
    if (x1 < x0) {
        float t = x0; x0 = x1; x1 = t;
        t = y0; y0 = y1; y1 = t;
    }
    if (x1 - x0 < 0.1f)
        return 0;
    x = x < x0 ? x0 : x > x1 ? x1 : x;
    *y = y0 + (y1 - y0) * (x - x0) / (x1 - x0);
    return 1;
}

// the table entry whose ground has this line (0: not cement)
static cem_ent *cem_of_line(u32 line)
{
    u32 g = W32(line + 8);
    int i;
    for (i = 0; i < CEM_N; i++)
        if (cem_tab[i].wm && cem_tab[i].handle && cem_tab[i].ground == g)
            return &cem_tab[i];
    return 0;
}

// every grounded fighter whose feet are on / in the new surface (x in [x0, x1], his feet from lo to hi relative to the
// line's height at his x, and not already at that height) is put on its line. Between two ramps (his stairs: new
// descending stairs built from his feet on the old ones) only the newer one takes a fighter from the older, at its
// foot as well (the same height there), and never the other way.
// v3.4.4 (cem17; the user: "opponents next to Cementoss don't get moved up the stairs if they are on the ground",
// then "Please make the grounded up special change also apply to airborne opponents"): a ramp's line reaches a fighter
// standing ahead of the stairs' foot at its full height there as its head passes (the line extends, it doesn't rise),
// 0.84 x his distance over his feet: cem11's 3 under the line took only those within 3.6 of the foot. A ramp now takes
// grounded fighters whose feet are anywhere in its steps (RAMP_DEPTH under the line: the steps' slab, 6.5 thick at
// 40 degrees), and an airborne one whose feet are strictly inside a step (from RAMP_DEPTH under the line to 0.02 under
// it, his x within the built part: no margin past its ends, so one walking / falling off its head is left alone) is
// put on its tread (0.05 over the line: he lands on it on the game's next step); feet on or above the line are never
// moved (he lands on it himself). Boxes keep their range (their callers' lo)
#define RAMP_DEPTH 8.5f
static int cem_ground(cem_ent *e, float x0, float x1, float lo, float hi)
{
    u32 tab, ents, cnt, i, ent, pm, g, line, cur, st;
    cem_ent *ce;
    int n = 0;
    float px, gx, gy, ly, cy;
    if (!e->ground || !(line = W32(e->ground + 0x40)))
        return 0;
    if (e->kind != K_PASS && e->kind != K_RAMP && !(line = W32(line + 4)))
        return 0;                                       // a box's top: its second line (cem_verts)
    if (!W32(FIGHTERS) || !(tab = W32(W32(FIGHTERS))))
        return 0;
    ents = W32(tab);
    cnt = W32(tab + 8);
    if (!ents || cnt > 8)
        return 0;
    for (i = 0; i < cnt; i++) {
        ent = ents + F_ENTRY * i;
        if (W8(ent + 0x1E) < 4 || !(pm = cem_posture(ent)) || !(g = cem_gco(ent)))
            continue;
        st = W32(g + 0x238);
        cur = W32(g + 0x30);
        px = WF(pm + 0x10);
        if (st == 2 && e->kind == K_RAMP) {             // v3.4.4 (cem17): airborne, feet inside a step: onto its tread
            gy = WF(pm + 0x14);
            if (px > x0 + 0.5f && px < x1 - 0.5f && cem_line_y(line, px, &ly) && gy < ly - 0.02f &&
                gy >= ly - RAMP_DEPTH) {
                WF(pm + 0x14) = ly + 0.05f;
                cem_count[8]++;
                n++;
            }
            continue;
        }
        if ((st != 1 && st != 3) || !cur || cur == line)
            continue;                                   // airborne (he lands on it himself), or on it already
        gx = WF(g + 0x1D0);
        gy = WF(g + 0x1D4);                             // where the game has his feet (the posture may be moved)
        if (px < x0 || px > x1 || gx < x0 || gx > x1 || !cem_line_y(line, gx, &ly))
            continue;
        if (gy - ly < lo || gy - ly > hi)
            continue;
        ce = e->kind == K_RAMP ? cem_of_line(cur) : 0;
        if (ce && ce->kind == K_RAMP) {
            if (ce->born > e->born)
                continue;                               // he is on newer stairs: left there
        } else if (cem_line_y(cur, gx, &cy) && cy - ly < 0.2f && ly - cy < 0.2f) {
            continue;                                   // his own floor at that height (a joined / level surface)
        }
        W32(g + 0x30) = line;
        WF(g + 0x34) = gx;
        WF(g + 0x38) = ly;
        WF(g + 0x1D4) = ly + 0.05f;
        WF(pm + 0x14) = ly + 0.05f;
        cem_count[8]++;
        n++;
    }
    return n;
}

static void cem_drop(cem_ent *e)
{
    u32 mgr = W32(MGR_PTR);
    if (e->handle && mgr && cem_valid(e)) {
        G_REMOVE(mgr, &e->handle);
        cem_count[2]++;
    }
    if (e->handle && cem_live)
        cem_live--;
    e->handle = e->ground = 0;
    e->kind = 0;
}

static void cem_move(cem_ent *e, const float *b)
{
    float v[10];
    int n = cem_verts(e->kind, b, v), i;
    if (e->kind != K_RAMP)
        tl_verts(e, v, n);                              // v3.3.6: a tilted box turned about its pivot
    for (i = 0; i < n; i++)
        G_VMOVE(e->ground, i, &v[2 * i]);
    G_RECALC(e->ground);
}

// v3.1 (cem9): a ramp's belt. Each vertex first teleported to where it should be less the belt (along the line), then
// moved there: the line stays put, but its vertices' previous positions lie the belt behind the current ones, which is
// what a moving ground looks like to the fighters' ground correction (a vertex move copies current to previous; riders
// follow current - previous: the Parabeetle's, the pillars' carry). Everyone standing on it is carried the belt along
// it each frame, their own movement on top: a conveyor made of the game's own moving-ground carry.
static void cem_move_belt(cem_ent *e, const float *b)
{
    float v[4], w[2], d[2], n[2];
    int i;
    cem_verts(K_RAMP, b, v);
    cem_ramp_normal(v, n);                  // (-dy, dx) / len: the direction left to right is (n[1], -n[0])
    d[0] = n[1];
    d[1] = -n[0];
    if (b[2] < b[0]) {                      // the belt's + is toward (X1, Y1): right to left here
        d[0] = -d[0];
        d[1] = -d[1];
    }
    for (i = 0; i < 2; i++) {
        w[0] = v[2 * i] - d[0] * e->belt;
        w[1] = v[2 * i + 1] - d[1] * e->belt;
        G_VSET(e->ground, i, w);
        G_VMOVE(e->ground, i, &v[2 * i]);
    }
    G_RECALC(e->ground);
}

__attribute__((minsize)) static u32 cem_apply(cem_ent *e, u32 kind)
{
    u32 mgr = W32(MGR_PTR);
    float b[4], v[10], normals[8], pos2[2];
    u32 attrs[4], mats[4];
    int i, held = 0, nv, made = 0;
    e->seen = cem_frame;
    if (!mgr)
        return e->status = ST_NONE;
    if (e->handle && (!cem_valid(e) || e->kind != kind)) {
        if (!cem_valid(e)) {
            cem_count[7]++;
            if (cem_live)
                cem_live--;
            e->handle = e->ground = 0;
        } else {
            cem_drop(e);
        }
    }
    for (i = 0; i < 4; i++)
        b[i] = e->req[i];
    if (kind == K_RAMP)
        cem_ramp_len(b);
    else
        cem_norm(b);
    if (kind == K_SOLID)
        held = cem_safety(b, e->handle ? e->box : 0, tl_get(e));  // pushes (v2.2): the box is made / grown as asked
    else if (!e->handle)
        held = cem_carry(b, tl_get(e));                            // a platform / slab made at his feet carries him up: only as it
                                                        // is made (v2.4, bug 25: one who dropped into it isn't put back)
    if (kind != K_RAMP && (b[2] - b[0] < MIN_SIZE || b[3] - b[1] < MIN_SIZE)) {
        if (!e->handle)
            return e->status = ST_HELD;
        for (i = 0; i < 4; i++)
            b[i] = e->box[i];
    }
    if (!e->handle) {
        if ((int)cem_live >= CEM_MAX || !cem_room(mgr, kind, 1)) {
            cem_count[1]++;
            return e->status = ST_REFUSED;
        }
        nv = cem_verts(kind, b, v);
        pos2[0] = pos2[1] = 0.0f;
        if (kind == K_PASS) {
            normals[0] = 0.0f; normals[1] = 1.0f;
            attrs[0] = 0x2000;                          // drop-through
        } else if (kind == K_RAMP) {
            cem_ramp_normal(v, normals);                // v3.1: up, square to the slope
            attrs[0] = 0x800;                           // a floor (the solid box's top's), not drop-through
        } else {
            normals[0] = -1.0f; normals[1] = 0.0f; attrs[0] = 0x200;   // left side
            normals[2] = 0.0f; normals[3] = 1.0f; attrs[1] = kind == K_SLAB ? 0x800 | 0x2000 : 0x800;  // the top (a slab's
                                                                                                    // drop-through)
            normals[4] = 1.0f; normals[5] = 0.0f; attrs[2] = 0x100;    // right side
            normals[6] = 0.0f; normals[7] = -1.0f; attrs[3] = 0x400;   // the bottom
        }
        mats[0] = mats[1] = mats[2] = mats[3] = MAT_ROCK;
        tl_make(e, kind, v, nv, normals, attrs);        // v3.3.6: a tilted box turned about its pivot
        e->handle = G_CREATE(mgr, cem_layer(mgr, e->wm), v, nv, normals, pos2, attrs, mats, 0);
        if (!e->handle) {
            cem_count[1]++;
            return e->status = ST_REFUSED;
        }
        e->ground = W32(e->handle);
        e->kind = kind;
        e->born = ++cem_born;
        cem_live++;
        cem_count[0]++;
        made = 1;
    } else if (kind == K_RAMP && e->belt != 0.0f) {
        cem_move_belt(e, b);
    } else {
        cem_move(e, b);
    }
    for (i = 0; i < 4; i++)
        e->box[i] = b[i];
    // v3.3.1 (cem11): grounded fighters onto the new surface. A solid box (pillar, wall section): every frame, his feet
    // from its bottom - RIDE up to its top (the safety pass's riders); a slab / platform: as it is made (v2.4, bug 25:
    // one who dropped into it later isn't put back); a ramp (the stairs): every frame, his feet from 1.5 above its line
    // (descending stairs from his feet) to 3 below it (rising stairs from his feet), up to 0.5 past either end (made at
    // his feet: he may be a hair behind their foot). The answer stays as before: a fighter put on it isn't "held"
    if (kind == K_RAMP)                                 // v3.4.4 (cem17): its steps' depth (was 3)
        cem_ground(e, (b[0] < b[2] ? b[0] : b[2]) - 0.5f, (b[0] < b[2] ? b[2] : b[0]) + 0.5f, -RAMP_DEPTH, 1.5f);
    else if (kind == K_SOLID || made) {
        float x0 = b[0], x1 = b[2], lo = b[1] - b[3] - RIDE;
        tl_range(e, b, &x0, &x1, &lo);                  // v3.3.6: a tilted box's top line
        cem_ground(e, x0, x1, lo, 0.3f);
    }
    if (held)
        cem_count[4]++;
    return e->status = held ? ST_HELD : ST_LIVE;
}

// v3.3.1 (cem11; the user: "down air's bounce never happens when hitting an opponent with the sweetspot"): CEM_HITID,
// which of the object's hitbox ids hit a hurtbox, read straight from the game's hit logs (v3.3 told the sweetspot by
// its 14 frames of hitstop: not what the game gave in play). The AttackModule (accessor +0x50) +0x14 its entries
// (0x174 bytes, one per hitbox id; +0x18 their count), an entry's hit log [entry +0x130] (a ring: +4 the first node,
// a node +4 next, +0x23 what it hit: 1 a hurtbox, 2 a shield ...; the collision pass appends 0x02C10F40, a new Hitbox
// command on the id frees its records: gekkouga_clone_cave.py's burn reads the same). The sum of 2^id, ids 0 - 15
// (v3.4.5, cem18: the entries are per Part and the id is the record's: below)
#define AM_OF 0x50
#define AM_ENTS 0x14
#define AM_COUNT 0x18
#define AE_SIZE 0x174
#define AE_LOG 0x130
#define LOG_TYPE 0x23
// v3.4.5 (cem18; the user: "the down air bounce happens even when hitting the sourspot"): the entries are one per hitbox
// PART, not per id (a fighter's ids 0 - 9 share Part 0's entry unless their Hitbox command gives another Part: set_attack
// files a hitbox's records under its Part, and remaking ids that aren't out clears that Part's record). cem11 - cem17 took
// entry i as id i, so every down air hit (all its hitboxes Part 0) read 1 (id 0): the sourspot alone (ids 4 / 5: 48)
// never read as a multiple of 16 and bounced. A record (node) keeps the id of the hitbox that made it at +0x27: the sum
// of 2^id is now taken over every Part's log from those ids (a record's id & 15)
#define LOG_ID 0x27
#define AE_MAX 32
static int cem_inram(u32 a)
{
    return a >= 0x10000000u && a < 0x80000000u;
}

static u32 cem_hit_ids(u32 wm)
{
    u32 acc, am, ents, n, i, log, node, bits = 0;
    int k;
    if (!cem_acc_of || !(acc = ((acc_of_t)cem_acc_of)(wm)) || !cem_inram(am = W32(acc + AM_OF)))
        return 0;
    ents = W32(am + AM_ENTS);
    n = W32(am + AM_COUNT);
    if (!cem_inram(ents))
        return 0;
    if (n > AE_MAX)
        n = AE_MAX;
    for (i = 0; i < n; i++) {
        log = W32(ents + AE_SIZE * i + AE_LOG);
        if (!cem_inram(log))
            continue;
        node = W32(log + 4);
        for (k = 0; k < 64 && cem_inram(node) && node != log; k++, node = W32(node + 4))
            if (W8(node + LOG_TYPE) == 1)
                bits |= 1u << (W8(node + LOG_ID) & 15);     // v3.4.5 (cem18): the record's hitbox id
    }
    return bits;
}

// v3.3.2 (cem12; the user: "make it so side special's walls can't hit the same opponent multiple times in the same use"):
// hit groups. Every object of a group (CEM_HITGROUP 0x3E8 written each frame with the group's key: beta's sections, his
// player slot and the use's number) shares its hits: once one member's hit log holds a fighter (a hurtbox or shield
// record: node +0x18 its object id, +0x23 1 / 2), no other member's hitbox hits him. The game asks the attack entry's
// log before every hit (0x02C0F2D0 -> b 0x02C1118C (entry, the other container, object id, type): 1 = already hit,
// skip); cem_log_hook answers 1 for a group member's entry whose group holds that object. A group's victims are kept
// past its members' attack frames (each write of the key merges the member's log; a write of 0 merges, then leaves):
// a section standing (its 0-damage detector) or crumbled still counts its hit. Groups are freed when no member has
// written for HG_STALE frames
// v3.3.3.1 (cem13; the user: "Side special's wall doesn't hit opponents anymore"): only HURTBOX records (+0x23 1) make a
// victim, and only the hurtbox question (type 1) is answered. cem12 also took shield records (2): a section that met a
// shield (a CPU shields as the wall comes) made the whole use pass through that fighter for good, his body never hit by
// another section; a shield contact is the game's business again (each section's own log, as before cem12). Tested on
// the game's own pair pass 0x02C0F6F0 (cementoss_cave_test.py "hitgroup pass")
#define HG_M 24
#define HG_G 8
#define HG_V 8
#define HG_STALE 600
typedef struct { u32 am, key, seen; } hg_mem;
typedef struct { u32 key, seen, n, vic[HG_V]; } hg_grp;
static hg_mem hg_mems[HG_M];
static hg_grp hg_grps[HG_G];
static u32 hg_live;                                     // members written within the last 2 frames (a fast way out)

__attribute__((minsize)) static hg_grp *hg_group(u32 key, int make)
{
    int i, free_ = -1;
    for (i = 0; i < HG_G; i++) {
        if (hg_grps[i].key == key)
            return &hg_grps[i];
        if (free_ < 0 && (!hg_grps[i].key || cem_frame - hg_grps[i].seen > HG_STALE))
            free_ = i;
    }
    if (!make || free_ < 0)
        return 0;
    hg_grps[free_].key = key;
    hg_grps[free_].n = 0;
    hg_grps[free_].seen = cem_frame;
    return &hg_grps[free_];
}

static int hg_has(hg_grp *g, u32 obj)
{
    u32 i;
    for (i = 0; i < g->n && i < HG_V; i++)
        if (g->vic[i] == obj)
            return 1;
    return 0;
}

// a member's hit logs into its group's victims; with obj != 0: 1 if that object is among them
static int hg_scan(u32 am, hg_grp *g, u32 obj)
{
    u32 ents, n, i, log, node, o, t;
    int k, found = 0;
    if (!cem_inram(am) || !cem_inram(ents = W32(am + AM_ENTS)))
        return 0;
    n = W32(am + AM_COUNT);
    if (n > 16)
        n = 16;
    for (i = 0; i < n; i++) {
        log = W32(ents + AE_SIZE * i + AE_LOG);
        if (!cem_inram(log))
            continue;
        node = W32(log + 4);
        for (k = 0; k < 64 && cem_inram(node) && node != log; k++, node = W32(node + 4)) {
            t = W8(node + LOG_TYPE);
            if (t != 1)
                continue;                               // v3.3.3.1: a hurtbox hit only (a shield's isn't a hit)
            o = W32(node + 0x18);
            if (obj && o == obj)
                found = 1;
            if (g && !hg_has(g, o) && g->n < HG_V)
                g->vic[g->n++] = o;
        }
    }
    return found;
}

__attribute__((minsize)) static void hg_write(u32 wm, u32 key)
{
    u32 acc, am;
    hg_grp *g;
    int i, free_ = -1;
    if (!cem_acc_of || !(acc = ((acc_of_t)cem_acc_of)(wm)) || !cem_inram(am = W32(acc + AM_OF)))
        return;
    for (i = 0; i < HG_M; i++) {
        if (hg_mems[i].am == am)
            break;
        if (free_ < 0 && (!hg_mems[i].am || cem_frame - hg_mems[i].seen > 2))
            free_ = i;
    }
    if (i == HG_M) {
        if (!key || free_ < 0)
            return;
        i = free_;
        hg_mems[i].am = am;
        hg_mems[i].key = 0;
    }
    if (hg_mems[i].key && (g = hg_group(hg_mems[i].key, 0)) != 0)
        hg_scan(am, g, 0);                              // its hits so far into its group (also as it leaves / moves)
    if (!key) {
        hg_mems[i].am = hg_mems[i].key = 0;
        return;
    }
    g = hg_group(key, 1);
    if (!g)
        return;
    g->seen = cem_frame;
    hg_mems[i].key = key;
    hg_mems[i].seen = cem_frame;
    hg_scan(am, g, 0);
    hg_live = cem_frame + 1;
}

// from cem_log_hook: 1 when this attack entry belongs to a group member and its group has hit the object
int cem_hg_blocked(u32 entry, u32 obj, u32 type)
{
    u32 am, ents, n;
    hg_grp *g;
    int i, j;
    if (!hg_live || cem_frame + 1 - hg_live > 2 || type != 1)
        return 0;                                       // v3.3.3.1: the body only (a shield: the game's own search)
    for (i = 0; i < HG_M; i++) {
        am = hg_mems[i].am;
        if (!am || !hg_mems[i].key || cem_frame - hg_mems[i].seen > 2)
            continue;
        ents = W32(am + AM_ENTS);
        n = W32(am + AM_COUNT);
        if (entry < ents || n > 64 || entry >= ents + AE_SIZE * n)
            continue;
        g = hg_group(hg_mems[i].key, 0);
        if (!g)
            return 0;
        if (hg_has(g, obj))
            return 1;
        for (j = 0; j < HG_M; j++)                      // a hit this frame by another member (the same collision pass)
            if (j != i && hg_mems[j].am && hg_mems[j].key == g->key && cem_frame - hg_mems[j].seen <= 2 &&
                hg_scan(hg_mems[j].am, g, obj))
                return 1;
        return 0;
    }
    return 0;
}


// ============================================================================ v3.3.4 (cem14): blocks hit by attacks
// The user: "It seems like the cement blocks aren't breakable to opponents" (v2.4 - v3.3.3 guessed an opponent's attack
// from his status and place: cemslab's cm_opp_attacks). Now the game's own attack collision: the battle step's pair
// pass (0x02FF5118: bl 0x02C117F4, r3 the collision manager [0x10338CB0]) is hooked, and before it every container in
// the manager's attack list (list 0: mgr +4 begin / +8 end, refilled every frame by the objects' updates after the
// frame start's 0x02C118C4 empties them; a container is its AttackModule + 8: +0x14 its type 0, +0x18 the object id,
// +0x20 its team object) is tested against every live block: each hitbox ([AM +0x40] + id x 0x84, AM +0x3C of them;
// +0x6C on, +0x68 its collision node, +0x18 its damage, +0x74 its Part) whose node is on (+0x3C) and whose box (node
// +0x18 - +0x24: x0 y0 x1 y1, the game's own swept box the pair pass culls with; a round hitbox's box is square: its
// circle against the block) meets the block's box (a ramp, his stairs: the band STAIR_DEPTH under its line). Once a
// hitbox Part a block (the Part's hitboxes share one hit log in the game: a move's sweet / sour spots hit once): the
// pair (block, AttackModule, Part) is logged while any hitbox of that Part stays out, so a new attack after it hits
// again. Whose: an attack of the block's owner himself (the attack container's object = his hurt container's, his
// HitModule [acc +0x58] + 8) is his own (CEM_DMG_OWN: his MSC's x 2); else the game's own team / owner test 0x02C0F180
// (the one the pair pass asks before an attack meets a fighter's hurtbox) against his hurt container: an attack the
// game wouldn't let hit HIM (a teammate's with friendly fire off, his own projectiles, items and blocks) doesn't hurt
// his blocks either; the rest is CEM_DMG. The block takes no hit record, so nothing in the game sees a hit on it (a
// hit on a block is never a hit on him, and the attacker has no hitlag)
#define COL_MGR 0x10338CB0u
#define TEAM_TEST 0x02C0F180u
typedef u32 (*team_t)(u32 a, u32 b);
#define CON_TYPE 0x14
#define CON_OBJ 0x18
#define HB_COUNT 0x3C
#define HB_DATA 0x40
#define HB_SIZE 0x84
#define HB_DMG 0x18
#define HB_NODE 0x68
#define HB_ON 0x6C
#define HB_PART 0x74
#define ND_BOX 0x18
#define ND_ON 0x3C
#define HL_N 24
static const float STAIR_DEPTH = 6.0f;  // the stairs' steps under their line (cementoss_build.py stairs_polys: 5.2)
typedef struct { u32 am; u16 seen; u8 blk, part; } cem_hl;     // seen: cem_frame's low 16 bits
static cem_hl cem_hls[HL_N];
// counters 9 hits taken (others'), 10 own hits, 11 skipped (the team test)

__attribute__((minsize, noinline)) static float cem_clamp(float v, float lo, float hi)
{
    return v < lo ? lo : v > hi ? hi : v;
}

// the hitbox's box nb (x0 y0 x1 y1) against block e: 1 (and the hit point) if they meet
// v3.3.6: a tilted block in its own frame (the hitbox's centre turned back, its box the turned box's bounds there)
CAVE2 static int cem_hit_box(cem_ent *e, const float *nb_, float *hx, float *hy)
{
    const float *b = e->box;
    cem_tl *t = e->kind == K_RAMP ? 0 : tl_get(e);
    float cx = 0.5f * (nb_[0] + nb_[2]), cy = 0.5f * (nb_[1] + nb_[3]), rx = 0.5f * (nb_[2] - nb_[0]);
    float ry = 0.5f * (nb_[3] - nb_[1]), x0, x1, y0, y1, px, py, dx, dy, r, ly, nbl[4];
    const float *nb = nb_;
    if (t) {
        float ac = t->c < 0.0f ? -t->c : t->c, as = t->s < 0.0f ? -t->s : t->s, qx = ac * rx + as * ry;
        float qy = as * rx + ac * ry;
        r = 0.5f * (rx + ry);
        if (rx - ry < 0.05f * r && ry - rx < 0.05f * r)
            qx = qy = r;                                // a round one stays round
        tl_loc(t, &cx, &cy);
        rx = qx;
        ry = qy;
        nbl[0] = cx - rx; nbl[1] = cy - ry; nbl[2] = cx + rx; nbl[3] = cy + ry;
        nb = nbl;
    }
    if (e->kind == K_RAMP) {
        int sw = b[2] < b[0];
        x0 = sw ? b[2] : b[0]; y0 = sw ? b[3] : b[1];
        x1 = sw ? b[0] : b[2]; y1 = sw ? b[1] : b[3];
        if (nb[2] < x0 || nb[0] > x1)
            return 0;
        px = cem_clamp(cx, x0, x1);
        ly = x1 - x0 < 0.1f ? (y0 > y1 ? y0 : y1) : y0 + (y1 - y0) * (px - x0) / (x1 - x0);
        if (nb[1] > ly + 0.5f || nb[3] < ly - STAIR_DEPTH)
            return 0;
        *hx = px;
        *hy = cem_clamp(cy, ly - STAIR_DEPTH, ly);
        return 1;
    }
    if (nb[2] < b[0] || nb[0] > b[2] || nb[3] < b[1] || nb[1] > b[3])
        return 0;
    px = cem_clamp(cx, b[0], b[2]);
    py = cem_clamp(cy, b[1], b[3]);
    r = 0.5f * (rx + ry);
    if (rx - ry < 0.05f * r && ry - rx < 0.05f * r) {   // a round hitbox (a sphere: a square box): its circle
        dx = cx - px;
        dy = cy - py;
        if (dx * dx + dy * dy > r * r)
            return 0;
    }
    *hx = px;
    *hy = py;
    if (t)
        tl_wld(t, hx, hy);
    return 1;
}

__attribute__((minsize, noinline)) static int cem_hl_find(u32 am, u32 part, int blk)
{
    int i;
    for (i = 0; i < HL_N; i++)
        if (cem_hls[i].am == am && cem_hls[i].part == part && cem_hls[i].blk == blk)
            return i;
    return -1;
}

// a Part still out this frame: its logs kept
__attribute__((minsize, noinline)) static void cem_hl_seen(u32 am, u32 part)
{
    int i;
    for (i = 0; i < HL_N; i++)
        if (cem_hls[i].am == am && cem_hls[i].part == part)
            cem_hls[i].seen = (u16)cem_frame;
}

__attribute__((minsize, noinline)) static int cem_hl_add(u32 am, u32 part, int blk)
{
    int i;
    for (i = 0; i < HL_N; i++)
        if (!cem_hls[i].am) {
            cem_hls[i].am = am;
            cem_hls[i].part = (u8)part;
            cem_hls[i].blk = (u8)blk;
            cem_hls[i].seen = (u16)cem_frame;
            return 1;
        }
    return 0;                                           // full: not taken (never a hit every frame)
}

__attribute__((minsize, noinline)) static void cem_hl_age(void)
{
    int i;
    for (i = 0; i < HL_N; i++)
        if (cem_hls[i].am && cem_hls[i].seen != (u16)cem_frame)
            cem_hls[i].am = 0;
}

// the hurt container of the fighter in player slot slot1 - 1 (its HitModule + 8), 0 if none / not live
__attribute__((minsize, noinline)) static u32 cem_owner_hurt(u32 slot1)
{
    u32 tab, ents, cnt, ent, acc, hm;
    if (!slot1 || !W32(FIGHTERS) || !(tab = W32(W32(FIGHTERS))))
        return 0;
    ents = W32(tab);
    cnt = W32(tab + 8);
    if (!ents || cnt > 8 || slot1 > cnt)
        return 0;
    ent = ents + F_ENTRY * (slot1 - 1);
    if (W8(ent + 0x1E) < 4 || !cem_inram(acc = W32(ent + 0xC)) || !cem_inram(hm = W32(acc + 0x58)))
        return 0;
    return hm + 8;
}

__attribute__((minsize, noinline)) static void cem_credit(int k, u32 cont, float dmg, float hx, float hy)
{
    cem_x *x = &cem_xt[k];
    u32 hurt = cem_owner_hurt(x->owner);
    if (hurt && W32(cont + CON_OBJ) == W32(hurt + CON_OBJ)) {
        x->own += dmg;
        cem_count[10]++;
    } else if (hurt && ((team_t)TEAM_TEST)(cont, hurt)) {
        cem_count[11]++;
        return;                                         // not one the game would let hit him
    } else {
        x->dmg += dmg;
        cem_count[9]++;
    }
    cem_hit_pt[0] = hx;
    cem_hit_pt[1] = hy;
}

__attribute__((minsize, noinline)) void cem_hitpass(u32 mgr)
{
    u32 *p, *end, cont, am, data, n, i, h, node, part;
    int k, j, any = 0;
    float nb[4], dmg, hx, hy;
    for (k = 0; k < CEM_N; k++)
        if (cem_tab[k].wm && cem_tab[k].handle && cem_tab[k].kind != K_PASS)
            any = 1;
    if (!any) {
        cem_hl_age();
        return;
    }
    if (!cem_inram(mgr))
        return;
    p = (u32 *)W32(mgr + 4);
    end = (u32 *)W32(mgr + 8);
    if (!cem_inram((u32)p) || end < p || end - p > 512)
        return;
    for (; p < end; p++) {
        cont = *p;
        if (!cem_inram(cont) || W32(cont + CON_TYPE) != 0)
            continue;
        am = cont - 8;
        data = W32(am + HB_DATA);
        n = W32(am + HB_COUNT);
        if (!cem_inram(data) || n > 16)
            continue;
        for (i = 0; i < n; i++) {
            h = data + HB_SIZE * i;
            if (!W32(h + HB_ON) || !cem_inram(node = W32(h + HB_NODE)) || !W8(node + ND_ON))
                continue;
            dmg = WF(h + HB_DMG);
            if (!(dmg > 0.0f && dmg < 1000.0f))
                continue;                               // a windbox / a 0-damage detector, or not a number
            part = W32(h + HB_PART) & 0xFF;
            for (j = 0; j < 4; j++)
                nb[j] = WF(node + ND_BOX + 4 * j);
            if (!(nb[0] <= nb[2] && nb[1] <= nb[3] && nb[2] - nb[0] < 2000.0f && nb[3] - nb[1] < 2000.0f))
                continue;
            cem_hl_seen(am, part);
            for (k = 0; k < CEM_N; k++) {
                cem_ent *e = &cem_tab[k];
                if (!e->wm || !e->handle || e->kind == K_PASS || !cem_hit_box(e, nb, &hx, &hy))
                    continue;
                if (cem_hl_find(am, part, k) >= 0 || !cem_hl_add(am, part, k))
                    continue;
                cem_credit(k, cont, dmg, hx, hy);
            }
        }
    }
    cem_hl_age();
}

// ------------------------------------------------------------------- v3.3.4 (cem14): a ball's sweep, a block's place
// The user: "throwing a pillar projectile into a pillar while another one is forming results in a 2nd pillar being made
// inside of the first one". A ball whose step starts inside a box that grew over it meets nothing (the game's line test
// meets lines from their front only: the box's faces look out), and its pillar was made on the floor under the other
// one. CEM_SWEEP: the ball's step (X0, Y0) -> (X1, Y1) against every live solid box / slab: the first face it crosses
// in, or, from inside one, the face it came in through (back along its step); a slab's drop-through top only when
// asked (3: falling). Read: 0 none, 10 + the kind (LINE_KIND's: 1 floor, 2 wall, 3 ceiling); then X0 / Y0 read the
// point, X1 the face's normal X, Y1 the fraction of the step. The ball's entry is freed after (its CEM_OP 0).
// v3.3.6: a tilted box in its own frame (the step turned back about its pivot; the point, its normal and its kind
// turned out again: the kind as Line_Test gives it, from the normal's Y: 1 floor 0.6 up, 3 ceiling -0.6 down)
CAVE2 static u32 cem_sweep(cem_ent *self, u32 mode)
{
    float q0x = self->req[0], q0y = self->req[1], qdx = self->req[2] - q0x, qdy = self->req[3] - q0y;
    float p0x, p0y, dx, dy;
    float best = 2.0f, bx = 0.0f, by = 0.0f, bn = 0.0f, t, to, t1, t2, tx0, tx1, ty0, ty1;
    u32 bk = 0;
    int i, fx;
    const float BIG = 1.0e9f;
    if (qdx == 0.0f && qdy == 0.0f)
        return 0;
    for (i = 0; i < CEM_N; i++) {
        cem_ent *e = &cem_tab[i];
        const float *b = e->box;
        cem_tl *tl;
        if (e == self || !e->wm || !e->handle || (e->kind != K_SOLID && e->kind != K_SLAB))
            continue;
        p0x = q0x; p0y = q0y; dx = qdx; dy = qdy;
        if ((tl = tl_get(e)) != 0) {
            float ex = q0x + qdx, ey = q0y + qdy;
            tl_loc(tl, &p0x, &p0y);
            tl_loc(tl, &ex, &ey);
            dx = ex - p0x;
            dy = ey - p0y;
        }
        // the step's line through the box (its slabs): in at t (its last face crossed in), out at to; a start inside
        // the box has t < 0: the face it came in through, back along the step
        tx0 = -BIG; tx1 = BIG; ty0 = -BIG; ty1 = BIG;
        if (dx != 0.0f) {
            t1 = (b[0] - p0x) / dx; t2 = (b[2] - p0x) / dx;
            tx0 = t1 < t2 ? t1 : t2; tx1 = t1 < t2 ? t2 : t1;
        } else if (p0x <= b[0] || p0x >= b[2]) {
            continue;
        }
        if (dy != 0.0f) {
            t1 = (b[1] - p0y) / dy; t2 = (b[3] - p0y) / dy;
            ty0 = t1 < t2 ? t1 : t2; ty1 = t1 < t2 ? t2 : t1;
        } else if (p0y <= b[1] || p0y >= b[3]) {
            continue;
        }
        t = tx0 > ty0 ? tx0 : ty0;
        to = tx1 < ty1 ? tx1 : ty1;
        if (t > to || t > 1.0f || to <= 0.0f)
            continue;
        fx = tx0 > ty0 ? (dx > 0.0f ? 0 : 1) : (dy > 0.0f ? 2 : 3);    // left, right, bottom, top
        if (fx == 3 && e->kind == K_SLAB && !(mode & 2))
            continue;                                   // a slab's top: drop-through (met falling only)
        if ((t < 0.0f ? 0.0f : t) < best) {
            best = t < 0.0f ? 0.0f : t;
            bx = cem_clamp(p0x + t * dx, b[0], b[2]);
            by = cem_clamp(p0y + t * dy, b[1], b[3]);
            bn = fx == 0 ? -1.0f : fx == 1 ? 1.0f : 0.0f;
            bk = fx == 3 ? 1 : fx == 2 ? 3 : 2;
            if (tl) {                                   // v3.3.6: out of its frame
                float nx = bn, ny = fx == 3 ? 1.0f : fx == 2 ? -1.0f : 0.0f;
                tl_wld(tl, &bx, &by);
                tl_dir(tl, &nx, &ny);
                bn = nx;
                bk = ny >= 0.6f ? 1 : ny <= -0.6f ? 3 : 2;
            }
        }
    }
    if (best > 1.0f)
        return 0;
    self->box[0] = bx;
    self->box[1] = by;
    self->box[2] = bn;
    self->box[3] = best;
    return 10 + bk;
}

// CEM_FINAL (write the family: 0 none): the box written (X0 - Y1) is this block's full size (where it will stand
// grown), kept while its entry lives. CEM_PLACE (write g + 8 x k): the box written is the block's full size as it would
// be made; g its base (1 its left side on the surface, growing +X; 2 its right side, -X; 3 its bottom, +Y; 4 its top,
// -Y; 0 / 5 its middle), k the way its ball flew (1 - 16: (k - 1) x 22.5 - 180 degrees; 0 none). While it overlaps
// another block's full size (not of its family; 0.25 of slack), it is moved out of that block through the face its
// ball came from (back along k from its base's middle: the face of the other block it crosses first going back; with
// no k, the face its growth points to: +X / -X / +Y / -Y, its middle up), its far side on that face; 6 moves at most.
// Read: 1 placed as it was, 2 moved (X0 - Y1 read the moved box while it has no collision yet), 3 refused (it would
// still overlap: the block isn't made), 0 no entry. The box placed is its full size from then on
static const float DIR16[16][2] = {
    {-1.0f, 0.0f}, {-0.9239f, -0.3827f}, {-0.7071f, -0.7071f}, {-0.3827f, -0.9239f}, {0.0f, -1.0f},
    {0.3827f, -0.9239f}, {0.7071f, -0.7071f}, {0.9239f, -0.3827f}, {1.0f, 0.0f}, {0.9239f, 0.3827f},
    {0.7071f, 0.7071f}, {0.3827f, 0.9239f}, {0.0f, 1.0f}, {-0.3827f, 0.9239f}, {-0.7071f, 0.7071f},
    {-0.9239f, 0.3827f}};
static const float PLACE_TOL = 0.25f;

static s16 cem_q(float v)                     // to eighths of a unit, rounded
{
    return (s16)(v * 8.0f + (v < 0.0f ? -0.5f : 0.5f));
}

static void cem_fin(int i, float *f)
{
    int k;
    for (k = 0; k < 4; k++)
        f[k] = (float)cem_xt[i].fin[k] * 0.125f;
}

// v3.3.6: a box's 4 world corners (its tilt about its pivot) and its 2 axes
CAVE2 static void tl_corners(const cem_tl *t, const float *b, float *q, float *ax)
{
    int k;
    q[0] = b[0]; q[1] = b[1]; q[2] = b[2]; q[3] = b[1]; q[4] = b[2]; q[5] = b[3]; q[6] = b[0]; q[7] = b[3];
    ax[0] = 1.0f; ax[1] = 0.0f; ax[2] = 0.0f; ax[3] = 1.0f;
    if (!t)
        return;
    for (k = 0; k < 4; k++)
        tl_wld(t, &q[2 * k], &q[2 * k + 1]);
    ax[0] = t->c; ax[1] = t->s; ax[2] = -t->s; ax[3] = t->c;
}

CAVE2 static void tl_span(const float *q, float ax, float ay, float *lo, float *hi)
{
    int k;
    float d;
    *lo = *hi = q[0] * ax + q[1] * ay;
    for (k = 1; k < 4; k++) {
        d = q[2 * k] * ax + q[2 * k + 1] * ay;
        if (d < *lo)
            *lo = d;
        if (d > *hi)
            *hi = d;
    }
}

// two boxes (corners qa / qb, axes aa / ab) overlap by more than PLACE_TOL along each of the 4 axes (the separating
// axis test: an upright pair's is cem14's own test); with u: the move along u that brings a's far side onto b's face
// on the first axis to part them (BIG: none)
CAVE2 static float tl_sat(const float *qa, const float *aa, const float *qb, const float *ab, float ux, float uy, int *ov)
{
    int k;
    float x, y, a0, a1, b0, b1, du, tk, best = 1.0e9f;
    *ov = 1;
    for (k = 0; k < 4; k++) {
        x = k < 2 ? aa[2 * k] : ab[2 * k - 4];
        y = k < 2 ? aa[2 * k + 1] : ab[2 * k - 3];
        tl_span(qa, x, y, &a0, &a1);
        tl_span(qb, x, y, &b0, &b1);
        if (!(a0 < b1 - PLACE_TOL && a1 > b0 + PLACE_TOL))
            *ov = 0;
        du = ux * x + uy * y;
        if (du > 1.0e-4f || du < -1.0e-4f) {
            tk = du > 0.0f ? (b1 - a0) / du : (b0 - a1) / du;
            if (tk < best)
                best = tk;
        }
    }
    return best;
}

__attribute__((minsize, noinline)) static int cem_overlap_fin(int self, const float *n)
{
    int i;
    u32 fam = cem_xt[self].fam;
    float f[4];
    for (i = 0; i < CEM_N; i++) {
        if (i == self || !cem_tab[i].wm || !cem_xt[i].has_fin || (fam && cem_xt[i].fam == fam))
            continue;
        cem_fin(i, f);
        if (cem_tlt[self].on || cem_tlt[i].on) {        // v3.3.6: a tilted one: the separating axis test
            float qa[8], aa[4], qb[8], ab[4];
            int ov;
            tl_corners(cem_tlt[self].on ? &cem_tlt[self] : 0, n, qa, aa);
            tl_corners(&cem_tlt[i], f, qb, ab);
            tl_sat(qa, aa, qb, ab, 0.0f, 0.0f, &ov);
            if (ov)
                return i;
            continue;
        }
        if (n[0] < f[2] - PLACE_TOL && n[2] > f[0] + PLACE_TOL && n[1] < f[3] - PLACE_TOL && n[3] > f[1] + PLACE_TOL)
            return i;
    }
    return -1;
}

// v3.3.6: either block tilted: moved along u (back along its ball's way; with none, along its turned growth) until its
// far side is on the other's face (the first axis that parts them); the local box and the pivot move alike
CAVE2 static int tl_place_move(int k, int o, float *n, u32 g, u32 w)
{
    cem_tl *ts = cem_tlt[k].on ? &cem_tlt[k] : 0;
    float qa[8], aa[4], qb[8], ab[4], f[4], ux, uy, tm;
    int ov;
    if (w >= 1 && w <= 16) {
        ux = -DIR16[w - 1][0];
        uy = -DIR16[w - 1][1];
    } else {
        ux = g == 1 ? 1.0f : g == 2 ? -1.0f : 0.0f;
        uy = g == 4 ? -1.0f : g == 1 || g == 2 ? 0.0f : 1.0f;
        if (ts)
            tl_dir(ts, &ux, &uy);
    }
    cem_fin(o, f);
    tl_corners(ts, n, qa, aa);
    tl_corners(&cem_tlt[o], f, qb, ab);
    tm = tl_sat(qa, aa, qb, ab, ux, uy, &ov);
    if (tm > 1.0e8f || tm < 0.0f)
        return 0;
    n[0] += tm * ux; n[2] += tm * ux;
    n[1] += tm * uy; n[3] += tm * uy;
    if (ts) {
        ts->px += tm * ux;
        ts->py += tm * uy;
    }
    return 1;
}

__attribute__((minsize, noinline)) static u32 cem_place(cem_ent *self, u32 code)
{
    int k = self - cem_tab, it, o, face;
    u32 g = code % 8, w = code / 8;
    float n[4], px, py, dx = 0.0f, dy = 0.0f, sx, sy, sh;
    const float BIG = 1.0e9f;
    int moved = 0;
    for (it = 0; it < 4; it++)
        n[it] = self->req[it];
    cem_norm(n);
    if (w >= 1 && w <= 16) {
        dx = DIR16[w - 1][0];
        dy = DIR16[w - 1][1];
    }
    for (it = 0; it < 6; it++) {
        float f[4];
        if ((o = cem_overlap_fin(k, n)) < 0)
            break;
        if (cem_tlt[k].on || cem_tlt[o].on) {          // v3.3.6
            if (!tl_place_move(k, o, n, g, w))
                break;
            moved = 1;
            continue;
        }
        cem_fin(o, f);
        if (dx != 0.0f || dy != 0.0f) {
            px = g == 1 ? n[0] : g == 2 ? n[2] : 0.5f * (n[0] + n[2]);
            py = g == 3 ? n[1] : g == 4 ? n[3] : 0.5f * (n[1] + n[3]);
            // back along the ball's way from its base: the other block's face it crosses first (one it is already
            // past on that side: that one)
            sx = dx > 0.0f ? (px - f[0]) / dx : dx < 0.0f ? (px - f[2]) / dx : BIG;
            sy = dy > 0.0f ? (py - f[1]) / dy : dy < 0.0f ? (py - f[3]) / dy : BIG;
            if (sx <= sy)
                face = dx > 0.0f ? 0 : 1;               // its left / right face
            else
                face = dy > 0.0f ? 2 : 3;               // its bottom / top
        } else {
            face = g == 1 ? 1 : g == 2 ? 0 : g == 4 ? 2 : 3;
        }
        if (face == 0) { sh = f[0] - n[2]; n[0] += sh; n[2] += sh; }
        else if (face == 1) { sh = f[2] - n[0]; n[0] += sh; n[2] += sh; }
        else if (face == 2) { sh = f[1] - n[3]; n[1] += sh; n[3] += sh; }
        else { sh = f[3] - n[1]; n[1] += sh; n[3] += sh; }
        moved = 1;
    }
    if (cem_overlap_fin(k, n) >= 0) {
        cem_count[1]++;
        return 3;
    }
    for (it = 0; it < 4; it++) {
        cem_xt[k].fin[it] = cem_q(n[it]);
        if (!self->handle)
            self->box[it] = n[it];
    }
    cem_xt[k].has_fin = 1;
    return moved ? 2 : 1;
}

__attribute__((minsize, noinline)) static float cem_var_x(u32 wm, u32 idx, u32 write, float val)
{
    cem_ent *e;
    float r;
    cem_x *x;
    e = cem_find(wm, write != 0 && idx != 0x3EA && idx != 0x3EB && idx != 0x3EC);
    if (!e)
        return 0.0f;
    x = &cem_xt[e - cem_tab];
    if (write)
        e->seen = cem_frame;
    if (idx == 0x3E9) {                             // CEM_DMG: write his slot; read others' damage (then 0)
        if (write) {
            x->owner = val >= 0.0f && val < 8.0f ? (u8)((u32)(val + 0.5f) + 1) : 0;
            return val;
        }
        r = x->dmg;
        x->dmg = 0.0f;
        return r;
    }
    if (idx == 0x3EA) {                             // CEM_DMG_OWN: read his own attacks' damage (then 0)
        r = x->own;
        x->own = 0.0f;
        return r;
    }
    if (idx == 0x3EB || idx == 0x3EC)
        return cem_hit_pt[idx - 0x3EB];                 // CEM_HIT_X / CEM_HIT_Y: the latest hit's point
    if (idx == 0x3ED) {                             // CEM_FINAL: write the family; the box written is its full size
        if (write) {
            float b[4];
            int i;
            for (i = 0; i < 4; i++)
                b[i] = e->req[i];
            cem_norm(b);
            for (i = 0; i < 4; i++)
                x->fin[i] = cem_q(b[i]);
            x->fam = val > 0.5f ? (u8)(u32)(val + 0.5f) : 0;
            x->has_fin = 1;
            return val;
        }
        return (float)x->has_fin;
    }
    if (write)                                      // CEM_PLACE / CEM_SWEEP: run now, the answer read after
        x->res = (u8)(idx == 0x3EE ? cem_place(e, val > 0.5f ? (u32)(val + 0.5f) : 0)
                                   : cem_sweep(e, val > 0.5f ? (u32)(val + 0.5f) : 0));
    return (float)x->res;
}

// ======================================================================================= v3.3.5 (cem15): platforms
// The user: "make cement formable over platforms and follow the platform", "If the platform disappears, the block should
// break as if it wasn't on the ground", "The gamma slabs should still be the exception to the ground rule".
// A block asks once (CEM_PLAT 0x3F0, write its surface's way: 1 a floor under it, 2 / 3 a wall at its left / right
// face, 4 a ceiling over it; 0 forget it) and from then on reads CEM_PLAT every frame: the line it stands on is found
// by the game's own line query (0x02D4CD68, drop-through lines in) from PL_IN inside that face to PL_REACH past it,
// its own lines passed over (a ramp: from its higher end first, then its lower one); the point where it met is kept as
// its place along that line (t), and each read gives that point's move since the last read (CEM_PDX / CEM_PDY 0x3F1 /
// 0x3F2): the block's MSC moves itself by it (its collision then moved by the vertex moves, which carry its riders).
// The read that finds it gives the move that puts its face back on the line (more than PL_SNAP off: 0.02 off it, the
// MSC's collision inset; 0 off for a full size with no collision yet; not for a ramp): a block made from a contact a
// frame or more old sits sunk in / over a moving platform by that much (its support probes then missed it).
// Read: 0 nothing (not found yet: tried on each read for PL_TRIES reads, then given up), 1 on it (the move read),
// 2 its line went (its ground switched off or freed, the line freed, or a jump over PL_JUMP in a frame): sticky. The
// block's full size (CEM_FINAL) moves with it. Positions are its own (the line's current vertices against the last
// read), not the vertices' "previous" words, so a platform that stops leaves nothing behind.
// The code and these tables are in the cave's second region (CAVE2, BSS2: tools/cementoss_cave.py).
typedef u32 (*ray_t)(u32 mgr, float *out, u32 mask, const float *from, const float *to);
#define G_RAY ((ray_t)0x02D4CD68u)          // (mgr, out, area mask, from, to) -> the first line met (front faces)
#define PL_TRIES 60
static const float PL_REACH = 4.0f;
static const float PL_IN = 1.5f;
static const float PL_SNAP = 0.1f;
static const float PL_SINK = 0.005f;    // v3.3.6: sunk past the line by more than this: snapped too (the support probes
                                        // start 0.01 over its base: a block made a frame late on a line moving across
                                        // itself by less than PL_SNAP sat that far in it, and broke at its first check)
static const float PL_JUMP = 40.0f;
typedef struct {
    u32 line, ground;   // the line it stands on, its ground (0: none found)
    float t;            // its place along the line (0 the line's +0x40 vertex, 1 its +0x44 one)
    float px, py;       // that place when last read
    float dx, dy;       // the last read's move
    float ox, oy;       // its moves so far (its full size moved by them)
    float fin0[4];      // its full size when found
    u8 way, st, tries, fin;
} cem_pl;
BSS2 cem_pl cem_plt[CEM_N];

CAVE2 static void pl_reset(int i)                     // its platform record (a CEM_PLAT write)
{
    u32 *w = (u32 *)&cem_plt[i];
    u32 k;
    for (k = 0; k < sizeof(cem_pl) / 4; k++)
        w[k] = 0;
}

CAVE2 void cem_pl_clear(int i)                          // the entry freed / new: its platform and (v3.3.6) its tilt
{
    u32 *w = (u32 *)&cem_tlt[i];
    u32 k;
    pl_reset(i);
    for (k = 0; k < sizeof(cem_tl) / 4; k++)
        w[k] = 0;
}

CAVE2 static int pl_at(u32 line, float t, float *q)
{
    u32 a = W32(line + 0x40), b = W32(line + 0x44);
    if (!a || !b)
        return 0;
    q[0] = WF(a + 8) + (WF(b + 8) - WF(a + 8)) * t;
    q[1] = WF(a + 0xC) + (WF(b + 0xC) - WF(a + 0xC)) * t;
    return 1;
}

CAVE2 static int pl_ok(const cem_pl *p)
{
    u32 l = p->line, g = p->ground;
    // the queries' own test (0x02D4D098: a ground with +0x72 0 or +0x7A set is passed over), the ground not freed
    // (+0x70 0xFFFF), the line still its (a freed line: +0x7A 0xFFFF)
    return l && g && W32(l + 8) == g && W8(g + 0x72) && !W8(g + 0x7A) && W16(g + 0x70) != 0xFFFF && !W8(l + 0x7A);
}

// the line under (over / beside) the face its way names, from (fx, fy) PL_IN inside it along (dx, dy) (v3.3.6: a tilted
// block's turned way): 1 found
CAVE2 static int pl_cast(cem_ent *e, cem_pl *p, float fx, float fy, float dx, float dy)
{
    u32 mgr = W32(MGR_PTR), line, a, b;
    float from[2], to[2], out[2], d[2], ux, uy, l2, t;
    int k;
    d[0] = dx;
    d[1] = dy;
    from[0] = fx - d[0] * PL_IN;
    from[1] = fy - d[1] * PL_IN;
    for (k = 0; k < 3; k++) {
        to[0] = from[0] + d[0] * (PL_REACH + PL_IN);
        to[1] = from[1] + d[1] * (PL_REACH + PL_IN);
        line = G_RAY(mgr, out, 0xFFFFFFFFu, from, to);
        if (!line)
            return 0;
        if (cem_of_line(line) != e)
            break;
        from[0] = out[0] + d[0] * 0.01f;                // its own line: on past it
        from[1] = out[1] + d[1] * 0.01f;
    }
    if (k == 3 || !(a = W32(line + 0x40)) || !(b = W32(line + 0x44)))
        return 0;
    ux = WF(b + 8) - WF(a + 8);
    uy = WF(b + 0xC) - WF(a + 0xC);
    l2 = ux * ux + uy * uy;
    t = l2 > 0.0001f ? ((out[0] - WF(a + 8)) * ux + (out[1] - WF(a + 0xC)) * uy) / l2 : 0.0f;
    p->t = t < 0.0f ? 0.0f : t > 1.0f ? 1.0f : t;
    p->line = line;
    p->ground = W32(line + 8);
    return pl_at(line, p->t, &p->px);
}

CAVE2 static int pl_find(cem_ent *e, cem_pl *p)
{
    int i = e - cem_tab, k;
    float b[4], dx, dy, fx, fy;
    cem_tl *t = 0;
    if (!W32(MGR_PTR))
        return 0;
    if (e->handle) {
        for (k = 0; k < 4; k++)
            b[k] = e->box[k];
    } else if (cem_xt[i].has_fin) {
        cem_fin(i, b);
    } else {
        return 0;
    }
    dx = p->way == 2 ? -1.0f : p->way == 3 ? 1.0f : 0.0f;
    dy = p->way == 1 ? -1.0f : p->way == 4 ? 1.0f : 0.0f;
    fx = p->way == 2 ? b[0] : p->way == 3 ? b[2] : 0.5f * (b[0] + b[2]);
    fy = p->way == 1 ? b[1] : p->way == 4 ? b[3] : 0.5f * (b[1] + b[3]);
    if (e->handle && e->kind == K_RAMP) {               // the stairs: their higher end first, then the lower one
        k = b[3] > b[1] ? 2 : 0;
        if (!pl_cast(e, p, b[k], b[k + 1], dx, dy) && !pl_cast(e, p, b[2 - k], b[3 - k], dx, dy))
            return 0;
    } else if ((t = tl_get(e)) != 0) {                 // v3.3.6: a tilted block: its face's middle and way turned
        tl_wld(t, &fx, &fy);
        tl_dir(t, &dx, &dy);
        if (!pl_cast(e, p, fx, fy, dx, dy))
            return 0;
    } else if (!pl_cast(e, p, fx, fy, dx, dy)) {
        return 0;
    }
    p->fin = cem_xt[i].has_fin;
    if (p->fin)
        cem_fin(i, p->fin0);
    if (t) {                                            // v3.3.6: its face back on the line, along its turned way
        float in = e->handle ? 0.02f : 0.0f, g = (p->px - fx) * dx + (p->py - fy) * dy - in;
        if (g > PL_SNAP || g < -PL_SINK) {              // (g along its way into the surface: sunk < 0)
            p->dx = dx * g;
            p->dy = dy * g;
        }
    } else if (!(e->handle && e->kind == K_RAMP)) {    // its face back on the line
        float in = e->handle ? 0.02f : 0.0f, g;
        if (p->way == 1 || p->way == 4) {               // (g: its move, + up; sunk in a floor under it: g > 0)
            g = p->way == 1 ? p->py + in - b[1] : p->py - in - b[3];
            if (p->way == 1 ? g > PL_SINK || g < -PL_SNAP : g > PL_SNAP || g < -PL_SINK)
                p->dy = g;
        } else {
            g = p->way == 2 ? p->px + in - b[0] : p->px - in - b[2];
            if (p->way == 2 ? g > PL_SINK || g < -PL_SNAP : g > PL_SNAP || g < -PL_SINK)
                p->dx = g;
        }
    }
    return 1;
}

CAVE2 static void pl_moved(cem_pl *p, int i)          // its full size moved with it
{
    int k;
    if (!p->fin || (p->dx == 0.0f && p->dy == 0.0f))
        return;
    p->ox += p->dx;
    p->oy += p->dy;
    for (k = 0; k < 4; k++)
        cem_xt[i].fin[k] = cem_q(p->fin0[k] + (k & 1 ? p->oy : p->ox));
}

CAVE2 static float pl_read(cem_ent *e, cem_pl *p)
{
    float q[2];
    int i = e - cem_tab;
    p->dx = p->dy = 0.0f;
    if (!p->way)
        return 0.0f;
    if (p->st == 2)
        return 2.0f;
    if (!p->line) {
        if (p->tries >= PL_TRIES)
            return 0.0f;
        p->tries++;
        if (!pl_find(e, p))
            return 0.0f;
        pl_moved(p, i);
        return 1.0f;
    }
    if (!pl_ok(p) || !pl_at(p->line, p->t, q) || (q[0] - p->px) * (q[0] - p->px) + (q[1] - p->py) * (q[1] - p->py) >
                                                     PL_JUMP * PL_JUMP) {
        p->st = 2;
        return 2.0f;
    }
    p->dx = q[0] - p->px;
    p->dy = q[1] - p->py;
    p->px = q[0];
    p->py = q[1];
    pl_moved(p, i);
    return 1.0f;
}

// 0x3F0 - 0x3F7 (v3.3.5): CEM_PLAT, CEM_PDX, CEM_PDY; v3.3.6: CEM_TILT, CEM_PIVX, CEM_PIVY; the rest read 0
CAVE2 float cem_var2(u32 wm, u32 idx, u32 write, float val)
{
    cem_ent *e = idx <= 0x3F5 ? cem_find(wm, write != 0) : 0;
    cem_pl *p;
    cem_tl *t;
    u32 w;
    if (!e)
        return 0.0f;
    p = &cem_plt[e - cem_tab];
    t = &cem_tlt[e - cem_tab];
    if (idx >= 0x3F3) {                                 // v3.3.6: the tilt (degrees, + counter-clockwise), its pivot
        if (!write)
            return idx == 0x3F3 ? t->deg : idx == 0x3F4 ? t->px : t->py;
        e->seen = cem_frame;
        if (!(val > -1.0e6f && val < 1.0e6f))
            val = 0.0f;                                 // a NaN / huge value: none (never a NaN vertex, never a
                                                        // long range reduction)
        if (idx == 0x3F3) {
            if (!(val > -720.0f && val < 720.0f))
                val = 0.0f;
            t->deg = val;
            t->on = val != 0.0f;
            tl_sincos(val, &t->s, &t->c);
        } else if (idx == 0x3F4) {
            t->px = val;
        } else {
            t->py = val;
        }
        return val;
    }
    if (idx == 0x3F0) {
        if (!write)
            return pl_read(e, p);
        e->seen = cem_frame;
        w = val > 0.5f ? (u32)(val + 0.5f) : 0;
        pl_reset(e - cem_tab);
        p->way = w <= 4 ? (u8)w : 0;
        return val;
    }
    if (write)
        return val;
    return idx == 0x3F1 ? p->dx : p->dy;
}

// the user_entry variables (from the acmd_ext cave's hv_var chain): r3 WorkModule, r4 index, r5 write, f1 value
float cem_var(u32 wm, u32 idx, u32 write, float val)
{
    cem_ent *e;
    int op;
    if (idx >= 0x3F0)                                   // v3.3.5 (cem15): platforms
        return cem_var2(wm, idx, write, val);
    if (idx >= 0x3E2 && idx <= 0x3E5)
        return cem_hud_var(wm, idx, write, val);
    if (idx >= 0x3E9 && idx <= 0x3EF)                   // v3.3.4 (cem14): damage, full size, placement, sweep
        return cem_var_x(wm, idx, write, val);
    if (idx == 0x3E7)                                   // v3.3.1: CEM_HITID (read only)
        return (float)cem_hit_ids(wm);
    if (idx == 0x3E8) {                                 // v3.3.2: CEM_HITGROUP (write: join / stay; 0 leave)
        if (write)
            hg_write(wm, val > 0.5f ? (u32)(val + 0.5f) : 0);
        return val;
    }
    if (idx == 0x3E6) {                                 // v3.1: CEM_BELT, a ramp's belt speed
        e = cem_find(wm, write != 0);
        if (!e)
            return 0.0f;
        if (write) {
            e->belt = val;
            e->seen = cem_frame;
            return val;
        }
        return e->belt;
    }
    if (idx == 0x3E0)
        return (float)cem_free_boxes();
    if (idx == 0x3E1)
        return (float)cem_live;
    e = cem_find(wm, write != 0);
    if (!e)
        return 0.0f;
    if (idx >= 0x3DB && idx <= 0x3DE) {
        if (write) {
            e->req[idx - 0x3DB] = val;
            e->seen = cem_frame;
            return val;
        }
        return e->box[idx - 0x3DB];
    }
    if (idx == 0x3DF) {
        if (!write)
            return (float)e->status;
        op = (int)val;
        if (op == K_SOLID || op == K_PASS || op == K_SLAB || op == K_RAMP)
            return (float)cem_apply(e, (u32)op);
        cem_drop(e);
        e->wm = 0;                                      // the entry freed
        e->status = ST_NONE;
        cem_x_clear(e - cem_tab);
        return 0.0f;
    }
    return 0.0f;
}

// every frame, before the ground manager's own update (which frees what was removed): entries whose object stopped
void cem_tick(void)
{
    int i;
    cem_frame++;
    for (i = 0; i < CEM_N; i++) {
        cem_ent *e = &cem_tab[i];
        if (e->wm && cem_frame - e->seen > CEM_TIMEOUT) {
            cem_drop(e);
            e->wm = 0;
            e->status = ST_NONE;
            cem_x_clear(i);
            cem_count[3]++;
        }
    }
}

// the ground manager's init (each stage): the old handles are gone
__attribute__((minsize)) void cem_reset(void)
{
    int i;
    for (i = 0; i < HG_M; i++)
        hg_mems[i].am = hg_mems[i].key = 0;
    for (i = 0; i < HG_G; i++)
        hg_grps[i].key = hg_grps[i].n = 0;
    hg_live = 0;
    for (i = 0; i < CEM_N; i++) {
        cem_tab[i].wm = cem_tab[i].handle = cem_tab[i].ground = cem_tab[i].kind = 0;
        cem_tab[i].status = ST_NONE;
        cem_x_clear(i);
    }
    for (i = 0; i < HL_N; i++)
        cem_hls[i].am = 0;
    cem_live = 0;
    cem_count[6]++;
}

// ============================================================================================================ HUD
// 2. THE SKILL HUD: his three skills on his damage panel (MHUR's skill slot: the picture, the magazine bar, the reload
//    bar, the level). His MSC writes one word a skill every frame, CEM_HUD_A / B / G (0x0F0003E2 - 0x3E4, kept per
//    WorkModule): shots + 8 x max shots + 64 x (reload left, 0 - 100: 0 = nothing reloading) + 6464 x penalty (1: the
//    empty magazine's longer reload) + 12928 x level (1 - 9)
//    The panel (data/ui/info/dmg/dmg.flx, tools/cementoss_hud_flx.py) has `cemhud_mc` in every panel sprite, alpha 0;
//    for a Cementoss slot it is shown, and in each of its `cem_sk0_mc` / `cem_sk1_mc` / `cem_sk2_mc`:
//      `cem_ic_mc`  the skill picture on the variation's frame (1 - 3: MHUR's L1 / L2 / L3, levels 1-3 / 4-8 / 9),
//                   dimmed while the penalty reload runs;
//      `cem_sw_mc`  the reload bar: frame 1 nothing (no reload), 2 - 25 the part still reloading (24 steps);
//      `cem_n_mc`   the magazine bar: frame 1 + 16 x shots / max (rounded);
//      `cem_lv_mc`  the level's digit: frame level (1 - 9).
//    Other fighters' panels are never touched. A missing clip is skipped.
#define FM_PTR 0x102F7024u
#define KIND_CEM 0x48
#define PANEL_SLOT 0x30C0u
#define FLX_INTERN 0x032CB1B8u
#define FLX_POOL 0x102FCAA4u
#define FLX_FIND 0x032CCAA0u
#define FLX_VISIBLE 0x032CDFFCu
#define FLX_GOTO 0x032CCC44u
#define FLX_COLOUR 0x032CDF80u
#define SWEEP_STEPS 24
typedef u32 (*intern_t)(u32 pool, const char *s, u32 len);
typedef u32 (*find_t)(u32 clip, u32 *atom);
typedef void (*visible_t)(u32 clip, u32 v);
typedef void (*goto_t)(u32 clip, u32 frame);
typedef void (*colour_t)(u32 clip, const void *ctf);

typedef struct {
    u32 wm;
    u32 word[4];                        // v3.1 (cem9): the 4th, CEM_HUD_U (the up special's cooldown)
    u32 seen;
} cem_hud_ent;
cem_hud_ent cem_hud[8];
u32 cem_atoms[9];
#define FILL_STEPS 16
// the last frame each clip was sent to (slot x skill x {picture, reload, magazine, level}: tests, a future diag)
u32 cem_shown[8][4][4];

static const char *const HUD_NAMES[] = {"cemhud_mc", "cem_sk0_mc", "cem_sk1_mc", "cem_sk2_mc", "cem_ic_mc",
                                        "cem_sw_mc", "cem_n_mc", "cem_lv_mc", "cem_sk3_mc"};
static const u8 HUD_LEN[] = {9, 10, 10, 10, 9, 9, 8, 9, 10};
// colour transforms {mul A R G B (0 - 100), add A R G B (s16)}
static const u8 CTF_ON[12] = {100, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
// v2.4 (the user's bug 26: slightly more transparent): the whole skill HUD at 75 % (alpha first)
#define HUD_ALPHA 75                  // CTF_HUD {75, 100, 100, 100, 0 ...}; v3.1.1: faded (cem_fade_step)
static const u8 CTF_DIM[12] = {100, 45, 45, 50, 0, 0, 0, 0, 0, 0, 0, 0};

// v3.1.1 (cem10; the user: "fade similarly to fighter icons / emblems do when characters are near the same space"):
// the column fades as the game fades a damage panel. The game's fade (InfoGadgetDmg's update 0x02661808, the fade
// itself 0x02661674): each frame, for each panel slot, every player's fighter position (0x02E4FB54(&pos, FM, entry,
// -1)) is projected to the screen (0x03024C84(&x, &y, &pos, 0, 0, 0): ints) and tested inside the slot's area
// (slot +0x23C: {x0, x1, y0, y1}, inclusive, 0x03094F28), and every off-screen bubble's rect (InfoGadget [[P]+0x75C],
// +0xC0 + 0x740 x player: on byte +0, +0x710 == 0, its rect +0x6F0) for an overlap (0x03094ED8): any -> fade out
// (slot +0x24C = 1), none -> fade in (2). The area is the panel's own `area_mc` box (dmg.flx: the image com_area_N
// in it, 32 x 32 scaled; set once by the flx callback 0x02666D04, its world matrix's scale x half the size around
// its translation): no padding past it. The fade (slot +0x250, 1.0 at the start) steps (1 - min) / frames a frame
// toward min (out) or 1 (in); min and frames are damage_info_param.bin's (param/ui; the struct at 0x10576970, +0x2E8
// = 0.2, +0x2EC = 10 frames), alpha = fade x 100 on +0x60, face_mc, mark_mc, ko_mc (cemhud_mc is none of them nor
// their child: it doesn't inherit it). Here: the same test on the column's own screen rect (cemhud_mc's world matrix,
// clip +0x5C a, +0x68 d, +0x6C / +0x70 translation, around COL_BOX), the same steps from the game's param, and the
// column also follows the panel's fade: its alpha = 75 x the lower of the two (not their product: no double fade).
#define DIP 0x10576970u               // damage_info_param.bin's struct (0x030944D8, loaded by 0x030941DC)
#define DIP_FADE_MIN (DIP + 0x2E8)     // 0.2
#define DIP_FADE_FRAMES (DIP + 0x2EC)  // 10.0
#define POS_OF 0x02E4FB54u
#define PROJECT 0x03024C84u
#define SLOT_FADE 0x250u               // slot (panel + 0xC0 + 0x30C0 x i) + 0x250: the panel's fade (0.2 - 1)
#define BUBBLES 0x75Cu                 // [[panel] + 0x75C]: the off-screen bubbles' gadget
typedef void (*pos_of_t)(float *out, u32 fm, s32 entry, s32 any);
typedef void (*project_t)(s32 *x, s32 *y, const float *pos, u32 a, u32 b, u32 c);
// the column's box in cemhud_mc's units (tools/cementoss_hud_flx.py COL_BOX: the 4 slots' bases, pictures and marks)
static const float COL_BOX[4] = {-150.0f, 170.0f, -266.5f, 154.5f};
float cem_fade_loss[8];               // per panel slot: 1 - the column's own fade (0 = shown)
u32 cem_fade_wm[8];                   // the WorkModule it was for (a new fighter: shown again)
u32 cem_fade_in[8];                   // tests: 1 when something was in the rect this frame
float cem_fade_rect[8][4];            // tests: the column's screen rect

__attribute__((minsize)) static int col_hit(u32 panel, const float *r)
{
    u32 fm = W32(FM_PTR), g, j;
    for (j = 0; j < 8; j++) {
        s32 entry = (s16)W16(panel + 0xC0 + PANEL_SLOT * j), x, y;
        float pos[4], fx, fy;
        if (!fm || entry < 0 || (u32)entry >= W32(fm + 0x18) || !W32(fm + 0x24 + 4 * entry))
            continue;
        ((pos_of_t)POS_OF)(pos, fm, entry, -1);
        ((project_t)PROJECT)(&x, &y, pos, 0, 0, 0);
        fx = (float)x;
        fy = (float)y;
        if (r[0] <= fx && fx <= r[1] && r[2] <= fy && fy <= r[3])
            return 1;
    }
    g = W32(panel);
    if (!g || !(g = W32(g + BUBBLES)))
        return 0;
    for (j = 0; j < 8; j++) {
        u32 b = g + 0xC0 + 0x740 * j;
        const volatile float *q = (const volatile float *)(b + 0x6F0);
        if (!W8(b) || W8(b + 0x710))
            continue;
        if (q[0] < r[1] && r[0] < q[1] && q[2] < r[3] && r[2] < q[3])
            return 1;
    }
    return 0;
}

// the column's alpha this frame (HUD_FADE_FLOOR - 75), its fade stepped
// v3.3.1 (cem11; the user: "the hud fades almost instantly sometimes and if a character is overlapping it it
// disappears entirely"): (1) cem10 took the panel's own fade (slot +0x250) as a min() on the alpha each frame, so when
// the panel's value dropped (a jump, a frame it isn't set yet) the column dropped with it at once; now the panel's fade
// is only part of the TARGET, and the column eases toward the target at the game's rate ((1 - 0.2) / 10 = 0.08 a
// frame, damage_info_param) both ways, never faster; (2) its faded floor is HUD_FADE_FLOOR (40 alpha), not the
// game's 0.2 x 75 = 15, which looked like nothing at all
#define HUD_FADE_FLOOR 40
__attribute__((minsize)) u32 cem_fade_step(u32 panel, u32 i, u32 hud, u32 wm)
{
    float mn = WF(DIP_FADE_MIN), fr = WF(DIP_FADE_FRAMES), rate, f, t, pf, *r = cem_fade_rect[i];
    float a = WF(hud + 0x5C), d = WF(hud + 0x68), tx = WF(hud + 0x6C), ty = WF(hud + 0x70);
    float lmax = 1.0f - (float)HUD_FADE_FLOOR / (float)HUD_ALPHA;
    if (!(mn >= 0.0f && mn <= 1.0f))
        mn = 1.0f;                    // no param: no fade
    if (!(fr >= 1.0f))
        fr = 1.0f;
    rate = (1.0f - mn) / fr;
    if (mn >= 1.0f)
        lmax = 0.0f;
    if (cem_fade_wm[i] != wm) {
        cem_fade_wm[i] = wm;
        cem_fade_loss[i] = 0.0f;
    }
    r[0] = tx + a * COL_BOX[0];
    r[1] = tx + a * COL_BOX[1];
    r[2] = ty + d * COL_BOX[2];
    r[3] = ty + d * COL_BOX[3];
    cem_fade_in[i] = col_hit(panel, r);
    t = cem_fade_in[i] ? lmax : 0.0f;                       // the target loss
    pf = WF(panel + 0xC0 + PANEL_SLOT * i + SLOT_FADE);
    if (pf >= 0.0f && pf < 1.0f && 1.0f - pf > t)
        t = 1.0f - pf < lmax ? 1.0f - pf : lmax;            // the panel faded: the column with it, to its floor
    f = cem_fade_loss[i];
    if (f < t)
        f = f + rate < t ? f + rate : t;
    else if (f > t)
        f = f - rate > t ? f - rate : t;
    if (f > lmax)
        f = lmax;
    if (f < 0.0f)
        f = 0.0f;
    cem_fade_loss[i] = f;
    return (u32)((float)HUD_ALPHA * (1.0f - f) + 0.5f);
}

__attribute__((minsize)) static cem_hud_ent *hud_find(u32 wm, int make)
{
    int i;
    cem_hud_ent *old = &cem_hud[0];
    for (i = 0; i < 8; i++) {
        if (cem_hud[i].wm == wm)
            return &cem_hud[i];
        if (cem_hud[i].seen < old->seen)
            old = &cem_hud[i];
    }
    if (!make)
        return 0;
    old->wm = wm;
    old->word[0] = old->word[1] = old->word[2] = old->word[3] = 0;
    return old;
}

float cem_hud_var(u32 wm, u32 idx, u32 write, float val)
{
    cem_hud_ent *h = hud_find(wm, write != 0);
    if (!h)
        return 0.0f;
    if (write) {
        h->word[idx - 0x3E2] = val > 0.0f ? (u32)val : 0;
        h->seen = cem_frame;
        return val;
    }
    return (float)h->word[idx - 0x3E2];
}

static u32 hud_child(u32 clip, int name)
{
    u32 pool = W32(FLX_POOL), atom;
    if (!clip || !pool)
        return 0;
    atom = ((intern_t)FLX_INTERN)(pool + 0x24, HUD_NAMES[name], HUD_LEN[name]);
    if (!atom)
        return 0;
    cem_atoms[name] = atom;
    return ((find_t)FLX_FIND)(clip, &cem_atoms[name]);
}

static void hud_goto(u32 clip, u32 frame, u32 *shown)
{
    // sent every frame (a panel's clips are rebuilt between matches and replayed by the flx runtime): goto, stopped
    if (!clip)
        return;
    ((goto_t)FLX_GOTO)(clip, frame);
    W16(clip + 0x9C) = 1;
    *shown = frame;
}

// the slot's fighter object (the trait badge's way), 0 if not a live Cementoss
static u32 hud_fighter(u32 slot)
{
    s32 entry = (s16)W16(slot);
    u32 fm = W32(FM_PTR), fe, k, obj;
    if (entry < 0 || !fm || (u32)entry >= W32(fm + 0x18))
        return 0;
    fe = W32(fm + 0x24 + 4 * entry);
    if (!fe)
        return 0;
    k = W8(fe + 0x14E9);
    if (k >= W32(fe + 0xDB4))
        return 0;
    obj = W32(fe + 0xDC0 + 4 * k);
    if (!obj || W32(obj + 4) != KIND_CEM)
        return 0;
    return obj;
}

// sweep frame for a word: 1 none, else 2 + the part left (24 steps)
u32 cem_sweep_frame(u32 word)
{
    u32 left = (word / 64) % 101;
    u32 f;
    if (!left)
        return 1;
    f = 2 + (left * SWEEP_STEPS - 1) / 100;
    return f > 1 + SWEEP_STEPS ? 1 + SWEEP_STEPS : f;
}

u32 cem_tier(u32 level)
{
    return level >= 9 ? 2 : level >= 4 ? 1 : 0;
}

// the magazine bar's frame: 1 + 16 x shots / max, rounded
u32 cem_fill_frame(u32 word)
{
    u32 shots = word % 8, max = (word / 8) % 8;
    if (!max)
        return 1;
    if (shots > max)
        shots = max;
    return 1 + (FILL_STEPS * shots + max / 2) / max;
}

__attribute__((minsize)) void cem_panel(u32 panel)
{
    u32 i, k;
    for (i = 0; i < 8; i++) {
        u32 slot = panel + 0xC0 + PANEL_SLOT * i, obj, acc, wm, root, hud;
        cem_hud_ent *h;
        if ((s16)W16(slot + 8) == 2 || (s8)W8(slot + 0xA) != KIND_CEM)
            continue;
        if (!(obj = hud_fighter(slot)) || !(acc = W32(obj + 0xC)) || !(wm = W32(acc + 0x28)))
            continue;
        root = W32(slot + 0x5C);
        if (!(hud = hud_child(root, 0)))
            continue;
        ((visible_t)FLX_VISIBLE)(hud, 1);
        {
            u8 ctf[12] = {HUD_ALPHA, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};   // its alpha faded (v3.1.1)
            ctf[0] = (u8)cem_fade_step(panel, i, hud, wm);
            ((colour_t)FLX_COLOUR)(hud, ctf);
        }
        h = hud_find(wm, 0);
        for (k = 0; k < 3; k++) {
            u32 sk = hud_child(hud, 1 + k), w = h ? h->word[k] : 0, ic, sw, n, lv;
            u32 level = w / 12928, pen = (w / 6464) % 2;
            if (!sk)
                continue;
            if (level < 1)
                level = 1;
            if (level > 9)
                level = 9;
            ic = hud_child(sk, 4);
            sw = hud_child(sk, 5);
            n = hud_child(sk, 6);
            lv = hud_child(sk, 7);
            hud_goto(ic, 1 + cem_tier(level), &cem_shown[i][k][0]);
            if (ic)
                ((colour_t)FLX_COLOUR)(ic, pen ? CTF_DIM : CTF_ON);
            hud_goto(sw, cem_sweep_frame(w), &cem_shown[i][k][1]);
            hud_goto(n, cem_fill_frame(w), &cem_shown[i][k][2]);
            hud_goto(lv, level, &cem_shown[i][k][3]);
        }
        // v3.1 (cem9): the up special's entry, cem_sk3_mc (MHUR's special-action picture, no magazine): its picture
        // dimmed while the cooldown runs, the reload bar the cooldown left (CEM_HUD_U: 64 x the part left, 0 - 100)
        {
            u32 sk = hud_child(hud, 8), w = h ? h->word[3] : 0, ic, sw;
            if (sk) {
                ic = hud_child(sk, 4);
                sw = hud_child(sk, 5);
                hud_goto(ic, 1, &cem_shown[i][3][0]);
                if (ic)
                    ((colour_t)FLX_COLOUR)(ic, (w / 64) % 101 ? CTF_DIM : CTF_ON);
                hud_goto(sw, cem_sweep_frame(w), &cem_shown[i][3][1]);
            }
        }
    }
}
