# Hero (`brave`)

> **Pending: effect delay fix v1** (docs/ultimate-port-guide.md "Effect banks to rebuild"). His shipped effect bank was
> converted before the fix: each part's start delay sits in eft's 0x448 (the emission count's random), so every
> delayed part of an effect starts on its first frame, thinned (`port_check` E16: ERROR). The next time Hero is worked
> on, ship a fixed bank: `python3 tools/effect_delay_patch.py BANK.ptcl OUT.ptcl --prefix PtcBrave --eff ef_brave.eff
> ef_common.eff` on his newest shipped `brave.010d0000.ptcl` (only the timing fields change), or rebuild it (the
> `vfxb_to_ptcl.py HERO_FX/ef_brave.eff REFLET/effect/reflet ...` command below, then `brave_build.py --bank`).
> Inputs: that bank, Ultimate's ef_brave.eff and ef_common.eff.

A port of Ultimate's Hero (the user's `brave.zip`: model/body c00-c07, motions, params, AI, the
articles). New fighter kind `0x45`, character id 63, UI name `Hero` (subtitle "The Luminary"),
base Robin. Trait: **Shooter** (no preference given; docs/character-traits.md,
`kirby_copy_trait()`). Roll-off: the default 2.2 / 1.0 (Robin's universal-mechanics scripts). His roll-off momentum
(fixes 61 / 62 / 85, `rolloff_hold_update`) is the universal version: every fighter has it since `fighters_rolloff_hero_v1`.

## v1 (`build/steve_hero_v1.zip`, with Steve)

Built as Steve's (fighters/pickel/README.md), from Robin:
- `tools/ultimate_fighter.py` profiles `reflet` (male Robin, costumes 0 / 2 / 4 / 6) and `reflet_f`
  (female Robin, 1 / 3 / 5 / 7: her own mesh names): Hero's body, hand, sword, shield and scabbard
  (and the other outfits' capes, headdress, bandana, slime, rings) in Robin's always-shown
  `fullhands`; his hair in her hair slot; his face meshes in hers by expression; her swords and
  tome empty. (Fix 16: the shield left `fullhands` for her Final / Result mouths.) 110-120 bones (Robin's count).
- motions: 316, 3 item ones on Wait1; Robin's specials on Hero's (Thunder -> Frizz, Arcfire ->
  Zap, Elwind -> Woosh, Nosferatu -> the command menu's first skill).
- melee.msbt: the sound-test names copied from Robin's ("Robin (Male)" / "(Female)") renamed
  "Hero" / "Hero (alt)".

Not yet: his own moves, spells (articles), stats, sounds, effects, portraits. Robin's tome article
shows in her specials.

## v2 (`build/hero_v2.zip`): his attacks

```
python3 tools/ultimate_fighter.py model HERO/model/body/c0N REFLET/model/body/c0N OUT/c0N --empty EMPTY --max-bones 120 \
    --have Shield,Sword1 --motions HERO/motion/body/c00 --anim-cache CACHE.json
python3 tools/ultimate_fighter.py motions HERO/motion/body/c00 HERO/model/body/c00 REFLET OUT --max-bones 120 --have Shield,Sword1 ...
python3 tools/ultimate_acmd.py DUMP/lua2cpp_brave/brave BRAVE_BODY/game.bin OUT/game.bin OUT/c00 --have Shield,Sword1 \
    --others BRAVE_BODY OUT --motion-list HERO/motion/body/c00/motion_list.bin --mtable BRAVE_BODY/motion.mtable OUT/motion.mtable \
    --vl fighter_param_vl_brave.bin OUT/fighter_param_vl_brave.bin --vl-kind reflet --effects reference/ultimate_sys_effects.json NUSKTB
python3 tools/fighter_param.py set fighter_param.bin OUT 69 264=0
```
- His hitboxes are on `sword1` (36) and `shield` (2): `--have Shield,Sword1` makes those bones play
  LHaveN / RHaveN (both hang from the hands, as HaveL / HaveR), as Sephiroth's swords.
- 27 scripts: jab 3 / 3 / 4, dash attack, tilts, smashes (forward 18 / 16, up 14 / 16, down 11 / 13
  in front at 9 then behind at 20), aerials, grabs, pummel, throws, get-up / ledge / trip attacks.
- Smash attacks: `lot_critical` / `is_flag(CRITICAL_HIT)` taken as false (the normal hits). Down
  smash's dump splits its critical branch (`if crit { A } B; operatorbool(); D`):
  `ultimate_acmd.fix_split_flag_branch` puts B back in the branch and D in its else.
- Jab: 3 hits, no rapid jab (fighter_param 264 = 0; Robin has one).

Not yet: the side tilt's second hit (`AttackS3S2`, a second press: fix 16), the critical hits, his sword
trails (`tex_brave_sword1 / 2`: trail textures to add, as Sephiroth's) and effects, sounds, specials.

## v3 (`build/hero_v3.zip`): effects, sword trails, neutral special

```
python3 tools/ultimate_trails.py --shader 3 HERO_FX/trail TRAILS tex_brave_sword1.nutexb,tex_brave_sword2.nutexb=TexBraveSwordTrace \
    tex_brave_firesword1.nutexb,tex_brave_sword2.nutexb=TexBraveFireSwordTrace ...   (the other three the same; only TexBraveSwordTraceAdd kept)
python3 tools/vfxb_to_ptcl.py HERO_FX/ef_brave.eff REFLET/effect/reflet FXDIR 0x45 IDS.json EFFECTS --prefix PtcBrave \
    --templates VANILLA/fighter/*/effect/*/*.ptcl [--variants VARIANTS.json]
python3 tools/ultimate_fighter.py motions HERO/motion/body/c00 HERO/model/body/c00 REFLET MOTIONDIR --have Shield,Sword1 --max-bones 120 \
    --add D00SpecialN2,D00SpecialN3,D00SpecialNCancel,D00SpecialAirN2,D00SpecialAirN3,D00SpecialAirNCancel --anim-cache CACHE.json
python3 tools/brave_build.py DUMP/lua2cpp_brave HERO BRAVE_BODY fighter_param_vl_reflet.bin OUT/c00 PKG \
    --rpx TEST42/cross_f.rpx --bank FXDIR --trails TRAILS --motions MOTIONDIR
```
- Effects: 17 of `ef_brave.eff`'s 103 (the ones his moves so far use: shield bash / impact, smash
  ground, sword light, the chant and Frizz's hand / shot / bullet / hit / burst effects) after Robin's
  38 sets (`effect/brave/brave.010d0000`, 4.9 MB; all 103 were 12.4 MB). Two are on his hand turned
  (-90, 0, -90): `effect_variants.py` copies (`brave_effects.json`). Left out (no move uses them yet):
  `brave_tension`, `brave_flying`, `brave_entry`, `sys_misfire` (the MP-failed puff).
- Sword trails: Ultimate's `AFTER_IMAGE4_ON` -> `Sword_Glow` shader 3 (Sephiroth's retracting trail,
  `shader/effect_trail.nsh` + the executable patch) with his textures, trail ids 264-269
  (`trail_table_cave.py` NEW_TRAILS; it now also re-applies over an executable that has the table).
- Neutral special (status 0x152, Robin's Thunder; `brave.c` `brave_n_*`): SpecialNStart, then
  SpecialNHold while special is held; Frizzle from 18 frames held, Kafrizz from 81 (held as long as special is, stored by shielding). Released (a tap
  too) -> SpecialN1 / N2 / N3, the fireball out at frame 10 / 11 / 16; shield while holding ->
  SpecialNCancel, the charge kept for the next one (lost if he's hit while charging, or loses a
  stock). Actionable from Ultimate's cancel frames (44 / 52 / 68, cancel 6) through Robin's
  `func_2246`; the air motions are swapped in by Robin's `func_2245`. Air: the fall slowed while
  charging and through Frizz (x0.8). Motions: Robin's 0x21F start, 0x223 hold, 0x227 N1, the shoot's
  custom-move variants 0x228 / 0x229 N2 / N3, Thoron's start 0x22F cancel (air + 0x1C; extra_kinds.json
  "motions", `specials_acmd.json`).
- Fireball (weapon kind 0x190, a copy of Robin's thunder, article 6; `weapons/fireball.c`): the level
  from the custom N slot; Frizz 1.6 (slowing from frame 30), Frizzle 2.4, Kafrizz 0.3 + 0.1 a frame
  up to 4.0; life 56 / 46 / 58 (`param_fireball`); bursts on a hit, a wall / the floor or at its
  life's end (BurstS / M: the hit effect; BurstL: the explosion's hits at 1 and 19). Its scripts are
  Ultimate's `brave_fireball` ones on its bone 0 (Frizzle's two balls in one place).

Not yet: MP (every spell works; Ultimate's MP checks taken as passed), Zap / Woosh / Command
Selection, the stored-charge glow on his hand (`brave_fire2_hold_flash` / `fire3_hold_flash`, status
code in Ultimate), Frizz's damage drop at frame 30 (`ATK_POWER` 9 -> 6), the air shoot hop, his sounds
(Robin's charge sound plays in the hold).

## v4 (`build/hero_v4.zip`): Zap and Woosh

Built as v3 (`tools/brave_build.py`, the effect bank with 18 more effects: 35 of his 103, 6.4 MB, five
turned variants; motions `--add` the side / up special animations too, extra_kinds.json "motions").
- Side special (status 0x153, Robin's Arcfire; `brave.c` `brave_s_*`): SpecialSStart, SpecialSHold while
  held (Zapple from 9 frames, Kazap at 26, which goes off by itself), released -> SpecialS1 (Zap) /
  S2 (Zapple); Kazap: SpecialS3 (the sword raised) then SpecialS32 at its frame 19 (the strike; Ultimate's
  lightning starts 85 above at frame 10 and falls 10 a frame). The bolts are his own hitboxes. When one
  hits, Zap's lightning lands on that fighter: the spark article (weapon kind 0x191, article 7) at its
  player slot, once a fighter per cast. The slot is found from the last fighter hit's offset and the slot
  positions (docs/position-variables.md); the spark waits 3 frames (activate_wait_frame) and hits for 8.
  Motions: start 0x258 / 0x25C, hold 0x259 / 0x25D, Zap 0x257 / 0x25B, Zapple 0x25A / 0x25E, Kazap
  0x230 + 0x231 / 0x24C + 0x24D (Thoron's slots).
- Up special (status 0x154, Robin's Elwind; `brave_hi_*`): SpecialHiStart, SpecialHiHold (Swoosh from 10,
  Kaswoosh at 28, by itself), then SpecialHi1 / 2 / 3: the tornado article (0x192, article 8) at his own
  slot's position at frame 4 / 6 / 8 (24 / 33 / 52 frames, param_tornado), the rise from frame 5 / 12 / 11.
  Ultimate's rise is jump_distance 42 / 64 / 99 at jump_accel_y 0.145 / 0.16 / 0.1. Here it starts at
  sqrt(2 x distance x accel) and slows by that accel to 0. Then the slowed fall (end_accel_y x0.96,
  end_max_speed_y) runs to the motion's end -> SpecialFall; landing -> LandingFallSpecial. Ledges from
  frame 11 / 20 / 18 (Robin's `func_56`); the charge's air fall held to 0.45. Motions: start 0x260 / 0x26C,
  hold 0x261 / 0x26D, Woosh 0x25F / 0x26B, Swoosh 0x262 / 0x26E, Kaswoosh 0x263 / 0x26F.
- Articles: `weapons/thunder_base.c` (Robin's thunder MSC up to `func_40`) + `fireball.c`, or + `placed.c`
  + `spark.c` / `tornado.c`. Placed articles read level + 4 x slot from their custom number and move to
  that slot's fighter (the position variables). A hit keeps them on ("on_hit": 1, instead of thunder's
  removal). Their scripts are Ultimate's `brave_spark` / `brave_tornado`.

Not yet: Command Selection (down special: still Robin's Nosferatu), MP, Kazap's armour (15 damage), the
air hop when Zap hits, Woosh's sideways speed params (his normal air control), the special-fall landing
lag per level (12 / 22 / 29), sounds.

### v4b: the executable fixed (`build/hero_v4b.zip`)

From v1 on, the new fighters' articles made `weapon_expand.py`'s cave (0x04B8C000, its LIMIT
0x04B92000) run past 0x04B90000 into `acmd_ext_cave.py`'s code (the ACMD extra commands): 893 of its
1627 words overwritten in v4's executable (`tools/acmd_ext_test.py` crashes on it; the kind / weapon
tests didn't see it: they compare the caves' outputs with `--others`, and acmd_ext's wasn't passed).
weapon_expand.py's cave is now 0x04BB0000-0x04BB8000 (kind_expand.py's ends at 0x04BB0000). Test with
`--others` for every cave in the executable (acmd_ext, series, smash_button too) and run
`acmd_ext_test.py PATCHED build/cross_f.rpx`.

## v5 (`build/hero_v5.zip`): Command Selection, with its menu in the damage panel

```
python3 tools/brave_build.py ... --menu TRAIT_DMG_DIR       (v4's command + the damage panel with the trait badge)
```
- Down special (status 0x155, Robin's Nosferatu; `brave.c` `brave_lw_*`): SpecialLwStart, then
  SpecialLwSelect with the menu open. Four spells are drawn at random, weighted by Ultimate's
  `param_special_lw_command_data` lot_prob, among the spells made so far (`brave_lw_weight`). The stick
  moves the cursor (up / down past 0.5, again every 12 frames while held). Attack, or special once it
  has been let go, casts; the cast spell's row stays up 30 frames. Shield or 480 frames
  (command_select_time_limit) -> SpecialLwCancel. The air fall is held to 0.45 while choosing. Spells so
  far: 17 Flame Slash, 18 Kacrackle Slash, 19 Metal Slash, 20 Hatchet Man (Ultimate's SpecialLw17-20 /
  SpecialAirLw17-20, their sword hitboxes and effects).
- The menu: Ultimate draws it next to Hero; here it is four rows above his damage panel
  (`ui/info/dmg`): `tools/brave_menu_art.py` draws a plate for each of the 21 spells, plain and highlighted
  (name, MP cost); `tools/dmg_brave_menu.py` adds a row sprite (frame n = spell n, 21 + n highlighted)
  placed four times (`spell0_mc`-`spell3_mc`) in each panel layout, on texture slot 134
  (`img-00134.nut`, BC3 512x1024). `tools/trait_badge_cave.py`'s menu routine (0x04B85000, run for every
  panel slot after the trait badge) shows them for a Hero (the fighter object's kind 0x45) from his
  work ints 0x1000009E (0x4845xxxx: bit 2 open, bits 0-1 the cursor's row) and 0x1000009F (0x48xxxxxx:
  the rows' spells, 5 bits each), and hides them everywhere else. `tools/trait_badge_test.py` covers it.
- Motions: start 0x277 / 0x283, select 0x278 / 0x284, cancel 0x279 / 0x285, spells 17-20 0x27A-0x27D /
  0x286-0x289 (Robin's Nosferatu slots; Ultimate's spell animations are shared: Flame and Kacrackle
  Slash both play `skill3`).

Not yet: the other 17 spells (Heal, Sizz / Sizzle, Bang / Kaboom, Whack / Thwack, Magic Burst,
Kamikazee, Kaclang, Acceleratle, Oomph, Bounce, Snooze, Hocus Pocus, Zoom, Psyche Up), MP (the costs
are on the plates; nothing is spent or greyed out yet), Metal Slash's metal KO, the menu blinking near
its time limit.

## v6 (`build/hero_v6.zip`): the window drawn like Ultimate's

Ultimate's window, from SmashWiki's screenshots (`Hero_MP_Comparison.png`: the international version;
the Japanese one has a white frame): one translucent black window with rounded corners and a dark brown
frame over the left two thirds of the panel, the four names in white (no costs on the lines), Dragon
Quest's gold pointer (two knobs and a tapered blade) over the window's left edge by the chosen line, and
a small window "MP nn" with the chosen spell's cost at its bottom right. `tools/brave_menu_art.py` draws
them to Ultimate's proportions (`LAYOUT`, in the 1-4 player panel's units) at 1.25x, in the Wii U's
shared font (FOT-Rodin: `--menu-font` Cemu's `resources/sharedFonts/CafeStd.ttf`; not in the repository,
Inter Medium stands in without it). `tools/dmg_brave_menu.py` puts them on one 1024x1024 texture (slot
134) and places `cmdwin_mc`, `spell0_mc`-`spell3_mc` (names, + 21 greyed for MP), `cmdcur0_mc`-
`cmdcur3_mc` and `cmdmp_mc` in each panel layout (the 5-8 player and small panels at 0.8, moved as the
trait badge is). `tools/trait_badge_cave.py`'s menu routine goes through the ten elements (window: open;
names: the row's spell, greyed by int 0x1000009F bit 20 + row; pointer: the cursor's row if it has a
spell; MP window: the cursor's spell). Shield or jump shuts the menu (SmashWiki); the chosen spell's
window stays up 70 frames (decided_command_window_close_frame).

Not yet: the MP bar above the panel (Ultimate's blue "MP 100" bar) and MP itself; the window's
opening / closing animation.

## v7 (`build/hero_v7.zip`): MP, the other 17 spells, Ultimate's menu

**MP** (`brave.c` "Hero's MP", `brave_frame` in place of the per-frame `func_82`): 100 at most, full at the
match's start (Entry) and after each stock (Rebirth, `func_235` → `brave_rebirth`); 1 back a second
(`sp_recover_frame` 60), not while a special charges or the menu is open; 0.8x the damage his other
moves deal (the other fighters' damage, through the position variables' slot `DAMAGE`, taken while his
attack has hit; his specials don't count). Costs (Ultimate's `sp`): Frizz / Frizzle / Kafrizz 6 / 16 /
36, Zap / Zapple / Kazap 8 / 18 / 42, Woosh / Swoosh / Kaswoosh 5 / 9 / 18; a charge pays for the highest
level his MP covers (Kazap / Kaswoosh wait for the release instead of going off by themselves); with
none, the spell fizzles: `SpecialLwFail` (N, S) or `SpecialHiEmpty` (a hop, no whirlwind). The menu
greys out the spells he can't pay for and puts them last; choosing one: `SpecialLwFail`.

**The gauge and the menu, from Ultimate's files**: `tools/brave_menu_art.py` reads Ultimate's battle
HUD (`ui/layout/info/info_melee/info_melee/layout.arc`, `--menu-layout`; `tools/sarc.py`,
`tools/bntx.py`): the part `p4_info_melee_lct_brave` gives the window, the one-row window of a cast spell,
the cost window, the 16-frame spinning pointer, the gauge's pill and its blue / green fills, and their
places (its panes) and behaviour (its animations: the pointer's spin, 2 frames a texture; names greyed
x 107/255; the window greyed when the spell at the cursor is too dear; the fills stretched 1-159 px for
0-100 MP; the cast spell's row window). The text (names, "MP", numbers) is the Wii U's FOT-Rodin, at
Ultimate's sizes. The MSC writes three ints the panel cave reads (`tools/trait_badge_cave.py`):
`0x1000009C` the gauge (MP, and what's left after the cost in view: green), `0x1000009E` the window
(shown, cursor, opening / closing frame, cast, blinking in the last 2 seconds of the 8-second limit,
the pointer's frame) and `0x1000009F` the rows' spells and which are greyed. The window opens and closes
with a short vertical stretch (5 + 4 frames).

**The spells** (`brave_lw_cast`; Ultimate's scripts for the motions, extra_kinds.json "motions" in
Robin's free slots `0x220`-`0x26A`):
- Heal: 11% healed. Sizz / Sizzle, Bang / Kaboom, Whack / Thwack, Snooze: articles 9 / 10 / 11 / 13
  (`weapons/shot.c` + `flash.c` / `explosion.c` / `deathball.c` / `sleep.c`, weapon kinds 0x193-0x195,
  0x197): a flame that bursts into a pillar on a hit, a bomb that explodes at its range's end or on a
  hit, a curse that KOs a fighter it touches with Ultimate's chance (sent below the blast line), a gust
  whose hitboxes put fighters to sleep (Effect 9).
- Magic Burst (all his MP) / Kamikazee: the crash article (12, `placed.c` + `crash.c`) on him; Magic
  Burst holds him in the air to frame 136; Kamikazee KOs him at its end (v8: flag 0x20000043).
- Kaclang: invincible steel for 300 frames. Acceleratle: 600 frames of x2 speeds (`kirby_stat_cave.py`
  profile 3 through the marker int `0x1000008E`, which Robin's Levin Sword code no longer touches).
  Oomph: 720 frames of x1.15 damage; Psyche Up: x1.15 until his next hit lands (`strike_cave.py`'s
  bit). Bounce: 720 frames of a reflector (x1.5 damage, x1.2 speed). Hocus Pocus: one of full MP, no
  MP, 600 frames invincible or invisible, Oomph, Acceleratle, Psyche Up, a Kaboom, a Sizzle. Zoom: up
  off the screen (intangible), then down above a fighter on the ground.

**Bounce's reflector** (`tools/brave_reflect_cave.py`, tested by `tools/brave_reflect_test.py`): every
fighter has room for reflector groups, but only a kind's own setup gives one a shape (Kirby's and
Zelda's do, Robin's doesn't, so a reflector on Robin's kind wrote into an unused slot and nothing
reflected). The first instruction of Robin's setup (`0x02F60194`) now goes through a cave that sets up
reflector group 3 with one shape as Kirby's setup does (`REFL_GROUP_INIT` `0x02C6F5FC`, then
`0x0200BD8C`); the MSC (`brave_reflect`) gives it its shape (`ShieldModule(0x2717, 3, ...)`) and turns
it on / off. Robin gets the (unused) group too.

Smaller: `tools/ultimate_acmd.py` maps `collision_attr_ice` to Smash 4's freezing (4, Lucas's PK
Freeze: Kacrackle Slash freezes), `sleep_ex` to sleep, `virtualcenter` to the hip; Ultimate's `f32::NAN`
shield damage is 0; `sys_misfire` (a spell failing) is the attack smoke. The effect bank has the spells'
effects (75 sets; 10.9 MB, Robin's 2.5 MB included).

Not checked in game: everything above (the executable caves are emulator-tested, the MSC isn't).
Approximations: Oomph / Psyche Up are x1.15 damage (Ultimate: x1.2 and x1.1 knockback), Acceleratle one x2
on every speed, Whack's chance formula is used for Thwack.

## v8 (`build/hero_v8.zip`): Magic Burst scales, on-the-spot KOs

- **Magic Burst** scales with the MP it takes: the crash article has four weaker copies of Crash1 (each
  hit x 0.2 / 0.4 / 0.6 / 0.8: `tools/brave_build.py` `CRASH_TIERS`), Hero picks one from the MP spent
  rounded up to the next 20 (`brave_burst_motion`; over 80: the full 44.6%). `placed.c` now takes each
  article's level count and lives from it (`pl_levels`, `placed_life`).
- **Whack / Thwack** KO with the game's own instant KO: a successful roll puts the curse on that fighter
  for 3 frames playing `deathballko`, its hitbox with effect 0x10 (Death: "instantly KO fighters", Smash
  Run's Orne; the hitbox effects sheet in `docs/resources.md`), its own hit group, unblockable, fighters
  only; then it goes back on its way (`deathball.c` `sh_tick`).
- **Kamikazee** KOs Hero at its end with instance flag `0x20000043` ("causes KO": he explodes as if KO'd,
  as in Stamina mode; `reference/msc-note-sheet/Variables.csv`), as the user's Captain Falcon's 1-in-100
  jab does (`ON_FLAG 0x20000043`).

## Fix 9 (`build/hero_steve_fix9.zip`, with Steve's): his head, his stats

- Head: Robin's `model.jtb` table 1 (`SwordN`, `FaceN`: bones Robin's own code drives) had been pointed
  at RHaveN / HeadN, and in game his head came off his neck. Each is now a bone of its own
  (`ultimate_fighter.py` `Skeleton.add_joint_bones`, as Steve's; fighters/pickel/README.md); his
  `--max-bones 120` now counts them, so the costumes at the cap merge two more skirt tips
  (`S_SkirtRB3` / `RB4`; c00 / c03 / c04 / c07 change their NUDs).
- Stats (fighter_param kind 0x45; they were Robin's), Ultimate's, as Steve's:
```
python3 tools/fighter_param.py set fighter_param.bin OUT 69 1=0.16 2=0.08 3=0.98 7=0.05 8=1.88 9=0.08 10=0.03 11=1.84 13=0.95 \
    14=0.8 15=1.2 16=1 17=23.8 18=13.95 19=31 20=0.045 21=0.01 22=1.01 23=0.008 24=0.094 25=1.57 27=2.512 28=10 29=12 30=14 \
    31=8 32=18 33=101 34=2
```
- Fix 10 (`build/steve_fix10.zip`): jump squat 3 frames (Ultimate's; Robin's 6): fighter_param 12.

## Fix 11 (`build/hero_seph_fix11.zip`): the compiler bug behind his specials

msclang compiled a call whose value is used and whose arguments call functions too (`f(g(x))`) with
the push bit on the inner call's `try` instead of its own (`addArg` took the nearest `try` back), so
`f`'s value never reached the stack. His MP checks are all `brave_can_pay(brave_*_cost(level))`: every
frame of neutral / side / up special and the menu (`brave_*_hold_level`, `brave_*_loop`, `brave_lw_grey`
/ `_draw` / `_loop`) left the VM stack a value off (no spells, wrong motions, no menu). Fixed in
`tools/msclang_nested_call.patch` (applied by `tools/setup_toolchain.sh`); `tools/msc_stack_check.py`
(the stack depth along every path of every script) found these 9 and nothing else in any fighter
but Sephiroth's two (`edge_n_change` / `edge_n_loop`).

## Fix 15 (`build/hero_fix15.zip`): his spells appear

- None of his articles past Robin's were ever made: the ArticleModule makes instances only for the
  article-list entries before the first special one (bit 31; Robin's id 6, kind `0x80`), and his 8 were
  added after it (docs/weapon-expansion-code.md section 2). `weapon_expand.py` now puts a fighter's new
  articles before its base's first special entry, so his are ids 6-13 (fireball 6, spark 7, tornado 8,
  flash 9, explosion 10, deathball 11, crash 12, sleep 13) and Robin's special one is 14; `brave.c`'s
  `brave_generate` ids follow. Only his list changes (Supamario's and Sephiroth's have no special entry
  before their new ones).
- Neutral special: fully charged (81 frames: Kafrizz) it went off by itself; undone after (Ultimate's
  holds it, and shielding stores it).

## Fix 16 (`build/hero_fix16.zip`): the side tilt's second hit, his shield on his back

- Side tilt 2 (fix 16 tried the game's own side-tilt combo, status 0x28 `func_276`: a second press once
  the script sets `0x2100000D`, Ultimate's `ENABLE_COMBO` at frame 16, plays motion 0x59 up to
  fighter_param 265 `attack_s3_count`, set to 2; in game the first hit only repeated. Fix 17: Hero's
  own loop, `brave_s3_*`, and 265 back to 1). Motion 0x59 (empty in Robin's table) plays
  Ultimate's `c01attacks32` (extra_kinds.json "motions", `--add C01AttackS32`); its script from
  Ultimate's `AttackS3S2` (specials_acmd.json, slot 0x59; the vl's cancel frame 48 for it).
- Shield: Ultimate hides `brave_shield` and shows `brave_shieldb` (on his back) in 180 motions (smash
  charges, specials, Command Selection). Robin's Final / Result mouths are never shown in battle (her
  face material animations never key them on), so they now hold the shield in hand / on his back
  (`ultimate_fighter.py` `REFLET_VIS` / `REFLET_F_VIS`), driven per motion by those two tracks (the hand
  one shown where a motion has none); the motion step reads each costume's own slot names (male and
  female Robin's differ). Her two mouth meshes (`brave_Mouth_Final`, `PatternA`) are left out.
- Built as before, with BRAVE_BODY = Robin's vanilla `script/animcmd/body` with the universal-mechanics
  `game.bin` (the roll-off scripts): a body folder whose effect.bin already has Robin's effects moved to
  kind 0x45 (`0x445....`) would point her leftover effects at Hero's bank instead of hers.

## Fix 17 (`build/hero_fix17.zip`): his textures, side tilt 2, the held Kafrizz

- Fix 16 shipped the rebuilt models without their `model.nut`: the shields' new slots change the
  texture list's order (same size, other ids), so every costume drew the old textures in the wrong
  places. Ship a costume's `model.nut` whenever its `model.nud` is rebuilt.
- Side tilt: status 0x28's main is Hero's `brave_s3_main` (Robin's `func_275` with its own loop):
  an attack press from the status's third frame on is kept, and from motion frame 16 the loop plays
  motion 0x59 (`AttackS3S2`) once, then hands on to Robin's `func_277`.
- Neutral special: at 81 frames (Kafrizz) the flash (`brave_chant_finish`, `EffectModule(0x2717, ...)`;
  Ultimate's `SpecialNHoldMax` also has `brave_fire3_hold_flash`, not in his bank yet) and the charge is
  stored as a shield cancel's (`brave_n_change(3)`); a stored Kafrizz is cast at once (fix 15's
  auto-release undone).
- Mouth: fix 16 gave every motion a face entry (for the shields), and an entry replaces `default.mta`,
  so the motions Robin has none for lost the default mouth. `ultimate_fighter.py` now starts those
  entries from the default's keys (Steve's tools, the same mechanism, get it too on his next rebuild).

## Fix 18 (`build/hero_fix18.zip`): his hurtboxes, ECB and ledge-grab boxes

`tools/ultimate_vl_shapes.py VL_IN VL_OUT HERO/param/vl.prc MODEL/c00` (over the vl with Ultimate's
blends, `ports_dash_fix`): Ultimate's 11 hurtboxes (Robin's 7) and their hit points (group 10), its ECB
points (head -0.5 x, shoulders, knees, hip; Robin's had the forearms) and ledge box (0, 10.5, 16.5,
16; Robin's (0, 8, 16, 16)), the tumbling box (0, 4, 9.9, 9.6).


## Fix 19 (`build/hero_fix19.zip`): no tomes or Levin Sword thrown away

Robin's code still counted her tome and Levin Sword uses down (her jab, smashes, aerials and the
special statuses Hero's moves sit on): a spent one set a bit in `0x10000091` (`BattleObject 0x3ec`) and
the status check `func_2254` sent him into her discard status `0x8c`, the tome or sword thrown, then
her pick-up status. `brave_keep_items()` (in `brave_frame`) keeps the five counters full every frame
(Thunder `0x10000083`, Elwind float `0x2f`, Arcfire `0x1000008a`, Nosferatu `0x10000086`, the Levin
Sword `0x1000008c`) and clears the bits; `func_2254` never changes status. Only `brave.mscsb` changes.

## Fix 20 (`build/hero_fix20.zip`): Woosh's whirlwinds, multi-hit placed articles

- Whirlwinds: their meshes are directional (velocity-aligned) with `rotate_init` X 180 but
  `is_rotate` 0 1 0; turned so they hung upside down under the stage. `tools/vfxb_to_ptcl.py` drops a
  directional mesh's rotation about the axes `is_rotate` disables (observed on these; billboards and
  the chant's type-4 rings keep theirs). 32 emitters change: the three Woosh sets, Acceleratle /
  Oomph's whirlwinds, the charge wind, the smash crown's Z wobble.
- Multi-hit: the placed articles' first hit asked for status 1 (`"on_hit": 1`), and the status change
  cleared their hitboxes: Swoosh / Kaswoosh (Ultimate's re-hit 7) hit once. `weapons/placed.c` goes
  to status 1 at once from status 0; status 1 places the article and plays its motion, and a hit then
  changes nothing.

## Fix 21 (`build/hero_fix21.zip`): effect brightness

The Frizz test (`hero_frizz_test`: each charge level's fireball with one group of Fire1Bullet's
emitters: glows, sparks, fire) showed the purple in all three, always at the brightest spot: Smash 4's
bloom / glare on colours far over 1 (Frizz's spark1 4.4 = colour x `color_scale` 4.0; 86 of Hero's 840
emitters over 2.5, vanilla's 99th percentile 2.0). `tools/vfxb_to_ptcl.py hdr_scale` compresses a
particle's peak over `HDR_START` 1.2 to a quarter (4.4 -> 2.0), hue kept, through `color_scale`: 387
emitters change.

## Fix 22 (`build/hero_fix22.zip`): Robin's Thunder orbs, Kafrizz's ball

- The purple crescent on every Frizz level (the Frizz test, then fix 21, kept it) is Robin's own
  Thunder orb: the fireball is a Thunder copy and the game's code plays the base bank's entries 1-3
  (Thunder / Elthunder / Gigathunder bullet) on it. `tools/vfxb_to_ptcl.py --empty 1,2,3,4,6,7,b`
  empties those entries (set, model, meshes 0, as 403 vanilla entries): Thunder bullets / hit,
  Thoron, the Levin Sword's sparkle and flare model.
- Kafrizz's solid yellow disc: `sphere1` has eft2's fresnel alpha (0.3 - 1.0). Ultimate's vertex
  program (the WindowSmash shader translator on `ef_brave.eff`) multiplies the alpha by
  smoothstep(near, far, |N . V|); on a billboard mesh (types 0 / 7) turning only about Z, V is the
  mesh's Z, so `fresnel_bake` puts it in the vertex alpha. 8 emitters (the ball, Bounce's barrier,
  Acceleratle / Oomph's flare3); the other ~90 fresnel emitters need a shader with the view vector.

## Fix 23 (`build/hero_fix23.zip`): whirlwinds upright, colours held near 1

The whirlwind test (each Woosh level one part: meshes red, particles red, meshes opaque): the meshes
drew as a flat red ring at his feet, the whirlwind end-on (eft's type 3 on a mesh); the particles
drew; the opaque pale-blue meshes glowed purple. So:
- `vfxb_to_ptcl.py`: a directional mesh whose velocity is only along the emitter's Y (no
  all-direction speed or spread) is type 4, the emitter's frame (48 emitters).
- `HDR_START, HDR_KNEE = 1.0, 0.05`: vanilla fire keeps its colour keys at 1.0 - 1.05 (the colour in
  its textures); colours over that glowed purple in the bloom.
- `fresnel_bake` takes the normals from the triangles (`face_normals`): Kafrizz's `sphere1` model has
  none, and the +Z default baked a flat 1.

## Fix 24 (`build/hero_fix24.zip`): Kaswoosh's two whirlwinds, no Thunder orb on Frizz

- Kaswoosh: Ultimate's two whirlwinds sit on the article's bones Tornado1 / Tornado2, which its
  `d02specialhi3` animation sends round each other (3 - 12 units out); with no model here both
  drew on bone 0, the same as Swoosh's one. `brave_build.py` puts them `KASWOOSH_SPREAD` (7) either
  side along Z with their hitboxes (IDs 0 / 2 / 4 and 1 / 3 / 5), and adds the launch Ultimate has
  under `if life <= 2` (dropped by the translator) at frame 50 of its 52.
- Frizz's purple-blue orb, every level, through fixes 21 - 23: Robin's own Thunder orb, played by
  the game's native Thunder code (0x031DBDF4: effect `0x032C0001` - `3` by charge level) from
  Robin's real bank, which `base_effects_cave.py` loads for Hero too; Hero's articles are copies of
  the Thunder, so they ran it. `tools/thunder_orb_cave.py` gives every other kind effect id 0 (as
  the code does itself for levels over 2).

## Fix 25 (`build/hero_fix25.zip`): own pixel programs for every effect part (test)

The fix 24 videos against Ultimate's: Frizzle's flames dark red blots (Ultimate's white-yellow to
orange), the whirlwinds faint. Ultimate's `ef_cmn_fire00` is a flipbook whose alpha is the flame and
whose rgb its hot core, coloured colour 1 -> colour 0 by it; Smash 4's stock pixel programs take a
texture's colour and alpha from one channel, so `combine()` folded every part into one shape and one
colour (the life mean: red). Now (`tools/eft_pixel.py`, docs/ptcl-format.md "Pixel programs"):
- every emitter keeps its template's vertex program and gets a pixel program of its own: eft2's
  colour modes 0-3 and alpha modes (erosion included) exactly, from an RGBA texture (BC5 R R R G
  when the colour input is grey) holding Ultimate's colour input in rgb and its alpha input in a,
  the other samplers combined in with eft2's own multiply / add (`exact_texture`);
- alphas past 1 (the whirlwind body's custom shader 8 at 2 - 4x) become the program's gain;
- templates: any slot-0 format (the program is ours), ranked first by whether ours can replace
  theirs, then by animated colour tracks where Ultimate's change (fire1's white flash at birth was
  lost to a constant template). All 563 of Hero's emitters take the new path (`--no-exact`: the old).

## Fix 26 (`build/hero_fix26.zip`): F-smash crash

Fix 25 crashed on F-smash's ground hit (Cemu log: PPC 0x04A5E154, a null read of the emitter
instance's +0x2A0, from 0x04A63A20). The runtime calls a per-particle hook for each of the emitter's
words 0x32C - 0x33C (0x04A62744 ff.); value 2 animates by the key-animation table, which
`Ptcl.import_emitter` doesn't copy. Fix 25's colour-track ranking picked seven such templates (the
ground flare among them); templates with key animation are now left out. Converted meshes also always
get normals (from their triangles) and a vertex colour: an absent attribute is an empty buffer, which
a template reading it hits ("GX2RSetAttributeBuffer(): Offset exceeds buffer size").

## Fix 27 (`build/hero_fix27.zip`): Ultimate's brightness, clamped in the pixel program

F-smash on fix 26 against Ultimate's: the ground spikes (`impact2_frontL`: colour mode 1, colour 0 x
`ef_donkey_line01`'s rgb, grey bands 0.2 - 0.8 under a solid spike alpha, colour scale 2.0) drew
dull grey with dark tips; in Ultimate the product runs past 1 and saturates yellow. `hdr_scale`
(fix 21 - 23) had squeezed the colour to ~1.05 before the texture multiplied it. With own pixel
programs the colour scale is now Ultimate's and the program clamps the drawn colour to 0 - 1 where
it's last written (nothing past 1 reaches Smash 4's bloom, the purple haze `hdr_scale` was for).
Template programs (`--no-exact`) still get `hdr_scale`.

## Fix 28 (`build/hero_fix28.zip`): hidden emitters, colour 1 on every template, mesh samplers

- F-smash's solid yellow zigzag was `impact2_frontL`, which has eft2's `is_particle_draw` 0: Ultimate
  never draws it (no child emitters either). Such emitters are skipped (4 in Hero's bank: Tornado3
  rock1, Flash1 / Flash2 flare2 too).
- Kafrizz's black ball: `sphere1` / `spherering1` / `flare1` (colour mode 2) got templates whose
  programs pass colour 0 only (inputs 0, 6, 10); `eft_pixel.source` fell back to colour 0 x texture,
  and sphere1's `ef_cmn_grade00` (alpha 1 everywhere, rgb a dark-ended gradient) at alpha 2 drew an
  opaque black ball. Templates are now ranked by passing colour 1 when the mode needs it, and a
  program on one that doesn't gets colour 1 as constants (its life mean x the colour scale).
- A mesh's other samplers (sphere1's `ef_brave_mask02`) come in as their mean (they read other UVs).

## Fix 29 (`build/hero_fix29.zip`): flipbooks shown as one cell fade by their cells' ink

F-smash on fix 28: the spike burst and ring still solid where Ultimate's are see-through. Their
flipbooks (`ef_cmn_impact00`, `ef_brave_ring00`: eft2 pattern 1 / 2) have no template with the mode,
so the first (thickest) cell showed all life. `flipbook_fade` scales the alpha track by each cell's
mean alpha as Ultimate plays the table (life-fit: spread over the life; clamp / loop: a cell each
`frequency` frames) against the shown cell's: 104 of Hero's emitters (impact1 ends at 0.14, the ring
at 0.17). The crown (`crown2_back`) is as opaque in Ultimate's data (texture red x vertex alpha x
alpha 1, emitter alpha cb10[48] = 1 with no LAST_EFFECT_SET_ALPHA in the script).

## Fix 30 (`build/hero_fix30.zip`): UV scrolls run Ultimate's way

F-smash on fix 29 (colour test: `crown2_back` green): the crown's band is a wide solid wave that stays
up all life; Ultimate's is a thin crown of spikes that sinks into the floor in its 8 frames. Its UVs
scroll V by 0.09 + 0.07 a frame with the scale growing 0.7 + 0.08 a frame (V clamped): in Ultimate,
scale (v - 0.5) - shift + 0.5 moves the texture's white band down the cone (v = 1 is its foot) and
under it, leaving the spikes. The converter wrote the shifts negated, so the band climbed the cone
and stayed. eft subtracts them as eft2 does: cross_f.rpx 0x04A5A6AC copies 0x514-0x54C into the
static uniforms (shtAnim0) unchanged, and every vanilla vertex program that scrolls (621) draws
s (uv x repeat - 0.5) - (frame x rate + initial +- random) + 0.5 on U and V. `set_uv_anim` now
writes eft2's values as they are: every scrolling part of every converted effect turns round (the
fire's flow, the whirlwinds, F-smash's crown). The earlier corpus reading (`docs/ptcl-format.md`) is
corrected; Sephiroth's bank still has the negated shifts until it is rebuilt.

## Fix 31 (`build/hero_fix31.zip`): whirlwinds move and show

Test 30 (Woosh / Swoosh / Kaswoosh against the Ultimate video): the whirlwinds thin, faint blue
arcs at the floor; Ultimate's thick white columns of rising streaks.
- **UV animation ranks before the colour tracks** (`Templates.get`). Woosh's `tornado1_*` (their
  streaks stretch over life: UV scale animation) took templates without it, picked for follow type 2
  (position only) and animated colour, and stood still. Position-only following now takes a
  fully-following template (no type-4 mesh template with follow 2 animates UVs), then the UV
  animation decides. Bakes frozen at their start: 145 -> 76 of Hero's emitters.
- **What a template can animate keeps animating.** A scroll-only template for a part wanting scroll
  and scale (Swoosh's `tornado2`) had the whole UV transform frozen into the mesh; now only the
  starting scale (or rotation) is, and the scroll runs (7 emitters).
- **Bakes about the texture's centre:** `uv_transform` scaled about the corner (uv x scale - shift);
  both games scale about the centre (the same reading as fix 30's), so every baked mesh with a UV
  scale was offset.
- **Alpha input 2 is "one":** Ultimate's shader for `tornado1_f2` (WindowSmash) never reads its second
  texture's alpha; taken as that alpha (mean 0.34), it dimmed the whirlwind to a third.
- **Same-UV samplers combine texel by texel** on meshes: Swoosh / Kaswoosh's columns multiply
  `ef_cmn_wind00` by itself through identical UVs (red x alpha), which had come in as its mean
  (x 0.39, flat). 14 emitters.
Still missing on the columns: the dissolve threshold (custom shader 8, `CSDP`).

## Fix 32 (`build/hero_fix32.zip`): second textures drawn live, the dissolve

Step 1 of "a template for every Ultimate effect": own pixel programs that read two textures, each
with its own coordinates and UV animation, and Ultimate's dissolve.
- **Two-texture templates** (`tools/eft_pixel.py`): a vanilla program sampling slots 0 and 1
  straight from its inputs is replaced by one that samples both and combines them as Ultimate does
  (texture 0 x or + texture 1, colour and alpha each by eft2's tex1 / tex2 blend), then the colour /
  alpha combiner. The vertex program is the template's: slot 1's UV block (0x550) gets the second
  sampler's repeat, scroll, scale and rotation (`set_uv_anim(..., slot=1)`).
- **Which sampler goes live** (`live_sampler`): one moving apart from the main one (its own UV
  animation, repeat or UV set; a mesh: the same UV set only). The two trade slots when the template
  animates them better that way round (texture 0 x texture 1 either way), 15 emitters. 81 of Hero's
  emitters now draw a second texture moving as Ultimate's does (fire's flow over its shape, the
  whirlwinds' second layer, the auras' noise) where it came in frozen at its start or as its mean.
  Still frozen / meaned: 27 whose mesh UVs are baked (the template can't animate slot 0's UVs; slot
  1 would read the baked ones), 34 with no two-texture template of their type, blend, follow and
  flipbook mode.
- **Templates with shader parameters** whose vertex program parameter-free emitters run too count
  as plain once their pixel program is ours (half the two-texture templates had parameters).
- **Dissolve** (Ultimate's custom shader 8, read from Woosh's / ring2's Maxwell code): a pixel goes
  where sampler 1's alpha is under colour 1's alpha (over life: the whirlwinds eat away from 7% to
  100%), alpha x (mask - threshold) / width over the edge (width: the `CSDP`'s first float, 0.05 /
  0.12). Our program reads the mask from texture 0's green (grey colour in red and blue; RGBA8,
  uncompressed) and the threshold from a colour track: colour 1's (colour 1 then a constant in the
  program), or colour 0's when its rgb is constant (6 emitters). Smash 4 scales colour tracks by the
  colour scale (cross_f 0x04A588CC): the threshold is written divided by it. 10 of the 14
  converted dissolve parts (fix 32's notes said 14 of 18, counting the undrawn ones twice); Woosh's
  `tornado2_f` (and the three Wind ones) don't: no template animates both its scroll and a colour
  track, and the scroll ranks first. (Fix 33: all 14.)

## Fix 33 (`build/hero_fix33.zip`): templates chosen by what their vertex programs draw

Step 2 was to be vertex programs of our own for meshes. Reading the vanilla ones first
(`tools/eft_vertex.py`, `docs/ptcl-format.md` "Vertex programs") showed most of the template limits
the converter worked around aren't in the programs at all:
- **UV animation:** the slot's mode word (0x510) is read by nothing (not the uniform fill, no
  vertex program); a program draws all of a slot's scroll, scale and rotation or none (13022
  vanilla emitters checked; 2900 slots run a full program under a narrower word). Templates were
  ranked by the word: "UV animation 7: template has 2" and its mesh bakes mostly weren't real.
- **Flipbooks:** the CPU turns the mode word (0x500) into flags every flipbook program tests, all
  five modes; any flipbook template plays any mode once the word is Ultimate's.
- **Follow types:** the CPU's (0x310); one program serves 0, 1 and 2 (only programs reading the live
  emitter matrix need 0). The converter now writes Ultimate's; it kept the template's before.
- **Blend:** the emitter's (0x324); a template whose pixel program is ours serves any blend.
- **Shader parameters** a template's vertex program doesn't read don't count against it once its
  pixel program is ours.
- **Key-animated templates** are usable: their per-particle hooks (0x32C - 0x33C) set to 2 (by key
  animation, which reads the dropped table: fix 25's crash) are written as 1, as on every other
  emitter. Pikachu's type-4 mesh is the only flipbook template of its kind.
- Ranking: a flipbook played before the UV animation, the main texture's UV animation before a
  second texture (missing on a mesh, it bakes slot 0's UVs and the second texture is lost too); the
  two textures trade slots only when both fit so.

Hero, fix 32 -> fix 33: follow mismatches 63 -> 0; UV animation a template lacked 97 -> 1; meshes
with UVs baked 62 -> 0; flipbooks frozen on one cell 147 -> 0; second textures drawn live 81 ->
122; samplers folded in as their mean 45 -> 22; dissolves 10 -> 14 of 14; spins lost 33 -> 6. Worse:
directional parts turned by their world motion (no `v_inVec`) 11 -> 17. Every mesh now has a vanilla
vertex program that draws what it needs, so no program of our own was written; what's left
(directional parts without `v_inVec`, 6 spins) is quads and directional types (step 3).

## Fix 34 (`build/hero_fix34.zip`): Frizz / Zap's see-through lens

Fix 33 showed a see-through, bending "lens" at Hero's hand while Frizz and Zap charged, lingering
after the shot. Their charge flare (`flare1`) had a refraction part's template (Bayonetta's
`ciecle1_rif`, Shulk's `rifraction2`): once a template's pixel program is ours its blend no longer
mattered (fix 33), and those two, drawn with another blend, became candidates. Their shader mode (byte 0x831,
the shader key's first word: `docs/ptcl-format.md` 0x830) is 5: the game draws them in the
distortion pass, whose output is a screen offset, so the flare's colour bent the picture instead of
showing. Fix 33 had 10 such parts: the charge flares of Frizz, Frizzle, Zap and Woosh, Zap's
release flare, Kafrizz's ball (`sphere1`, mode 6), Bounce's barrier, Snooze's flare and the
no-MP flare; fix 32 had 30 (the sword light, explosions, impacts), short or small enough to miss. Shaders of modes 5, 6 (distortion) and 7 (Fox / Falco's Illusion) are never
templates now (`PASS_MODES`); every Hero part uses a mode 0, 4 or 8 shader. Nothing else changes
from fix 33.

Ruled out on the way (round 1-6 tests): Robin's own refraction sets, the second textures, the
dissolve, the chant, the bank's size, follow types, and `light1`.

## Fix 35 (`build/hero_fix35.zip`): effect lights

Ultimate's "custom action 1" data (CADP), left out until now, is an effect light: the glow of a
spell lights up the fighters near it. Smash 4 has the same light, eft's user callback 1 and its user
data (`docs/ptcl-format.md` 0x00C), with the same flags and a radius that is likewise a multiple of
the particle's scale: the common effects both games share (FliesUp, SpecialSpeedUp, AssistOut)
match. 54 of Hero's parts now light their surroundings as in Ultimate (the Frizz / Zap / Woosh charge
flares, radius 20 x 0.5; Kaboom 800 x 0.1; Kamikazee, the explosions, the sword spells' glows...),
and 6 parts no longer carry a light their template had (Ultimate gives them none). Not converted:
CADP's last value (0.2 - 1.0; maybe the light's strength: Smash 4's light has no such slot) and the
flag bits 0x20 - 0x80 Smash 4 doesn't use.

## Fix 36 (`build/hero_fix36.zip`): step 3, spins and directional parts

- **Spins:** a mesh's spin ranked after everything else (from when its UV animation had to come
  first, which the UV term now covers): Kafrizz's burst rings (`ring1`, `ring2`) and Kaboom's
  warning `wind1` stood still for a template that animates colour 1. A spin now ranks before the colour tracks (a constant colour
  track is drawn as its mean; a lost spin is the whole motion); they turn again, colour 1 at its
  mean. Still unturned: `impact2` x 2 (no spinning stripe-mesh template plays a flipbook) and one
  quad, `splash1`.
- **Directional parts:** every vanilla vertex program that reads `v_inVec` moves its particles on
  the GPU (141 of 141: air resistance and gravity worked out from the velocity); the CPU's
  directional programs turn a particle by its world motion (`v_inWldPosDf`). That is its velocity
  unless the emitter follows (the bone's motion adds in), so the 5 unfollowing parts were never
  off. The 12 following ones (Zap's / Kazap's bolts, lines, flashes) keep their templates: a GPU
  one would cost them their second texture's motion or their colour animation, seen all the
  time, for a tilt seen only while Hero's hand moves.
- **Second textures not drawn live (20):** no vanilla two-texture program draws what these need:
  a flipbook (8: no two-texture mesh program plays one), the main texture's UV animation (9), or
  that quad type at all (3).

What's left (following directional parts, the 20 second textures, 3 spins) needs vertex programs
of our own: template choice has gone as far as the vanilla programs go.

## Fix 37 (`build/hero_fix37.zip`): vertex programs grafted

The first vertex program code of our own (`tools/eft_vertex.py` graft_uv1, `docs/ptcl-format.md`
"Grafts"): a one-texture template's program gets slot 1's UV animation (eft's own transform, fitted
against vanilla code run through an interpreter, `tools/eft_vertex_test.py`), its pixel header a
`textureSampler1`, its key a texture count of 1, and so draws a second texture. Every vanilla
one-texture template we can stand in for (739 programs, all checked: clauses unchanged, jumps
moved, the export re-pointed, relocation tables whole) can now be a two-texture one, a vanilla
two-texture template still taken over a grafted one drawing as much. The GPU templates that turn
particles by their velocity were all one-texture: grafted, they serve the directional parts too.

Hero, fix 36 -> fix 37: second textures not drawn live 20 -> 0 (drawn live 122 -> 142); UV
animation a template lacked 16 -> 3; samplers folded in as their mean 22 -> 11; directional parts
turned by world motion instead of velocity 12 -> 0. 84 parts use a grafted program. Left: 11 third
samplers (their mean: a slot-2 graft), 2 spins (`impact2`), `Light`'s quad UV animation.

## Fix 38 (`build/hero_fix38.zip`): no lit smoke templates; spell lights within 1

- **Dark flames:** Kafrizz's trail stayed black-red through tests A - F (its second texture off,
  its colour averaged) and orange only on fix 36's template: the grafted template was Mario's
  fireball smoke, whose vertex program lights its particles (colour x max(normal . light, 0) x the
  light colour + ambient, from the game's `userUniformBlockParam`, CB4). 245 vanilla emitters (all
  shader mode 4) have such programs; fixes 33 - 37 used them for 71 - 102 of Hero's parts (Frizz's
  and Frizzle's flames, the fire hits, the sword spells, the lightning flashes). They are never
  templates now (`LIT_BLOCK`), at no cost: every count of fix 37 holds.
- **Lights:** a light left to the particle's colour took its colour scale (2 on most of Ultimate's
  flares; vanilla lights stay within 1, 99% of 599): Kaboom's stacked lights were blinding. Each light
  now has its own colour, the particle's mean within 1, x CADP's last value (the light's strength).
- Kafrizz's core sphere keeps its grafted (GPU) template: test A's fireball, the best of A - D.

## Fix 39 (`build/hero_fix39.zip`): light reach capped

Kaboom stayed far too bright in fix 38. Vanilla lights with flag 0x10 (radius x the particle's
scale) reach at most 108 (median 20, 330 non-Final lights); Kaboom's `flareBase` reached 60 x 4.3 =
260 for 55 frames. Those lights are capped at 70 (Mii Gunner's Stealth Bomb): Kaboom 260 -> 70,
Magic Burst 220, Kamikazee 113, Bang 87, Kafrizz's burst 82 -> 70.

## Fix 40 (`build/hero_fix40.zip`): third textures drawn live

The slot-2 graft (`docs/ptcl-format.md` "Grafts"): a one-texture template's vertex program gets slots
1 and 2's UV animation, slot 2's in a parameter of its own (a new export, the vertex header's
counts and semantics, a pixel input for it), and `textureSampler1 / 2`; our pixel programs take a
third texture in eft2's order ((t0 . t1) . t2). Checked like slot 1's on all 739 graftable vanilla
programs (clauses, jumps, both exports, the header registers) and its clause against eft's formula.
eft2's texture blend 2 is subtract (Ultimate's own `light1` program: alpha = t0 x t1 - t2); the
converter folded it as multiply before.

Hero, fix 39 -> fix 40: samplers folded in as their mean 11 -> 3 (13 parts draw three textures:
the sword light, Kafrizz's / Frizzle's rings and flare lines, the chant's `light1` / `light2`,
Zap's discharge line, Magic Burst's impact, Bounce's parts). Left: Kaboom's / Kafrizz's wind rings
(`wind1`, `wind2`: their main texture is sampler 1, so eft2's order puts the folded one first).


## Fix 41 (`build/hero_fix41.zip`): spins grafted

The rotation graft (`docs/ptcl-format.md` "Grafts"): a mesh template without `v_inRot` gets the
attribute (a header entry at a new location, an input GPR) and a clause turning its position in
place, pos' = S⁻¹ R S (pos + rotBasis) - rotBasis, so its own S (pos' + rotBasis) is eft's
R S (pos + rotBasis) (R = Rx·Rz·Ry, fitted on Little Mac's Final program). A program takes it when
its clauses before the position export, run through the interpreter (`tools/latte_interp.py`),
work the position out so; 49 of 126 vanilla mesh programs without `v_inRot` do, each grafted one
checked end to end. The converter grafts the template it picked when a mesh's spin or random turn
would otherwise be lost.

Hero, fix 40 -> fix 41: Zap's / Zapple's `impact2` stripes (random 0 - 360 degrees about Z in
Ultimate, all one way on Pikachu's template before) turn. No spin is lost now.

## Fix 42 (`build/hero_fix42.zip`): the orbs

The flat discs on Frizz, Zap, Kazap, Zoom, Kacrackle / Flame Slash, Snooze and the rest were
Hero's glow parts on Ultimate's 16-sided flare disc (73 parts): in Ultimate a soft glow, its vertex
alpha fading the rim to nothing. The primitive data now goes in vanilla's order (position, normal,
UV, colour). That was not the cause (fix 43): eft reads each attribute at its own offset, and in
game the discs stayed.

## Fix 43 (`build/hero_fix43.zip`): the orbs, premultiplied

The orbs were the blend. Their templates are shader mode 4 with the premultiplied key bit
(`docs/ptcl-format.md` "Pixel programs"): the game draws those ONE / INV_SRC_ALPHA, and their own
programs multiply rgb by alpha. Ours didn't, so a disc's colour went on at full strength over the
whole mesh while only the picture behind faded with alpha: a flat disc of colour out to the mesh's
rim. Read off the tests' screenshots: the checkerboard disc's rings faded with the vertex alpha as
they should (alpha 0.53 / 0.47 / 0.24 / 0.06 out from the middle, vertex alpha 1 / 0.79 / 0.42 /
0.08), yet the red disc's red channel was saturated where its alpha was 0.005 and the green under
it untouched. Our programs on such templates now premultiply (rgb x hdr x alpha, not vanilla's
extra x 2, so these parts are as bright as the rest).

Hero, fix 42 -> fix 43: the 83 parts on premultiplied templates (40 effects): the glow discs
(`fire1_hold` / `fire2_hold` / `lightning1_hold` / `tornado1_hold` `flare1`, `lightning1_discharge`
`flare2`, the sword effects' `lightning_flare2` / `flareline1`, `sleep` `flare3_loop`, `flying`,
`flash1_pillar`, `fire3_bullet` `flare3`, `various_magic_empty`), and the rings, impacts, arcs,
auras and barriers on the same kind of template (`lightning1/2_spark`, `lightning3_rolllightning`,
`reflect*`, `deathball*`, `smash_ground`, `shield_bash` / `_impact`, `fullburst_*` and others).
Nothing else changed.

## Fix 44 (`build/hero_fix44.zip`): Bounce's barrier

Bounce's barrier (`brave_reflect`) never showed: Ultimate plays it from its status code, not a script,
so only `brave_reflect_start` (the cast's script) ever played. `brave_reflect` (MSC) now starts it with
the reflector, following his hip (bone 3, where the script puts the start effect; scale 1, the effect's
own -0.5 offset), Terminate 0 so it outlasts his status changes, and kills it (`EffectModule(0x2723)`,
particles too: its loop parts never end) when the reflector goes (720 frames, a recast, death). Not
yet: `brave_reflect_flash` on a reflection (Ultimate's, also status code).

## Fix 45 (`build/hero_fix45.zip`): parts in front, Oomph's and Acceleratle's glows

- eft2's camera offset (the static `offset` beside the fluctuation's; `offset_type` 0) is eft's 0x4D0
  (`docs/ptcl-format.md`): every emitter now gets Ultimate's (the converter had left the template's).
  Bounce's barrier is 10, so it's drawn over Hero as in Ultimate (fix 44's cut through him); the glow
  discs -2, Zap's flash 2, and so on.
- Ultimate's game code (`FighterSpecializer_Brave::special_lw_active_command`, ExeFS `main`
  0x0085A9D0, its effects found by their Hash40 constants) starts three glows with `req_follow` on
  `virtualcenter` at his `effect_scale` (0.95), Y 180 facing left, keeping their handles for the buff's length: Bounce's `brave_reflect`, and the common
  `sys_special_attack_up` (Oomph) / `sys_special_speed_up` (Acceleratle), `ef_common.eff`'s
  `p_cmnspecialattackup` / `p_cmnspecialspeedup`. Those two are in the bank now
  (`vfxb_to_ptcl.py --extra-eff ef_common.eff sys_special_attack_up=p_cmnspecialattackup
  sys_special_speed_up=p_cmnspecialspeedup`: another file's effects, added after the variants so
  every earlier id stays; 0x345007A / B), and the MSC (`brave_glow`) plays all three the same way,
  ending them gently when the buff ends (their particles finish, the barrier's own 3-frame fade) and
  at once on a KO.
- Not found: what fades the barrier near its end in Ultimate (not in `main`; probably Hero's status
  code, `lua2cpp_brave.nro` in romfs).

## Fix 46 (`build/hero_fix46.zip`): emitter animations

Ultimate animates many emitters over their life (the `EA**` sub-sections: rate, life, scale,
rotation, translation, colours, alpha, speed, particle and shape scale); the converter had dropped
them all. eft has the same thing (the `KEYA` key-animation table, decoded in `docs/ptcl-format.md`),
so `vfxb_to_ptcl.py` now converts them: 92 parts across 34 effects. For example, Swoosh's / Kaswoosh's
tornadoes spin and fade (`EAER`, `EAA0`), the sword light slides along the blade (`EAET`), Zap's
discharge and the pillars move and ramp their rate, Kaclang's steel ramps up, Psyche Up's aura ramps
its rate and life, Bounce's barrier fades its inner loop in (frames 25 - 35) and its reflection
flash shifts colour. The colour,
alpha and shape-scale defaults the animations multiply are now 1 on every converted emitter: a
template's own had been left (Kaboom's `flareBase` and Bounce's `pointlight1` had a shape scale of
10). Turned variants (`tools/effect_variants.py`) turn the rotation and translation keys too. Not
converted: `EAA1` (alpha 1) and `EADV` (no eft equivalent). Only the `.ptcl` changed.

## Fix 47 (`build/hero_fix47.zip`): particle fields

Ultimate moves many particles with "fields": spin about an axis, curl noise (a swirling drift),
convergence toward a point, magnet, random kicks. The converter had dropped them. Smash 4's eft has the
same fields (complex emitters' field blocks, decoded in `docs/ptcl-format.md`), with per-particle key
animations for their strengths, and eft2 kept eft's units, so they now convert (`vfxb_to_ptcl.py`
`particle_fields`): 47 parts. Spin: Woosh / Swoosh / Kaswoosh's tornado particles and wind (their spin
slowing over the particle's life, as in Ultimate: e.g. 24.65 down to 8.6 degrees a frame), Zoom, the
Frizz / Frizzle / Kafrizz hits, Kaboom's omen debris, Magic Burst; curl noise: the Frizz family's
flames, sparks and smoke, Bang / Kaboom, Kamikazee's bomb, Flame Slash, the Thwack hit; convergence:
Kaboom's omen lines, Kafrizz's appearance; Oomph / Acceleratle's glows: curl noise and magnet. eft runs
fields on the CPU's particles only, so these parts now take CPU templates (three directional ones,
Kaswoosh's / Swoosh's wind and Kafrizz's appearance line, now face their world motion, spin included, rather
than their velocity). Not yet: FRND (Ultimate's sine-noise random: Bounce's start, Snooze) and FCOL
(collision; none of Hero's). Only the `.ptcl` changed.

## Fix 48 (`build/hero_fix48.zip`): fluctuation

Ultimate pulses many glows' alpha / size with a wave (eft2's fluctuation: sine, saw or square, an
amplitude and a cycle in frames); eft has the same thing (complex emitters' fluctuation block, decoded
in `docs/ptcl-format.md`), the same wave types and formula, so it now converts (`vfxb_to_ptcl.py`
`fluctuation`): 104 parts, mostly flares and point lights (Frizz family, Kaboom, Zap, Kaclang, the
spell flashes). eft draws it on the CPU's particles, or on the GPU's when their vertex program reads
`flucX` / `flucY`; templates are ranked for that after the colour tracks, and every one of the 104 found
one (18 glows moved to premultiplied templates, which draw the same since fix 43). Only the `.ptcl`
changed.

## Fix 49 (`build/hero_fix49.zip`): child emitters

eft's child emitters are decoded (`docs/ptcl-format.md`: the 0x308-byte child block, its spawn timing
and inherit flags, its fields matched to the emitter's through the uniform fills) and Ultimate's now
convert (`vfxb_to_ptcl.py` `child_block`): the child converted as an emitter of its own (one texture,
the CPU's particles), its drawing copied into a vanilla child block of the same blend and type, its
emission from Ultimate's (count = rate, step = interval, start % of the parent's life; under one a spawn,
one every so many frames). Hero's: Kacrackle Slash's ice fragments trail flashes (flash2 / flash3, one
every 3 / 2 frames, inheriting 0.8 of the fragment's velocity), and Oomph / Acceleratle's glow particles
spawn their sparkles (2 every 5 frames). Parents with children take CPU templates too (children spawn
at their particles' CPU positions). Not yet: a second child (eft has one), mesh children, and parents
Ultimate doesn't draw (spawners only; still skipped). Only the `.ptcl` changed.

## Fix 50 (`build/hero_fix50.zip`): the dissolve edge, light reach

- Dissolves (Ultimate's custom shader 8: the Woosh family's whirlwinds, Zoom, the Oomph / Acceleratle /
  spell-hold start rings) carry their threshold over life in a colour track; `color_fit`'s keys,
  sampled on a 10% grid, missed it by up to 0.08, more than the 0.05-wide edge, so the dissolve edge ran
  ahead of / behind Ultimate's. `threshold_fit` fits that track least-squares on a 2% grid (0.045 at
  worst). The stale "not converted: CSDP" note on drawn dissolves is gone (their CSDP is the edge
  width). What still says CSDP is Ultimate's custom shader 4: flag 0x20 a noise-texture UV warp on
  Bang / Kaboom's smoke and fire and Oomph / Acceleratle's rings, flag 2 the ice fragments' shading.
- Lights (the CADP light shining on fighters): 60 lights both games' effects share give the same colour
  in both (Ultimate's factor aside, applied as before) and the same reach up to about 30, Smash 4's
  pulling the bigger ones in (Ultimate 40 -> 30, 50 -> 29, 75 -> 50, none past 50). `light_reach` does
  the same (it was a cap at 70): Frizz / Frizzle's flares 35 -> 23, Kaboom's 48 -> 35, Magic Burst's
  45 -> 32, Whack's aura 140 -> 116 ... Kacrackle Slash's light reaches about 28 (its 70 x a small
  particle scale), so it's unchanged. Only the `.ptcl` changed.

## Fix 51 (`build/hero_fix51.zip`): the fire / smoke warp, Swoosh's funnels upright

- Ultimate's distortion (combiner `shader_type` 2, 97 of his emitters: Frizz / Frizzle / Kafrizz's
  flames, Bang / Kaboom's smoke, Kafrizz's rings, the auras with `ef_cmn_indirect00`): its programs
  move the main texture's UVs by a map (sampler 0) each frame, which makes flames lick and smoke
  churn. The converter drew the main texture alone, unmoving. Now the map is texture 1 (its own
  scroll kept) and `eft_pixel` writes a program that samples it first and reads texture 0 at the
  moved UVs (`distortion`, docs/ptcl-format.md); a third sampler (the flames' `grade05` fade) is
  texture 2, unmoved as in Ultimate. The strength is the coefficient × the param animation's mean
  (Kaboom's smoke 0.016 in U, the flames 0.05). Sampler 0 of these emitters is never taken as the
  picture any more (Kafrizz's start sphere drew its map, `ef_brave_mask02` like its picture). `tools/eft_pixel_test.py`
  checks the 48 new program variants. Fix 50's README guessed custom shader 4 flag 0x20 was this
  warp: it is the same `shader_type` 2 warp; its CSDP stays unconverted.
- Swoosh / Kaswoosh's big funnels (`tornado2`, `tornado3_front` / `_back`): their spread is along Y
  only (diffusion 0 0.1 0), so like the other Y-moving directional meshes they stay upright (type 4).
  As type 3 eft aimed them along the moving projectile's travel: a flat blue disc instead of a funnel.
- Only the `.ptcl` changed.

## Fix 52 (`build/hero_fix52.zip`): Ultimate's colours as it displays them

- Ultimate draws effects in linear light and encodes the frame to sRGB at the end: its colour textures
  are sRGB formats (BC1 / BC3 / BC7 SRGB), its shape textures BC4 / BC5 UNORM, its colour keys linear
  values. Smash 4 draws effect colours as they are (6590 + 1650 of its 8121 vanilla effect textures
  are BC4 / BC5, 355 sRGB). The converter wrote Ultimate's linear values unchanged, so mid colours drew
  darker and more saturated than in Ultimate: Kaswoosh's funnel layer `tornado1_f2` lerps from pale
  cyan to colour 1 (0.09, 0.33, 0.50) x 1.2, drawn (27, 102, 153) saturated blue; the Ultimate video
  has no funnel pixel bluer than (122, 161, 178). Its back layers were near-black navy (31, 46, 61).
- Now an alpha-blended part's colour keys, colour scale (and constant colours in own programs) and
  its UNORM textures' colour channels are encoded (`display()`: x ^ (1 / 2.2), a power law, so a
  product encodes factor by factor); sRGB textures stay as stored, alpha (coverage) and dissolve
  thresholds are unchanged. At full opacity this is exactly what Ultimate shows. `tornado1_f2`'s dark
  end is (91, 168, 202), its back layers (98, 117, 133) - (130, 152, 168).
- Additive parts (133 of his 687) keep the raw values: Ultimate adds in linear light, which over a
  mid-bright stage adds about the raw value; encoded, every glow would add far more. Subtractive ones
  (6) too. 458 parts in the bank changed; lights are unchanged.
- This is global for alpha-blended parts (Swoosh / Kaswoosh / Zoom, smoke, Kaboom's cloud, the spell
  rings ...): they get lighter and less saturated, as in Ultimate. `--no-linear` builds the old way.
- Only the `.ptcl` changed.

## Fix 53 (`build/hero_fix53.zip`): directional speed in the right field

- User's video (fix 52): colours now close to Ultimate's, but Kaswoosh is still a wide flat swirl at
  ground level where Ultimate shows a tall funnel. The funnel is built from `tornado1*` rings: a
  squat mesh (19 x 12 x 20, scale 2.5 x 1.56 x 2.5), one emitted every frame for 65 - 90 frames,
  each rising at 1.1 / 1.5 a frame (air resistance 0.97) for its 16 / 20 frames and growing as it
  rises (X x0.11 -> 0.39): small rings at the bottom, wide ones at the top, about 14 - 23 units tall.
  In the mod they never rose, so they all drew at one height: one flat swirl.
- Cause: `ptcl.py` had eft's directional velocity and its random fraction swapped (0x460 / 0x464).
  In all 8115 vanilla emitters 0x460 lies in [0, 1] and 0x464 reaches 218, and the key animation's
  directional-velocity target writes 0x464. The converter wrote Ultimate's speed into the random
  fraction and the random (mostly 0) into the speed: 222 of his 687 parts lost their directional
  motion (the Woosh family, Gigaslash, the Zap / Kazap sparks, the Oomph / Acceleratle / psych-up
  auras, the sword enchantments ...). The names are fixed in `ptcl.py` (docs/ptcl-format.md), so
  every tool writing them by name is right now (`xv2_to_ptcl.py`'s Kamehameha too, on its next build).
- Only the `.ptcl` changed.

## Fix 54 (`build/hero_fix54.zip`): face culling, fresnel fades on turning meshes

- User's video (fix 53): Kaswoosh rises into a tall layered tornado now, but nearly solid sky blue
  where Ultimate's is see-through white streaks.
- Faces: eft's emitter word 0x320 is the faces drawn (0 both, 1 front, 2 back: vanilla meshes named
  `*_front` mostly 1, `*_back` 2 or 0), Ultimate's `display_side` with the same values. The converter
  left the template's: Kaswoosh's `*_back` layers (dark, meant for the inside of the funnel) drew front
  faces over the pale front layers, and `f2` both sides. Meshes now take Ultimate's (383 of his: 314
  both, 44 front, 25 back); camera-facing quads keep the template's.
- Fresnel: the front rings fade by view angle (`tornado1_front` 1.1 -> 0.6: gone where they face the
  camera; `tornado1_f2` 0.5 -> 1.1, the cyan layer: only where they do). Only camera-facing meshes
  could be baked (`fresnel_bake`); the rings spin 30 degrees a frame about Y, so a per-vertex bake
  would sweep round with them, and their UVs don't run round the funnel (no spin-as-scroll). Their
  alpha now goes x the fade's mean over what of the mesh shows (`fresnel_mean`: each face by its
  screen area, only the faces drawn, over the mesh's turns): the front rings x 0.87, the `f2` cyan
  layers x 0.19 - 0.22. 48 parts in all (most x 0.9+; Psych Up's `impact_M_front` x 0.17, the ice
  sword fragments x 0.60).
- Only the `.ptcl` changed.

## Fix 55 (`build/hero_fix55.zip`): Kaswoosh's ring size, the whirlwinds' wander

- User's video (fix 54): colour and see-through now close, but Kaswoosh a wide squat swirl about 1.5 -
  2x Ultimate's size; Ultimate's are two tall funnels, narrow at the ground, that wander about.
- Size: Kaswoosh's rings have an emitter particle-scale animation (`EASL`: 2.5 x 1.56 until frame 42,
  then to 6 - 7 x 1.7), whose keys are the particle scale itself (the first is the emitter's own scale).
  eft's targets 17 - 18 multiply the particle's scale, and the rings' uneven 3D scale is built into
  the mesh (`s3`), so the rings drew 2.5x too wide and 1.56x too tall. `EASL` keys now go over the
  base scale (1 to 2.4 - 2.8 x 1.09). Swoosh's rings (no `EASL`) were right.
- Wander: Ultimate's brave_tornado article has a model (bones Trans / Rot / Tornado1 / Tornado2; we
  have none, effects on bone 0) whose motions move the bones the effects follow (`EFFECT_FOLLOW` on
  tornado1 / tornado2), unscaled: Woosh's Tornado1 round a 3 x 4 ellipse, Swoosh's 4 x 10, and
  Kaswoosh's Tornado1 / Tornado2 round one each, centred 7.4 either side along Z (+-9.7 along Z, +-3.8
  along X); every 16 frames, looping. `vfxb_to_ptcl.py --bone-path EFFECT=SKEL,ANIM,BONE` bakes such a
  bone's path into the effect's emitters as looped translation key animations (targets 8 - 10) on their
  own: the rings (follow type 2) ride along, the dissolving tornado meshes (type 1) stay where they
  were emitted, as in Ultimate. So Kaswoosh's two effects now sit on bone 0 (`brave_build.py`; the
  second turned 180 about Y, as Ultimate's: the other ellipse), not moved 7 apart; its hitboxes stay 7
  either side (the ellipses' centres), Tornado1's (IDs 0 / 2 / 4) on +Z with its effect.
- Build: the README's v3 converter command with, for i in 1 2 3,
  `--bone-path brave_tornado$i=HERO/model/tornado/c00/model.nusktb,HERO/motion/tornado/c00/d02specialhi$i.nuanmb,tornado1`.
- Changed: the `.ptcl` and the tornado article's scripts (`script/animcmd/weapon/tornado`).

## Fix 56 (`build/hero_fix56.zip`): the whirlwinds' wind left behind, mesh normals

- User's fix 55 video: Kaswoosh's two funnels weave like Ultimate's now. The user's Ultimate video
  (all three spells): every Woosh leaves its wind behind, where ours vanished at once; Woosh's flat
  whirl and Swoosh's funnel are clearly pale cyan there, faint white streaks here.
- Wind left behind: the article's effects had Terminate 1, so they ended with it (Woosh 24 frames,
  Swoosh 33, Kaswoosh 52), cutting short what starts late: Swoosh's / Kaswoosh's dissolving tornado3
  meshes (from frames 26 / 50, 30 / 36 frames long), Woosh's smoke (44 - 46 frames). `brave_build.py`
  now gives the tornado article's `External_Graphic`s Terminate 0 (as the bursts' effects): they play
  out. Every emitter of brave_tornado1 - 3 is one-time and finite (all done by frame 110).
- Normals: Ultimate's effect meshes keep their normals (`_n0`) as format 0x20E, signed 10 / 10 / 10 /
  2 bits in a word (93 of ef_brave's primitives, all of them), which `bfres_switch.py` skipped as
  unknown, so every converted mesh had +Z normals. Now decoded (unit length, 0.93 with the faces).
  `fresnel_mean` takes N from them (the shader's), the faces still giving screen area and culling:
  Woosh's cyan `tornado1_f2` x 0.18 -> 0.28, Swoosh's x 0.31, the white fronts x 0.69 - 0.78.
- Changed: the `.ptcl` and the tornado article's scripts.

## Fix 57 (`build/hero_fix57.zip`): the user's bug list

Install over fix 56: `fighter/brave/script` (MSC and ACMD) and `code/cross_f.rpx`. The effect bank is fix
56's.

- **Whack / Thwack crash** (Cemu log: `GX2RSetAttributeBuffer(): Offset exceeds buffer size` five times
  a frame, then the crash, when the instant KO landed): the KO hitbox used effect 0x10 (Smash Run's
  Orne "death"), whose effect isn't loaded in a normal match. The deathball's roll now KOs through a new
  position variable, `KO` (q `0x1F`, `0x0F00017F + 0x20 × slot`: work flag `0x20000043`, "Causes KO"),
  and the KO hitbox and its script are gone (`deathball.c`, `position_vars_cave.py`).
- **Frizz** fires on the second press of special while charging (Ultimate), not on release.
- **MP-capped charges:** Frizz / Zap / Woosh stop charging at the strongest level he can afford and cast
  it (auto-release there), instead of looping the charge and then casting the weaker one.
- **Menu input:** cancelling with shield or picking a spell clears the input buffer (no shield or
  Frizzle right after, e.g. after Hocus Pocus); the menu waits for the stick to come back to neutral, so
  a held down from down special doesn't skip to the second spell. Holding the stick away when a spell
  is cast turns him around.
- **Kamikazee** can't be cancelled by moving before it explodes.
- **Woosh family:** after the launch he drifts left / right (FALL) and can grab the ledge from the
  move's IASA frame, not only after the animation.
- **Heal / Psyche Up effects:** Heal plays the common heal effect; Psyche Up's aura is Ultimate's
  (its `_FLIP` effect macros are now translated) and he glows while it's held.
- **Critical hits:** 1 in 8 smash attacks (rolled when it starts) uses Ultimate's crit hitboxes: his
  smash scripts keep both sets behind a compare of int `0x1000009A` (`ultimate_acmd.py --dyn-cond`).
- **Oomph and Psyche Up** are now separate (`tools/hero_buff_cave.py`): Oomph's physical hitboxes
  ×1.6 damage and ×1.1 knockback, throws ×1.6, and he takes ×1.2 damage while it lasts; Psyche Up's
  next physical hit ×1.2 knockback and ×1.65 shield damage (both: knockback ×1.32). Specials aren't
  changed. Not Kirby's Strike any more.
- **Kaswoosh's last hit:** the launch hitboxes are in their own article motion (`SpecialHi3Launch`),
  played when the whirlwind ends, so they're not cut by the article's removal.
- **Magic Burst:** the burst's size and damage scale with the MP spent (four tiers, `Crash1Mp20`-`80`:
  damage × MP / 100, size × 0.4 + 0.6 × MP / 100), and each hit gives 2 more hitstun frames (Ultimate's
  `set_add_reaction_frame(2)`: a negative Extra hitbox HitstunMul now adds frames), so it multihits.
- **Menu fading:** the menu's plates stay opaque when fighters come close; only the gauge fades with
  the damage panel (as the nameplates).
- **Kaclang:** sets the Metal Box item's work flag (`0x20000012`) while he's steel. The game's own
  code then gives him the Metal Box's physics (gravity / fall speed ×1.7, weight ×4.5, ...), knockback
  resistance and metal footsteps (docs/native-notes.md "The Metal Box flag"). The metal look didn't
  follow from the flag in the code read so far: test whether he turns metal.
- Sm4shCommand: `SpecialHi3Launch`, `Crash1Mp20`-`80` named; the KO variable; HitstunMul's
  tooltip.
- **Still open:** Bounce doesn't reflect (does Kirby's air side B reflect projectiles? the same
  native path; docs/native-notes.md); the up air's effect and the Woosh family's softness (item 17);
  Hocus Pocus's giant, small, timer, sleep and flower do nothing yet (only Starman and invisible).

## Fix 58 (`build/hero_fix58.zip`): the menu back, roll-off back, Frizz without MP, Bounce, Hocus Pocus

- **Command Selection didn't show (fix 57):** its window was set to alpha 255 so it wouldn't fade with
  the damage panel, but the panel's alpha is 0-100 (its opacity x 100, `0x02661744`); 255 hid it. Now
  100 (`trait_badge_cave.py`, one word: `0x04B853BC` `li r4, 100`).
- **Roll-off missing (fix 57):** the build used Robin's vanilla body `game.bin`; it takes the
  universal-mechanics one (EscapeF / EscapeB 2.2) again, as the README's build line says.
- **Frizz / Zap / Woosh with too little MP:** fix 57's "cast the strongest level he can pay for" took
  "none" as level 0 and fired at once. With nothing paid for he now charges on until special is pressed
  (Frizz) or released, then misfires as before.
- **Bounce:** the same calls as Kirby's air side B (which reflects: user), which turns its reflector on
  inside one status; Hero's went on once at the cast, then 720 frames over many statuses. It's now on
  again every frame while Bounce lasts (setting the shape writes the group's own slot, `0x02E566EC`, so
  nothing piles up).
- **Hocus Pocus sleep:** the game's own sleep (FuraSleepStart `0x5F` -> loop `0x60` -> FuraSleepEnd
  `0x62`), its length the mash counter (`ControlModule(0x6, 240, 1, 8, 1)`: 240 frames, 8 off per
  press, the sleep hit's own rates); in the air on landing.

## Fix 59 (`build/hero_fix59.zip`): Kaclang's metal look, Hocus Pocus's item states

- The items' own functions (docs/native-notes.md "Item states"; found by reading the item pickup
  dispatcher `0x02E30D00`) are called from MSC through a new variable, `0x0F000099` (`SELF_ITEM`,
  `tools/position_vars_cave.py` `ext_item`; docs/position-variables.md "Item states").
- **Kaclang:** the Metal Box's own metal (`0x02E15DE4`): the metal look (ModelModule `+0x6D`), which
  fix 57's flag alone didn't give, with its physics and knockback resistance; on when he turns to
  steel, off at the end (or when the move is cut short).
- **Hocus Pocus:** giant (Super Mushroom, its grow status `0xDD`), small (Poison Mushroom, `0xDE`),
  Super Star (invincible, flashing; was 600 frames of plain invincibility), Lip's Stick flower on his
  head, the Timer's slow on every other fighter (half speed, 450 frames: Ultimate's `various_frame`),
  each with the item's own duration. With fix 58's sleep, every outcome is now in.
- Not traced in game: the functions and their arguments are read from the code (the item calls), and
  the cave's calls are tested in unicorn against stubs.

## Fix 60 (`build/hero_fix60.zip`): Woosh without SpecialFall, once per airtime

- User: no SpecialFall after Woosh / Swoosh / Kaswoosh. At the motion's end he goes to a plain Fall
  (0xE: his jumps, attacks, air dodge and other specials). Landing during the move still has its landing
  lag (LandingFallSpecial 0x19).
- Instead, up special is once per airtime, shared by the three: taking off uses it (`brave_hi_used`,
  set in `brave_hi_launch`, the empty no-MP hop too), and it comes back on landing, on a ledge, when
  he's hit (Damage 0x45 - DamageFall 0x4C) or on a new stock (`brave_hi_refresh` every frame,
  `brave_rebirth`). The block is the game's own hook for it: Robin's special input checks run
  `func_72(global26)` before up special, and global26 (0 for Robin) is now `brave_hi_can`.
- Changed: `brave.mscsb` only.

## Fix 61 (`build/hero_fix61.zip`): critical hits shown, the specials' MP rules, a roll-off test

- **Critical hits:** fix 57 already gave the 1-in-8 smash attacks Ultimate's crit hitboxes, but with
  nothing to show it they read as strong hits. Now when the crit connects (self's HIT variable
  `0x0F0000A0`), as Ultimate's param_critical: the whole game slowed to 1/4 (`SlowModule(0, 4, 40)`,
  ACMD Time_Manipulation_Whole's call) and the camera in on him for 40 frames (ITEM variable codes 8 /
  9: ACMD Camera_Closeup's / Normal_Camera's calls through `tools/position_vars_cave.py`). Hatchet
  Man (always critical in Ultimate) gets it too. No crit sound (his bank is Robin's).
- **MP rules (user):** only Zap casts the strongest level he can pay for by itself, and with none paid
  for it misfires at once. Frizz never casts by itself: he charges on, and the second press casts the
  strongest level held that he pays for (no MP: the misfire). Woosh: no MP at all, the empty jump at
  once; otherwise the charge as usual (Ultimate's full hold, 28, goes off by itself).
- **Roll-off test (user, Hero only):** the speed carried off a ledge keeps the air speed cap off
  (flag `0x20000044`) for as long as the stick holds the roll's way on screen (raw stick X `0x0F000260`
  x the roll's way past 0.3), through Fall and whatever he does next in the air; letting go, turning
  the stick, landing, a ledge or a hit puts it back (`rolloff_hold_update`). Before, Fall's end did.
- Changed: `brave.mscsb`, `cross_f.rpx` (ITEM codes 8 / 9).

## Fix 62 (`build/hero_fix62.zip`): crit damage, Woosh without MP, roll-off direction

- **Crit damage (user: the camera came, the damage didn't):** Robin's native per-frame code
  (`0x02F635F0`) counts his ints `0x10000098`-`0x1000009C` (his tomes' recharge) down by 1 while
  positive. The crit flag at `0x1000009A` was written 1, so it read 0 by the hit and the smash
  scripts took the normal hitboxes (the camera goes by the MSC's own copy). Now the MSC writes 1000 and
  the scripts compare `!= 0` (`ultimate_acmd.py --dyn-cond`). Also hits the MP gauge's int `0x9C`
  (a tick off: harmless so far).
- **Woosh (user):** the charge level is no longer lowered to one he pays for (that auto-cast the cheaper
  one, and with Kaswoosh never paid for the full-charge check never came true, so the charge looped).
  The level held when he lets go (or the full charge, 28 frames) is the one tried; one he can't pay for
  is the empty hop, which spends the airtime's use like any Woosh. No MP at all: the hop at once.
- **Roll-off test (user):** the way that counts is the way his speed goes (his X against the last
  frame's once he's off), not his facing (a roll turns him round); and an attack buffered off the edge
  (no Fall) lifts the air speed cap too (the roll end checks his situation, not only for Fall).
- **Roll-off test: C-stick aerials came out neutral (user):** on the ground the C-stick is a smash
  input, so the attack buffered in the roll had no air direction, and the aerial kind
  (`ControlModule(0x10)`, `func_311`) went by the main stick. The roll now keeps its last C-stick flick
  (on screen) and an aerial within 8 frames of the slide-off takes it as forward / back / up / down
  (`rolloff_cstick_update`, `rolloff_aerial`).
- Changed: `brave.mscsb`, `animcmd/body/game.bin`.

## Fix 63 (`build/hero_fix63.zip`): C-stick roll-off aerials, up air's line, Magic Burst, the menu loop

- **Roll-off test: C-stick aerials followed the control stick (user):** fix 62 read the C-stick
  through `ControlModuleF(7 / 8)`, which are the main stick's. `rolloff_cstick_update` now reads the
  raw C-stick position variables (`0x0F000261`, X on screen; `0x0F000113`, Y).
- **Up air (user):** Ultimate's `sys_attack_line` (`ef_common.eff`'s `P_CmnAttackLine`, the pale blue
  streak) is converted into his bank (`0x345007C`, `brave_effects.json`, which overrides the sys map's
  Smash 4 white line `0x100008D` for him); up air is the only move of his that plays it.
- **Magic Burst (user: dark purple, Ultimate's bright pink-white):** two converter fixes.
  - The converter's particle cap counted a one-time emitter as if it emitted every frame of its
    particles' life: the finish's 32 stripes (`impact1`, all in one frame) were cut to 5, the burst's
    lights from 3 to 2, its sparkles from 15 a frame to 1 (`xv2_to_ptcl.sanitize`; every bank built
    from now on, other fighters' too).
  - Its colours are HDR (violet × 3: `(1.29, 0.54, 2.46)`), which Ultimate's tone mapping draws near
    white; our own pixel programs clamped each channel to 1, keeping it violet. `--hdr-white-for`
    bakes the colour scale into the keys and spills half of each channel's excess over 1 into every
    channel (`white_spill`): for `brave_fullburst`, `_start`, `_finish`, `_end`.
- **Command Selection's loop (user: the menu animation, ground and air, didn't loop):** Smash 4 loops a
  motion when byte 0 of its `fighter_param_vl` group 1 entry is 0; the translator wrote 1 for every new
  motion slot. It now writes 0 where Ultimate's `motion_list` flags the motion looping (`0x2`):
  `SpecialLwSelect` / `SpecialAirLwSelect` (`0x278` / `0x284`), and Zap's / Woosh's holds (`0x259`,
  `0x25D`, `0x261`, `0x26D`), Kaclang's loop (`0x233` / `0x255`) and Zoom's flights (`0x23C` / `0x23D`),
  all driven by the MSC's own frame counts, so nothing waited on those motions ending.
- The cap fix lifts 36 of his emitters (3 are still over 200 particles alive).
- Build: the bank as fix 56's, with `sys_attack_line=p_cmnattackline` added to the `--extra-eff`
  list and `--hdr-white-for brave_fullburst,brave_fullburst_start,brave_fullburst_finish,brave_fullburst_end`.
- Changed: `brave.mscsb`, `animcmd/body/effect.bin`, `fighter_param_vl_brave.bin`, the `.ptcl` /
  `.efc`.

## Fix 64 (`build/hero_fix64.zip`): roll-off stick aerials, up air's line standing, Magic Burst's smoke, buffed throws

- **Roll-off test: control-stick aerials (user: the aerial went by the stick held before the roll-off,
  whatever it was when he pressed):** the attack pressed in the roll now keeps the main stick as it is
  then (raw X on screen `0x0F000260`, Y `0x0F000111`; neutral under 0.3), taken by the aerial out of the
  roll-off as the C-stick flick is (`rolloff_cstick_update`, `rolloff_aerial`).
- **Up air's line (user: still not right):** it drew, but lying level at his feet. Ultimate's attack
  line is a directional quad (eft2 type 3) turned 90, 0, 90 in its emitter; turned Z first (the order
  the converter takes for eft2's streak types, `eft_rotation`) its lines ran along X, which the
  script's X -90 leaves level. Turned X first (eft's own order) they run along Z, which X -90 stands up
  along the kick, as in Ultimate. `vfxb_to_ptcl.py` now does that for directional quads turned about two
  or more axes (here the attack lines; 3 of Sephiroth's emitters on its next bank).
- **Magic Burst's square smoke (user's clip: lilac squares tumbling after the burst):** the finish's
  `smoke1` reads `ef_brave_smoke01` (sampler 2) masked by `ef_brave_mask02` (sampler 1). The converter
  joined them with tex1's blend (add: the distortion map's), not tex2's (multiply), so the mask added
  alpha at the quad's edges. Sampler 2 now comes in by tex2's blend whichever is the main one
  (`exact_texture`, as `tex_blend`).
- **Oomph and Psyche Up on throws (user):** the throw's attack data (`0x78(r1)` at the hook: damage, a
  float, then ints angle `+4`, growth `+8`, set `+0xC`, base `+0x10`) gets both buffs' knockback (Oomph
  ×1.1, Psyche Up ×1.2, both ×1.32) besides Oomph's ×1.6 damage (`tools/hero_buff_cave.py`, tested in
  `tools/strike_test.py`). Psyche Up is no longer spent by a grab's pummels (catch statuses
  `0x35`-`0x3D`) or the throw's own hits; the throw (`0x3E`) spends it when it ends.
- Changed: `brave.mscsb`, the `.ptcl` / `.efc`, `code/cross_f.rpx` (fix 61's + the new buff cave).

## Fix 65 (`build/hero_fix65.zip`): roll-off aerials pressed after the slide-off, up air's line upward

- **Roll-off test: control-stick aerials (user: fix 64 changed nothing; maybe the 8-frame hold):** fix 64
  only caught an attack pressed during the roll. One pressed after the slide-off, inside the 8 frames
  (`rolloff_air_t`), still took the game's kind (`ControlModule(0x10)`), which went by the stick held
  in the roll. In that window `rolloff_aerial` now reads the main stick as the aerial starts
  (`rolloff_stick_dir`: raw X on screen, Y; neutral under 0.3) when no press or C-stick flick was kept.
- **Up air's line (fix 64's clip: upright now, but hanging below him):** Ultimate's lines have a
  particle centre of (0, 0.8) (eft2's static `center`), so each grows up from the kick; the converter
  left eft's matching `rotBasis` (`0x4C4`) as the template's, centring them on a point 3 below his feet.
  It now writes the centre there for directional quads (eft2 type 3). Other emitters with a centre
  (lightning sparks, Kazap's bolts, explosion flashes, ...: types 5 / 6 / 7 and meshes) are left as
  tested so far.
- Changed: `brave.mscsb`, the `.ptcl` / `.efc` (fix 64's `code/cross_f.rpx` stays).

## Fix 66 (`build/hero_fix66.zip`): roll-off aerials facing against his motion, up air's line lower, Acceleratle's roll

- **Roll-off test (user: aerials inconsistent when he faces against his motion):** fix 65's stick read
  covered only the slide-off's 8 frames; past them the game's kind came back, which went wrong when
  he faced away from his movement. The airtime's first aerial after a roll-off now goes by the stick
  as it starts (`rolloff_airborne`, cleared on landing, the ledge or a hit); a press or C-stick flick
  kept from the roll still counts only within the 8 frames.
- **Up air's line (user: too high):** fix 65 wrote eft2's particle centre (0, 0.8) as eft's rotBasis
  as it is, which put the line a length above his foot; it's now half of it (eft2's centre evidently
  in half-sizes: its quad -1..1, eft's -0.5..0.5), so the line runs along the leg. Observed on this
  effect only.
- **Acceleratle (user):** his roll's speed ×2 while it lasts (`brave_roll_mult`: the roll script's
  momentum, energy 3, doubled on its frame 6, carried off an edge the same), with energy 3's ground
  speed limit lifted on every roll frame while Acceleratle lasts (user: uncapped), so the 4.4 isn't cut
  back.
- Changed: `brave.mscsb`, the `.ptcl` / `.efc` (fix 64's `code/cross_f.rpx` stays).

## Fix 67 (`build/hero_fix67.zip`): Kazap's bolt onto the sword

- **Kazap's bolt (user: it should come down onto the raised sword, not lie off to the left):** its three
  meshes (`brave_lightning3_lightning2`: `thunder1`, `thunder1b`, `thunder2`, eft2 type 7, a primitive
  drawn as a billboard) hang 36 down from their origin (×2.1), with a particle centre of (0, 93). Two
  things were wrong:
  - (taken back in fix 68) a quarter turn of billboard meshes: the leftward streak wasn't these
    meshes but `brave_lightning3_hit`'s.
  - the centre wasn't converted: Ultimate adds it after the scale (36 × 2.1 down from 93 up: from the
    raised sword's tip, 17 up, to 95), eft scales rotBasis with the particle, so rotBasis = centre /
    scale (turned as the mesh is).
- Changed: the `.ptcl` / `.efc` only (fix 66's `brave.mscsb`, fix 64's `code/cross_f.rpx` stay).

## Fix 68 (`build/hero_fix68.zip`): roll-off aerials' direction, Kazap's bolt streaks

- **Roll-off aerials (user: every input came out as "right": facing right a forward air, facing left
  a back air, up / down too):** `rolloff_aerial` took his facing from `PostureModuleF(0x7)`, which is
  the model's scale (always > 0), not the facing (`PostureModuleF(0)`, -1 / 1: the MSC note sheet's
  "Get posture data"). The stick is now read as the game's own MSC reads it (`ControlModuleF(0)` /
  `(1)`, on screen, as `global48` / `global32`). The same mix-up turned Command Selection's cast round
  to face left whatever the stick: now it turns round when the stick is held back against his facing.
- **Kazap's bolt (user, fix 67's clip: still off to the left):** the leftward streak was
  `brave_lightning3_hit`'s `lightning2` / `lightning3` (stripes 48 / 70 long, eft2 type 5, turned Z
  ±90 with a random drift, on `top` 10.2 up), not the thunder meshes. Converted as directional quads they
  lay level. `--upright-for` stands them straight up from the hit point, growing up from it (their
  centre, 0 1, halved as the attack line's). Fix 67's quarter turn of billboard meshes is taken back
  (the thunder meshes keep their centre: from 17 to 95 up).
- **Up air's line (user: a soft blue, in the layer behind him):** Ultimate's `sys_attack_line` is all
  grey / white in its data (colours, textures); the soft blue (core near white, edges about 0.65 0.85
  1.0 in the user's clip) is a tint the game gives it at run time. `--tint-for sys_attack_line=A6D9FF`
  multiplies its colour tracks by it; `--camera-offset-for sys_attack_line=-15` draws it behind him
  (Ultimate's own -5 left it in front of his body here).
- Changed: `brave.mscsb`, the `.ptcl` / `.efc` (fix 64's `code/cross_f.rpx` stays).

## Fix 69 (`build/hero_fix69.zip`): roll-off aerials' up / down zone wider

- **Roll-off aerials (user: only a stick held straight up / down gave up / down air):** up / down now
  past 35 degrees from level (`rolloff_stick_dir`; was 45). Smash 4's own aerial pick is 50
  (docs/native-notes.md "The aerial kind"): this is wider on request.
- Changed: `brave.mscsb`.

## Fix 70 (`build/hero_fix70.zip`): Erdrick's and Eight's black patches, up air's exact blue

- **Erdrick (c01 / c05: one leg black) and Eight (c03 / c07: black sleeves):** their meshes have
  mirrored halves whose UVs run below 0 (Erdrick's body 805 vertices, Eight's 1791 + 503), sampled
  with Ultimate's `Repeat` wrap. `ultimate_fighter.py` took the wrap from the base's material
  template, and female Robin's (the odd costumes' base, profile `reflet_f`) clamps U: those halves read
  the texture's dark edge. Each material now takes Ultimate's own sampler wrap (NUD 1 repeat,
  2 mirror, 3 clamp; Eight's eyelashes keep Ultimate's clamp). Checked: positions, normals and every
  texture id match Ultimate per vertex; a bind-pose raster of the textures shows both legs yellow and
  blue sleeves. All 8 costumes rebuilt (`l0N` = `c0N`): the build also carries every converter change
  since fix 16 (the shield on his back, specular / rim from Ultimate's reflectance).
- **Up air's line, from the game's files:** Ultimate tints `sys_attack_line` (and `_b`, `sys_attack_arc`
  `_b` - `_d`) by the attacker's fighter param `common_effect_0`, Hero's (0.4, 0.9, 3.0), multiplied in
  linear light (docs/ultimate-fighter-port.md "Effects recoloured at run time"). The bank now uses that
  (`--tint-for sys_attack_line=0.4:0.9:3.0`; fix 68's A6D9FF was read off a clip). Bank 86 = 85 but
  those colour keys.
- Changed: `model/body/c00`-`c07`, `l00`-`l07`; the `.ptcl` (`.efc` unchanged).

## Fix 71 (`build/hero_fix71.zip`): his sounds, voices (all four heroes), cheer and expressions

From Ultimate's own audio (the user's `sound-full-ssbu.zip`: `se_brave*`, `vc_brave*`, `vc_brave_cheer`,
`sequence/fighter/brave.sqb`), `tools/ultimate_sound.py` and `tools/ultimate_acmd.py --sound-ids /
--expressions` (docs/ultimate-fighter-port.md "Sounds, voice and expressions"):
- **Banks:** `snd_se_Brave` (Robin's 163 tones + his 167, 6 loops: the spells' charges) and `snd_vc_Brave`
  (Robin's + his 71) keep Robin's ids (2051 / 6059) and rows (1892 / 1904, grown to 275 / 117 labels):
  banks are matched per fighter (but see "New kinds' sound fix v1": nus3 loads one bank an id, so with Robin in the match the later player is silent). The voices the game
  plays itself (damage, jump, teeter, ledge, KO, appeals, results) are his on Robin's labels.
- **Costumes:** `snd_vc_Brave_c01` / `_c02` / `_c03` = Erdrick / Solo / Eight's voices, `_c05` - `_c07` the
  same again (a new kind loads `_cNN` by the costume number); `snd_se_Brave_c01` - `_c07` their own
  sound effects (Ultimate's per-costume se banks). Costumes 0 / 4: the main banks.
- **Cheer:** `snd_vc_Brave_ouen`'s chant = `vc_brave_cheer` (4 s).
- **Sequences:** his 24 (random attack / damage / jump / teeter voices, the spell shouts) after Robin's 12
  in `soundseq_Brave.sqb` (set 0x3B).
- **Scripts:** 206 sound scripts (body) and the articles' (fireball, spark, tornado, flash, explosion,
  deathball, sleep) from Ultimate's: every sound named maps (his, the common ones of
  `reference/ultimate_sound_map.json`); a spell's fizzle (`se_brave_miss`, `vc_brave_mp_lost`) only in
  SpecialLwFail, the cast he can't pay for. 284 expression scripts (rumble, camera quake, slope, item
  visibility); left out: `rbkind_erase` x2 (no stop rumble in Smash 4), `rbkind_gene_charge` x2,
  `rbkind_furafura` (no match), `set_attack_reference_joint_id` x12.
- Not yet: the sounds Ultimate plays from its status code rather than scripts (Command Selection's
  menu: `se_brave_special_l01` / `_l01_02`, `l12`, `l17`, `l18`, `l24` - `l26`; the critical hit; KO);
  the Kirby copy's voice; the announcer's call.
- Install: also `sound/config/soundlabeltable.bin` (it carries Minecraft World's and Supamario's rows).
- Changed: `fighter/brave/sound/` (15 files), the body's `sound.bin` / `expression.bin`, the articles'
  `sound.bin`, `sound/config/soundlabeltable.bin`.

## Fix 72 (`build/hero_fix72.zip`): the sounds Ultimate plays from his status code

Found in Ultimate's ExeFS (`FighterSpecializer_Brave`, its sounds' hash40s built in code; the status
scripts themselves, `lua2cpp_brave.nro`, aren't in the files we have), played from `brave.c` (`brave_se`):

| sound | Ultimate | here |
|---|---|---|
| `se_brave_special_l18` | `special_lw_open_command` | Command Selection's window opens |
| `se_brave_special_l01` | `special_lw_cursor_decide` | a spell chosen (also one he can't pay for) |
| `se_brave_special_l01_02` | `special_lw_start_cursor_blink` (vl `command_select_blink_start_frame` 360 of 480) | frame 360 of the window: 2 s left |
| `se_brave_special_l12` | the heal routine (0x6645D0), Heal | Heal |
| `l25` / `l26` / `l24`, common `fire_s` / `fire_l` | Hocus Pocus (`active_command` case 14, `vl.prc` `param_special_lw_various_data`) | full MP / timer / invisible / poison / no MP |
| `se_brave_criticalhit` | the crit hitboxes' hit sound (`COLLISION_SOUND_ATTR_BRAVE_CRITICALHIT`) | the crit landing (`brave_crit_show`) |

Moving the cursor plays nothing in Ultimate. Not here yet: Bounce's reflect (`se_brave_special_l13_02`,
Ultimate's reflect handler; ours reflects in native code), Metal Slash on a metal fighter
(`se_brave_criticalhit`). Not in the ExeFS at all (the status scripts'): `l17`, `l18_02`,
`vc_brave_special_l14`, `se_brave_dead`, `se_brave_escapeair`.
- Changed: `brave.mscsb`.

## Fix 73 (`build/hero_fix73.zip`): his portraits and name plates from Ultimate's

`tools/ultimate_portraits.py --ult brave --ult-base reflet --ui-name Hero --s4-base Reflet` (Ultimate's
`ui/replace[_patch]/chara/chara_N_brave_CC.bntx`, the user's `ui-SSBU.zip`): all 49 files Robin's slot
gives Hero (`chr_00`, `chr_11`, `chr_12`, `chr_13`, `stock_90` _01 - _08; `chr_10`, `chr_70`, `chr_90`
_01 / _02; `chrn_11`, `chrn_12`, `chrn_40`), each in its old copy's format, size and texture id.
- Framing: within each game a fighter's portraits are crops of one render (Smash 4: of `chr_90`, fits
  0.98 - 0.998; Ultimate: `chara_0` / `chara_5` of `chara_3`, 0.99+); the two games are linked through
  Robin's Ultimate face icon fitted onto his Smash 4 `chr_90` (0.62: different renders), and Hero's face
  put where Robin's is. `chr_00` / `chr_10` keep Robin's hexagon ring; `stock_90` is `chara_4`'s head with
  Robin's outline and shadow; `chr_12` squeezed 8:1 as Robin's.
- Name plates: each letter cut from Smash 4's own plates (`chrn_11` HERO: H Peach, E Ike, R Kirby, O
  Falco; the small-caps `chrn_12` / `chrn_40`: the H from Duck Hunt's, un-squeezed), Robin's outline and
  shadow redrawn round them.
- Approximate: `chr_10` / `chr_70` / `chr_90` are chosen by Robin's male / female parity (_01 Luminary,
  _02 Erdrick): Solo and Eight show one of those there (their own are built: not loaded by the game);
  below the waist where Ultimate's big render is cut off, the full-body one enlarged (softer); costumes
  5 - 8's lower bodies recoloured from 1 - 4's.
- Changed: `ui/replace/chr/` (49 files). `build/hero_fix73_portraits.png`: old / fit check / new.

## Fix 74 (`build/hero_fix74.zip`): his shield back

- **User: every costume lost the shield, in animations and attacks (since fix 70).** Fix 70 shipped
  the costume folders of `ultimate_fighter.py model`, whose `material_anime_face.pac` /
  `material_anime_eyelid.pac` are Robin's own. The shields' visibility (fix 16: in Robin's Final /
  Result mouth slots, driven per motion) is in the ones `ultimate_fighter.py motions` writes, so Robin's
  never showed them. Back to fix 17's (the last motions build), every costume and its `l0N`. The
  `model` command now notes it when the profile drives slots.
- Changed: `model/body/c00`-`c07`, `l00`-`l07`: `material_anime_face.pac`, `material_anime_eyelid.pac`.

## Fix 75 (`build/hero_fix75.zip`): his portraits brighter

- **User: Hero's select-screen art darker than the others'.** Smash 4's portrait renders are brighter
  than Ultimate's: over the 39 fighters in both games (Ultimate `chara_3` c00, Smash 4 `chr_90` _01,
  opaque pixels) the median luminance at each quantile goes 0.04 -> 0.18, 0.14 -> 0.36, 0.25 -> 0.44,
  0.48 -> 0.66, 0.72 -> 0.82, 0.91 -> 0.95, the colour strength (max - min of the channels) about the
  same. `ultimate_portraits.py` maps Ultimate's luminance through that curve (`TONE_ULT` / `TONE_S4`,
  `--no-tone` for the old look), the chroma scaled by the square root of the change (kept as is, his
  hair turned grey; scaled fully, oversaturated). The name plates are unchanged.
- Changed: `ui/replace/chr/` (46 pictures; the 3 plates are as fix 73's).

## Fix 76 (`build/hero_fix76.zip`): roll-off aerials left to the game, Woosh actionable when it falls

- **Roll-off aerials (user: the executable fixed it):** the MSC's own direction pick for an aerial out of a
  roll-off (fixes 62-69: `rolloff_aerial`, `rolloff_cstick_update`, `rolloff_stick_dir`) is removed; `func_311`
  takes the game's aerial kind (`ControlModule(0x10)`) again. The executable's fix for a buffered aerial out of
  an edge cancel keeps its direction.
- **Woosh / Swoosh / Kaswoosh (user):** actionable from the script's `ENABLE_CANCEL` (the user's game.bin: air
  scripts at 11 / 20 / 18), and only once the rise is over and he falls (user: "only after Hero starts falling
  from Woosh"): `brave_hi_loop`, `CancelModule(0x2713)` with Robin's `func_39` / `func_41` (as his neutral
  special's `func_2246`), after the ledge and landing checks. A Woosh started on the ground keeps its ground
  motion, so the ground scripts (`specialhi` / `specialhi2` / `specialhi3`) got the same `ENABLE_CANCEL` at the
  same frames.
- Changed: `brave.mscsb`, `script/animcmd/body/game.bin` (the user's, the three ground scripts added to).
- `port_check brave` over steve_hero_v1 + fixes 58-76: the same 5 errors as up to fix 75 (none new): E4 / E5
  (type-4 meshes in his effect bank), E7 (effect macros the translator drops: `EFFECT_OFF_KIND_WORK`,
  `EFFECT_FOLLOW_WORK`, ...), P1, S4: left for a follow-up.

## Fix 77 (`build/hero_fix77.zip`): critical hits on every physical attack, endless rumbles

- **Critical hits (user: "crit on any physical attack including throw releases and jab 3, but excluding
  pummels and jab 1/2"):** 1 in 8, rolled when the move starts (`brave_crit_update`, `brave_crit_move`):
  jab 3 (Attack `0x25` with ComboModule 0 = 3), dash attack `0x27`, tilts `0x28`-`0x2A`, smash attacks
  `0x2B`-`0x33`, aerials `0x34`, throws `0x3E` (not the pummel `0x3B`), getup attack `0x56`, ledge attack
  `0x75`, trip attack `0x87` (the statuses found from their mains' motions: DownAttackU/D, CliffAttackQuick,
  SlipAttack; `sv_set_mem` registrations). Smash attacks keep Ultimate's crit hitboxes (int `0x1000009A`);
  the rest (no crit hitboxes in Ultimate) set the trait marker's bit 0x10, and `tools/hero_buff_cave.py`
  doubles their hitboxes' and throw's damage (Ultimate's smash crits are x2 damage: 36 / 18, 28 / 14,
  22 / 11; knockback params unchanged, it grows with the damage). The bit is Strike Kirby's crit too: the
  cave leaves markers with the Strike bit to `strike_cave.py`. The show (slow, camera, sound) plays when the
  crit connects, for a throw when it lets go (CatchModule `0x2712` held, then not).
- **S8 rumble-endless (port_check, since fix 76):** six expression scripts' plain `Rumble(8)` (a kind that
  never ends) are `Rumble_Loop(8, 0)`, ended with the status.
- Tests: `strike_test.py` (crit hitbox / throw x2, with Oomph / Psyche Up, Strike Kirby's crit untouched).
  `port_check` over the install: the pre-existing E4 / E5 / E7 / P1 / S4 remain (as at fix 76), S8 gone.
- Changed: `brave.mscsb`, `expression.bin` (fix 71's, the six scripts), `code/cross_f.rpx` (the stick-clicks
  executable + the hero buff cave).

## Fix 78 (`build/hero_fix78.zip`): crit exceptions, slash spells

- **User:** no crits on forward tilt 1, down throw, down tilt, neutral air / down air weak hitboxes and up
  air; the slash spells can crit. `brave_crit_move`: forward tilt only once `brave_s3_second` (AttackS3S2);
  up tilt `0x29` kept, down tilt `0x2A` out; aerials and throws by their motion (int `0x11000002`, set by
  the common aerial / throw code): up air `0x6B` and down throw `0x7B` out; down air (`0x6C`): the crit is
  dropped from motion frame 17 (his script: the 16% spike at 16, the 10% weak hitboxes at 19) unless the
  spike already connected. Neutral air has no weak hitboxes (three 9% hitboxes at frames 8-17, the user's
  game.bin and Ultimate's), so it still crits: asked whether to drop it altogether. Slash spells (down
  special `0x155`, spells 17 Flame Slash, 18 Kacrackle Slash, 19 Metal Slash): 1 in 8, x2 damage (the
  marker's bit, as the other moves); Hatchet Man (20) stays always critical.
- `port_check`: the same pre-existing E4 / E5 / E7 / P1 / S4 as fix 77.
- Changed: `brave.mscsb`.

## Fix 79 (`build/hero_fix79.zip`): Whack homes, Metal Slash's metal, Acceleration, Zoom 2 U

Install over fix 78. Every value below is the user's (none of it is Ultimate's), except where Ultimate's is named.

- **Whack** (`weapons/deathball.c`, level 0; Thwack unchanged): 620 frames (`sh_life_s`; Ultimate's 120) at
  Ultimate's 1.3 a frame, homing hard: on its first frame it locks the opponent nearest to it (that fighter for
  good) and each frame turns a quarter of the way to his middle (his Y + 10) (`dbl_steer`). Reflected, it homes
  on Hero: the game flips a reflected weapon's facing (docs/native-notes.md "Reflection"), and Whack's own
  movement never touches its facing, so a facing other than the first means reflected (flipped back by Hero:
  the first target again); reflected, Hero can be rolled for too. Any hit (its hitbox connecting or meeting a
  shield: the article's on-hit status) removes it the next frame; a fighter shielding there (status
  0x1B-0x1E, the slot's STATUS variable) isn't rolled for. `shot.c`'s safety net is now its life + 300 frames.
- **Metal Slash** (spell 19, `brave_metal_slash`): the fighter it hits turns metal as the Metal Box makes him
  (the item's own function: the look, weight, knockback resistance and its own time, then off by itself),
  unless he is metal already or it met his shield. New position variable **ITEM on a target**
  (`0x0F000276 + target`, `tools/position_vars_cave.py` `inp_item`; docs/position-variables.md): a write puts
  one of SELF_ITEM's codes on that fighter, a read is 1 while he is metal (his flag `0x20000012`). Hero writes
  1 to the last fighter hit's (`0x0F000278`) once the cast has connected.
- **Acceleration** (spell 22, 28 MP): Kirby's Overdrive on Hero for Acceleratle's 600 frames: Overdrive's blue
  glow (common effect `0x10000C7` on his head, both arms and left leg: joints 0x13 / 0x10 / 0x16 / 0x4, as
  Kirby's HeadN / LArmJ / RArmJ / LLegJ), x1.2 animations (`0x0F000098`), x1.2 on Overdrive's stats and x1.2
  rolls (`brave_roll_mult`). It stacks with Acceleratle: the marker's new bit `0x1000` (bits 8-11 are Kirby's
  trait badge) multiplies Overdrive's stats (walk, dash, run, jump across, air, fall speeds) by 1.2 on top of
  whatever profile is on (`tools/kirby_stat_cave.py` `ACCEL_BIT`, 13 words after the profile table: Acceleratle
  + Acceleration x2.4 across, falls x1.2); rolls x2 x 1.2. Cast with Acceleratle's motion and scripts.
- **Zoom 2 U** (spell 23, Zoom's 8 MP, `brave_zoom2u`): Zoom's start, then Zoom's flight turned on its side:
  motion 0x280 (Robin's unused `speciallwend_c2` slot; `extra_kinds.json`, `kind_expand.py`'s motion table) plays
  `FitRefletBodyMainD03SpecialLwSpell9Side` (`tools/brave_zoom2u_anim.py`: Ultimate's d03speciallwspell9hi with
  RotN turned +90 degrees about X, head first along his facing, moved back 8.75 so his middle stays over his
  position; the flight line effect follows `rot`, so it turns too), its scripts SpecialLw16Hi's with
  ENABLE_CANCEL first. The opponent nearest him when he casts it is the target (for good); the flight is Zoom's
  9 a frame for Zoom's 40 frames, intangible as Zoom, aimed at the target (his feet + 6) every frame until Hero
  is within 80 of him, then straight on; Hero faces the way he flies. Its speed is on energy 3 (reset / limit off
  / on as Robin's own launches), his gravity held at 0. Acting out of the flight (allowed from its first frame:
  the air actions `func_41` checks) or its end (a fall) keeps the speed clamped to his max air speed across and
  his max fall speed up and down (fighter_param 0x16 / 0x19, buffs included); meeting the ground ends it with
  SpecialLw16End. Cast from the ground he is lifted 6 first.
- **Menu**: 23 spells (`brave_menu_art.py` SPELLS + Acceleration 28, Zoom 2 U 8; `trait_badge_cave.py` SPELLS 23:
  greyed frames at 23 + n); drawn as Acceleratle (weight 16) and Zoom (15). Not in Hocus Pocus's draw.
- Tests: `position_vars_test.py` (ITEM on a target: reads, writes on the nearest opponent / slots / last hit,
  empty slots, the range's end), `kirby_stat_test.py` (Acceleration alone, with Acceleratle, other bits),
  `trait_badge_test.py` (spells 22 / 23, greyed at 23 + n). The new motion table word checked against the
  executable (one word, 0x04BA70B8).
- `port_check` over steve_hero_v1 + fighters_latest + fixes 56-79: the same 6 errors as without fix 79 (A3, E4,
  E5, E7, P1, S4: pre-existing); its C4 warning on `brave_z2_clamp` is the flight's world-X speed (aimed at the
  target, not along his facing).
- Not checked in game: all of it (the MSC compiles with no stack problems; the caves are emulator-tested).
- Changed: `code/cross_f.rpx` (fix 77's + position_vars_cave, trait_badge_cave, kirby_stat_cave `--table --accel`,
  kind_expand), `brave.mscsb`, the shot articles' MSC (`flash`, `explosion`, `deathball`, `sleep`), body
  `game` / `effect` / `sound` / `expression.bin` and `motion.mtable`, `motion/body/main.pac`, `ui/info/dmg/`, and
  Sm4shCommand's `ModAnimNames.txt`, `Aliases/variables.txt`, `Tooltips/position_variables.txt`.

## Fix 80 (`build/hero_fix80.zip`): Zoom 2 U, Metal Slash's KO, forward tilt, Whack up / down

Install over fix 79. The user's test of fix 79 (a clip):

- **Zoom 2 U stopped Hero's MSC**: he took the sideways pose, drifted slowly with no gravity, couldn't act,
  the spell's window stayed up and he never respawned after the KO, so his MSC stopped on the flight's
  second frame (the first one that checks for an action). The compiled code is sound (stack check, its
  disassembly), so the likely cause is depth: `func_41` (the air actions; an action changes the status inside
  that call) ran from `brave_zoom2u`, two calls deeper than Robin's own cancel (`brave_lw_loop` -> `func_2246`
  -> `func_41`). Now `brave_zoom2u` returns 3 (a flight frame where an action is allowed) or 4 (the flight's
  end) and `brave_lw_loop` does the clamp, `func_41` / the fall (`func_16(0xe)`) itself. Not proven: the
  root cause wasn't seen.
- **Metal Slash KOs a metal fighter** (the user's; Ultimate's Metal Slash): the fighter it hits, already
  metal (Metal Box, an earlier Metal Slash, Kaclang), is KO'd on the spot (LASTHIT_KO `0x0F00015F`, as
  Whack's); one not metal turns metal. Once a cast, so the metal it gives isn't taken for metal after.
- **Forward tilt T-posed**: fix 79's `main.pac` was built on fighters_latest's, which hasn't fix 17's
  `C01AttackS32` (forward tilt 2, motion 0x59; fix 17's package carried the newer `main.pac`, not in the port
  chain's packages). Rebuilt on fix 17's (the newest: 384 animations) + Zoom 2 U's. New check `port_check` M8
  (every animation the motion table names is in the installed `main.pac`; it flags fix 79's) and a catalogue
  row in docs/ultimate-port-guide.md.
- **Whack never rose or fell**: the Thunder's native code under it (its base kind) keeps only the speed across
  (as Mario's fireball code did to Squirtle's water); its up / down is now a move of its position each frame
  (`PostureModule(3)`), across still its speed.
- `port_check` over steve_hero_v1 + fighters_latest + fixes 56-80: the pre-existing 6 errors (A3, E4, E5, E7, P1,
  S4), M8 clear.
- Changed: `brave.mscsb`, `deathball.mscsb`, `motion/body/main.pac`.

## Fix 81 (`build/hero_fix81.zip`): Zoom 2 U without globals, Whack through platforms

Install over fix 80. User: Zoom 2 U still stopped Hero's MSC; Whack got stuck on platforms.

- **Zoom 2 U**: moving the action check (fix 80) didn't help, so the cause is elsewhere. Fix 79's MSC used
  globals up to index 0x8A; through fix 78 the highest was 0x85, and fix 79's other changes (including
  `brave_lw_burst`, now 0x86, written at every cast) worked in game. The only code writing 0x87-0x8A was Zoom
  2 U's (its target, tracking flag and speed), so the VM's globals most likely end before them (not found in
  the executable: inferred). Zoom 2 U now has no globals: its target lives in `brave_lw_burst` (only Magic
  Burst reads it), -1 once he stops tracking, and its speed is energy 3's own (`KineticModuleF(0xa / 0xb, 3)`,
  read back as `rolloff_update` does). Highest global again 0x86. New `port_check` C5 (WARN): an MSC file's
  globals past 0x86.
- **Whack** passes through platforms: `GroundModule(0x2715)` every frame (the fighters' Pass status: through
  the floor under it).
- Changed: `brave.mscsb`, `deathball.mscsb`.

## Fix 82 (`build/hero_fix82.zip`): Zoom 2 U's tracking and clamp

Install over fix 81. User: Zoom 2 U works now; it didn't track behind him consistently and didn't clamp the
speed in range.

- **Behind him**: fix 81 stopped tracking at once when he was already within 80 of the target (mostly a fighter
  right behind him): he flew straight ahead. The launch now always aims at the target.
- **In range**: within 80 of the target the speed part ends: the speed (toward the target) clamped to his max
  air speed across / max fall speed up and down, into a fall he can act out of (fix 81 flew on past him at 9 a
  frame). The direction comes from the positions every frame (`brave_z2_aim`), no speed read back and kept
  (energy 3 may decay under the air-stop kinetic type).
- **The clamp after acting out**: as before, clamped before the action; now also again on the first 2 frames of
  whatever he does next (`brave_z2_after` in `brave_frame`, energy 3 only: a double jump or air dodge keeps its own
  speed), marked by `brave_lw_burst` 0x102 / 0x101 (still no globals of its own: highest 0x86).
- Changed: `brave.mscsb`.

## Fix 83 (`build/hero_fix83.zip`): Zoom 2 U ends within 80

Install over fix 82. User: it tracks properly now, but still doesn't end within 80 of the opponent.

- Not seen why (no clip): the end itself (`func_16(0xe)`, the same call `func_2246` ends every spell with) most
  likely worked, and the fall took the flight's last speed over (a status's set-up starting from his speed
  of the frame before the clamp, or putting it in his air control, energy 2, which fix 82's clamp didn't touch),
  so he flew on past the target. Now: within 80 of the target (or at 40 frames) the speed is clamped and he
  flies one frame at it in the move (sub 3) before the fall; after the move (the fall or an action) energies 3
  (across, up / down) and 2 (across) are clamped on its first 3 frames (`brave_z2_after`, `brave_lw_burst`
  0x103-0x101). His gravity is left alone (a double jump keeps its own speed).
- Changed: `brave.mscsb`.

## Fix 84 (`build/hero_fix84.zip`): down air out of a roll-off keeps the speed

Install over fix 83 (it has fix 83's Zoom 2 U too). User: stick down + attack out of a roll-off didn't keep the
speed unless buffered.

- Hero's roll-off test (fix 61, `rolloff_hold_update`) puts the air speed cap back once the stick stops holding
  the roll's way (screen X x the roll's way under 0.3); a down air's stick down has X near 0, so the cap came
  back and cut the speed. A buffered down air kept it because its input came in the roll. Now the stick held down
  (SELF_STICK_Y `0x0F000111` under -0.5, `rolloff_hold_down`) doesn't count as letting go.
- Changed: `brave.mscsb`.

## Fix 85 (`build/hero_fix85.zip`): Zoom 2 U's range 15, stick-click aerials out of a roll-off

Install over fix 84. User: Zoom 2 U ends within range now, but 80 is too much: 15. Fix 84 misread the roll-off
report: it was attack on a stick click (a neutral air), not down air.

- **Zoom 2 U**: the speed part ends within 15 of the target (`brave_z2_aim`; at 9 a frame toward him it can't
  step past 15 unnoticed while he holds still).
- **Roll-off + stick click**: a stick click's attack / special zeroes the stick on its frame (the neutral move:
  `tools/smash_button_cave.py` 5.), which `rolloff_hold_update` took for letting go of the roll's way, putting
  the air speed cap back; a buffered one kept the speed because its input came in the roll. Now on a frame
  attack or special is pressed (`ControlModule(0x2710, 0 / 1)`) the stick doesn't put the cap back; the next
  frame the stick is back (a real neutral stick puts it back then, one frame later than before). Fix 84's
  stick-down exception is undone.
- Changed: `brave.mscsb`.

## Woosh shield damage (`build/hero_woosh_shield.zip`)

User (after Supamario fix 90): "Hero's shield damage values are bugged and all of his spells cause shield breaks.
I'm fine with this with the exception of Woosh and its variants."

- **Cause:** Ultimate gives Hero's magic negative shield damage (`ATTACK`'s shield_damage: the tornado -1 / -1 /
  -3, fireball -4 / -10, explosion -5 to -13, flash -11, crash -1 / -2, ...), which `ultimate_acmd.py` wrote as is;
  Smash 4 reads the Hitbox command's ShieldDamage unsigned, so -1 (0xFFFFFFFF) is a huge one: a shield break every hit.
- **Woosh / Swoosh / Kaswoosh:** their hitboxes' shield damage 0 (`brave_build.py` `no_negative_shield`, on the
  tornado article; Smash 4 can't go below the damage's own). Applied to fix 59's `weapon/tornado/game.bin` (the
  latest shipped): only parameter 18 changes. The other spells keep theirs, as the user chose.
- `port_check` S9 shield-negative (WARN) lists what's left: the body's 3 scripts, crash, deathball, explosion,
  fireball, flash. The chain's 5 ERRORs (A3, E4, E5, E7, S4) are the same without this package: checks added after
  Hero's effects / sounds were built.

## Fix 86 (`build/hero_fix86.zip`): Acceleration 20 MP; Zoom 2 U intangible, through platforms, tracking after

Install over fix 85 (and the Woosh shield-damage package). User: "make Hero's Acceleration cost 20 MP and give Zoom 2 U
frame 1 invulnerability until the move ends, also make Zoom 2 U's tracking persist for 5 frames after getting close
enough for the move to put Hero into fall, after the speed is clamped. The tracking persisting should not apply if
the move is canceled manually. Also make it so Zoom 2 U can pass through platforms."
- **Acceleration**: 20 MP (`brave_cost`; was 28). The menu's "MP" window shows 20 (`brave_menu_art.py` SPELLS; the
  damage panel rebuilt as fix 79's: only `img-00134.nut` changes).
- **Zoom 2 U intangible** from the cast's first frame until the move ends (its start, the flight, the landing end;
  was the flight only): `WorkModule(0, 2, 0x0F00011B)` renewed each frame, as Zoom's (intangible: attacks pass
  through, as Zoom's own; `0x0F00011C` would make it invincible instead).
- **Tracking after the in-range end**: within 15 of the target the speed is clamped as before, then the fall it ends
  in keeps following the target 5 frames (`brave_z2_track`: the flight's 9 a frame at the target, clamped to his max
  air speed across / max fall speed up and down). Not on the 40-frame end nor on an action out of the flight (a
  manual cancel); an action out of the fall during those frames ends it too. `brave_lw_burst` 0x2NT (N frames,
  target T): no new globals (fix 81).
- **Through platforms**: each frame of the flight the floor under him is passed (`GroundModule(0x2715)`, Pass's own),
  and a passable floor he still lands on (`GroundModule(0xd)`) puts him back in the air; only solid ground ends it
  with SpecialLw16End.
- `msc_stack_check`: 0 of 2501 scripts with problems. port_check over Hero's chain: the same 6 errors with and
  without this package; one is X1 (new): his executable's acmd_ext hook was undone, so `0x0F0003xx` variables do
  nothing there (Hero uses none).
- Package: `fighter/brave/script/msc/brave.mscsb`, `ui/info/dmg/img-00134.nut`.

## Fix 87 (`build/hero_fix87.zip`): Zoom 2 U's homing on into an aerial

Install over fix 86. User: "make it so when Hero acts out of the fall with an attack, the homing persists". The 5
homing frames after the in-range end (`brave_z2_track`) go on in an aerial attack (status 0x34) out of the fall as
in the fall (0xE); a jump, a special or an air dodge still ends them. port_check: the same 6 errors. Package:
`fighter/brave/script/msc/brave.mscsb`.

## Fix 88 (`build/hero_fix88.zip`): Zoom 2 U's homing 15 frames, the fall intangible, an early aerial homes

Install over fix 87. User: "make the tracking persist for 15 frames instead of 5 and make the fall from Zoom 2 U have 5
frames of intangibility, also make an aerial canceled early from Zoom 2 U track the nearest opponent with the same
15 frames if they're within 22 units."
- The homing after the in-range end: 15 frames (`brave_lw_burst` 0x2F0 + target).
- The fall it ends in (the in-range or the 40-frame end): intangible its first 5 frames (the game's timed
  intangibility, `0x0F00011B` = 6 as the fall starts, covering the change's frame).
- An action out of the flight (`brave_lw_burst` 0x104): if it's an aerial (status 0x34), it homes 15 frames on the
  nearest opponent within 22 (feet to feet, `brave_z2_near`); otherwise the clamp frames as before.
- `msc_stack_check`: 0 problems; port_check: the same 6 errors. Package: `fighter/brave/script/msc/brave.mscsb`.

## Texture-id fix v1 (`$S/fighters_texid_fix_v1.zip`, with the other new fighters)

Install over everything. User: with two new fighters in a match one drew with the other's textures (a P1 Steve, a P2
Squirtle in Steve's). Every port's model.nut used 0x40EB0000 + k in every costume and the game keys loaded textures
by id. His textures now have their own block, 0x40C50000 + 0x400 per costume (`tools/fighter_texture_ids.py`, registry
`reference/port_bases.json` `_texture_ids`): body c00-c07 and l00-l07 (the low models are copies: the same ids). Only the ids changed (pixels and every other byte the same:
`tools/fighter_texture_ids_test.py --package`); built with `fighter_texture_ids.py fix-package` over the installed
packages; `port_check` T1 / T2.

## Multi-instance bugs v1 (`$S/fighters_fix_multi_v1.zip`, with Sephiroth's): Whack / Thwack for P2 and later

User: "Only a P1 Hero can spawn Whack or Thwack, P2 and later don't spawn the article for either."
- Cause: `brave_lw_cast` made the deathball with custom number level + 4 x his player slot (`sh_owner` for the KO
  rolls). The custom number also picks the weapon's native param block: Robin's Thunder getter (its copy for kind
  0x195) returns vl vector data + custom x 0x30 with no bound, and the vector (Hero's vl m17, Robin's `thunder`) has 4
  entries (custom 0-3). P1's 0 / 1 were in it; P2's 4 / 5 (P3 8 / 9 ...) bound the weapon to the heap after it
  (the next block's header, then Arcfire's params as Thunder's speeds / lives). Sizz / Bang / Snooze pass the level
  only, so only Whack / Thwack broke. Robin's Thunder native code also indexes a 4-entry table by it (`0x031DDBA4`).
- Fix: (1) the executable (`tools/weapon_expand.py` `CUSTOM_CLAMP`, a pipeline default for every port): each new
  kind's param getter keeps the custom number within its vector's count (else custom & 3, else 0); unicorn-tested in
  `weapon_expand_test.py` (every getter, customs 0-5, 8, 9, 29, 33). (2) The MSC: Whack / Thwack pass the level only
  (`brave.c`); `weapons/shot.c` `sh_find_owner` finds Hero's slot as the fighter of his kind (0x45) nearest to where
  the article was made (his hand; any fighter if none of his kind), as Sephiroth's articles do.
- Still slot-encoded (work in game, now within the vector natively by the clamp): Zap's spark (the target's slot),
  Woosh's tornado, Magic Burst / Kamikazee's crash (8 x slot + tier): `port_check` W10 lists them (WARN).
- Not tested in game. port_check over fixes 56-88, fighters_texid_fix_v1, smashrun_fix_v8's executable + this
  package + the rebuilt executable: 8 errors (9 before: X4 gone), 27 warnings (E10 lists his fireball / flash /
  sleep / deathball glows: they follow the article, removed with it as far as the game shows; W10 the slot customs).
- Package: `script/msc/brave.mscsb`, `script/msc/deathball/deathball.mscsb`.

## Shot articles' caster (with Kirby's Hero copy fix v2, `kirby_hero_copy_fix_v2`)

`weapons/shot.c` (flash, explosion, deathball, sleep: rebuilt `script/msc/<name>/<name>.mscsb`, shipped in Kirby's
fix v2 package): the custom number may now be level + 4 x (the caster's player slot + 1), which Kirby's Hero copy
passes (fighters/kirby/specials.md "Hero copy fix v2": a Kirby-cast Whack with an opponent Hero nearer to it took that
Hero as the caster). Hero's own `brave_generate` still passes the level alone (0 / 1), which keeps the search (the Hero
or Kirby nearest to the article): his spells behave as before (`tools/brave_shot_owner_test.py`). The native param
getters keep the custom within their 4 entries (`CUSTOM_CLAMP`).

Kirby's fix v3: the projectiles drew invisible with those custom numbers (past 3), so Kirby sends the level alone again
and the articles find him themselves: `shot.c` / `placed.c` (crash) take a Kirby in his stone (statuses 0x155 / 0x175 /
0x176) within 30 of the article as the caster, before Hero's search. Hero's own casts are unchanged
(`tools/brave_shot_owner_test.py`); rebuilt: flash, explosion, deathball, sleep, crash, spark, tornado.

## Magic Burst / Kamikazee / Woosh / Zap from any player slot (with Kirby's Hero copy fix v4, `kirby_hero_copy_fix_v4`)

User: "Magic Burst as Hero on a slot other than player 1 doesn't spawn anything."
- **Cause:** port_check's W10 (it warned): `brave.c` sent Magic Burst's crash `tier + 8 x slot`, Kamikazee's `1 + 8 x
  slot`, Woosh's tornado and Zap's spark `level + 4 x slot` (his own / the target's). A copy of Robin's Thunder with a
  custom number past 3 reads its base's 4-entry per-custom data past its end and isn't made / drawn (the clamp of
  the param getters, `CUSTOM_CLAMP`, isn't the only per-custom read: Kirby's Hero copy fix v2 / v3). So every slot
  but P1's lost Magic Burst / Kamikazee, and P1's Magic Burst with 21-80 MP (tiers 4-6) too; Woosh / Zap past P1
  the same (Zap: the target's slot, so a P1 target's spark worked).
- **Fix:** every Hero article's custom number is the level, 0-3 (Magic Burst 0, Kamikazee 1, Woosh / Zap the
  level). What else the article needs comes through a **marker on Hero**: `brave_mark(payload)` sets his
  ARMOR_THRESHOLD (position variable `0x0F00011E`: DamageModule's armour thresholds, unused while no armour is on:
  none of his special statuses set one, every armour he gets sets its own) to 9000 + payload for 3 frames, then puts
  his own value back (`brave_mark_update`, first in `brave_frame`). Payloads: the crash's motion (0 / 3-6 by the MP
  spent, 1 Kamikazee), the spark's target slot, 0 for the tornado. `weapons/placed.c` `pl_marked_hero`: the Hero
  (kind 0x45) with a marker nearest to the article (made at his hand, within 30) is the caster; `pl_mark_kind`
  (`placed_config`: spark 1, crash 2) says what the payload is. One marked article at a time: Zap's second target in
  the same frame waits for the marker to be free (3 frames later). The state is in his New_Var slots `0x0F0003BD`-
  `0x0F0003BF`. Kirby's stone crash (no marker) keeps `pl_stone_kirby`; the old `level + n x slot` numbers are still
  read.
- **His globals:** `brave.c` used globals up to index 134, past the game's 128 (msc_stack_check / port_check C1 ERROR;
  crash fix v2: 128-134 wrote over the MSC script context's 7-word sub-object at +0x204; port_check's C5 "0x86 proven"
  was this). The last seven, `brave_lw_released` ... `brave_lw_burst`, are New_Var slots `0x0F0003B6`-`0x0F0003BC` now:
  128 globals. `brave_mark_test.py` checks Command Selection makes the same calls with them as globals and as slots.
- Tests: `tools/brave_mark_test.py` (the globals move; Hero in each slot 0-7: Magic Burst at 100 / 70 / 50 / 30 / 10 MP, Kamikazee,
  Woosh, Zap on two targets at once; the article decodes his slot and tier / target with an opponent Hero nearer to
  it; his threshold back; the old code's numbers reproduced), `tools/brave_shot_owner_test.py`, `port_check brave`
  (W10 gone; it is an ERROR now).
- Changed: `script/msc/brave.mscsb`, `script/msc/{crash,spark,tornado}/*.mscsb` (placed.c), and (Kirby's fix v4,
  `weapons/shot.c`: a projectile cast from Kirby's stone put on his plane) `script/msc/{flash,explosion,deathball,sleep}`.

## New kinds' sound fix v1 (`$S/new_kinds_sound_fix_v1.zip`): a second Hero had no sounds or voice

User: "players other than player 1 don't get sound effects or voice lines" (Hero, maybe Sephiroth). Cause (read and
run natively, docs/native-notes.md "Fighter sound banks: one bank an id"): nus3 refuses to load a bank whose BINF id
is already loaded (0x036774A4 -> 0x80000021); the player's bank handle stays empty and all his sounds and voices are
silent. Fix 71's costume banks (`snd_se_Brave_c01`-`_c03`, `_c05`-`_c07` and the same `snd_vc_Brave_cNN`) all kept
the main ids 2051 / 6059, so a second Hero in another costume (a ditto: the second takes costume 1) never got his
banks; the first Hero (main banks) played. The per-player loading and lookup code is the same for every kind and
player (run natively for kinds 0x45 / 0x42 / 0x41 / Robin / Zelda, players 0-3).
- **Banks:** the 12 costume banks with ids of their own (`tools/sound_bank_ids.py`: se 40409-40415, vc
  44473-44479, `_cNN` = 40408 / 44472 + NN); only the BINF id word changed. The main banks keep 2051 / 6059.
- **Executable:** `tools/sound_alias_cave.py` (cave 0x04BAE000; hook 0x03121FA8 for its call from the SoundModule
  set-up): kinds in ALIASES (Hero 0x45: 2051 / 6059, Sephiroth 0x42: 2018 / 6014) get the se / vc alias vanilla
  takes from fightermodelbanktable.mtb, so the costume banks play the main bank's rows. Built on exe_v45h (A) and
  exe_v46g (B).
- **Tests:** `tools/sound_alias_cave_test.py` (words; the set-up's registrations run natively: aliases set for
  0x45 / 0x42 only, Robin / Mario / 0x41 as unpatched; the bank finder 0x02C71898 finds the costume banks by the
  main ids, unpatched not; nus3's own load: main + old c01 -> refused, main + new c01 -> both load, a vanilla bank
  twice -> refused) on both executables; `sound_bank_ids.py --check`; port_check A6 (new) over the old banks
  (ERROR), the new banks on the plain exe (ERROR: no alias) and on the fixed exe (clean).
- **Still open:** with Robin in the match, Hero's main banks (Robin's ids) and the later player is silent (the same
  for Sephiroth and Zelda); fixing it means main banks of their own ids too, after checking the results screen's
  voice lookup. Diagnostic `tools/diag_sound_cave.py` (in the package as `diag/`) logs each player's banks.
- Changed: `fighter/brave/sound/snd_se_Brave_c0[1235-7].nus3bank`, `snd_vc_Brave_c0[1235-7].nus3bank`,
  `code/cross_f.rpx`.

## Ported sound ids v1 (`$S/ported_sound_ids_v1.zip`): his own sound bank ids

nus3 loads one bank an id (docs/native-notes.md "Fighter sound banks: one bank an id"); a port keeping its base's bank
ids silenced the later player with the base (or another port on those ids) in the match. Every bank of a new kind
now has its own id (`tools/sound_bank_ids.own_id`, `reference/port_sound_ids.json`), its rows keep the base's ids
and the executable (`tools/sound_alias_cave.py` v2) gives his banks those ids as aliases; nothing else changes
(soundlabeltable, scripts, MSC, sequences: the same).
- **Banks:** all 17 of his (se 46128, vc 46129, cheer 46130, Final Smash se_common 46131 / _c01 46153, se _cNN
  46136 + NN, vc _cNN 46144 + NN), from fix 71's (the Drive package) with only the id changed; v1's costume ids
  (40409 ... / 44473 ...) superseded. Aliases (Robin's): se 2051, vc 6059, cheer 6131, se_common 2052.
- Check: Hero vs Robin (both heard, either player first), Hero vs Hero, Final Smash next to Robin's.

## Low models v1 (`$S/lowmodels_v1.zip`, with Sephiroth's and Incineroar's): Ultimate's LOD in l00-l07

His l00-l07 were copies of c00-c07 (port_check M10): full detail in the off-screen magnifier and in 8-player Smash,
where Ultimate draws its lowest level of detail. Every Ultimate costume of his has one (`model/body/cNN/lod.xmb`:
`body_low`, `hand_L1_low` and low sword / shield / scabbard / hilt meshes; c01 / c05 also the cape's `Mantle_low`,
`mant_emblam_low`, `mant_shadow_low`). Now l00-l07 are that model:
- built on **his installed c00-c07** (`brave_smash4_current.zip`, the Drive upload, post fighters_texid_fix_v1:
  ids 0x40C5NNxx), copied into the build folder: `ultimate_port.py low-models brave` (the step rebuilds each costume
  with `ultimate_fighter.py model ... --lod-low --materials-from-c cNN`);
- the same skeleton / joint table as each installed cNN (model.vbn / model.jtb byte for byte, checked), its .nut,
  face / eyelid / eye packs, and **cNN's own materials** on the low polygons by Ultimate material label: today's
  converter makes his skin with two ramps and other specular / fresnel than his shipped build (one ramp, 0x40C5NN17),
  so the low build's own materials would have named pictures his .nut doesn't have;
- 5 - 20 % fewer triangles (c00 42021 -> 36390, c01 39932 -> 35691, c02 42706 -> 40037, c03 38814 -> 30898; c04-c07
  as c00-c03): Ultimate's own reduction.
- port_check brave over brave_smash4_current.zip + lowmodels_v1: M10 gone, the same 10 errors as without it (none of
  them model / texture ones: A3, A6, C1, E4, E5, E7, E8, S8, S9 of that Nov 13 package, fixed by later packages).
  Renders (bind pose, cNN beside lNN, c00 / c01): `scratchpad/lowmodels/render/brave_c00_c01.png`.

## Results panels v1 (`$S/results_panels_v1.zip`, every added fighter; over Byleth v17)

His loser panel on the results screen was empty: `param/ui/result_param.bin` frames each fighter's loser panel by model name (`brave`, the kind's folder name: the executable's kind-indexed name table) and had no entry for him, so the scene used "missing" (all 0: the camera on its target). Now an entry, from Robin's (the base):
- framing (APPROXIMATED, no Ultimate equivalent of the file): Robin's eye (3, 13.5, 8) / to (0, 15.5, 0) x 1.073 = eye (3.217, 14.478, 8.58), to (0, 16.623, 0) (MVP camera y 3.217): his head in j02lose (16.41) over Robin's in her J02Lose (15.30);
- win1 - 3 (APPROXIMATED: what the scene does at that frame isn't known, vanilla's are 80 - 100 % of each motion): 114 / 118 / 136: Robin's 140 / 140 / 163 x his win motions (135 / 131 / 138, the installed bodyresult = Ultimate's) over hers (166 / 156 / 166); her win4 (140) dropped: he has no fourth pose;
- his win cameras, which no package had: Ultimate's `camera/fighter/brave/c00/j02win1-3` (camera-SSBU) converted to `motion/camera/result/brave/1-3/camera_motion.omo` + `.vbn` (`ultimate_camera.py convert-dir`), where the result scene loads the winner's camera; the field of view isn't in the motion (the scene's own is used) and the format is Byleth v3's, not yet confirmed in game.
Built with `tools/result_param.py port` on Byleth v17's file (it keeps every vanilla entry and Byleth's byte for byte); every added kind's entry is in the one file. `port_check` R1 / R2: 0 errors over it. Not yet seen in game.

## Size (fighter_sizes_v1)

fighter_param (`tools/ultimate_stats.py` SIZE, from Ultimate's `fighter/common/param/fighter_param.prc`; until
fighter_sizes_v1 these were Robin's): 44 scale 1.0 -> 0.96 (Ultimate's `scale`: the model is Ultimate's skeleton 1:1, so the size
in game is this x the model), 45 shield 10.7 -> 10.384 (Ultimate's shield_radius x 0.88: APPROXIMATED, the median Smash 4 /
Ultimate ratio), 48 tumble hitbox 3.745 -> 3.6344 (= 45 x 0.35), 49 effect_scale 1.05 -> 0.95 and 185 freeze_size 8.6 -> 10 (Ultimate's
effect_scale / ice_radius). docs/ultimate-port-guide.md "Stats"; `port_check` P4. All five put back to his earlier values in fighter_params_v2 (below).

## Sizes back (fighter_params_v2, `$S/fighter_params_v2.zip`)

The user's call: Hero keeps the sizes he had before fighter_sizes_v1 (Robin's row's), not Ultimate's: 44 scale 0.96 ->
1.0, 45 shield 10.384 -> 10.7, 48 tumble hitbox 3.6344 -> 3.745, 49 effect_scale 0.95 -> 1.05, 185 freeze_size 10 -> 8.6.
His row is byte for byte the one before fighter_sizes_v1 (the user's 18a6b66e file, = Byleth v17's). Recorded in
`port.json` `"stats": {"size": {...}}`, which `tools/ultimate_stats.py` (the stats step and `sizes`) and `port_check` P4
take in place of Ultimate's (P4 INFO names them), so neither the pipeline nor the check puts Ultimate's back.

## Series: Dragon Quest (css_portraits_fix_v2)

User: "Yes, build the new executable for both series." Hero's series is Dragon Quest, id 0x2B (43), which the
executable gets from `tools/series_cave.py --add 0x2B:dragonquest` (with My Hero Academia 0x2C: the executable
101a3866, rebuilt by `tools/exe_chain.py` on Incineroar v5's c5f30431); extra_kinds `ui.series.brave.series`
"dragonquest". The rest, by `tools/add_series.py`: `ui_mark_db` row `[43, 1, 32, 0]`, `Mmen_MarkN_dragonquest`
"DRAGON QUEST" (en / fr / sp menu.msbt), and a stand-in results emblem (no Smash 4 model: the Smash Bros. emblem,
`--result-model`, texture 0x2803A031). The symbol, from Ultimate's `series_1_dragonquest` (ui-SSBU):

    python3 tools/logo_to_mark.py series_1_dragonquest.png --keep-light --speckle 0 --name dragonquest \
        --templates <install>/ui/replace/mark --out OUT --tex-id 0x2803A020

(`--keep-light`: Ultimate's symbol is white on transparency.) port_check U5 (new executable): series 43
(dragonquest).
