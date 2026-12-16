// Yuya's drain on the damage panels (tools/yuya_drain_hud_cave.py builds it: clang --target=powerpc -mcpu=750, linked
// at CAVE). fighters/yuya/README.md "Drain HUD".
//
// The damage panel's update (InfoGadgetDmg vtable +0x3C) is pointed at yd_panel_hook, under Mewtwo's hook
// (tools/mewtwo_cave.py layer: his runs first and chains this one), which runs the update it replaced (yd_prev, a far
// call the chain walk reads) and then yd_panel. It only reads gameplay state (his MSC's variables) and writes the
// panel's clips, so a rollback or a replay draws what the game state says.
//
// His MSC (fighters/yuya/yuya.c yy_hud_frame) keeps four floats on him, VAR_16 - VAR_19 (0x0F000310 - 313, read as
// the MSC reads them: WorkModule get_float, vtable +0x44):
//   VAR_16  the absorb effect's frame, 0 none, 1 - 50 (btl_absorption_hhg_01's 25 anm frames, 2 Smash frames each)
//   VAR_17  the drained fighter's slot + 1 (the position variables' slot: the fighter table [[0x1035184C]]'s entry)
//   VAR_18  the tick's amount in tenths of a percent while the effect plays (8: "+0.8%"), else 0
//   VAR_19  his gray (recoverable) health in tenths of a percent, 0 none
// For every panel slot whose fighter is Yuya (kind 0x4A now):
//   - his own panel: `yydhnum_mc`'s seven glyphs "-X.X%" in the gray (frames 2 - 15), right-aligned, while VAR_19 > 0;
//   - the victim's panel (the slot whose fighter has that fighter-table entry's WorkModule): "+X.X%" in the absorb
//     colour (frames 16 - 29) while the effect plays, fading over its last 10 frames;
//   - the ribbon, one piece from the victim's percent to his: the span clip `yydhrib_mc` of the later of the two
//     panels (the host, max(victim, Yuya): drawn over every panel between them) goes to the frame for (players,
//     victim's panel, his) (yd_span_frame: tools/yuya_drain_hud.py span_frame; its frames hold the ribbon placed,
//     stretched and turned from that layout's victim percent to his), and its child `yydhribfx_mc` to the effect's
//     frame 1 + k (k = (VAR_16 + 1) / 2, anm frame 1 - 25). The layout is the one the game shows (its root label
//     chooser 0x0265F904 and panel assignment 0x0265FD28, version 3; version 2 took the fighter count and the slot
//     index, so a 1v1, shown in dmg_4, got dmg_2's spans): players n = the panel's layout count (W32(panel + 0xA0),
//     the root label dmg_n, 2 - 8; a 1v1 is 4 in a normal Smash), and a slot's panel is dmg_(k+1), k its ordinal
//     among the slots not in state 2 (s16 slot + 8). No ribbon when the chooser takes another layout: mode
//     W32(panel + 0x186C8) 2 - 8 (dmg_emy*, dmg_emy_r, dmg_fgr_*: placed by kind) or sub W32(panel + 0x186CC) 6
//     (dmg_rest) / 0xF (stadium); sub 0xC (stadium or dmg_n by a flag) keeps it (stadium is a one-player layout).
// Every other panel's `yydh_mc` gets alpha 0 (the glyphs blank) and its `yydhrib_mc` frame 1 (none). Alpha: the
// panel's fade (slot +0x250) x 100. A missing clip is skipped (the special modes' panel sprite has no span clip);
// other panels' clips are never touched.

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

#define FM_PTR 0x102F7024u
#define FIGHTERS 0x1035184Cu            // [[FIGHTERS]]: +0 entries (0x76B0 each, live: byte +0x1E >= 4), +8 count
#define FIGHTER_ENTRY 0x76B0u
#define KIND_YUYA 0x4A
#define PANEL_SLOT 0x30C0u
#define SLOT_FADE 0x250u
#define NSLOT 8
#define PANEL_LAYOUT 0xA0u              // the root label dmg_n's n (0x0265C310)
#define PANEL_MODE 0x186C8u             // 2 - 8: the special layouts
#define PANEL_SUB 0x186CCu              // 6 dmg_rest, 0xF stadium
#define FLX_INTERN 0x032CB1B8u
#define FLX_POOL 0x102FCAA4u
#define FLX_FIND 0x032CCAA0u
#define FLX_VISIBLE 0x032CDFFCu
#define FLX_GOTO 0x032CCC44u
#define FLX_COLOUR 0x032CDF80u
#define WM_GET_FLOAT 0x44u              // WorkModule vtable: get_float(wm, id)
#define VAR_HUD 0x0F000310u             // VAR_16 - VAR_19
#define FX_LEN 50                       // VAR_16's last frame
#define FX_ANM 25
#define RIB_FRAME 1                     // + k: the ribbon's frame (1: none)
#define MAX_PLAYERS 8
#define N_GLYPH 7
#define GLYPH_GRAY 2                    // + the glyph's index ("0" - "9" . - + %)
#define GLYPH_ABSORB 16
#define G_DOT 10
#define G_MINUS 11
#define G_PLUS 12
#define G_PCT 13
#define TEXT_FADE 10                    // the victim's numbers fade over the effect's last 10 frames

typedef u32 (*intern_t)(u32 pool, const char *s, u32 len);
typedef u32 (*find_t)(u32 clip, u32 *atom);
typedef void (*visible_t)(u32 clip, u32 v);
typedef void (*goto_t)(u32 clip, u32 frame);
typedef void (*colour_t)(u32 clip, const void *ctf);
typedef float (*get_float_t)(u32 wm, u32 id);

// the region's header (first in it): the builder reads the update it chained back from it to rebuild over itself
struct yd_head_t {
    u32 magic;                          // 'YDH1'
    u32 version;
    u32 panel_prev;                     // the panel update yd_panel_hook chains (also its far call's target)
};
extern char yd_prev[];
__attribute__((section(".ydhead"), used)) struct yd_head_t yd_head = {0x59444831u, 3, (u32)yd_prev};

// per panel slot, rebuilt every frame (the tests read them): the span clip's frame (1 none) and the ribbon's (1 none)
// and alpha, the 7 glyph frames (1 blank), the numbers' alpha, the panel's alpha (0: hidden)
u32 yd_rib_frame[NSLOT];
u32 yd_rib_k[NSLOT];
u32 yd_rib_alpha[NSLOT];
u8 yd_glyph[NSLOT][N_GLYPH];
u32 yd_text_alpha[NSLOT];
u32 yd_alpha[NSLOT];
u32 yd_players;
u32 yd_panel_of[NSLOT];                 // the slot's panel k (dmg_(k+1)), NSLOT none
u32 yd_atoms[11];


// --- the hook (the panel update: the chained update first, its result returned)
__asm__(
    "    .text\n"
    "    .globl yd_panel_hook\n"
    "yd_panel_hook:\n"
    "    stwu 1, -0x20(1)\n"
    "    mflr 0\n"
    "    stw 0, 0x24(1)\n"
    "    stw 31, 0x1C(1)\n"
    "    stw 30, 0x18(1)\n"
    "    mr 31, 3\n"
    "    lis 12, yd_prev@ha\n"
    "    addi 12, 12, yd_prev@l\n"
    "    mtctr 12\n"
    "    bctrl\n"
    "    mr 30, 3\n"
    "    mr 3, 31\n"
    "    bl yd_panel\n"
    "    mr 3, 30\n"
    "    lwz 30, 0x18(1)\n"
    "    lwz 31, 0x1C(1)\n"
    "    lwz 0, 0x24(1)\n"
    "    mtlr 0\n"
    "    addi 1, 1, 0x20\n"
    "    blr\n");

static const char *const NAMES[] = {"yydh_mc", "yydhrib_mc", "yydhribfx_mc", "yydhnum_mc", "yydhg0_mc", "yydhg1_mc",
                                    "yydhg2_mc", "yydhg3_mc", "yydhg4_mc", "yydhg5_mc", "yydhg6_mc"};
static const u8 LENS[] = {7, 10, 12, 10, 9, 9, 9, 9, 9, 9, 9};

static int ptr_ok(u32 a)
{
    return a >= 0x10000000u && a < 0x90000000u && !(a & 3);
}

static u32 child(u32 clip, int name)
{
    u32 pool = W32(FLX_POOL), atom;
    if (!clip || !pool)
        return 0;
    atom = ((intern_t)FLX_INTERN)(pool + 0x24, NAMES[name], LENS[name]);
    if (!atom)
        return 0;
    yd_atoms[name] = atom;
    {
        u32 a = atom;
        return ((find_t)FLX_FIND)(clip, &a);
    }
}

// the slot's fighter entry (fighter manager), 0 if none
static u32 slot_entry(u32 slot)
{
    s32 entry = (s16)W16(slot);
    u32 fm = W32(FM_PTR);
    if (entry < 0 || !fm || (u32)entry >= W32(fm + 0x18))
        return 0;
    return W32(fm + 0x24 + 4 * entry);
}

// the entry's current form object, 0 if none
static u32 entry_object(u32 fe)
{
    u32 k;
    if (!fe)
        return 0;
    k = W8(fe + 0x14E9);
    if (k >= W32(fe + 0xDB4))
        return 0;
    return W32(fe + 0xDC0 + 4 * k);
}

// does any form object of the entry have this WorkModule
static int entry_has_wm(u32 fe, u32 wm)
{
    u32 k, obj, acc;
    if (!fe || !wm)
        return 0;
    for (k = 0; k < W32(fe + 0xDB4) && k < 8; k++) {
        obj = W32(fe + 0xDC0 + 4 * k);
        if (obj && (acc = W32(obj + 0xC)) && W32(acc + 0x28) == wm)
            return 1;
    }
    return 0;
}

// the WorkModule of the fighter table's entry s (the MSC's slot), 0 if none / not live
u32 yd_slot_wm(s32 s)
{
    u32 holder = W32(FIGHTERS), tab, ents, ent, acc, wm;
    if (s < 0 || !ptr_ok(holder) || !ptr_ok(tab = W32(holder)) || (u32)s >= W32(tab + 8) || s >= NSLOT)
        return 0;
    if (!ptr_ok(ents = W32(tab)))
        return 0;
    ent = ents + FIGHTER_ENTRY * (u32)s;
    if (W8(ent + 0x1E) < 4 || !ptr_ok(acc = W32(ent + 0xC)) || !ptr_ok(wm = W32(acc + 0x28)))
        return 0;
    return wm;
}

static s32 to_int(float v)
{
    if (!(v > 0.0f))
        return 0;
    if (v > 99999.0f)
        return 99999;
    return (s32)(v + 0.5f);
}

// "<sign>X.X%" (tenths), right-aligned in the 7 glyphs; set: GLYPH_GRAY / GLYPH_ABSORB
void yd_text(u8 *g, u32 sign, s32 tenths, u32 set)
{
    u8 c[N_GLYPH];
    s32 n = 0, i, ip;
    if (tenths > 9999)
        tenths = 9999;                  // "999.9"
    c[n++] = G_PCT;
    c[n++] = (u8)(tenths % 10);
    c[n++] = G_DOT;
    ip = tenths / 10;
    do {
        c[n++] = (u8)(ip % 10);
        ip /= 10;
    } while (ip && n < N_GLYPH - 1);
    c[n++] = (u8)sign;
    for (i = 0; i < N_GLYPH; i++)
        g[N_GLYPH - 1 - i] = i < n ? (u8)(set + c[i]) : 1;
}

// the span clip's frame for n players (2 - 8), the victim's panel v and Yuya's y (0-based, v != y): frame 1 none,
// then every n's pairs, v major (tools/yuya_drain_hud.py span_frame)
u32 yd_span_frame(u32 n, u32 v, u32 y)
{
    return 2 + n * (n - 1) * (n - 2) / 3 + v * (n - 1) + (y < v ? y : y - 1);
}

u32 yd_alpha_of(float fade)
{
    if (!(fade >= 0.0f && fade <= 1.0f))
        fade = 1.0f;
    return (u32)(100.0f * fade + 0.5f);
}

__attribute__((minsize)) void yd_panel(u32 panel)
{
    u32 i, j, g, n, host;
    u32 slot, obj, acc, wm, vt, vwm;
    s32 f, v, t, gray, k;
    n = 0;
    for (i = 0; i < NSLOT; i++) {
        yd_rib_frame[i] = 1;
        yd_rib_k[i] = RIB_FRAME;
        yd_rib_alpha[i] = 0;
        yd_text_alpha[i] = 0;
        yd_alpha[i] = 0;
        for (g = 0; g < N_GLYPH; g++)
            yd_glyph[i][g] = 1;
    }
    // the layout the game shows (0x0265F904) and each slot's panel in it (0x0265FD28): 0 no span frames
    n = W32(panel + PANEL_LAYOUT);
    g = W32(panel + PANEL_MODE);
    k = (s32)W32(panel + PANEL_SUB);
    if (n < 2 || n > MAX_PLAYERS || (g >= 2 && g <= 8) || k == 6 || k == 0xF)
        n = 0;
    yd_players = n;
    for (i = 0, g = 0; i < NSLOT; i++)
        yd_panel_of[i] = (s16)W16(panel + 0xC0 + PANEL_SLOT * i + 8) == 2 ? NSLOT : g++;
    // every Yuya: his own panel and his victim's
    for (i = 0; i < NSLOT; i++) {
        slot = panel + 0xC0 + PANEL_SLOT * i;
        if ((s16)W16(slot + 8) == 2 || !(obj = entry_object(slot_entry(slot))) || W32(obj + 4) != KIND_YUYA)
            continue;
        if (!(acc = W32(obj + 0xC)) || !(wm = W32(acc + 0x28)) || !(vt = W32(wm)))
            continue;
        f = to_int(((get_float_t)W32(vt + WM_GET_FLOAT))(wm, VAR_HUD));
        v = to_int(((get_float_t)W32(vt + WM_GET_FLOAT))(wm, VAR_HUD + 1));
        t = to_int(((get_float_t)W32(vt + WM_GET_FLOAT))(wm, VAR_HUD + 2));
        gray = to_int(((get_float_t)W32(vt + WM_GET_FLOAT))(wm, VAR_HUD + 3));
        if (gray > 0) {
            yd_text(yd_glyph[i], G_MINUS, gray, GLYPH_GRAY);
            yd_text_alpha[i] = 100;
            yd_alpha[i] = 1;
        }
        if (f < 1 || f > FX_LEN || v < 1 || !(vwm = yd_slot_wm(v - 1)))
            continue;
        k = (f + 1) / 2;                // anm frame 1 - 25
        for (j = 0; j < NSLOT; j++) {
            u32 vs = panel + 0xC0 + PANEL_SLOT * j;
            if (j == i || (s16)W16(vs + 8) == 2 || !entry_has_wm(slot_entry(vs), vwm))
                continue;
            // the victim's numbers
            if (t > 0) {
                yd_text(yd_glyph[j], G_PLUS, t, GLYPH_ABSORB);
                yd_text_alpha[j] = f > FX_LEN - TEXT_FADE ? (u32)(100 * (FX_LEN - f) / TEXT_FADE) : 100;
                yd_alpha[j] = 1;
            }
            // the ribbon, on the later panel of the two
            if (yd_panel_of[i] < n && yd_panel_of[j] < n) {
                host = i > j ? i : j;       // the later panel (the ordinal keeps the slots' order)
                yd_rib_frame[host] = yd_span_frame(n, yd_panel_of[j], yd_panel_of[i]);
                yd_rib_k[host] = RIB_FRAME + (u32)k;
                yd_rib_alpha[host] = 1;
            }
            break;
        }
    }
    // the clips
    for (i = 0; i < NSLOT; i++) {
        u32 pc, dh, sp, fx, row, gc, a;
        slot = panel + 0xC0 + PANEL_SLOT * i;
        if ((s16)W16(slot + 8) == 2 || !(pc = W32(slot + 0x5C)))
            continue;
        a = yd_alpha_of(WF(slot + SLOT_FADE));
        yd_alpha[i] = yd_alpha[i] ? a : 0;
        yd_rib_alpha[i] = yd_rib_alpha[i] ? a : 0;
        // sent every frame (a panel's clips are rebuilt between matches): goto, stopped
        if ((sp = child(pc, 1))) {
            u8 ctf[12] = {0, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
            ctf[0] = (u8)yd_rib_alpha[i];
            ((visible_t)FLX_VISIBLE)(sp, 1);
            ((colour_t)FLX_COLOUR)(sp, ctf);
            ((goto_t)FLX_GOTO)(sp, yd_rib_frame[i]);
            W16(sp + 0x9C) = 1;
            if ((fx = child(sp, 2))) {
                ((goto_t)FLX_GOTO)(fx, yd_rib_alpha[i] ? yd_rib_k[i] : RIB_FRAME);
                W16(fx + 0x9C) = 1;
            }
        }
        if (!(dh = child(pc, 0)))
            continue;
        {
            u8 ctf[12] = {0, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
            ctf[0] = (u8)yd_alpha[i];
            ((visible_t)FLX_VISIBLE)(dh, 1);
            ((colour_t)FLX_COLOUR)(dh, ctf);
        }
        if ((row = child(dh, 3))) {
            u8 ctf[12] = {0, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
            ctf[0] = (u8)yd_text_alpha[i];
            ((colour_t)FLX_COLOUR)(row, ctf);
            for (g = 0; g < N_GLYPH; g++) {
                if ((gc = child(row, 4 + (int)g))) {
                    ((goto_t)FLX_GOTO)(gc, yd_glyph[i][g]);
                    W16(gc + 0x9C) = 1;
                }
            }
        }
    }
}
