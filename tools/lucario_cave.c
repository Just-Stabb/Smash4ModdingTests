// Lucario's executable cave (tools/lucario_cave.py builds it: clang --target=powerpc -mcpu=750, linked at CAVE).
// fighters/lucario/README.md "Aura Charges".
//
// PLAYER_KEEP (user variable 0x0F0003CF, lk_var_hook on hv_var's chain): a float per player (the fighter manager's
// entry), whatever form or object asks: the fighter's WorkModule is looked up among every entry's form objects
// (entry [FM + 0x24 + 4e], its objects [FE + 0xDC0 + 4k], k < [FE + 0xDB4]; an object's accessor +0xC, its WorkModule
// +0x28), so Lucario and Mega Lucario read and write the same value, kept through KOs (no WorkModule reset touches it)
// and the form change. Not a fighter's (an article's, a WorkModule not found): reads 0, writes nothing. Emptied by
// the game's clear-all chain (lk_clear: match start, match end or quit, rematch, training reset).
//
// THE AURA HUD (lk_panel): the damage panel's update (InfoGadgetDmg vtable +0x3C) is pointed at lk_panel_hook, under
// Mewtwo's hook (tools/mewtwo_cave.py layer: his runs first and chains this one), which runs the update it replaced
// (lk_prev, a far call the chain walk reads) and then lk_panel. For every panel slot (panel + 0xC0 + 0x30C0 x i) that
// started as Lucario (kind byte +0xA 0x1E) whose fighter is Lucario (0x1E) or Mega Lucario (0x3D) now, the clip
// `lkaura_mc` (tools/lucario_hud_flx.py: the aura icon, in every panel sprite 1 - 4, alpha 0) is shown and its child
// `lknum_mc` sent to frame 1 + level (0 - 10; frame 12 "MAX" at 11, LVL MAX), stopped. The level is his int 0x100000AC
// / 10 (his MSC writes level x 10 there every frame, in both forms), read as the MSC reads it: WorkModule get_int
// (vtable +0x84). Alpha: the panel's fade (slot +0x250) x 100, x DIM_ALPHA / 100 at level 0.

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
#define ENTRIES 8
#define KIND_LUCARIO 0x1E
#define KIND_MEGA 0x3D
#define PANEL_SLOT 0x30C0u
#define SLOT_FADE 0x250u
#define FLX_INTERN 0x032CB1B8u
#define FLX_POOL 0x102FCAA4u
#define FLX_FIND 0x032CCAA0u
#define FLX_VISIBLE 0x032CDFFCu
#define FLX_GOTO 0x032CCC44u
#define FLX_COLOUR 0x032CDF80u
#define WM_GET_INT 0x84u                // WorkModule vtable: get_int(wm, id)
#define AURA 0x100000ACu                // the level x 10 (his taunt's ACMD and his MSC)
#define LEVEL_MAX 11                    // LVL MAX (Mega Lucario)
#define MAX_FRAME 12                    // lknum_mc's "MAX"
#define DIM_ALPHA 55                    // at level 0

typedef u32 (*intern_t)(u32 pool, const char *s, u32 len);
typedef u32 (*find_t)(u32 clip, u32 *atom);
typedef void (*visible_t)(u32 clip, u32 v);
typedef void (*goto_t)(u32 clip, u32 frame);
typedef void (*colour_t)(u32 clip, const void *ctf);
typedef s32 (*get_int_t)(u32 wm, u32 id);

float lk_keep[ENTRIES];                 // PLAYER_KEEP, per fighter entry
u32 lk_atoms[2];
// tests / a future diag: per slot, the last frame sent to lknum_mc, the alpha, the level read
u32 lk_shown[8];
u32 lk_alpha[8];
s32 lk_level[8];

// the region's header (first in it): the builder reads the words it hooked back from it to rebuild over itself
struct lk_head_t {
    u32 magic;                          // 'LKA1'
    u32 version;
    u32 panel_prev;                     // the panel update lk_panel_hook chains (also its far call's target)
    u32 hv_next;                        // the variable handler hvv_zero went to (lk_var_hook's way on)
    u32 clear_at;                       // the clear-all chain's word now `b lk_clear` (it was `b 0x02FB349C`)
    void *keep;                         // lk_keep
};
extern char lk_prev[], lk_hv_next[];
__attribute__((section(".lkhead"), used)) struct lk_head_t lk_head = {0x4C4B4131u, 1, (u32)lk_prev, (u32)lk_hv_next,
                                                                     0, lk_keep};

// --- the hooks (asm): lk_var_hook (hv_var's chain: r31 WorkModule, r30 index, r29 1 for a write, the written float
// at 0x18(r1) of user_entry's frame; out through ue_out: a read's value in f1, a write's put back by it), lk_clear
// (the clear-all chain: r3 / r10 / LR kept; r0 r11 r12 free), lk_panel_hook (the panel update: the chained update
// first, its result returned)
__asm__(
    "    .text\n"
    "    .globl lk_var_hook\n"
    "lk_var_hook:\n"
    "    cmplwi 30, 0x3CF\n"
    "    beq 1f\n"
    "    b lk_hv_next\n"
    "1:  stwu 1, -0x20(1)\n"
    "    mflr 0\n"
    "    stw 0, 0x24(1)\n"
    "    mr 3, 31\n"
    "    mr 4, 29\n"
    "    lfs 1, 0x38(1)\n"
    "    bl lk_var\n"
    "    lwz 0, 0x24(1)\n"
    "    mtlr 0\n"
    "    addi 1, 1, 0x20\n"
    "    b lk_ue_out\n"
    "\n"
    "    .globl lk_clear\n"
    "lk_clear:\n"
    "    li 0, 0\n"
    "    lis 12, lk_keep@ha\n"
    "    addi 12, 12, lk_keep@l\n"
    "    li 11, 8\n"
    "2:  stw 0, 0(12)\n"
    "    addi 12, 12, 4\n"
    "    addi 11, 11, -1\n"
    "    cmpwi 11, 0\n"
    "    bne 2b\n"
    "    b lk_clear_back\n"
    "\n"
    "    .globl lk_panel_hook\n"
    "lk_panel_hook:\n"
    "    stwu 1, -0x20(1)\n"
    "    mflr 0\n"
    "    stw 0, 0x24(1)\n"
    "    stw 31, 0x1C(1)\n"
    "    stw 30, 0x18(1)\n"
    "    mr 31, 3\n"
    "    lis 12, lk_prev@ha\n"
    "    addi 12, 12, lk_prev@l\n"
    "    mtctr 12\n"
    "    bctrl\n"
    "    mr 30, 3\n"
    "    mr 3, 31\n"
    "    bl lk_panel\n"
    "    mr 3, 30\n"
    "    lwz 30, 0x18(1)\n"
    "    lwz 31, 0x1C(1)\n"
    "    lwz 0, 0x24(1)\n"
    "    mtlr 0\n"
    "    addi 1, 1, 0x20\n"
    "    blr\n");

// the fighter entry whose form object has this WorkModule, -1 if none
s32 lk_entry_of(u32 wm)
{
    u32 fm = W32(FM_PTR), n, e, k, fe, obj, acc;
    if (!wm || !fm)
        return -1;
    n = W32(fm + 0x18);
    if (n > ENTRIES)
        n = ENTRIES;
    for (e = 0; e < n; e++) {
        fe = W32(fm + 0x24 + 4 * e);
        if (!fe)
            continue;
        for (k = 0; k < W32(fe + 0xDB4) && k < 8; k++) {
            obj = W32(fe + 0xDC0 + 4 * k);
            if (obj && (acc = W32(obj + 0xC)) && W32(acc + 0x28) == wm)
                return (s32)e;
        }
    }
    return -1;
}

float lk_var(u32 wm, u32 write, float value)
{
    s32 e = lk_entry_of(wm);
    if (e < 0)
        return 0.0f;
    if (write)
        lk_keep[e] = value;
    return lk_keep[e];
}

static const char *const NAMES[] = {"lkaura_mc", "lknum_mc"};
static const u8 LENS[] = {9, 8};

static u32 child(u32 clip, int name)
{
    u32 pool = W32(FLX_POOL), atom;
    if (!clip || !pool)
        return 0;
    atom = ((intern_t)FLX_INTERN)(pool + 0x24, NAMES[name], LENS[name]);
    if (!atom)
        return 0;
    lk_atoms[name] = atom;
    return ((find_t)FLX_FIND)(clip, &lk_atoms[name]);
}

// the slot's fighter object now (the trait badge's way), 0 if not Lucario / Mega Lucario
static u32 slot_fighter(u32 slot)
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
    if (!obj || (W32(obj + 4) != KIND_LUCARIO && W32(obj + 4) != KIND_MEGA))
        return 0;
    return obj;
}

s32 lk_level_of(s32 v)
{
    s32 n = v / 10;
    if (n < 0)
        n = 0;
    return n > LEVEL_MAX ? LEVEL_MAX : n;
}

u32 lk_frame_of(s32 level)
{
    return level >= LEVEL_MAX ? MAX_FRAME : 1 + (u32)level;
}

u32 lk_alpha_of(float fade, s32 level)
{
    float a;
    if (!(fade >= 0.0f && fade <= 1.0f))
        fade = 1.0f;
    a = 100.0f * fade;
    if (level <= 0)
        a = a * (float)DIM_ALPHA / 100.0f;
    return (u32)(a + 0.5f);
}

__attribute__((minsize)) void lk_panel(u32 panel)
{
    u32 i;
    for (i = 0; i < 8; i++) {
        u32 slot = panel + 0xC0 + PANEL_SLOT * i, obj, acc, wm, vt, icon, num;
        s32 n;
        if ((s16)W16(slot + 8) == 2 || (s8)W8(slot + 0xA) != KIND_LUCARIO)
            continue;
        if (!(obj = slot_fighter(slot)) || !(acc = W32(obj + 0xC)) || !(wm = W32(acc + 0x28)) || !(vt = W32(wm)))
            continue;
        if (!(icon = child(W32(slot + 0x5C), 0)))
            continue;
        n = lk_level_of(((get_int_t)W32(vt + WM_GET_INT))(wm, AURA));
        lk_level[i] = n;
        ((visible_t)FLX_VISIBLE)(icon, 1);
        {
            u8 ctf[12] = {100, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
            ctf[0] = (u8)lk_alpha_of(WF(slot + SLOT_FADE), n);
            lk_alpha[i] = ctf[0];
            ((colour_t)FLX_COLOUR)(icon, ctf);
        }
        if ((num = child(icon, 1))) {
            // sent every frame (a panel's clips are rebuilt between matches and replayed): goto, stopped
            lk_shown[i] = lk_frame_of(n);
            ((goto_t)FLX_GOTO)(num, lk_shown[i]);
            W16(num + 0x9C) = 1;
        }
    }
}
