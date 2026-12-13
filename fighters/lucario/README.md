# Lucario (`lucario`, kind `0x1E`)

`lucario.c` is decompiled from the user's `lucario.mscsb` (sha1 `55bcaf53...`; mscdec, its strings put back as the
file has them, the universal mechanics' functions named: `rolloff_start_frame` ... `rolloff_hold_update`). Unchanged it
compiles back to the user's file byte for byte. Rebuild:

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/lucario/lucario.c -o build/lucario.mscsb

Trait **Normal** (`docs/character-traits.md`, `kirby_copy_trait()` in `fighters/kirby/kirby.c`). The user's script
already has the universal mechanics (roll-off with Hero's momentum, speed 2.2 / air x1.0, reverse tilts, tilts / down
smash / shield out of run). Mega Lucario (`0x3D`, his transformation): `fighters/lucariom/README.md`.

## Aura Charges: how the user's mod works

Read from his ACMD (`expression.bin` / `game.bin` of the user's mod) and MSC:

- **The count** is int `0x100000AC` = level x 10. Nothing else holds it.
- **The taunt** (`appealhir`, expression.bin) adds 10 at frame 65. At 100 (level
  10) it instead sets it to 0 at frame 1 and runs `Terminate_Instance` at frame 36: the kind switch to Mega Lucario
  (`lucariom`, "Level 11"). His Final Smash (`final`) also transforms.
- **Every move** tests it (`Int_Var_Compare >=` thresholds) for bigger / stronger versions. The level-4 branch also sets
  fighter_param values (`0x13000022` jumps +1, `0x300000B` run speed 2.0, `0x1300000C` jumpsquat 3). Left as they are.
- **Reset:** a KO sets the fighter up again, and with it every int: the count went to 0 at every stock. The switch to
  Mega Lucario is another object (his own WorkModule, 0x100000AC from 0), and the switch back at his KO is a new
  Lucario: nothing carried across.

## The changes (`lucario_aura_update()`, end of `lucario.c`, called at the end of `func_82`)

`func_82` is global14, run every frame (hitlag included) after the status shift (global4 the status, global8 1 on the
frame it changed). The aura block is a few small functions at the end of the file, all marked; the only line changed in
the original code is that call.

0. **His real level starts at 1 (v1.2, the user's choice).** At a match start (and after a training reset) the level is
   1 (0x100000AC 10), and nothing takes it below 1 (`aura_min()`; `aura_load()` lifts anything lower, an old kept 0
   included). The taunt is unchanged: 9 taunts take level 1 to 10, the 10th (at 10) transforms (11, MAX). Every move's
   ACMD therefore sees at least 10 (its level-1 version) from the start.
1. **Transform keeps the charges.** The level lives in `aura_level` and is written back to 0x100000AC (x 10) every
   frame, so the ACMD reads it as before. The taunt's +10 (0x100000AC = 10 x level + 10) raises it; the taunt at 10
   setting 0 makes it 11 (LVL MAX), kept through the switch: Mega Lucario reads 110. If he is still Lucario 20 frames
   out of the taunt (the transform was cut off) it goes back to 10.
2. **Tumble costs charges.** Entering DamageFly (`0x47`) or DamageFlyRoll (`0x48`) counts when he was not in hitstun 5
   frames before (`aura_hist` bit 4: a damage status `0x45`-`0x4B` with hitstun frames, int `0x1000003E`, left). Every
   3rd counted tumble: -1 level, not below 1 (v1.2; was 0). The count starts again every stock. **None at LVL MAX
   (Spirit Bomb v1.2, the user's request):** `aura_tumble()` returns before counting while the level is 11, so Mega
   Lucario (MAX until a KO, below) loses nothing to tumbles and comes back as Lucario (after the KO) with the count at
   0; below MAX tumbles cost as before. As Lucario, 11 lasts only through the taunt that transforms (a cut-off one goes
   back to 10 after 20 frames: a tumble in those frames isn't counted).
3. **Stock loss halves.** In Dead (`0xB1`) / Rebirth (`0xB2`): level / 2 **rounded down, then at least 1**
   (v1.2: 11 -> 5, 10 -> 5, 5 -> 2, 4 -> 2, 3 -> 1, 2 -> 1, 1 -> 1; v1 had 1 -> 0), the
   tumble count to 0, once per KO (a 10-frame countdown kept with the level, so Mega's Dead and Lucario's Rebirth, or a
   stale frame between, halve once). Mega Lucario ends only at the stock loss (the game's own respawn as Lucario;
   Spirit Bomb v1.2: his transformation timer no longer runs out, `fighters/lucariom/README.md`), so a KO as Mega gives
   Lucario at 5 (11 halved), the count 0, and tumbles cost again from there.
4. **HUD:** the damage panel shows the aura image and the level (below).

Settings: `aura_min()` 1, `aura_max()` 11, `aura_tumble_every()` 3, `aura_hitstun_mask()` 0x10 (5 frames ago).

### Where the level is kept: PLAYER_KEEP (new user variable 0x0F0003CF, the executable)

Neither a KO nor the kind switch keeps any MSC or ACMD value, so the level, the tumble count and the KO countdown are
kept by the executable: PLAYER_KEEP, a float per player (fighter manager entry), whatever form asks, kept through KOs
and the switch, emptied (0) by the game's clear-all (match start, match end or quit, rematch, training reset).
Encoding: `1 + level + 16 x tumbles + 64 x KO countdown` (0 = nothing kept; level 1 alone is 2; v1.2 unchanged, so a
kept 1 from v1, level 0, reads as level 1). `aura_load()` / `aura_save()` read and
write it (`WorkModuleF(0, 0x0f0003cf)` / `WorkModule(0, value, 0x0f0003cf)`) every frame. On the first frame it writes
2 (level 1; v1 wrote 1, level 0) if it reads 0 and reads it back: an executable without the cave reads 0 again, and then Lucario's own globals keep the
level (taunts, tumbles and the halving still work: the globals outlive a KO; Mega Lucario then starts at 0 and leaves
0x100000AC alone). Documented in Sm4shCommand (New_Var's help, examples 10 - 12) and `docs/acmd-extra-commands.md`.

## Executable (`tools/lucario_cave.py`, `tools/lucario_cave.c`)

Built on GigaMac v24's `cross_f.rpx` (sha1 `d23e83f5...`), the newest shipped executable: it carries Greninja's gkb20
cave byte for byte (and Mewtwo's panel hook, the clear-all chain, hv_var's variables), so one executable has every
feature. Region `lucario` `0x04C1A000`-`0x04C1B000` (`tools/exe_layout.py`; the text grown to it).

    python3 tools/lucario_cave.py --rpx d23e83f5.rpx --out args.txt
    python3 tools/rpx_patch.py d23e83f5.rpx cross_f.rpx $(cat args.txt)    -> sha1 87ba777c...

- hv_var's `hvv_zero` -> `lk_var_hook` (answers 0x3CF, hands the rest on to Giga Mac's `gf_var` 0x04C19010).
- the clear-all chain's last `b 0x02FB349C` (0x04BF49DC, Greninja's `gk_clear` tail) -> `lk_clear` -> 0x02FB349C.
- the damage panel update (InfoGadgetDmg vtable +0x3C): Mewtwo 0x04C10010 -> `lk_panel_hook` 0x04C1A078 -> Cementoss
  0x04BFC580 -> Greninja -> trait badge -> the game's.
- Every hooked word is asserted before it is replaced; the cave rebuilds over itself to the same words.

## Aura HUD (`tools/lucario_hud_flx.py`)

The light-blue aura image (`aura_blue_glow_v4.png`, 455 x 547, fitted into 80 x 100) with the level beside it, in the
damage panel, for Lucario and Mega Lucario (a panel that started as Lucario whose fighter is `0x1E` or `0x3D` now).
Level 1 - 10 as a number, **MAX** at 11 (LVL MAX). (Level 0's "0", drawn at 55% alpha, is in the files and the
executable still, but unused since v1.2: only a stale 0 before his MSC's first write could show it.) The panel reads his
`0x100000AC / 10` with WorkModule get_int (what the MSC writes every frame).

- `dmg.flx`: clip `lkaura_mc` (child `lknum_mc`, 12 frames: 1 - 11 levels 0 - 10, 12 "MAX") in every panel sprite 1 - 4,
  hidden (alpha 0) unless the executable shows it; texture slot 139 (`img-00139.nut`, BC3 256 x 256, id 0x2800FE34).
  Built over Mewtwo v1's dmg (`dmg.flx` sha1 `6db641fd...`, the newest shipped: Greninja's, the trait badge's and
  Cementoss's work in it), every other file unchanged.
- Number: white to ice blue, dark navy outline, sky-blue glow (the image's colours), the percent's heavy italic.
- v1.1 (the user's feedback: the text closer to the icon and lower, nearer its base): the number's left edge 8 units
  into the image's right margin (`NUM_GAP` -8, was +2) and its centre 14 below the image's centre (`NUM_Y`, was 4): its
  bottom near the figure's feet, MAX still clear of the percent in every panel layout. Only `dmg.flx` changes.

    python3 tools/lucario_hud_flx.py MEWTWO_V1_DMG_DIR aura_blue_glow_v4.png OUT_DIR

## Spirit Bomb (neutral special: XV2 skill 4, `004_GOK_GKD`)

Aura Sphere's statuses (0x152 Start, 0x157 Hold, 0x158 Max, 0x159 Shoot) and its auraball weapon (kind 0x53), with the
ball's flight rewritten in `weapons/auraball.c` (`sb_*`) and his side in `lucario.c` (`sb_charge`, `sb_brev_check`, the
end of the file). Package: `tools/lucario_spiritbomb_build.py` (with `_anim.py`, `_fx.py`); tests:
`tools/lucario_spiritbomb_test.py`; previews: `tools/lucario_spiritbomb_preview.py`.

- **Animations:** XV2's own (004's EAN, retargeted with `tools/lucario_spiritbomb_anim.py`, no fallback needed):
  SpecialNStart 18 frames (XV2 0-24), SpecialNHold 112 (24-184), SpecialNMax 110 (the 184-294 loop), SpecialNShoot 70
  (295-358, the release at frame 9 = XV2 309, the projectile's frame). Comparison sheets beside XV2's skeleton.
  v1.3: the right hand's fingers curl as XV2's in Start (a rotation track added where vanilla's motion has none), and
  the tail (`lucariopt2`) and swing helpers (`lucariosw1`, no XV2 counterpart) play vanilla's own motion stretched to
  the new length (looped in Max) instead of their rest pose.
- **Slower than Aura Sphere:** the start's 18 frames, the charge SB_SLOW 1.25x (112.5 frames to full, vanilla 90:
  the Hold motion's rate and int `0x10000083` from `sb_acc` every frame), the release at 9 (vanilla 6), 61 frames after.
- **Cancel / B-reverse:** Aura Sphere's own shield / dodge cancel, the charge kept (the next Hold goes on from it). The
  B-reverse: the stick held back (stick X along his facing below -0.5) in Start's first 4 frames turns him once, his
  air speed turned with him (the Supamario Core Breaker rule). No armour anywhere.
- **In his hand:** the ball grows (Aura Sphere's native size: `(lerp(1, 4, charge) x aura x 2.6 + 0.5) / 3.5`) with no
  hitbox (VAR_0 1: its ACMD block is empty).
- **Stages:** 5, by the charge: < 1/4 stage 1, 1/4 2, 1/2 3, 3/4 4, full 5. Five because the user asked for a lowest
  stage without tracking, a next one curving after half Smashville, a trend of earlier / faster curving, and a final one
  curving almost at once: with one stage a quarter of the charge each, the in-between curve distances fall evenly.

| stage | hits (final included) | speed (u/f, aura 1) | curves after (X from the release) | turn (u/f a frame) | lift a hit | small / final dmg (base) | final BKB / KBG (v1.4) | final hitstun |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 1.0 | never | - | 1.5 | 1.0 / 6 | 78 / 64 | the game's |
| 2 | 6 | 1.2 | 69.65 (0.5 Smashville) | 0.03 | 1.8 | 1.1 / 8.5 | 84 / 64 | x1.1 |
| 3 | 7 | 1.4 | 41.79 (0.3) | 0.06 | 2.5 | 1.2 / 11 | 90 / 65 | x1.25 |
| 4 | 8 | 1.6 | 20.90 (0.15) | 0.1 | 2.9 | 1.3 / 13.5 | 96 / 66 | x1.35 |
| 5 | 10 | 1.8 | 2.79 (0.02) | 0.2 | 3.5 | 1.4 / 17 | 104 / 66 | x1.5 |

  Smashville: `XVillage00.lvd` COL_00_Floor01, x -69.05 to 70.25 = 139.3 units. Tracking is vertical only (toward the
  nearest opponent's middle, its vertical speed up to 0.4 / 0.4 / 0.6 / 0.85 / 1.2 x its speed across).
- **Aura scaling, as Aura Sphere's:** damage x the native per-frame power (aura x 0.69, the auraball's vl p00: kept
  because the ball stays in status 1), the size from the shot's scale (charge and aura) x 1.15, the speed x (0.85 +
  0.15 x aura). At aura 1 the totals are 6.9 / 9.7 / 12.6 / 15.6 / 20.4%.
- **The hits:** thrown straight. A hit latches it (`sb_phase` 2): it stops, holds the fighter at its centre (feet 8
  under it, hitstun kept at least 14 every frame: the link at any percent / weight, ground or air), each small hit
  (Rehit 6, Hitbox_Hold 2: no knockback travel) lifting it. The final hit clears the hit log, 87 degrees, grows the ball
  and its hitbox x1.6 over 3 frames (made again each frame at the new scale), detaches, then the burst. Shielded: one
  small hit, a small pop, gone. Not reflectable, absorbable (an absorber removes it). A wall or 100 frames: fizzle.
  v1.3: it latches only on a fighter its hit struck (`sb_struck`: a damage status 0x45-0x4C or hitstun left, looked
  for `SB_PEND` 4 frames after the contact), so an invincible one is not lifted; solid ground, a wall or a ceiling
  in its way (`sb_terrain`: Line_Test's MSC variables, `LINE_TEST` 3 = world space, drop-through platforms left out;
  the segment to its next place plus half its radius) ends it as a shield does (VAR_0 5, Shot_L stopped), placed half
  its radius short of the hit point; platforms are passed.
- **Effects** (Lucario's bank 0x31E, `tools/lucario_spiritbomb_fx.py`, XV2's colours: the EMM tints, glare HDR):
  Gkd_Bas model + emp (the ball), Gkd_Bom + Gkd_Plm models + Gkd_Bom emp (the final hit), Gkd_Bom2 (burst / pop),
  Gkd_Aura + Gkd_Fire on his raised right hand while charging (EEPK effects 1, 2, 5, 6, 7). Ids `0x031E0020`-`0x29`.
  v1.3: XV2's own bone (b_R_Hand -> RHandN 0x14) and scales (0.5 / 0.6), started once in Start, ended at the shot and
  by his MSC whenever he leaves Start / Hold / Max (`sb_flag_update`: EffectModule 0x2723); Aura Sphere's full-charge
  ball (0x31E001F, SpecialNMax) removed for Lucario. v1.2 (replaced): the aura
  sits round his middle (Y 8 over bone 0, which is TransN at his feet; v1 had it at his feet, Gkd_Aura at 0.5: r 1-2
  units, "miniscule and in the floor"), Gkd_Aura x2 (its emitters reach ~4.6 units at 1: ~9) and Gkd_Fire x1
  (aura_01a ~10). Every ball block ends Aura Sphere's own look (0x31E0012 charge / 0x31E000F flight) first.
- **Sounds (v1.1):** XV2's own, `CAR_BTL_S004_GKD_SE.acb`'s three cues, put by `tools/lucario_spiritbomb_sound.py` into
  tones snd_se_Lucario already has and nothing plays: Special_N02 / N03 / N05 are 0.02 s silent placeholders (with
  N06 / N07 / L03 and others), their labels played by no ACMD (Lucario's, Mega Lucario's, Kirby's), MSC or sound
  sequence. The tones, labels and IDs stay: `sound/config/soundlabeltable.bin` is **not** changed (no clash with
  other sound mods); only `snd_se_Lucario.nus3bank` changes. Kirby's copy plays Lucario's own Aura Sphere tones
  (Special_N01, N01_S / M / L; the vanilla auraball's N04-N07 _S / _M / _L) from his body and the vanilla auraball
  scripts: those are kept, so the copy sounds as before.

  | ID (label, tone) | XV2 cue | where | when |
  |---|---|---|---|
  | `0x230060` Special_N02 (96) | BRD_S590_ENS_Charge (0.61 s) | SpecialNStart / AirNStart ACMD; the MSC (`sb_charge`, `sb_se_max`) | the charge's start; each stage up (the charge 1/4, 1/2, 3/4, full); every 36 frames held at full (Max) |
  | `0x230061` Special_N03 (97) | BRD_S590_ENS_Shot_L (1.8 s) | the ball's ACMD | the release (VAR_0 2); again at the final hit (stopped first); stopped at the pop / fizzle and when absorbed (the MSC) |
  | `0x230063` Special_N05 (8) | BRD_FR4_SP1_DBM_Shot_Short (0.98 s) | the ball's MSC (each hit) and ACMD | each small hit (`sb_loop`), the final hit, the shield pop, the fizzle |

  XV2's timings: its BAC plays Charge once (frame 100 of the gathering), its BSA's ball (entry 0) Shot_L at its start
  (the throw); Shot_Short is in neither (the hits'). Smash's charge has five stages, so Charge marks each, and the
  hold at full repeats it (XV2 has no charge loop; every sound here is a one-shot, so nothing keeps playing after the
  move ends, a cancel or a KO). Aura Sphere's charge loops (0x23005F at the start, 0x2300A1 / A2 / A3 in the Hold)
  are no longer played by Lucario's Spirit Bomb; the Hold keeps his voice (0x560002), SpecialNShoot its voices.
  Loudness matched to Aura Sphere's tones (loudness + the tone's volume): Charge -12.5 dB (the charge loops -13.8 /
  -12.6), Shot_L -8.6 (the releases N05_L / N07_L -7.8 / -7.9), Shot_Short -10.6 (N05_S / M -11.5 / -10.5); v1.3
  (the user: quieter startup and flight): Charge -18.5, Shot_L -14.6 (`SB_QUIETER` 6 dB); v1.4 (the user: "still
  loud by comparison to other sounds"): every tone 5 dB further (`V14_QUIETER`): Charge -23.5, Shot_L -19.6, Shot_Short
  -15.5, each peak under every Aura Sphere release's (v1.4 section below). The tone
  volume is kept at +1.5 dB at most (as Lucario's own): the rest is put in the samples, peaks limited to -0.5 dBFS.
  48 kHz mono DSP-ADPCM one-shots. `tools/lucario_spiritbomb_test.py` (with the install) checks that nothing else
  plays these IDs, every other tone is the install's, and Sm4shCommand's own sound code (Nus3Bank / Idsp /
  SoundLabelTable, v1.7.33+) reads the bank, rebuilds it byte for byte and resolves / decodes each ID.

      python3 -I tools/xv2acb.py extract CAR_BTL_S004_GKD_SE.acb HCA 0 1 2
      python3 -I tools/xv2acb.py extract CAR_BTL_U040_GKD_SE.acb HCA 0 1 2 3 4 5
      node tools/xv2acb_decode.mjs HCA_JS_DIR HCA WAV
      python3 -I tools/lucario_spiritbomb_sound.py WAV fighter/lucario fighter/lucariom OUT
- **Kirby's copy (v1.5, Kirby's package kirby_copies_v1):** Spirit Bomb, as Lucario's. Kirby's MSC (`kirby.c`
  `lsbk_*`) sets his VAR_30 in his copy's Start / Hold / Max / Shoot (as `sb_flag_update`) and VAR_29 to his charge +
  1, slows the charge 1.25 x, plays the Charge sound and the hand aura, B-reverse, no cancel window, Shoot's 9 + 61
  frames; `auraball.c` v1.5's `sb_find_owner` takes a Kirby (kind 8) with that flag as an owner as well as a Lucario,
  so the ball's whole Spirit Bomb (flight, stages, latch, final hit, burst, look, sounds) runs for him. Aura: no Aura
  Charges for Kirby (no taunt levels, no Mega); the ball's aura is the native one from Kirby's damage. Trait Normal.
  A Kirby without the flag (any other status) is never an owner: his vanilla Aura Sphere copy path (`func_48` / `52`
  / `59`, VAR_0 0) is what it was. Lucario's and Mega Lucario's files are unchanged but `auraball.mscsb`.
  `fighters/kirby/specials.md` "Lucario copy". (v1.4 - v1.3: the copy was Aura Sphere, unchanged.)
- **Whose ball (v1.2).** Lucario's MSC sets his VAR_30 (`SB_VAR_ON`) to 1 in the Start main (ground and air, before
  his ACMD's `GENERATE_ARTICLE` at frame 0) and every frame of Start / Hold / Max / Shoot (`sb_flag_update`, 0
  otherwise). The ball reads it through SLOTn_SHARED_6 (`0x0F000340 + 8 x slot + 6`) and takes the nearest Lucario
  with it set (or in one of those statuses), wherever he is; it asks again in its status 1 (the Hold) and status 2
  (the shot: a stored full charge goes Start -> Shoot, the ball 0 -> 2). Every fire path (tap, early release, partial,
  full, Max, a stored charge, ground / air, B-reversed) gives a Spirit Bomb, stage 1 at least.

### Spirit Bomb v1.4: the bugs and their causes

- **The ball "a round disk", "flat and blocky", an aura sphere "still displays behind the spirit bomb"** (the user's
  clip 2 of v1.3; Mega Lucario's in `fighters/lucariom/README.md`). Causes, from XV2's data against the converted
  models (`xv2_to_nud.game_preview`: a perspective game camera, both facings, the hitbox drawn):
  - the ball's model (Gkd_Bas) is two spheres under a TRS bone scaled 1 / 0.8 / 0.4 and turned by its animation:
    XV2 shows it as an EEPK AttachmentBone part, Smash draws the squashed ellipsoid, a disc from the side. Now
    `--uniform-scale TRS` (one scale on every axis, X's): round from every side;
  - "blocky": its textures are 256 x 128 (DXT5) / 128 x 64 (DXT1) stretched over a ball 2.2 - 5 units across,
    point-like at Smash's resolution: `--tex-upscale 4` (Lanczos, then a 0.6 x 4 blur: no blocks, no new detail);
  - "behind the spirit bomb": XV2's subtractive emitters (the 4circle / plasma / kira `_sub` sets of Gkd_Aura, Bas,
    Bom, Bom2, Crg, Fire) were converted as subtractive: Smash darkens the screen by the colour, so a light blue draws
    its complement, the purple shell round the ball. Now additive with the complement colour x 0.35
    (`lucario_spiritbomb_fx.py` SUB_AS_ADD); and the ball's vanilla Aura Sphere scripts (the auraball's own charge /
    shot looks, 0x31E0012 / 0x31E000F) only run for Kirby's copy (VAR_0 0), every Spirit Bomb phase ends them;
  - the explosion (Gkd_Bom: two flat domes and two rings) closed into spheres and turned to the camera
    (`--sphere`, `--billboard`); Gkd_Plm billboarded.
  Previews (side, both facings, from the front, from above: round at every frame, the hitbox's size): checked before
  the package. `tools/effect_ref_check.py` R12 squashed / R13 flat-mesh / R15 open-dome / R14 sub-blend report v1.3's
  12 (ERROR) and none on v1.4.
- **"Jumping or landing" still cancels the charge into anything and resets it ("likely from an Enable_Cancel").**
  No Enable_Cancel / Allow_Interrupt in any neutral special script (vanilla's, the user's mod's, ours), and vl group 1
  byte 2 (the cancel frame) of SpecialN[Air]Start / Hold / Max is 0 (Mega's same-valued Start ran its 238 frames in
  the user's v1.3 clip: 0 is "none"). The one route left to "anything" is Aura Sphere's own `CancelModule(0x2713)` ->
  `func_39` / `func_41` (every ground / air action) in Start / Hold / Max: **removed** from all three, so no window can
  open it, whatever opens one. The landing / take-off (`func_2273`, the motion changed with its frame carried over)
  now also re-applies Spirit Bomb's slowed rate: it kept Aura Sphere's, so the motion ended 1.25x early and Max came
  with the charge short (the charge then read as lower). Tests: jump / attack held with the window forced open, Start
  and Max likewise, a ground charge taking off and landing (never out of Hold, the charge going on, the rate kept).
  Root cause in game still not seen: if it happens again, the user's input and whether he was in Start or Hold.
- **"The final hit of each charge has too little hitstun":** v1.3's BKB 50 - 60 / KBG 70 - 80 at angle 87 left
  stages 1 - 2 under tumble at low percent (Marth at 0 %: KB 67 / 73). Nothing else cut it: the final hit's phase
  holds no one (`sb_hold_victim` only while latched), Hitbox_Hold is the small hits' (ID 0's next hitbox starts
  without it), the final hitbox's HitstunMul only adds. Now BKB 78 - 104, KBG 64 - 66 (Smash 4's formula, Marth,
  weight 90, the stage's small hits taken first, aura 1; hitstun = KB x 0.4 x HitstunMul, tumble at KB >= 80):

  | stage | dmg | angle | BKB / KBG v1.3 -> v1.4 | 0 %: KB, hitstun | 50 % | 100 % |
  |---|---|---|---|---|---|---|
  | 1 | 6 | 87 | 50 / 70 -> 78 / 64 | 66.7, 27 -> 93.3, 37 | 87.4, 35 -> 112.2, 45 | 108.0, 43 -> 131.0, 52 |
  | 2 | 8.5 | 87 | 52 / 72 -> 84 / 64 | 72.8, 32 -> 102.5, 45 | 100.6, 44 -> 127.2, 56 | 128.5, 57 -> 152.0, 67 |
  | 3 | 11 | 87 | 55 / 75 -> 90 / 65 | 81.6, 41 -> 113.0, 57 | 117.5, 59 -> 144.2, 72 | 153.4, 77 -> 175.3, 88 |
  | 4 | 13.5 | 87 | 58 / 78 -> 96 / 66 | 92.2, 50 -> 124.9, 68 | 136.7, 74 -> 162.6, 88 | 181.3, 98 -> 200.3, 108 |
  | 5 | 17 | 87 | 60 / 80 -> 104 / 66 | 107.6, 65 -> 143.2, 86 | 163.6, 98 -> 189.4, 114 | 219.6, 132 -> 235.6, 141 |

  Vanilla Aura Sphere's full charge (25 dmg, 47 degrees, BKB 35 / KBG 69): KB 81.7 / 150.4 / 219.0, hitstun 33 /
  60 / 88. Super Spirit Bomb's explosion (22.5 x aura, 84, BKB 70 / KBG 85): 133 at 0 % (53 frames), unchanged.
- **Sounds ("still loud by comparison to other sounds"):** v1.3's loudness was at or under Aura Sphere's tones, but
  its peaks reached +1.3 dB (samples at -0.5 dBFS and a +1.5 tone volume, Aura Sphere's loudest) and XV2's mixes are
  denser. Every tone 5 dB down (`V14_QUIETER`); loudness + volume / peak + volume, v1.3 -> v1.4: Charge 0x230060
  -18.5 / -5.9 -> -23.5 / -10.9; Shot_L 0x230061 -14.6 / -1.9 -> -19.6 / -6.9; Shot_Short 0x230063 -10.6 / +1.3 ->
  -15.5 / -1.8 (Aura Sphere: the charge loops -17.8 / -15.8 / -13.8 / -12.6, the releases -11.5 to -6.1, their peaks
  -1.5 to +1.5). Tested: every tone's loudness under the quietest release (N05_S -11.5) and its peak under every
  release's.

### Spirit Bomb v1.3: the bugs and their causes

- **"The spirit bomb's sphere displays as black."** XV2's VFX_MTN materials colour the texture as lerp(MatCol2,
  MatCol1, texture); `tools/xv2_to_nud.py` multiplied MatCol1 x MatCol2, and MatCol2 is 0 on Gkd_Bas / Bom / Plm:
  NU_effColorGain 0 on a normal-blend (src 5 / dst 1) material, drawn black (an additive one would draw nothing).
  Now `--matcol lerp` (the gain matched at the texture's alpha-weighted mean, exact for MatCol2 0), `--gain-cap 2.0`
  (Smash 4 hazes past ~2.5) and `--tex-exact` (each model's texture ids its own). `tools/effect_ref_check.py` R7-R11
  (textures in the model's nut, known blends / flags, no black normal-blend material, no texture-id clash): on
  v1 + v1.1 + v1.2 it reports the four black materials (R10); on v1.3 none.
- **"An effect lodged in Lucario's core."** v1.2's aura round his middle at 2 / 1, made in Start and again in Hold, and
  a following effect outlives its status (port_check E12): moved to his hand (above), made once, ended on every exit.
  The small chest glow at 0.3-0.5 s of the user's clip 2 is most likely vanilla Hold's flash (Graphic_Effect
  0x1000009 at bone 0), kept.
- **"A regular aura sphere displaying on full-charge":** vanilla SpecialNMax's External_Graphic 0x31E001F (ThrowN):
  removed from Lucario's Max; Kirby's copy has its own scripts.
- **Through walls and floors:** the flight only set its place, and the native wall flag (`GroundModule(0x2722)`)
  never sees floors: now the line test (above).
- **"Small hits lift invulnerable opponents":** the latch took the nearest fighter whenever `AttackModule(0x2726, 2)`
  reported a connection, which an invincible fighter gives too: now `sb_struck` (above).
- **"Jumping out of spirit bomb or landing with it while charging allows Lucario to cancel into anything and resets
  the charge": not reproduced; cause unconfirmed.** Read: vl group 1 byte 2 of SpecialN[Air]Start / Hold is 0 and their
  game scripts have no ENABLE_CANCEL, so Hold's `CancelModule(0x2713)` -> `func_39` / `func_41` never opens; its other
  exits are vanilla's (func_49 shield, func_62 air dodge, func_2267 rolls, the motion's end -> Max, release ->
  Shoot); the landing (`func_2273`) changes kinetics only. In the repo's MSC VM (tests below): a ground charge with
  every input held asks for no status but the rolls, an air charge landing stays in Hold with its charge, shield
  stores it, a hit leaves it. Hardening: the ball in his hand takes his charge every frame (his VAR_29 = charge + 1,
  `sb_tell_charge`; it counted its own from its creation, and the shot's stage is the ball's count), the aura ends on
  every exit. Needs the user's input / situation if it still happens.
- **"The animation seems a bit more stiff":** `tools/lucario_spiritbomb_anim.py`'s `to_omo` kept only the tracks the
  vanilla motion had: the vanilla Start has no rotation on RIndex1N / RMiddle1N / RRing1N, so XV2's finger curls were
  dropped (the hand flat and still), and the tail / swing helpers sat at rest in all four motions (vanilla's tail up
  to 80 degrees). Fixed (Animations, above). The body matches XV2 joint by joint (elbows, shoulders, knees, spine).
- **Sounds:** startup (Charge, 0x230060, tone volume +0.5 -> -5.5 dB) and flight (Shot_L, 0x230061, +1.5 -> -1.4 dB,
  its samples less raised: v1.1 had put +2.3 dB in them past the limiter) 6.0 dB quieter in loudness
  (`SB_QUIETER`); the hits unchanged.
- Mega Lucario's "never throws anything": `fighters/lucariom/README.md`.

### Spirit Bomb v1.2: the bugs and their causes

- **"Uses Aura Sphere's model and doesn't have its effects", "when released early the move uses Aura Sphere", "invisible
  or sometimes looks and acts like Aura Sphere".** v1 decided whose ball it was once, in its creation status, by Lucario
  being within 40 units of it and in Start (0x152). The vanilla ACMD makes the ball at Start's frame 0, before it is
  placed at his hand (it is at the world origin or where the last one was), so the test passed or failed by where he
  stood. A failure ran the whole vanilla weapon: Aura Sphere's charge look (0x31E0012), its native shot and flight
  (0x31E000F). Fixed by the VAR_30 flag (no distance), the retries, and every block ending Aura Sphere's look.
- **"Invisible but acts like Spirit Bomb" (full charge).** Each phase replayed motion 4; the motion change ends the
  previous block's effects (Terminate 1), and the flight block (VAR_0 2) had none of its own, so a ball that hit
  looked fine but its flight was invisible, and a stored full charge (status 0 -> 2) never showed it. Fixed: the phases
  play motions 4 and 5 in turn (the same blocks in both scripts) and every block makes its whole look.
- **"One of the effects is visible but miniscule and in the floor".** The charge aura at bone 0 (TransN: his feet) at
  0.5; now Y 8 and sized from the emitters' measured extents (above).
- Mega Lucario's "Super Spirit Bomb doesn't do anything": `fighters/lucariom/README.md`.
- **Unconfirmed / approximated:** the hit-check kinds of `AttackModule(0x2726)` (2 a hurtbox, 4 a shield, 16 an
  absorber); NoScale 0 sizing the hitbox with the ball's scale (as Mii Gunner's pillar); effects following the
  weapon's scale (as Aura Sphere's own); effect sizes and the models' turn (spheres, none baked) by eye; 5 ConeExtrude ray
  emitters not converted (no Smash 4 equivalent in the converter); the XV2 segments re-timed (start 0.75x, hold 0.7x,
  release 0.64x); the in-hand ball sits where the vanilla auraball is made (its link bone is the native one); whether
  the game cuts a weapon's sounds when it is removed (the final hit's Shot_L may stop with the burst, 24 frames on).

## Tests

- `tools/lucario_msc_test.py` (Spirit Bomb v1.2: 51 checks, 0 failures; Aura v1.2: 43): both built scripts run frame by frame in the repo's MSC VM:
  the start at 1, 9 taunts to 10 and the 10th to Mega, the transform (and a cut-off one), tumbles (the 5-frame rule,
  combos, DamageFlyRoll, the floor at 1, per stock), as Mega (down to 1), the halving and its floor (Dead / Rebirth,
  Mega -> Lucario, a stale frame, KOs at 1), the KO round trip through PLAYER_KEEP into a new object, a training
  reset, an old kept 0 (Mega: MAX), no executable. Spirit Bomb v1.2: no tumble cost at MAX (Lucario at 11, Mega 90
  tumbles, Mega forced to MAX whatever was kept), below MAX as before, Mega's timer (float 0x32) set every frame for
  10 minutes (36000 frames, hits included; not in Dead / Rebirth / 0x161), a KO as Mega -> Lucario at 5, count 0,
  then tumbles cost.
- `tools/lucario_cave_test.py MASTER.rpx PATCHED.rpx` (unicorn, v1.2: 46 / 0): the words, the chains, a rebuild,
  PLAYER_KEEP through the game's real user_entry (the level-1 write, a KO round trip, every encoding), the clear, the
  panel (shown / hidden / frame / alpha; level 1 frame 2 at full alpha).
- `tools/lucario_hud_test.py` (v1.2: 30 / 0): the clips, frames (level 1 "1" ... MAX), the number's place, texture,
  other files unchanged.
- `tools/lucario_spiritbomb_test.py PKG_DIR LUCARIO_DIR LUCARIOM_DIR KIRBY_DIR SOUNDLABELTABLE [--motions SHIPPED
  VANILLA]` (v1.4: 288 checks, 0 failures, with the install, the vanilla Kirby and Mega's pacs; 161 MSC-only. v1.4
  adds: no cancel window read in Start / Hold / Max even forced open, jump / attack held, a ground charge taking off
  and landing (never out of Hold, the charge going on, the slowed rate re-applied), the final hit's knockback on
  Marth at 0 % per stage (tumble, growing, at least Aura Sphere's full charge), every tone of both moves under Aura
  Sphere's (loudness under N05_S, peaks under every release's), Born at the new frame. v1.3: 281 / 157. v1.3
  adds: the harness's hit strikes the fighter it reaches (damage status, hitstun) unless invincible; invincible /
  intangible / late-status / normal latches; the SSB pull on an invincible fighter; a wall, the floor, tracking into
  the floor, a platform passed then the floor, flying along it (a stand-in stage answering the LINE_* variables);
  the ball taking his told charge; Hold's exits frame by frame (jump / any input, the cancel window, air -> land,
  land -> release, shield, a hit: the aura ended once); the aura's bone / sizes, made once, ended at both shots, no
  0x31E001F in Max; the bomb let go with 0x2719 and, with the game's anchored article modelled, reaching an opponent
  (v1.2's 0x2713 modelled too: never thrown, gone at 238); the right-hand finger curls (both forms) and the tail /
  helpers moving. v1.2: 245 checks with the v1 pacs; 132 MSC-only; v1.1
  161, v1 113). v1.2 adds: every fire path (the ball far from him, his status float stale, each status of the move, the retries at the Hold and the shot, tap / early / partial / full,
  B-reversed, Kirby near / far, two Lucarios), the phases alternating motions 4 / 5, every block ending Aura Sphere's
  look and making its own, motion 5's script = motion 4's, the aura's Y / sizes, Mega's count (238 frames on a
  14-frame motion, the bomb made / shot at 75 / 76, VAR_29 / VAR_30), the bomb following VAR_29, and the shipped
  pacs (names, 238 frames, every vanilla entry kept; motion 5's script is now one of the balls' sounds' users).
  Also: Spirit Bomb / Super Spirit Bomb (both balls run frame by frame, both fighters' functions, the
  built ACMD read back; listed in the move sections), and v1.1's sounds: the MSC's plays / stops (each small hit,
  the stage ups, Max every 36 frames, the contact, the removal's stops), the ACMD's, and the banks (above). Run with
  both the vanilla Kirby and the user's.
- v1.5 (kirby_copies_v1): `lucario_spiritbomb_test.py` (MSC only) 167 checks, 0 failures: adds the flagged Kirby as
  owner (near / far, with a Lucario, the flag off), and Kirby's code naming the Charge sound only in its charge
  helper; `lucario_msc_test.py` 0 failures; `auraball.mscsb` 0 stack problems, globals 43.
- `tools/msc_stack_check.py`: 0 stack problems; globals 77 of 128 (v1.4 and v1.3; lucariom 77, kirby 118; the
  auraballs 43 / 34).
- `tools/effect_ref_check.py lucario lucariom --vanilla VANILLA --install V1 V1.1 V1.2 V1.3 V1.4` (v1.4: 45 effect
  ids, 0 ERROR, 0 WARN; through v1.3: 12 ERROR, R12 squashed / R15 open-dome on the balls' models, and 20 WARN, R13 /
  R14 the subtractive emitters; vanilla Zero Suit Samus: R12 / R13 / R15 as WARN only, her models being vanilla).
  (v1.3: 45 effect ids,
  0 ERROR, 0 WARN; without V1.3: 4 ERROR R10, the black materials; vanilla alone 0 / 0). (v1.2: 45 effect ids, 0 ERROR,
  0 WARN; the same with v1 + v1.1 alone: the v1 bugs weren't wrong ids or paths): every effect id the ACMD names
  resolves in the bank the game loads (Lucario's, for Mega too), its set and model present.
  v1.1 adds `sb_se_t` and the Max status's (0x158) `func_2276` / `func_2277` two calls (`sb_se_t = 0`, `sb_se_max()`).
- Byte-identical rebuilds of lucario / lucariom / kirby, and the original scripts' functions unchanged but `func_82`.

## Unconfirmed (not tried in game)

- The 5-frame rule is applied literally: hitstun exactly 5 frames before blocks the count; hitstun only 1 - 4 frames
  before (a hit that tumbles him straight out of a short flinch) still counts. The frame order of the status shift and
  `func_82` (one frame either way) is read from the code, not seen.
- The kind switch's timing (Lucario's last frame, Mega's first) is covered by the countdown and the taunt check, not
  watched in game.
- The level-4 fighter_param bonuses (extra jump, run speed, jumpsquat) are the user's ACMD's: whether they follow the
  level down after a halving or a tumble cost is up to that ACMD (unchanged).
- A transform cut off (hit during the taunt at 10) falls back to 10 after 20 frames; Mega Lucario ending without a KO
  (none known) would also come back at 10.
- `0x4B` (a floor bounce) is not counted as a tumble.
- The HUD assumes Mewtwo v1's dmg is the installed one (the package's replaces it, with everything it had).
- v1.2: the start at 1 assumes nothing else in his ACMD expects 0x100000AC to be 0 at a stock's start (the moves' tests
  are `>=` thresholds: at 10 they give their level-1 versions from the start, the user's choice). The executable is
  unchanged (87ba777c): the panel would show a dimmed "0" only if it read his WorkModule before his MSC's first write
  of a new object (not seen in the tests, not checked in game).
