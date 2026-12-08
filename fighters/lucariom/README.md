# Mega Lucario (lucariom)

`lucariom.c` is decompiled from the user's `lucariom.mscsb` (mscdec) and rebuilt with (it now also has the universal
mechanics, `tools/universal_mechanics.py`, as the user's current file `51c220ef...` has them: unchanged it compiles back
to that file byte for byte):

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/lucariom/lucariom.c -o build/lucariom.mscsb

## Added: no permanent super armor, grabbable

The script itself has no Mega-specific armor or grab code: its module calls match a normal
fighter's (Meta Knight). So both come from outside the MSC (native code / the Final Smash state).
`megalucario_update()` (end of the file, called every frame from `func_74`):

- **Armor**: `DamageModule(0xB, 0, 0)` every frame. That's "set armor state" with W = 0, no
  armor (1 = super armor, 2 = knockback based, 3 = damage based; see
  `reference/msc-note-sheet/Complex_CMDs.csv`). It's skipped only in the smash attack statuses
  when the fighter has smash-charge armor (float `0x25` > 0), which `func_344` handles.
- **Grabs**: fighters in the Final Smash state can't be grabbed. While flag `0x20000007`
  ("Final Smash state enabled?") is on, it calls `BattleObject(0x26)` (disable Final Smash
  state, which Kirby's final uses to end it).
- Also every frame (second try, since the first left the armor): `DamageModule(0x11, 0)`
  (damage-based super armor threshold) and `DamageModule(0xA, 1.0)` (knockback taken x1).
  The first version did make Mega Lucario grabbable.
- Settings: `megalucario_no_armor()` and `megalucario_grabbable()` (1 = on, 0 = off).
- **Untested**: if the native armor isn't the armor state, the first part does nothing. If the
  flag doesn't mean what the notes say, the second part never runs. If disabling the Final
  Smash state also ends Mega Evolution, set `megalucario_grabbable()` to 0.

## Native (cross_f.rpx) test patch

The MSC resets didn't remove the armor or the grab immunity, so they come from the executable.
Test build: `build/transform_test/cross_f.rpx` = the usual build with the transform-fighter check
in the hit result builder `0x02704F44` disabled for Giga Bowser (`0x3A`), Giga Mac (`0x3C`) and
Mega Lucario (`0x3D`). Each `cmpwi r0, kind` becomes `cmpwi r0, 0x7FFF`. Wario-Man (`0x3B`) was
never in that check. See `docs/native-notes.md`.

    python3 tools/rpx_patch.py build/cave_fix_s4/cross_f.rpx build/cross_f.rpx $(python3 tools/starcopy_cave.py) 0x02704FC4=0x2C007FFF 0x02704FCC=0x2C007FFF 0x02704FD4=0x2C007FFF

(The first test only patched `0x02704FD4`, Mega Lucario.)

**Result:** the `0x02704F44` test patch didn't remove the armor or the grab immunity. Use the
normal `cross_f.rpx`. More notes are in `docs/native-notes.md` (DamageModule armor slots).

**Third try:** Mega Lucario comes from Lucario's Final Smash (the user's up-taunt code). The
Final Smash state is the likely source, so `megalucario_update()` now calls `BattleObject(0x26)`
(disable Final Smash state) every frame instead of only while flag `0x20000007` is on. Risk: it
may end the Mega Evolution early or affect its timer. If so, set `megalucario_grabbable()` to 0.

**Result of the third try:** the armor stays. Grabs weren't tested yet, so it's unknown whether
disabling the Final Smash state removed the grab immunity. The armor is native and outside what MSC can clear (see `docs/native-notes.md`,
"Armor check"). Diagnostic RPX: `build/armor_test/cross_f.rpx`.

**Armor fixed** natively with build A: `0x02C24CA8=0x60000000` in `cross_f.rpx` (`0x02E176A0`
alone wasn't enough; see `docs/native-notes.md`).
Grab immunity: still there with the Final Smash state disabled every frame; not found yet.

## Resolved

- Armor: native patch A (`0x02C24CA8=0x60000000`), confirmed.
- Grab immunity: native caves from `tools/transform_grab_cave.py` (fighter kinds 0x3A-0x3D
  are grabbable outside the special common statuses 0x139-0x151), confirmed for Mega Lucario.
  See `docs/native-notes.md`.

## Aura Charges (`megalucario_aura_update()`, end of the file, called at the end of `func_82`)

Lucario's aura level carries into Mega Lucario and back (`fighters/lucario/README.md`, "Aura Charges"): the same
functions as Lucario's (`aura_load` / `aura_save` / `aura_ko_update` / `aura_tumble_update`, marked), the level kept in
the executable's PLAYER_KEEP (user variable `0x0F0003CF`, one per player, shared by both forms). Every frame he writes
level x 10 to `0x100000AC` (110 at LVL MAX), so his ACMD and the damage panel read it.

- **Mega Lucario until a KO (Spirit Bomb v1.2, the user's request).** The executable's Mega Lucario specializer
  (vtable `0x100977D0`) counts his transformation down in instance float `0x32` (WorkModule +8 -> [0] +4, +0xC8): set
  at the transformation from his `fighter_param_vl` cat4 `0x04000001` (14 s), -1 a frame while flag `0x2000007C` is on
  (`0x027A2F28`), -(damage x `0x14000003`, 10) a hit (`0x027A3674`), the warning flash under `0x14000006` (120) frames
  (`0x027A2F90`, colour 0x25), and below 0 status `0x161`, the change back (`0x027A3058`-`0x027A30A0`). No executable
  change: `megalucario_keep_form()` (from `func_82`, every frame, slowed ones too) writes 100000 to it every frame but
  in Dead / Rebirth / 0x161, so it never runs out, never flashes. He changes back only through a KO (the game's own
  respawn as Lucario). `megalucario_forever()` 0 gives the game's timer back. The Final Smash's Mega (the user's
  up-taunt code makes him through it) lasts the same.
- **LVL MAX the whole time he is Mega:** while no KO is being counted his level is set to 11 and his tumble count to 0
  every frame (`megalucario_aura_update`), so the panel shows MAX and PLAYER_KEEP holds 12 (`1 + 11`, the encoding
  unchanged).
- Tumble: no cost at LVL MAX (Spirit Bomb v1.2: `aura_tumble()` returns at 11). Below MAX (Lucario) entering DamageFly /
  DamageFlyRoll when not in hitstun 5 frames before counts; every 3rd -1 level, never below 1.
- KO: Dead / Rebirth halve the level once (11 -> 5), the tumble count 0; Mega Lucario ends there as before, Lucario
  respawns with it, and his tumbles cost again. (v1.2: halved rounded down, then at least 1.)
- Training reset: the game re-creates Lucario (not Mega) and clears PLAYER_KEEP to 0: level 1, count 0 (Lucario's
  README); the Super Spirit Bomb cooldown is cleared too.
- Without the executable (PLAYER_KEEP reads 0) he leaves `0x100000AC` alone (nothing to carry it in).
- Tests: `tools/lucario_msc_test.py` (both scripts; v1.2: 10 minutes as Mega with the timer kept, 90 tumbles at MAX,
  a KO as Mega -> 5 then tumbles cost), `msc_stack_check` 0 problems, globals 77 of 128.

## Super Spirit Bomb (neutral special: XV2 skill 40, `040_GKG_GKD`)

His neutral special input starts it directly (SpecialNStart 0x152 is the whole move: no charge, no Hold / Max / Shoot;
he no longer has the regular Spirit Bomb). A charge stored as Lucario is **ignored** (left in its int, unused). Code:
`lucariom.c` (`ssb_*`, end of the file), the bomb `weapons/auraball.c` (kind 0x158, `ssb_*`); tests:
`tools/lucario_spiritbomb_test.py`; previews `tools/lucario_spiritbomb_preview.py`.

- **Animation:** 040's EAN retargeted into 238 frames (v1.4's timing: `lucario_spiritbomb_anim.py` SEGMENTS): the
  crouch (XV2 0-75) to 36 at x2, the rise (75-135) over 37-76 at x1.5 to 46 units (the animation's root height:
  `ssb_rise`, generated by `lucario_spiritbomb_anim.py rise lucariom`, the root taken out of the motion and moved by his
  speeds), floating (135-330, XV2's own static pose) to 150, the wind-up (330-358) at XV2's speed to 178, the throw at
  179 (XV2 358) and its swing / follow-through (358-394) at XV2's speed, settling (394-476) to 237, then Wait / Fall.
  v1.2: the move runs on its own count (`ssb_n`, 238 frames, then Wait / Fall), not the motion's end. He faces the nearest opponent (checked every 8 frames) until the throw. No armour (XV2 has invulnerability 0-400:
  not kept).
- **The bomb:** made at frame 75 (XV2's charge effect, 150; v1.2: by his MSC, `ArticleModule(0x2710, 0)`, let go at
  76 with `ArticleModule(0x2719, 0)` (v1.3; v1.2's `ArticleModule(0x2713, 0, 2)` never let go: below); his ACMD's game
  SpecialNStart is now empty), formed over him (XV2's spawn point (0, 7.5, 1.5) m x 5.04 =
  37.8 up, 7.56 ahead) growing 0.1 -> 1, no hitbox. Thrown at 179 at the nearest opponent (any direction), 1.25 a frame,
  homing on the nearest (re-picked when KO'd): each frame its velocity turns at most by a change equal to its speed
  (60 degrees a frame). Through walls, floors and platforms; kept 12 inside the blast zone (never removed there); 320
  frames of flight at most (XV2 BSA entry 0's life), then it explodes where it is.
- **Contact** (a hit or a shield): it stops there; 8 small hits 10 frames apart (Rehit 10, Hitbox_Hold 2, extra
  hitstun, SDI 0.1), each pulling the fighters it has hit toward its centre by 0.2, 0.3 ... 0.9 of the way, their
  hitstun kept at least 18 (shieldstun PUSH 1014: 14 frames) so they stay in it (v1.3: only fighters it struck,
  `ssb_struck`: a damage status or hitstun; an invincible one at the contact is never pulled); then the explosion: 84 degrees
  (XV2 BDM 3: knockback Y 0.2, Z 0.02), KBG 85, BKB 70, 35.3 units (7 m, BSA entry 10). Shield damage 0 added (the
  small hits only their own 1.5%). Not reflectable, not absorbable.
- **Damage:** base 1.2 a small hit, 22.5 the explosion, x his aura power (vl p00 0.69 x his fixed aura 1.8 = 1.242):
  8 x 1.49 + 27.9 = 39.8%, the explosion 70% of it. XV2's BDM (30 a hit, 70 the explosion) gives the proportion.
- **Size:** 32.8 units (XV2 6.5 m x 5.04 units a metre, the effects' scale); speed 1.25 (between Spirit Bomb's stage
  speeds: XV2's 45 / 25 / 35 m/s are too fast at that scale for a homing bomb).
- **Cooldown:** 600 frames from the moment the last bomb is gone (it writes his VAR_31 through SLOTn_SHARED_7 when it is
  removed, whatever the reason), not from the throw. While a bomb is out (from his frame 75; a 900-frame failsafe) or
  the cooldown runs, the input does nothing, ground or air (`ssb_ready` on both transitions). A KO (Dead) clears it; a
  training reset (PLAYER_KEEP read 0) clears it; a new Mega Lucario object starts without one. Spirit Bomb (Lucario)
  has none.
- **Effects** (Lucario's bank, which he draws from): Gkd_Cor model + Gkd_Bas + Gkd_Crg (forming), Gkd_Shot + Gkd_Bas2 +
  Gkd_Tail (flight), Gkd_Hit (each small hit), Gkd_End model + emp + EndPtcl (explosion), Gkd_Crg over his hands at
  75; ids `0x031E002A`-`0x3C`. The Goks_* sets are converted but unused (XV2's camera / body lines).
- **Sounds (v1.1):** XV2's own, `CAR_BTL_U040_GKD_SE.acb`'s six cues, in his own bank `snd_se_LucarioM` (row
  0x867: his auraball's vanilla sounds are on it too), in tones it already has and nothing plays (Special_N02 / N03 /
  N05 / N06 / N07 / L03: 0.02 s silent placeholders; Kirby has no copy of him). Labels, IDs and
  `sound/config/soundlabeltable.bin` unchanged; only `snd_se_LucarioM.nus3bank` changes
  (`tools/lucario_spiritbomb_sound.py`; see Lucario's README for the commands and the checks).

  | ID (label, tone) | XV2 cue | XV2's timing | here |
  |---|---|---|---|
  | `0x8670035` Special_N02 (96) | Kidame (2.2 s) | BAC skill SE cue 0, frame 0 | SpecialNStart frame 0 (transient) |
  | `0x8670036` Special_N03 (97) | Jump (1.6 s) | cue 1, 80 | frame 40 (transient) |
  | `0x8670008` Special_N05 (8) | Act (1.07 s) | cue 2, 150 | frame 75 (transient, with his voice 0x91F0002 at the bomb); each later small hit (VAR_0 12, ACMD) and the contact (`ssb_contact`, MSC) |
  | `0x8670009` Special_N06 (9) | Born (4.5 s) | cue 3, 166 | the bomb's frame 7 (his 83: it is made at 75, in its script from 76) |
  | `0x867000A` Special_N07 (10) | Fire (12.6 s, kept 7.5 s, faded over the last 0.5) | BSA entry 0 (the bomb), its start | the throw (VAR_0 8) |
  | `0x867000D` Special_L03 (13) | End (3 s) | BSA entry 10 (the explosion): Fire stopped at 59, End at 60 | the explosion (VAR_0 9): Fire and Born stopped, then End |

  XV2's BAC frames x 0.5, as the animation. The body's (Kidame / Jump / Act) are transient: they end with the move (a
  hit, a KO). Fire and Born (the bomb's, past the move's end) are stopped at the explosion and the fizzle (the ACMD)
  and at the bomb's removal (`ssb_remove`, the MSC), and Fire is cut to 7.5 s (the flight is at most 320 frames and
  the contact 80: 6.7 s) so a leftover ends by itself. Aura Sphere's charge loop (0x8670034, itself a silent
  placeholder in his bank) is no longer in SpecialNStart / SpecialAirNStart. Loudness (loudness + tone volume, the
  volume +1.5 dB at most, the rest in the samples, limited to -0.5 dBFS): Kidame -12.0 dB, Jump / Act -11.1, Born /
  Fire -10.1, End -8.2 (Aura Sphere's: charge loops -13.8 / -12.6, releases -7.8 / -7.9, the biggest N06_L -6.1).
  Unconfirmed: whether the game cuts a removed weapon's sounds (End may stop with the bomb, 44 frames after it starts).
- **Super Spirit Bomb v1.4: "displays as a disk instead of a large round sphere", "most of the effects don't show
  correctly"; "no toss animation and the rise is still stiff"; "more quiet".**
  - **The disc (the real cause):** XV2's bomb models (Gkd_Cor / Shot / End / Hit) are open domes, one half of a ball
    (AABB y -0.76 .. 4, x / z +-4.25), squashed by their bones (Gkd_Cor -> TRS rot X -90 -> ALL scale Y 0.312 -> 0.15 ->
    Cor rot X -7.73, scale up to 1.79 / 8.96 / 1.79), shown as a ball by XV2's EEPK parts facing the camera
    (Orientation 3: Camera, every SSB EMO part). Smash 4 drew the squashed dome in the world: from the game camera a
    flat disc or a sliver; the Shot layer, a separate model, drifted apart from Cor (the clip's layer travelling on its
    own); the additive fill over Smash's HDR a flat white sheet (no texture detail: XV2's T2_VFX_MTN mixes two
    samplers of its texture, s2x1 and s3x3, scrolled, and only one was converted). Now (`lucario_spiritbomb_fx.py`
    MODEL_OPTS -> `xv2_to_nud.py`): `--sphere` (each dome mirrored shut at its rim, radial normals, each half at 0.5
    alpha), `--uniform-scale ALL,Cor` (one scale), `--billboard Gkd_Cor` (the root bone renamed `Gkd_Cor_BILLBOARD_`:
    the game turns it to the camera, the OMO's hash kept), `--bake-t2` (the two samplers' product baked into a
    texture, its scroll kept), `--fade Cor=0,0.7` (angle fade: the rim, not a hard edge) and `--gain-cap 1.6` (not
    overexposed). The hand sprites (Gkd_Bas / Bas2) followed nothing (follow type 1) and were left at his hand when
    the bomb flew: follow type 0. Radius at size 1: Cor / Shot 38.9, End 46.2, Hit 46.6, scaled to the hitbox
    (`SSB_R` 32.76, the blast 35.28). Game-camera previews (straight and turned 30 / 20 degrees, both facings, from the
    front and above), round at every frame, the hitbox circle on its edge.
  - **Every SSB effect against XV2's** (the EEPK / EMP / EMM / EMB): the charge (Gkd_Crg, the hands' aura at 75:
    draws, its colours / lerp as v1.3, the light EMA not converted); the gathering particles (Gkd_Bas / Bas2: their
    emitters' follow fixed, above); the core and its layers (Cor / Shot: above); the flight trail (Gkd_Tail.emp:
    alpha-blended stars / dots emitted where the bomb is and left there, follow type 1: a trail); the multi-hits (Gkd_Hit, billboarded sphere, 1.2 x
    the hitbox); the drag / speed lines (Goks_BKLine* / CameraLine / Wav / Fire: converted as XV2's, not changed in
    v1.4 and not re-checked one by one in game); the explosion (Gkd_End model, billboarded sphere; Gkd_End.emp: its
    pillar is XV2's own design, Ring_h / Ring_v_up / Ring_v_down and the Aura columns, the same emitters and timing,
    so the column matches XV2; its two subtractive Aura_sub emitters now additive with the complement colour). Still
    approximated: XV2's IncidencePower / GlareCol rim light (the angle fade stands in), 4 long emitters thinned to
    the converter's 800-particle buffer, 3 ConeExtrude emitters not converted.
  - **"No toss animation":** XV2's EAN has one animation (GKG_ULT_GKD_C, 477 frames; BAC entries 0 and 1 both play it
    0-476); the projectile is at 358 and the arms swing forward and down over 356-372 (the hands 0.85 m forward, then
    down to the pelvis, the body folding forward). v1 - v1.3 played everything at x2: the swing lasted 8 frames (the
    hands forward and back in 0.13 s, unreadable at the game's zoom). The 238 frames never ended before the throw
    (179; the MSC counts its own `ssb_n` and lets the bomb go at 179 = the motion's frame 179). Now the wind-up and
    the throw play at XV2's own speed: the hands from behind his head (frame 172) over it (182), forward (186: 6.7
    ahead), down (190 - 194), the bomb released at 179 as the swing starts, as XV2's projectile at 358.
  - **"The rise is still stiff":** bone by bone over 35 - 80 (`lucario_spiritbomb_anim.py`'s retarget against
    XV2's skeleton at the same source frame): every mapped bone follows XV2's world-space turn (the knee / elbow
    differences are constant, Lucario's rest pose: knees 47 degrees more bent, elbows 14; hips within 15, spine
    within 24 at the most bent frame); a key every frame, interpolated; no track dropped (Mega's vanilla motions have
    only the 26 core bones, all retargeted; no tail / ears / helpers in any of his 307); the motion plays at rate 1 (the
    MSC sets no rate), never frozen. What made it stiff: XV2's 60-frame rise squeezed into 30 (a jump, then a 98-frame
    static float), the crouch's floor offset let go linearly in 4 frames at the take-off (a pop), and the MSC's rise
    starting at 2.9 units a frame. Now the rise at x1.5 (40 frames, 1.85 a frame at the start, easing out by 84),
    the floor offset let go over 8 frames (smoothstep), the static float shorter (74 frames).
  - **Sounds:** every tone 5 dB down (`V14_QUIETER`; End 6.3 so its peak is under every Aura Sphere release's):
    loudness + volume / peak + volume, v1.3 -> v1.4: Kidame 0x8670035 -18.0 / -4.7 -> -23.0 / -9.7; Jump 0x8670036
    -11.1 / +1.1 -> -16.0 / -3.2; Act 0x8670008 -11.1 / +1.0 -> -16.0 / -3.0; Born 0x8670009 -10.1 / +1.0 -> -15.0 /
    -3.1; Fire 0x867000A -16.0 / -2.6 -> -21.0 / -7.6; End 0x867000D -8.2 / +1.0 -> -14.5 / -1.8 (Aura Sphere's:
    the releases -11.5 to -6.1, peaks -1.5 to +1.5). Born now at the bomb's frame 13 (his 89: XV2 166 in the new
    timing).
  - Unconfirmed in game: the billboard bone's turn on these models (vanilla effect models use it by name; the
    converted ones are checked in the previews, not in Cemu), the new timing's feel.
- **Super Spirit Bomb v1.3: "never throws anything and the effect is odd".** The bomb is an anchored article (the game
  puts it at his hand every frame and removes it with him); v1.2 "shot" it with `ArticleModule(0x2713, 0, 2)`, a
  status request that does not release it, so it stayed at his hand and went with the move's end (the user's clip:
  gone at 4.75-4.8 s, frame 238; DK 0%). The release is op `0x2719` (what ACMD `Set_ExAnchored_Article_Action` and
  Greninja's vanilla MSC `ArticleModule(0x2719, 0)` use). The tests now model the anchored article
  (`ssb_coupled_tests`: v1.2's call reproduces the bug, v1.3's reaches an opponent 200 ahead). The look: the same
  colour bug as Spirit Bomb's sphere (Lucario's README), the models drawn at `SSB_R / 21.8` (a guessed bind radius;
  their meshes are 63.3 / 63.4 / 52.7 / 71.0) so about 3x the hitbox, and off-centre (XV2's TopN keys put the mesh
  ~25 units from the effect's origin). Now each sized `r / its measured mesh radius` (Cor / Shot SSB_R 32.8, Hit
  1.2 x SSB_R, End SSB_BLAST_R 35.3) and recentred (`lucario_spiritbomb_fx.py recentre`: TopN minus the biggest
  mesh's centre). The float is the move's (TransN 0 in every frame; `ssb_rise` from XV2's root), not root motion.
  Timings in the clip against the count: start 0.80 s, the rise (39) 1.45, the bomb (75) 2.05, the throw (179)
  3.78, the end (238) 4.77 s: 60 fps, his 238-frame animation (the crouch and rise show). Stiffness: the right hand's
  fingers had no rotation track (vanilla's Start has none; XV2's curls dropped): added (Lucario's README).
  Sounds (the user: quieter startup and flight): Kidame (0x8670035, tone volume +1.5 -> -4.2 dB) and Fire
  (0x867000A, +1.5 -> -2.1 dB) 6.0 dB quieter in loudness (their samples less raised); Jump, Act, Born, End unchanged.
- **Super Spirit Bomb v1.2: "doesn't do anything, just switches to an animation that stops instantly"** (the user:
  a short Aura Sphere start, then standing). His MSC's status ran (vanilla would have charged or fired an Aura
  Sphere), but the animation the game played was the 14-frame vanilla `SpecialNStart`, and v1 ended the status at the
  motion's end (`MotionModule(0x2712)`): frame 14, long before his ACMD's frame-75 `GENERATE_ARTICLE`, so no bomb. The
  bomb also took the throw from his motion frame (MOTION_FRAME), which stops at the end of a short motion. Fixed
  without depending on the animation: the status counts its own 238 frames (`ssb_n`), the MSC makes the bomb at 75 and
  shoots it at 76, and the bomb follows his VAR_29 (the count, SLOTn_SHARED_5) and VAR_30 (1 in the move, cleared out
  of it: the bomb fizzles), found wherever it is made (no distance test). His SpecialNStart has no cancel window
  (vl group 1 byte 2 is 0, no Allow_Interrupt), so nothing ends it before 238 but a hit or a KO.
  Each of the bomb's phases is another motion (4 / 5 in turn) so its look is made again (v1: its ball vanished at the
  second small hit).
  **Still open: why the 14-frame animation.** The shipped pacs are right (`lucario_spiritbomb_test.py --motions`: main /
  lhand / rhand hold `FitLucarioBodyMainD00SpecialNStart.omo` etc. at 238 frames, every vanilla entry kept, the names
  the RPX's kind 0x3D motion table keys). But Mega Lucario's animations have **Lucario's file names** (all 307 of his
  main.pac's are `FitLucarioBody...`, the same hashes in both kinds' tables), so the likeliest cause is the game
  resolving his `SpecialNStart` to the already-loaded Lucario one by name (Lucario's own is 14 frames in vanilla, 18
  in Spirit Bomb v1); not confirmed in the executable. In game: if he crouches and rises with his arms up, his pac is
  used; if he holds Aura Sphere's start pose while he rises, it isn't (the move works either way: his effect at 75
  and his Jump / Act sounds at 40 / 75 are on his motion's frames, so those would be missing then).
- **Unconfirmed / approximated:** his move's frame (VAR_29) read from his slot driving the throw; the rise by
  speeds set every frame; the bomb's effect sizes (the models' bind radius 21.8 scaled to 32.8) by eye; the
  `AttackModule(0x2726, 6)` contact test; his facing turn every 8 frames; four long emitters thinned to the
  converter's 800-particle buffer (rate 10 -> ~3) and 3 ConeExtrude emitters not converted.
