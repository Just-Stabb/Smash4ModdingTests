# Giga Mac (littlemacg)

Kind `0x3C` (vanilla: only Little Mac's Final Smash). Trait: **Juggernaut** (`docs/character-traits.md`; Kirby's copy
of him needs an executable change, below). GigaMac_playable_v1 makes him a normal fighter in data: the victory crash
fixed, every animation a fighter needs, the results screen's panel and cameras. The character select screen needs an
executable change (not built yet, below).

## MSC

`littlemacg.c` is decompiled from the user's `littlemacg.mscsb` (mscdec; it rebuilds byte for byte to the user's Oct
file, 313,296 bytes, which already had `gigamac_update`), with the universal mechanics added by
`tools/universal_mechanics.py` (reverse tilts, tilts / down smash / shield out of run, roll-off: default speed 2.2,
`rolloff_air_speed_mult()` 1.0). Build:

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/littlemacg/littlemacg.c -o build/littlemacg.mscsb

(v1: 315,296 bytes, sha1 `5acc406560783fec6b8c4abffc3782e355001f84`; `msc_stack_check` 0 of 2342; `rolloff_hold_test`
as Hero's.)

### No permanent super armor, grabbable

`gigamac_update()` (end of the file, called every frame from `func_74`, the line-system hook) is the same as Mega
Lucario's `megalucario_update()` (see `fighters/lucariom/README.md`):
- armor state none (`DamageModule(0xB, 0, 0)`), damage-based armor threshold 0 (`DamageModule(0x11, 0)`) and
  knockback taken x1 (`DamageModule(0xA, 1.0)`) every frame, except during a smash attack's charge armor;
- `BattleObject(0x26)` (disable Final Smash state) every frame.

Settings: `gigamac_no_armor()` and `gigamac_grabbable()` (1 = on, 0 = off).

The executable side is in every exe of the chain (ui10, gkb21, mw1, cem18; `docs/native-notes.md` "Armor check" /
"Grab-immunity fix test"): patch A (`0x02C24CA8` = nop: the no-reaction check `0x02C24C88` ignores the transformation's
byte, DamageModule `+0x35`; the check never reads the kind, so it covers him) and `tools/transform_grab_cave.py` (kinds
`0x3A`-`0x3D`, his `0x3C` included, catchable outside statuses `0x139`-`0x151`). Confirmed in game for Mega Lucario
only. `tools/gigamac_native_test.py RPX [littlemacg.mscsb]` runs both caves / the check in unicorn for kind `0x3C`
(with the original words put back to show the old result) and the MSC's per-frame hook in the interpreter: 0 failed on
all six exes in `xfchk/re` and on the user's own and v1's MSC.

Kind `0x3C` checks found in the fighter / damage code (every compare with `0x3A`-`0x3D`, `0x02C1`-`0x02F2`): none on
the damage reaction path (`0x02C22EF0` calls the check, then the owner's callback vt `+0x14C`; neither tests the kind).
The ones there: `0x02E19E98` / `0x02E1A86C` (Giga Bowser and Giga Mac skip three item states, ids `0x5E` / `0x62` /
`0x63`, of module `+0x74E4`), `0x02E1BA34` (the same two in the KO / rebirth code), `0x02E1B3DC` (the transformation
timer), `0x02E45670` (the transformation pairs), `0x02C47DA4` (Shulk, Giga Bowser, Giga Mac: a per-kind value).

**Why it still looked like armor:** he had no damage, capture, thrown, down, passive, dizzy, sleep, slip or item
animations at all (below), so a hit or a grab played nothing on him.

Mega Lucario / Giga Bowser: the same patch A and grab cave cover them (kinds `0x3D` / `0x3A`). Mega Lucario has his own
animations (and his MSC fix, confirmed); Giga Bowser has no bodyresult either (his win would crash the same way) and
the same item-state exceptions; not changed here.

## Animations: Little Mac's, retargeted (`tools/gigamac_motions.py`)

His motion table (in the executable) has every common slot, named `FitLittlemacGBody<Part><Name>`, but his packs hold
only the transformation's: 163 / 151 / 151 animations in main / lhand / rhand against Little Mac's 310 / 298 / 298,
and no `motion/bodyresult` or `motion/bodyentry`. Added from Little Mac's vanilla packs (`fighter/littlemac/motion/`):
- body: 147 animations a part: A00 item waits, A05 SquatWaitItem, A06 steps, E02 / E03 capture (being grabbed:
  pulled, wait, damage, cut, jump), F00 damage, F01 air damage / fly / roll / top, F02 DamageElec, F03 / F04 down
  (bound, wait, damage, stand, attack, roll, eat, spot), F05 passive (tech, ceiling, wall, wall jump), F06 FuraFura
  (dizzy), F07 FuraSleep, F08 Swallowed, F09 CameraHit, G03 slip, H00-H16 items (light / heavy get / throw, swings,
  hammer, screw attack, dragoon, mushrooms, legs, shoot, scope, assist, gekikara, grass pull, Genesis);
- bodyresult (new): J02Win1-3, J02Win1-3Wait, J02Lose; bodyentry (new): J00EntryR / L.

The retarget is what Nintendo did for the motions Giga Mac shares with Little Mac (`gigamac_motions.py check`: 145
of them have the same length): the skeletons have the same bones (names and hashes; Giga Mac's 5 extra `HLP_` helper
bones no animation drives) with other lengths and a few bind rotations 1.5-8 deg apart.
- rotations: Little Mac's (Nintendo's: median 0 deg on 33 of 40 bones), except `LShoulderN` / `RShoulderN`, turned by
  a constant ~9.9 deg (fitted on those motions: rotation' = offset x rotation; median error 10.15 -> 0.34 deg). The
  leg bones (LegJ / KneeJ / FootJ) Nintendo adjusted by hand (median 5-10 deg); no constant offset fits (2-4 deg
  offsets don't halve the error), so they are copied;
- positions: TransN, RotN, HipN and ThrowN x k = 1.2782 (RotN's bind height 10.647 / 8.330), every other bone at Giga
  Mac's own offset plus Little Mac's animated offset x k: median error 0.000 on every bone (BustN / ShoulderN 0.01-0.02).
- feet: the lowest foot / toe in the sampled new animations 0.09-0.8 above the floor (his own Wait1 0.17; Little Mac's Wait1
  retargeted 0.27-0.57: the hand-tuned legs). Renders of 15 of them on his model: GigaMac_playable_v1's
  `preview_new_animations.png` (`tools/nud_preview.py`).

    python3 tools/gigamac_motions.py check VANILLA/fighter/littlemac VANILLA/fighter/littlemacg
    python3 tools/gigamac_motions.py build VANILLA/fighter/littlemac VANILLA/fighter/littlemacg OUT/fighter/littlemacg

Win1 is Little Mac's sparring pose with Doc Louis (an article only Little Mac's results load): Giga Mac punches the air.

## Scripts (`tools/gigamac_acmd.py`)

For each motion slot whose animation was added (by the hashes in the executable's motion table, kind `0x3C`), the
script Giga Mac's `motion.mtable` names for the slot, from Little Mac's game / effect / sound / expression when Giga
Mac's has none (the user's littlemacg ACMD is vanilla): 59 scripts (expression 33: SLOPE / Rumble / Item_Visibility;
game 5: DownBoundU / D, DownAttackU / D, SlipAttack; sound 19; effect 2: EntryR / L, which have all three). Changes:
- the get-up and trip attacks' hitboxes: X / Y / Z / size / X2 / Y2 / Z2 x k (the animation is k bigger);
- Little Mac's voice (bank `0x76E`, never in Giga Mac's sound.bin: FuraFura `0x76E0015`, FuraSleepEnd `0x76E0028`,
  HeavyGet `0x76E0017`) left out; his shared effect bank `0x763` kept (his own scripts use it);
- the entry's expression without Little Mac's entry article / hoodie (`Model_Changer`, `Article_Visibility`, the body
  hidden until frame 71): only the cursor / name tag hiding and the frames.
Then `tools/rolloff_acmd.py game.bin game.bin --plain --add 2.2 EscapeF EscapeB` (EscapeB created). Every file
round-trips (load / encode byte for byte). New names: `ModAnimNames.txt` "Giga Mac (littlemacg)".

    python3 tools/gigamac_acmd.py VANILLA/fighter/littlemac VANILLA/fighter/littlemacg USER/littlemacg/script/animcmd/body RPX OUT/script/animcmd/body

## Results screen

- **The crash (proven from the files):** the result scene's `change_demo_motion_win` (`0x030CB97C`) plays motion
  kinds `0x1AD` / `0x1AF` / `0x1B1` (Win1-3, then their waits) for the winner and `0x1B3` (Lose) for the losers, by
  the kind's motion table (kind `0x3C`'s names FitLittlemacGBodyMainJ02Win1 ...: hashes `mtable.motion_table`); its
  pack loader (`0x030C1BBC` through `0x030EF14C`, paths from `0x030BB18C`, type 2 = `motion/bodyresult/`) finds no
  `fighter/littlemacg/motion/bodyresult` in vanilla or the user's data. Giga Bowser (`koopag`) is the only other kind
  without one. Now `port_check` R3 (`port_check.py --results NAME PKG ... [--rpx RPX]`, any fighter, a vanilla kind too).
- **Loser panel:** `param/ui/result_param.bin` had no "littlemacg" (the panel empty, `port_check` R2). Built on the
  newest shipped file (Cementoss's, 69 entries): `tools/result_param.py port ... littlemacg --like littlemac`: Little
  Mac's framing x 1.5826 (head height in the lose poses 22.66 / 14.32), win frames 180 (Little Mac's; his poses are
  Little Mac's lengths, 303 / 300 / 299).
- **Win cameras:** `motion/camera/result/littlemacg/1-3/`: Ultimate's Little Mac `j02win1-3` (Ultimate has no Giga
  Mac), positions x 1.5826 (`tools/ultimate_camera.py convert-dir ... --scale 1.5826`, template Corrin's final camera
  vbn): an approximation.
- Names: kind `0x3C` has no character id (`0x0309FE50` gives `0xFF`), so the results' names fall back (no crash).

## Kirby

`kirby_copy_trait()`: `0x3C` -> `trait_juggernaut()` (kirby.mscsb rebuilt: 1 function differs from DuckHunt_float_v1's;
msc_stack_check 0 of 4513, kirby_newcopy_test 0 failures, rolloff_hold_test as Hero's). Kirby can't copy him yet:
`copy_grant` (`0x02EFCD8C`) and the copy loader (`0x02F1B8F8`: `cmplwi 0x3A; bge`) refuse kinds `0x3A` and up: an
executable change (and a Giga Mac hat / copy motions) would be needed.

## Character select screen: needs an executable change (not built)

The CSS lists character ids, not kinds: Giga Mac has no id (`0x0309FE50` kind -> id: `0xFF`). Like the new kinds
`0x41`-`0x48` (ids 59-66, `tools/kind_expand.py`), he needs a character id (67) and:
- the id -> name table row (`0x0293E92C` searches it linearly; cem18 `0x04BA09B8`, count `0x5B` -> `0x5C`):
  "Littlemacg", kind `0x3C`;
- the random pick's count (`0x02FFB644`, li r23) + 1;
- the save-record mapping (kind_expand 5b, hook `0x02A53C60`, FIRST_UI 59 / SAVE_RECORDS 82): one more record;
- data: `ui_character_db.bin` (90 entries -> a row for id 67, kind `0x3C`), `ui_layout_db.bin`, `ui_skill_db.bin`,
  `ui_sound_call_voice_db.bin` (announcer: Little Mac's call is the closest vanilla one: Giga Mac has none),
  `melee.msbt` (name "Giga Mac"), portraits chr_00 / 11 / 12 / 13, stock_90 and the result / HUD ones (vanilla has
  none for him: rendered from his model, as the ports' are), 1 costume (c00; vanilla has only c00).
Files that only the user has, needed then: their current `ui/` folder (`ui_character_db.bin` etc. as installed, the
`replace/chr` portraits), `msbt` texts.
