// Mewtwo's executable cave (tools/mewtwo_cave.py builds it: clang --target=powerpc -mcpu=750, linked at CAVE).
// fighters/mewtwo/README.md "Time Stacks HUD".
//
// THE TIME STACKS HUD (mw_panel): the damage panel's update (InfoGadgetDmg vtable +0x3C, 0x100871D8 + 0x3C) is
// pointed at mw_panel_hook, which runs the update it replaced (mw_head.prev: Cementoss's cem_panel_hook in cem16,
// which chains Greninja's gauge, the trait badge, then the game's 0x02661808) and then mw_panel. For every panel slot
// (panel + 0xC0 + 0x30C0 x i) showing a live Mewtwo (kind 0x33; the slot's own kind byte +0xA and the fighter object's,
// the trait badge's way), the clip `mwclock_mc` (tools/mewtwo_hud_flx.py: the clock icon, in every panel sprite 1 - 4,
// alpha 0) is shown, its child `mwnum_mc` sent to frame 1 + stacks (0 - 9; frame 11 "9+" past 9), stopped. The stacks
// are his int 0x210000DB (the user's mewtwo.mscsb: +1 per hit in the neutral / side special's windows, spent at 6 or
// more), read as his MSC reads it: WorkModule get_int (vtable +0x84). Alpha: the panel's own fade (slot +0x250, 0.2 -
// 1: the clip is no child of the faded parts) x 100, x DIM_ALPHA / 100 at 0 stacks.
// Other fighters' panels are never touched (alpha 0 from the flx). A missing clip is skipped.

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
#define KIND_MEWTWO 0x33
#define PANEL_SLOT 0x30C0u
#define SLOT_FADE 0x250u
#define FLX_INTERN 0x032CB1B8u
#define FLX_POOL 0x102FCAA4u
#define FLX_FIND 0x032CCAA0u
#define FLX_VISIBLE 0x032CDFFCu
#define FLX_GOTO 0x032CCC44u
#define FLX_COLOUR 0x032CDF80u
#define WM_GET_INT 0x84u                // WorkModule vtable: get_int(wm, id) (docs/native-notes.md)
#define STACKS 0x210000DBu              // the user's Time Stacks int
#define MAX_DIGIT 9
#define PLUS_FRAME 11                   // mwnum_mc's "9+"
#define DIM_ALPHA 55                    // at 0 stacks

typedef u32 (*intern_t)(u32 pool, const char *s, u32 len);
typedef u32 (*find_t)(u32 clip, u32 *atom);
typedef void (*visible_t)(u32 clip, u32 v);
typedef void (*goto_t)(u32 clip, u32 frame);
typedef void (*colour_t)(u32 clip, const void *ctf);
typedef s32 (*get_int_t)(u32 wm, u32 id);
typedef u32 (*update_t)(u32 a, u32 b, u32 c, u32 d);

// the region's header (first in it): the builder reads `prev` back to rebuild over itself
struct mw_head_t {
    u32 magic;                          // 'MW2H'
    u32 version;
    u32 prev;                           // the panel update this one replaced
    void *hook;                         // mw_panel_hook
};
u32 mw_panel_hook(u32 a, u32 b, u32 c, u32 d);
__attribute__((section(".mwhead"), used)) struct mw_head_t mw_head = {0x4D573248u, 1, 0, (void *)mw_panel_hook};

u32 mw_atoms[2];
// tests / a future diag: per slot, the last frame sent to mwnum_mc, the alpha, the stacks read
u32 mw_shown[8];
u32 mw_alpha[8];
s32 mw_stacks[8];

static const char *const NAMES[] = {"mwclock_mc", "mwnum_mc"};
static const u8 LENS[] = {10, 8};

static u32 child(u32 clip, int name)
{
    u32 pool = W32(FLX_POOL), atom;
    if (!clip || !pool)
        return 0;
    atom = ((intern_t)FLX_INTERN)(pool + 0x24, NAMES[name], LENS[name]);
    if (!atom)
        return 0;
    mw_atoms[name] = atom;
    return ((find_t)FLX_FIND)(clip, &mw_atoms[name]);
}

// the slot's fighter object (the trait badge's way), 0 if not a live Mewtwo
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
    if (!obj || W32(obj + 4) != KIND_MEWTWO)
        return 0;
    return obj;
}

u32 mw_digit_frame(s32 stacks)
{
    if (stacks < 0)
        stacks = 0;
    return stacks > MAX_DIGIT ? PLUS_FRAME : 1 + (u32)stacks;
}

u32 mw_alpha_of(float fade, s32 stacks)
{
    float a;
    if (!(fade >= 0.0f && fade <= 1.0f))
        fade = 1.0f;
    a = 100.0f * fade;
    if (stacks <= 0)
        a = a * (float)DIM_ALPHA / 100.0f;
    return (u32)(a + 0.5f);
}

__attribute__((minsize)) void mw_panel(u32 panel)
{
    u32 i;
    for (i = 0; i < 8; i++) {
        u32 slot = panel + 0xC0 + PANEL_SLOT * i, obj, acc, wm, vt, clock, num;
        s32 n;
        if ((s16)W16(slot + 8) == 2 || (s8)W8(slot + 0xA) != KIND_MEWTWO)
            continue;
        if (!(obj = slot_fighter(slot)) || !(acc = W32(obj + 0xC)) || !(wm = W32(acc + 0x28)) || !(vt = W32(wm)))
            continue;
        if (!(clock = child(W32(slot + 0x5C), 0)))
            continue;
        n = ((get_int_t)W32(vt + WM_GET_INT))(wm, STACKS);
        mw_stacks[i] = n;
        ((visible_t)FLX_VISIBLE)(clock, 1);
        {
            u8 ctf[12] = {100, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0};
            ctf[0] = (u8)mw_alpha_of(WF(slot + SLOT_FADE), n);
            mw_alpha[i] = ctf[0];
            ((colour_t)FLX_COLOUR)(clock, ctf);
        }
        if ((num = child(clock, 1))) {
            // sent every frame (a panel's clips are rebuilt between matches and replayed): goto, stopped
            mw_shown[i] = mw_digit_frame(n);
            ((goto_t)FLX_GOTO)(num, mw_shown[i]);
            W16(num + 0x9C) = 1;
        }
    }
}

u32 mw_panel_hook(u32 a, u32 b, u32 c, u32 d)
{
    u32 r = 0;
    if (mw_head.prev)
        r = ((update_t)mw_head.prev)(a, b, c, d);
    mw_panel(a);
    return r;
}
