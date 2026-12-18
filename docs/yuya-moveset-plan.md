# Yuya Fungami (ASBR) in Smash 4: the moveset plan

The user's design for Yuya, written down as they describe it, before anything is built. Converted model and animations come
from ASBR (docs/xfbin-conversion.md); the moves are mapped with the Moveset Mapper (docs/moveset-mapper.md). Trait:
Technical (on hold, docs/moveset-mapper.md; Kirby's copy waits for the next Kirby MSC rebuild).

## Decisions

- **Base fighter: Rosalina & Luma** (`rosetta`, Luma = `tico`), **in a new character slot** (docs/new-fighter-slot.md),
  not replacing Rosalina. Luma is already a separate object with its own model, motion and hitboxes that can act away
  from its owner: it becomes **Highway Star**. Rosalina's own moves are replaced or retuned.
- **Stats:** the user sets Yuya's fighter_param themselves.
- Rosalina / Luma is not yet in reference/port_bases.json: its traps as a base for a new slot (Luma's own files, its
  article / fighter kind ids, its sound and effect banks, the slot's ids) are to be found and recorded there first.

## Mechanics

1. **Stand on / off (toggle).** Shield + special switches Highway Star on and off; the same input does both.
   - On the ground: from shield (+ special).
   - In the air: shield starts an air dodge; special in its first few frames cancels it into the switch.
     **The user: the air dodge can be cancelled into Stand on / off up to frame 5** (frames 1-5 of the air dodge).
     Phase 1 left it out (ground only); the user's test: "Shield + Special turns off too, but only on the ground".
     Built in the phase 1 fix (fighters/yuya/README.md, "The air switch"): the cancel ends the dodge's invincibility,
     no limit per airtime (as Smash 4's air dodge), he falls normally during the switch, a landing finishes it as the
     ground toggle.
   - Open: the exact air dodge window; whether the cancel uses up the air dodge / keeps its invincibility; whether the
     ground input also works when both are pressed at once from standing / walking / dashing; the switch's animation
     (ASBR's summon / dismiss) and whether he can act during it; cooldowns or anything forcing the Stand off; whether
     the state carries over a lost stock.
2. **Stand Rush.** Pressing shield during a move that allows Stand Rush in ASBR splits them: Highway Star finishes
   that attack on his own while Yuya moves separately, as in ASBR. When Highway Star's attack finishes, Yuya is in
   Stand off.
   - Only on the moves that allow Stand Rush in ASBR (the user). ASBR's data marks them: cancel-mask bit 0x4000 open
     during a Stand-mode attack (tools/asbr_prm.py `stand_rush`, docs/xfbin-conversion.md). Yuya has two, matching the
     community movelist:
     - "Highway Star!" (forward punch barrage; `PL_ANM_SPA_S_10`, anm `spa_05`): rush window anm frames 11 - 26.
     - "Sniff sniff sniff!" (rising / downward chop; `PL_ANM_SPA_S_12`, anm `spa_07`): anm frames 11 - 22.
     No normals, jump attacks or other specials allow it. Unsure: whether the window's last frame is included.
   - **Start pause (the user, as in ASBR):** starting Stand Rush briefly pauses the game, as ASBR does; Yuya and
     Highway Star freeze too (the user chose ASBR's way), only his start effect, tint and sound play. Length and what keeps moving to be read from ASBR's code
     (`ccPlAct_StandRush_Start`, the `ecmn_stand_rush00` effect); the Smash 4 side needs a "stop everyone else for N
     frames" command (Stage_Freeze stops only the stage, Time_Scale slows everyone). Read and designed in
     docs/stand-rush-pause.md:
     - ASBR's pause is its global hit-stop: 15 ticks, which is 30 frames at 60 fps.
     - In ASBR, Yuya and Highway Star freeze too; only his start effect, tint and sound play.
     - The proposed Smash 4 command is `World_Stop(Frames, Keep)`: Keep 4 matches ASBR as read, Keep 7 matches this
       bullet's first wording. **Decided: Keep 4** (the user: Yuya and Highway Star freeze too, as in ASBR), so
       `World_Stop(30, 4)` at the start of the Stand Rush start status.
   - **Hit during Stand Rush (the user, as in ASBR):** the Stand is turned off and Highway Star vanishes at once,
     ending his attack. A hit on Highway Star counts (it is a hit on Yuya). He does not come back when Yuya
     recovers: Yuya is in Stand off. (ASBR's Switch code does the same: its hit handler ends Stand Rush and clears
     Stand mode first; docs/asbr-stand-code.md, question 6.)
   - Open: what Yuya can do
     meanwhile (move only, or anything, Stand-off moves included); whether hits on Highway Star during the rush hurt
     Yuya (as in ASBR).

## The user's answers (build questions)

- **Name:** "Yuya Fungami", subtitle "Speed King". (Renamed "Yuya" at the user's request, Dec 18.)
- **Grab and throws:** his ASBR grab (`atk_nage_str`) for grab / dash grab / pivot grab, ASBR's forward throw
  (`atk_6nage_hit`) and back throw (`atk_4nage_hit`), in both forms. Still open: pummel, up and down throws.
- **Stand toggle:** no cooldown; it has its own startup and end lag (ASBR's `STY_S_IN` / `STY_S_OUT`); the Stand
  state does not carry over a lost stock (he respawns in Stand off).
- **Highway Star's hurtbox, as in ASBR:** only during his attacks (on the attacking limb), including Stand Rush and
  his traveling specials while he's away from Yuya; a hit there hurts Yuya.
- **When Yuya is hit:** Highway Star **vanishes on every hit**, light flinches included, as in ASBR (the user chose
  ASBR's way). In ASBR, any hit on Yuya while he is out plays one of Highway Star's `DMG_S_*` entries, and every one
  of them starts with `STAND_DISAPPEARANCE`: docs/asbr-stand-code.md, question 1. He comes back when Yuya can act
  again, with the Stand still on if it was on when the hit landed. Exception: a hit during Stand Rush turns the Stand
  off, so he stays away.
- **Facial animation:** wanted for Yuya and Highway Star (so the bone budget needs solving, not dropping the face).
- **Costumes:** ASBR's four colours now; more later.
- **Sounds:** ASBR's voice files.

## How ASBR does its Stand (read from the game's files)

Source: Yuya's and Highway Star's move data (`4fgm01prm` / `4hws01prm`, patch220), with the command names from
ASBR.exe's readable data (its `ME_*` names are stored in opcode order; every opcode named before sits at its place
there; `tools/asbr_prm.py` names them now). ASBR.exe's code is encrypted by its Steam DRM wrapper (the JAPI copy too:
byte-identical), so what the code does with each command is read from the names and where they are used, not seen.

- **A character of its own, tied to Yuya.** Highway Star has his own model, animations and move data (`4hws01`); the
  exe names a `ccCharacter_Stand` class with its own damage spheres (`characterStand::m_damageHitSphere`) and attack
  spheres. Every Stand-mode move of Yuya's has an entry of the same name in Highway Star's data, played with it.
- **He follows Yuya by default.** Moves where he goes out turn following off and bring him back: `STAND_FOLLOW_OFF`
  at the start, then `STAND_FOLLOW_ON` + `STAND_GOBACK` (S5M, S5H, "Highway Star!", "Sniff sniff sniff!", "It still
  remembers your scent!", "Attack by following their scent!", the Stand-off up special, the command throw). His
  position relative to Yuya is a preset offset per mode (`STAND_OFFSET_SET STAND_MODE` / `NO_STAND_MODE`, reset with
  `STAND_OFFSET_RESET`; Highway Star's `STAND_MODE` preset is (40, 50, 10), set in his constructor in the Switch code)
  and `STAND_RESET_POS` snaps him back.
- **No hurtbox while he is just standing by.** In every idle, walk, dash, jump, fall, landing, crouch, guard and
  dodge animation, Highway Star's three hurt spheres (`trall`, `neck`, `spine`) are switched off on frame 0. They
  come on only in his attacks, sized and moved onto the attacking limb for the active frames (`DMGHIT_SET_OFFSET` /
  `SET_SIZE` on the bone, then reset): the attack extends what can be hit. (That a hit there damages Yuya is the
  usual fighting-game rule and fits "an extension of his hurtbox"; the Switch code registers Highway Star's hurt
  spheres with Yuya as their owner, which confirms it up to the last step: docs/asbr-stand-code.md.)
- **When Yuya is hit, Highway Star vanishes.** Every one of Yuya's hit, launch, knockdown, bound, dizzy, grabbed and
  KO animations starts with `STAND_DISAPPEARANCE`, and so do Highway Star's own hit animations. (How he comes back
  afterwards is not in the move data. The Switch code shows it: Stand characters' damage actions save "Stand out" on
  entry and, on leaving, bring him back with Stand mode on if it was saved on: docs/asbr-stand-code.md, question 2.)
- **Read from the Switch code** (docs/asbr-stand-code.md, with addresses): while following, Highway Star snaps to
  Yuya's position plus the offset every frame (no easing); `STAND_GOBACK` N eases back with (remaining / total)^3.32;
  the toggle's lag is just the `STY_S_IN` / `STY_S_OUT` animations, no cooldown; a hit during Stand Rush ends it with
  the Stand put away; `DMGHIT_SET_SIZE` / `SET_OFFSET` read three ints at +0x38 / +0x3C / +0x40, and an empty name
  changes all three hurt spheres.
- **Summon and dismiss:** `PL_ANM_STY_S_IN` draws him (`STAND_DRAW_ON`) and turns his hurtbox state on;
  `PL_ANM_STY_S_OUT` stops drawing him at its end (`STAND_DRAW_OFF`).
- **Pushing:** `STAND_BODYHIT_SEPARATE_ON` in his idle, the command throw and the HHA: his body collision kept
  separate from Yuya's (exact meaning not confirmed).
- Yuya's own attacks also stretch his own hurtbox onto the attacking limb (e.g. 5L: `spine` moved on frames 4-5).

What it means for Smash (proposed): Highway Star as Luma kept with Yuya by Yuya's code (follow on by default, off and
back for the moves above, his offset per mode); no hurtbox in his idle / movement; his hurtbox on only in his attacks,
and a hit there taken by Yuya; Highway Star gone the moment Yuya is hit, back when Yuya can act again (Stand still
on); summon / dismiss with the STY animations.

## Highway Star is linked to Yuya

From the user: **"Highway Star and Yuya should be practically linked together."** Read as: Highway Star stays with
Yuya every frame (his position from Yuya's, as the ASBR clips put both at the same origin; Yuya's facing); he shares
Yuya's hitlag, hitstun, grabs and KO; no AI, physics or falling of his own. He moves apart only in Stand Rush and the
moves where he travels out (then returns), and is gone in Stand off. Being researched: Luma held to Yuya, or Highway
Star as part of Yuya's own model (extra bones and meshes shown while Stand is on) with an article only for his travels.

## Highway Star's hurtbox

From the user: **when Highway Star is hit, Yuya takes the same hit**, as if Highway Star were an extension of Yuya's
hurtbox (the same damage, knockback, hitstun and hitlag, applied once). Highway Star has no HP or KO of his own. While
Stand is off he has no hurtbox at all. How it is built (extra hurtbox parts on Yuya that follow Highway Star, or a hit
on Luma forwarded to Yuya) is being researched (docs/yuya-build-plan.md).

## Items while Stand is on

From the user: **items Yuya throws while Stand is on are thrown from Highway Star** (from his hand / position, not
Yuya's). How is being researched (docs/yuya-build-plan.md).

## Stand on and Stand off are two forms

From the user: **Stand on and Stand off have different stats** (fighter_param: speeds, jumps, weight, etc., which
the user sets) **and different idles, rolls, spot dodge, falling and jump animations.**

- **Rolls:** Yuya's rotate animations, ASBR's axis step: forward roll `bas_axis_front` (`PL_ANM_BAS_AXIS_FRONT`),
  back roll `bas_axis_back` (`PL_ANM_BAS_AXIS_BACK`), 13 anm frames each. Front / back is read from the names; swap
  them if they look the wrong way round. In Stand on, Highway Star plays his own `4hws01_bas_s_axis_front / back`
  with them (the same entries).
- **Spot dodge:** Yuya's Flash Cancel, ASBR's `PL_ANM_BAS_CANCEL` (`bas_jojo_01_lp`, 50 anm frames) then
  `PL_ANM_BAS_CANCEL_ED` (`bas_jojo_01_ed`, 5). Far longer than a spot dodge: trimmed or sped up when mapped.
- **Idle, jump and fall in Stand on: ASBR's own** (the user). ASBR's Stand mode plays Highway Star's
  `PL_ANM_BAS_S_*` (`4hws01_bas_s_nut`, `_nut_jump`, `_jump`, `_jump_front / back`, `_jump_lp` as `BAS_S_FALL`,
  `_jump_front_lp / back_lp`, `_land`, `_walk_*`, `_dash_front`, `_air_recovery`, `_crouch*`, `_step_*`; shield
  `GRD_S_*`). Yuya's own PRM has no Stand-mode body basics (no `BAS_S_` entries, no `bas_s_` clips), so his body plays
  the same `bas_*` clips as in Stand off (read from the PRM: the game falling back to them is inferred, not seen).
  Stand-on idle / jump / fall are therefore Yuya's `bas_*` with Highway Star's `BAS_S_*` beside him, paired by entry
  (`PL_ANM_BAS_X` with `PL_ANM_BAS_S_X`, `PL_ANM_GRD_X` with `PL_ANM_GRD_S_X`; the few without an entry, such as
  `grd_s_nut_lp`, by name: `rules/asbr_4fgm01.json`, Moveset Mapper v0.5.2). Walk, dash, turn, crouch and shield the
  same way. Everything else the two forms share (hurt, throws, taunts, ledge, getup ...) is "the same as Stand off" in
  the mapping and built once.
- **Stand summon / dismiss (the toggle's animations):** `PL_ANM_STY_S_IN` (Yuya `atk_s_5h`, Highway Star
  `sty_s_in`) and `PL_ANM_STY_S_OUT` (Yuya `atk_s_5m`, Highway Star `sty_s_out`).
- **Built as:** the Stand state picks the motion (the fighter's MSC replaces the motion the common statuses play:
  Wait / Escape / Jump / Fall with the Stand-on slot when Stand is on) and the stats (to research: Shulk's Monado
  Arts are Smash 4's own precedent for changing a fighter's speeds, jumps and weight mid-match; else an exe hook that
  reads a second fighter_param row while a flag is set, rollback-safe, i.e. the flag in the snapshotted state).
- Open: the Stand-on and Stand-off stats (the user's), and the other Stand-on idles (Wait2, Wait3: the user's pick).

## Moves

| Smash 4 move | ASBR move |
|---|---|
| Jab | 5M |
| Up tilt | 5L |
| Down tilt | 2M |
| Forward smash | 5H |
| Down smash | 2H |
| Neutral air | JL |
| Forward air | JH |
| Down air | JM |
| Neutral special | "Come on, haggle with me a little more." (ASBR 214 + L / M / H): `PL_ANM_SPA_03` `spa_03` (start), then one of three angles: `PL_ANM_SPA_05` `spa_03_01`, `PL_ANM_SPA_06` `spa_03_02`, `PL_ANM_SPA_07` `spa_03_03` (5 hits each) |
| Side special | "It can appear and disappear freely..." (ASBR 22 + L / M / H): `PL_ANM_SPA_02` `spa_02` |
| Down special | "I got you!" (ASBR 236 + L / M / H): `PL_ANM_SPA_01` `spa_01` |
| Up special | "I figured out what kind of trap it is!" (ASBR 623 + L / M / H): `PL_ANM_SPA_04`, Yuya `spa_04` with Highway Star's `4hws01_spa_04` (his three-hit rising chop: hits on anm frames 8, 13, 18) |

How the names were matched to entries (the PRM has no names): ASBR's command list (jojowiki, All-Star Battle R / Yuya
Fungami) gives each skill's input and behaviour, and the PRM shows which entry fits. `PL_ANM_SPA_03` spawns three
different skill objects (`4FGM_SLOT_03 / 04 / 05`), the three angles; `PL_ANM_SPA_02` spawns `4FGM_SLOT_02` three times
(the three distances); `PL_ANM_SPA_04` is the only Stand-off special Highway Star appears in, with three hits; that
leaves `PL_ANM_SPA_01` (footprints, `4FGM_SLOT_01` then `4FGM_SLOT_10`) for "I got you!".

**Stand-off specials, from the user** (all built in MSC):
- **Neutral special ("Come on, haggle with me a little more.")**: Highway Star's footprints kick from near Yuya.
  Charged for more distance; the charge is released when the button is let go and can't be stored. Aimed at ASBR's
  three set angles: up (ASBR's Light, anti-air), forward (Medium) and low with Yuya crouching (Heavy). Not a projectile
  (it can't be reflected or absorbed). Startup (ASBR's command list): L 18, M 24, H 18, which the Smash version keeps
  for an uncharged release. Which clip is which angle: `spa_03_02` is forward (its slower startup matches Medium's 24
  frames against 18); `spa_03_01` up and `spa_03_03` low are read from the order and are to be checked by looking at
  the clips.
- **Side special ("It can appear and disappear freely...")**: footprints appear in the air ahead and stomp down 5
  times. Charged for more distance, up to half of Smashville (ASBR's buttons set the distance, L < M < H).
- **Down special ("I got you!")**: in ASBR, footprints run along the ground at high speed, homing in on the opponent
  (they can leap at an airborne one), and on contact cling to them and drain nutrients (health) over time. Built with
  named defaults (fighters/yuya/README.md "Stand-off specials"), to be tuned.
- **Up special ("I figured out what kind of trap it is!")**: works very much like the Stand-on up special (charged,
  aimed in any direction, Highway Star travels and can grab a ledge and pull Yuya to it, no helplessness), with this
  move's animation and Highway Star's three-hit chop.

- Not yet chosen: forward tilt, up smash, up air, back air (ASBR gives Yuya no up or back attacks; the user decides
  later), grab and throws. Unused so far: 2L.
- The table above is **Stand off**. **Stand on has its own, different set of normals** (only a small overlap with
  Stand off). The Stand state picks which set a move uses.

**Stand on** (ASBR's Stand-mode moves: each has Yuya's clip `4fgm01_atk_s_*` and Highway Star's `4hws01_atk_s_*`; in
the air Yuya has one clip, `atk_s_8l`, for all three, and Highway Star has his own 8L / 8M / 8H):

| Smash 4 move | ASBR move |
|---|---|
| Jab | Stand 5L |
| Forward tilt | Stand 5M |
| Down tilt | Stand 2M |
| Forward smash | Stand 5H |
| Down smash | Stand 2H |
| Neutral air | Stand JL |
| Forward air | Stand JM |
| Down air | Stand JH |
| Up air | Zero Suit Samus's up air, done by Highway Star (not Yuya): her animation retargeted onto his skeleton |
| Dash attack | "Attack by following their scent!" (the user's 236S): `PL_ANM_SPA_S_15` (Yuya `spa_05`, Highway Star `spa_09`, his hit on anm frames 8 - 14), and on a hit its follow-up `PL_ANM_SPA_S_16` (Yuya and Highway Star `spa_09_hit`) |
| Side special | "Highway Star!" (forward punch barrage; `PL_ANM_SPA_S_10`, Yuya and Highway Star `spa_05`; Stand Rush in its window, anm frames 11 - 26) |
| Neutral special | "Shut up already, you idiot!" (the command throw, confirmed by the user: `PL_ANM_SPA_S_13`, Yuya and Highway Star `spa_08_str`, his grab on anm frame 16, then `PL_ANM_SPA_S_14` `spa_08_hit`) |
| Down special | "Sniff sniff sniff!" (`PL_ANM_SPA_S_12`, `spa_07`; Highway Star hits on anm frames 11 - 13, COLLAPSE; Stand Rush in its window, anm frames 11 - 22) |
| Up special | "It still remembers your scent!" (`PL_ANM_SPA_S_11`, `spa_06`; Highway Star hits from anm frame 15 to 24), reworked as a recovery: see below |

- Up air: Yuya holds one of his existing Stand-on aerial poses meanwhile; the hitboxes start as Zero Suit Samus's own
  up air hitboxes placed on Highway Star's bones, tuned later.
- The dash attack has no Stand Rush (ASBR's move doesn't allow it).
- The dash attack's follow-up (`PL_ANM_SPA_S_16`) plays only when the lunge connects (a hit; MSC switches to it on the
  hit), as in ASBR.
- **Up special ("It still remembers your scent!")**, from the user:
  - **Chargeable and aimable.** Charging sets how far Highway Star travels: at full charge about the width of
    Smashville (measure it from the stage's collision when building). Usable on the ground and in the air.
  - **Highway Star's travel:** he goes in the aimed direction; aimed at the ground, once he touches it he keeps
    sliding along it.
  - **Yuya meanwhile:** holds a pose and falls slowly. The slow fall only happens the first time it is used in the
    air (once per airtime, reset on landing / ledge, like a stall limit); after that he falls normally.
  - **Ledge:** Highway Star can grab a ledge during the attack. Yuya then travels to Highway Star and ends hanging on
    that ledge.
  - **No helplessness:** he is not put in special fall after it, whether or not Highway Star reaches a ledge.
  - Built in MSC: Highway Star as his own moving object, the charge, a ground-contact check that turns his travel
    into a slide, a ledge check on him, Yuya's pull to the ledge into a cliff catch, and the once-per-airtime slow
    fall.
  - **Aim:** any direction.
  - **Charge:** released when the button is let go; it can't be stored.
  - **Opponents:** Highway Star keeps going through anyone he hits.
  - **Yuya's pose:** any Stand-on aerial attack pose (a held frame of `atk_s_8l` / `8m` / `8h`), picked in the Mapper.
  - Still open: the slide's length and speed once he lands (assumed: it uses up what is left of the charge's
    travel distance).
- Open (Stand on): the rest of Stand
  on (up tilt, up smash, back air, specials, grab).
- **Cancel chain (like ASBR's L > M > H > special):** jab > tilt > smash attack (no charge) > specials.
  - Only on hit or on shield (not on whiff), from the moment the hit connects; any direction; steps can be skipped
    (jab > smash, tilt > special...); the chain only goes forward (assumed: no step twice).
  - A smash attack chained into doesn't charge; one started outside the chain charges as usual.
  - Normals chained into (a tilt or smash reached through the chain) have lower knockback than when used on their own.
    Specials chained into keep full knockback (the chain's finisher). For now 0.6x base knockback and growth on every
    chained normal (the user, provisional: one setting, easy to change or replace per move when tuning). Built as a "chained" flag set by the cancel (MSC) that the move's ACMD tests to pick its lower
    knockback hitboxes.
  - In the air: any aerial that hits (or is shielded) can cancel into a special; aerials don't chain into each other.

## How it is built (outline, to be detailed once every move is described)

- One shared system: the Stand state (on / off) and Highway Star as Luma's object. Each move is either "Yuya alone"
  or "Highway Star attacking" (the converted clips' `@` companion files are Highway Star's side of a move).
- MSC for the state, the switch status, the shield / air dodge checks, Stand Rush's split and its end; ACMD and the
  Mapper's mapping for the moves themselves.
- Rollback: everything in the fighter's own state and the game's heap (deterministic), as every mod here.
