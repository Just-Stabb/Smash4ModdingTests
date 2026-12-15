# Incineroar (`gaogaen`)

> Effect delay fix v1: no converted effect bank shipped yet, nothing to fix (his first effects build uses the fixed
> `vfxb_to_ptcl.py`).

A port of Ultimate's Incineroar (the user's `gaogaen.zip`: model/body c00-c07, the articles'
models (championbelt, monsterball, rope, rope2), motions, params, AI). New fighter kind `0x43`,
character id 61, UI name `Incineroar` (subtitle "Heel Pokémon"), base Bowser. Trait:
**Juggernaut**. Roll-off: the default 2.2 / 1.0 (Bowser's universal-mechanics scripts).

`fighters/gaogaen/port.json` (since lowmodels_v1: `ultimate_port.py init gaogaen --base koopa --kind 0x43 --ui-name
Incineroar --trait juggernaut`; the texture-id block was already registered, nothing else regenerated). Its
`model.max_bones` is 143, v1's count (below); its effects lists are init's, not used by any build yet.

## v1 (`build/incineroar_v1_test.zip`)

Slot + model + animations on Bowser's moves, built on Sephiroth v1's data:
- executable: the current pack's + `kind_expand.py` (3 kinds) + base effects / customs + weapons;
  `kind_expand_test`, `weapon_expand_test`, `base_effects_test`, `base_customs_test`: 0 failed;
- data: `add_fighter.py --only gaogaen` on Sephiroth v1's param / ui, `add_fighter_customs.py
  --only gaogaen`, `chara_layout.py --last 60`; the folder from Bowser with his universal-mechanics
  `game.bin` / `koopa.mscsb`;
- `tools/ultimate_fighter.py` with the `koopa` profile (Bowser's 24 mesh slots: the open eyelids
  ride with the body, each mouth shape takes one of Bowser's faces; Bowser's tail / horn / toe
  joints -> Incineroar's tail / ears / toes): 143 bones, all 8 colours, 300 motions (3 item ones
  fall back to Wait1).

Known: Bowser's up special hides the body (his shell); no fur physics or effects. (Corrected in v6: Ultimate has no
fur / flame physics for him; his belt flames are keyframed Horn* bones, see "## v6".)

## Texture-id fix v1 (`$S/fighters_texid_fix_v1.zip`, with the other new fighters)

Install over everything. User: with two new fighters in a match one drew with the other's textures (a P1 Steve, a P2
Squirtle in Steve's). Every port's model.nut used 0x40EB0000 + k in every costume and the game keys loaded textures
by id. His textures now have their own block, 0x40C30000 + 0x400 per costume (`tools/fighter_texture_ids.py`, registry
`reference/port_bases.json` `_texture_ids`): body c00-c07 (he had no low models: port_check M6; lowmodels_v1 below). Only the ids changed (pixels and every other byte the same:
`tools/fighter_texture_ids_test.py --package`); built with `fighter_texture_ids.py fix-package` over the installed
packages; `port_check` T1 / T2.

## Ported sound ids v1 (`$S/ported_sound_ids_v1.zip`): his own sound bank ids

nus3 loads one bank an id (docs/native-notes.md "Fighter sound banks: one bank an id"); a port keeping its base's bank
ids silenced the later player with the base (or another port on those ids) in the match. Every bank of a new kind
now has its own id (`tools/sound_bank_ids.own_id`, `reference/port_sound_ids.json`), its rows keep the base's ids
and the executable (`tools/sound_alias_cave.py` v2) gives his banks those ids as aliases; nothing else changes
(soundlabeltable, scripts, MSC, sequences: the same).
- **Banks:** Bowser's vanilla banks under his names (his folder had them unchanged: tools/add_fighter.py) with
  his ids: se 46064, vc 46065, cheer 46066, Final Smash se_common 46067; aliases Bowser's 2016 / 6013 / 6091 / 2017.
  Check: Incineroar vs Bowser.

## Low models v1 (`$S/lowmodels_v1.zip`, with Hero's and Sephiroth's): l00-l07, Ultimate's LOD

He had no `model/body/l00`-`l07` at all (port_check M6 ERROR: the off-screen magnifier and 8-player Smash draw them;
Squirtle was invisible in the magnifier without them). Every Ultimate costume of his has a low model (`lod.xmb`:
`gaogaen_fur_low` for `gaogaen_fur_high`, `gaogaen_belt_low` for `gaogaen_belt_high`); l00-l07 are that model
(40871 triangles for 43789):
- **his c00-c07 rebuilt** from Ultimate's files with today's converter (v1's shipped models aren't on disk): `run
  gaogaen model-c00 ... model-c07 motions` (motions: the face / eyelid packs) then `low-models gaogaen --own-ids`.
  Bowser's koopa profile, no table-1 joints (as v1), `--max-bones 143` (v1's count: today's converter keeps 147
  unlimited and folds Bowser's horn stand-ins HornBRa / HornFL / HornFR / HornR to reach 143). v1's own skeleton
  can't be compared; lNN carries its own skeleton / joint table, so it is consistent in itself, and the motions bind
  by bone hash (the same names);
- **textures under ids of their own** (0x40C32000 + 0x400 x NN): no id shared with his installed c00-c07;
- port_check gaogaen over the rebuilt c00-c07 + lowmodels_v1: M6 gone, no model / texture error. Left: **F1
  face-hidden** on the c00 / c01 face and eyelid packs (Bowser's keys: 11 motions hide every face mesh, his shell
  moves; 82 eyelid motions show no eyelid mesh on some frames, where his open eyes ride with the body, likely
  harmless) and M6 bones (143 > 138) on every folder: v1's own profile, the same in his installed cNN, not new here.
  Renders: `scratchpad/lowmodels/render/gaogaen_c00_c05.png`.
- Vanilla Bowser has no low models (34 vanilla fighters have l00-l07, Bowser, Mario, Kirby ... none), so how the game
  picks lNN for a kind isn't by the base alone (Mario-based Squirtle / Supamario were invisible without them): with
  lNN present he shows either way.

## Results panels v1 (`$S/results_panels_v1.zip`, every added fighter; over Byleth v17)

His loser panel on the results screen was empty: `param/ui/result_param.bin` frames each fighter's loser panel by model name (`gaogaen`, the kind's folder name: the executable's kind-indexed name table) and had no entry for him, so the scene used "missing" (all 0: the camera on its target). Now an entry, from Bowser's (the base):
- framing (APPROXIMATED, no Ultimate equivalent of the file): Bowser's eye (1, 10.5, 18) / to (-2, 13.5, 0) x 1.016 = eye (1.016, 10.67, 18.291), to (-2.032, 13.718, 0) (MVP / team offsets too; team_pos_scale_factor Bowser's 1.25): his head in j02lose (15.74) over Bowser's hunched J02Lose head (15.49; Bowser's bind-pose head is 21.46). His head sits upright, 20 % farther from the camera than Bowser's forward-leaning one: he may look smaller in his panel;
- win1 - 3 (APPROXIMATED: what the scene does at that frame isn't known, vanilla's are 80 - 100 % of each motion): 122 / 108 / 125: Bowser's 132 / 100 / 145 x his j02win1-3 (130 / 131 / 130) over Bowser's (141 / 121 / 151);
- his win cameras, which no package had: Ultimate's `camera/fighter/gaogaen/c00/j02win1-3` (camera-SSBU) converted to `motion/camera/result/gaogaen/1-3/camera_motion.omo` + `.vbn` (`ultimate_camera.py convert-dir`), where the result scene loads the winner's camera; the field of view isn't in the motion (the scene's own is used) and the format is Byleth v3's, not yet confirmed in game.
Built with `tools/result_param.py port` on Byleth v17's file (it keeps every vanilla entry and Byleth's byte for byte); every added kind's entry is in the one file. `port_check` R1 / R2: 0 errors over it. Not yet seen in game.

## Size (fighter_sizes_v1)

fighter_param (`tools/ultimate_stats.py` SIZE, from Ultimate's `fighter/common/param/fighter_param.prc`; until
fighter_sizes_v1 these were Bowser's): 44 scale 0.82 -> 1.0 (Ultimate's `scale`: the model is Ultimate's skeleton 1:1, so the size
in game is this x the model), 45 shield 16 -> 10.296 (Ultimate's shield_radius x 0.88: APPROXIMATED, the median Smash 4 /
Ultimate ratio), 48 tumble hitbox 5.6 -> 3.6036 (= 45 x 0.35), 49 effect_scale 1.7 -> 1.0 and 185 freeze_size 15.3 -> 11.2 (Ultimate's
effect_scale / ice_radius). docs/ultimate-port-guide.md "Stats"; `port_check` P4.

## Stats (fighter_params_v2, `$S/fighter_params_v2.zip`): Ultimate's, no longer Bowser's

His row still had all of Bowser's movement stats (`port_check` P1 ERROR). Now the pipeline's own mapping (`python3
tools/ultimate_port.py stats gaogaen FP_IN FP_OUT`: `tools/ultimate_stats.py` MAP, from Ultimate's
`fighter/common/param/fighter_param.prc` entry `fighter_kind_gaogaen`, jump scale 1 / 1), on fighter_sizes_v1's file;
the size words (44 / 45 / 48 / 49 / 185) came out the same as fighter_sizes_v1 set them. Changed (word, Bowser's ->
Ultimate's): 1 walk accel 0.03 -> 0.05, 2 walk base accel 0.05 -> 0.1, 3 walk speed 0.858 -> 0.62, 7 ground friction
0.0577 -> 0.0513 (Ultimate's 0.114 x 0.45), 8 dash 1.0 -> 1.76, 9 run accel 0.0648 -> 0.09, 10 run base accel 0.04 -> 0.02,
11 run speed 1.792 -> 1.18, 12 jump squat 8 -> 3, 14 ground-to-air momentum 0.9 -> 0.75, 15 jump x max 1.0 -> 1.8, 16
air-jump x 0.9 -> 1.0, 17 full hop 33 -> 31.6, 18 short hop 15.7 -> 14.4, 19 double jump 32.61 -> 32.8, 20 air accel 0.04
-> 0.06, 22 air speed 1.0 -> 0.88, 23 air friction 0.0075 -> 0.015, 24 gravity 0.11 -> 0.126, 25 fall 1.39 -> 1.76, 26 air
brake y 0.0075 -> 0.015, 27 fast fall 2.224 -> 2.816, 28-32 landing lag n / f / b / hi / lw 20 / 24 / 40 / 28 / 40 -> 11 / 14
/ 11 / 8 / 16, 33 weight 130 -> 116, 81 jab 2 window 30 -> 24, 82 jab 3 window 0 -> 32 (unused while 263 is 2). Already
Ultimate's: 13 (0.9), 21 (0.01), 34 jumps (2), 86 / 264 (no rapid jab), 262 (combo kind hit), 268 (normal jumps).
- **263 jab count kept at Bowser's 2** (`port.json` `stats.override`) until v2: Ultimate's is 3, but his jab was still
  Bowser's moves (no Attack13 motion or script). v2 gives him jab 3 and drops the override (below).
- Not from Ultimate (no equal quantity, left as Bowser's): 39 / 40 soft / hard landing lag (1 / 5; Ultimate's
  landing_frame_light 1, landing_frame 3, landing_heavy_frame 8: not the same quantity, `ultimate_stats.REPORT`), 46
  shield break height 39.6 (Ultimate's shield_break_y 44: no fitted rule), 50 GFX size 2 (1.8), and every other word
  outside MAP / SIZE (camera boxes, items, footstool ...). 4-6 walk thresholds 0.2 / 0.5 / 0.75 are already Ultimate's.
- `port_check gaogaen` over the result: P1 - P4 clean (P2 INFO: the 263 override).

## v2 (`$S/incineroar_v2.zip`): his own moveset (Ultimate's scripts, specials, cancel windows), v1's bugs fixed

The whole fighter through the framework (`tools/ultimate_port.py run gaogaen ... --out $S/gao_build`), over the user's
install (v1 + texture-id / sound-id / low-model / results / size / stats fixes) and Persistent trails crash fix.

**Sources** (port_sources.json; the user's Drive files unzipped one to a directory under `$S/gao_src/`): Ultimate's
`fighter/gaogaen` motions + motion_list, `vl.prc` (`param_special_*`), the scripts (WuBoytH's lua2cpp dump; the
recompiled NRO `gen_nro_eh_o2` for the status code), `ef_gaogaen.eff` and `system/common/ef_common.eff`, the sound
bank (nus3audio), `fighter/common/param/fighter_param.prc`, and the ExeFS `main.bin` (port_sources ult_exefs) for
Revenge's rate. Not found: his fur physics data in a form Smash 4 takes (v6: there is none to find, the flames are keyframed); footage of his moves (none of the user's
clips is of him), so the effects are compared with Ultimate's files only (fx_render).

**v1's bugs (the user's install audited with `port_check`: 26 errors) and what v2 does:**
- Bowser's up special / shell moves hid his body (**F6** body-hidden, new check): Ultimate's specials on their own
  statuses (below); the profile's `shown` slots keep the body mesh shown in every material animation.
- Bowser's moves under his animations (**C1** cancel frames not Ultimate's): every move's script is now
  Ultimate's (scripts step: game / effect / sound / expression) and every vl cancel byte Ultimate's motion_list
  cancel frame (n 85, s_start 64, s_throw 80, shoulder 45, lariat 50, lw_start 59, lw 27, the Cross Chop parts 0);
  the MSC statuses he plays test `CancelModule(0x2713)`.
- No jab 3 (**M8** / P2 263 = 2): Ultimate's `Attack13` in slot 0x52 (`tools/extra_kinds.json` motions: the
  executable's motion table entry 0x52 = crc32 `FitKoopaBodyMainC00Attack13`, rpx 0x04BA38B0 = 0x004D1779 /
  0x04BA38B4 = 4), its script, and fighter_param 263 = 3 (Ultimate's). No rapid jab (Ultimate has none).
- Bowser's breath smoke on his Wait2 and other base effect scripts on Ultimate's motions (**E17** base-effects,
  new check, WARN): the scripts that start Bowser's own sets are emptied (`tools/gaogaen_build.py`).
- Bowser's leftover vl bytes on the special slots he doesn't play (**V1** 7 slots) and win waits / lose playing once
  (**V1** loop): the unplayed slots' scripts and bytes 2-5 zeroed; Ultimate's looping motions byte 0 = 0
  (`ultimate_acmd.py`).
- Effects that outlived their move (**E12**: belt fire, chop, final smoke): ended in the MSC (`gao_frame`) as
  Ultimate's `EFFECT_OFF_KIND` does (emission stops).
- Face / eyelid holes (**F1**): v2's rebuilt face pacs show no hole (F1 clean over v2); Bowser's eyelid pac is an
  overlay (its default shows none of its meshes), which port_check now skips.
- Alolan Whip's grab box with a fighter hitbox out (**S14**): the catch is Bowser's grab (target status 0xBE).
- Revenge's turns without the model's turn (**S26**): `PostureModule(0x1)` + `(0x2)`.
- The MSC (**C3**): rebuilt on Bowser's universal-mechanics source (`universal_mechanics.py fighters/koopa/koopa.c`
  compiles byte-identical to the user's installed `gaogaen.mscsb`: it is vanilla Bowser + today's universal
  mechanics), now `fighters/gaogaen/gaogaen.c`.
- Not fixed: fur physics (v6: Ultimate has none for him; the belt flames are keyframed, see "## v6"); Bowser's Final Smash (Giga Bowser) is still his; Kirby's copy is
  Bowser's.

**Specials** (`gaogaen.c` "Incineroar's specials", constants from `tools/gaogaen_build.py`, scripts by
`specials_acmd.json`; each slot plays the Ultimate animation `ultimate_fighter.py` KOOPA_MOTIONS puts there):
- **Darkest Lariat** (status 0x152, specialn / specialairn): Ultimate's script; movement from `param_special_n`
  (stick 0.075 a frame up to 0.5, brake 0.01; air rise 0.4, gravity 0.06 up to 1.1).
- **Alolan Whip** (Bowser's Flying Slam statuses): the catch (0x22D / air 0x229), the toss (SpecialSThrow 0x23D,
  status 0x15E), then the hit in status 0x161: SpecialSLariat (0x239) when special was pressed during the toss, else
  SpecialSShoulder (0x235). The throw lets go at the hit's frame (Throw_Specifier = the hit's numbers: Lariat 20 % at
  145, KBG 40, BKB 88; Shoulder 12 % at 105, KBG 34, BKB 128). APPROXIMATED: the timing choice (Ultimate's is the
  press timing against `critical_frame` 46 and the rope rebound), no ropes / rebound / Failure, the bystander hitbox
  of the Lariat dropped, the air version on the ground scripts.
- **Cross Chop** (status 0x154): start (armor 11.99 on frames 4 - 16: SpecialHiStart's damage-power flag), hover
  (`param_special_hi` turn accel 0.01, max 0.3, brake 0.12, a turn on the stick back), dive (4.7 at 302 degrees,
  5.3 at 307 from the air: `fall` / `for_air`), bound on landing (speed x 1.0 / y 1.3). APPROXIMATED: the air start's
  rise 1.34 (derived), `fall_2` vectors unused, no 35-frame end landing.
- **Revenge** (status 0x155): stance frames 8 - 28 (FLAG_STANCE_START / END) super armor; a hit there is taken back
  off his percent, he turns to the attacker (nearest opponent) and plays the counter (0x251 / air 0x231); air
  stance keeps 0.7 of his fall speed, the counter falls 0.02. **The rate** is Ultimate's ExeFS code
  (main.bin 0xaba000 - 0xaba260, read with capstone): each countered hit adds
  `(1 - (1 - correct_max 0.5) x (rate - 1) / (rate_max 3 - 1)) x (base_add 0.5 + attack_mul_add 0.075 x damage)`
  (rate 1 with none), capped at rate_max 3.0 (rate_max_team 1.5 for a team-mate's hit: not done, Smash 4 rarely
  counters one), and sets a timer of revenge_time 60 x 60.0 = 3600 frames. The damage there is the stored hit's /
  hit_damage_mul (0.4): the full hit's damage, as v2 records it. Spent on his next hit that lands outside
  Revenge (the "connected this frame" variable), or after 36 % taken (cancel_percent), a KO or the timer.
  APPROXIMATED: Smash 4 has no attack-power multiplier, so the trait marker's damage bits stand in, nearest the
  rate (x1.6 / x1.1 kb for rate < 1.8, x2 below 2.6, else x3.2); the counter hit itself isn't boosted (the buff starts
  as the status ends); whether Ultimate's counter takes 0.4 x the damage isn't read (v2: none); hit_stop_mul 1.5
  not done. The aura `gaogaen_revenge_aura` (endless) on shoulders, knees and belt while it lasts, stopped with it.

**Effects**: 40 sets of `ef_gaogaen.eff` converted (`vfxb_to_ptcl.py`, Ultimate's own shaders on the universal
path), Ultimate's sys_* through `--extra-eff`; the lariat's costume-0 tint (1, 0.1, 0.1) on every costume
(APPROXIMATED: Ultimate's script picks a colour per costume, `LAST_PARTICLE_SET_COLOR` by INT_COLOR). fx_render
(`$S/gao_fx/`): forward smash, Darkest Lariat (Ultimate's 6-pass loop not unrolled by fx_render's reader: the
converted is right) and Cross Chop's start match in colour and shape; **open:** Revenge's `gaogaen_revenge_start`
fire rings (fireRing, an eft2 type-6 mesh sent along the emitter's -Z with random X / Z tilt and a Y spin) stand
upright in the converted bank's own vertex program and lie nearly flat in Ultimate's; Cross Chop's `chop_arc` shows
two faint streaks where Ultimate's is edge-on. `EFFECT_FOLLOW_FLIP` arcs (chop_arc, sys_spin_wind) are mirrored
by the game per facing (port_check E1 WARN).

**Stats**: the stats step over the user's file (263 = 3 now; size and the rest as fighter_params_v2).

**Checks**: `tools/gaogaen_specials_test.py` (the MSC in the VM: Revenge's armor window, the counter, the turn, the
rate and its stacking, the timer, the spend / loss rules; Cross Chop's phases; Alolan Whip's toss to the hit;
Darkest Lariat's movement; the effect sweep): 0 problems. `port_check gaogaen` over the user's install +
Persistent trails crash fix + v2: 0 errors (WARN E1 FLIP arcs, E3 four Smash 4 common effects, E7 FLASH, M2 / M5 / M6
as before).

## v3 (`$S/incineroar_v3.zip`, installed over v2): Ultimate's Revenge, Alolan Whip and Cross Chop rules, power multipliers

**The executable** (`INSTALL_TO_code/cross_f.rpx`): v2's (`bb57c70e`) with `tools/power_mul_cave.py` (power_mul v1,
`docs/acmd-extra-commands.md` "Power multipliers"): the variables POWER_MUL (0x0F0003F8), POWER_MUL_STATUS (0x3F9,
back to 1 at every status change), POWER_MUL_5TH (0x3FA: damage only), REACTION_MUL (0x3FB) and REACTION_MUL_3RD (0x3FC)
are AttackModule's own multipliers (Ultimate's `AttackModule::set_power_mul` / `_status` / `_5th`,
`set_reaction_mul` / `_3rd`), on every hitbox and throw of the fighter that sets them.

Sources as v2's, plus the recompiled `lua2cpp_gaogaen` status code read with an annotator (import stubs and
hash40s named; the status kinds by their order in `const_value_table`, checked against each status's motions) and the
ExeFS `main.bin` (FighterSpecializer_Gaogaen).

**Revenge** (status 0x155, `gao_lw_*` / `gao_rv_*`):

| what | v3 | from |
|---|---|---|
| the countered hit | he keeps **0.4** of its damage (v2: none); his hitstop x **1.5** (SELF_HITSTOP 0x0F000044); no reaction (super armor) | the stance (lua2cpp 0x7205815a10): `DamageModule::set_damage_mul_2nd(special_lw_hit_damage_mul 0.4)`, `HitModule::set_hit_stop_mul(special_lw_hit_stop_mul 1.5)`, `set_no_reaction_mode_status` at FLAG_STANCE_START 8, all back at STANCE_END 28 |
| the rate | each counter adds `(1 - (1 - correct_max 0.5) x (rate - 1) / (rate_max 3 - 1)) x (base_add 0.5 + attack_mul_add 0.075 x the full damage)` to the rate (1 without), capped at 3; the timer 60 x 60 frames | ExeFS damage callback 0xab9ed0 / 0xaba000 - 0xaba260; `param_special_lw` |
| the power | entering one of revenge_data's statuses: damage x the rate (POWER_MUL_5TH), knockback x `1 + (rate - 1) / 2 x (reaction_mul - 1)` (REACTION_MUL_3RD); x1 in the getup / ledge / trip attacks, run, pummel, Cross Chop's start, Alolan Whip's failure; any other status leaves them | status-change callback 0xab9140 -> 0xab9800; `revenge_data` (vl.prc): reaction_mul jab 1.2, dash attack / tilts / aerials 1.15, smashes 1.2, throw 1.1, item throw / swing 1.0, Darkest Lariat 1.1, Alolan Whip 1.2, Cross Chop 1.0 (power_mul 1.0 in all) |
| the counter hit | not boosted (Ultimate's SPECIAL_LW_HIT isn't in the table) | 0xab9800's table |
| spent | when the status a boosted hit landed in ends (but the getup / ledge / trip attacks, run, pummel, Alolan Whip's start / toss / failure / end, Cross Chop's start, Revenge), after Cross Chop's bound when the dive landed it, after any throw, 36 % taken (the counters don't count), a KO, the timer | 0xab9140; `special_lw_revenge_cancel_percent` 36; the per-frame 0xab8a20 |
| a whiffed attack | costs revenge_data's `sub_sec` x 60 frames of the timer: jab 2 s, dash attack / tilts 4, smashes / Darkest Lariat / Alolan Whip / Cross Chop 5, aerials / item swing 3 (none moving on within the same special) | 0xab9140; `revenge_data[n].sub_sec` |
| the aura | gaogaen_revenge_aura on shoulders, knees and belt from the counter to the end | v2's |

The status numbers are Ultimate's (`gao_rv_ukind`: Smash 4's statuses and the specials' phases as Ultimate's kinds),
so the callback's lists are read as they are. The trait marker (v2's stand-in for the power) is gone.
APPROXIMATED / not done: `rate_max_team` 1.5 (a team-mate's hit: the attacker's team isn't known to MSC); the timer
counts every frame, hitstop too (whether Ultimate's per-frame 0xab8a20 pauses in hitstop isn't read); SpecialLwTurn (the turn has no motion slot: the turn plus the
counter, as v2); the emissive glow / mesh visibility / voice pitch by the rate (`special_lw_revenge_emissive_*`,
`pitch_*`) not ported; the hit's attacker is the nearest opponent (as v2).

**Alolan Whip** (statuses 0x15E / 0x161, `func_2320` / `func_2325`): Ultimate's SPECIAL_S_THROW loop (lua2cpp
0x72058223b0): special pressed **before** the returning opponent reaches the lariat area -> the **Shoulder** once he does;
pressed **in** it -> the **Lariat at once**, played at `special_s_lariat_motion_rate_min 1.0 + (max 2.0 - min) x` how far
into the area (lua2cpp 0x7205805870: |the push's position - the area's| / the area's length). Here the opponent doesn't
travel: the area is the toss's last `special_s_lariat_offset_x 24 / special_s_through_target_return_speed 2.8` = 8.57
frames before its hand-off (Ultimate's SpecialSThrow cancel frame 80), the rate reaching 2.0 over
`(24 - lariat_end_offset_x 10) / 2.8` = 5 frames. Not pressed: Ultimate's **Failure** (the opponent bounces into him: 4 %
to both, `special_s_fail_damage`) has no motion slot here (Bowser's 17 special slots are all used; a new one needs an
executable motion-table entry), so it is still the Shoulder. NOT PORTED: the ropes article (`gaogaen_rope`; its
behaviour is ExeFS `FighterSpecializer_Gaogaen::generate_rope` 0xabe800 ray checks + the opponent's common
`SWING_GAOGAEN` status code, which isn't in the dumps), the opponent's run to the ropes and back, wall / ledge
cases, weight; the air version on the ground scripts (as v2).

**Cross Chop** (status 0x154): the stick held back past 0.6 (vl `0x284f8d34e0`) at the hover's FALL_TYPE_CHECK (frame 10)
-> **fall_2**: the dive at `special_air_hi_fall_2_vector` **285** / `_for_air` **294** degrees, same speeds (the turn
loop lua2cpp 0x720581cad0, the dive's kinetics 0x7205816750; Ultimate's SpecialAirHiFall2 motion has no slot: the
Fall motion, its hitboxes being the same but for 0.5 of an offset). The **bound** (HI_BOUND, 0x720580a2e0 /
0x7205819500): back in the air, `special_hi_bound_speed_y` **1.3** up, `_speed_x` **1.0** forward braking `_brake_x`
**0.02**, ledges from its frame 16; landing -> LandingFallSpecial for `special_hi_end_landing_frame` **35** frames
(set by SPECIAL_HI main); its end in the air -> SpecialFall (35 on landing). The air start keeps
`special_air_hi_start_y_mul` **0.3** of his vertical speed (SPECIAL_HI main 0x7205807440). APPROXIMATED: the air start's
rise (GAO_HI_AIR_VY 1.34, derived: it is the common super_jump_punch code's, not in the dumps); the bound's air control
(`special_hi_bound_control_x_mul` 0.5 not applied); HI_LOOP / HI_END (the dive's later parts) not ported.

**Effects**: Darkest Lariat's colour per costume, Ultimate's (`if INT_COLOR == N { LAST_PARTICLE_SET_COLOR }`, eight
colours: c00 (1, 0.1, 0.1) red, c01 (0.1, 1, 0.2) green, c02 (0.8, 0.1, 0.1), c03 (0.2, 0.4, 1) blue, c04 (1.2, 0.7,
0.1) gold, c05 (0.7, 0.1, 0.5), c06 (0.4, 0.4, 0.4), c07 (1.4, 0.3, 0.3)): the translator tests COSTUME (0x0F000500) and
no longer bakes c00's red into the bank (`tools/ultimate_acmd.py`, `tools/ultimate_tints.py`; new check **E8**).
Still open: Revenge's fire rings' orientation (v2's note) and Cross Chop's `chop_arc`.

**Not done**: Darkest Lariat as Final Smash / Kirby's copy (Bowser's Giga Bowser and Kirby's Bowser copy stay: a
Final Smash is a scene + cinematic in Ultimate, beyond this pass); fur (no source in a form Smash 4 takes).

**Checks**: `tools/gaogaen_specials_test.py` (Revenge: the 0.4 kept, hitstop x 1.5, the rate, the power by status,
spent / kept / whiff costs, 36 %, KO, the timer, stacking; Alolan Whip's press window and the Lariat's rate; Cross
Chop's fall_2, the bound, its landing / end): 0 problems. `tools/power_mul_test.py`: 0 failures.
`port_check gaogaen` over the user's install + Persistent trails crash fix + v2 + v3: 0 errors, 51 warnings (as v2's:
E1 FLIP arcs, E3 four Smash 4 common effects, E7 FLASH, M2 / M5 / M6), E8 192 costume tests setting a colour. v3
ships `gaogaen.mscsb`, `effect.bin`, `gaogaen.010d0000.ptcl` (the lariat untinted) and the executable; game.bin and
the vl file are v2's.

## v4 (`$S/incineroar_v4.zip`, installed over v3): the user's v3 field bugs

Every item below also says why `tools/gaogaen_specials_test.py` passed while the game failed, and what now checks it.

**The executable** (`INSTALL_TO_code/cross_f.rpx`): v3's (`4edb0479`) with `tools/gaogaen_motion_flags.py` alone (test
`tools/gaogaen_motion_flags_test.py`): 40 words of gaogaen's motion table (the table kind_expand copied from Bowser's,
0x04BA3620, descriptor 0x04BA35D0) set to Ultimate's motion_list bits, move 0x4 / loop 0x2, each original word asserted;
a second run adds nothing; stacks with the Kirby builder. **As shipped** (`$S/incineroar_v4_final.zip`, sha1 d938f080,
installed over v3 and kirby_copies_v1): the builder run on kirby_copies_v1's executable (`192d299e`, v3's + the Kirby
builder) instead: sha1 `34572ef7`, Cemu hash `f6e12365`; its words against 192d299e are exactly the 40 above (the same
values as against 4edb0479), no import relocation, `gaogaen_motion_flags_test.py` 0 problems. The agent's first zip
(on 4edb0479 alone, sha1 73585bd1 / Cemu 60a66f3f) was not sent: it would have dropped Kirby's Incineroar copy.

| user report (v3) | cause | v4 | from / check |
|---|---|---|---|
| Cross Chop and Alolan Whip don't move him | Bowser's table flags 0x0 under Ultimate's 0x84: the root's rise / dash drawn as an offset and snapped back; the MSC kept Bowser's kinetic types | flag 0x4 on 0x219 / 0x229 / 0x22D / 0x231 / 0x241 / 0x245 / 0x251 / 0x255 / 0x257; each phase of Cross Chop a re-entry of the status with its kinetics in main (SPECIAL_HI / _TURN / _FALL / _BOUND); the Whip's air start on the motion energy | motion_list; lua2cpp 0x720581d4b0, 0x7205816830, 0x72058181c4; M13 slot-flags, test motion_flags / cross_chop (the test ran the MSC only, never the table) |
| Darkest Lariat loops with no input | Bowser's fire-breath loop bit 0x2 on special_n | bit cleared; vl byte 0 = 1 on every de-looped and every unplayed special slot | special_n main 0x7205825e60 (is_end -> Wait / Fall); test darkest_lariat_end, motion_flags (GAO_VL) |
| down tilt leaves him crouching | (v6: still reported; see "## v6") not a bug: Ultimate's AttackLw3 main (0x7200087550) ends in SQUAT_WAIT (the constant at 696, as status_Squat's), Smash 4's func_282 -> 0x12 the same; the last pose is SquatWait's | unchanged | tell us if you mean something else (the frame he can act, the pose) |
| jab 1 - 3 grow | Ultimate's compensate_scale tracks converted as inherited scale | converter applies it; **forward air kept as it was (the user's choice)** in `ultimate_fighter.py` COMPENSATE_KEEP | M14 scale-compensate |
| down / side special keep his fall | the base's kinetic type kept in the air | Ultimate's air kinetics (Revenge 0x7205813e50, the Whip's air catch, the toss) | test air_momentum |
| HUD / stock icon / CSS show Bowser | no chr_00 / 10 / 11 / 12 / 13 / 70 / 90 / chrn / stock_90 of his own shipped | 47 files from Ultimate's chara art (ui-SSBU chara_0 - 7) over the user's own `*_Incineroar_*` files (their frames): chr_00 x 8, chr_10, chr_11 / 12 / 13 x 8, chr_70, chr_90 x 2, chrn_11 / 12 / 40, stock_90 x 8 | U1 is an ERROR for a port missing any (it was INFO); fits by hand in port.json (`cross`, `set_fits`, `hexes`) |
| Bowser leftover params | words the stats map didn't cover | 18 more words from Ultimate (39 / 40 landing lag, 46 shield break height, 54 tread jump, 59 / 60 / 64 item walk / throw, 67 / 68 ledge jump, 76, 96 result scale, **98 respawn platform 1.3 (was 1.9)**, 118 - 121 camera box, 188 / 189 star KO); only his row changed | `ultimate_stats.py` MAP; P5 base-params (new: ERROR for a map word still the base's, WARN for the base's own unmapped words) |
| up special landing: Smash 4's explosion, a low fast bounce | the translator kept the Smash 4 stand-in 0x1000022 (sys_bomb_b is an ef_common group); the bound had no move flag | Ultimate's sys_bomb_b: P_CmnBombGround1 + Main2 + Start2, one set each (16 emitters a set at most), no colour set on the call (as Ultimate's script); the bound 14.8 high, 26 frames (v3: 6.1, 20) | effect_specialhibound; test effects (GAO_EFF), bounce |
| (found) Win2, CatchDash | Ultimate has no effect script there; Bowser's (Smash 4 common effects) stayed | emptied; the translator now does it for every such motion | E3 |

**The effect bank**: three sets added (in name order, so every common set after them moved up 3, 0x343003D -> 0x3430040
...): v4 ships the **efc** with the ptcl (v3 shipped the ptcl alone over v2's efc, fine while the sets didn't change);
v3's effect.bin renumbered (all 155 id parameters, EFFECT_FLIP's flipped ids and LANDING_EFFECT_FLIP / DOWN_EFFECT
included, each checked to land on the same set name). New check E18 bank-pair.

**Still the Smash 4 stand-in**: sys_screw (0x100005E, the up special's screw): not in ef_common.eff.

**Unmapped words still Bowser's** (P5 WARN, 99; no Ultimate label for them): the item grab boxes (143 - 150), tag
height 113, the zoom / target camera (117, 122, 125, 126, 129, 131), the cursor (134 - 137), the walk / run cycle
frames (270 - 277: Bowser's animation lengths, under Ultimate's animations), the attack effect colours (317 - 327),
the egg / freeze / bury sizes (181 - 197), the screen-KO depth (305 / 306), the shoot walk / dash (62 - 66), wall jump
71, height 97. Each needs its own reading; none is in `params_base_kept` yet.

**Not done in v4** (found, not fixed): the belt fire's glow / motion, in general and in Revenge (lead: vl
`special_lw_revenge_emmisive_scale_max` 1.0 / `_min` 0.1, Ultimate's emissive by the rate); the glowing fur lines in
Revenge; the hit / success poses; the darker look facing left (tangent handedness under the mirror not yet measured);
the ftilt / dash attack speed lines' height (the translation is Ultimate's: top, y 11, z -13 / EFFECT_FOLLOW_FLIP y 7.5,
z 8, so the converted attack_line / speedline sets are the suspects: an fx_render comparison is next); the ropes; the fur.

**Checks**: `gaogaen_specials_test.py` with GAO_PAC / GAO_VBN / GAO_RPX / GAO_VL / GAO_EFF / GAO_FX on the v4 files: 0
problems (v3's effect.bin / v2's vl fail the new checks). `gaogaen_motion_flags_test.py`: 0 problems. `port_check
gaogaen` over the user's install + Persistent trails crash fix + v2 + v3 + v4: 0 errors (warnings: B1 effect / sound /
expression leftovers, E1, E3 sys_screw, E7 FLASH, M2 / M5 / M6, S23 finalstart).

## v5 (`$S/incineroar_v5.zip`, installed over v4): the v4 report's open items

**Follow-through hit poses** (the user's "hit success poses"). Ultimate's status mains for jab 3, the dash attack and
the forward / up / down smash (lua2cpp_gaogaen 0x7205810da0, 0x72058111b0, 0x7205811430, 0x72058116b0, 0x7205811930)
`change_motion(attack_*_hit)` once FIGHTER_GAOGAEN_INSTANCE_WORK_ID_FLAG_IS_FOLLOW_THROUGH (set by the move's game script
at frame 14 / 20 / 24 / 24 / 30) and the hit flag (set by the ExeFS on a hit) are both on. Here `gao_follow` (gaogaen.c,
every frame) does the same: a hurtbox connected (`AttackModule(0x2726, 0x2)`) in that status and motion, the frame
past the script's, then the hit motion once. The five hit motions are Ultimate's animations and scripts (game: none;
effect: attack_s4_s_hit's sys_down_smoke; sounds), in slots no status of his reaches (fighter_param 263 / 264: 3 jabs, no
rapid jab, so Attack100's 0x53 - 0x55 and the combo slots 0x60 / 0x66 are free): Attack13Hit 0x53, AttackDashHit 0x54,
AttackHi4Hit 0x55, AttackS4SHit 0x60, AttackLw4Hit 0x66 (`specials_acmd.json`, `port.json` motions, ModAnimNames). The
executable's motion table (0x04BA3620) gets their animations and Ultimate's flags (motion_list: attack_13_hit /
dash_hit / s4_s_hit 0x84, hi4_hit / lw4_hit 0x80): `tools/gaogaen_motion_flags.py` NEW, 8 data words on 34572ef7
(c5f30431). Their vl rows are motion_list's: cancel 25 / 23 / 25 / 29 / 29, blend 0, play once.
APPROXIMATED: the hit flag is a hurtbox hit only (Ultimate's ExeFS flag also takes other hits; shields don't count in
either as far as the scripts show); the tilts have no hit pose in Ultimate.

**Down tilt "keeps him crouching"** (v6: the user still sees it with the stick neutral, so the claim below was not
enough; v6 stands him up directly, see "## v6"): not a stuck state. AttackLw3's end goes to SquatWait as Ultimate's
status_AttackLw3_Main does, then SquatRv once the stick is above -0.66, then Wait: he stays down only while the stick is
held down (`gaogaen_specials_test.py` down_tilt_end). What was off: the crouch's cancel frames were Bowser's (squat 8,
squat_rv 10) against Ultimate's 7 (motion_list), so standing up felt late. Fixed (vl 0x33 / 0x39 byte 2 = 7;
`ultimate_acmd.py` CANCEL_ONLY gains squat / squatrv; port_check C1 cancel-squat WARN). The animations' lengths are
Ultimate's (attack_lw3 50, squat 13, squat_rv 14, squat_wait 66).

**Speed lines displaced (forward tilt, dash attack)**: the scripts' offsets were already Ultimate's; the culprits were
Ultimate GPU emitters (shape gpu_emitter 1: `sys_attack_speedline` line2, `gaogaen_thrust` line1) drawn by their own
programs: those integrate the particle from its birth position / velocity, eft's CPU had already moved it, so the motion
landed twice and off the emitter's turn (fx_render: upright streaks ~6 units above, Ultimate's lie flat at y ~10). The
converter now keeps GPU emitters on the converted shader (`vfxb_to_ptcl.py`, `--universal-gpu` the old way); 59 of his
emitters (63 drawn: the monster ball's turned copy has 4). fx_render after: the lines flat at Ultimate's height; Revenge's fire rings (`gaogaen_revenge_start` fireRing,
v2's open note) lie flat as Ultimate's; up throw's `impact3` no longer a giant disc. Effect ids unchanged (the same 67
effects / 66 sets / efc). New port_check E19 universal-gpu-emitter.

**Belt fire**: (1) the belt and its flames drawn unlit: Ultimate's skin_gaogaen_001 has its emissive map = its colour map
(emission 1, CustomVector3), so the belt shows its own colours whatever the light; through the lit body material the
fire was shaded like fur. Now Smash 4's unlit 0x92101001 (one texture: colour with the emissive map over it; vanilla's own
on ZSS's c04 suit lights) for `gaogaen_belt_high` and the flame cards (`ultimate_fighter.py` KOOPA_UNLIT /
unlit_material). (2) The flame cards themselves (`gaogaen_emissivefur_beltfire`, 224 vertices, shown in 304 of Ultimate's
316 motions) were left out of every slot: now in the body. (3) The belt-fire effects (BeltFire fireS / fireL /
fire_Add, belt_fire2 / 3 / appeal) were GPU emitters too: now eft moves them (the item above).
APPROXIMATED / not done: the flame cards hang on Horn* bones (v6 CORRECTION: this was wrong. Ultimate has no
swing.prc for him; the Horn bones are keyframed in his motions, and the v1 skeleton folded 4 of the 8 into Feeler, so
half the flames stand still; see "## v6"); Revenge's glow (the
emissive fur lines, alp_gaogaen_002: added, emission 10 x `special_lw_revenge_emmisive_scale` 0.1 - 1.0 by the
rate, and the brighter belt) is set by his native code on the material at run time, which Smash 4's MSC has no call for
(no MSC route to a mesh's material or by-name visibility was found); the fur lines stay the lit added layer.

**Darker facing left** (measured, not changed): Smash 4 turns the model about Y (PostureModule lr x 90), it doesn't
mirror it. His NUD: tangents along +dU on both halves, the bitangent stored as +dV everywhere (consistent: vanilla
Bowser's is -dV everywhere, mixed handedness per triangle there shows the shader takes the stored bitangent); normals,
outwardness and culling symmetric. Nothing on the model's side differs by side; the likely cause is the stage's light on
the side he shows. A side-by-side screenshot with Bowser facing both ways would settle it.

**Not done**: the ropes (Alolan Whip's rope article and the opponent's SWING_GAOGAEN status: ExeFS
`FighterSpecializer_Gaogaen::generate_rope`, not in the dumps); fur physics (v6 correction: Smash 4 does have model.sb swing physics, but Ultimate has no such data for him: his
flames are keyframed); the 99
P5 words. fighter_param 270 - 277 (Bowser 73, 32, 38, 14, 22, 11, 32, 14) are not his animation lengths (WalkSlow 101,
WalkMiddle 51, WalkFast 33, Run 41): what they time isn't known, so they stay Bowser's.

**Package**: INSTALL_TO_code/cross_f.rpx (c5f30431); the body scripts (game / effect / sound / expression, motion.mtable),
gaogaen.mscsb, motion/body/main.pac (v4's 301 animations byte-identical + the 5 hit poses), material_anime_face.pac
c00 - c07 and l00 - l07 (+ the 5 hit poses' .mta), model.nud / metal.nud / model.nut c00 - c07 and l00 - l07 (the
model steps rebuilt: only the body mesh differs, the .nut is v2's to the byte), the effect bank (ptcl + efc, one
build), fighter_param_vl_gaogaen.bin.

**Checks**: `gaogaen_specials_test.py` (GAO_MODEL / PAC / VBN / RPX / VL / EFF / FX on v4 + v5): 0 problems,
including follow-through (each pose at its frame, none before it or without a hit) and down_tilt_end.
`gaogaen_motion_flags_test.py c5f30431 34572ef7`: 0 problems (5 new slots). `port_check gaogaen` over the install +
Persistent trails crash fix + v2 + v3 + kirby_copies_v1 + v4 + v5: 0 errors, 56 warnings (the same as v4's list); over
v4 alone the new E19 errors (63 universal GPU emitters).

## v6 (`$S/incineroar_v6.zip`, installed over v5): the v5 report's items

No executable change (v5's c5f30431 stays). The package is gaogaen.mscsb, `script/animcmd/body/expression.bin`,
`motion/body/main.pac` and his win cameras (`motion/camera/result/gaogaen/1-3/`, below). The build writes no vl change,
so v5's vl file stays.

**Up smash freeze (~5 s)**: the charge hold was Bowser's. Bowser's attackhi4hold expression script runs START_CHARGE
with rates for his own joints, and the v1 skeleton folds some of them into one bone, so the hold read a bad rate and
stalled. Now Ultimate's own PHYSICS_START_CHARGE holds go into the base's START_CHARGE scripts (`ultimate_acmd.py`
CHARGE_SCRIPTS / charge_command), taken from Ultimate's expression scripts. New port_check **S36 charge-joints**
(ERROR: a charge hold naming joints the port's skeleton folded).

**Down tilt leaves him crouching**: the harness never reproduced it. AttackLw3's end runs as vanilla does: SquatWait,
then SquatRv once the stick rises above the squat threshold (fighter_param 0x200001A). The in-game cause is still not
pinned. v6 sidesteps it: at the motion's end, func_282 (gaogaen.c) goes straight to SquatRv (0x15) unless the stick
is held below the threshold, and only then to SquatWait (0x12). `gaogaen_specials_test.py` down_tilt_end now covers:
- stick at 0 and at -0.3: SquatRv at once;
- stick at -1.0: SquatWait, which holds there with motion 0x34;
- SquatWait then releases to SquatRv when the stick is let go.

**Revenge acts out too slowly**: this was a rate carry. The stance's game script sets Set_Frame_Duration (1.5 on
f9 - 21, 0.5 after f28), which lives on MotionModule +0xF0. That value outlives a motion change; only a status
change resets it. The counter started at the stance's leftover rate.
- Fix: `gao_motion` resets the rate with `MotionModule(0x35, 1.0f)` before each new motion, as vanilla Kirby does.
- The cancel frame is already Ultimate's: special_lw_hit and special_air_lw_hit at 27 (motion_list, vl 0x231 / 0x251
  byte 2).
- The counter loop tests `gao_cancel`.
- New port_check **C7 rate-carry**. It flags a status that changes motion inside itself without resetting the rate.
  It is an ERROR when that status's game scripts set a rate, else a WARN.

**Revenge in the air**: Ultimate's rule is lua2cpp f_7205813e50.
- The first air stance of an airtime multiplies vy by `special_lw_air_spd_y_mul` 0.7 (vl.prc) and sets an instance
  flag (CONST 0xb608). Later stances leave vy alone. So it is not "full stall first, diminishing after": one 0.7 cut,
  then none.
- vx is multiplied by 0.6 (`special_lw_start_x_mul`), with air brake 0.015.
- The counter sets vy to 0 with accel -0.02 (`special_lw_hit_accel_y`).
- Both use the motion-air kinetic type (0x11), as Ultimate's change_kinetic does, so there is no stick drift.
- APPROXIMATED: the flag's reset isn't in the dumps. Here it clears on the ground or a ledge (`gao_lw_air_used`, gao_frame).
- Tests: air_momentum, including no second stall before landing, a stall again after landing, and a ledge resetting it.

**Alolan Whip and Cross Chop don't move him**: the motion flags were fine (v4). The MSC still set **kinetic type 0x6**
(GROUND_STOP), and 0x0 in Cross Chop's air start. Neither type has the motion energy: the exe's type set-up (vanilla
0x02E7A4DC, table 0x02E7A5B0) resets e0 only for types 0xE - 0x1A, so root motion was cut whatever the flags said.
That is why v3 / v4's flag fixes didn't help. Now each status uses Ultimate's change_kinetic pair (CONST 1040 ground
/ 1072 air):
- type 0xF (MOTION) on the ground, with GroundModule kept;
- type 0x11 (MOTION_AIR) in the air: the Whip's air start (func_2317), Cross Chop's air start (gravity vy x 0.3, then
  energy 3), the rise from frame 6 on the ground and frame 9 in the air, and the bound.

The Whip's dash is also faster: Ultimate's start resets the motion energy and sets `special_s_start_speed_mul` 1.3
(vl.prc) on it. Smash 4 has no MSC speed multiplier for the motion energy, so `gaogaen_build.py` whip_root scales the
TransN z track of SpecialSCatch / SAirCatch by 1.3 (34.9 -> 45.4 units).

New port_check **M15 root-kinetic** (ERROR: a live status plays a root-moving motion under a type with no motion energy).
It flags func_2315 / func_2317 / gao_hi_main / gao_lw_kinetic in v5's source and nothing in v6's.

APPROXIMATED:
- Cross Chop's rise runs through Ultimate's common super_jump_punch code, which is not in the dumps. Only its work
  values are known: start y_mul 0.3, x_mul 0.8, accel_y 0.06, pass_mul 0.76 / 1.0, landing 35. The air start rises the
  full root (50) from frame 9.
- pass_mul's exact meaning isn't reproduced.

**Darker facing left**: measured, not changed. In the user's walk / turn clip, the red fur is equally bright both
ways: mean R 138.1 - 139.1 left, 138.4 - 138.9 right. The grey chest is about 5.6 % darker facing left: 85.7 - 86.7 left,
90.6 - 91.1 right. The c00 model data is consistent on both halves:
- the normals mirror (Nx mean -0.17 / +0.18);
- the bitangent handedness flips across the mirror, as mirrored UVs need;
- T . dP/du and B . dP/dv are positive everywhere;
- tangent w is 1 everywhere.

The likely cause is the stage's light on the side he shows (Smash 4 turns the model 180 degrees, it doesn't mirror it).
The clip has no vanilla fighter facing both ways to compare with. A clip of Bowser walking both ways on the same stage
would settle it.

**Belt flames**: CORRECTION of v5's "swing physics". Ultimate has no swing.prc for him, and its model.nuanmb is empty.
- The flame cards (`gaogaen_emissivefur_beltfire`, 224 vertices) are skinned to Feeler and the Horn bones HornBLa / b,
  HornBRa / b, HornFL / FR, HornL / R.
- Those bones are **keyframed in his motions**: 321 of Ultimate's 367 animations have Horn tracks, 789 of them moving
  rotations.
- The v1 skeleton is cut to Bowser's 143 bones (port.json `max_bones`). It folded HornBRa / HornFL / HornFR / HornR into
  Feeler, so their tracks were dropped. v5's main.pac keeps 612 Horn tracks (172 moving) on the other 4.
- Half the flames move as Ultimate's; the folded half stands still.
- Not done in v6. The fix is a 147-bone skeleton (or reusing 4 bones Bowser's scripts don't need) and rebuilding every
  model slot (c00 - c07, l00 - l07) and the motions. Smash 4 does have model.sb swing physics, but Ultimate has no such
  data for this to come from.

**Win cameras (in the v6 package)**: Ultimate's `camera/fighter/gaogaen/c00/j02win1-3.nuanmb` (camera-SSBU.zip; c01 -
c07 are the same files byte for byte) through the pipeline's `camera` step (`ultimate_port.py run gaogaen camera`,
`port_sources` `ult_camera` + `camera_template` = vanilla `fighter/kamui/camera/final/2/camera_motion.vbn`) into
`motion/camera/result/gaogaen/1-3/camera_motion.omo` + `.vbn` (131 frames each; his j02win1-3 are 130 / 131 / 130). The
result scene (`data/script/xscene_result.xtal`, vanilla) needs no change: it builds `motion/camera/result/%s/%d/` from
the winner's model name (`gaogaen`, kind_expand's name table in the v5 executable); its strings name no fighter (but
the series-mark fallback `ui/result/mark/animation/mario/`), and Bowser's camera folder is not involved.
APPROXIMATED: the field of view (Ultimate's 0.35 - 0.69 rad) is not in the motion, so the scene's own is used. results_panels_v1 shipped the same conversion; v6 carries it so the install has it whatever
the user installed.

**KO voices / chant (not in the package)**: `fighter_extras.py common --only gaogaen` on the vanilla
`sound/config/commonsoundtable.csb` (62 records) gives record 0x40 = Bowser's (47/43 48/43 3D/43, chant 0/8C8), but that
file would replace the user's, which already carries the other added kinds' records (Squirtle v6 extras 3: records 62 -
67, Incineroar's 64 among them; Byleth userdata_v2 0x44, built on the user's file; Giga Mac 0x46). So it is not
shipped. The user's installed `data/sound/config/commonsoundtable.csb` (sent after the v6 build) already has record
64, so nothing is needed.

**Checks**:
- `gaogaen_specials_test.py` on the v5 install + the v6 MSC / pac: 0 problems, 252 ok.
- `port_check gaogaen` over v2, v3, Persistent trails crash fix, v4, kirby_copies_v1, v5, v6 and the user's
  result_param.bin / soundlabeltable.bin / commonsoundtable.csb (`--rpx` v5's executable): 0 errors, 53 warnings
  (A4: no victory fanfare record in bgm_fighter.fbb, a warning; noted in the package README).

## CSS fix (`$S/css_portraits_fix_v1.zip`, installed over v6): portrait framing, series

User: "Incineroar's CSS icon is too zoomed in and his character portrait is also too zoomed in and not positioned
similarly to other characters"; the pre-battle hexagon icon "too zoomed in by comparison too"; the series emblem
the Mushroom (Bowser's) instead of the Poke Ball.

**Why v4's art was zoomed**: v4 placed Ultimate's chara_0 (the face frame) through Bowser's cross framing (port.json
`cross`). Ultimate frames every fighter's face differently: chara_0 -> chara_3 is 1 / 5.70 for Bowser and 1 / 3.98 for
Incineroar (his head and mane fill the face frame edge to edge; chara_1 -> 3: 2.94 / 2.50, chara_7: 3.10 / 2.31), so
with Bowser's numbers Incineroar came out ~1.4 - 1.6x the size of a vanilla fighter.

**The refit** (`tools/ultimate_portraits.py --reframe`, port.json `portraits.reframes`, run by the pipeline's
`portraits` step): K scales about the face frame's centre, DX / DY in chr_90 pixels.
- `*` 0.66, -225, -137 (chr_11 / 12 / 13 / 70 / 90, crops of one render): head (ears to chin) ~ 100 px of chr_13's
  448 (v4 ~ 170), the mane's tips 4 px from the top, fist to raised claw across, shown to the thighs. Measured on
  vanilla chr_13 (Koopa, Donkey, Lizardon, Lucario, Ike, Marth): heads 96 - 140 px, their top 0 - 16 px from the frame
  top, Bowser / Charizard whole, the standing ones to the thighs.
- `chr_00` / `chr_10` 0.75 down 25 / 23 px: his head and the base of his mane inside the hexagon as Bowser's head and
  hair are.
- `hexes.chr_00` 56.25, 60.5, 49.25, 55: chr_00's inner hexagon measured on its ring (the same alpha in every vanilla
  chr_00: inside x 7 - 105.5, y 5.5 - 115.5). Found automatically it was x -8 - 106 and a sliver of Bowser's horn
  stayed above the hexagon.
- The hexagon background behind the reframed art: the base's neutral dark ring only (`frame_hex` now ignores coloured
  pixels and clamps to the 2 - 98 percentiles), so no tan patch from Bowser's colours.
- `ultimate_portraits.py` prints FRAMING WARNING when the fighter's face frame differs from the base's by more than
  0.85 - 1.18 and no `--reframe` is given.
- APPROXIMATED: K was chosen by eye against the measurements above, not computed: Ultimate's chara_3 is a different
  pose from chara_0, so there is no single matching scale. The pre-battle icon was taken to be chr_00 (the hexagon
  next to the name and series symbol); it is not traced in code, so chr_10 was refitted as well.
- Contact sheet (vanilla Bowser, DK, Charizard, Lucario | v4 | the fix): `$S/css_portraits_contact.png`.

**Series**: `ui_character_db` value [4] 9 -> 7 (pokemon); tools/extra_kinds.json `ui.series` "pokemon" (a name now,
`tools/series_ids.py`); port_check U5 checks it.

**The package** also carries the user's ui_character_db.bin with Sephiroth, Steve and Squirtle's series, the
Extended Memory pack for the missing panel portraits and a stand-in results emblem for Minecraft. The pack was a
mistake: the user's log shows it was already on (see v2 below).

**Checks**: port_check over v2, v3, Persistent trails, v4, kirby_copies_v1, v5, v6, the user's layer and this
package (`--rpx` the user's executable): 0 errors; U1 warns for the 36 replaced portraits (expected), U5 gaogaen
pokemon, U6 Extended Memory 704 MiB.

## CSS fix v2 (`$S/css_portraits_fix_v2.zip`, replaces v1)

- The same reframed portraits and series as v1; Hero (Dragon Quest) and Cementoss (My Hero Academia) get their series
  through a new executable (user: "Yes, build the new executable for both series"): 101a3866 (Cemu c4ed81a3),
  `tools/exe_chain.py` = Incineroar v5's c5f30431 (the newest of the chain: every executable fix up to v5) + the
  series step. `check_gameplay_sites.py` 0 of 3111 sites differ, `check_loaded_words.py` 0 ERROR, no Cemu patch site
  in or near the cave. Both netplay PCs need it (the user's netplay hello still reports be400445).
- No Extended Memory pack: the missing panel portraits are not the heap's size (the user's log: 704 MiB, the pack on;
  `tools/resource_heap_emu.py`). The cause is open (docs/kind-expansion.md, "The panel portrait").
- `Mmen_MarkN_minecraft` / `_dragonquest` / `_myheroacademia` in the user's en / fr / sp menu.msbt (minecraft's was
  missing); stand-in results emblems for all three (`add_series.py --result-model`).
- **Checks**: port_check over v2, v3, Persistent trails, v4, kirby_copies_v1, v5, v6, the user's layer and v2
  (`--rpx` 101a3866): 0 errors, 89 warnings (U1: the 36 replaced portraits). `--results` for brave, cementoss,
  pickel, edge, pzenigame: U5 right for each (43, 44, 42, 40, 7); their R3 / R5 errors are the check's view (the
  fighters' own packages not given), the files are in the user's install.

## v7 (`$S/incineroar_v7.zip`, installed over v6): the v6 report's items

No executable change (v5's c5f30431 stays). The package is `gaogaen.mscsb`, `motion/body`, `bodyentry`, `bodyresult` and
`bodyroutemap` `main.pac`, and `model.nud` / `metal.nud` / `model.vbn` / `model.nut` for c00 - c07 and l00 - l07 (the
.nut is v5's to the byte; it is shipped with the .nud as port_check M5 asks). The vl file, the face / eyelid packs and
everything else stay v6's.

**Up special (Cross Chop): drift on the bounce, turning the leap.** Read from Ultimate's code:
- SPECIAL_HI's loop (lua2cpp_gaogaen 0x720581cfa0) turns him **once**, toward the stick, when |stick x| >
  `special_hi_lr_stick_x` 0.3, while the frame is under 10 (`special_air_hi_fall_play_all_rise_frame`).
- v6 checked the back stick on the first frame only. Now `gao_hi_turn` runs every frame of the start until 10, once
  (`gao_hi_turned`).
- HI_BOUND's main (0x720580a6c0) resets and enables the **control energy**, its max speed = his air speed ×
  `special_hi_bound_control_x_mul` 0.5. v6 had no control energy there, so he couldn't drift. Now the same (energy 2
  reset, limit `WorkModuleF(0, 0x3000016)` × 0.5, enabled).

**Air side special (Alolan Whip): the stall, the fall, once per airtime.** Ultimate's SPECIAL_S main 0x7205804070 / sub
0x7205823970, with the flags game_specialairsstart sets:
- frame 0: gravity on, the stop energy braking from his speed;
- MOVE_START (frame 1): the motion energy alone (the stall);
- MOVE_END (frame 39): gravity on from 0, the stop energy braking at his air brake (`GAO_AIR_BRAKE_X` 0.015);
- AIR_CONTROL (frame 67): the control energy on, max speed his air speed × `special_s_attack_after_control_speed_x_stable`
  0.7.

v6 put the whole move on Smash 4's kinetic type 0x11 only. On the real exe (`tools/gaogaen_kinetic_test.py`, unicorn on
c5f30431) 0x11 enables the motion energy alone, with no gravity or control: so he "air stalls but never begins falling".
Now `gao_s_air_kinetic` steps through the phases on top of 0x11 (KineticModule resets / enables). On the exe: from frame
39 he falls -0.126 a frame, accelerating to his max fall of -1.76; his x speed brakes.

**Once per airtime.** Ultimate sets INVALID_SPECIAL_AIR_S on the air start. The fighter specializer clears it
(main.bin 0xab88e0) on the ground, a cliff or water, at rebirth, and on entering CATCH_CUT, CATCH_JUMP, CAPTURE_CUT,
CAPTURE_JUMP, DAMAGE, DAMAGE_AIR, DAMAGE_FLY, DAMAGE_FLY_ROLL and DAMAGE_FLY_METEOR. Here:
- the 4 places that change to 0x153 test `gao_s_ok()`;
- `gao_air_reset()` (in `gao_frame`) clears the flag in the Smash 4 equivalents: not in the air, or in status 0x3c,
  0x3d, 0x42, 0x43, 0x45 - 0x48, 0xb1 or 0xb2.

Down special's flag (`gao_lw_air_used`) uses the same reset.

**Air side special after the hit: a gentle fall.** S_LARIAT (0x7205805c50) and S_SHOULDER (0x7205805550) run the motion
alone until FLAG_ENABLE_GRAVITY (Lariat 50, Shoulder 42), then gravity from 0, then the drift from AIR_CONTROL (58 /
52). v6 left them on 0x11 alone, so he floated. Now `gao_s_hit_kinetic` does the same.

The air toss (SPECIAL_S_THROW, 0x72058048c0) has **no gravity** in Ultimate: the stop energy runs at 0.2 × his speed
(`special_air_s_catch_speed_x_mul`), braking 0.25 (`_brake_x`). Its `_accel_y` / `_speed_y_max` are loaded but never
used, so v6's 0.01 / 0.05 slow sink is gone.

**Down special (Revenge) in the air.** v6's stall already matched Ultimate's code (`special_air_lw_speed_y_mul` etc.):
- his own gravity (0.126) and max fall (1.76) are small, so the stall looks like a normal fall;
- only the once-per-airtime reset rules are new here (above).

**Belt flames.** Ultimate has no swing physics for him: no swing.prc, his `update.prc` only lists the bones, the
model.nuanmb is empty, and no helper bone drives a Horn bone. So the flame cards (`gaogaen_emissivefur_beltfire`) move
only by his motions' keyframes on Feeler + the 8 Horn bones:
- **108 of Ultimate's 367 animations move them.** The other 259 hold them still, wait, walk, run and jumps among them
  (Ultimate's a00wait1 / a02run: every Horn track is 1 key).
- **Fix:** v1's 143-bone cut had folded HornBRa / HornFL / HornFR / HornR into Feeler, so half the flames stood still
  even in the 108. Now port.json `model.keep_bones` keeps all 8 (`ultimate_fighter.py --keep-bones`). The cut takes the
  next fewest-vertex leaves instead:
  - DownlipC (40 face vertices) goes to Jaw;
  - TeethL1 to TeethL1_offset (its own child);
  - TailCe (34 vertices) to Roottail;
  - DownlipC_offset (no vertices).
- **Rebuilt:** c00 - c07 with every motion pac (body, entry, result, routemap) and l00 - l07 (`low-models`, with cNN's
  ids as installed).
- **Unchanged:**
  - the joint table (every ACMD joint id names the same bone: hitboxes, effects);
  - the .nut, the mesh list and every material's texture refs;
  - the beltfire polygon's vertices (now skinned to all 8 Horns again: 19 - 24 vertices on each of the 4 that were folded);
  - Kirby's copy (its own gaogaencap / gaogaenbody, not his skeleton).

**The opponent "scrunched into a ball" during side special (item 8).** Bowser's grab status 0xBE makes the victim play
the thrower's victim slots (`E01SpecialS*Zitabata` while held, `E01Thrown*` in the throws). Those animate the 26
standard bones only (positions only on TransN / HipN / ThrowN; vanilla ThrowN at (0, -10.69, -0.28)). Ultimate's victim
animations (e01thrown*, d01gaogaenspecials*) are on the same skeleton (Throw (0, -10.688, -0.282)).
- **Cause:** v1 - v6 converted them onto Incineroar's own 143 bones, a position, rotation and scale on every bone at his
  lengths. On another fighter that draws a small curled heap. The throws' victims had the same fault.
- **Fix:** `ultimate_fighter.py` victim slots (`victim_omo`, `victim-slots`) write the standard bones only, as vanilla
  does.
- **Held pose:** Ultimate's SwingGaogaenCatched plays the victim's own `capture_pulled_hi` (lua2cpp_common
  0x720028a510). Here `e02capturepulledhi` is used, held on its last frame for 240 frames. The 3 zitabata slots are the
  held pose.
- **Throws:** all 12 `E01Thrown*` come from Ultimate's e01thrown*.
- New port_check **S37 victim-skeleton** (ERROR).

APPROXIMATED:
- Ultimate plays each victim's own capture_pulled_hi; Smash 4 plays the thrower's slot, so everyone gets Incineroar's
  `e02capturepulledhi`, bent onto their own bones.
- Ultimate's victim then runs to the ropes, bounces and takes the lariat in its own statuses: SWING_GAOGAEN_* (the
  rope run / bounce / hit motions are the victim's own). Here the victim stays in 0xBE held at ThrowN until the release,
  so the run / bounce / lariat-damage poses are not played. They would need the victim moved into other statuses from
  the thrower's MSC; that was not attempted.

**Ropes (not done in v7; done in v8, below).** Ultimate's ropes are articles (`model/rope` 9 bones, 7 meshes; `rope2` for the Final Smash;
`motion/rope/c00` d01specialsappear / bend / wait / end). FighterSpecializer_Gaogaen::generate_rope places them, which
is native code.
- **Why not:** Smash 4 creates and loads an article (its model resource, its motion) from per-kind tables in the
  executable. Bowser's only article (the breath) has no model folder. A rope article needs an executable change, which
  the task rules say to clear with the user first, so it was not done.
- **Possible without an exe change, not done:** the rope meshes inside his body model, on bones keyed in the side
  special motions and shown only there (visibility in material_anime_body.pac). This needs about 9 more bones out of the
  full 143 budget. The rope would stay where it is only as long as the motion's root movement matches (it comes from
  his own root, not a world spot).

**Other specials checked (item 7):**
- Cancel windows: port_check C1 clean (each status's loop tests CancelModule and the motion_list frame).
- Revenge: as Ultimate's.
- Darkest Lariat's air rise: `special_air_n_speed_y` 0.4 sits in helper 0x72058253c0 behind status flags. The
  instance flag INVALID_SPECIAL_AIR_N_SPPED_Y (once per airtime in name) is never read by the lua code. v6's handling
  is kept and is NOT proven either way.

**Checks**:
- `gaogaen_specials_test.py` (GAO_MODEL / PAC / VBN / RPX on the v7 files): 0 problems, 284 ok. New cases:
  - controls, alolan_whip_air (the phases, the gate and its resets, the toss, the Lariat / Shoulder phases);
  - cross_chop_turn (once only), and the bound's control energy.
- `gaogaen_kinetic_test.py c5f30431`: 0 failures (v6's 0x11 never falls; v7's phases, toss, hit and bound on the real
  exe).
- `port_check gaogaen` over v2, v3, Persistent trails crash fix, v4_final, kirby_copies_v1, v5, v6, the user's files,
  then v7 (`--rpx` c5f30431): **0 errors, 53 warnings**, the same warnings as v6. v6 alone now shows the new S37 ERROR,
  and v6's gaogaen.c the new S38 WARN / S39 ERROR.

## v8 (`$S/incineroar_v8.zip`, installed over v7 and CSS fix v2): the ropes

The user, on the ropes: "Add the ropes through the executable change. Executable changes are fine to do without my
permission, I just want them to be compatible with rollback when it is changed". This supersedes v7's "Ropes (not
done)" and its APPROXIMATED victim item (the victim's flight / rope / run poses are now played).

**The executable** (`tools/exe_chain.py` step `gaogaen_rope`, `tools/gaogaen_rope_cave.py`, region `gaogaen_rope`
0x04C22000 - 0x04C24000 in `tools/exe_layout.py`): chained on series 101a3866, the output is
**SHA-1 edbe403fccf003ea57ed57fe84887452f8061699**, Cemu "RPX hash (updated)" **fabccc19**
(`tools/rollback/cemu_rpx_hash.py`), 22213299 bytes; two chain runs give the same bytes. It adds weapon kind 0x1AA
(Incineroar's rope: a copy of Mario's fireball, max 1, its native per-frame code nopped, 4 motion slots
FitGaogaenRopeAppear / Wait / Bend / End) and gives Incineroar his own article list [0x5F (Bowser's breath), 0x1AA],
so the rope is his article 1 (`tools/extra_kinds.json` gaogaen `weapons`; docs/weapon-expansion.md). Both netplay PCs
need this same exe.

**Rollback** (checked on the chained exe):
- `tools/rollback/check_gameplay_sites.py`: 0 of 3145 sites differ; `check_loaded_words.py`: 0 ERROR.
- `rpx_diff` series -> v8: 223 .text words, all in 0x04C22000 - 0x04C22528 or kind 0x1AA's entries in the per-kind
  tables (0x04BA35D8 his descriptor +8, 0x04BB10E4 / 17E4 / 1EE4 / 25E4 / 27E4 / 2B50 / 4C78 / 4D64 / 75C4), plus 2
  words of the file info section (0x10470DA4, 0x104714C8: the patcher's CRC / size). No hooked or read code word
  moved; the text still ends at 0x04C25000 (nothing grows).
- Every word lies in the snapshot's cave range (0x04B77E20 to the text end; the step asserts it). The cave holds
  tables and code only: nothing is written there at run time.
- The rope is a weapon from the game's own weapon manager (heaps and object lists that are snapshotted). Its state is
  its own MSC work variables; Incineroar's side is his MSC globals and VAR_24 - 29. No host time, no uninitialised
  reads; the wall / floor tests are the game's stage line tests.

**What is Ultimate's** (sources):
- The rope (`model/rope/c00`, `motion/rope/c00`): 9 bones (Rot, RopeC, RopeL1 - 3, RopeR1 - 3, Throw_TR), the 7 meshes
  (pCylinder7Shape skinned to the rope bones; knotL / R, beltL, beltL3, cornerL / R on RopeC), material def_rope_001's
  textures (ids 0x40C34800 / 0x40C34801, reference/port_bases.json); c00 - c07 the same model. Motions appear 16, wait
  7, bend 61 frames; the END slot is appear reversed (Ultimate's END status plays appear with set_reverse;
  d01specialsend is unused). The bend game script's set_int(36, REBOUND_FRAME). `tools/gaogaen_rope.py`;
  `tools/gaogaen_rope_test.py --ult` checks the bones, frames and Throw_TR against Ultimate's files (max error 0.000).
- Placement (FighterSpecializer_Gaogaen::generate_rope, main.bin 0xabe800, at SPECIAL_S_THROW's start):
  param_rope back_meter 4.0 x 10 = the ropes 40 behind him, at his height, facing away from him (they bend away). A
  wall closer than that: the ropes at the wall and he moves forward to keep 40 (TARGET_X / CHECK_WALL_MOVE).
- The timeline (vl.prc param_special_s; the SpecialSThrow game script's rates 0.75 from 1, 0.5 from 20, 1 from 60 and
  FLAG_THROW_ROPE at 37): the opponent flies at through_target_speed 11.2 to the ropes (toss motion frame 37.83: the
  bend command), the rope's REBOUND_FRAME 36 later it runs back at return_speed 2.8; the lariat area is
  lariat_offset_x1 -24 to lariat_end_offset_x1 -10 behind him (motion frames 60.10 - 65.10), the failure at
  failure_offset_x1 -6 (66.53). A press before the area -> the Shoulder at it; in it -> the Lariat at once at rate
  lariat min 1 to max 2 by how far in; none (or later) -> the failure (S_THROW loop 0x72058223b0).
- The rope's commands: 1 stand (appear, then wait looped), 2 bend, 3 end (the reversed appear, then removed). The end
  comes at the release (the hit's throw flag) or when he leaves the toss / hit statuses.

**Gameplay files**: `fighters/gaogaen/gaogaen.c` (gao_rope_make / gao_rope_frame, func_2319 / 2320 / 2325 / 2326),
`fighters/gaogaen/weapons/rope.c` (generated by `tools/gaogaen_rope_msc.py`), his body `main.pac` re-keyed
(`gaogaen_rope.body`): the toss's ThrowN carries the opponent along the timeline (the flight, Throw_TR over the bend,
the landing, the run back); the Lariat's / Shoulder's ThrowN bring it to 3 behind him at their hit (frames 9 / 10); the
three victim slots play the held pose (0 - 59), Ultimate's d01gaogaenspecialsthrown (plain / dx / girl, 60 - 97) and a
run (from 98). Built by `tools/gaogaen_build.py MODEL KOOPA PKG ULT` (port.json `specials.build_args` gains `{ult}`;
the fireball's base files from port_sources `base_fighter_dirs.mario`, else vanilla): its output equals the shipped
files byte for byte.

APPROXIMATED:
- Smash 4 plays the victim slots on the victim's own frame count; they are keyed assuming the capture began on the
  toss's first frame (V = G).
- The Lariat's pose starts the opponent at the area's middle (-17), so a Lariat pressed at the area's edges jumps up to
  7 units; the failure has no slot of its own: it plays the Shoulder from 8.57 (the frame its pose is at -6).
- The run back is Incineroar's own a02run on the standard bones (Ultimate's victim plays its own run); the pose on
  the ropes is the thrown motion's last frame carried by Throw_TR; the drop from the ropes to the floor takes 4 frames
  (mine).
- The wall push moves him only onto a floor (else he stays and the ropes stand closer); there is no blast-zone /
  stage-bounds check of the ropes' spot.
- ModAnimNames.txt has the 4 rope scripts' names and `->` lines; Sm4shCommand was not rebuilt here (no mono / xbuild
  in this environment): the file is copied to the output at build time.

**Checks**:
- `gaogaen_specials_test.py` (GAO_MODEL / PAC / VBN / RPX on the v8 files): 0 problems, 297 ok; new alolan_ropes,
  alolan_whip rewritten for the timeline.
- `gaogaen_rope_test.py` (rope.mscsb, `--ult`, `--built`): 0 problems.
- `gaogaen_rope_cave.py test`: 0 failed (every weapon kind, by-design failures set apart, the rope's own).
- `gaogaen_kinetic_test.py` on the v8 exe: 0 failures.
- `port_check gaogaen` over v2, v3, Persistent trails crash fix, v4_final, kirby_copies_v1, v5, v6, the user's files,
  v7, CSS fix v2, then v8 (`--rpx` the v8 exe): **0 errors**, 89 warnings (v7's 53 plus CSS fix v2's U1
  portrait-replaced ones), 15 notes.

## CSS portraits probe (`$S/css_portraits_probe_v1.zip`, a test executable, not a fix)

User (after v2): "The DLC portraits showed fine"; a blank portrait "would appear after being selected, leaving that
screen and returning". No 400-file bound exists in the preload path (no 0x18F - 0x192 compare in it or in the resource
code; that code is the same in be400445 and 101a3866), and the cut is inside chr_13's span 58, at about vanilla's
whole preload (docs/kind-expansion.md, "The panel portrait"); the cause is still not proven, so this is a probe:
`tools/diag_resalloc_cave.py` on 101a3866 (out 5fb0a572; cave `0x04C06000` - `0x04C07000`, unused, inside the
rollback snapshot's cave region) logs `S4DIAG res-folder / res-miss / res-heap / res-fail` lines (Cemu Coreinit
Logging). `diag_resalloc_test.py` 0 failed; `check_gameplay_sites.py` 0 of 3111 differ; `check_loaded_words.py` 0
ERROR. No data files; the user goes back to the v2 executable after the test. port_check over the same install + v2 +
the probe: 0 errors, 90 warnings (U6 css-preload now a WARN: the packages add 3.21 MB / 26 files to the preloaded
folders).
