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

- Tumble: entering DamageFly / DamageFlyRoll when not in hitstun 5 frames before counts; every 3rd -1 level (11 -> 10:
  he stays Mega Lucario).
- Tumbles never take him below level 1 (v1.2: his real level starts at 1; 36 counted tumbles from 10 -> 1).
- KO: Dead / Rebirth halve the level once (11 -> 5); Mega Lucario ends there as before, Lucario respawns with it.
  (v1.2: halved rounded down, then at least 1.)
- Without the executable (PLAYER_KEEP reads 0) he leaves `0x100000AC` alone (nothing to carry it in).
- Tests: `tools/lucario_msc_test.py` (both scripts), `msc_stack_check` 0 problems, globals 72 of 128.

## Super Spirit Bomb (neutral special: XV2 skill 40, `040_GKG_GKD`)

His neutral special input starts it directly (SpecialNStart 0x152 is the whole move: no charge, no Hold / Max / Shoot;
he no longer has the regular Spirit Bomb). A charge stored as Lucario is **ignored** (left in its int, unused). Code:
`lucariom.c` (`ssb_*`, end of the file), the bomb `weapons/auraball.c` (kind 0x158, `ssb_*`); tests:
`tools/lucario_spiritbomb_test.py`; previews `tools/lucario_spiritbomb_preview.py`.

- **Animation:** 040's EAN retargeted at half its frames (238): the crouch to 39, the rise (75-135 in XV2) to 46 units
  by 72 (the animation's root height: `ssb_rise` keyframes, the root taken out of the motion and moved by his speeds),
  floating, the wind-up, the throw at 179 (XV2 358), 59 frames of follow-through (XV2 358-476), then Wait / Fall.
  He faces the nearest opponent (checked every 8 frames) until the throw. No armour (XV2 has invulnerability 0-400:
  not kept).
- **The bomb:** made at frame 75 (XV2's charge effect, 150), formed over him (XV2's spawn point (0, 7.5, 1.5) m x 5.04 =
  37.8 up, 7.56 ahead) growing 0.1 -> 1, no hitbox. Thrown at 179 at the nearest opponent (any direction), 1.25 a frame,
  homing on the nearest (re-picked when KO'd): each frame its velocity turns at most by a change equal to its speed
  (60 degrees a frame). Through walls, floors and platforms; kept 12 inside the blast zone (never removed there); 320
  frames of flight at most (XV2 BSA entry 0's life), then it explodes where it is.
- **Contact** (a hit or a shield): it stops there; 8 small hits 10 frames apart (Rehit 10, Hitbox_Hold 2, extra
  hitstun, SDI 0.1), each pulling the fighters it has hit toward its centre by 0.2, 0.3 ... 0.9 of the way, their
  hitstun kept at least 18 (shieldstun PUSH 1014: 14 frames) so they stay in it; then the explosion: 84 degrees
  (XV2 BDM 3: knockback Y 0.2, Z 0.02), KBG 85, BKB 70, 35.3 units (7 m, BSA entry 10). Shield damage 0 added (the
  small hits only their own 1.5%). Not reflectable, not absorbable.
- **Damage:** base 1.2 a small hit, 22.5 the explosion, x his aura power (vl p00 0.69 x his fixed aura 1.8 = 1.242):
  8 x 1.49 + 27.9 = 39.8%, the explosion 70% of it. XV2's BDM (30 a hit, 70 the explosion) gives the proportion.
- **Size:** 32.8 units (XV2 6.5 m x 5.04 units a metre, the effects' scale); speed 1.25 (between Spirit Bomb's stage
  speeds: XV2's 45 / 25 / 35 m/s are too fast at that scale for a homing bomb).
- **Cooldown:** 600 frames from the moment the last bomb is gone (it writes his VAR_31 through SLOTn_SHARED_7 when it is
  removed, whatever the reason), not from the throw. While a bomb is out (from his frame 74; a 900-frame failsafe) or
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
- **Unconfirmed / approximated:** the motion frame read from his slot (MOTION_FRAME) driving the throw; the rise by
  speeds set every frame; the bomb's effect sizes (the models' bind radius 21.8 scaled to 32.8) by eye; the
  `AttackModule(0x2726, 6)` contact test; his facing turn every 8 frames; four long emitters thinned to the
  converter's 800-particle buffer (rate 10 -> ~3) and 3 ConeExtrude emitters not converted.
