# Yuya Fungami: build plan (research pass)

How to build Yuya (JoJo's ASBR, `4fgm01`) as a new fighter kind on Rosalina & Luma's base, with Highway Star
(`4hws01`) as Luma (`tico`). The moveset and ASBR's Stand behaviour are in `docs/yuya-moveset-plan.md` ("How ASBR
does its Stand", "Highway Star is linked to Yuya", "Highway Star's hurtbox", "Items while Stand is on"). This file is
the engineering side: what Rosalina's code does, what we change, where, and in what order.

The user's choice: **Highway Star stays a separate entity (Luma), pinned to Yuya**, like a Stand in ASBR. The
model-bones alternative (Highway Star as extra bones of Yuya's model) is only kept as a comparison and fallback (§B).

Addresses are cross_f.rpx v288 (`build/cross_f.rpx`). MSC line numbers are mscdec output of vanilla
`fighter/rosetta/script/msc/{rosetta,tico}.mscsb` (decompiled to scratch; not committed). "Native" means
code in the RPX; "MSC" means the fighter's / weapon's mscsb, which we can rewrite freely.
Unverified readings are marked *(inferred)*.

---

## 1. Rosalina as a base

### Fighter side (kind 0x27, `rosetta`)

| What | Where |
|---|---|
| Specializer singleton / vtable | 0x10554A58 / 0x101431B0. Real slots: +0x8 0x02F7262C (setup: installs callback objects 0x10143024 / 0x101430CC into the module at [fighter+0x7264]+0x44, fields +0x2C8 / +0x53C; calls 0x02F71F78, 0x02F72068), +0x40 0x02F72760, +0x48 0x02F72A0C, +0x58 0x02F72ADC, +0x70 0x02F72BF4, +0x78 0x02F72EFC, +0x120 0x02F731F8, +0x130 0x02F7380C, +0x138 0x02F72FB4 |
| Descriptor | 0x103E8700: motion info 0x103EB5D4 (main table 0x103EB630, 0x253 entries), article list 0x101434C8, status table {0x103EC948, 0x15C}; words +0x2C / +0x30 = 5 / 0x3E9 (generic, same as Mario's) |
| vl | load 0x02EA80BC / unload 0x02EA6618, slot mgr+0x11B8; Luma's block is vl group 17 at slot+0x160 (`reference/fighter_param_vl/Rosalina_and_Luma.csv`: HP 50, respawn 750 f, KB +15%, fatal launch x1.3, off-stage 120 f, offset Y 6 / Z 8, max distance 50) |
| AI | 0x02E02E78 / 0x0275B87C |
| Own statuses | 0x152-0x15B (MSC, registered in func_2243); 0x159 = the no-Luma Luma Shot |
| Motions | folders body / bodyentry / bodyresult / bodyroutemap; pacs main, lhand, rhand, rosettapt2, rosettasw1 (+ face in result) |
| Skeleton | model.vbn 117 bones; jtb table 0 = the 26 standard, table 1 = [0x40 TicoN (parent RotN), 0x41 FaceN] (joints 1001 / 1002) |

**Articles** (list {0x101434D0, 4}; entry = {weapon kind, max, spawn callback}):

| id | article | kind | max | callback (weapon create 0x02C073A8 at) |
|---|---|---|---|---|
| 0 | tico | 0x9A | 1 | 0x02F73F6C (0x02F741E8) |
| 1 | pointer | 0x9D | 1 | 0x02F74264 (0x02F74330) |
| 2 | ring | 0x9C | 3 | 0x02F74368 (0x02F74524) |
| 3 | powerstar | 0x9E | 1 | 0x02F74564 (0x02F74630) |

Starpiece 0x9B is tico's own sub-article (list 0x1018380C → {0x9B, 6, 0x031E9DF4}, create at 0x031EA0DC);
meteor 0x9F belongs to the powerstar. Weapon descriptors (switch 0x0320D934): tico 0x104216E8, starpiece
0x104212D8, ring 0x10421270, pointer 0x10421220, powerstar 0x103459B4, meteor 0x10345974.

**How Rosalina talks to Luma:** never through LinkModule. Her MSC calls her own native specializer commands
`BattleObject(0x3e8, 0x4cc..0x4d4)` (rosetta.c 36481-36942): 0x4cc "is Luma available" (0 → status 0x159),
0x4cd cancel, 0x4ce, 0x4cf(charge ratio) Luma Shot launch, 0x4d0(lr, stick) Luma's facing / direction,
0x4d1 / 0x4d2 / 0x4d3(status, next, frames) / 0x4d4 the down-special / command forwards. Native code then sets
Luma's state; Luma's MSC reads it.

### Luma side (weapon kind 0x9A, `tico`)

| What | Native or MSC | Where |
|---|---|---|
| Spawn at battle start | **MSC, common part keyed on the kind** | `sub_entry_uniq_process_init` (rosetta.c func_2161, ~35148): `else if (global1 == 0x27) ArticleModule(0x2710, 0)`. A new kind 0x4A never spawns Luma unless its own MSC does |
| Motion list | data | 0x10183814 = {0x10421320, 121 motions}; files `fighter/rosetta/model/tico`, `motion/tico/main.pac` (77 omo, `FitRosettaTicoMain*`) |
| Params | native get_param 0x031EC7F0 | reads [mgr+0x11B8]+0x160, i.e. **the owner kind's vl slot** → a copied kind must load a vl with a group 17 (kind_expand loads the base's, so this holds) |
| Specializer (vtable 2) | native, 0x031E3170-0x031EC834 (~38 KB) | vtable 0x101833C0: +0x1C 0x031E3460 (hurtboxes from vl, by analogy with Mii Gunner's), +0x34 0x031E35F8 (kinetics *(inferred)*), +0x3C 0x031E3854, +0x54 0x031E8CC8, +0x5C 0x031E7144, +0x64 0x031E3A3C, +0x74 0x031E4238 (7 KB: per-frame follow / AI *(inferred)*), +0x7C 0x031E5EA0, +0xA4 0x031E6930, +0xAC 0x031E6D60 (hit events 7 / 0x2A), +0xE4 0x031E6ECC (per frame; writes int 0x10000014), +0xEC 0x031E6F44, +0x104 0x031E6370, +0x10C 0x031E6804, +0x14C 0x031E8C68, +0x15C 0x031E32D0, +0x1C4 0x031E8AF4. vl reads at 0x031E3898, 0x031E3AD4, 0x031E3F4C, 0x031E4684, 0x031E46E4, 0x031E684C, 0x031E8A28, 0x031EC478 |
| Following, AI, catching up | native (no LinkModule / follow code in tico.c) | the specializer above |
| Statuses | MSC, 50 (0x32), func_44 `sv_set_mem(1, {pre, main, exit}, status, fn)`; change = func_18(status) | 0 entry → 0x16 wait; 1 dead wait; 2 rebirth; 3 KO; 4 hidden return; 0x16 / 0x1C / 0x21 wait / fall families; the rest attacks, Luma Shot, damage |
| Damage, HP 50, launch | native | +0xAC / the generic weapon damage path with vl HP; KO is a native flag 0x20000016 that the damage statuses poll (func_118 → func_18(3)) |
| KO | MSC status 3 | effect 0x3270012, sounds 0x4a40055 / 0x4a50066 (flag 0x20000015) → status 1 |
| Respawn timer | MSC status 1 (func_53 / 54) | AreaModule off, invisible, `HitModule(0x2710, 3)`; countdown int 0x11000003 = vl 0x14000007 (750) **only when the previous status was 3**; flag 0x20000014 holds it at 0; < 0 → status 2 |
| Rebirth | MSC status 2 | BattleObject(0x3ef), visible, motion 1 → 0x16 |
| Hidden return | MSC status 4 (func_65-67) | BattleObject(0x3e9 / 0x3ea), invisible, `HitModule(0x2710, 3)`, `PostureModule(0x2714, x, y, z)` to work floats 0x4 / 0x5, then func_45 → 0x16 / 0x1C / 0x21; exit: BattleObject(0x3eb), visible, `HitModule(0x2710, 0)` |
| Hurtbox | data + MSC | vl group 5 of the tico block; whole on/off `HitModule(0x2710, 0 / 3)`; per part `HitModule(0x2712, part, state)` |
| Hard-coded ids | MSC | effects 0x3270012 / 0x3270013; sounds 0x4a40053-0x4a40055, 0x4a50066. **add_fighter rewrites ids in ACMD only**: a copied tico MSC must have these rewritten by hand |
| Model | data | 14 bones (TransN RotN HipN LLegJ LFootJ RLegJ RFootJ WaistN EyeN HeadN LArmJ LHandN RArmJ RHandN), jtb table 0 only (14); nud / nut / metal / moi / sb / jtb / xmb / material_anime_eyelid.pac |

Common MSC also has ~32 `== 0x27` tests (e.g. rosetta.c ~15065, ~24440); apart from the spawn at 35148 they test
item kinds or empty global6 cases, so a new kind takes the defaults there.

The traps are recorded as `reference/port_bases.json` "rosetta".

---

## 2. The Stand toggle, and A. hits on Highway Star go to Yuya

**No exe change is needed** for the toggle, the hiding, the never-KO and the hurt-sharing; all of it is MSC on our own
copies (Yuya's MSC, our tico kind's MSC) plus data. One optional per-kind vtable change (§2.3) and none on shared code.

### 2.1 Luma pinned to Yuya (the user's option 1)

- **Own weapon kinds.** `weapon_expand.py` gives kind 0x4A its own tico (and starpiece if kept) weapon kind, loading
  from `fighter/yuya/model/tico` / `motion/tico`, with its own MSC. extra_kinds.json record: base `rosetta`
  (0x27), kind 0x4A, UI 68.
- **Spawn:** Yuya's MSC entry status calls `ArticleModule(0x2710, 0)` itself (common MSC only does it for 0x27).
- **The pinned status** (new, in our tico MSC; the default when following): each frame read the owner's position and
  facing through the position variables (`docs/position-variables.md`: slot positions 0x0F000020 + 4×(slot−1) + n;
  owner VARs 0x0F000340 + 8s + n, the pattern of `tools/cementoss_articles_msc.py` `cm_find_owner`), add the
  per-mode offset Yuya publishes in his VARs (ASBR's `STAND_OFFSET_SET`; zero for most moves since ASBR's clips
  share the origin), and `PostureModule(0x2714, x, y, z)` plus the facing. Kinetic: none (no gravity, no ground
  check, no AI). Highway Star's clip plays on Luma with the same frame as Yuya's (`MotionModule` set-frame from
  Yuya's frame VAR), so a move's two clips stay in step.
- **Follow off** (ASBR `STAND_FOLLOW_OFF`: Stand Rush, the specials' travel): Yuya sets a VAR; the tico status stops
  copying the position and moves by its own MSC (speed / target from Yuya's VARs). `STAND_GOBACK` = a return status
  that lerps back, then re-pins; `STAND_RESET_POS` = snap.
- **Native code fighting the pin.** If tico's native per-frame code (+0x74 0x031E4238 follow / AI, +0x34 kinetics)
  still moves him, turn those slots off for **our** tico kind only with weapon_expand's per-kind vtable copy
  (`"nop2"`, as Mario's fireball in port_bases.json). No hook on shared code, nothing outside snapshotted state:
  rollback-safe. Which slots: test in game, starting with +0x74, then +0x34, +0xE4.

### 2.2 Hidden on damage / grab, shown when Yuya can act; never KO'd

- Yuya's MSC sets a "Stand hidden" VAR at the start of every damage, capture, dead and rebirth status (the same
  set ASBR's `STAND_DISAPPEARANCE` marks: in common MSC these are the `sub_status_*` damage / capture families
  his mscsb gets from the base) and clears it when he reaches an actionable status (wait / fall / landing /
  `CancelModule` window) with the Stand on. One VAR write per status change: cheap.
- Our tico MSC's "hidden" status (a rewrite of status 4): invisible, `HitModule(0x2710, 3)`, pinned, no
  hitboxes (`AttackModule` clear). Leaves to the pinned status when the VAR clears, on the same frame (ASBR's
  `STAND_DRAW_ON` / `PL_ANM_STY_S_IN`).
- **Stand off** (the toggle) is the same hidden status with its own VAR; Stand on plays Highway Star's appear
  clip (`PL_ANM_STY_S_IN`) and off his leave clip (`PL_ANM_STY_S_OUT`) on Luma.
- **Never KO'd, no respawn timer:** our tico MSC never polls 0x20000016 (no func_118), drops statuses 1 / 3 to a
  re-pin (no countdown, no KO effect / sound), and Luma has no hurtbox of his own (below), so the native HP / launch
  path is never reached. Pinned, he can't leave the blast zone alone; if a stage still kills him, the dead status
  re-pins at once (no 750-frame timer). Rosalina's `BattleObject(0x3e8, 0x4cc..)` commands are not used.

### 2.3 Highway Star's hurtbox (coordinator's A)

Requirement: a hit on Highway Star = the same hit on Yuya, applied once; Highway Star has no HP, no KO; no hurtbox
while the Stand is off, and in ASBR none in idle or movement either (only the attacking limb, in the active frames).

**Route 1 (chosen, zero exe): the hurtbox is Yuya's.**
- Luma's own hurtbox is always off: `HitModule(0x2710, 3)` in every tico status (or an empty vl group 5 for our tico
  block; or nop2 +0x1C 0x031E3460 so none are built). So the native Luma damage, HP and launch never run.
- Yuya's vl group 5 gets extra hurtbox entries on **proxy joints**: new jtb table-1 bones in Yuya's skeleton
  (`HS_hand_r`, `HS_hand_l`, `HS_foot`..., one per Highway Star attacking limb ASBR's `DMGHIT_SET_OFFSET` names).
  Off by default (`HIT_NODE` = ACMD 0xF13BFE8D / handler 0x02BD89C4 → HitModule vt+0x1C4 op 0x2713;
  MSC `HitModule(0x2713, joint, state)`), on only in the active frames ASBR's prm turns them on.
- Their position comes from the motion: in follow-on moves Highway Star's limb track (Luma's clip, same origin) is
  baked onto the proxy joint in Yuya's omo by the motion converter. So the box sits on Highway Star's hand.
- A hit there is a hit on Yuya: one object, one hit, his percent, weight, hitstun and hitlag, his hitbox ids for
  multi-hit rehit rules. Nothing to forward, nothing to de-dupe, nothing to snapshot.
- Follow-off moves (Stand Rush travel): Yuya's MSC owns Luma's position (Luma reads it from Yuya's VARs, so there is
  one source of truth) and moves one proxy joint there with a ModelModule joint op. Ultimate-port-guide trap: joint
  ops 0 / 1 / 7 append an override entry per new joint with no capacity check: at most one or two joints. Hits on
  Highway Star during Stand Rush do hurt Yuya (the user), so the proxies stay on there; and any hit during Stand Rush
  ends it with the Stand off: Luma hidden, Yuya in Stand off, no return when he recovers (the user, as in ASBR).
- Hiding needs nothing extra: the proxies are off outside attacks, and damage statuses clear them (verify that
  node states reset on status change; if not, Yuya's damage-status hook turns them off).

**Route 2 (fallback, exe): forward Luma's hits.** At the victim dispatch: 0x02C21360 fills the hit info (+0x2C
attacker id, +0x44 hitbox copy, +0xC damage, +0x10 knockback), 0x02C251D8 / 0x02C25100 dispatch to the victim's
vt+0xD4 0x02C25318 (r27 victim accessor, r28 hit info); knockback vector stored at 0x02C25BF4, hitstun at
0x02C25C88. The knockback is computed for Luma (weight, percent) before this point, so substituting Yuya needs
the upstream victim choice (not traced) and an attacker-side de-dupe so one hitbox can't hit both. Rollback-safe
if written as a pure redirect, but much more work and risk; only if Route 1 fails.

### 2.4 Linked (coordinator's B): pinned Luma vs part of Yuya's model

| | Luma pinned (chosen) | Highway Star as bones of Yuya |
|---|---|---|
| Position | MSC copies Yuya's position each frame; follow off per move | exact, free |
| Facing, hitlag, hitstun | facing copied; hitlag: Luma's clip must freeze when Yuya's does (copy Yuya's frame each frame: free) | free |
| Grabs, KO | hidden on Yuya's damage / capture / dead (§2.2) | free (hidden with a visibility group) |
| Travel / Stand Rush | natural: Luma moves on his own | needs bones far from the body, root motion tricks |
| Model / bones | separate model, own 14+ bone budget | 152 more bones on Yuya: over the budget |
| Hit-sharing | proxy joints on Yuya (Route 1) | free |
| Matches ASBR | yes (separate entity, offsets, go-back) | partly |

The user chose the left column.

---

## 3. Items thrown from Highway Star

- **How Smash 4 positions a thrown item:** ACMD `THROW_ITEM` (0x307D6993, index 0x225, handler 0x02BEC1A4)
  sends event 7 through accessor+0x64 vt+0x234 → ItemModuleImpl throw_item 0x02C47668 (vtable word 0x10107EA8):
  gets the held item (0x02C458CC), 0x03026604, then `Item::fall(item, speed, &dir)` 0x03032D78 (at 0x02C479A8).
  No position write there: the item leaves from where it is held, the haver joint (fighter_param bone-ID words
  0xA4 / 0xA5) *(inferred)*. Variants: THROW_ITEM_OFFSET 0x50730439 (0x02BEC7CC, event 0x15 with 2 floats),
  _OFFSET_MOTION 0x2F20B6C7 (0x02BEC960), _REFLET 0xBFE18BE1 (0x02BEC360), Throw_Item2 0x6E053790 (0x02BEC238).
- **Cheapest, rollback-safe (zero exe, zero MSC):** in Stand-on item motions (item throws, item attacks), the
  motion converter bakes Yuya's `RHaveN` / `LHaveN` tracks onto Highway Star's hand (same origin; Luma pinned with
  no offset in those moves). The item is held and released at Highway Star's hand. Stand off: Yuya's own hands.
- **Fallback (exe):** 0x02C479EC (vtable word 0x10107EB0) is ItemModule "warp held item" (calls `Item::warp`
  0x0303207C). A per-kind check in the THROW_ITEM handler (kind 0x4A and Stand VAR on) calls it with Luma's hand
  position first. Its MSC selector was not found; finding it would make this an MSC-only fix.

---

## 4. Separate stats per Stand form (Shulk's Monado Arts)

- Shulk (kind 0x2F, singleton 0x10554AA8, vtable 0x101442A0): 0x02F7B3A4 (from 0x02F7CC30) builds one table per art
  from fighter_param (+0x44 / +0x48 / +0x4C / +0x60 via 0x02C5483C) and his vl group 13 ([mgr+0x11D8]+0xFC), using
  record templates 0x10143EF4 / 0x10143FCC (param ids 0x3000158-0x300015D, 0x3000016, 0x3000018, 0x3000019,
  0x300001B, 0x3000014, 0x3000001, 0x3000003, 0x3000007-0x300000B + a multiplier), memcpy'd (0x04B811C0) to static
  0x10554AAC + 0x348 × art (in .data/.bss: snapshotted).
- **The mechanism is generic, in every fighter's WorkModule** ([fighter+0x726C], ctor near 0x02F1B390): +0x1534 table
  pointer, +0x1538 count, +0x153C disable byte, +0x1540 = 6 × 0x1C per-category arrays. An art sets them
  (0x02F7B7CC); 0x02F1D3A4 applies the table (if flags 0x20000046 / 0x20000016 allow) through 0x02F1C354(table,
  count, 0, 0, &+0x1540, f1, 1, 3), multiplying category-3 stats in place (records 0x18 bytes {u32 id, f32 mul,
  lerp}). The refresh (~0x02F1D8A0 / 0x02F1D97C) runs 0x02F1BF88 / 0x02F1BCEC (reset), 0x02F1C6FC (equipment),
  0x02F1CC4C, 0x02F1D3A4, 0x02F1D520. get_float 0x02F1DBE4, set_float 0x02F1DC04. Other users of +0x1534:
  0x0245EF48, 0x024B87AC, 0x0276360C, 0x0277E9EC, 0x027B1978, 0x02CAA07C, 0x02E4A6B0, 0x02EED834, 0x02F420A4,
  0x02F44EA8.
- **So a fighter-agnostic two-stat-set switch is possible**, three ways, cheapest first:
  1. MSC `WorkModule` set_float on the 0x03xxxxxx stats at the toggle *(to test: the refresh may overwrite it;
     kirby_stat_cave's comment says category-3 stats are shared, this reading says per-fighter; check first)*.
  2. The generic table: a Stand-on table of multiplier records (StandOn / StandOff ratios) in cave data, a tiny
     cave command that sets +0x1534 / +0x1538 and calls the refresh. Pointer in the WorkModule (heap, snapshotted),
     table constant: rollback-safe. Shulk's own art switching shows it works mid-match.
  3. Extend `tools/kirby_stat_cave.py`'s get_float hook (0x0200F628 / 0x02F1DBE4) with a per-stat multiplier profile
     for kind 0x4A keyed on a Stand int (stateless, chained with Kirby's and Hero's). Int stats need a get_int
     counterpart.
- Which stats change is the user's answer (questions below).

---

## 5. A non-Ultimate new kind from ASBR

`ultimate_port.py` needs Ultimate's nusktb and vl.prc at `init`, so it can't build Yuya as is; Cementoss (MHUR via
UE4 on Mario, `fighters/cementoss/`, `tools/ue4_fighter.py`, `cementoss_build.py`) is the non-Ultimate precedent.
`docs/moveset-mapper.md` steps 1-8 are the outline; the pipeline (generalising ue4_fighter's `build_motions`) isn't
built yet.

| Step | Tool | Gap |
|---|---|---|
| Kind 0x4A, base rosetta, UI 68 | `tools/add_fighter.py`, `kind_expand.py`, `tools/extra_kinds.json` | none (0x27 isn't on kind_expand's avoid list) |
| Own tico / starpiece / extra articles | `weapon_expand.py` (+ `nop2`) | the folder: add_fighter copies article folders only with "weapons" / `--articles` |
| tico MSC ids | by hand | add_fighter rewrites effect / sound ids in ACMD only; tico.c has hard-coded 0x327xxxx / 0x4a4xxxx / 0x4a5xxxx |
| Model (Yuya, Highway Star) | `tools/xfbin.py` (parse_nud reads ASBR's NDP3 / NTP3), `tools/nud.py`, `tools/nut.py` | a skeleton writer from xfbin's bones (vbn + jtb from the bone map below); `ultimate_fighter.py`'s nusktb path is Ultimate-only |
| Motions | ue4_fighter-style `build_motions` from the converted FBX (`mm051/fbx_sr`) | **the main gap**: an ASBR anim → omo converter onto our skeleton, with the Highway Star bakes (proxy joints, HaveN) |
| Scripts | `tools/moveset_mapper.py`, `tools/asbr_prm.py` (prm → hitboxes, Stand / hurtbox commands) | ASBR prm → ACMD writer (hitbox fields per `reference/spreadsheets/`) |
| Cancel windows | — | ASBR's own cancel frames per move into vl group 1 byte 2 (the Ultimate rule's equivalent) |
| Specials / Stand MSC | msclang | all new (statuses, pinned tico, toggle) |
| Stats | — | from the user (no Ultimate vl.prc) |
| Effects, sounds | `fighter_own_bank` (Cementoss) | ASBR's effects are CC2's format: rebuild or reuse Smash effects |
| Portraits, result_param, win cameras | ultimate_port's steps | callable directly; the camera needs our own clip |
| Check | `tools/port_check.py` | its Ultimate-only checks (C1 against motion_list, ...) need a non-Ultimate mode |

---

## 6. Model

- **Converters:** ASBR's xfbin holds NDP3 NUDs (CC2 variant) and NTP3 textures: the Smash 4 family.
  `tools/xfbin.py` `parse_nud` reads them; `tools/nud.py` writes NUD; `tools/nut.py` writes NTP3 (DXT1 / DXT5 /
  RGBA8). No vbn writer from xfbin bones yet (the gap above).
- **Yuya keeps his own skeleton** (178 bones, 11 meshes), renamed to the game's names: trall → TransN, 4fgm01t0 →
  RotN, pelvis → HipN, spine → WaistN, spine2 → BustN, neck → NeckN, head → HeadN, clavicle → ShoulderN, upperarm →
  ShoulderJ, forearm → ArmJ, hand → HandN, **l / r wep d → L/RHaveN**, thigh → LegJ, calf → KneeJ, foot → FootJ,
  toe0 → ToeN, ThrowN new. The 26 standard bones first in jtb table 0; everything else (and the Highway Star proxy
  joints) in table 1, never table 0 (ultimate-fighter-port.md; Sephiroth test 20). NUD header 0x0C / 0x0E bone
  range; rigged polygon flag low byte 4.
- **Bone budget:** `--max-bones 136` is the safe figure, 172 has worked (Sephiroth). 178 + proxies is over: drop
  the ~73 face bones (indices 8-80) if facial animation isn't wanted, or keep a subset.
- **Highway Star as Luma's model** (152 bones, 9 meshes, acc1 clumps bod2 / disk1 / disk3 / leg1_l / leg1_r / leg2
  / line1): his own skeleton, renamed to Luma's 14 names where they exist (TransN RotN HipN ... RHandN); tico's jtb
  is table 0 only (14 entries) *(check whether tico code reads more joints)*; his ~74 face bones dropped or kept.
  Luma's per-frame code reads joints by id (EyeN etc.): keep those 14 names.

---

## Phased build plan

| Phase | Work | Size |
|---|---|---|
| 0 | User answers (below); trace the tico vtable slots that move Luma (+0x74, +0x34, +0xE4) in game | small |
| 1 | Kind 0x4A on rosetta (extra_kinds, add_fighter, own tico weapon kind with nop2), Yuya spawns Luma | small |
| 2 | Skeleton writer xfbin → vbn / jtb; Yuya and Highway Star models (nud / nut), bone budget | medium |
| 3 | Motion converter ASBR → omo (both skeletons), with the bakes (HS proxies, HaveN); ModAnimNames | large |
| 4 | Tico MSC rewrite: pinned, follow off / go back, hidden, Stand on / off clips, no KO / no timer, ids rewritten | medium |
| 5 | Yuya's MSC: toggle, hide VAR on damage / capture / dead, offsets / follow VARs, specials, Stand Rush | large |
| 6 | Hurtbox proxies (vl group 5 + HIT_NODE per move), item bakes | small-medium |
| 7 | ACMD from ASBR prm (hitboxes, cancel frames, effects / sounds), stats, Stand stat switch | medium-large |
| 8 | Effects, sounds, UI (portraits, result_param, win camera), port_check non-Ultimate mode, test, package | medium |

**Phase 1 built** (`fighters/yuya/README.md`): kind 0x4A on rosetta with weapon kind 0x1AB (`tools/yuya_cave.py`,
exe_chain step `yuya`), Luma pinned by MSC alone (every tico status the pinned idle, the position set every frame by
global14; no vtable slot nulled: confirmed in game, the user: "The luma stays glued to the same spot next to the
user, no jitter", and a real Rosalina's Luma is unaffected), the Stand
toggle (shield + special), Highway Star hidden on every hit / grab / dizzy / KO / respawn with the Stand flag kept
through the hit, Stand off after a lost stock. Behaviour checked in the interpreter (`tools/yuya_msc_test.py`).

**Next Yuya release (the user): his UI, alongside more than UI** (the next phases' work, not a UI-only package):
- Portraits in every set the base's port uses (chr_00 / 10 / 11 / 12 / 13 / 40 / 90, chrn_11 / 12 / 40 / 41, stock_90),
  made from ASBR's own art where it exists: `ui/btlsel/char/bu_4fgm01` (the select bust), `csel_support_4fgm01`,
  `ui/playerCard/icon_s/icon_s_4fgm01` (small icon), `playercard_bg_4fgm01_01-03`; else rendered from his converted
  model (as Giga Mac's). The hexagon framing measured against the base's (ultimate_portraits.py --reframe; the
  CSS-face and preload checks U3 / U4 / U6).
- Name plates from ASBR's `name_l_4fgm01` / `duel/name/*/name_4fgm01` where the style fits, else drawn; melee.msbt
  already says "Yuya Fungami" / "Speed King".
- A JoJo series symbol (series_cave.py --add, logo_to_mark.py in the vanilla grey style), the Rosalina series
  replaced.
- The user's chara.lm with the select screen's count frame in their connected style (port_check R6), result_param
  panel and win cameras, the announcer call (ASBR's `title_call_char_4fgm01` if usable), the victory fanfare record.

## Risks

- **Native tico code still drives Luma** (follow, AI, catch-up, distance limit of vl 50) after nop2: needs tracing
  of 0x031E4238 and friends; worst case more slots to null or a native follow fight. Main unknown.
- **Native code that assumes the owner is Rosalina** (callbacks 0x10143024 / 0x101430CC in her setup, the
  0x4cc-0x4d4 commands, AI 0x02E02E78): the new kind inherits her specializer; anything that reads her statuses
  from Luma's side may misbehave with Yuya's.
- **Proxy hurtbox positions** in follow-off moves rely on a ModelModule joint op (the no-capacity-check trap).
- **Hurtbox node state across status changes** unverified (a proxy left on would make an invisible hurtbox).
- **Stat switch:** category-3 per-fighter vs shared contradicts kirby_stat_cave's comment; test before choosing.
- **Item release point** is inferred (haver joint), not read from code.
- **Bone budget** (Yuya 178 bones) and the motion converter, the biggest piece of new tooling.
- **AI:** Rosalina's CPU AI expects Luma Shot etc.; Yuya's CPU needs its own (tools/Sm4shAIEditor).

## Questions only the user can answer

1. Stand-on and Stand-off stats (which change: speeds, weight, jumps...).
2. Do hits on Highway Star during Stand Rush / the specials' travel hurt Yuya?
3. Toggle details: input, air use, cooldown, startup / endlag, does the state carry over a lost stock?
4. Yuya's facial animation: wanted (costs ~73 bones)? Highway Star's?
5. Costumes: ASBR col0-col3 only, or more?
6. UI name and subtitle.
7. Sound sources (ASBR voice / sfx, or others).
8. The open moves: forward tilt, up smash, up air, back air, grab and throws.
