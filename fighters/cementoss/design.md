# Cementoss: the user's design

Collected from the user's messages (2026-11-29). Source game: My Hero Ultra Rumble (MHUR), character Ch101: UE4
psk / psa / png rips in the user's Drive zip `Cementoss_Ch101_effects_missing.zip` (game data: never committed).
Not an Ultimate port: the Ultimate-port rules apply only where they make sense (no Ultimate files exist for him).

## Basics

- New fighter kind on **Mario's base**. Trait **Shooter** (`docs/character-traits.md`, `kirby_copy_trait()`).
- Universal mechanics as for every fighter (CLAUDE.md): roll-off (Hero's implementation, 2.2 / 1.0), reverse tilts,
  tilts / down smash / shield out of run etc.
- **Damage scale:** Smash % = MHUR damage / 7.5.
- **Orientation:** MHUR animations are made from behind (third person). In Smash he faces mostly to the side, turned
  slightly toward the camera, like most Smash attacks.
- **Effects (the user, after v3.1 is planned):** add his effects and trails, from MHUR's own effect data (Ch101's
  Cascade systems, textures and meshes), with MHUR's colours. Until then none were built.
- **Voice lines:** his skill voice lines are MHUR's MAX-level lines (the user), not level 1's.
- **v3.3 (the user's playtest list, README "v3.3"):** blocks half health, x2 from his moves; jab 1 further; forward air:
  a 51-unit box, buffered out of ground attacks (last 8 frames), hovering / no landing lag, x3 hitstop; beta KOs ~118 %
  always his way, sections 60 % wide, 8 a wall; stairs step by step, turnable in the start, descending held down; up
  air slower (+6), Ness's head scale, KB x0.8; down throw 30 / KBG 120; down air autolink + bigger sweetspot + a reliable
  bounce; pummels faster and on the held fighter; gamma's stall; jab 3 KBG 160; faces by look; the up special's voice
  a pool of low-level lines.
- **v3.2 (the user's decisions):** effects at MHUR's MAX-level looks (L3 / gamma's L4), gameplay at level 1; no
  skill-name popups, no Plus Ultra effects yet. Trails: his MHUR melee keeps its slash arcs; a borrowed (or Mario's)
  move whose source had a swing trail gets MHUR's arc in its place (its timing and bone), one whose source had none gets
  none; hit sparks and landing dust kept. Face rig restored (MHUR's face bones, keyed from his fa poses, a blink).
  Voice: the L lines (ground / air sets), the up special says MHUR's support callout (SpAction1to*) as the stairs start.
- **v2.2 (the user's Cemu bugs, `bugs_v2.md`)**: MHUR's own data wherever it exists (timing, cancel windows, damage /
  hit kinds, block meshes and sizes, magazines, move ratios); taunts actionable from frame 1 with their line kept;
  MHUR's random voice pools; beta built as attached sections; growth pushes fighters; blocks breakable; the aim never
  behind and smooth; the skill HUD 2.5x, nearer the portrait.
- **Crawl** (the user, after v2): he crawls with MHUR's crouching walk (Ch000 co153_CrouchFront / co154_CrouchBack),
  as Smash 4's crawlers do; speed MHUR's crouching move rate 0.6 x his walk speed unless the user gives one (v2.1).
- **Art:** the user sends the menu / card / HUD art. Until then, placeholders that REUSE existing assets (his MHUR GUI
  pngs, the game's own UI). Do not make any art.

## Normals

- **Jab:** 3 hits = MHUR ground melee 1, 2, 3 (`at001_Attack1`, `at002_Attack2`, `at003_Attack3`). MHUR damage 20 / 30
  / 25 -> 2.7% / 4% / 3.3%.
- **No forward tilt:** a forward-tilt input does the jab.
- **Forward air:** MHUR air melee 1 (`at011_AttackAir1`), 60 -> 8%. Tracking range MHUR's, translated: the nearest
  opponent in front of him within 5000 cm x 0.13048 = 652.4 units (MHUR's aiming assist distance; the melee's target is
  the nearest aimed-at character, 180-degree range): he homes in on them during MHUR's chase window only, then keeps the
  momentum the tracking gave him. `at012_AttackAir2` is not assigned.
- **Crouch / crouch walk:** his MHUR crouch and crouching walk (Smash's squat / squat-walk). Not in Ch101's animation
  folder (MHUR's crouch is probably a shared animation set): asked the user for it.
- **MHUR's shared animations (base character Ch000, the user's export):** crouch / crouch walk (co150-co156), getting
  hit (dm102-dm124, dm019 / dm020 / dm023 / dm029), down and get-up (dm030 / dm031 / dm101, dm080 / dm081), stun /
  grabbed / frozen (dm040, dm055 / dm060 / dm061, dm065-dm067, dm050), roll / tech / items (co050_AvoidF,
  co055_PassiveAir, co160-co163) replace Mario's retargeted ones (Smash's timings kept).
- **Air tech (MHUR's co055_PassiveAir):** tumble recovery only (after hitstun ends, while tumbling: no combo
  breaking), on the Jump button. Defaults: replaces the double jump in tumble (the double jump stays available),
  ~10 frames intangible, act from ~frame 16, speed x0.3 at the start, once per airborne stint.
  As in MHUR, the tech moves him a small distance in the direction held when he techs and gives a very small speed in
  that direction (defaults: launch momentum x0.3, a ~12-unit shift over ~8 frames, then +0.5 units/frame; neutral: no
  shift).
  The invulnerability does NOT linger into his next move (the user corrected this): only during the flip itself.
- **Moves from other fighters (the user, v3.0):** each with its source's own Smash 4 animation (retargeted) and ACMD:
  - Up air: Ness's up air, every hitbox at angle 350, more hitstop (default hitlag x1.5).
  - Down air: Sonic's up air turned so his head is at the top and his legs chop downward. Sweetspot on the legs sends
    the opponent up with medium-low growth and bounces Cementoss (like Greninja's down air); sourspot on the feet and
    lower ankles: no bounce, a weak spike.
  - Neutral air: Villager's neutral air.
  - Pummel: Peach's jab 1 / jab 2 (alternating).
  - Down tilt: Ganondorf's down tilt with less startup (default: the first hit at 70 % of Ganondorf's frame).
  - Back throw: Incineroar's (the Ultimate port's). Forward throw: Roy's. Down throw: Bowser's with more knockback
    (default KBG x1.25). Up throw: Donkey Kong's (the normal throw, not the cargo carry).
- Everything else: Mario's moves for now (the user gives more later).

## Wall run (the user, after v2.4; planned for v2.6)

Based on how Iida runs on walls in MHUR and on the "Wall Runner" T.U.N.I.N.G. (the user): take its behaviour and
values from MHUR's data for Iida / that tuning where they exist.

- Dashing or running while holding the dash's direction carries him on, up walls and other surfaces (cement blocks
  too), like Pikachu's Thunder Jolt following the terrain: up walls and over the top onto the floor above (walls and
  ledges; not along ceilings), for at most 7 seconds.
- MHUR's rules for the rest: its wall-run data (ParamDB / DB ActionParam: WallCrawl speeds 50 -> 700 cm/s over 0.4 s,
  turn spans, WallJump height 250 / speeds 600 -> 500 / span 0.4 s), Jump leaves with a wall jump, attacks / specials
  as MHUR allows them on a wall (Ch000's wall-crawl blueprints). Animation: his own RUN animation, turned to follow
  the surface (the user: MHUR's wall crawl is a different thing; not the Ch000 wall-crawl animations).
- Jumping off a wall run: his regular jump animation, carrying the wall run's momentum (the user).

## Specials (MHUR Quirk Skills)

All three are aimable while held (not up special) and make growing cement blocks **with collision**. The collision grows and expands
with the block (pillars rise, walls extend, slabs spread): never one fixed size. Each uses his
MHUR skill UI (icon with the reload shown on his HUD) and a **magazine**: a use spends one shot; shots reload one at a
time (after a delay); emptying the magazine gives the longer penalty reload. He uses level 1's values (the level-up
gimmick is cut); values per level are below (from the
website; the user may give others later).

- **Neutral special = alpha, Pillar Split** (`ab001_AimShotSmall`, the aiming poses `ai000`-`ai005` for the aim).
  Fires a cement ball that becomes a pillar where it hits; firing at his feet lets him ride the pillar up. Waits for
  the special button's release; aimed with the stick while held. His arm positions follow the aim (while held and in
  the release).
- **Side special = beta, Load-Bearing Wall** (the files' `AttackUnique1` set). Ground: `sa000` (arms up, slams hands
  to the ground) -> `sa001` (crouched, hands on the ground: hold loop) -> `sa002` (rise). Air: `sa010` (flip into a
  head-first dive) -> `sa011` (dive loop, until he lands) -> `sa012` (lands, slams into the crouch) -> `sa001` -> `sa002`;
  `sa013` = the air ending. On the ground or after landing it's holdable for a limited time; while held the stick
  steers where the wall's new sections grow: left / right along the stage, up / down into / out of the screen (Z), so
  a full ring can be built around him or an opponent. It can't steer back behind its starting point on the same line,
  except after turning into Z and coming back onto the stage plane, or onto his own body, where it goes around him
  (the user: around him, not through him). Collision is where the wall crosses the stage plane.
- **Down special = gamma, Structural Slab** (`sa040` ground, `sa050` air). Fires a cement ball that becomes a platform
  where it hits, or on hitting an opponent (the user likes that, v2.3). **Holdable for up to one second** (the user,
  after trying MHUR's no-hold version): while held the stick aims (front half only, arms follow); it fires on release
  or when the second runs out. **Tapped**, it fires at once toward the stick direction (neutral: straight forward).
  Pushes him slightly away from the aimed direction, a slight air stall, keeps his momentum and multiplies it slightly.
- **Up special = cement stairs** (the user, after v2.9): while the special button is held, stairs build diagonally in
  his facing direction, and he, and nearby opponents and teammates standing on them, ride them that way until the
  button is let go. The stick held up or down switches him between walking up and walking down the stairs. The stairs
  have collision and act as a slope; they build while the button is held and stay a few seconds afterwards. Cooldown
  14 s, starting when the move ends. He can act out of it quickly. Body animation: his special action
  (`sp000_SpecialAction0`) to START the stairs (the user); while he rides them, his walk (default). Defaults until the user says otherwise: stairs at 40 degrees; built and ridden at about
  his walk speed; at most 2 s of building; they stay 3 s after; usable in the air too (the stairs start under his
  feet); the cooldown shown on his skill HUD with MHUR's special-action icon (`T_ui_SpecialSkill_Ch101`); the steps 65 deep into the screen (the slab's depth, v3.1.1); the steps'
  look reuses his MHUR cement meshes (no new art).
- **Special action** (`sp000_SpecialAction0`, icon `T_ui_SpecialSkill_Ch101`): unused for now.

| | alpha | beta | gamma |
|---|---|---|---|
| MHUR damage Lv1-9 | ball 40,43,46,49,51,53,55,57,60; pillar 60,63,66,70,72,74,76,78,80 | 125,135,145,155,160,165,170,175,180 | ball 44,46,48,50,52,54,56,58,60; slab 73,77,81,85,88,91,94,97,100 |
| shots Lv1-9 | 5,5,5,6,6,6,6,6,7 | 1,1,1,2,2,2,2,2,3 | 2 |
| reload per shot (delay) | 2.5 s (1 s) | 4,4,4,3,3,3,3,3,2.5 s (1.5 s) | 9,9,9,8,8,8,8,8,7 s (1.5 s) |
| empty penalty (delay) | 8.5 s (2 s) | 4,4,4,6,6,6,6,6,7.5 s (3 s) | 12,12,12,10.5,10.5,10.5,10.5,10.5,9 s (3 s) |
| Lv4 / Lv9 | rounds+, size+ | rounds+, reload speed+, size+ | reload speed+, size+ |
| lasts | shot 2 s, pillar 30 s | wall 50 s | shot 2 s, slab 30 s |

Source: https://ultrarumble.com/character/101 (base values before role bonuses / tuning; 100 MHUR units = 1 m).
Not on the page: wall / pillar / slab health and sizes (to choose).

## Order of work (the user)

v1 slot / model / normals (sent); v2 specials + real assets; ~~v3 = level-up cards + level-up menu~~ (cut by the
user); then his particle effects from MHUR's Cascade data; Plus Ultra after.

## Level-up cards: CUT (the user, 2026-11-29)

The level-up gimmick (cards, the level-up menu, levels 1-9) is cut. Every special stays at **MHUR level 1** for good
(the user): level 1's sizes, damage, shots, reloads and penalties from the table above; the Lv4 / Lv9 columns are
reference only. The skill HUD shows no level.

## Plus Ultra

- Own gauge on his HUD. Fills only from damage he takes (not shield damage): full after 185%.
- With a full gauge, Attack + Special during hitstun or shieldstun uses it.
- Animations: `co180_PlusUltraBegin` / `co181_PlusUltraBeginAir`, `at103_KillAttackStart`, `at102_KillAttackLoop`,
  `at100_KillAttack`. What it does: the user explains later.
