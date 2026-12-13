# Giga Mac (`gigamac`)

GigaMac v3: Giga Mac as **his own fighter**: kind **`0x49`**, folder `fighter/gigamac`, Capitalised name `Gigamac`, on
**Little Mac's base** (`0x29`), character id **67** (UI name `Gigamac`, "Giga Mac" / "Bruiser from the Bronx"). Not a
transformation: he respawns as Giga Mac, KOs credit whoever did them, he has his own Final Smash (the Giga KO Uppercut)
and stamina / KO meter as Little Mac's. Trait **Juggernaut** (`docs/character-traits.md`, `kirby_copy_trait()`).
Roll-off: the default speed 2.2, air multiplier 1.0 (Hero's momentum mechanics). Kind `0x3C` (fighter/littlemacg) is
only Little Mac's Final Smash again (no select-screen hooks in the executable); v1's littlemacg data fixes (no permanent
armor, hitstun, grabbable, hurt animations; `tools/gigamac_native_test.py` passes on v3's executable) stay installed for it. v1 / v2 (Giga Mac on `0x3C`): `fighters/littlemacg/README.md`, whose
animations, script conversion, results screen and portraits v3 reuses.

Not an Ultimate port (Giga Mac is Smash 4's own): every value below comes from Smash 4's files (vanilla `littlemacg` /
`littlemac`) or v1 / v2's work, as noted.

## Executable (`tools/gigamac_exe_build.py`)

On the user's gkb23_cem18 + status trail (sha1 `0dd953f0207edf111293bfadfbbbe73e01226414`), one command, byte for byte:

    python3 tools/gigamac_exe_build.py BASE.rpx WORKDIR      -> WORKDIR/cross_f.rpx

1. `kind_expand.py` / `base_effects_cave.py` / `base_customs_cave.py` with `tools/extra_kinds.json`'s `gigamac` record
   (the incremental build: the old spec is extra_kinds.json without it; `--list` Byleth's / Cementoss's article
   lists). The whole kind_expand cave is re-laid (0x04BA0000 - 0x04BAD6FC with nine kinds); id 67 gets its name, save
   record and random-scan entry natively; base_customs maps id 67 to Little Mac's custom moves; base_effects loads
   Little Mac's effect banks (`0x329`) for kind 0x49 (no effect folder of his own until v28.5's grey cone, bank
   `0x349`). Motion slots 0x295 / 0x297 (Final /
   FinalAir) play Little Mac's KO Uppercut animations (`motions` in the record).
2. The words other caves wrote into that region, at their new places: Greninja's descriptor case (switch table
   0x04BAB614 -> 0x04BACC88, entry 0x30 = 0x04BF49E0) and kirby_copy_pool_cave.py's hooks on Sephiroth's moved vl
   load / unload cases (3 words).
3. `sound_alias_cave.py`'s row for 0x49 (`reference/port_sound_ids.json` `gigamac`: se 2062 / vc 6057, vanilla Giga
   Mac's banks; cheer 6093, Little Mac's): his banks have their own ids (46256-46258) and still play the old rows.
4. `gigamac_copy_cave.py`: Kirby copies 0x49 as Little Mac's copy (marker 0x49, his Kirby-copy voice bank).
5. `kirby_cem_copy_cave.py`: Kirby copies Cementoss (in the same executable).
6. (v7) `gigamac_ground_cap_cave.py`: no ground H speed cap for kind 0x49 ("GigaMac v7" below). Steps 1-5 give v3's
   be919098 (`step5.rpx`); step 6 gives v7's `1adb66a1712155195a1ea478755d90558b134c88`.
7. (v14) `hitbox_kb_cave.py`: the knockback limits (commit d6f40fd), giving `90be328cba5b6b7a18e130633cfd9482773ee6de`.
8. (v14) `gigamac_guard_cave.py`: the side special's guard point ("GigaMac v14" below), giving
   `d2219851b74c36e0021b2322e1b351c4edd00b48`; (v15) the same cave grown (guard hits in the leap too, slot 38 answers the
   punch's capture event: "GigaMac v15" below), on step 7's exe, giving `1ed84190c12cda314f18f88ad7f27dc32ffd297b`.
9. (v18) `gigamac_nspec_cave.py`: the neutral special's clanks ("GigaMac v18" below), giving
   `12128c25ce2eb364a46ec75177055a35593197ab` (v18 - v22); v24: the owner categories read as the bytes they are (five
   `lwz` -> `lbz`, "GigaMac v24" below), giving `0813472b`.
10. (v23) `weapon_expand_append.py` (Giga Mac Platinum, weapon kind 0x1A9; the old spec is steps 1 - 9's, extra_kinds.json
   without his weapons, appended at 0x04BFE260 - 0x04BFE800), then `gigamac_dspec_cave.py` (SLOT_FACE), giving
   `10d74fb14a8ed7e696dc9050e7eb055adc0335bd` ("GigaMac v23" below; step 10a `ce92a8f1`). v24: on the new step 9, 10a
   `e98cfd76`, 10b `5f4ea016`, then 10c `gigamac_guard_hold_cave.py` (the side special's guard point through the hold:
   the guard cave's slot 43 answers 0x15F too), giving `ef77337a5716d84bc7ac070d7ede305bf10195c0` ("GigaMac v24").
11. `status_trail_cave.py --v2` (not Giga Mac's own: status_trail v2, `docs/acmd-extra-commands.md` "Status_Set_Hold"):
   a Status_Set into a damage reaction (0x45 - 0x48, 0x13A) is no longer held over the hit's own reaction, and the new
   command Status_Set_Hold (Hold 0 auto / 1 always / 2 never, Frames). 266 words at 0x04C11F00 - 0x04C1230C (region
   status_trail, past v1's tables) and 7 re-pointed words, giving `d23e83f5c29906284849831527ecbdb23bd77acd`
   (`StatusSet_damage_fix.zip`); the same patch applied to v24's own exe gives it byte for byte.

Result: sha1 `be919098576bf1943422ce1d5f11a8a4f717771d` (steps: `726ffd77`, `57fe4512`, `de3a0873`, `5c1f84b1`). Tests
(each against the right original, `kind_expand_incremental.py test` for the kind_expand family): `gigamac_test.py` 0
fails (his slot, the KO / rebirth path, pairing: Little Mac's Final Smash still pairs to `0x3C`, `0x49` to none),
`kirby_cem_copy_test.py` 0, `status_trail_test.py` 0, `ext_pin_test.py` ok, base_effects 0, kind_expand_test /
base_customs / sound_alias_cave_test: only the known artefacts of testing on an already-expanded original (every
0x49 check passes).

## Fighter files (`tools/gigamac_build.py`)

    python3 -I tools/gigamac_build.py folder V2_LITTLEMACG VAN_LITTLEMACG VAN_LITTLEMAC RPX OUT
    python3 -I tools/gigamac_build.py vl VAN_PARAM_FIGHTER VAN_LITTLEMACG VAN_LITTLEMAC RPX OUT
    python3 -I tools/gigamac_build.py sound VAN_LITTLEMACG VAN_LITTLEMAC OUT

- **Model**: vanilla littlemacg c00 (his only costume), and a copy as the low model l00 (port_check M6). v4 puts
  Little Mac inside it for the intro (below).
- **Motions**: v2's retargeted packs (body / bodyentry / bodyresult: Little Mac's animations on Giga Mac's skeleton,
  `tools/gigamac_motions.py`) + vanilla littlemacg's bodyroutemap, renamed `FitLittlemacGBody*` -> `FitLittlemacBody*`
  (kind 0x49 plays Little Mac's motion table). The joint tables are the same by bone name, so ACMD bone ids carry over.
- **ACMD**: v2's game / effect / sound / expression (Giga Mac's scripts, v1's additions, the roll-off) under Little
  Mac's motion.mtable, plus every script Little Mac's table names that Giga Mac lacks (custom-move variants, the KO
  Uppercut, appeal pieces...; not Little Mac's J02 victory scripts with Doc Louis), converted by
  `tools/gigamac_acmd.py` (hitbox positions / sizes x k = 1.2782, Giga Mac's height over Little Mac's).
- **Final Smash, the Giga KO Uppercut** (Final / FinalAir): Little Mac's KO Uppercut (SpecialN2) hitboxes x k with
  damage and knockback x 1.3 (35 -> 45.5, BKB 25 -> 33, KBG 100 -> 130, rounded half up), a `Camera_Closeup` (zoom
  time 8, distance 2) from frame 1 to `Normal_Camera` at 13; his own voice clip (soundseq 0x803A0002) and Little Mac's
  punch sounds (the shared bank 0x763); the KO Uppercut's effects and expression. The status is Little Mac's vanilla
  Final Smash status (`func_2317`-`func_2321`), which plays 0x295 / 0x297: no transformation, no timer.
- **vl** (`param/fighter/fighter_param_vl_gigamac.bin`): kind 0x49's vl is parsed with Little Mac's parser and read by
  Little Mac's MSC, so it has Little Mac's layout with Giga Mac's values where he has them (vanilla files; the
  docstring of `gigamac_build.py` lists every group): motion attributes by animation (472 of 665 slots his), his ECB /
  hurtboxes / ledge / hit nodes, Little Mac's initial work values (group 12: e.g. the lunge's motion rate), specials
  row 0 his, rows 1-3 (custom moves) Little Mac's.
- **Sounds**: his vanilla se / vc banks and Little Mac's cheer bank renamed to Gigamac with their own ids
  (`tools/sound_bank_ids.py`), his soundseq, Little Mac's Kirby-copy voices as `snd_se_vc_Kirby_copy_Gigamac`. Little
  Mac's voice bank (0x76E) is not loaded, so Little Mac voice calls and clips Giga Mac's soundseq lacks are left out.
- **KO voices / chant** (`sound/config/commonsoundtable.csb` record 0x46): Little Mac's record with Giga Mac's own
  MissFoot01 / MissFoot02 / Damage_hoshikie (0x082C0018 / 19 / 12), Little Mac's chant (0x8DC):
  `python3 -I tools/fighter_extras.py common CSB OUT --only gigamac --voices Gigamac=82C0018,82C0019,82C0012 --rpx VANILLA.rpx`.
  Fanfare: `fighter_extras.py fanfare FBB OUT --set 0x49=0x29` (Little Mac's).
- **Params**: `tools/add_fighter.py ... --kinds tools/extra_kinds.json --only gigamac --no-portraits` for the AI,
  simple-mode and cheer tables; `fighter_param.bin`: `python3 -I tools/fighter_param.py add IN OUT littlemacg 0x49`
  (vanilla Giga Mac's row: weight 140, run 2.8...); `result_param.py add ... gigamac --like littlemacg`; win cameras:
  v1's (motion/camera/result/gigamac/1-3).
- **MSC** (`gigamac.c`): Little Mac's MSC (Giga Mac's values come from the vl) with the universal mechanics
  (`python3 tools/universal_mechanics.py littlemac.c gigamac.c --name gigamac`): reverse tilts, tilts / down smash /
  shield out of run, roll-off (Hero's). `msclang` -> `gigamac.mscsb`; msc_stack_check 0 of 2342 (v4: 2345); rolloff_hold_test as
  Hero's.

## GigaMac v4: Little Mac's portraits, the transformation intro, the long walk

Built on v3 (its executable unchanged and still the one to use; the package holds only the files v4 changes).
Kind `0x3C` keeps v1's littlemacg data fixes as in v3.

### Portraits (`gigamac_build.py portraits LM_CHR GM_CHR OUT`)

Giga Mac shows Little Mac's own portraits and stock icon: every `<set>_Gigamac_01.nut` v3 ships (chr_00 / 10 / 11 /
12 / 13 / 70 / 90, chrn_11 / 12 / 40, stock_90) is the user's `<set>_Littlemac_01.nut` byte for byte, only its
texture id set to Giga Mac's (0x28010800 - 0x2801080A) so the two never share an id on a screen showing both. Little
Mac has no chr_40 / chrn_41 of his own, and Giga Mac ships none (as v3). port_check U1 warns that v3's art is replaced:
intended.

### Intro: Little Mac transforms into Giga Mac (`tools/gigamac_intro.py`)

    python3 -I tools/gigamac_intro.py model GM_C00 LM_C00 OUT_DIR          (c00; l00 a copy)
    python3 -I tools/gigamac_intro.py motions GM_BODYENTRY_MAIN LM_BODYENTRY_MAIN LM_BODY_MAIN LMG_BODY_MAIN MERGED_VBN OUT.pac
    python3 -I tools/gigamac_intro.py scripts ANIMCMD_BODY_DIR OUT_DIR LM_BODY_MAIN LM_VBN
    python3 -I tools/gigamac_intro.py sound GM_SE_BANK LM_COMMON_BANK OUT.nus3bank
    python3 -I tools/gigamac_intro.py check MODEL_DIR BODYENTRY_MAIN ANIMCMD_BODY_DIR SE_BANK LM_COMMON_BANK [BODY_MAIN]
    python3 -I tools/gigamac_intro.py render MODEL_DIR BODYENTRY_MAIN OUT.png [R|L]

Data only. The user's executable has no mesh-visibility command for this, so Little Mac is a second skeleton inside
Giga Mac's model, hidden by scale: his 40 bones copied as `Lm*` (CRC32 hashes, indices 40-79; Giga Mac's 13 helpers
move to 80-92), `LmTransN` under Giga Mac's TransN with a bind scale of 0.001, his meshes (gloves / shoes, the
sweatsuit with its hood, his face: FaceN, FaceNMNormal, Eye, Openblink) appended as `LmIntro_*` with every vertex x
0.001 (so they draw full size only where an animation scales LmTransN back to 1), their moi entries (`tools/moi.py`),
his 14 textures appended (ids 0x403301xx; 1024 px ones at 512, one mip). Every animation but the intro leaves the
copies out, so they stay at their 1/1000 bind (0.014 units: `check` poses Wait1 / WalkFast / AttackS4S).

EntryR (120 frames) / EntryL (121), the same lengths as before (the hand packs and vl entries unchanged):
- 0-34: Little Mac's own jog-in (his EntryR / EntryL, in the sweatsuit);
- 34-62: Little Mac's Final Smash animation from 16 (the end of its wind-up) to 51 (where his Final Smash's game
  script ends his instance) at x 1.25, blended in over 6 frames: the crouching power-up and the rise. His Final
  Smash's flash `0x3290014` (External_Graphic_Effect2) at its frame 46 = intro frame 58, on bone 0 at his waist's
  height (5.0; Giga Mac's bones are at 1/1000 then);
- 62: the swap (Little Mac to 0.001, Giga Mac's RotN to 1); littlemacg's Final Smash animation from 51 at rate 1 to
  94 (the rise, the slam, the flex, the roar), then blended to its last frame (169, his stance) by the end;
  littlemacg's Final Smash effects relative to the swap: `0x3290004` on each hand (bone ids 0x19 / 0x18, size 1.5)
  at +2 / +3, `0x3290017` on WaistN (0xC) at +4, the dust `0x100000A` (size 1.5) at its frame 57 (intro 68),
  `0x3290004` stopped at 111;
- sound: Little Mac's Final Smash plays both its sounds at its frame 0 (`IF_SOUND_VARIATION` else branch:
  Final01_c1 + vc_Littlemac_Final), and its game script slows his animation (Set_Frame_Duration 0.5), so the
  sound's power-up thump (32 frames in) lands on his animation's frame 16: both start at intro frame 2
  (`PLAY_SE_REMAIN`), the thump at 34 where the power-up starts, his yell peaking (87 frames in) at Giga Mac's roar.
  The Final Smash's bank (snd_se_Littlemac_common, row 0x89D) only loads with the Smash Ball, so the two tones are
  copied into Giga Mac's own se bank in place of labels 0x00 / 0x21 (Special_N04 / N03, which no script, MSC or
  executable plays for him): `0x082B0000` / `0x082B0021`, no soundlabeltable change. Little Mac's jog sounds before
  34 as v3's entry; expression as v3's (cursor / tag from 72).
No new script or motion slot (ModAnimNames unchanged). Sources: vanilla littlemac (bodyentry EntryR / EntryL, body
D04Final, its final scripts, model c00, snd_se_Littlemac_common), vanilla littlemacg (body D04Final, its final
effect script), v3's gigamac files.

### Long walk (`tools/gigamac_walk.py`, `tools/gigamac_walk_msc_test.py`)

    python3 tools/gigamac_walk.py build MAIN.pac VBN OUT.pac --fp FIGHTER_PARAM.bin --fp-out OUT.bin
    python3 tools/gigamac_walk.py check MAIN.pac VBN --lvd XVillage00.lvd --fp FIGHTER_PARAM.bin --msc gigamac.c
    python3 tools/gigamac_walk_msc_test.py gigamac.mscsb FIGHTER_PARAM.bin

Each step covers a third of Smashville's main platform (XVillage00.lvd: ledges at -69.05 / 70.25, 139.30 wide ->
46.433 a step; measured 46.434 / 46.433), takes 50 frames (STEP_FRAMES / `gm_walk_step()`), then he holds still for
24 (DELAY_FRAMES / `gm_walk_delay()`; 20 since v8): one constant each, `check` compares the MSC's with the tool's. The Walk status
runs on the MOTION kinetic type (0xF, `func_698`), so he moves by the animation's TransN x his scale 1.09: no foot
slide (planted feet move at most 0.0018 a frame), exact distance, speed 0 in the delay. `gm_walk_exec` (after Little
Mac's `func_767`) forces the rate to 1.0 in the delays and restarts the motion in the last delay. walk_speed_max
0.6275 (the average speed over a step and its delay: 46.433 / 74; v8: 0.6633 = 46.433 / 70) makes the step rate 1.0 at full tilt; at less tilt
a step takes 50 / tilt frames (0.5: 100, a cycle 250 frames; 0.3: ~167, 382), the delay always 24. One tier (the
three walk animations the same, walk_fast_ratio 0). Speeds at full tilt: 0.6275 units / frame on average, 0.9287
within a step, 1.4581 at its peak. Turning, dashing, jumping, attacking and letting go of the stick work throughout
(Little Mac's walk transitions are untouched); WalkBrakeL is picked inside the left foot's window 43.8-88.3 (the
three tiers' ground_frame pairs). Dash / run unchanged.

### Not confirmed in game (v4)

- That the game draws a bone the animation leaves out at its bind (Little Mac hidden in every other animation); the
  intro ends with him at 0.001 either way. That the moi entries of the appended meshes behave (tools/moi.py's hash).
- The bind-scale hiding as such: skinning with a 0.001-scaled bind (inverse x 1000) in the game's shader precision.
- The effects at the swap (0x329 is Little Mac's bank, which base_effects loads for 0x49) and the two copied tones'
  volume / group in Giga Mac's bank; v3's jog sounds are Little Mac's (0x763) as before.
- The walk: TransN x scale 1.09 on the MOTION kinetic type, at ledges and on slopes; the brake from the wide stance.

## GigaMac v5: the air run (running off ledges and platforms)

Built on v4 (v3's executable unchanged and still the one to use); MSC only (`fighters/gigamac/gigamac.c`, kind 0x49's
`gigamac.mscsb`): no new script or motion slot, no data or executable change. Kind 0x3C (Little Mac's Final Smash)
and Kirby are untouched. Test: `python3 tools/gigamac_airrun_msc_test.py gigamac.mscsb` (the compiled MSC run frame by
frame with the game's modules mocked; 87 checks).

### The air run

- **Start:** Dash or Run leaving the ground (`global18 == 2` in their loops, `gm_ar_leave`) with the stick forward
  (stick X x facing >= 0.3). Nothing looks at the floor: the stage's edge, a pass-through platform's end and a moving
  platform (Smashville's) are the same. It can only start there: a drop through a platform (Squat's pass), a walk-off
  or any other way into Fall is a plain Fall.
- **In the air:** Fall plays the Run motion (looped, from the frame Run was at); X speed his run_speed_max (2.8, param
  0x0B, `gm_ar_speed()`) every frame, the air speed cap off (flag 0x20000044); the fall: gravity 0.004
  (`gm_ar_grav_start()`) for 20 frames (`gm_ar_hover()`), then rising linearly to his own gravity (0.12, param 0x18)
  over 120 frames (`gm_ar_ramp()`), max fall his own (2.2, param 0x19). One constant each. `gm_ar_t` counts the frames
  (paused in hitlag).
- **Numbers** (the test, from the frame he leaves): fall speed 0.004 / 0.080 / 0.173 / 0.363 / 0.650 / 1.033 / 1.512 /
  2.089 at frames 1 / 20 / 30 / 40 / 50 / 60 / 70 / 80; max fall (2.2) at frame 82. Horizontal distance before he has
  fallen 10 units: 142.8; 30 units: 196.0.
- **Ending:** the stick out of forward (released or pulled back) for more than 3 frames (`gm_ar_release()`, so a flick
  back to neutral for a smash input doesn't end it): plain Fall with the speeds he has (own gravity back, the cap
  back, Fall motion). A fast fall ends it too. Any status outside the air run ends it before that status's pre
  (`gm_ar_shift` in `func_6`), with his own gravity back: double jump, aerials, up special, items, ledge grab, damage.
- **Landing:** with the stick forward, Run (Run's init takes the 2.8 as its speed: no landing lag); without, Fall's
  normal landing. On a platform he lands normally: the MSC never passes through floors (holding the stick down hard
  in the air drops through as in every Smash 4 fall; that's the game's own).
- **Roll-off** (`docs/universal-mechanics.md`) doesn't meet it: roll-off comes only out of the rolls, the air run only
  out of Dash / Run. The two share the cap flag; the air run never clears it while the roll-off holds it (`global64`).

### Moves out of the air run

A ground move started from the air run plays its ground animation and hitboxes in the air (`gm_ar_pre`: situation
air, FALL kinetics 0x13 as an aerial, air ground correction; the tilts' / smashes' / dash attack's / JumpSquat's
loops skip their `global18 == 2 -> Fall`). Through it the counter keeps counting and every frame the ramp's gravity
for that frame is set (`gm_ar_apply`, also at the end of every status main, after its kinetic reset), so his vertical
speed is the same frame for frame as uninterrupted air running. Horizontal: the air run's 2.8 is kept (the dash
attack's own forward movement is the animation's, which the air kinetics don't use: it keeps the air-run speed). In
its cancel window (its own, from its ACMD) the air run's inputs below start the next move; at its end, the stick
forward resumes the air run (counter intact), else Fall. Landing mid-move: the move goes on on the ground (its own
kinetic type and ground correction back), no landing lag; the air run is over.

- **Tilts / smashes / dash attack:** as above; a smash's charge works as normal (his max charge frames and
  multiplier: the game's own hold status) and the fall ramp keeps going while he charges.
- **Specials** (the B button): neutral, side and down are his ground specials: their statuses keep the situation, so
  in the air they run their air branches with the ground motions (`gm_ar_motion`, through `func_107`, the motion
  remap every `func_22 / 23 / 24` calls: 0x241->0x22D, 0x245->0x231, 0x249->0x235, 0x24D->0x239, 0x255->0x251,
  0x265->0x25D, 0x28D->0x285, 0x291->0x289). Straight Lunge's charge (0x157) and the uncharged / KO punch (0x15B /
  0x15D) and its end (0x15A) keep the ramp; the charge keeps the 2.8, the punches their own forward movement. The
  full-charge lunge (0x158) flies on its own movement both ways (the game stops the energies for it; the counter keeps
  counting and the ramp is back for 0x15A). Jolting Haymaker (0x153 / 0x15E / 0x15F / 0x160) moves him itself both
  ways (its own arc and gravity) and ends as in the game (special fall when it misses; after a hit, Fall / the air run
  again). Slip Counter (0x155) keeps the ramp and the 2.8; its counter hit (0x164) keeps the game's own movement. Up
  special: his normal recovery (the air run ends, his own gravity, the air version, special fall after it). None of
  the ground specials needed the aerial fallback. Landing mid-special: the specials' own ground switch (the ground
  motion, ground kinetics).
- **Ground jump:** jump (or tap jump) does his JumpSquat in the air (the ramp through the squat frames), then the
  game's ground jump take-off (the jump kinetic, full / short hop by the jump button as on the ground) and Jump; the
  air run is over. Jump's main sets the jump count to 1, as a ground jump leaves it: his double jump is still there.
  Once per air run: the Jump ends it and only Dash / Run on the ground starts another.
- **Air dodge:** his normal one, all of it: EscapeAir from the air run's Fall with its speeds, his own gravity and max
  fall during it (`gm_ar_family` 4), the X cap back, his intangibility (the motion's ACMD) and duration, his landing
  lag. No limit (Smash 4 has none; nothing in his MSC counts dodges: `func_62` checks only the shield command and
  group 0x1E00003D): he can dodge again in its cancel window or after it. After it, the stick forward resumes the air
  run with the ramp at the frame whose summed fall speed first reaches his speed then (`gm_ar_remap`): his fall speed
  goes on from where it is.

### Inputs during the air run (`gm_ar_actions`, the game's command flags as on the ground)

| Input | Move |
|---|---|
| A, stick fully forward (>= 0.7, as running; v13: >= 0.83) | dash attack (as out of Run) |
| A, stick half forward (0.3 - 0.7, the walk range; v13: 0.25 - 0.83, and the C-stick's tilt) | forward tilt |
| A, stick up (>= 0.5) | up tilt (reverse with the stick up-back: universal reverse tilts) |
| A, stick down (<= -0.5) | down tilt |
| A, stick flicked down (within 4 frames) | down smash (as out of Run) |
| A, stick neutral or back | his aerial (neutral / back air); the air run ends |
| Smash input (flick + A), or the C-stick with the smash setting: forward / up / down | forward / up / down smash |
| C-stick with the tilt setting | that tilt |
| B / side B / down B | ground Straight Lunge / Jolting Haymaker / Slip Counter |
| up B | his normal up special (the air run ends) |
| jump / tap jump | ground jump (JumpSquat), once |
| shield | his normal air dodge, any number of times |
| stick back to neutral / back > 3 frames (v13: 8 frames), or a fast fall | plain Fall |
| a ledge | ledge grab (Fall's own ledge check, kept) |
| land, stick forward / not | Run / normal landing |

A forward flick for a forward smash goes through neutral, which the 3 release frames allow. Aerials: from the air
run itself only neutral / back air (A with the stick neutral / back); for the others, let go of the stick (plain
Fall) or jump first.

### Not confirmed in game (v5)

- The order in a frame of the status shift, the MSC's per-frame code and the kinetic update: if the kinetic update
  comes before the per-frame code on the frame a move starts, that frame falls at his own gravity (one frame).
- Ground statuses running in the air on FALL kinetics 0x13: the game's air control may brake the 2.8 toward his
  air_speed_x_stable (1.7) between the MSC's frames; their ACMD's ground-only commands; that the exe lands them with
  the air correction (5) and that Run's init takes the air speed on landing.
- The specials' air branches with their ground motions (the hitboxes are the ground scripts'); the full lunge's
  energies; the jump count write in Jump's main; the C-stick's command flags in the air.
- Fast fall / platform drop while air running (the game's own) and Smashville's moving platform (the same code path).

## GigaMac v6: the dash build-up (slow start, no cap)

Built on v5 (v3's executable unchanged and still the one to use); MSC only (`fighters/gigamac/gigamac.c`, the
`gm_dash_*` block at its end; no data, script slot or executable change; his `fighter_param.bin` stats are unchanged:
`run_speed_max` 2.8 is still read, only as the scale of Run's animation ratio). Kind 0x3C (Little Mac's Final Smash),
Kirby and the long walk (v4) are untouched. Test: `python3 tools/gigamac_dash_msc_test.py gigamac.mscsb` (26 checks),
and the air-run test (87 checks) with its X speed checks changed to the carried, accelerating speed.

### The build-up

- **Every dash starts slow:** Dash's main (`gm_dash_begin`) sets the speed to `gm_dash_start()` **0.18** a frame (his
  walk: 0.6275 at most), for the first dash, a dash-dance re-dash (Dash -> Dash, TurnDash -> Dash) and a dash out of
  the walk.
- **Constant acceleration, no cap:** Dash's and Run's exec (`gm_dash_step`) add `gm_dash_accel()` **0.03** a frame
  (**v11: 0.01**, "GigaMac v11"),
  through Dash and on into Run (Run's init keeps the speed when it comes from Dash). Frame n's speed is
  0.18 + 0.03 (n - 1): walk speed at frame 16, 1.0 at frame 28, the old top speed 2.8 at frame 88 (1.47 s),
  **5.55 at 3 s, 9.15 at 5 s, 18.15 at 10 s** (MSC numbers; but see the ground cap below). Distance: 64 units in
  1 s, 516 in 3 s, 1400 in 5 s.
- **How:** Dash's kinetic type is 0x6 (the roll's: energy 3 only, no stick acceleration; was 0x1b, energy 2's dash
  speed) and Run's init keeps it (was 0xe, Run's motion-driven speed, or 0x46 with the Super Spicy Curry). Every frame
  `gm_dash_set` sets energy 3's X to the speed along his facing, lifts its limit (`KineticModule(0x15, 3, -1, -1)`,
  the game's own pattern), holds energy 2's X at 0 and writes Run's speed ratio (`0x1000007` = speed / 2.8) for the
  animation and the game's reads. Run's `func_774` (run_accel_mul / add up to run_speed_max) is no longer called.
- **The game's ground speed cap:** every kinetic energy's update holds a grounded speed to common param
  `0x2000289` "Ground H speed cap" = **17** (exe `0x0275FF54`, called from the energies' updates; read from the
  disassembly, not tested in game), for every fighter. So on the ground he should stop speeding up at 17, from
  9.35 s (v7 lifts it for him: below). In the air the
  cap is 100 (`0x200028a`).
- **Resets:** only Dash -> Run and an air-run landing into Run carry the speed. Anything else ends the build-up and
  the next Dash / Run starts at 0.18: a dash-dance re-dash, TurnDash, a run's turn (TurnRun -> Run), stopping
  (RunBrake -> Run), and any attack, jump or shield out of the dash or run.
- **Leaving Dash:** the game multiplies energy 2 (the dash speed) by the dash exit multiplier (0.67, `0x200000d`) when
  Dash ends into anything but Run / dash attack / jump squat / forward smash / side special, and zeroes it into
  forward smash and side special (`func_745`); the same is now done to energy 3 (`gm_dash_exit`).
- **Animation:** Run's rate is the game's own rule (`func_749`): the speed / the Run motion's translation a frame,
  at most `0x2000019` = **5x**. It follows the speed up to 5x its normal rate and stays there. Dash's motion plays at
  1.0 (Dash -> Run and Dash's end hang on its frames).

### The ledge run (air run) with the build-up

- Running off with the stick forward, the air run takes the speed he had on leaving the ground (the build-up's, held
  to the ground cap 17 if above it) instead of the fixed 2.8 of v5, and keeps adding 0.03 a frame in Fall, uncapped.
  The user can ask for v5's fixed speed (2.8, his run_speed_max) back: `gm_ar_speed()` returned it.
- Moves out of the air run keep the speed they start with (no acceleration during a move); back in the air run it
  speeds up again from there. Landing into Run keeps the speed and the build-up goes on (`gm_dash_keep`).
- Everything else of the air run is v5's: the slow-fall ramp, the moves and their input table, the air dodge.

### Momentum out of a fast run (the game's, not changed)

- **Jumps:** the jump kinetic takes his ground X speed x `jump_speed_x_mul` 0.8, at most `jump_speed_x_max` **1.58**
  (his fighter_param; read from the param names, not traced in the exe; v4 - v23's v17 file had 2.1, the user's v24
  base 1.58, README "GigaMac v24"). So any jump out of a run faster than about 1.98 (v23: 2.6) leaves at 1.58: a very
  fast run does not carry into a jump.
- **RunBrake / TurnRun:** the game brakes from the speed he has with his ground_brake 0.07 a frame (x the common
  RunBrake multiplier 1.0): from 5.5 (3 s) about 80 frames and 220 units of slide, from 9.2 (5 s) about 130 frames and
  600 units, from 17 about 240 frames and 2000 units, before a turn finishes. Not changed (ask for a quicker stop).
- **Dash attack / moves out of the run** keep the game's handling of the speed he has (the faster the run, the further
  they slide).

### Not confirmed in game (v6)

- The order of the status exec and the kinetic update: if energy 3's ground friction (0.07) is applied after the
  MSC sets the speed, he moves 0.07 a frame less than the numbers above (0.11 on the first frame); the acceleration is
  the same either way.
- That kinetic type 0x6 in Dash / Run brings nothing else of the roll's along (the game's own reads of Dash's type),
  and that the energy limit lifted by op 0x15 is the one that would stop him.
- High speeds on the ground: ledges should turn into the air run (Dash / Run's ground correction lets him leave
  the ground at any speed); walls, slopes (a convex slope at speed may launch him like an edge) and thin platforms at
  up to 17 units a frame (tunnelling) are not tested; the ground cap 17 is read from the code, not seen in game.

## GigaMac v7: no ground speed cap (executable)

v6's build-up stopped at the game's ground H speed cap (common param `0x2000289` = 17), which the executable applies to
every fighter. v7 lifts it for kind 0x49 only:

- **Executable:** step 6 of `tools/gigamac_exe_build.py` (`tools/gigamac_ground_cap_cave.py`, region
  `gigamac_ground_cap` 0x04C15000 - 0x04C16000 in `tools/exe_layout.py`), laid on v3's be919098 (steps 1-5 unchanged:
  `step5.rpx` is be919098 byte for byte), so the whole executable still rebuilds from 0dd953f0 with one command.
  - The cap is `0x0275FF54(accessor, energy)`, called right after every fighter kinetic energy's update (20 `bl`s in
    0x02E80224 - 0x02E853C0; nothing takes its address). On the ground it holds |X| to `WorkModuleF(0x2000289)`; in
    the air |X| to `0x200028A` (100) and Y to `0x200028B` / `0x200028C`; a status flag (StatusModule vt +0x174, +8 &
    0x20000) skips it. Its `addi r29, r29, 0x289` is the executable's only read of 0x2000289 (no other instruction
    with that immediate, no data word with the id); Giga Mac's MSC reads it only as a bound in func_762 / func_774.
  - The hook: the ground case's first four words (0x02760010 - 0x0276001C) become a far jump to the cave (the region
    is past a branch's reach). The cave skips the clamp (to the function's end, the energy untouched) when the
    accessor is a fighter's (StatusModule vtable 0x1012D42C) and its kind (WorkModule +0x18) is 0x49; otherwise it
    replays the four words and goes back. The air case (100) is untouched. Kind 0x3C (Little Mac's Final Smash),
    Kirby (also while copying Giga Mac: he is kind 1) and every other fighter keep 17.
  - Test: `python3 tools/gigamac_ground_cap_test.py cross_f.rpx step5.rpx` (the game's function run in unicorn on
    both executables; kinds 0x49 / 0x29 / 0x3C / 0x01 / 0x48 and a non-fighter at X 10 / 17 / 30 / 60 / -30, the air
    caps, the skip flag).
- **MSC:** the air run carries his whole ground speed (v6 held it to 17 there).
- **Speeds now:** 0.18 + 0.03 a frame with nothing above it on the ground: **18.15 at 10 s, 27.15 at 15 s, 36.15 at
  20 s** (5499, 12299, 21798 units covered from a standing dash). In the air the game's cap of 100 still applies (the air run would need
  about 55 s to reach it).

### What high speed is likely to do (not tested in game; watch for these)

Smash 4 moves a grounded fighter along the floor with its own ground collision each frame; nothing in the game was
made for 20-40 units a frame (a stage like Battlefield is about 160 units wide, so 36 a frame crosses it in 5 frames).
- **Ledges:** Dash / Run lose the ground at an edge and go into the air run (v5): expected to work at any speed, but he
  may leave from well past the edge, and a ledge grab at that speed is unlikely.
- **Walls / stage sides:** the ground collision should stop him at a wall; at high speed a thin wall or a corner may
  be passed through (tunnelling) or he may snap to the wrong side.
- **Slopes:** going over a crest (a convex slope) he may launch off it as off an edge; going into a rising slope he may
  clip into it or be pushed up and out; going down he may leave the floor.
- **Thin / pass-through platforms:** the floor under him is found per frame; at high speed he may drop off a moving
  platform (Smashville) or miss short floors.
- **Camera / blast zones:** the camera may lag behind him; running off the stage at 30+ a frame reaches the side
  blast zone quickly in the air run (the air cap 100 would not stop that).

## GigaMac v8: the step explosion, the walking armor, no walking off edges

Built on v7 (its executable unchanged and still the one to use). Files: `gigamac.mscsb`, `motion/body/main.pac` (the
walk rebuilt with the shorter pause), `param/fighter/fighter_param.bin` (kind 0x49's walk stats). The user's words:
"make each step Giga Mac take create an explosion that hits opponents around him based on how long he goes without
moving for ... cap at three times Giga Mac's size after 20s, shield break and deal extremely high damage and knockback
and have a sourspot surrounding the explosion, as well as a windbox covering both. The explosion at the smallest
should be slightly smaller than Kirby and have good knockback and some damage"; then: the timer resets on tumble,
jumping and air movement; only walk steps use it; 18 % armor while walking (from his first stride, kept through the
pauses); a shorter pause; no walking off edges; no staling and 54 % for the full explosion; a screen shake and a sound.

    python3 tools/gigamac_walk.py build V3_MAIN.pac V3_VBN OUT.pac --fp V3_FIGHTER_PARAM.bin --fp-out OUT.bin
    python3 tools/gigamac_walk.py check OUT.pac VBN --lvd XVillage00.lvd --fp OUT.bin --msc fighters/gigamac/gigamac.c
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c OUT.bin     (120 checks)
    python3 tools/gigamac_walk_msc_test.py gigamac.mscsb OUT.bin

(v3's main.pac / fighter_param.bin in, as v4: with DELAY_FRAMES 24 the command gives v4's files byte for byte.)

### The walk: a 20-frame pause

DELAY_FRAMES / `gm_walk_delay()` 24 -> 20; the step stays 50 frames and 46.433 units. walk_speed_max 0.6633 (46.433 /
70), WalkBrakeL's window 43.8 - 84.3 (`gigamac_walk.py` derives both). A cycle (two steps, two pauses): 140 frames
(2.33 s) at full tilt, 240 at half, ~373 at 0.3 (a step takes 50 / tilt frames, the pause always 20). Average speed at
full tilt 0.6633 units / frame (0.9287 within a step, 1.4581 peak). Measured on the rebuilt animation: step 1 moves on
motion frames 0 - 50, step 2 on 70 - 120 (46.434 / 46.433 units), still 50 - 70 and 120 - 140; the lead foot lands at
44 (left) and 114 (right).

### No walking off edges or platforms

Walk's pre (`func_698`) uses ground correction 2, "cliff stop" (every dash attack's, `StatusModule(0x5, 0, 0xF, 0x2,
...)`), instead of 3: on the MOTION kinetic he stops at the end of the ground he's on, stage edge or platform end,
through the steps and the pauses. WalkBrake (`func_699`) got the same (it also moves him by its animation; the user's
"cannot walk off"). Dash / Run keep 3 (they still go off into the air run); dropping through a platform (its own
status) and walking onto connected ground are unaffected. At an edge the step's animation goes on and he stays put:
he steps in place (the legs stride, his position held; the planted foot may look like it slides back a little), and
the explosion still goes off at the foot-plant. Not confirmed in game.

### The charge (`gm_bomb_update`, every frame from `func_82`)

`gm_bomb_t`: +1 a frame (60 = 1 s) up to 1200 (20 s) in every grounded status except Walk: Wait, Dash, Run,
TurnDash, TurnRun, RunBrake, Turn, WalkBrake, rolls and the spot dodge (grounded and not walking: they count),
attacks and smash charges, specials, grabs, shield, landings, a non-tumble ground flinch (Damage 0x45). Walk neither
builds nor drops it. Set to 0 by:
- leaving the ground: any status while the situation isn't the ground (air 2, the ledge 1: jumps, falls, aerials,
  the air dodge, the air run off a ledge, hanging on the ledge), and JumpSquat 0xA / Jump 0xB even on the ground;
- tumble, by status on the ground too: 0x47 DamageFly, 0x48 DamageFlyRoll, 0x49 WallDamage, 0x4A CeilingDamage, 0x4B
  floor bounce, 0x4C DamageFall, 0x4D / 0x4F DownBound, 0x4E DownSpot, 0x50 / 0x51 / 0x53 DownWait, 0x52 DownEat, 0x54
  DownStand, 0x55 DownForward / Back, 0x56 DownAttack, 0x57 DownDamage, 0x58; the shield-break launch 0x59 / 0x5A and
  its landing 0x5B; the techs 0x64 - 0x68 (in place, roll, wall, wall jump, ceiling);
- each explosion.
At 1200 the smash-charge flicker (`EffectModule(0x1f, 0x19)`, requested again in each status; off with `0x20` when the
charge drops) shows it's full: `gm_bomb_cue()` 0 turns it off.

### The explosion (`gm_bomb_walk` / `gm_bomb_go`, from Walk's exec)

Each step's lead-foot plant (motion frame 44 into the step: 44 and 114; the first exec at or past it, any tilt, held
at an edge too) sets one off centred on him, then the charge is 0 (so a step right after an explosion is the
minimum one). Everything is linear in k = charge / 1200. Three hitboxes (`AttackModule(0x272c)`, bone 0, Part 0: a
fighter is hit once, by the lowest id that reaches him), out 2 frames, then `AttackModule(0x2719)`:
- id 0, the explosion: radius 4.5 -> 47 (game units: 9 across, a bit under Kirby's ~10 height (his HeadN, the centre
  of his body, is at 6.1, his grounded item box 10 tall); 94 across = 3 x Giga Mac's 31.3 height (his model 28.75 x
  1.09)), centred min(radius, 14) above his feet; damage 6 -> 54 (the hitbox's own value: before the 1v1
  multiplier); angle Sakurai (361) below charge 300, 45 from 300; KBG 80 -> 65, BKB 40 -> 80; ShieldDamage 30 k^2;
  fire (5), explosion hit sound (0xB, level 1 / 2 / 3 at < 300 / < 900 / more), explosive type, no clang;
- id 1, the sourspot ring: radius 1.35 x, damage 0.6 x (3.6 -> 32.4), angle 361 / 40, KBG 70 -> 60, BKB 30 -> 60,
  the same ShieldDamage;
- id 2, the windbox: radius 1.5 x (beyond both), damage 0, angle 20, set knockback 30 -> 100 (KBG 100), flinchless,
  no hitlag / hit graphic, through shields: the game's own windbox (a 0-damage flinchless hitbox, as Latias and
  Latios' and Sheik's grenade's).
- all three: facing restriction 5 (launched away from the explosion's centre, as Aether's rising hitbox), the game's
  team rules (friendly fire off), never himself. Sizes are written / 1.09 (the game multiplies by his scale).
- the effect: Bomb Explosion (common 0x1000017) at the centre, size sourspot radius / 8 (a Bob-omb's 16 radius blast
  is size 2); the sound and the quake below.

| charge | hitbox | damage | angle | KBG | set KB | BKB | radius | ShieldDmg | shield damage (x1.19) | knockback at 0 % (weight 100) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | main | 6.0 | 361 | 80 | 0 | 40 | 4.50 | 0 | 7.1 | 57 |
| 0 | sourspot | 3.6 | 361 | 70 | 0 | 30 | 6.08 | 0 | 4.3 | 44 |
| 0 | windbox | 0 | 20 | 100 | 30 | 0 | 6.75 | 0 | - | set 30 |
| 300 (5 s) | main | 18.0 | 45 | 76 | 0 | 50 | 15.12 | 2 | 23.8 | 83 |
| 300 | sourspot | 10.8 | 40 | 68 | 0 | 38 | 20.42 | 2 | 15.2 | 57 |
| 300 | windbox | 0 | 20 | 100 | 48 | 0 | 22.69 | 0 | - | set 48 |
| 600 (10 s) | main | 30.0 | 45 | 73 | 0 | 60 | 25.75 | 8 | 45.2 | 122 |
| 600 | sourspot | 18.0 | 40 | 65 | 0 | 45 | 34.76 | 8 | 30.9 | 73 |
| 600 | windbox | 0 | 20 | 100 | 65 | 0 | 38.62 | 0 | - | set 65 |
| 900 (15 s) | main | 42.0 | 45 | 69 | 0 | 70 | 36.37 | 17 | 70.2 (breaks) | 172 |
| 900 | sourspot | 25.2 | 40 | 63 | 0 | 53 | 49.11 | 17 | 50.2 (breaks) | 95 |
| 900 | windbox | 0 | 20 | 100 | 83 | 0 | 54.56 | 0 | - | set 83 |
| 1200 (20 s) | main | 54.0 | 45 | 65 | 0 | 80 | 47.00 | 30 | 100.0 (breaks) | 229 |
| 1200 | sourspot | 32.4 | 40 | 60 | 0 | 60 | 63.45 | 30 | 74.3 (breaks) | 118 |
| 1200 | windbox | 0 | 20 | 100 | 100 | 0 | 70.50 | 0 | - | set 100 |

Centre height: 4.5 at charge 0, 14 from about 115 frames on. Shield damage assumes Smash 4's (damage + ShieldDamage) x
1.19 against 50 shield HP (common params 0x20000CA / 0x20000C2); the knockback column is Smash 4's formula without
the 1v1 multiplier or rage: the full one (229 at 0 %) is well past what KOs from mid-stage, the minimum (57) is a
solid launch that doesn't KO at low %.

**Staling:** none. The hitboxes are made in Walk, whose status data's attack log (the 6th value of
`StatusModule(0x2713)`) is 0. At each status change the game sets the attack power (AttackModule vt +0x3E4) to
exactly 1.0 for a status whose log category isn't 2 (`0x02E861F0`, called from the status set-up `0x02E86408`) and
only for category 2 adds the move to the stale queue and asks the queue for its factor (`0x02E87074`: 1 - the
matching slots' factors, + the 0.05 freshness bonus for a move not in it; fighter_param_etc g04). So the explosion is
never staled, gets no freshness bonus and never enters the queue. No new ACMD command, so Sm4shCommand is unchanged.

**Sound:** the common se bank (row 0, ids without a row, which every fighter's scripts play from: his own MSC plays
0x47 there), so it is always loaded; the ids are the vanilla items' explosions in that bank (read from their sound
scripts): 0x51 below charge 400 (Link's / Toon Link's bombs, the homing missile: the smallest blast), 0x50 from 400
(Bob-omb, crates, capsules), 0x52 from 900 (X Bomb, Dolphin Bomb, Electrode: the biggest). No volume control from
MSC; the small steps get the small bomb. The walk's own footstep sounds (its sound script) are kept.

**Screen shake** (**v11: wrong, fixed**: kind 1 is a continuous quake that nothing stopped, "GigaMac v11"; v11 uses
the one-shot kinds 3 - 7): the game's camera quake (`CameraModule(0x3, kind)`, ACMD QUAKE; Bob-omb's blast uses 5): XS (1)
below 300, S (2) 300 - 599, M (3) 600 - 899, L (4) 900 - 1199, XL (5) at the full 1200. (Kind 6 also exists in
Little Mac's own MSC but isn't documented; 5 is the strongest named level.)

### The walking armor (18 %)

The game's damage-based armor, as Little Mac's smash attacks set theirs (`DamageModule(0xB, mode, threshold)`, slot
0; his smashes use mode 2, knockback-based, from his param): mode 3 with threshold 17.99 (`gm_bomb_armor_dmg()`):
the game's check (`0x02C24C88`, run in unicorn by `tools/edge_armor_test.py`) skips the flinch when the hit's damage
<= the threshold, so under 18 % no flinch (the damage is still taken; the walk and the next explosion go on), 18 % or
more as normal. Grabs aren't hits: not stopped. Off when he enters Walk; on (one call) the first frame the walk's
motion has gone past frame 0, i.e. once his first stride has moved him (the animation's root moves from frame 0); then
kept for the rest of the walk, steps and pauses; off in Walk's exit (`func_768`: stopping, the brake, turning,
dashing, jumping, attacking, a flinch). Each new Walk (after WalkBrake, a turn, ...) starts without it. The compared
damage is the hit record's (+0xC, next to the knockback +0x10 the knockback armor compares) that the DamageModule is
handed; whether the 1v1 multiplier is already in it isn't traced (most likely yes: the record's knockback is the
final one).

### Not confirmed in game (v8)

- MSC-made hitboxes (`AttackModule(0x272c)`) outside an ACMD move; the windbox's push; facing restriction 5 on an
  explosion; the explosion effect's size against the hitbox.
- Ground correction 2 on the MOTION-kinetic walk (that he stops cleanly at the edge, how the blocked step looks).
- The sound ids' tiers by ear; the full-charge flicker in every status.

## GigaMac v9: explosions push the way he walks; a shield is held until he arrives

Built on v8 (its executable, `main.pac` and `fighter_param.bin` unchanged). Only `gigamac.mscsb` changes. The user's
words: "Giga Mac's explosions should also have high shieldstun and push toward the direction that he's walking in so
that if he continues walking, he'll end up right next to the opponent a few frames after they can act".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb      (135 checks: v8's, the facing, the v9 timing table)

### The push direction: facing restriction 3

All three hitboxes (main, sourspot, windbox) now use facing restriction 3 (v8 used 5: away from the centre). The
angles are kept: 361 / 45 for the main hitbox, 361 / 40 for the sourspot, 20 for the windbox. They now count from his
facing, so a hit or a shield is pushed the way he walks, whichever side of him the opponent is on.

From the exe (base 0dd953f0):
- **The side function.** It is `0x02C22684` (DamageModule vt +0x54, vtable `0x1012B71C`). The shield-hit handler
  also calls it directly (`0x02E35AC4`). It switches on the attack data's facing restriction (+0x4F) and returns the
  victim's LR:
  - 0: by position (the attacker's AttackModule vt +0x15C x against the victim's x).
  - 1: by the attack's speed (vt +0x17C -> +0x5C); falls back to 0 when that is about 0.
  - 2: the victim's own LR.
  - **3: minus the attacker's LR** (AttackModule vt +0x29C = `0x02C09870` -> +0xB0).
  - 4 and 6: plus the attacker's LR.
  - 5: the hitbox's centre (vt +0x174) against the victim's x.
  - 7: -1. 8: +1.
- **Where the attacker's LR comes from.** AttackModule +0xB0 is his facing. It is written every frame at
  `0x02C09A94` by `0x02C09908`, which the fighter's update calls at `0x02E40D74`. Its source is the update record
  +0xC, filled at `0x02E40CC8` from the fighter's vt +0x244 (facing).
- **The launch.** The hit info keeps that LR at +0xAC (`0x02C22B9C`). The launch's vx = speed x cos(angle) x -LR
  (`0x02C257A0`, `fneg`). With restriction 3 that is +his facing.
- **On a shield.** The handler stores the LR at fighter +0x756C (negated for restriction 6, `0x02E35AC8` -
  `0x02E35ADC`). It is copied to WorkModule float 0x100000C at `0x02E362A0`, and func_460 pushes along -(that).
  That is again his facing.
- **The spreadsheet.** `Sm4sh_params__Facing_Restriction.csv` describes the victim's resulting facing: 3 is "opposite
  to the attacker's facing", so the victim faces him and is launched away from him the way he faces. 4 ("same", as
  back airs) would face them away from him. This matches the code.

### Shield stun, pushback and hitlag: the game's formulas

| what | formula | where |
|---|---|---|
| hitlag | int((damage x 0.3846154 + 5) x mul), max 30 (battle_object +0x90 / +0x94 / +0x8C at `[0x102FDC70]`); 0 for a no-hitlag hitbox (data +0x52) | `0x02C26724` via `0x02C2678C` (r6 = 1) |
| hitlag on a shield | if mul > 1: max(0.8 x mul, 1) (fighter_param_common 0xD34) | shield handler `0x02E35794` |
| what the victim's MSC is handed | the frame's highest damage at fighter +0x7568 (`0x02E35AA0`) -> WorkModule float 0x100000B (`0x02E36290`); the LR as above (0x100000C) | `0x02E35794` |
| projectile flag | 0x20000075 is set only for weapon / item records (category 1 / 4); a fighter's hitbox (his) is not a projectile | `0x02E35900` - `0x02E35A64` |
| shield stun | int(damage x 0.58 (0x20000CC) [x 0.5 projectile, 0x20000CE] [x 0.66 power shield, 0x20000D7] + 4 (0x20000CD)) -> work int 0x11000009 | the victim's func_460 |
| the stun's count | func_415 takes 1 a frame out of hitstop; func_414 leaves guard damage at 0 (to Guard 0x1C if the shield is held, else GuardOff 0x1D) | func_414 / func_415 |
| pushback | min(unrounded stun part x 0.09 (0x20000D0) [x 0.15 power shield], 1.3 (0x20000D1)) x -(0x100000C): energy 4 type 0xB (`KineticModule(0xe, 4, 0xb, v, ...)`) | func_460 |
| pushback's brake | ground_brake (fighter_param 7) x common 0x2000121 (1.0) a frame; reset `0x02E83AA8` (type 0xB case `0x02E83EFC`), update `0x02E84348` -> `0x02C4E030` | energy vtable `0x1012C4D0` |
| attacker side | the same hitlag (with the shield rule when record +0x23 == 2) -> fighter +0x7550; his own pushback (+0x755C = damage): energy 4 at -(damage x 0.04 + 0.025) x +0x7560, under status-flag conditions (`0x02E371A0` - `0x02E37208`) | `0x02E36860` - `0x02E36B90` |

The game's own values for the explosion (Mario, ground_brake 0.045):

| charge | hitbox | damage | shield damage (x1.19) | hitlag | stun | pushback speed (distance) |
|---|---|---|---|---|---|---|
| 0 | main | 6.0 | 7.1 | 7 | 7 | 0.67 (5.4) |
| 0 | sourspot | 3.6 | 4.3 | 6 | 6 | 0.55 (3.6) |
| 300 | main | 18.0 | 23.8 | 11 | 14 | 1.30 (19.4) |
| 300 | sourspot | 10.8 | 15.2 | 9 | 10 | 0.92 (9.9) |
| 600 | main | 30.0 | 45.2 | 16 | 21 | 1.30 (19.4) |
| 600 | sourspot | 18.0 | 30.9 | 11 | 14 | 1.30 (19.4) |
| 900 | main | 42.0 | 70.2 (breaks) | 21 | 28 | 1.30 (19.4) |
| 900 | sourspot | 25.2 | 50.2 (breaks) | 14 | 18 | 1.30 (19.4) |

These are far too short for him to reach them: a step is 50 frames, plus a 20-frame pause. So v9 sets both from MSC.

### The mechanism (`gm_bomb_shield_start` / `gm_bomb_track`; no exe change)

The tool is the base exe's position variables (docs/position-variables.md, `tools/position_vars_cave.py`;
`position_vars_test` passes on base 0dd953f0). Every fighter slot's x / y / facing, hitstop and status can be read, and
its q7 can be written (`0x0F0000A0 + 8 x (slot + 3) + 7`):
- **1000 + n** sets its shield stun left (work int 0x11000009) to n. Sephiroth's `edge_s4_push` uses this, and it
  worked in game (fighters/edge/README.md, test 153).
- **A value under 1000** makes its energy 4 again with that speed: the guard-damage pushback, as func_460 makes it.

**At the explosion** (`gm_bomb_go` -> `gm_bomb_shield_start`):
- It records his facing, his y, and the push's end: ex = his x + `gm_bomb_far()` along his facing.
- `gm_bomb_far()` = one step (46.4333, `tools/gigamac_walk.py` STEP_DIST) + `gm_bomb_near()` (12).
- It records the reach: 1.5 x the radius (the windbox) + 20.
- It records the game's own stun for the main hitbox: `gm_bomb_nat`.

**Finding the shields** (`gm_bomb_track`, from the per-frame hook `func_82`, which runs during hitlag too). For his
first 4 frames out of hitstop after the explosion, a slot is tracked when all of these hold:
- It is present and is not him.
- It is in guard damage (status 0x1E = 30) and in its hitlag.
- It is in front of him, within the reach.
- It is within 8 of his y.

So only this explosion's shield hits are tracked. Fighters behind him, on a platform, or already in guard damage from
something else are left to the game.

**Every frame**, for each tracked slot:
- **The push.** Out of its hitlag, its pushback energy is rewritten to clamp(0.15 x the distance left, 0.8, 3) along
  his facing, until it is within 0.5 of ex. It is also held (speed 0) if it stopped short: a ledge or a wall.
- **The stun.** Its stun left is set to (his frames until his centre is `gm_bomb_near()` from theirs) - `gm_bomb_lead()`
  (4), clamped to [0, 120]. While it is still sliding, the target is ex; after that it is where it actually is.
- **His frames until arrival.** `gm_bomb_eta` walks his motion forward:
  - The step's eased displacement is d(u) = (1 - cos πu) / 2 x 46.4333.
  - Its inverse is `gm_bomb_frame`, via atan2(sqrt(1 - x^2), x).
  - Steps run at the step rate he is actually walking at (`gm_bomb_rate`, measured from the motion frame each step
    frame), and pauses at 1.0.
  - So it follows the stick: full tilt, half tilt, or a change mid-way.
- **When it ends.** It stops tracking a slot that leaves guard damage (it can act) or is gone.

**If he stops walking** (WalkBrake, a turn, a jump, getting hit ...), every tracked shield still in guard damage
gets the game's own stun back, minus what has passed: max(0, nat - elapsed). Then it can act as it normally would.

**"Right next to"** = centres 12 apart. That is his chest's front (~6: 4.7 x 1.09 + 0.9) plus a mid-size fighter's
half body (~6). Bigger or smaller fighters end up a little closer or further apart, body to body.

With his walk, an explosion at a foot plant puts the shield one step + 12 ahead. His next foot plant (the next
explosion's) is one step on, so it comes 12 from it. The stun set at full tilt is 66 (70 frames to the plant - 4).
At half tilt it is 115. Both are far above the game's 6 - 28.

### Timing (`tools/gigamac_bomb_msc_test.py`: the MSC run with a mock shielder, both update orders)

Mario shields x0 in front of him (centre to centre) when his foot plants. Frames count from the start of the walk:
the explosion is at frame 48.
- **acts**: Mario's first frame out of guard damage.
- **arrives**: the first frame Giga Mac's centre is 12 or less from Mario's.
- **arrive - act**: the "gm first" / "victim first" update orders.

| tilt | charge | x0 | hitbox | hitlag | pushed to (x) | stun set | acts | arrives | arrive - act | gap when it acts | gap at his next plant (frame) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0 | 1 | main | 7 | 103.4 | 66 | 121 | 125 | 4 / 3 | 14.4 | 11.8 (125) |
| 1.0 | 0 | 12 | main | 7 | 103.1 | 66 | 121 | 125 | 4 / 3 | 14.1 | 11.5 (125) |
| 1.0 | 0 | 15.2 | sour | 6 | 103.1 | 66 | 120 | 124 | 4 / 3 | 14.1 | 11.6 (124) |
| 1.0 | 300 | 1 | main | 11 | 103.4 | 66 | 125 | 129 | 4 / 3 | 14.4 | 11.8 (129) |
| 1.0 | 300 | 20 | main | 11 | 103.6 | 66 | 126 | 130 | 4 / 3 | 13.9 | 12.0 (129) |
| 1.0 | 300 | 30 | sour | 9 | 103.1 | 66 | 123 | 127 | 4 / 3 | 14.1 | 11.5 (127) |
| 1.0 | 600 | 1 | main | 16 | 103.4 | 66 | 130 | 134 | 4 / 3 | 14.4 | 11.8 (134) |
| 1.0 | 600 | 30 | main | 16 | 103.1 | 66 | 130 | 134 | 4 / 3 | 14.1 | 11.5 (134) |
| 1.0 | 600 | 43.9 | sour | 11 | 103.7 | 66 | 126 | 130 | 4 / 3 | 14.0 | 12.1 (129) |
| 1.0 | 660 | 20 | main | 17 | 103.6 | 66 | 132 | 136 | 4 / 3 | 13.9 | 12.0 (135) |
| 1.0 | 660 | 46.8 | sour | 12 | 103.2 | 66 | 126 | 130 | 4 / 3 | 14.2 | 11.6 (130) |
| 0.5 | 0 | 12 | main | 7 | 102.8 | 115 | 212 | 216 | 4 / 3 | 13.1 | 11.5 (217) |
| 0.5 | 300 | 20 | main | 11 | 103.3 | 115 | 218 | 222 | 4 / 3 | 12.9 | 12.0 (221) |
| 0.5 | 600 | 30 | main | 16 | 102.8 | 115 | 221 | 225 | 4 / 3 | 13.1 | 11.5 (226) |
| 0.5 | 660 | 45 | sour | 12 | 103.0 | 115 | 218 | 222 | 4 / 3 | 13.0 | 11.7 (222) |

Over all 38 cases in the test (5 charges x up to 6 distances x 2 tilts x 2 orders), he arrives 3 - 4 frames after
it can act. When it acts he is 12.9 - 14.4 away, and at his next plant he is 11.5 - 12.2 away. The same holds for a
low-traction shielder (ground_brake 0.024).

From charge ~670 the main hitbox breaks a full shield; from ~900 the sourspot does too. A broken shield isn't in
guard damage, so it isn't tracked.

Everything counts from his hitlag: the explosion's hitlag (6 - 17 frames) holds both of them, so a bigger charge only
shifts the table later.

### The next explosion (his next foot plant)

- **The charge.** Walking neither builds the charge nor drops it, and the explosion reset it, so the next one is
  always the minimum: main 4.5, sourspot 6.08, windbox 6.75.
- **His arrival.** At full tilt he arrives at that plant, or 1 frame after it, with centres 11.5 - 12.2 apart.
- **If it is still shielding** (it may have held shield through its 3 - 4 free frames), the sourspot reaches Mario's
  full shield (9.6). It is hit again, tracked again, pushed one more step on, and stunned until his next arrival. A
  held shield is walked across the stage this way. It gets 3 - 4 frames between explosions to act: jump, roll, an
  out-of-shield option, or dropping shield. Each hit is 4.3 shield damage, so a full shield takes ~11 of them.
- **If it dropped its shield and stays there**, its body (half width ~4 for Mario) is 7.5 - 8.2 from his centre.
  That is past the sourspot (6.08) and the windbox (6.75), so the minimum explosion misses it. A fighter whose half
  width is over ~6 (Bowser, DK, Ganondorf ...) gets hit by the sourspot (3.6 %, launched forward).

### Hit, not shielded (not redesigned; formulas from battle_object, not run in game)

Launched along his facing. Take charge 0 at 0 % (main hitbox, 6 %, knockback ~57, weight 100):
- A grounded 361 under 60 knockback gives angle 0, so it slides along the ground.
- Hitstun is int(57 x 0.4) - 1 = 22. Launch speed is 57 x 0.03 = 1.71, slowing by 0.051 a frame.
- Hitlag is 7 frames, then 22 frames of hitstun. Over that time it slides ~25.8 further ahead (still moving at ~0.59).
- Meanwhile he has finished his step and is 4 frames from the end of his pause.
- So when it can act, its centre is ~30 ahead of his (from ~6 at the explosion). He comes within 12 about 29 frames
  later, if it doesn't move.

From about charge 300 the angle is 45, and the higher knockbacks send it much further. So the hit case doesn't line up
with his walk the way the shield case does, and it isn't meant to.

### Not confirmed in game (v9)

- **Facing restriction 3 in game**: a hit and a shield pushed the way he faces, from either side. The code and the
  spreadsheet agree.
- **The q7 speed write (< 1000)** has not been used in game yet: the position-vars cave's pushback remake. The stun
  write (>= 1000) is the one Sephiroth's test 153 confirmed.
- **The timing is the MSC's own, run against a mock shielder.** Not modelled:
  - the frame order between his hook and their status (±1 frame, both orders are in the table);
  - the game's shield decay during a long stun (the shield shrinks while held; the test uses a full shield);
  - his own pushback on a shield, if any applies in Walk (MOTION kinetic). It would shift him back a little and make
    him arrive later, not earlier.
- **"Next to" = centres 12** is an estimate from the bone sizes. Mario-size fighters were the target.
- **A wall, a ledge or a slope in the push.** A shield that stops short is held where it stops, and its stun is
  counted to that spot. Whether guard-damage pushback can carry it off a ledge hasn't been checked; if it can, it
  falls out of guard damage and is no longer tracked. (It could: v9's slide went up to 3 a frame. v10 below.)
- **The damage the victim is handed** (+0x7568) may include the 1v1 multiplier; the natural stun (only used when he
  stops walking) assumes the hitbox's own value.
- **Two Giga Macs** share these globals (as v8's charge does: the MSC's globals are per script file).

## GigaMac v10: no shield is pushed off an edge

Built on v9 (its executable, `main.pac` and `fighter_param.bin` unchanged). Only `gigamac.mscsb` changes. The user's
words: "Please make it so the shieldstun from the explosions don't allow opponents to be pushed off of edges
(Sephiroth's pushes opponents off in the edge slip animation, as does any move with shield push)".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb      (162 checks: v9's, the edge table, the windbox)

### How a shield goes off an edge (base exe 0dd953f0, read in GigaMac v7's `cross_f.rpx`)

- **Every guard status stops at the end of its floor.** The pre scripts of GuardOn / Guard / GuardOff / GuardDamage
  (`func_388` - `func_391`, `StatusModule(0x5, 0, 0xF, 0x2, ...)`) all use ground correction 2, the cliff stop
  (every dash attack's, and his Walk's since v8).
- **The MSC's correction is the GroundModule's.** `GroundModule(0x2710, k)` (fighter GroundModule handler
  `0x02C3A454`, case `0x02C3A604`) calls the module's set_correct (vt +0x6C = `0x02C36458`) with the same k. The
  status's own (StatusModule +0x78, native-notes "Leave_Ground_Cancel") uses the same kinds. Kind 2 stores 2 at the
  ground collision's +0x200 (both directions, as read from kind 3's use of it).
- **The correction update runs every frame.** `0x02C3443C`, called from the ground pre-step at `0x02C35CF4`,
  switches on the kind (GroundModule +0x28):
  - 1: no stop.
  - 2: the cliff stop is on (+0x248 bit 0x40 set) unless vt +0x5E4 says otherwise.
  - 3: on, one direction, by the speed's sign (+0x200 = 1 / 0 / 2 at +-0.75).
  - 4: the +0x238 = 3 variant. 5 / 6: air.
- **The fighter's vt +0x5E4 is `0x02E780F0`.** Unless work flag 0x20000073 is set, it reads energy 4 (KineticModule
  vt +0x54(4): the damage energy, which DI turns and the guard pushback uses). While that energy is on, and its speed
  (x^2 + y^2) is over a limit squared, it returns 1: **the cliff stop is off**. The limit is common float 0x200030F
  (2.0) in statuses 0x1B - 0x1E (`0x02E78178`: status - 0x1B < 4), and 0x2000125 (0.9) in any other. Otherwise it
  falls back to `0x02C3D0FC` (an energy chosen at GroundModule +0xBC, else the AreaModule's: a stage's wind or
  conveyor zone).
- **The edge stop itself** is `0x02D622E4` (from `0x02D62B9C`), run only while +0x248 bit 0x40 is set. It follows the
  floor line to its end vertex: the next line is followed only if it is a floor (line attribute 0x800), and a wall
  (0x200) or nothing stops it. The passable bit (0x2000) isn't tested, so a soft platform's end stops it the same.
- **Off the floor, it is the edge slip.** The situation turns to air, and GuardDamage's loop (`func_414`:
  `global18 == 2`) goes to MissFoot 0x7D when `GroundModule(0x2727)`, else DamageFall 0x4C. Guard / GuardOn /
  GuardOff do the same (native-notes "Leave_Ground_Cancel").

So a shield is pushed off an edge exactly when its energy 4 is faster than 2.0. The game's own guard pushback never
is: func_460 caps it at 1.3 (common 0x20000D1). Sephiroth's forward smash push (fighters/edge, test 153) and v9's
slide are faster: both are 0.15 x the distance left, up to 3. That is the edge slip the user saw.

### The fix (MSC only; no exe change)

Every push these explosions can give a shield stays under 2.0. The game's own cliff stop then holds it at the end of
whatever floor it is on: a stage edge, a platform's end, a soft platform's end.

| push source | v10 |
|---|---|
| v9's controlled slide (q7 < 1000) | 0.15 x the distance left, from 0.8 up to `gm_bomb_vmax()` = 0.9 x common 0x200030F = **1.8** (v9: 3). The 2.0 is read from the game (`gm_bomb_vguard()`; 2.0 if it reads 0). |
| the game's own pushback from the explosion: before his takeover (the hitlag, the first frame out of it), on a shield he doesn't track (behind him, on a platform), and after he stops walking | unchanged: func_460's at most 1.3 (0x20000D1). When he stops (or is stuck, below), the energy still holds his last write, 1.8 at most, braking. |
| the windbox (unblockable, flinchless: it reaches the body of a fighter in a guard status, and its set knockback goes to energy 4 as speed KB x 0.03, battle_object 21) | its set knockback (design 30 -> 100 with the charge: 0.90 - 2.68 a frame on weight 100) is capped at `gm_bomb_wind_safe()` = **37** for that explosion when another fighter whose body it can reach is in a guard status (0x1B - 0x1E) or holds shield on the ground (`gm_bomb_guard_near`: within the windbox's radius + 14 of its centre, from that fighter's middle 8 above its feet; on any level, a platform too). It is checked when the explosion is made, and again on the windbox's second frame (made again at 37 if a shield came into reach). 37 gives ((37 / 2 + 1) x 1.4 x 200 / 160 + 18) x 1.15 = 59.9 knockback on a weight-60 fighter at full rage: 1.80 a frame. With no shield in reach the windbox is v8's. |

### The stun when an edge stops it short (`gm_bomb_track`)

- **v9 already counts it to where it stops.** It notices the stop (the slot's X still for a frame while sliding),
  writes speed 0, and from then on counts his frames to centres 12 from where it actually is. So the shield can still
  act 3 - 4 frames before he arrives.
- **He can always get there on the same floor.** His Walk stops at the same floor's end (v8). The shield's centre is
  at most at that end, so the spot 12 short of it is before the end. He steps in place only past it.
- **"He is there first."** When an edge stops it so near him that he gets within 12 before the game's own stun would
  end, it keeps the game's own stun (what's left of it, `gm_bomb_nat - gm_bomb_el`) and acts when that ends: the stun
  written is never under it now. In the table this is x0 + E up to about 13.6: he is still 1.6 from his plant's end,
  then pauses 20 frames.
  - This is a choice. The lead rule there would be 0 frames: the explosion on a shield at an edge would give no
    shield stun at all.
- **He can't get there.** His own floor ends before the spot (another floor, a gap), or a wall or a body stops him.
  A step frame that should move him over 0.3 doesn't move him a tenth of that, 3 frames in a row (`gm_bomb_stk`,
  `gm_bomb_stuck()`). Then the shield gets the game's own stun left (0 by then) and the tracking ends, as when he stops
  walking (`gm_bomb_release`, v9's release made a function). So the stun always ends.

### Edge timing (`tools/gigamac_bomb_msc_test.py`, mock shielder, both update orders)

The shielder's floor ends E past where it stood when hit (his too: the same floor). The model's edge rule: held at the
end at 2.0 a frame or slower, off the floor (MissFoot) faster. The test checks that rule both ways (3.0 and 2.05 go
off; 1.8 and 1.3 are held).

Columns:
- frames count from the walk's start: the explosion is at 48 at full tilt, 90 at half tilt;
- **own end**: when the game's own stun would end;
- **arrives**: the first frame he is 12 from it while it is held;
- **rule**: "lead" (it acts 3 - 4 frames before he arrives) or "own" (he is there first: the game's own stun).

Charge 300 (main hitbox, hitlag 11, the game's stun 14):

| tilt | x0 | E | held at (past where hit) | top speed | off? | acts | own end | arrives | arrive - act (gm / victim first) | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 1 | 0 | 0 | 1.80 | no | 73 | 73 | 60 | -13 / -14 | own |
| 1.0 | 1 | 6 | 6 | 1.80 | no | 73 | 73 | 64 | -9 / -10 | own |
| 1.0 | 1 | 20 | 20 | 1.80 | no | 94 | 73 | 98 | 4 / 3 | lead |
| 1.0 | 1 | 40 | 40 | 1.80 | no | 109 | 73 | 113 | 4 / 3 | lead |
| 1.0 | 12 | 0 | 0 | 1.80 | no | 73 | 73 | 60 | -13 / -14 | own |
| 1.0 | 12 | 6 | 6 | 1.80 | no | 91 | 73 | 95 | 4 / 3 | lead |
| 1.0 | 12 | 20 | 20 | 1.80 | no | 103 | 73 | 107 | 4 / 3 | lead |
| 1.0 | 12 | 40 | 40 | 1.80 | no | 117 | 73 | 121 | 4 / 3 | lead |
| 1.0 | 20 | 0 | 0 | 1.80 | no | 93 | 73 | 97 | 4 / 3 | lead |
| 1.0 | 20 | 6 | 6 | 1.80 | no | 98 | 73 | 102 | 4 / 3 | lead |
| 1.0 | 20 | 20 | 20 | 1.80 | no | 108 | 73 | 112 | 4 / 3 | lead |
| 1.0 | 20 | 40 | 38.2 (the push's end) | 1.80 | no | 125 | 73 | 129 | 4 / 3 | lead |
| 0.5 | 1 | 0 | 0 | 1.80 | no | 115 | 115 | 102 | -13 / -14 | own |
| 0.5 | 1 | 6 | 6 | 1.80 | no | 115 | 115 | 106 | -9 / -10 | own |
| 0.5 | 1 | 20 | 20 | 1.80 | no | 155 | 115 | 159 | 4 / 3 | lead |
| 0.5 | 1 | 40 | 40 | 1.80 | no | 185 | 115 | 189 | 4 / 3 | lead |
| 0.5 | 12 | 0 | 0 | 1.80 | no | 115 | 115 | 102 | -13 / -14 | own |
| 0.5 | 12 | 6 | 6 | 1.80 | no | 149 | 115 | 153 | 4 / 3 | lead |
| 0.5 | 12 | 20 | 20 | 1.80 | no | 173 | 115 | 177 | 4 / 3 | lead |
| 0.5 | 12 | 40 | 40 | 1.80 | no | 202 | 115 | 206 | 4 / 3 | lead |
| 0.5 | 20 | 0 | 0 | 1.80 | no | 154 | 115 | 158 | 4 / 3 | lead |
| 0.5 | 20 | 6 | 6 | 1.80 | no | 164 | 115 | 168 | 4 / 3 | lead |
| 0.5 | 20 | 20 | 20 | 1.80 | no | 184 | 115 | 188 | 4 / 3 | lead |
| 0.5 | 20 | 40 | 38.2 (the push's end) | 1.80 | no | 217 | 115 | 221 | 4 / 3 | lead |

Charges 0 (stun 7) and 600 (stun 21) give the same picture: 64 cases in all (3 charges x 3 x0 x 4 E x 2 tilts), each in
both orders.
- No shield leaves its floor; the top speed is 1.80.
- Every case with x0 + E over 14 keeps v9's lead: 46 of the 64 cases, all 4 / 3.
- The other 18 are "own" (x0 1 / E 0, x0 1 / E 6, x0 12 / E 0 at each charge and tilt). At charge 600 they act at
  its stun's end (85 at full tilt, 127 at half).
- The gap when it acts is 13 - 17.4 in "lead" rows.

Also in the test:
- **The game's own pushback alone** (1.3, a shield 0.5 from the end): held.
- **He stops walking mid-slide** (3 frames after the hitlag, its floor ending 6 / 20 on): it slides on alone at
  the speed left (1.8 at most, braking), is held at the end, and acts with the game's stun.
- **A platform** (both on it, 30 up, its end 6 on): held there, it acts 3 - 4 frames before he arrives.
- **His floor ends first** (8 past where it was hit; its own floor goes on): he steps in place, the stuck check
  releases it 3 frames later, and it acts the frame after (the game's stun was over).
- **The windbox** is capped (37) with a shield 40 in front, 40 behind, in guard damage, on a platform 30 up, or the
  shield button held on the ground. It is not capped (100) for the button held in the air, a shield out of reach
  (100 on), nobody shielding, or no other fighter. At charge 0 it stays 30 (under the cap). A shield that appears on
  the windbox's second frame gets the windbox alone made again at 37, then cleared the frame after.

**v9's open-stage table, rerun:** every case still has the shield acting 4 / 3 frames before he arrives (38 cases).
The frames move by -1 to +2 (the slower slide). At his next plant the centres are 11.6 - 12.2 apart.

### Platforms and slopes

- **His level** (tracked: he walks on the same platform). Its end stops the slide the same as a stage edge, and he
  stops at the same end.
- **Above or below him** (not tracked; e.g. a shield on a platform the explosion reaches). It gets only the game's own
  pushback (1.3 at most), and the windbox cap if the windbox can reach it, so its cliff stop holds at the platform's
  end.
- **A soft (drop-through) platform.** Its end stops it the same way: the edge stop doesn't test the passable bit.
  (Pressing down drops through a soft platform from shield anyway; that's the player's choice, not a push.)
- **A slope.** The edge stop follows a floor line into the next one while that is a floor, so a slope that continues
  isn't an edge: the shield slides on down (or up) it on the ground. The end of a sloped floor stops it like a flat
  one. The slide's speed is written as world X (q7); on a slope the ground correction keeps it on the line, and the
  2.0 limit is on the energy's speed, which is X only. The slope-specific parts of `0x02D622E4` (its +0x278 /
  +0x270 tests) weren't read in detail.

### Not confirmed in game (v10)

- **Read from the exe, not seen in game:** the 2.0 guard limit and its use. The user's report fits it: Sephiroth's
  push up to 3 goes off, and v9's slide is the same.
- **The windbox's push on a fighter in a guard status.** That an unblockable flinchless hit puts its knockback on
  energy 4 (at KB x 0.03) wasn't traced to the store. The cap is a safe bound either way.
- **Its side effects:**
  - with a shield in reach, everyone else in that explosion's windbox gets the weaker push too;
  - making the windbox again on its second frame is assumed to keep the part's hit list (one hit per target).
- **Weight 60 and full rage** are the bound. Ported fighters lighter than 60 could get a little over 1.8 (still under
  2.0 down to weight ~37).
- **The order of updates.** Whether his write lands before the shield's correction update in the same frame isn't
  modelled (both orders are in the table). Each speed written is under the limit, so the order doesn't matter for the
  edge.
- **Bodies.** Fighters pushing each other apart isn't modelled: in the "own" rows his centre walks onto the shield's
  at the end in the mock. In game the bodies push apart, and the shield's cliff stop holds it at the end against that
  push too (a push is a speed under 0.9 / 2.0, assumed).
- **The release with nothing left.** When he is stuck after the game's own stun would have ended, the shield acts the
  frame after: it was only still in guard damage because of his hold.

## GigaMac v11: one shield stun, one push; the explosion at the foot; the stride lock; dash, ledge run, momentum

Built on v10 (its executable, `main.pac` and `fighter_param.bin` unchanged). Only `gigamac.mscsb` changes. The user's
words: "I just want the shieldstun in all cases to be the same number and have the same pushback, pushback in the
direction he's facing so that if he does continue to walk, he will reach his opponent", "I also want the shieldstun
pushback to look natural for the opponent", "After an explosion, the screen continues shaking until Giga Mac is KO'd,
then continues after he respawns", "make the explosion closer to the front of Giga Mac's leading foot during his
stride and that once he's in the air during the stride, he can't act out of it until after he lands", "make his dash
accelerate him much slower", "his ledge dash still moves him very fast off stage, not matching his ground dash",
"make it so he conserves momentum during aerials/jumps out of ledge running (like rolloff does)".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c FIGHTER_PARAM.bin   (172 checks)
    python3 tools/gigamac_walk_msc_test.py gigamac.mscsb FIGHTER_PARAM.bin                              (stride lock)
    python3 tools/gigamac_dash_msc_test.py gigamac.mscsb      (build-up, ledge run, momentum)
    python3 tools/gigamac_airrun_msc_test.py gigamac.mscsb

### Shields: 44 frames of shield stun and a 22-unit push, every time

Every shield an explosion hits (anything below a shield break) gets **44 frames of shield stun** (counted after its
hitlag; it can act on the 45th) and is **pushed 22 units** the way he faces. The same for every charge, distance,
tilt, side, and whether he keeps walking or not. v9 / v10's scheme is gone: no per-frame stun count, no give-back when
he stops, no floor at the game's own stun, no stuck release, no rate measurement (`gm_bomb_eta`, `gm_bomb_dist`,
`gm_bomb_frame`, `gm_bomb_release` and their globals are removed).

**The mechanism** (`gm_bomb_shield_start` / `gm_bomb_track`, no exe change). A shield the explosion hits is found as
before: guard damage (0x1E) and in hitlag, in front of where he stood, within reach of the explosion's centre, on his
level, in his first 4 frames out of hitstop after it. While it is in that hitlag, each frame it gets:
- its stun left = 44 (position variables q7, 1000 + 44: work int `0x11000009`);
- its guard pushback energy made again (q7 under 1000: energy 4, type 0xB, as GuardDamage's init `func_460` makes it)
  with one speed along his facing, the speed that makes the game's own braking stop it after 22 units.

Out of its hitlag it is let go. Nothing writes to it again: the game counts the stun down and brakes the slide.

**Why one write is enough.** In GuardDamage (status 0x1E), only the init (`func_459 -> func_460`) writes
`0x11000009`. The exec `func_415` only counts it down (frames out of hitstop), and the loop `func_414` leaves for
Guard (0x1C) / GuardOff (0x1D) when it is 0. The hitlag doesn't count it. So a value written after the init sticks,
and it is written before the count starts. (Read in his MSC, the same common guard code every fighter has.)

**Why 44.** "Typical" here means right next to him: centres 12 apart when the foot plants (his chest's front against a
mid-size body). This is inside the main hitbox at every charge that doesn't break a shield. There, at full tilt, he
arrives (centres 12 apart again) **4 frames after it can act**, at every charge: the stun counts after the hitlag,
and he waits out his own hitlag of the same length. 46 gave 2, 44 gives 4 (v9's lead). Nearer starts he gets there
first, farther ones later:

| tilt | where it was (centres apart) | arrives - can act (frames) | his motion frame when he arrives |
|---|---|---|---|
| full | 1 (between his body and his foot) | -4 (he is next to it 4 frames before it can act) | 85.7 |
| full | 6 | 0 | 89.7 |
| full | **12 (typical)** | **4** | 93.7 |
| full | 20 | 10 | 99.7 |
| full | 30 | 17 | 106.7 |
| full | 35.7 (the sourspot's edge at charge 300) | 24 | 113.7 |
| full | 45 / 50 (sourspot, charge 600) | 64 / 69 (his second step falls short: the third gets there) | 13 / 18 |
| half | 1 / 6 / 12 / 20 / 30 / 35.7 | 17 / 25 / 33 / 44 / 60 / 73 | 85 - 113 |
| half | 45 / 50 | 133 / 142 | 13 / 18 |

Charges 0, 300, 600 and 660 give the same numbers (only the frame everything happens on moves with the hitlag).
Charge 899 and up breaks a shield anywhere it reaches (54 % at 1200, 42 % + 17 shield damage at 899: unchanged).
Both update orders give the same numbers. At full tilt from a typical contact he reaches it in his next stride, at
motion frame 93.7, before that stride's plant (114). So the next explosion goes off right at it (its stun has ended
by then).

**Why 22.** The push has to stay under the guard statuses' cliff-stop limit (energy 4 faster than common `0x200030F`
= 2.0 turns the cliff stop off: v10). The highest normal ground_brake in the install is 0.0736 (Lucario, Mega
Lucario), and 22 units against it takes 1.763 a frame (under v10's 1.8, `gm_bomb_vmax()`). A whole step (46.4)
would need 2.6. 22 is the most that stays under the limit for every fighter, and he covers it in under half a step.

**Looking natural.** The slide is the game's own shield push: one starting speed, set once in the hitlag, slowed by
the shielder's ground_brake (fighter_param 7 x common `0x2000121`, 1.0) every frame. That is the same energy and the
same braking as any shield push in the game, only longer, and it eases out with no steering. To make the distance the
same for everyone, the starting speed is per fighter: `gm_bomb_brake(kind)` holds every kind's ground_brake from the
installed `fighter_param.bin` (GigaMac v8's; the bomb test reads the file and compares every kind). The fighter kind
comes from q5. The speed is `gm_bomb_v0(b) = (-b + sqrt(b^2 + 8 b 22)) / 2` (a frame moves, then brakes: the slide
is v^2 / 2b + v / 2), at most 1.8.

| ground_brake | starting speed | slide | frames to stop | fighters |
|---|---|---|---|---|
| 0.0396 - 0.0736 (every normal value, 27 of them) | 1.30 - 1.76 | **22.00 - 22.01** | 33 - 24 (inside the stun) | everyone but the three below |
| 0.045 (Mario and 12 more) | 1.385 | 22.00 | 31 | |
| 0.11 (this install's Pikachu) | 1.80 (capped) | 15.6 | 17 | pikachu |
| 0.21 (this install's kind 56, bayonetta) | 1.80 (capped) | 8.6 | 9 | bayonetta |
| 0.01 (this install's Luigi) | 0.66 | 19.9 by the stun's end (22 if the slide outlives the stun) | 66 | luigi |

A kind the table doesn't have gets 0.045. If fighter_param.bin's ground_brake values change, the table needs the
same change (`gm_bomb_brake`).

**The animation.** GuardDamage plays its motion (0x4a, 21 frames, not looping) at the rate `func_460` gives it from
the game's own stun: `sys_40(0x10, ...)` (exe `0x2e6abbc`) = the motion's end frame / `0x11000009` at the init. Our
44 is written after that, so the recoil plays at the game's own speed for that hit (its natural stun: 6 - 22 frames
for these hits). Then the motion stands on its last frame, which is the shield-hold pose (GuardDamage's last frame is
GuardOn's: the same in Mario's and Mewtwo's animations). So the opponent recoils normally, then holds its shield up
while it slides to a stop. No re-start, no flicker, no animation change from us. The alternative was re-timing the
motion to 44 frames, which would be a slow-motion recoil, so it wasn't done.

**Edges.** An edge (stage or platform) stops the slide early: the speed stays under 2.0, so the guard cliff stop
holds (v10's rule). The stun stays 44. The bomb test's edge table (edges 0 / 6 / 20 / 40 past it, distances 1 / 12 /
20, charges 0 / 300 / 600, full and half tilt, both orders) has none leaving the floor, each stopped at its edge or
after 22, and 44 every time. When an edge stops it next to him, he is there before it can act (e.g. -13 frames at an
edge right behind it).

**The windbox.** All three hitboxes are part 0: the game hits a fighter once per part, with the lowest id that reaches
it. So a shield the main hitbox or the sourspot hit is never hit by the windbox, and its push is only ours. A shield
only the windbox reaches isn't in guard damage from this explosion, so it isn't tracked. It gets v10's capped push
(set knockback 37 while a shield is in reach: at most 1.80 a frame). That check now measures from the explosion's
centre (the foot).

**What tracking remains:** the 4-frame window to find the shields, then their slot bits while they are in hitlag
(`gm_bomb_mask`). Nothing follows him or them after that.

**Hits (not shielded):** unchanged (the same hitboxes, damage, angles, knockback, facing restriction 3, never staled),
except that they are now centred at his foot (below).

### The explosion at the lead foot's front

All three hitboxes (Z and Z2 on TransN, divided by his scale like the radius) and the effect (world X + offset x
facing) are centred at the front of the foot that plants:
- step 1's left toe (LToeN) at its plant (motion frame 44): **6.175** in front of his centre;
- step 2's right toe (RToeN) at frame 114: **6.42**.

These come from the shipped walk (`main.pac`'s `FitLittlemacBodyMainA01WalkFast.omo`, 141 frames) and his VBN, x 1.09
(toe heights 0.37 / 0.74, so on the floor). The sound and the quake have no position. Facing restriction 3 is kept.
Someone between his body and his foot (in front of his centre, behind the explosion's) is still launched / pushed
forward, away from him, the way he walks. The test's case at 3 in front is tracked and slid 22 forward. Someone behind
his centre isn't tracked: it gets the game's own stun and push, forward too (restriction 3). Behind him the explosion
now reaches 6.2 less far.

### The stride lock

From the lead foot's lift-off to its plant he can't act out of Walk at all:
- **Lift-off:** motion frame **3** for step 1's left foot (its height 2.12 at frame 2, 2.45 at 3), **73** for step 2's
  right foot.
- **Plant:** **44** / **114**, the explosion's frames.
- Phase 3 - 43 of each 70-frame step + pause (`gm_walk_locked`).

In that window Walk's loop (`func_710`) returns right after the game's two forced checks (its flag `0x2000000b` ->
0xd4, and the floor going -> Fall). It doesn't evaluate any of the following:
- attack, special, jump, shield, roll / spot dodge, grab, item (`func_694`, `func_43` - `func_52`);
- turn and dash (`func_694`);
- stop: WalkBrake (0x2) / Wait (0).

The walk test checks it frame by frame: in the window no stick, button or status call is made, and outside it the
let-go stick goes to WalkBrake as before. Being hit, grabbed or the floor vanishing still interrupt: those change the
status from outside the loop, or are the Fall check. v8's edge stop (Walk's ground correction 2) is unchanged.

**The stick during a stride** (`gm_walk_stride`, end of Walk's exec):
- the stride never slows down before its plant: the walk speed (work float `0x1000006`) is held at the highest it has
  had since the lift-off, and the rate with it (Little Mac's `func_772` for that speed, as `func_773` sets it);
- tilting further speeds it up as before;
- letting go (or tilting back) keeps that rate. Let go, it runs at **0.5 at least** (`gm_walk_rmin()`), so a step
  started at a tiny tilt doesn't crawl for seconds;
- past the plant it is the old walk: with the stick let go he slows into WalkBrake.

From a stand at full tilt the rate builds 0.38 -> 0.96 by frame 10 and 1.0 by about frame 20. Let go at frame 10,
the stride finishes at 0.96, then stops. Let go at frame 30, it finishes at 1.0.

**CPU:** the AI drives the same inputs, so in a stride its presses are ignored until the plant. Walk never waits on
anything but the motion frame, which always advances (rate 0.5 at least), so it can't get stuck. Not run in game.

### The screen shake (fixed)

**The bug:** v8 asked for `CameraModule(0x3, kind)` with kinds 1 - 5 as if they were sizes XS - XL. **Kind 1 is a
continuous quake.** In the vanilla ACMD, every QUAKE(1) (Smart Bomb, Entei, Deoxys, Kawashima's shot) is paired with
its QUAKE_STOP(1), and nothing stopped his. So the first small explosion (below charge 300) started a shake that ran
until his KO. Each later small one started it again, "after he respawns".

**The fix:** one-shot kinds only, the ones vanilla explosions use, none of them ever stopped in vanilla:
- 3 (S: Link's bomb, Bullet Bill, Metal Blade) below 300;
- 4 (M: Sensor Bomb, fruit bomb) 300 - 599;
- 5 (L: Bob-omb, crates, capsules) 600 - 899;
- 6 (XL: Arceus) 900 - 1199;
- 7 (the POW Block) at the full 1200.

Little Mac's own MSC uses 5 / 6 the same way, never stopped. Kind 2 is used nowhere in vanilla.

The bomb test checks:
- no `CameraModule(0x3, 1 / 2)` anywhere in the source;
- `gm_bomb_quake()` gives only 3 - 7 over every charge;
- over 3 walk loops (6 explosions), then Wait to full charge, Dash, Jump, Fall, a KO (tumble, off-stage) and rebirth,
  there is exactly one quake per explosion and no other camera call.

**The full-charge glow** (`EffectModule(0x1f, 0x19)`, the smash-charge flicker): asked again in each status while the
charge is full, stopped (`EffectModule(0x20, 0x19)`) as soon as the charge drops (a jump, any air status, a KO). It
ends off.

### The dash build-up: 0.01 a frame (was 0.03)

`gm_dash_accel()` 0.03 -> **0.01**. `gm_dash_start()` stays 0.18. The air run's build-up (Fall) and Run use it,
and landing into Run carries the speed as before. Frame n's speed is 0.18 + 0.01 (n - 1):

| after | v10 (0.03) | v11 (0.01) |
|---|---|---|
| 1 s (frame 60) | 1.95 | 0.77 |
| 2 s | 3.75 | 1.37 |
| 3 s | 5.55 | 1.97 |
| 5 s | 9.15 | 3.17 |
| past his walk's average 0.6633 | frame 18 (0.30 s) | frame 50 (0.83 s) |

(Run's old top speed 2.8 at frame 263, 4.4 s; the ground cap 17 is v7's lifted one, reached at 28 s.)

### The ledge run matches the ground run

**The cause:** the air run puts its speed on energy 3 (`gm_ar_apply`, every frame). But in Fall (FALL kinetics) the
game's air control, energy 2, also adds the stick's drift: `air_accel_x_add` 0.01 + `air_accel_x_mul` 0.04 x the
stick a frame (0.02 in the user's v24 fighter_param base: README "GigaMac v24"), up to `air_speed_x_stable` 1.7. The air run needs the stick held forward, so energy 2 grew by 0.05 a
frame and his X ran up to 1.7 a frame faster than his ground speed. Second, `gm_ar_update` added the frame's
acceleration before applying it, so the first air frame skipped a step.

**The fix:**
- in the air run's own frames (family 1: Fall and the moves that keep its speed), energy 2 is set to 0 and switched
  off (`KineticModule(0x11, 2, 0, ...)`, `KineticModule(0xc, 2)`, as Little Mac's specials do);
- it is switched back on when the air run ends (`gm_ar_stop`), and in the air dodge;
- the update applies, then adds the acceleration.

His X off a ledge is the ground's on the frame he left, + 0.01 every frame:

| run before the ledge | last 3 ground frames | first 6 air frames (X a frame, all energies) |
|---|---|---|
| v10, 1 s (0.03 build-up) | 1.89 1.92 1.95 | 1.98 2.09 2.17 2.25 2.33 2.41 (energy 2: 0.10 0.15 ... 0.35, on to 1.7) |
| v11, 1 s | 0.75 0.76 0.77 | 0.78 0.79 0.80 0.81 0.82 0.83 (energy 2: 0) |
| v11, 3 s | 1.95 1.96 1.97 | 1.98 1.99 2.00 2.01 2.02 2.03 |
| v11, 5 s | 3.15 3.16 3.17 | 3.18 3.19 3.20 3.21 3.22 3.23 |

`tools/gigamac_dash_msc_test.py` section 9 sums energy 3 + energy 2 frame by frame (its mock now has the air
control).

### Momentum out of the ledge run (as the roll-off's)

The jump out of the air run (its ground jump: JumpSquat, then Jump) and an aerial out of it keep his air-run X. It
uses Hero's roll-off mechanism (docs/universal-mechanics.md, Roll-off 4 - 6), in `gm_ar_carry`:
- energy 3 carries the X;
- the air cap flag `0x20000044` stays off;
- the roll-off's mark (`global64` 1, `rolloff_dir` his run's way) is set, so `rolloff_hold_update` treats it exactly
  as a roll-off.

The carried X is the air run's own speed (energy 3 alone, the value it set that frame: no drift on top). It is set on
the new status once its kinetics are set up (`gm_ar_carry_set`, the next frame's apply). The jump starts from it: at
1 s, 0.97 last air-run frame, JumpSquat 0.98, Jump 0.99 1.025 1.06 ..., the same frame by frame as the roll-off's
reference (`rolloff_ref`). An aerial starts at last + 0.02 (its press frame's Fall step, as the moves out of it).

After that, it behaves as after a roll-off:
- air friction (`air_brake_x` 0.015) slows the carried X a frame;
- the stick's drift (up to 1.7) adds on top while held his way, so with the stick held the X grows 0.035 a frame for
  ~34 frames (carried + up to 1.19), then falls by 0.015 a frame (v24's base, `air_accel_x_mul` 0.02: 0.015 a frame for
  ~57 frames, carried + up to 0.85);
- the stick let go (under 0.3 his way, not on the press frame), landing, or a hit puts the cap back. The X drops to
  1.7 at once if above it: e.g. an aerial at 2.19 from a 3 s run goes 2.19 -> 1.70.

At high speeds (a 5 s run: 3.17, a 28 s one past 17) the same holds: he keeps flying at about that speed while the
stick is held his way, losing 0.015 a frame (about 0.9 a second). Letting go caps him at 1.7.

Which moves out of the air run keep it:
- **jump, aerial:** carried (new).
- **air dodge:** keeps its X with the cap off (v5 - v10 put the cap back for it).
- **ground moves out of the air run** (tilts, smashes, dash attack, Straight Lunge's charge, Slip Counter): unchanged,
  they hold the air run's speed.
- **the punches, the full-charge lunge, Jolting Haymaker, the counter hit:** their own movement sets X, unchanged.
- **up special:** his normal recovery, the air run ends without a carry (its own movement).

### Not confirmed in game (v11)

- **The slide's braking order.** Each frame moves, then brakes (the v9 / v10 mock's order, the 22's formula). If the
  game brakes first, every slide is one starting speed (1.3 - 1.76) shorter: 20.2 - 20.7.
- **The slide after the stun.** Whether energy 4 keeps moving once GuardDamage ends (only this install's Luigi,
  ground_brake 0.01, slides longer than 44 frames).
- **The ground_brake table** is this install's. Kinds added later get 0.045.
- **The animation hold:** read from the motion table (flag 0, not looping) and the files, not seen.
- **The stride lock with the CPU,** and how the held rate looks when the stick is let go (0.5 at least).
- **Bodies.** In the mock his centre walks onto the shield's. In game the bodies push apart, so he walks up against it
  for the rest of his stride.
- **Quake kinds 3 - 7's look.** Read from the vanilla items' ACMD, not watched side by side.

## GigaMac v12: no footstool while he walks; the ledge run's speed (fixed)

Built on v11 (its executable, `main.pac` and `fighter_param.bin` unchanged). Only `gigamac.mscsb` changes. The user's
words: "Can you make it so Giga Mac can't be footstooled during his walk"; and, on v11: "the ledge dash still moves at
what seems to be a set speed which is much faster than normal" (still fast after a short dash), "It keeps the same
speed when I let go".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_tread_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --v11 V11.mscsb V11.c \
        --param fighter_param.bin
    python3 tools/gigamac_dash_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --v11 V11.mscsb V11.c
    (and the bomb / walk / air-run tests as in v11)

(`V11.c` / `V11.mscsb`: `git show adad9ab:fighters/gigamac/gigamac.c`, compiled: byte for byte v11's package.)

### No footstool in Walk and WalkBrake

**The game's mechanism** (read in the base executable, sha1 `0dd953f0`; no exe change): the status data's second value.
- MSC `StatusModule(0x2713, a, b, ...)` (handler `0x02E882AC`), called once by every status's pre, packs `b` with
  `a` into bits `0xE000` of the status data word (StatusModule `+0xA0`, `rlwimi` at `0x02E88378`): `b`, bits
  `0x6000`, is the **treaded kind** (Ultimate's `set_fighter_status_data(..., treaded_kind, ...)`; the MSC note
  sheet's "Footstooled (0), Phantom Footstooled (1), Can't be Footstooled (2)").
- The victim side: the fighter's can-be-treaded method (fighter vtable entry `0x10126ED4` -> `0x02E1D3D4`) returns 0
  when the situation (StatusModule `+0x84`) is above 2, when the treaded kind is **2** (`rlwinm r10, r0, 19, 30, 31;
  cmpwi r10, 2` at `0x02E1D40C`), or when `0x02C43254(HitModule, 0)` says so; else 1.
- The treaded event (the fighter's event handler `0x02E31A90`, event 6 -> `0x02E33420`, `0x02E3343C`): kind **1** is a
  footstool with no reaction (the jumper still jumps; "phantom"), anything else the normal StepPose reaction.
- Those are the only two readers of the field in the fighter code (a scan of every `rlwinm ..., 19, 30, 31` /
  `andi. 0x6000`). Nothing else (CPU AI included) reads it, and the jumper's own side (his footstools of others: the
  `CONT_TREAD_JUMP` transition terms `0x1E000040`-`42`, the "within footstool range" check `sys 0x1, 0x21`) reads the
  *victim's* kind. So his own footstools are unchanged, and a CPU trying to footstool him simply gets none.

**Applied:** Walk's pre (`func_698`) and WalkBrake's (`func_699`) pass `gm_walk_tread()` = **2** (both were 0, the
vanilla "footstool with its reaction"). The whole walk is covered: Walk's strides and pauses (one status), and
WalkBrake, his stop out of the walk, which v8 / v11 treat as part of the walk (its cliff stop) and which still moves
him by the walk's animation. It is per status: the next status's pre writes its own kind (every pre makes the call),
so it can't leak into Wait, Dash, a turn, a jump, an attack, a hit (Damage / DamageFly), a KO (Dead 0xB1), Rebirth
(0xB2) or anything else. Nothing to clear in an exit, and an exit can't call `0x2713` (that would overwrite the next
status's data). His hurtbox, intangibility and being hit are untouched (HitModule isn't called; the 18 % walking armor
stays). Other statuses that were already un-treadable in vanilla Little Mac's MSC keep their 2.

`tools/gigamac_tread_msc_test.py` runs every status's pre on its own (only Walk / WalkBrake differ from v11: 0 -> 2);
then, in the bomb test's walk simulator (Walk's init / exec and the per-frame hook, the walk animation at the exec's
rate), walks three whole cycles (two strides and two pauses each) at full and half tilt: un-treadable on every frame,
no status-data write after Walk's pre; lets go (WalkBrake un-treadable, then Wait treadable); and, 30 frames into a
walk, runs Walk's end / exit scripts into Dash, Turn, JumpSquat, Attack11, Damage, DamageFly, Dead, Rebirth, Fall,
WalkBrake and Wait (each one's own kind: the same sequence on v11 gives the same, WalkBrake 2), with the game's check
modelled (situation <= 2 and kind != 2; HitModule's part isn't).

### The ledge run: the cause, and the fix

v11 put his air-run speed on kinetic energy 3 and turned off energy 2 (the air control). The tests summed energy 3 +
energy 2 and passed, but the game moves him by different energies:
- **A kinetic type's set-up resets only the energies it uses**, with the summed speed (`0x02E7A4DC`, jump table by type;
  `0x02C5474C` resets one energy and turns it **on**, byte `+0x18`). FALL (0x13, Fall's and the aerials' / air dodge's /
  the air run's ground moves'): `0x02E7B5D0` resets energy 1 (gravity, the summed Y), **energy 2 with the summed X**,
  and **energy 0, the motion, type 4**. It doesn't touch energy 3. Dash / Run's 0x6 (`0x02E7AE40`) resets energy 3
  alone. The jump's 0x1 (`0x02E7A41C`) energies 1 and 2.
- **His movement is the sum of the energies that are on** (`0x02C508EC`, KineticModule vt `+0xA4`). The update skips
  energies that are off (`0x02C50058`). MSC `KineticModule(0xB / 0xC, id)` turns one on / off (`0x02C51C64` /
  `0x02C51CE8`), `(0x11, id, x, y)` sets energies 0-3's speed (`0x02E792AC`).
- **Energy 0 under FALL moves him by the playing motion's TransN** (its update `0x02E823F0` takes MotionModule's
  translation; the note sheet's "MOTION_FALL"). The air run plays the **Run motion**, and its TransN moves 160.6 over
  60 frames: **2.68 a frame, x his 1.09 scale = 2.92 a frame** (main.pac's `FitLittlemacBodyMainA02Run.omo`). On the
  ground Run is type 0x6, which doesn't use energy 0, so it never showed there.

So in game, from v5 on, his X off a ledge was 2.92 a frame from the first air frame, whatever the dash's length or the
stick (v5 - v10 added energy 2's carried speed and drift on top). v11 turned energy 2 off, which left exactly 2.92:
"a set speed", the same with the stick let go (for the air run's 3 grace frames). Energy 3, where v6 - v11 put the
build-up's speed, isn't reset by FALL. Its speed sits on top only while it's on. The test reproduces the report from
v11's own mscsb (`--v11`): after a 10- or 60-frame dash, 2.918 every air frame, also with the stick let go.

It is most likely off too: a type change seems to turn off what it doesn't reset. Rolls under 0x6 don't move by their
animation, and Byleth's energy-3 speeds under AIR_STOP never moved him (port guide S21). The fix doesn't depend on it.

**The fix** (`gm_ar_apply`, every air-run frame of Fall and the ground moves out of it):
- energy 3 **on** (`KineticModule(0xB, 3)`) with the build-up's speed, as on the ground;
- energy 2 at 0 and off (v11);
- in Fall's air run, energy 0 at 0 and **off** (`KineticModule(0x11, 0, 0, 0)`, `(0xC, 0)`): the Run motion plays but
  doesn't move him.

His X is then energy 3's alone. That is his ground speed on the frame he left, + 0.01 a frame (`gm_dash_accel()`).
After a 10-frame dash: 0.27 on the ground, then 0.28, 0.29 ... in the air (0.87 by the 60th air frame). After 3 s:
1.97, then 1.98 ...

**When the air run ends in the air** (the stick let go for 4 frames, fast fall, up special, a status outside it), the
X is handed over the game's way: energy 2 gets energy 3's X (as FALL's own set-up does on a run-off), and energy 3 goes
to 0. Then the air's own friction, cap and stick act on it. Let go after 10 air frames at 0.61: 0.595, 0.58 ... (air
friction 0.015 a frame). It isn't done after a special that moves him itself (`gm_ar_e3`). Energy 0 goes back on once
the Run motion has stopped (`gm_ar_e0_back`: the let-go's Fall motion doesn't move him). A status change leaves it
to the new status's kinetic set-up.

**Momentum into a jump / an aerial (v11) uses the corrected speed.** `gm_ar_carry_set` now puts the carried X on
energy 2, the energy the jump's and FALL's set-ups give the X to (as the game carries a roll-off's). Energy 3's X is
set to 0. The cap stays off with the roll-off's mark, as in v11. Run 1 s, then 20 air frames: the last air-run frame
is 0.97, JumpSquat 0.98 / 0.99, Jump 0.99, 1.04, 1.09 ... (the stick's drift). This is the same frame by frame as the
roll-off reference in the same model. An aerial: 0.98 on the press frame, then 0.99, 0.975 ... with the stick neutral.

**The moves out of the air run** (tilts, smashes, dash attack, JumpSquat, the neutral / down special's ground
versions: family 1) now get the air run's speed on energy 3 as well. v5's design always said so, but energy 3 was
off. Their own animation still moves them too (energy 0, as on the ground). Specials that move him themselves (family
2 / 3) and the air dodge are as before.

**Tests:** `gigamac_dash_msc_test.py` sections 9 - 11 now run with the exe's set-up (the air-run test's `Sim.exe`):
- type changes turn energies on and off, FALL gives the summed X to energy 2 and turns energy 0 on;
- the Run motion's TransN (2.92 a frame) is modelled;
- the X is the sum of the energies that are on.

Section 11 checks:
- Fall is the status he's in off a ledge (Dash -> Fall: 0xE);
- Fall's main runs after FALL's set-up (energy 3 on, 2 and 0 off);
- after dashes of 5 / 10 / 30 / 60 / 180 frames, the X goes on from the ground's + 0.01 a frame for 60 frames;
- the let-go hand-over (no jump in speed, then friction);
- with `--v11`, v11's mscsb reproduces the report (2.918 a frame).

### Not confirmed in game (v12)

- That the footstool attempt then does nothing visible (the jumper just doesn't footstool; no other effect read).
- **The order within a frame** of the energies' update against the MSC's per-frame hook (`func_82`, where the air
  run sets energy 3). The mock moves after the MSC. The other order shifts the build-up by at most a frame. That
  energy 3's own update (type 0 from Dash / Run's set-up) does the same in the air as on the ground. That a type change
  turns off the energies it doesn't reset (inferred; the fix holds either way).
- Energy 2 above the air cap with the cap off and the stick held (the mock: air friction only). This decides how the
  carried momentum of a jump / aerial out of a fast ledge run fades.
- The Run motion's animation rate in the air run stays 1.0 (the legs run at full rate while he moves slowly).

## GigaMac v13: an 8-frame grace before the ledge run stops; forward tilt out of it

Built on v12 (its executable, `main.pac` and `fighter_param.bin` unchanged). Only `gigamac.mscsb` changes; no new script or
motion slot. The user's words: "Can you add a slight delay making the dash stop so that it's easier to do jumps and tilts
out of the ledge dash? Also please make it so doing a forward tilt input during ledge dash does forward tilt rather than
dash attack".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_airrun_msc_test.py gigamac.mscsb     (sections B, J, K: the grace and the tilts)
    (and the bomb / walk / dash / tread tests and msc_stack_check as in v12)

### The let-go grace: 8 frames (`gm_ar_letgo_grace()`)

**Before:** Fall's air-run loop (`gm_ar_fall_update`) ran the air run's inputs (`gm_ar_actions`) first, then counted the
frames in a row the stick wasn't forward (`gm_ar_fwd()`: stick X x his run's way >= 0.3) in `gm_ar_out` and ended the run
when it passed `gm_ar_release()` = 3 (`gm_ar_stop`, then the Fall motion). So the inputs worked on the first 4 frames
after the stick left forward and the run ended at the end of the 4th.

**Now:** `gm_ar_letgo_grace()` = **8**: the run ends at the end of the 8th frame (`gm_ar_out >= 8`). Through those 8 frames
the air run goes on exactly as with the stick held: the X speed (still building +0.01 a frame), the slow-fall ramp, the
Run motion, and every input of the air run (the same `gm_ar_actions`: jump, tilts, smashes, dash attack, specials, air
dodge, the aerials with the momentum carry). Pushing forward again within them resets the count, as before. From the 9th
frame it is plain Fall (the let-go hand-over of v12: X to energy 2, air friction). To change the delay, change the number
in `gm_ar_letgo_grace()`.

The jump's / an aerial's carried momentum (v11 / v12, `gm_ar_carry` -> `gm_ar_carry_set`) takes `gm_ar_speed()` at the
press, so a jump on grace frame 7 carries the same speed as one at the same frame with the stick held (the test: 0.570
both). Nothing else ends the run on the stick: the other stick reads in the air run are a move's end (`gm_ar_fall_main`:
stick forward resumes the run, else Fall, as before; not a let-go) and the fast fall (the game's flag `0x21000001`).

### Forward tilt out of the ledge run

**Before (v5 - v12):** `gm_ar_actions`, on the attack trigger (`global38 & 0x1`, the trigger buffer `ControlModule(9)`),
read this frame's stick: stick Y past 0.5 up / down tilt (a down flick down smash), then X (along his run) >= 0.7 dash
attack, 0.3 - 0.7 forward tilt, else his aerial. Its C-stick rows (`global24 & 0x2 / 0x4 / 0x8` alone) are never reached
on a press. In game:
- **The C-stick's tilt setting** (exe `0x030B6C54`, the input mapping: on its first frame) presses **attack** (`0x1`) with
  the stick **replaced** by the C-stick's direction at 105 x 0.32 = 33 (fctiwz), which the fighters read as 33 / 118 (battle_object
  param 0, the stick scale; the dead zone 0.2 only zeroes, `0x02C1B75C`) = **0.28**. The command builder then sets attack +
  S3 / HI3 / LW3 (`0x3` / `0x5` / `0x9`). So v12 took the C-stick forward as an aerial (0.28 < 0.3), and up / down too (0.28
  < 0.5).
- **A buffered press** (made in a move's lag: the trigger and the commands stay 10 frames) was read at the move's cancel
  window with the stick of that frame, back full forward: dash attack.
- **A with the stick 0.7 - 0.83** (not full) gave dash attack.

(The ground Run's own decision, `func_717` -> its attack check at `0x1e000054`, is the trigger alone: dash attack whatever
the stick. Walk / Wait take the tilts by the S3 command.)

**Now:**
- `gm_ar_press()` records the stick on the frame attack is pressed (`ControlModule(0x2710, 0)`; every air-run frame in
  `gm_ar_update`, and in `gm_ar_actions`), and the attack branch reads that stick (this frame's if no press was seen this
  air run), so a buffered press keeps its own direction.
- The thresholds are the game's own, read from fighter_param_common at run time (as Run / Dash's vanilla code reads
  `0x2000007`): **dash attack** with the stick forward at least **0.83** (`0x2000007`, "Dash / Fsmash sensitivity", the dash's
  and the forward smash's stick); **forward tilt** from **0.25** (`0x2000031`, "Ftilt sensitivity", the S3 command's,
  exe `0x02E71774` / `0x02E71464`) up to that; under 0.25 his aerial, as before. The C-stick's tilt forward (0.28) is a
  forward tilt; a stick held full forward (1.0, as running) and A is still dash attack; a flick + A is still forward smash
  (the S4 command, checked first).
- Up / down by the game's tilt commands: when the stick is under 0.25 forward and the press carries HI3 / LW3
  (`global24 & 0x4 / 0x8`), up / down tilt. That makes the C-stick's up / down tilt setting give the tilts (README v5's
  table always said so) and the main stick's up / down from 0.25 (the game's tilt thresholds, `0x2000034` / `0x2000035`)
  too; the stick past 0.5 up / down is as before.
- The stick neutral or back with A is still his aerial (neutral / back air, the momentum carried), as v5 - v12.

The forward tilt out of the air run is the existing one (Attack S3, 0x28, family 1): in the air, FALL kinetics, the air run's
X on energy 3 held through it (the speed it starts with), the ramp's fall, back into the air run at its end with the stick
forward (else Fall), on the ground if it lands (its own kinetic 0xF and correction), as the other tilts.

### Tests (`tools/gigamac_airrun_msc_test.py`, 87 -> 112 checks)

Its mock now returns the common params `0x2000007` 0.83 / `0x2000031` 0.25, and the C-stick's tilt as the exe gives it
(attack, `0x3` / `0x5` / `0x9`, the stick at 33 / 118 on the press frame, the stick back the next frame).
- B: let go / pulled back: plain Fall at the end of the 8th frame; 7 neutral frames then forward keep the run.
- J: the jump on let-go frame 1 / 7 / 8 is the air run's ground jump (JumpSquat), on frame 9 his double jump; A + up on frame 7
  up tilt, on frame 9 plain Fall's aerial; through the 8 frames X / Y / the motion are the held run's; forward again within
  the grace, three times, keeps it; the jump's carried speed on frame 7 = with the stick held.
- K: A with the stick 1.0 / 0.83 -> dash attack, 0.80 / 0.50 / 0.26 -> forward tilt, 0.20 / neutral -> aerial; the C-stick's
  tilt forward / up / down -> forward / up / down tilt; flick + A -> forward smash; running left (C-stick left, stick full
  left); the C-stick's forward tilt in the grace; the forward tilt's X / fall / return to the run; a C-stick forward tilt
  pressed in a down tilt's lag and buffered to its cancel window -> forward tilt (a full-forward A -> dash attack).
- The same test on v12's mscsb and source fails 18 of them (the 3-frame end, the C-stick's tilt as an aerial, 0.80 as dash
  attack, the buffered C-stick tilt as dash attack).
- `gigamac_dash_msc_test.py` section 11's let-go check takes the grace from the air-run test.

### Not confirmed in game (v13)

- The C-stick's tilt replacement read from the exe (`0x030B6C54`; substick_parameter.bin's length 105 and tilt scale 0.32 as
  noted in docs/native-notes.md, not re-read from the file); a diagonal C-stick (more than about 30 degrees off forward)
  reads under 0.25 forward and gives the aerial / the up or down tilt by the builder's command.
- `ControlModule(0x2710, 0)` (pressed this frame) on the C-stick's press frame (the mapping sets the attack bit on its first
  frame only); the order of the per-frame hook and Fall's loop doesn't matter (both record).
- How the 8 frames feel: the Run motion and the run's speed go on for 8 frames after letting go (about 0.13 s).

## GigaMac v14: Little Mac's custom 2 as a command grab (side special); its guard point (executable)

The user's words: "make it so Giga Mac uses Little Mac's custom 2 and its params as his side special, but scale it up to
Giga Mac and make it so if Giga Mac hits the opponent with it, he gets his downward speed clamped quickly to gently fall
while putting the opponent in a grab state and doing his down throw animation, slowed down slightly to emphasize wind-up
with a spike and a strong screen shake. His side special should be a powerful command grab with double the startup on the
initial jump that does high damage and has good growth." Then: the throw doesn't stop on landing; a guard point ("like
invulnerability, but grabbable ... an invisible shield that takes hitstop. Only his front side and front of his core")
from the punch's first frame, also on his front arm; the early punch input kept ("Little Mac can activate his side
special's punch in vanilla").

    python3 tools/gigamac_side_special.py ACMD_DIR MAIN.pac VL.bin OUT_DIR
        ACMD_DIR: his installed script/animcmd/body (v3's game / expression, v4's effect / sound, motion.mtable);
        MAIN.pac: v8's motion/body/main.pac; VL.bin: v3's param/fighter/fighter_param_vl_gigamac.bin
        -> game.bin effect.bin sound.bin expression.bin main.pac fighter_param_vl_gigamac.bin
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_exe_build.py BASE.rpx WORK      (steps 7 - 8; or on v7's / the KB-limits exe:)
    python3 tools/gigamac_guard_cave.py --rpx KB.rpx --out guard.args; python3 tools/rpx_patch.py KB.rpx cross_f.rpx $(cat guard.args)
    python3 tools/gigamac_specials_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --pac main.pac --vbn model.vbn
    python3 tools/gigamac_guard_cave_test.py cross_f.rpx KB.rpx;  python3 tools/hitbox_kb_test.py cross_f.rpx v7.rpx

### The move (sources: the user's Little Mac files, read with `python3 -I`)

- **Scripts:** the user's custom 2 (`specialsjump_c2`, `specialairsjump_c2`, `specialairsblow_c2`, the "2" effect
  folder's) in his vanilla side special's slots (0x25D jump, 0x265 air jump, 0x269 punch; 0x271 landing his own). Sizes and
  offsets x **1.2782** (the hip-height ratio of `tools/gigamac_acmd.py`). The punch's three hitboxes are grab boxes with
  the same bones / frames (ID0 bone 0x10 size 6.391 X 3.835 from frame 1; ID1 bone 0xF 3.835 and ID2 bone 0 4.474 at Y 5.752 Z
  6.391 from frame 2; all `TargetStatus 0x3F`, ground and air), removed at motion frame 12. Its Add/Set_Momentum (1.308,
  -7.477) dive and the jump's intangibility (frames 5 - 15) are the custom's. Sounds are his own side special's (Little
  Mac's bank isn't loaded for him); effects are Little Mac's banks (he loads them, v3).
- **Params:** the user's vl group 14 row 1 (custom 2): H ground 1.2, H air 1.2, V ground 2.8, V air 3.2, 0.03, 1.5,
  landing check 0, punch input frame 16, friction 0.015, 1.4, 20, landing lag 8. Speeds scaled by Nintendo's own Giga Mac /
  Little Mac ratios of the default side special's row (H ground 2.0 / 2.0, H air 1.7 / 1.3, V ground 1.9 / 1.4, V air 1.8 /
  1.3): **1.2, 1.5692, 3.8, 4.4308**, the rest as they are. The game copies the vl row by the custom slot, so rows 0 - 3
  of group 14 all hold it, and `func_107` adds 0 for the side range (any custom set-up gives this move).
- **The startup doubled:** the jump's motion at **0.625** (`gm_ss_jump_rate()`, the custom's 1 / 0.8 halved; the ACMD's
  Set_Frame_Duration dropped, the rates are the MSC's), the leap the same arc in twice the time (`gm_ss_slow()` 2: speeds / 2,
  gravity and friction / 4, the jump scripts' Add_Momentum / 2). The take-off V speed (0x6000002 / 3) is set by his MSC
  (vanilla reads it and doesn't set it in MSC). With the frame the status starts as frame 1: the punch comes out on the
  jump's **27th** frame at the earliest (the motion reaching frame 16; custom 2: the 14th), without an input at its
  **48th** (the jump's end; custom 2: the 25th). **The early input is kept:** attack / special from the jump's 2nd frame
  (`global9 > 0`) sets the flag (0x2100000D) and the punch comes out on the first frame the motion reaches 16; a later
  press, on its next frame. The punch plays at 1.25 (the custom's).
- **Startup in numbers:** custom 2 at Little Mac's size: 13 + 1 frames to the earliest punch, 24 + 1 to the auto one;
  v14: 26 + 1, 47 + 1.

### The guard point (executable: `tools/gigamac_guard_cave.py`, region `gigamac_guard` 0x04C17000 - 0x04C18000)

The game's own guard point (Little Mac's straight's: the kind-2 shield module at fighter +0x72F4, five shapes in
groups; Ultra Instinct's notes proved shapes in game). Kind 0x49 gets **group 2** with 3 capsules (desc bytes 0, 0, 0, 1:
the attacker takes the shield hitlag and pushback):

| shape | joint | from - to (joint space) | radius |
|---|---|---|---|
| 0 the front of his core | 0 (TransN: y up, z forward) | (0, 5, 4) - (0, 11.5, 4) | 3.5 |
| 1 the punching (left, front) upper arm | 0xE LShoulderJ | (0, 0, 0) - (5.99, 0, 0) | 2.4 |
| 2 the forearm and fist | 0xF LArmJ | (0, 0, 0) - (9.4, 0, 0) | 3.0 |

Hooks on Little Mac's specializer (vtable 0x10138058; other kinds run Little Mac's code unchanged): slot 0 (set-up,
0x02F0AF70: Little Mac's, then group 2 built, shapes off), slot 42 (the shield-hit event 0x10, 0x02F0C274: for 0x49 on group 2
it records the damage in float 6, the hit's hitlag multiplier in float 7 and sets flag 0x21000010), slot 43 (shield damage
0x12, 0x02F0C534: for 0x49 in 0x160 with the flag, no shield damage, the event handled). The MSC turns the shapes on with
`ShieldModule(0, 2, shape, on, 2)` in the punch's main (its first frame, by either path) and off when the punch's motion
reaches **12** (the grab boxes' end: about its first 10 frames at 1.25, `gm_ss_guard_end()`), on a catch and in the
punch's end. A guard hit gives him the attacker's shield hitstop: `StopModule(2, n)`, n = floor(min((damage x 0.3846154 + 5)
x multiplier, 30)) (the game's formula, 0x02C26724). Grab boxes never meet shields, so he stays grabbable. Behind him
(his back, the back arm, the hips' back) nothing guards (the shapes test with his skeleton and the punch's animation).

The exe is **the knockback-limits exe (sha1 90be328c..., commit d6f40fd: v7's 1adb66a1 + region kb_limit) plus this
cave**: sha1 `d2219851b74c36e0021b2322e1b351c4edd00b48` (`gigamac_exe_build.py` steps 7 - 8). The two don't overlap: kb_limit
writes 0x04C16000 - 0x04C17000 and 0x02C218EC, 0x04B90034 / 64 / 90 / B4, 0x04B90244 / 48; the guard 0x04C17000 -
0x04C18000 and 0x02F0AF70, 0x02F0C274, 0x02F0C534 (every other word of the result equals 90be328c's).

### The catch and the command throw (0x15F, SpecialSJumpEnd: never entered in vanilla)

- **The catch** (`gm_ss_catch`, every punch frame up to motion 13): the grab boxes put a fighter in the capture (0x3F /
  0x40), but the game moves only the common Catch statuses on to CatchPull, so his status looks for the nearest fighter in
  it within |dx| + |dy| < 36 of his grab point (8 forward, 6 up; the position variables, himself excluded) and goes to
  0x15F: the catch hold (`CatchModule(0x2710)` at its init, as CatchPull), the guard point off.
- **The throw:** his ThrowLw animation (slot 0x26D's entry in main.pac is ThrowLw's) at **0.8** (`gm_ss_throw_rate()`: 45
  motion frames, about 56 game frames), the victim sent ThrownLw (0x7F) at 0.8 by the throw link event (as his
  throws: `LinkModule(0x271b, 0xb, 0x7f, ...)`, the victim id in 0x11000005, Jostle off for it). Its scripts are his
  ThrowLw's with: `Throw_Specifier` kind 0 **20% damage, angle 280 (a spike), KBG 95, BKB 50** (WBKB 0, SFX level 2 / type 1);
  `Throw_Applier` at motion frame **17** (about the 22nd game frame); the quake at the release made **`QUAKE(Kind=6)`
  (XL, one-shot)** with a strong rumble (0x12); ThrowLw's frame-15 hit on bystanders dropped. Change them in
  `tools/gigamac_side_special.py` (`THROW_DMG`, `THROW_ANGLE`, `THROW_KBG`, `THROW_BKB`, `QUAKE_KIND`) and rebuild game.bin /
  expression.bin.
- **In the air:** the punch's dive is clamped: his fall speed moves half the way (`gm_ss_clamp()` 0.5) to **-0.6**
  (`gm_ss_fall()`) each frame (from -7.5 it is there within about 6 frames), then a gentle fall (gravity 0.025, max 0.6);
  his X speed slows by 0.06 a frame (no drift).
- **Landing doesn't stop it:** the throw has no landing status. When he lands the loop only switches to the ground's
  kinetics (MOTION, ground correction) and the throw plays on; if the ground goes (an edge, a platform's end) it switches back
  to the air's. Connect high: throw, spike and quake in the air, FallSpecial at the end; connect low: he lands mid-throw,
  the throw finishes on the ground, Wait at the end. Only the whiff (the punch, before a catch) lands into 0x161 as
  vanilla.
- **The end** (`gm_ss_throw_end`, any way out: the throw's end, a hit on him, a KO): the catch let go (`CatchModule(0x2711)`),
  Jostle back on, his gravity / max fall restored.
- **Handled by the game:** team attack and ungrabbable targets (the grab boxes' own rules: nothing caught, the punch
  whiffs on), shields (a grab box takes a shielding fighter), one victim (the catch takes one), ledges (the punch's ledge
  grab, as the custom's), others hitting him or the victim (his end lets go; the victim's own damage status leaves the
  thrown link).

### Tests

- `gigamac_specials_msc_test.py` (new) on the final mscsb: 0 failures (startup S, guard G, catch C, throw T: HIGH / LOW /
  EDGE / interrupted, whiff W, the shapes on his skeleton through the punch's frames 0 - 11).
- `gigamac_guard_cave_test.py cross_f.rpx KB.rpx` (Unicorn: the three hooks for 0x49 and for Little Mac): 32 ok, 0
  failures. `hitbox_kb_test.py cross_f.rpx v7.rpx`: 82 ok, 0 failed (the KB limits unchanged by the guard cave).
- The bomb / walk / air-run / dash / tread tests and `msc_stack_check` (0 of 2451 scripts, globals 102 / 128) as in v13.

### Not confirmed in game (v14)

- The guard point as a whole: that group 2's shapes block in game for kind 0x49 (Little Mac's group 1 and Ultra
  Instinct's shapes do), the attacker's pushback, the shapes' joint bindings on his skeleton, the hitstop's feel; a
  projectile on the guard (the shield event's message for an article).
- The take-off V speed: set from MSC (energy 1, 3.8 / 2); if the game also sets it natively he would rise faster than the
  slowed arc.
- The catch by position: a fighter caught by someone else's grab next to his grab point at the same moment could be
  taken (36 units).
- The victim's ThrownLw at 0.8 lining up with his ThrowLw at 0.8 (both his own rate's links, as his throws); the spike's
  knockback on landing mid-throw (the victim is released on the ground: a spike there bounces).
- The XL quake's strength (kind 6, Arceus's) against what "strong" means to the user.

## GigaMac v15: the side special's catch (executable), its guard point from the apex; the charge rules; solid while walking; bigger explosion

The user's words: "Side special's punch doesn't grab or catch opponents"; "make it so using side special doesn't remove
his explosion charge"; "give side special guard point at the apex of the jump"; "make it so Giga Mac is solid while
walking, from the start of his stride. This means fighters can't pass through him"; "Rolls should be able to pass
through him though"; "make sure that grabbing ledge resets the explosion charge"; "make the explosion charge reset when
he gets KO'd"; "make sure Giga Mac doesn't charge his explosion on the respawn platform"; "make his explosion hitboxes
slightly larger to match the visual better".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_guard_cave.py --rpx KB.rpx --out guard.args; python3 tools/rpx_patch.py KB.rpx cross_f.rpx $(cat guard.args)
        (KB.rpx: the knockback-limits exe 90be328c, gigamac_exe_build.py step 7; v14's d2219851 is refused: build from
        the one before it)
    python3 tools/gigamac_guard_cave_test.py cross_f.rpx KB.rpx; python3 tools/hitbox_kb_test.py cross_f.rpx v7.rpx
    python3 tools/gigamac_specials_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --pac main.pac --vbn model.vbn
    python3 tools/gigamac_solid_msc_test.py gigamac.mscsb
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c fighter_param.bin

### Why the punch never caught (exe, read in v7's `cross_f.rpx`)

v14 waited in the punch (0x160) for a grab box's victim to be in the capture (0x3F) and then went to the throw. The
victim never got there. A grab box doesn't capture on its own: the capturer's CatchModule (vt +0x8C, `0x02C18DC8` ->
`0x02BEFC9C`) calls the victim's CaptureModule (vt +0xBC, `0x02E5E37C`), which links the two (`0x02C55614`), builds link
event 8 (+0x20 the grab box's TargetStatus, +0x18 "accepted" = 0, +0x1C joint = -1, +0x36 = 1) and sends it to the
capturer (`0x02C55A14`). If the capturer leaves +0x18 at 0 the victim unlinks (`0x02E5E794` -> `0x02C5579C`) and returns
0: no status change, no hit, nothing seen by either side. Accepted, the victim's status is set to the TargetStatus
(StatusModule +0x54) and it is held at joint +0x1C (`0x02C57730`).

The capturer's answer: its event handler `0x02E31A90` first asks the specializer's slot 38 (vt +0x13C; 0 = handled,
the rest skipped), and otherwise answers event 8 only in Catch / CatchDash / CatchTurn (0x35 / 0x37 / 0x39,
`0x02E31F68`: +0x1C = 0x1A, +0x18 = 1). Command grabs answer it in their own slot 38: Ganondorf's `0x02EEBB30` (status
0x154, TargetStatus 0xB8; it then goes to 0x15C) and Bowser's `0x02F06314` (0x15C - 0x15D, 0xBE, +0x1C = 0x1A). Little
Mac's slot 38 is `0x02F0CF04` `li r3, 1; blr` (only his vtable 0x10138058 names it, entry 0x10138194): Giga Mac runs it,
so nobody answered his punch's event and the capture was dropped every time. The same thing made Byleth's
special-status grab boxes never catch (fighters/master/README.md).

**The fix** (the game's own mechanism, `tools/gigamac_guard_cave.py` item 4): Little Mac's slot 38 now branches to the
cave. For kind 0x49 in 0x160, event 8 with TargetStatus 0x3F: +0x1C = 0x1A (his ThrowN, as the common Catch's answer),
+0x18 = 1, flag 0x21000011 on, return 0. Anything else (any other kind, Little Mac included; another event, status or
TargetStatus) returns 1 as the stub did. The victim's own code then puts it in CapturePulled (0x3F) at his hand, as it
does for any grab. His MSC (`gm_ss_catch`) goes to the command throw (0x15F) when it sees the flag (cleared at the
punch's start and when read); the slot scan that v14 relied on only records which fighter it is (`gm_ss_target`).
v14's "caught by someone else next to his grab point" problem is gone with it: only his own capture sets the flag.

The cave: 181 words, magic 'GMG2' (v14's 'GMGP' is refused: rebuild from the KB-limits exe). On `90be328c` (step 7):
**`1ed84190c12cda314f18f88ad7f27dc32ffd297b`**. Hooks: slot 0 `0x02F0AF70`, slot 42 `0x02F0C274`, slot 43 `0x02F0C534`,
slot 38 `0x02F0CF04`.

### The guard point from the apex

- On from the leap's apex or the punch's first frame, whichever comes first, to the punch's last active frame (motion
  frame 11; off when it reaches 12, as v14). The apex: in the leap's loop (`gm_ss_leap`), his summed vertical speed
  (`KineticModuleF(1, 1)`, read before the frame's gravity) less the leap's gravity (his / 4) <= 0, i.e. the first frame
  he doesn't rise. The jump scripts' Add_Momentum is part of that speed.
- **The apex** (the tests' kinetics: take-off 3.8 / 2 ground, 4.4308 / 2 air, gravity 0.12 / 4, the jump scripts'
  Add_Momentum / 2): **jump frame 38 from the ground, 44 in the air.** With no input the punch comes on frame 48, so the
  guard point is on 10 frames (ground) / 4 (air) before it. **With the early input** the punch comes on frame 27, before
  the apex: the guard point starts with the punch, as in v14.
- A hit on it in the leap: the same as in the punch (slot 42's flag, the attacker's shield hitstop for him); slot 43 also
  takes 0x15E (no shield damage). The leap's end turns it off (the punch's main turns it back on the same frame).

### The explosion charge

`gm_bomb_update` (every frame) now:

| what | the charge |
|---|---|
| on the ground, not walking (Wait, crouch, landing, attacks, ...) | builds (+1 a frame, to 1200) |
| Walk | kept (each lead-foot plant spends it, as before) |
| JumpSquat / Jump, any air status, tumble (0x47 - 0x5B), techs (0x64 - 0x68) | 0 (as before) |
| **the side special** (0x153 SpecialS, 0x15E leap, 0x160 punch, 0x15F command throw, 0x161 landing) and the FallSpecial after it | **kept** (`gm_bomb_ss`: no reset in the air from its start to its end; a ground frame of it builds as any ground status) |
| FallSpecial after any other special | 0 (as before) |
| **a ledge grab** (0x72 CliffCatchMove, 0x73 CliffCatch, from any status, the side special included) | **0, the glow cleared** (`gm_bomb_clear`) |
| **a KO** (0xB1 Dead: blast zone, star / screen KO, stamina, sudden death all use it, in any situation) | **0, the glow cleared** |
| **the respawn wait / platform** (0x14C, 0xB2 Rebirth) and Entry (0x14F) | **0 every frame** (no build on the platform, whatever its situation reads) |

KO today (before v15): only `situation != ground` reset it. Dead keeps the situation it starts in (its pre `StatusModule(5, 5, ...)`),
so a KO standing on the ground (stamina, sudden death) kept and even built the charge during Dead; Rebirth's pre sets the
air, but the user saw it build on the platform, so it reads as ground there. Now `gm_bomb_clear()` (charge 0,
`gm_bomb_ss` 0, the full-charge glow off: `EffectModule(0x20, 0x19)`, `gm_bomb_cue_s` -1) runs every frame of those
statuses and at the inits of CliffCatchMove (`func_203`), Dead (`func_220`) and Rebirth (`func_234`). After the platform
(Fall, then a landing) it builds again from 0.

### Solid while walking (`gm_solid_update`, every frame from `func_82`)

- In Walk (0x1) and WalkBrake (0x2), from their first frame: every other fighter in his column (its feet from 6 under his
  to 30 over them: `gm_sl_below` / `gm_sl_h`) is kept **12** (`gm_sl_w`: his half width 7.5 + 4.5) from his centre on the
  side it was on before it touched him, through the position variables (writing a slot's X is the game's set_pos). It
  remembers each fighter's side, so even a fighter launched past him in one frame is put back on its side. Walking,
  dashing, running, launched, tumbling and airborne fighters stop at him; a standing fighter he walks into is pushed
  ahead at his speed. His own X is never moved back past last frame's.
- **He holds** (doesn't advance that frame) when a fighter can't be pushed: one pushed last frame that is now more than
  0.5 (`gm_sl_stuck`) deeper than his own advance (a wall, or a fighter pressing into him: both stop, neither is pushed
  back), or **a ledge**: a fighter in front on his floor (feet within 2) whose floor ends within the push is placed at
  most 4 (`gm_sl_foot`) short of the end (found with Wait's teeter check `GroundModule(0x2726, d)`, halved 8 times) and
  never pulled towards him (one already nearer the end stays). Nobody is pushed off a ledge (v10's rule).
- **Passes through** (`gm_sl_passes`): **rolls**: EscapeF / EscapeB (0x20 / 0x21) and also the getup roll (0x55), the
  tech roll (0x65), the trip rolls (0x88 / 0x89) and the ledge roll (0x77): every roll, as a roll is meant to pass; held /
  thrown fighters (0x3F - 0x44); the ledge (0x72 - 0x7A); KO / respawn / entry and the game's scene statuses (0xB1 -
  0x151, taunts 0x14D / 0x14E excepted). A fighter that ends a roll overlapping him is put out on the side it rolled to.
- The one-frame order: his update comes before his own move, so the centres are 12 less his step (10.9 at 1.1 a frame)
  for a fighter blocked in front; against a wall up to two steps and 0.5 (9.5 in the test) as the wall is found by
  the fighter not staying where it was put.

### The explosion's size: matched to the effect

The visual is common effect 0x1000017 (ptcl set 22, "PtcCommonBombA"), at size r x 1.35 / 8 (r: the charge's base,
4.5 - 47). Its radius per unit of size: Nintendo's own item scripts pair it with their hitboxes: the barrel / box /
carrier box at size 1.0 with radius 9.6, the capsule / party ball 0.9 with 9.6, the Bob-omb 2 with 16 (1 with 8),
Bombchu 1 with 15, Link's bomb 1 with 12 (vanilla animcmd/item, read with `python3 -I`). A particle run of the effect (fx_render's
emitters) gives the fireball's edge at about 11 per unit in its first frames. v8 - v14 had the Bob-omb's 8 per unit
(the sourspot's edge = 8 x size); v15 takes the crates' 9.6: **all three radii x 1.2** (`gm_bomb_fit()`), the centres,
the effect's size and the windbox's angle / knockback unchanged:

| charge | main (before -> v15) | sourspot | windbox |
|---|---|---|---|
| 0 | 4.5 -> **5.4** | 6.08 -> **7.29** | 6.75 -> **8.1** |
| 600 | 25.75 -> **30.9** | 34.76 -> **41.72** | 38.63 -> **46.35** |
| 1200 (full) | 47 -> **56.4** | 63.45 -> **76.14** | 70.5 -> **84.6** |

The sourspot's edge is now 9.6 x the effect's size (11 would be x 1.375). The v11 shield logic uses the new radius (its
reach `gm_bomb_shield_start(rb)` and the windbox's shield cap); a shield 100 in front is now in the full windbox's reach
(98.6 + the foot offset).

### Tests

- `gigamac_guard_cave_test.py cross_f.rpx KB.rpx`: 0 failures (slot 38: the accepted case (+0x18 1, +0x1C 0x1A, the flag,
  nothing called) and every rejection (events 4 / 0xF, TargetStatus 0xBD, status 0x15E / 0x35, kinds 0x29 / 0x3C: 1,
  the record untouched); slot 43 on 0x15E). `hitbox_kb_test.py cross_f.rpx v7.rpx`: 82 ok.
- `gigamac_specials_msc_test.py` (65 checks): the apex (ground 38, air 44), the guard off while rising, on from the apex
  through the punch, a guard hit in the leap, the early punch before the apex; the flag catch (with the target seen, with
  nobody seen), no flag: no catch (someone else's capture, another status, past the window), a leftover flag cleared.
- `gigamac_solid_msc_test.py` (new, 38 checks): blocked walk / dash / run / launched (6 and 25 a frame) / airborne /
  tumbling fighters, both facings, WalkBrake, head on; a standing fighter pushed at his speed; overlapping on the first
  frame; nothing in other statuses; every roll passes; over / under his column; held, ledge, KO'd, respawning not moved,
  taunting solid; the wall; ledges at 30 and 21; three fighters at once.
- `gigamac_bomb_msc_test.py` (+v15: the side special's paths (whiff, catch and throw, landing mid-throw, 0x161, landing
  from the leap), FallSpecial after another special, a ledge grab from three states, every KO path, the platform for 400
  frames in both situations, then building again; the new sizes in every size check), the walk / air-run / dash / tread
  tests and `msc_stack_check` (0 of 2467 scripts, globals 107 / 128): 0 failures.

### Not confirmed in game (v15)

- The catch: that the victim's CapturePulled -> CaptureWait at his ThrowN (joint 0x1A) and the throw's link event (v14's
  Thrown 0x7F) play as with his own grab; the capture event's timing against his status loop (the flag is read on the
  next loop).
- The apex frame: Add_Momentum's timing inside the frame (a frame either way).
- Solid: `GroundModule(0x2726, d)` read as "his floor ends within d ahead" (Wait's teeter check; not traced natively);
  the game's own push between fighters (Jostle) is left on (12 is wider than its reach); a fighter set inside a wall is
  assumed put back by its own collision; a fighter pushed by set_pos keeps its own speed.
- The explosion's visual: the fit is Nintendo's crate pairing (9.6 per unit of size); the particle run says about 11.

## GigaMac v16: the command throw's slow wind-up and pause; a longer, stronger spike quake; no special fall; full-tilt walk

The user's words: "Can add a small pause and increase the startup of the throw from side special, maybe around 3x slower
with his arms up?"; "Also make the spike's screen shake stronger and last longer"; "And please remove the special fall
from side special and remove it after the throw"; then, asked about a limit: "There doesn't need to be a side special
limit because it sends him down extremely fast with high recovery if it whiffs"; "Also please make it so that Giga Mac's
walk only uses the most forward walk speed, rather than having different speeds". MSC only (no exe, ACMD or param change).

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_specials_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --pac main.pac --vbn model.vbn
    python3 tools/gigamac_walk_msc_test.py gigamac.mscsb fighter_param.bin
    python3 tools/gigamac_bomb_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c fighter_param.bin

### The throw's wind-up and pause (`gm_ss_throw_phase`, 0x15F's loop)

- **The arms-up peak:** ThrowLw's (slot 0x26D in v8's main.pac) hands are highest at **motion frame 9** (LHandN 25.2,
  RHandN 23.8 above his feet; 24.9 / 23.1 at 8, 24.8 / 23.9 at 10), then come down for the slam (20.4 at 12, -2.8 at 14).
  Measured with `omo.world` on his skeleton (model.vbn), frames 0 - 44.
- **Phases** (motion frames): 0 - 9 at **0.8 / 3 = 0.2667** (`gm_ss_windup_rate()`), held at 9 for **9 game frames**
  (`gm_ss_pause()`, rate 0), 9 - 17 (the slam to the release, Throw_Applier) at **0.2667** (`gm_ss_slam_rate()`: the
  whole startup to the release is 3x slower, as asked), then **0.8** (`gm_ss_throw_rate()`, as v14) to the end. Each is
  one constant.
- **Timing** (game frames from the throw's first frame, the specials test's run): **the release on frame 72 (v15: 23)**;
  **107 frames in all (v15: 56)**. The spike (Throw_Applier) and the ACMD's XL quake still come on the release's motion
  frame, whatever the rate.
- **The victim:** the link event sends the victim's ThrownLw rate in work float 0x1000006 (the common Throw status does
  the same with its own rate). v16 sends **0.2337** = 17 / (9 / 0.2667 + 9 + 8 / 0.2667) = the rate that brings the
  victim's motion to the release frame on his release frame (the test: motion 16.8 - 17.0 at his release). Its position
  follows his ThrowN joint (the capture's link) through the whole wind-up and pause in any case. If the game instead
  links the victim's motion to his frame by frame, it is exactly in sync. Which of the two happens isn't traced.
- In the air the gentle fall (-0.6 max) runs through the whole longer throw (up to about 64 units fallen). Landing
  mid-throw still doesn't stop it. The guard point stays off through it.

### The spike's screen shake (the exe, read in v7's / the KB exe)

- `QUAKE(kind)` (ACMD, handler `0x02BD9E64`) and MSC `CameraModule(3, kind)` / `CameraModule(0x2710, kind)` (handler
  `0x02C160EC`) both call the fighter CameraModule's vt `+0x1C4` (`0x02C16D98`, vtable `0x101040A8`). It takes only the
  kind: no strength or length argument. `QUAKE_STOP` is vt `+0x1D4` (`0x02C16E9C`, ACMD only; MSC has no stop).
- Kind 1 only sets a flag on his module (`+0xD`): the continuous loop that needs QUAKE_STOP(1). Kinds 2 - 7 go to the
  global quake manager `0x02D39248`, which plays a camera animation per kind from `motion/camera/quake_camera/` (string
  table `0x1011EF20`): 1 `s_loop`, 2 and 3 `s` (2 at half strength: the update scales it by 0.5), 4 `m`, 5 `l`, 6 `xl`,
  7 `pow_block`.
- **No stacking:** the update (`0x02D38F8C` on) shows only the highest active kind; others running at the same time aren't
  added. Asking a kind again restarts its animation from frame 0, unless it started less than 6 (kinds 2 / 3), 7 (4) or
  11 (5 - 7) frames ago (then it is ignored; `0x1011EF14` - `0x1011EF1C`).
- **The amplitude and length of each kind are its camera animation's** (the `quake_camera/<kind>` files): they aren't
  in the exe or in this repository's files, so they aren't measured here. By the game's own order kind 7 (the POW Block's)
  is above XL (6).
- **v16:** at the release (the throw's loop, the frame after the ACMD's XL) **kind 7 + the strong rumble 0x12**
  (`ControlModule(0x2714, 0x12, 0)` = ACMD `Rumble(Kind=0x12)`, handler `0x02BD9664`). Both again **every 12 frames**
  (past kind 7's 11-frame lockout), **5 times in all** (release + 0, 12, 24, 36, 48). So the shake runs 48 frames plus one
  POW Block animation, against v15's one XL animation, with five rumbles against one. Constants: `gm_ss_quake_kind()`,
  `gm_ss_quake_every()`, `gm_ss_quake_n()`, `gm_ss_rumble()`.
- **It always stops:** only one-shot kinds are used (each animation ends by itself). The re-issues run in the per-frame
  hook (`gm_ss_quake_update`) whatever status he is in, stop after the 5th, and stop at once at a KO / respawn (Dead,
  Rebirth, the wait, Entry). A hit or KO before the release starts none.

### No special fall after the side special

- Every way the side special ended in FallSpecial (0x10) now goes to **Fall (0xE)**: the whiffed punch's end
  (`func_2292`), the throw's end in the air (`gm_ss_throw_loop`), and the punch landing (0x161) when its end comes in the
  air (`func_2296`). From that Fall everything comes out as from any Fall (tested: double jump, aerial, side special
  again, up special, air dodge), and he lands with the normal landing (no LandingFallSpecial lag).
- Kept as they are: the whiffed punch's dive (its game script's Set_Momentum -7.477 down) and its own landing (0x161, the
  move's landing animation from the punch's frame less 10; at least 20 frames, `0x1600000A`), and the leap's landing before
  the punch (0x15E on the ground -> LandingFallSpecial 0x19 with the move's landing lag 8, `0x1600000B`). That is the move's
  own landing, not a landing after special fall. Nothing in the vl row or the status flags puts him in special fall
  otherwise.
- **No limit** on side specials per airtime (the user's decision): he can chain them in the air. Each one's whiff dives
  him down fast with its endlag, so it doesn't stall or recover upwards.
- **The charge:** v15 kept it through the FallSpecial after the side special. Now it is kept through the **Fall right
  after it**, to the landing (then it builds). Any other air action out of that Fall (jump, aerial, air dodge, another
  special but the side special) resets it as any air status. A Fall not straight after the side special resets it as
  before.

### The walk: full tilt only (`gm_walk_full`, in Little Mac's walk speed code `func_774`)

- Before: Little Mac's walk took the walk speed target as stick x `walk_speed_max` (with its build-up per frame) and the
  animation's rate from that speed (`func_772`), so a half tilt walked at half speed and half rate. v11's stride lock then
  held each stride at its highest rate since lift-off.
- Now any tilt in the walk range (at least the walk threshold, common `0x2000001`) counts as a full tilt in that code (its
  only arg7 = 1 caller is Walk). Speed, build-up and rate are the full tilt's, for the whole stride and pause cycle (the
  delays were 1.0 at every tilt already). Letting go (under the threshold) is as before: the stride lock's rate held to the
  plant (at least 0.5), then WalkBrake. Everything keyed to the walk's motion frames (the step explosions, the charge, the
  armor, the footstool block, the solidity, the edge stop) is unchanged and now always runs at full tilt's timing.
- The walk test: every tilt (1.0, 0.5, 0.3, 0.2) gives the full tilt's step rate 1.0 and the same 143-frame cycle. A
  stride whose tilt drops to half runs exactly as at full tilt.

### Tests

- `gigamac_specials_msc_test.py` (84 checks): the phases, the victim's rate, the release / length, the gentle fall and
  guard off through the longer throw, the quake / rumble (kind 7 at the release and every 12 frames, 5 in all, none
  after; none when the throw is interrupted before the release; one when he is KO'd or respawns after it; 5 when hit after
  it), Fall at every end and acting from it, no `func_16(0x10)` left in the side special's loops.
- `gigamac_walk_msc_test.py`: the full-tilt rates and cycle at every tilt. `gigamac_bomb_msc_test.py`: the charge kept
  through the side special's Fall, reset by an air action out of it or a Fall from elsewhere.
- The bomb / solid / air-run / dash / tread tests and `msc_stack_check`: 0 failures.

### Not confirmed in game (v16)

- Whether the victim's ThrownLw follows the event's rate (0.2337, meeting him at the release) or his motion frame by frame.
- The quake: the POW Block animation's own strength and length (not in our files); that 12-frame restarts read as one long
  shake.
- The rumble 0x12 re-issued: whether a new rumble restarts the pattern or is ignored while one runs.

### Package

`GigaMac_v16.zip`: only `fighter/gigamac/script/msc/gigamac.mscsb` (sha1 `8155d6caa89759f0560befd7b795f917558e7d4e`),
installed over v15 (keep v15's `cross_f.rpx` `1ed84190`, v14's ACMD / main.pac / vl, fighter_param, v1's littlemacg).
`port_check.py` over v3 - v16: 0 errors, 16 warnings (as v15).

## GigaMac v17: a 14-frame jumpsquat, weight 170; the command throw's slam at full speed

The user's words (with a screenshot of the arms-up peak of the side special's throw): "Can you make it so Giga Mac has a
14 frame jumpsquat and that side special's throw begins moving faster from the part where he begins slamming his hands
down?"; then: "and please adjust his weight to 170". No exe, ACMD, motion or vl change.

    python3 tools/fighter_param.py set V8_FIGHTER_PARAM.bin fighter_param.bin 0x49 jump_squat_frame=14 weight=170
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_airrun_msc_test.py gigamac.mscsb --param fighter_param.bin      (section Q: the jumpsquat)
    python3 tools/gigamac_specials_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --pac main.pac --vbn model.vbn
    (and the walk / bomb / tread tests with the same fighter_param.bin, the solid / dash tests, msc_stack_check)

### The jumpsquat: 14 frames (`param/fighter/fighter_param.bin`, kind 0x49's row)

- **Where it comes from:** fighter_param word 12, `jump_squat_frame` (u32, id `0x1300000C`, "Jump Startup Frames" in
  `reference/fighter_param_attributes.csv`). Kind 0x49's row (added by v3 as a copy of vanilla Giga Mac's, v8's walk
  stats) had **5** (vanilla Giga Mac's and Little Mac's). His MSC's JumpSquat (status 0xA, Little Mac's code) reads it:
  the motion init (`func_584`) plays the JumpSquat motion (0x18, `FitLittlemacBodyMainA03JumpSquat.omo`, 3 frames) at
  length / `jump_squat_frame` (+ 0.001 when under 1), the exec (`func_489`) takes off (the air situation, the jump
  kinetic, flag `0x1E000099`) on the frame the motion's next step reaches its end, and the main goes on to Jump (0xB).
  Nothing hard-codes a frame, so the param alone sets it, whatever the motion's length.
- **The change: 5 -> 14** in kind 0x49's row only (byte offset `0x1F907` of v8's file; Little Mac (0x29) 5 and littlemacg
  (0x3C) 5 untouched). Shipped as the file, as v8 and GigaMac_params shipped it: v8's (sha1 `80631c60...`, the user's
  `4a240aa0` + his row) with the two words of this version changed, nothing else (2 bytes differ). The same command on
  the user's own file gives the same change if it has moved on since.
- **Measured** (`gigamac_airrun_msc_test.py` section Q, the compiled MSC in the status-flow simulator): the jump pressed
  on frame 0 (in Wait, Walk before its stride lock, Dash, Run, RunBrake, Turn, TurnDash, TurnRun, Squat, SquatWait,
  GuardOn / Guard / GuardOff: out of shield), JumpSquat from frame 1, on the ground through frame 13, **off the ground on
  frame 14** (the take-off: in the air and rising that frame), Jump from frame 16 (the frame after JumpSquat's main sees
  the take-off flag). With 5 the same run takes off on frame 5: the count is the param's, in the same sense as vanilla's
  5. The motion's rate 3 / 14 + 0.001 = 0.2153; any motion length (1 - 20 tried) gives the same 14.
- **What uses it** (none assumes 5): the air run's (ledge run's) ground jump plays his JumpSquat in the air with the
  ramp's fall, so it now lasts 14 frames there too (falling slowly, the X held) before Jump; the short hop is the jump
  button let go before the take-off (`func_547`), so its window is now 14 frames; up smash / up special out of JumpSquat
  (its enable flags) are open through all 14; the explosion charge is 0 from JumpSquat's first frame (as before); the
  stride lock, the solidity, the tread / footstool rules, the guard point, the dash and the side special don't read it.
  The tests' mock now uses 14 and the JumpSquat motion's 3 frames (`JS_FRAMES`, `LEN[0x18]`); the air-run / dash /
  tread jumps pass with it.

### Weight 170 (the same file and row)

- fighter_param word 33, `weight` (float, id `0x03000021`): kind 0x49 **140 -> 170** (vanilla Giga Mac's 140; byte
  offset `0x1F96E`, `0x430C0000` -> `0x432A0000`). Little Mac 82 and littlemacg 140 unchanged.
- His MSC doesn't read his weight (no `0x3000021` anywhere in gigamac.c), and none of the tests assume 140: the bomb
  test's knockback figures are for the fighters he hits (weight 100 / 60), the solidity and the throw's victim handling
  don't use weight. In game it is the knockback formula's 200 / (weight + 100): its damage-dependent part x 0.741 instead
  of x 0.833 (about 11 % less), and weight-dependent throws on him play slower, as the game does for any weight.

### The command throw's slam at the throw's speed (`gm_ss_slam_rate()`, 0x15F's loop)

- `gm_ss_slam_rate()` **0.8** (v16: 0.8 / 3): from the end of the pause at the arms-up peak (ThrowLw's motion frame 9, the
  user's screenshot), when his hands start down, the throw plays at its normal speed 0.8 (v15's) through the release and
  after. Kept: the wind-up 0 - 9 at 0.8 / 3 (`gm_ss_windup_rate()`), the 9-frame pause (`gm_ss_pause()`), the gentle fall,
  landing not stopping it, the guard point off, the POW quake x 5 from the release, Fall (no special fall), the charge.
- **Timing** (game frames from the throw's first, the specials test's run): the wind-up to motion 9.07 on frame 33, held
  frames 34 - 42, the slam from frame 43 (9.87, then + 0.8 a frame), **the release (motion 17, Throw_Applier, the quake)
  on frame 52** (v16: 72; v15: 23), **87 frames in all** (v16: 107; v15: 56).
- **The victim's ThrownLw rate** (the link event's `0x1000006`, `gm_ss_victim_rate()`: release / (peak / wind-up + pause +
  (release - peak) / slam), the same formula as v16 with the new slam): 17 / (33.75 + 9 + 10) = **0.3223** (v16: 0.2337).
  Its motion is at 16.76 on his release frame and 17.08 on the next: it meets him within a frame, as v16's (16.83).

### Tests

- `gigamac_specials_msc_test.py` (86 checks): the slam at 0.8 from the pause's end, every frame from there at 0.8 (release
  and after), the release on frame 52 and 87 frames in all, the victim's 0.3223 reaching the release, the wind-up / pause,
  quake / rumble, fall and landing checks as v16.
- `gigamac_airrun_msc_test.py` (118 checks with `--param`): section Q (above), the file's kind 0x49 row (14 / 170) and
  Little Mac's / littlemacg's unchanged; the G / J jumps with the 14-frame JumpSquat.
- The walk / bomb / tread tests on v17's fighter_param.bin, the solid / dash tests, `msc_stack_check` (0 of 2482
  scripts, globals 110 / 128): 0 failures. `port_check.py` over v3 - v17 (CSS icons v2 after v7): 0 errors, 16 warnings
  (as v16).

### Not confirmed in game (v17)

- The jumpsquat's frame-exact count in game: the simulator's order (the status shift the frame after the request, the
  exec before the kinetics) is mocked; the code path and the param are the game's, so it is 14 in the sense vanilla's 5 is
  5. The CPU may time its jumps by the param (it reads the same row).
- The ledge run's jump now 14 frames of falling JumpSquat before the Jump (the user may want it shorter there).
- The victim's ThrownLw following the event's rate (as v16).

### Package

`GigaMac_v17.zip`: `fighter/gigamac/script/msc/gigamac.mscsb` (sha1 `f63136aa84ef30c2da723d85876ebc687c024a5a`) and
`param/fighter/fighter_param.bin` (sha1 `6f933e99baff2b7fb2f49e339f4edc485438cd79`: v8's with kind 0x49's jump_squat_frame
14 and weight 170), installed over v16 (keep v15's `cross_f.rpx` `1ed84190`, v14's ACMD / main.pac / vl,
v1's littlemacg).

## GigaMac v18: the neutral special as a Flash Fist (Jiren's, DBFZ); Crash Run

The user's words: "Can you make Giga Mac's neutral special into a move similar to Jiren's Flash Fist in DBFZ? This
means it isn't chargable any more and the startup for the attack uses the charge animation until around the time of the
punch, which should activate on its own rather than on a button press. The punch should barely move him forward at all.
And the punch itself should only have a hitbox that deals no damage that forces the opponent into the line of the main
hitbox. The punch's main hitbox should be a line that goes from Giga Mac to far past whatever blast zone he's facing
with an extremely short travel time ... 17% and send at a 48 degree angle with high hitstop and no sdi multiplier ...
high base knockback and decent growth. The startup of the punch should be 24 frames with about 30 frames of recovery.
The punch's line/hitbox should win every clank and eliminate any projectile. There should be slight shield push and high
shieldstun as well as doing 2/5 shield health ... make projectiles eliminate themselves on Giga Mac's body starting from
frame 4 until partway through the frames of the punch is in its recovery, and when that happens on his body specifically
show miss large close hit marks on him. I'd like the effect for the punch to be similar to Jiren's with a windy
shockwave on the release in the direction of the fist and a large line being formed but instead of orange, make it
blue." Then: "make Giga Mac's run use Crash Run once it begins moving faster than his walk speed" (Smash Tour's), "The
crash run hitbox should match the effect"; "make neutral special in the air have slightly less gravity and after the
release of the punch make Giga Mac air stall and then gently fall after a few frames"; "make the punch's line flash
white and blue when shielded or hit, and add a matching outline to Giga Mac's arm that matches the line color during
the punch"; "make the line's flash play a sound on hit"; "Also play the sound when it's shielded".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT        (game.bin / effect.bin; motion.mtable: v3's)
    python3 tools/gigamac_exe_build.py BASE.rpx WORK                     (step 9: tools/gigamac_nspec_cave.py)
    python3 tools/gigamac_nspecial_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --acmd V14_ANIMCMD_BODY OUT --pac main.pac --vbn model.vbn
    python3 tools/gigamac_nspec_cave_test.py cross_f.rpx

Frames below are move frames: frame 1 is the B press (SpecialN 0x152, whose main asks for 0x157; 0x157's main runs at
the end of frame 1). Ground and air have the same frames.

### The move (`gigamac.c` "GigaMac v18": `gm_ns_*`, statuses 0x157 / 0x15B)

| frames | what |
|---|---|
| 1 | SpecialN (0x152): the KO meter full still gives KO Uppercut (0x15D), as vanilla |
| 2 - 21 | the startup: status 0x157 playing the charge animation (SpecialNStart / SpecialAirNStart) at rate 1; no charge (0x158 is never entered), no button is read: the punch comes out on its own when 0x157's motion frame reaches 19 (`gm_ns_go`) |
| 4 - 42 | the body boxes (the projectile nullify window): ids 3 - 7, Part 2 |
| 22 | the punch status 0x15B (SpecialNDash / SpecialAirNDash; its main at the end of frame 21) |
| 23 | the pull boxes (that frame only) |
| 24 | the line, half its length (the "extremely short travel time": 1 frame to reach) |
| 25 - 27 | the line, all of it |
| 28 - 57 | the recovery: 30 frames, the motion's rest (frames 6 - 49) at rate 1.4838; Wait (Fall in the air) asked for on 57: actionable on 58 |

- **The line** (id 0, Part 0, bone 0): 17 %, 48 degrees, KBG 75, BKB 80, hitlag x2 (23 frames of hitstop:
  (17 x 0.3846 + 5) x 2), SDI x0, Clang 1, rebound 0, shield damage 0, shieldable, every target, both situations,
  facing restriction 3 (launched the way he faces), size 6 (6.5 in game) from Z 8 to Z 1010 (1101 game units ahead, 1107
  with its radius; the farthest blast zone from a stage edge is 1057), at the fist's height (9.2 above bone 0 on the
  ground, 5.5 in the air: the fist with the air motion's TransN). Knockback (Mario, weight 100): 110 at 0 %, 140 at 30 %,
  170 at 60 %, 210 at 100 % (vanilla Straight Lunge's full charge: 119 at 0 %). It goes through walls (no ground /
  wall check).
- **Shields:** 17 x 1.19 = 20.2 of a shield's 50: 0.405, the user's 2 / 5 (exactly 0.4 needs shield damage -0.19; it is
  never negative). Shield stun 30 frames (17 %'s own: 13) and a slide of 6 units (the explosion's 22): the step
  explosion's shield tracker (`gm_bomb_track`, v11) with this hit's values (`gm_bomb_tst` / `gm_bomb_tpd`): the
  shields in guard damage and hitlag ahead of him within the line's reach on its level, found from the frame after the
  line's first and for 4 of his frames after it goes.
- **The pull** (frame 23, ids 1 (and 2 in the air), Part 1): windboxes, no damage, weight-based set knockback 90 /
  KBG 100 (82 on a weight-100 fighter: 2.5 units a frame), flinchless, no hitlag / graphic, not shieldable: id 1
  270 degrees (down) 8.5 above the line, in the air id 2 90 degrees (up) 8.5 below it, size 4.6, Z 10 - 28 (the fist).
  On the ground id 1 hits only fighters in the air (one on the ground is in the line already). A centre up to 14.3 off
  the line is moved to within 3.4 (weight 60) - 6.4 (weight 135) of it by the line's last frame: inside its 6.5.
- **The body boxes** (ids 3 - 7, Part 2): no damage, HitBits 0 (no target: they meet nothing unless the cave forces it), Clang 1, not
  shieldable / reflectable / absorbable, flinchless, no hitlag / graphic: HipN r 10, BustN r 10, HeadN r 8, the
  punching arm RArmJ (the vanilla punch's capsule X 8 -> -17, r 5), the guarding hand LHandN r 5 (joint ids: model.jtb
  n - 1). On SpecialNStart / SpecialNDash and the air ones (main.pac + model.vbn), every joint is inside one on every frame
  they are out, but the guarding elbow (LArmJ) and a foot, up to 0.64 model units outside.
- **Clanks and projectiles: the executable** (`tools/gigamac_nspec_cave.py`, region 0x04C18000, step 9 of
  `tools/gigamac_exe_build.py`). Two hooks, each a 4-word far call (the cave is out of a `bl`'s reach):
  - 0x02C0F8EC, the pair test of the hit pass (after the game's own mask test `0x02D42C44`). When one side is his line
    (Part 0 in 0x15B) or a body box (Part 2 in 0x157 / 0x15B), the other side's category decides: in the clank pass
    against a weapon (category 1), it is a clank. Otherwise a body box never pairs (it touches no fighter) and the line
    keeps the game's answer.
  - 0x02C0A7C0, the clank's priority compare (damage x the rebound factor, with the 9 % window). His marked side always
    wins (f12 = f29); the other side always loses (f12 = f29 - 1). A body box that beats a weapon also requests the
    guard mark on him: EffectModule vt +0x44 with common 0x0100001F (PtcCommonGuardMark), size 2.0, at the record's
    point.
  - Established (read in the executable, `gigamac_nspec_cave_test.py` 99 checks): the pass order, the masks, the
    compare, the effect call. Inferred: that a weapon losing a clank is removed by the game's own clank-loss handling
    (most projectiles are), and that the mark is the user's "miss large close hit marks". Items thrown (category 4) are
    not covered.
  - **v24 correction:** v18 - v23's cave read the owner category, a BYTE (container / record +0x1C: the game's init
    0x02C0EEB4 `stb r7, 0x1C(r3)`, the pair pass's copy 0x02C0FA68 / 0x02C0FAA0 `lbz` / `stb`), with `lwz`: a weapon's
    word is 0x01xxxxxx, never 1, so the projectile cases never matched in game ("it doesn't eliminate projectiles on
    his body or from the hit"). v24's cave reads the byte (five `lwz` -> `lbz`, same addresses); see "GigaMac v24".
- **Movement:** energy 3 at 0.5 x his facing, braking 0.05 a frame: 2.75 units over the punch (2.25 if the game
  brakes before the first move); the motion's own movement (energy 0) off; the startup's is vanilla's (the carried
  speed with its -0.01 brake).
- **The air** (the user's addition): the startup and the punch to its release at 0.75 of his gravity (0.09 a frame);
  at the release (frame 24) his vertical speed 0 and his gravity off for 8 frames (24 - 31: the air stall, whether he
  was rising or falling); then a gentle fall to the end (the side special throw's: 0.025 a frame, at most 0.6). From a
  standstill he drops 25.5 in the startup and 8.7 after it (34.2 over the move; 106 with his own gravity throughout).
  His own gravity again in the Fall after it, and whatever ends the move (a hit, a KO). Landing during the move: the
  punch carries on on the ground (vanilla's landing branch: no landing status, no landing lag), Wait on frame 57. Off
  an edge mid-move: the stage of the air's gravity he's at. Out of the air run (v5: running off a ledge) the move keeps the air
  run's own curve (`gm_ar_apply` sets it every frame; `gm_ns_grav` stands aside while `gm_ar_air()`), with no lighter
  gravity or stall, as every move out of the air run does.
- **Armor:** vanilla's (DamageModule 0xB, 3, param 0x500000D) from the startup's main to the punch (frame 21).
- **Sound:** the punch's sound script plays the strong punch (work float 0x1000006 = 1).
- **The flash and its sound** (the user's additions): a connection of the line, a hit or a shield, is read from
  AttackModule 0x2727 mask 6 (the attack module's "since the start" kinds: 2 a hurtbox, 4 a shield; 0x2724 clears it,
  once at the line's start so the pull's hits don't count, and after each read). The loop after the collision (frame 25
  for a hit on 24) redraws the line's 16 particles and the arm's outline white (280, 280, 340) and blue in turn every 2
  frames for 12 frames, white first and blue last. Then it redraws them blue every 4 frames while the line is out, so
  the line stays through his hitstop. The old effects are ended at once (EffectModule 0x2723 id, 1, 1). The new ones are
  plain bone requests with colour (EffectModule 0x272C, bone matrix), because a following effect stops in hitlag. Each
  connection plays snd_se_LittlemacG_KOgeuge_Burst (0x82B002C, his own se bank: the KO meter's full burst) once, on a
  hit or a shield. A second fighter hit later flashes and sounds again. A clank, the pull's hit, or anything after the
  line is gone does neither.
- **The effects** (`tools/gigamac_neutral_special.py`; LAST_EFFECT_SET_COLOR is 0-255 and multiplies the emitters'
  own colours, over 255 brightens):
  - The startup: PtcLittlemacStraightHold (0x3290002) on the fist (RHandN) in (60, 140, 330).
  - The punch, from ACMD frame 4 (move frame 24, the line's first):
    - PtcLittlemacStraight (0x3290000) at the fist in (50, 130, 360);
    - the windy shockwave: common PtcCommonHitNormalShockWave (0x1000001) turned along the punch (XRot 90) and
      PtcCommonMagicpotWind (0x10000B0) ahead of the fist, both (90, 170, 330);
    - the line: PtcLittlemacStraightLine (0x3290001) x16 from Z 40 to Z 1090 at size 2 in (40, 120, 380), ended on ACMD
      frame 8 (its particles fade over 5 frames).
  - The arm's outline (frames 24 - 27, then the same fade): the line's particle along RShoulderJ (0x15, X 3.5, YRot 90,
    size 0.25) and RArmJ (0x16, X 2.8, size 0.22), and PtcLittlemacStraightHold on the fist (RHandN 0x17, X 2, size 0.8),
    all (40, 120, 380). Smash 4's colour overlay (FLASH / ColorOverlay) tints the whole model, so the arm alone is drawn
    by effects on its bones. PtcCommonFinalAura was considered: it emits 0.2 - 0.25 particles a frame, too few for 4
    frames.
  - Game 0x239 / 0x24D are empty: the MSC makes every box, and the vanilla Set_Frame_Duration would put the recovery's
    rate back to 1.

### Crash Run (`gm_cr_*`, every frame from `func_82`; `gm_cr_shift` on a status change, `gm_ar_stop`)

- **When:** while his speed (`gm_dash_v`, the dash build-up's) is past walk_speed_max (fighter_param 0x3000003: 0.6633) in
  Dash, Run, or the air run's Fall. That is frame 50 of a standing dash, after Run has started (frame 14).
- **Effect and hitbox:** the effect and its hitbox are put out together and ended together (the effect killed as the
  game's own run code does, EffectModule 0x9; the hitbox removed). Both are put out again on a status change that keeps
  them (Dash -> Run, Run -> the air run's Fall), in case a status change clears hitboxes.
- **Off:** at once on RunBrake, TurnRun, Turn, Walk, a re-dash, a dash attack, a jump squat / jump, shield, a hit, Dead
  (a KO) and Rebirth, and at walk speed. In the air run it goes off the frame the run ends (the stick let go, its 8-frame
  grace out). A Fall that isn't the air run never shows it.
- **Sources:**
  - The effect: common 0x10000EA, PtcCommonSpeedBooster. Smash Tour's Crash Run item is `fs_speedbooster`; the game's
    run-dust code (`func_746`) places it on fighter_param 0x130000CB (3, HipN) with offsets 0x30000CD - CF (0), size 1.
    The item's own model effect (0x800003A) is not a fighter effect.
  - The hitbox: the item's ACMD (`animcmd/item/fs_speedbooster`, game "attack"): 1 %, 20 degrees, KBG 100, set
    knockback 22, BKB 5, size 9 (9.8 in game: the flare's bright core, a 30 x 30 billboard at a soft edge) on the
    effect's joint, hitlag x1, SDI x1, rebound, shield damage 1, SFX 1 / 0xB, indirect, every target, once a target,
    facing 3, no hitlag on him.
  - Approximated: the item's param file has 14 / 19 / 24 / 29 that may be per-level damage put over the script's 1. The
    box's size is matched to the flare by eye from its emitter data. No sound: the game plays none on this path.

### Tests

- `gigamac_nspecial_msc_test.py` (new, 134 checks, 0 failures; the shared simulator with a slot mock for the shield
  tracker, energy 3's brake and the hitstop freeze): N1 the timeline (no charge, no button read, the KO meter's
  uppercut), N2 the boxes' windows, none left after the move or a hit / KO in it, N3 the values (the hitbox fields,
  shield 0.405, hitstop 23, shield stun 30, the knockback table, the reach 1107 against a 1057 blast zone, the pull's
  reach for weights 60 - 135), N4 movement 2.75, the recovery's rate, the sound variable, the armor, N5 the air and
  landing, N6 the shield tracker (a shield at 1030 found, Mario's slide v0 0.7127 at brake 0.045), N7 the ACMD (the two
  files re-encode, every other script unchanged, round-trip, game 0x239 / 0x24D empty, the line on ACMD frames 4 - 8 and
  its colour, the arm outline), N8 the body boxes' coverage of every joint (main.pac + model.vbn), N9 the air's vertical
  speed curve frame by frame, N10 the flash and its sound (a hit, a shield, a second target, a clank / the pull / after
  the line: none), C1 - C4 Crash Run (start on dash frame 50, the off cases, the air run, the box on the effect).
- `gigamac_nspec_cave_test.py cross_f.rpx` (99 checks): the hooks' words, the far calls, the cave's paths for the line,
  the body boxes and other boxes, the priority compare, the guard mark call. `gigamac_guard_cave_test` 44, ground cap
  13, native 20, hitbox_kb 82; kirby_cem_copy (step 5 against step 4) and sound_alias (step 3 against step 2): as
  before. The chain rebuilt byte-identically (step 5 `be919098`, 6 `1adb66a1`, 8 `1ed84190` = v15's, the new
  `cross_f.rpx` `12128c25`).
- The specials (86), walk (24), bomb (215), solid (38), airrun (118), dash (50) and tread (20) tests: 0 failures (the
  airrun test's section F, the neutral special out of the air run, is why the air run's curve is kept).
  `msc_stack_check`: 0 of 2539 scripts, globals 118 / 128. The mscsb rebuilt from `gigamac.c` and the ACMD from the
  script are byte-identical to the package's.
- `port_check.py` over v3 - v17 (CSS icons v2 after v7), then with v18: 0 errors, 16 warnings, 9 notes both times; the
  only change is E3's count of common effects (29 / 113 scripts with 0x1000001 and 0x10000B0).

### Not confirmed in game (v18)

- The clank cave's in-game effect: that a projectile beaten on his body or by the line is removed. The game removes most
  weapons that lose a clank; a weapon with its own clank handling may differ. Items (category 4) are not covered. The
  guard mark as the "miss" mark.
- The frame-exact timings: the mock's order (a status's main at the end of the frame that asks for it; the loop before
  the kinetics); a hit's hitstop holds the motion, so the line's frames stretch in game time.
- That the MSC loop runs during his hitstop (the flash's 12 frames are counted in loops; if it doesn't, the flash plays
  after the hitstop), and how the plain bone requests look in hitlag. That 0x272C's colour words are floats like ACMD's.
- The effects' look in game: the shockwave's and the wind's orientation, the arm outline's sizes / placement (YRot 90
  onto each bone's +X), the white's tint over the line particle's pale yellow second colour.
- The air's 5.5 line height (the fist with the air motion's TransN: inside the line's radius either way).
- Shield stun advantage roughly -3 to -5 on the line's last frames; in 1v1 the game's 1.2x damage makes 20.4 % and
  48.5 % of a shield.
- Crash Run: the per-level damage of the item's param; the box's size against the effect; whether a status change
  clears hitboxes (it is put out again either way).

### Package

`GigaMac_v18.zip` (sha1 `e7bf950ea7923ebf5ac11a5c00bdb19b1213c64a`), installed over v17:
`fighter/gigamac/script/msc/gigamac.mscsb` (`e4f17ae44539efb8977684d399f0981f45b80b82`),
`fighter/gigamac/script/animcmd/body/game.bin` (`83da0234f7fff150d9a3383668156a0cbaa53734`) and `effect.bin`
(`2338af5249775d311767fd13ec54a56d8ecddcc3`), and `code/cross_f.rpx` (`12128c25ce2eb364a46ec75177055a35593197ab`: v15's
with step 9). Keep v17's `fighter_param.bin`, v14's sound / expression ACMD, main.pac and vl, CSS icons v2, v1's
littlemacg.

### Preview (offline)

`tools/gigamac_nspecial_preview.py OUT --msc --effect-bin --pac --model --lm-fx --common-fx [--fd --bf --pct]`: a GIF
(50 fps) / MP4 (60 fps) of the move: the ground and air versions whiffed side by side over FD to scale (blast zones from
the End_f / BattleField_f LVDs), then a hit on a weight-100 dummy (default 120 %). Exact: the frames, the pose (main.pac
at the simulated motion frames and rates), his position and the air curve, every hitbox (the v18 mscsb in
`gigamac_nspecial_msc_test.py`'s simulator), the effect scripts' timing and colours and the MSC's flash redraws.
Approximated (labelled on the image): the particles (Little Mac's / the common bank's own emitters through
`fx_render.py` stage 1: no shaders or bloom, the dust drawn at 40 %; the alpha source by the texture), the dummy's flight (no DI, gravity 0.087). Drawn
as the script places it, the Magic Pot wind (0x10000B0, no rotation) stands upright ahead of the fist (v19: its rings
seen edge-on, blowing forward; README "GigaMac v19").

## GigaMac v19: the punch's line grows with its hitbox; its screen shake; the nair's cancel and its repeats; one jab

The user's words (approved from the offline preview): rotate the Magic Pot gust so it blows along the punch, and
"match the line effect's growth to the hitbox". Then: "Also please make Giga Mac's nair have the same angles on the
same hitboxes as modded little mac's and make his neutral air ENABLE_CANCEL() after its active frames and speed up every
time its used in a row without doing any other action without landing"; "Enable cancel should happen on the frame after
the hitbox starts"; "the speed up limit should be much higher, up to 1 frame"; "make the speed up reset when he lands or
gets hit or does any action that isn't falling or another neutral air"; "the neutral airs don't need to be cancelled
into each other to speed up, just the last used attack with the previous conditions"; "Also please add screen shake for
a few frames on neutral special's punch"; "also make the shake stronger on hit"; "Also please make Giga Mac only have one
jab, and make his Jab 3 into his jab".

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT        (game.bin / effect.bin; motion.mtable: v3's)
    python3 tools/gigamac_nspecial_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --acmd V14_ANIMCMD_BODY OUT --pac main.pac --vbn model.vbn
    python3 tools/gigamac_nair_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --acmd V14_ANIMCMD_BODY OUT \
        --pac main.pac --lm LITTLEMAC_MOD/script/animcmd/body/game.bin
    python3 tools/gigamac_jab_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --acmd V14_ANIMCMD_BODY OUT \
        --pac main.pac --vl fighter_param_vl_gigamac.bin [--old V18.mscsb V18.c]

### The line grows with the hitbox (`tools/gigamac_neutral_special.py`, `gigamac.c` `gm_ns_fx` / `gm_ns_flash`)

- **The effect script** (0x239 / 0x24D): the line's 8 nearest particles (Z 40 - 530, to 570 with half a particle) on
  ACMD frame 4 (move frame 24: the hitbox's half length, Z 8 - 509, + its radius 6), the far 8 (Z 600 - 1090) on ACMD
  frame 5 (move frame 25: all of it). The effect's half is half of its own 1130 (the full line is drawn past the
  hitbox's 1016, as in v18). Colours, the arm's outline (frame 24), the Terminate on ACMD 8 and the 5-frame fade: as v18.
- **The flash's redraws** (the MSC) draw the part that is out: the 8 nearest particles while the line hitbox is half
  out (`gm_ns_ph` 2), all 16 after (and after it goes, as v18). In the simulator (and the order v18 established) the
  flash starts on frame 25 at the earliest, when the line is already whole, so v18's flash is unchanged. If the game
  holds the motion at the half-length frame through the hitstop (the hit on 24 frozen before the motion moves), the
  redraws in the hitstop draw the near half, and the frame the line grows (2 -> 3) redraws all 16 at once in the colour
  of the moment (replacing the script's far half, so it isn't blue in a white frame).

### The gust: not rotated (it already blows along the punch)

The approved fix assumed the Magic Pot wind (common 0x10000B0) blows along its own Y. Its own data says it blows along
its Z, which on bone 0 is the way he faces:
- its three emitters (`wind1_out`, `wind1_in`, `wind2_out`) emit along (0, 0, -1) at 2.6 - 3.0, under the emitter's
  rotation Y 180: along +Z in the effect's frame. Their particles are type 4 (directional polygon: the mesh's Y laid
  along the particle's motion, from the vertex program, `fx_render.basis`) and the mesh (primitive 30) is a ring of
  radius 8.5 round its Y (Y +-2.3): a ring facing +Z, travelling +Z, tilted 15 - 20 degrees (its rotate_init X) and
  spun about its own axis (rotate_init / random Y);
- the game's own use: `animcmd/item/magicpotwind` puts it on the wind's bone 0 with no rotation, and the wind's
  windbox is angle 0 (forward, facing restriction 1): the gust blows along the article's facing;
- fx_render (stage 1) run with the call as the script makes it: the rings face forward and move forward;
  XRot 90 lays them flat and sends them straight down; YRot -90 turns them to the camera.
So no rotation is right. In the side view (the preview, and nearly the game's camera) rings facing along the punch are
seen edge-on: the upright sliver ahead of the fist is the gust blowing forward. Unchanged.

**Found on the way (not changed: the user's "nothing else changes"):** the shockwave (common 0x1000001) blows along its
Z too: its model (`EffCommonHitNormalShockWave`) is a cone along +Z (Z 3.8 - 97, its `wind1` node moving +Z, no
rotation in its omo) and its emitters fire along +Z. v18's XRot 90 turns it to straight down (fx_render: its sparks go
-Y). XRot 0 would put it along the punch; left for the user to decide.

### The neutral special's screen shake (`gigamac.c`: `gm_ns_quake` / `gm_ns_quake_hit` / `gm_ns_rumble`)

- **Every use** (hit or whiff, ground or air): `CameraModule(3, 4)` (quake_camera "m", docs/native-notes.md "Camera
  quakes") in 0x15B's loop on move frame 24, with the line.
- **On a hit** (a fighter's hurtbox: AttackModule 0x2727 mask 2, read with the flash in the loop after the collision:
  frame 25 for a hit on 24; a shield doesn't count, the user said "on hit"): `CameraModule(3, 6)` (quake_camera "xl",
  the strongest under the side special's POW Block 7) and the strong rumble `ControlModule(0x2714, 0x12, 0)` (the side
  special spike's), once each connection. Only the strongest running quake shows, so the "xl" takes over from the "m".
- Both are one-shot kinds (camera animations that end by themselves); no kind 1, nothing to stop. The side special's
  quake (`gm_ss_*`, kind 7) is untouched and above both. The game ignores a kind asked again within 7 (kind 4) / 11
  (kind 6) frames of its start: a second fighter hit 2 frames later gets the rumble but no new quake.
- Their length: the quake_camera animations' (not in the repository's files: not measured).

### The nair (`tools/gigamac_neutral_special.py` `nair()`, `gigamac.c` `gm_nr_*`)

- **Angles:** the user's modded Little Mac attackairn has 3 hitboxes, Giga Mac's (v14) 4. By id they are already the
  same: id 0 366 -> 366, id 1 80 -> 80, id 2 80 -> 80; Giga Mac's id 3 (80) has no Little Mac id (it is on Little Mac's
  id 2's bone, 3 (HipN), with the same 80). Nothing changed.
- **ENABLE_CANCEL** (0x606717F5) on ACMD frame 3: the hitboxes come out on ACMD frame 2 and are removed on 3, so the
  frame after their first is also their removal (the same as the user's modded Little Mac's nair: Remove_All_Hitboxes,
  ENABLE_CANCEL). Nothing is out when he cancels. At rate 1 (the script's Set_Frame_Duration(1.25) to frame 3) the
  hitboxes are out on the nair's frame 2, the window opens on its frame 3 and an action is taken from frame 4
  (AttackAir's loop, func_318: CancelModule(0x2713) then func_39 / func_41: aerials, jump, specials, air dodge). The vl's
  cancel frame (16) is unchanged (the script's window comes first). The rest of the script is v14's byte for byte.
- **Repeats:** a nair while the last action was a nair (the AttackAir that played it, or the Fall straight out of it,
  however long: cancelled into the next or not) plays at **1.25 ^ n**, n the nairs before it in the row, at most **2.5**
  (from the 5th repeat: 1, 1.25, 1.5625, 1.953, 2.441, 2.5 ...). The rate is the motion's own (`func_22` in AttackAir's
  main `func_310`; `gm_nr_loop` in its loop); the script's FT_MOTION_RATE multiplies it as before.
  - **The hitboxes always come out:** they live one script frame, so a game frame that moved the motion past both
    would make and remove them together. Until the removal frame (motion frame 3) the rate is held to 1.25 (one motion
    frame a game frame under the 0.8): the startup is then 1 frame (the hitboxes out on the nair's first frame, the
    window from its 2nd, an action from its 3rd) for every repeat; the rest of the motion plays at the row's rate.
    2.5 is the rate that would put the 2.5 game frames of startup (2 script frames / 0.8) in 1; at 2.5 without the hold
    the hitboxes would be skipped (shown in the test).
  - **The row ends on anything else** (an allow-list in the status shift, `gm_nr_shift`): only AttackAir playing the nair
    and Fall (0xE) out of it / out of that Fall keep it; landing (LandingAttackAir, Landing), a hit / grab / capture,
    a jump or double jump, another aerial (AttackAir with another motion: decided in its main), a special, an air
    dodge, a ledge grab, a footstool, a KO / Rebirth, FallSpecial / FallAerial and every other status end it.

### Preview

`tools/gigamac_nspecial_preview.py OUT ... [--tag v19]` (as v18; the v19 mscsb and effect.bin): stills of frame 24 (the
line's near half), 25 (all of it), 27 (the gust ahead of the fist) and the hit, and the screen shake / rumble written on
the frames from their start (the kind asked: the look of the shake isn't drawn).

### One jab: his Jab 3 (`gigamac.c`: `gm_jab_one` / `gm_jab_hit` / `gm_jab_motion` / `gm_jab_kind`)

**Before:** the jab status (0x25) is Little Mac's own (his table `func_2243`, run after the common one in `func_2242`,
registers main `func_2246` / loop `func_2247` over the common `func_263` / `func_270`). `func_269` picks the motion by
the combo count (ComboModule, which carries over between jabs; `func_262` resets it at `attack_1_count` = 3): 1 jab 1
(`FighterUtil(0x1e)` = attack11, attack kind 1 as a new attack), 2 attack12, 3 attack13. The loop steps the combo
(`func_269` again on flag 0x21000012, set by attack11 / 12's 0x2100000D when A is pressed) and starts the rapid jab
(0x26, `attack_100_enable` = 1; attack12's flag 0x21000011); jab type 1 with A held restarts jab 1 (0x2100001A).

**Now:** every jab is the combo's first hit with Jab 3's motion: `func_269` reads the count through `gm_jab_hit` (always 1),
plays `gm_jab_motion` (attack13, 0x52) and sets `gm_jab_kind` (3, Jab 3's attack kind) as a new attack (jab 1's
`BattleObject(0xd, 2, kind, 1)`, and jab 1's voice call). The combo step (`func_268`, `func_2247`) and the rapid jab
(`func_270`, `func_2247`) are off while `gm_jab_one()` is 1 (0 gives the combo back). The motion is played, not copied:
attack13's game / effect / sound / expression scripts (all v14's, unchanged), its hitboxes (ids 0 - 3: 16 %, angle 60,
KBG 100, BKB 45 / 48), its length (35 frames) and its vl cancel frame (32) come with it. No new script or motion slot
(ModAnimNames unchanged). Attack13's script sets none of the combo / rapid / repeat flags, so the guards are a second
lock.

- One press: jab on that frame, attack13 from frame 0, its hitboxes out on the jab's frames 3 - 4 (Set_Frame_Duration
  1.25 to ACMD 5), Wait after 36 frames. A held changes nothing.
- A again before its cancel window: nothing (no jab 2). From the window (the motion's frame 32: the jab's 34th frame,
  `func_2247`'s `CancelModule(0x2713)` -> `func_39` -> `func_47` -> 0x25): a new jab, Jab 3 again, whatever the combo
  count. Mashing gives a Jab 3 every 34 frames, never attack11 / 12 or the rapid jab.
- Every route into the jab is status 0x25 (`func_47`'s A from the ground statuses: Wait, Walk, squat, landing, the shield's
  end, ...), so all of them play Jab 3. The ledge / air run's A (v13) gives tilts, dash attack and aerials, not the jab:
  unchanged. Dash / Run's A is the dash attack: unchanged.
- **CPU AI** (`tools/Sm4shAIEditor`; the package ships no AI, so the game uses vanilla Giga Mac's `script/ai`): its
  attack_data (ATKD) lists the jab's subactions 0x50 (frames 0 - 1), 0x51 (0 - 1), 0x52 (3 - 4) and the rapid jab 0x54
  (1 - 23). A CPU that picks its jab gets Jab 3 (hitting about 3 frames later than its table says, in about the same
  range: x 1.5 - 16 / 2 - 15); one that picks the rapid jab and mashes gets repeated Jab 3s. Nothing breaks; the AI
  files are not changed.

### Tests

- `gigamac_nspecial_msc_test.py` (146 checks, 0 failures): N7 the line's two halves (frames 4 / 5) and the nair's
  script round-trip; N10 two new cases (the motion held at the half-length frame: a 23-frame hitstop, the growth in the
  blue redraws; a 4-frame one, the growth mid-flash between two redraws); N11 the shakes (whiff ground / air, hit,
  shield, hit + shield, clank, the pull, a second hit, after the line).
- `gigamac_nair_msc_test.py` (new, 35 checks, 0 failures): R1 the rates over 8 nairs in a row (cancelled), the
  startup / window frames per repeat, the full rate after the hold, nair -> its whole animation -> Fall 25 frames -> nair
  (counts), a fair (1.0, ends the row); R2 the hitboxes out on a frame of their own at every rate (and skipped at 2.5
  without the hold); R3 the resets (hits, grabs, double jump, air dodge (shifted and pressed in the Fall after a nair),
  ledge, specials, KO / Rebirth, footstool, FallSpecial / FallAerial, a jump pressed in the window, a fair out of the
  window, landing in the nair and in the Fall after it; Fall to Fall keeps it); R4 the script (v14's + ENABLE_CANCEL on
  ACMD 3, round-trip) and the angles against the user's Little Mac.
- `gigamac_jab_msc_test.py` (new, 16 checks, 0 failures): J1 one press (attack13 from frame 0, kind 3, its
  hitboxes once, Wait at its end; A held); J2 A mashed every frame / every other frame (only attack13s, a new one every
  34 frames, never jab 2 / 3 / the rapid jab; through Little Mac's main and the common one; v18 with the same inputs:
  attack11 -> 12 -> 13, and jab 1 again and again with A held); J3 a press before the window (nothing), one in it (a new
  Jab 3), the combo count left at 2 (still Jab 3); J4 A from Walk; J5 the jab scripts are v14's, round-trip.
- The other Giga Mac tests on the v19 mscsb: specials 86, walk 24, bomb 215, solid 38, air run 118, dash 50, tread 20
  checks, 0 failures; `msc_stack_check.py`: 0 of 2556 scripts with stack problems (globals 120 / 128).
- `port_check.py` over v3 - v18 (CSS icons v2 after v7), then with v19: 0 errors, 16 warnings, 9 notes both times.

### Not confirmed in game (v19)

- The frame mapping of the ACMD against the MSC is the project's model (ACMD frame N when the motion frame reaches
  N - 1, README v18): if the game runs a script frame one game frame later, the nair's startup at the cap is 2 frames
  (the hitboxes still never skipped: the hold keeps one motion frame a game frame through both readings).
- That the status change on a cancel closes the CancelModule window (else a new nair could be cancelled at once) and
  clears hitboxes (nothing is out at the window here).
- The shakes' look and length (the game's quake_camera animations), and the rumble's strength.
- That the game holds the punch's motion before or after its advance in the hitstop (both handled).
- What `BattleObject(0xd, 2, kind, 1)`'s last argument does (read as "a new attack", as jab 1 uses it): the single jab
  is logged as attack kind 3 (Jab 3's) with it, each press its own attack.

### Package

`GigaMac_v19.zip` (sha1 192a159c5e5c7fcd8ec0069d4388349de5919973): `GigaMac_v19/README.txt` and, under
`INSTALL_TO_data/fighter/gigamac/script/`, only the changed files:

| file | sha1 |
|---|---|
| `msc/gigamac.mscsb` (341344 bytes) | c3d67bea8d4c6a97020e27054453ea80e7f06706 |
| `animcmd/body/game.bin` | a39f87d1138cee8878153910550e477ad8c2f905 |
| `animcmd/body/effect.bin` | 978428407947b7b3187384fb079bc6c2a8e2da55 |

Kept from earlier versions: v18's `code/cross_f.rpx` (the executable is unchanged), v17's `fighter_param.bin`, v14's
sound / expression scripts, `main.pac` and `fighter_param_vl_gigamac.bin`, the select-screen icons.

## GigaMac v20: the punch's shockwave as a white impact cone round the fist and arm

The user's words: "Please point the shockwave towards Giga Mac to form an impact cone around the arm and fist, and make
it white". Only the neutral special's effect scripts change (`effect.bin` 0x239 / 0x24D: the one shockwave call and its
colour); the mscsb, `game.bin` and every other file are v19's.

    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT        (effect.bin; game.bin comes out as v19's)
    python3 tools/gigamac_nspecial_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --acmd V14_ANIMCMD_BODY OUT --pac main.pac --vbn model.vbn         (N7: the shockwave's call)
    python3 tools/gigamac_nspecial_preview.py OUT_DIR ... --tag v20        (+ _f24_cone: the release close up)

### Which way the shockwave points (its own data)

Common effect 0x1000001 (PtcCommonHitNormalShockWave) is three spark emitters (common.ptcl set 128) plus a model
(its .efc entry 1 -> `model/EffCommonHitNormalShockWave`, animated by its `model.omo` / `model.mta`, 18 frames):
- `impact1` (a flat card in the model's YZ plane): 11 units across near the origin, widening along +Z to 44 by Z 52
  (Z 7.8 - 58.2): a cone's outline, apex at the origin, opening along +Z;
- `impact2` (a 3-D spiky shape, X / Y +-17): from Z 3.8, widest at Z 30 - 50, to 66.7: the cone's core;
- `wind1` (a flat card): a crescent from Z 16.7 (its edges, Y +-24) to 97 (its middle) that the omo moves +15.5 along Z
  and grows from 0.41 / 0.19: the wave front travelling along +Z;
- the sparks fire along +Z (emitter direction (0, 0, 1), spread round it).
So the cone's apex is the effect's origin and it opens, and its wave travels, along the effect's +Z. v18's XRot 90
pointed that straight down. **v20: YRot 180** (+Z back along -punch, toward him; XRot / ZRot 0, so its flat cards stay
in his side plane, facing the game's camera), **its origin (the apex) just ahead of the fist**: bone 0 Z 25 on the
ground / 27.5 in the air (the fist's centre, RHaveN, is at Z 22.5 / 25.2 on the release frame: the air punch reaches
further), **Y 9.2** (the fist's height: RHaveN Y 9.8 on the release frame, 7.8 the next; the line stays at its own
heights), **size 0.25** (x his 1.09: the cone's outline reaches 14 units back, past the elbow, about +-12 across there;
its core to the shoulder; the wave crescent travels on back over him as it fades).

### White

The shockwave's model is tinted by its own materials (`model.mta` NU_effColorGain per frame): `impact2` yellow (1.58,
1.4, 0.59) turning orange, `impact1` violet (1.09, 0.82, 1.6), `wind1` white 1.2 going lavender. v20 sets
**LAST_EFFECT_SET_COLOR(765, 765, 765)** (3 x, the same on every channel): every channel goes past 1 and clamps, so the
cone draws white (at 255 / 300 it stays yellow / violet: the preview's comparison). The sparks (white with a pale cyan
edge of their own) keep their cyan edge: a multiply can't add red to it.

The hit flash's redraws (the MSC, `gm_ns_fx`) draw the line and the arm's outline only, never the shockwave: it stays
white through the flash (no MSC change).

### Preview

`tools/gigamac_nspecial_preview.py` now draws an effect's .efc model too (the shockwave's: its meshes posed by its omo
at the effect's age, texture x the material's NU_effColorGain from the mta x the set colour, alpha-blended or added as
the material says; before v20 only the particles were drawn, so the v18 / v19 previews didn't show the model at all),
and writes `_f24_cone`: the release (frames 24 / 26 / 29), ground and air, from the side with every effect (the arm's
bones marked) and at 3/4 (50 degrees, the effects' models only). From the side the cone wraps the fist and the
forearm; at 3/4 its flat cards (`impact1`, `wind1`) foreshorten (the effect is drawn for the side view the game's
camera has; `impact2` keeps some depth). The ground's dash smoke (0x1000009) has a model too (`EffCommonDashSmoke`), so
its white streaks behind him show in the v20 preview where the v18 / v19 ones drew only its particles (unchanged in
the game).

### Tests

- `gigamac_nspecial_msc_test.py` (148 checks, 0 failures): N7 adds the shockwave's call for 0x239 / 0x24D (once on ACMD
  frame 4, bone 0, XRot 0 / YRot 180 / ZRot 0, Z 2.5 / 2.3 ahead of the fist's centre, Y 9.2, size 0.25, colour 765 x 3);
  every other effect command and script as v19's.
- The other Giga Mac tests on the (unchanged) v19 mscsb with the v20 effect.bin: specials 86, walk 24, bomb 215, solid 38,
  air run 118, dash 50, tread 20, nair 35, jab 16 checks, 0 failures; `msc_stack_check.py`: 0 of 2556 scripts with
  stack problems (globals 120 / 128).
- `port_check.py` over v3 - v19 (CSS icons v2 after v7), then with v20: 0 errors, 16 warnings, 9 notes both times.

### Not confirmed in game (v20)

- That LAST_EFFECT_SET_COLOR reaches an effect's model (the preview assumes it multiplies, as on the particles); if it
  doesn't, the cone keeps its own pale yellow / violet tint (the sparks still go white-cored).
- That the colour clamps per channel as drawn (the game's shader may tone-map values past 1 differently).
- How the flat cards look from the game's camera when it is not square to his side (they are in his side plane).

### Package

`GigaMac_v20.zip` (sha1 6d277a1d8fe25babda039e0d3742a7ca34b780c7): `GigaMac_v20/README.txt` and the one changed file,
`INSTALL_TO_data/fighter/gigamac/script/animcmd/body/effect.bin` (sha1 cfd2cca53bd86a7d7941631fa0f8cb915557345a). Kept: v19's mscsb and game.bin and
everything v19 kept.

## GigaMac v21: a blue centre line in the punch; Crash Run launches into tumble, no growth; 60-frame recovery; a slow jumpsquat

The user's words: "Can you add a straight blue line in the middle of the neutral special effect?", "also please make
Crash run's hitbox send opponents into tumble at an angle a moving Giga Mac can combo off of", "and make it not have
growth", then "Also please double Giga Mac's recovery on neutral special and make his jumpsquat animation slower to
match his startup". Changed: `gigamac.mscsb`, `effect.bin` (the punch's beam; `game.bin` comes out as v19's) and
`motion/body/main.pac` (the JumpSquat motion only); everything else is v20's.

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT                (effect.bin; game.bin as v19's)
    python3 tools/gigamac_jumpsquat.py V14_MAIN.pac main.pac                      (v14's motion/body/main.pac in)
    python3 tools/gigamac_nspecial_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --acmd V14_ANIMCMD_BODY OUT --pac main.pac --vbn model.vbn
    python3 tools/gigamac_airrun_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --pac main.pac                                                            (R: the jumpsquat's motion frames)
    python3 tools/gigamac_nspecial_preview.py OUT_DIR ... --tag v21

### The blue line in the middle of the punch (`tools/gigamac_neutral_special.py`, `gigamac.c` `gm_ns_fx`)

- **The effect:** common 0x1000070, PtcCommonDragoonAttack (the Dragoon's beam): one stripe emitter (ptype 3, 40 x 400
  along its Z, a new stripe every 4 frames, each living 15; its second emitter, a flash, starts on its frame 57 and is
  never reached). Others drawn and rejected: Little Mac's AttackLine (the line's own particle: too thick and busy to read
  as a line), the ray-gun / light beams (each brings its own flash), GenesisBeam (a wide slab).
- **Where:** 8 copies on bone 0 at size 0.6 (each 240 long, 24 across), centres Z 144 - 1054 every 130 (each reaching
  into the next: one unbroken line from the fist, Z 24, to 1174, past the hitbox's far end 1010), at the line hitbox's
  own height (9.2 on the ground, 5.5 in the air), unturned: straight down the line's axis, in its middle.
- **It grows and ends with the line:** the near 4 on ACMD frame 4 (move frame 24, the hitbox's half length, Z 24 - 654
  against its 509 + radius), the far 4 on ACMD frame 5 (move frame 25: the full length), ended on ACMD frame 8 (move
  frame 28, the line hitbox's last frame + 1) with `Terminate_Graphic_Effect(0x1000070, 0, 0)`: its stripes fade out
  over their 15-frame life, as the line's particles do.
- **Colour: (70, 150, 480)**, a brighter, more saturated blue than the line's (40, 120, 380): the same hue family, so it
  reads as the line's hot core rather than a second effect, and bright enough (blue past 255: the texture's blue
  channel at x1.9) to stand out as a crisp centre against the line's softer blue.
- **The hit flash:** each of the MSC's redraws (every 2 frames for 12, then every 4 while the line is out) kills the
  beams at once and draws its 8 copies again with the line: (280, 280, 340) on the white redraws (the line's white), its
  own blue on the blue ones, the near 4 only while the line is held at half length; once the redraws are over (the line
  gone and the flash done) the MSC fades them (`gm_ns_beam_end`, EffectModule 0x2723, 0, 0: as a redraw is an MSC
  effect, it would otherwise emit for the effect's 111 frames). The punch's end (any way out) fades them too.

### Crash Run: tumble at 50 degrees, no growth, once a target (`gigamac.c` `gm_cr_*`)

The hitbox (on HipN, size 9 x 1.09, while the speed booster flare shows): **2 %, 50 degrees, BKB 95, KBG 0, no set
knockback** (WBKB 0), hitlag x1 (on: v18's had none), SDI x1, facing restrict 3 (launched the way he runs), rehit 0
(once a target within a status), rebound, shield damage 1, indirect. **Once a target a run:** once it connects (hit or
shield: AttackModule 0x2727 mask 6), a status change within the same run (Dash -> Run, Run -> the air run's Fall, ...)
puts the flare out again but not the hitbox (`gm_cr_hit`, cleared when the run ends); the next run hits again.
v18: 1 %, 20 degrees, KBG 100, set knockback (WBKB) 22, BKB 5, no hitlag.

**Knockback, no growth.** The game's formula (Sm4shCommand `KnockbackCalc.cs`):
KB = ((((p + d) / 10 + (p + d) x d / 20) x 1.4 x 200 / (w + 100)) + 18) x KBG / 100 + BKB, then x rage (x1 to x1.15 by
the attacker's percent, 35 % - 150 %) and x0.85 crouching; with set knockback the (p + d) terms become (1 + WBKB / 2)
and the percent goes. With **KBG 0** the whole first term (percent, damage and weight) is multiplied by 0: **KB = BKB =
95 whatever the target's percent and weight** (plain BKB is not weight-dependent; only the KBG-scaled part is). A WBKB
move with KBG > 0 would not grow with percent either, but would still vary by weight (v18's did: below). What weight
changes is the flight (gravity, fall speed and the tumble's gravity boost), not the knockback:

| target (weight) | v18 (WBKB 22, KBG 100, BKB 5) | v21 at 0 % | v21 at 150 % |
|---|---|---|---|
| Pikachu (79) | 41.8: no tumble | 95.0 | 95.0 |
| Mario (98) | 40.0: no tumble | 95.0 | 95.0 |
| Bowser (130) | 37.6: no tumble | 95.0 | 95.0 |

95 is tumble (80 or more) even crouch-cancelled (x0.85: 80.75); hitstun floor(95 x 0.4) = **38**; launch speed 95 x
0.03 = 2.85 at 50 degrees (1.83 across, 2.18 up, plus the tumble boost 5 x (gravity - 0.075) up); rage raises it to at
most 109 when Giga Mac is at 150 %. Hitlag: floor((2 x 0.3846 + 5) x 1) - 1 = **4 frames**, both frozen.

**Where they go** (`DummySim.cs` / `KnockbackCalc.cs` rules: the launch decaying 0.051 a frame along itself, gravity its
own energy from 0, capped at the target's fall speed; Fighters.txt's weight / gravity / fall speed / size). Frame 0 is
the launch (after the hitlag); "ahead" is the target's position ahead of Giga Mac's origin while he keeps running at
1.0 a frame (+0.01 a frame, his build-up; 1.0 is about 1.4 s into a run; at speed v subtract (v - 1.0) x frame),
"up" its feet's height. No DI. They can act from frame 38 (hitstun), still in the air (land: Pikachu / Mario 52,
Bowser 58):

| frame | Pikachu: ahead / up | Mario: ahead / up | Bowser: ahead / up |
|---|---|---|---|
| 0 | 12.1 / 0.0 | 12.7 / 0.0 | 15.8 / 0.0 |
| 1 | 12.9 / 2.3 | 13.6 / 2.2 | 16.6 / 2.4 |
| 2 | 13.7 / 4.4 | 14.3 / 4.4 | 17.4 / 4.6 |
| 3 | 14.4 / 6.4 | 15.1 / 6.4 | 18.1 / 6.6 |
| 4 | 15.1 / 8.3 | 15.8 / 8.2 | 18.8 / 8.5 |
| 5 | 15.8 / 10.1 | 16.5 / 10.0 | 19.5 / 10.3 |
| 6 | 16.4 / 11.7 | 17.1 / 11.6 | 20.1 / 11.9 |
| 7 | 17.0 / 13.2 | 17.7 / 13.0 | 20.7 / 13.4 |
| 8 | 17.5 / 14.5 | 18.2 / 14.4 | 21.3 / 14.7 |
| 9 | 18.0 / 15.7 | 18.7 / 15.6 | 21.8 / 15.8 |
| 10 | 18.5 / 16.8 | 19.1 / 16.7 | 22.2 / 16.8 |
| 11 | 18.9 / 17.7 | 19.6 / 17.7 | 22.6 / 17.7 |
| 12 | 19.3 / 18.5 | 19.9 / 18.6 | 23.0 / 18.4 |
| 13 | 19.6 / 19.2 | 20.2 / 19.3 | 23.4 / 18.9 |
| 14 | 19.9 / 19.7 | 20.5 / 19.9 | 23.7 / 19.4 |
| 15 | 20.1 / 20.1 | 20.8 / 20.4 | 23.9 / 19.8 |
| 16 | 20.3 / 20.4 | 21.0 / 20.7 | 24.1 / 20.1 |
| 17 | 20.5 / 20.5 | 21.1 / 20.9 | 24.3 / 20.5 |
| 18 | 20.6 / 20.5 | 21.2 / 21.0 | 24.4 / 20.8 |
| 19 | 20.7 / 20.6 | 21.3 / 21.0 | 24.5 / 21.0 |
| 20 | 20.7 / 20.5 | 21.3 / 21.0 | 24.6 / 21.2 |
| 21 | 20.7 / 20.5 | 21.3 / 21.0 | 24.6 / 21.4 |
| 22 | 20.7 / 20.4 | 21.3 / 20.9 | 24.5 / 21.5 |
| 23 | 20.6 / 20.2 | 21.2 / 20.8 | 24.5 / 21.6 |
| 24 | 20.4 / 20.0 | 21.0 / 20.6 | 24.3 / 21.6 |
| 25 | 20.3 / 19.8 | 20.8 / 20.4 | 24.2 / 21.6 |
| 26 | 20.1 / 19.6 | 20.6 / 20.2 | 24.0 / 21.6 |
| 27 | 19.8 / 19.3 | 20.4 / 19.9 | 23.7 / 21.5 |
| 28 | 19.5 / 18.9 | 20.0 / 19.6 | 23.5 / 21.4 |
| 29 | 19.2 / 18.5 | 19.7 / 19.2 | 23.1 / 21.2 |
| 30 | 18.8 / 18.1 | 19.3 / 18.8 | 22.8 / 21.0 |
| 31 | 18.4 / 17.7 | 18.9 / 18.4 | 22.4 / 20.8 |
| 32 | 17.9 / 17.2 | 18.4 / 17.9 | 21.9 / 20.5 |
| 33 | 17.4 / 16.6 | 17.9 / 17.4 | 21.4 / 20.2 |
| 34 | 16.8 / 16.0 | 17.3 / 16.8 | 20.9 / 19.8 |
| 35 | 16.2 / 15.4 | 16.7 / 16.2 | 20.3 / 19.4 |
| 36 | 15.6 / 14.8 | 16.1 / 15.6 | 19.7 / 19.0 |
| 37 | 14.9 / 14.1 | 15.4 / 14.9 | 19.0 / 18.5 |
| 38 | 14.2 / 13.3 | 14.6 / 14.2 | 18.4 / 18.0 |

They rise to about 21 above him and stay 13 - 25 ahead of his origin at that speed: a running Giga Mac keeps up.
**Follow-ups that hit before frame 38** (the frame each first hits, counted from the launch; the button on frame 1 at
once; jumps: the 14-frame squat, Jump on 16, the aerial's own startup; hitboxes from main.pac / game.bin, his scale
1.09; the targets as capsules):

| target | run speed | up tilt (out of run) | up smash | neutral special | nair | uair | fair |
|---|---|---|---|---|---|---|---|
| Pikachu | 0.8 / 1.2 / 1.6 / 2.0 / 2.4 / 2.8 | 6 at every speed | - / 13 / 13 / 13 / 14 / 14 | 34 | 33 / 22 / 19 / 19 / 19 / 19 | - / - / - / 22 / 22 / 22 | 29 to 2.0, then - |
| Mario | same | 6 | - / 13 / 13 / 13 / 14 / 14 | 35 | 32 / 22 / 19 / 19 / 19 / 19 | - / 26 / 24 / 22 / 22 / 22 | 29 to 2.4, then - |
| Bowser | same | 6 | - / 14 / 13 / 13 / 13 / 14 | - | 33 / 24 / 19 / 19 / 19 / 19 | 26 / 24 / 23 / 22 / 22 / 22 | 29 |

With DI (the most, 9.74 degrees): DI up (59.7 degrees) keeps up tilt (6), up smash (14), nair (19 - 26), uair (22 -
26) and fair (29) at nearly every speed; DI in (40.3 degrees, flatter and further) keeps up tilt (6) and the neutral
special (24) at every speed, nair from 1.2 - 1.6 a frame (and uair / fair on Bowser). The only case without an aerial
is Pikachu / Mario at 0.8 with DI in (up tilt and the neutral special still reach). Over Pikachu / Mario / Bowser, run
speeds 0.8 - 3.0 and DI 0 / +-9.74 (54 cases): up tilt 54, nair 51, up smash 48, uair 35, fair 32, neutral special 30.

### The neutral special's recovery doubled

The punch's recovery (after the line's last frame, 27) is **60 frames** (v18 - v20: 30): its motion's rest at rate
**0.729** (`gm_ns_rate()`; was 1.4838) from frame 28, Wait (Fall in the air) asked for on frame 87, **actionable on
88** (was 58). The body boxes (projectile nullify) end at the same fraction of it: frame 58 (`gm_ns_body_off()` motion
frame 28.25), the recovery's 32nd of 60 (v18: 16th of 30). In the air the gentle fall (+0.025 a frame, at most 0.6) runs
on through the longer recovery (frames 32 - 87); landing in it keeps the punch, its rate and its end. The line, its
effect and the hit flash are unchanged (all before frame 28).

### The jumpsquat's animation over its 14 frames (`tools/gigamac_jumpsquat.py`, `main.pac`)

**Why it didn't look slowed.** JumpSquat (status 0xA, every way into a jump) plays motion 0x18
(`FitLittlemacBodyMainA03JumpSquat.omo`) from its init `func_584` at rate = its end frame / jump_squat_frame (+0.001
under 1) and takes off (`func_489`) on the frame the next step reaches the end. The end frame the game reads is the
omo's frame count - 1 (`MotionModule(0, m)`, exe 0x02C5E808: fctiwz of 0x033101B0, which reads the omo's u16 count at
+0x10 and subtracts 1.0). v17's 14-frame squat did slow it: 2 / 14 + 0.001 = 0.144 a frame. But the omo has 3 frames
and only 2 poses: frame 0 (the crouch starting) and frame 1, frame 2 a copy of 1 (26 bones: up to 54 degrees between 0
and 1, none between 1 and 2). So the crouch was done by motion frame 1, the squat's **8th** frame, and he then stood
still for the other 6 (with the game's frames not blended, two snaps): it read as vanilla's quick dip and a pause.
(Vanilla's 5-frame squat plays the same 2 poses in 2.5 frames: the omo was made for 5.)

**v21:** a 15-frame JumpSquat omo in its place: frame k = frame 0 -> frame 1 at k / 13 (quaternions slerped, positions
and scales linear: 4.1 degrees a frame on the bone that turns most), frames 13 and 14 the deep pose (the vanilla omo's
held end, kept). End 14 / 14 = **rate 1.0 exactly**: one omo frame a game frame, the crouch going down through the
whole squat and reaching its deepest on the take-off frame (the squat's 14th: motion frame 13), not before. The 14
frames don't change (func_584 / func_489 count jump_squat_frame; a 16-frame omo, end 15, would be rate 15 / 14 with no
+0.001 and its float steps reach the end a frame late: a 15-frame squat; the test shows it). Every route is status 0xA
with this init, so the same motion and rate: standing, walking, dash, run, run brake, the turns, squat, shield (out of
GuardOn / Guard), and the air run's / ledge run's ground jump (its JumpSquat in the air: the same status).

### Preview

`gigamac_nspecial_preview.py --tag v21` (the v21 mscsb, effect.bin and main.pac): the beam drawn with the line (a thin
brighter blue stripe down its middle), the 60-frame recovery (rate 0.729, actionable on 88; the timeline runs to 92),
stills `_f24_line_half`, `_f25_line`, `_f26_line` (new), `_f27_gust`, `_hit_flash`, `_hit_launch` and `_f24_cone`.

### Tests

- `gigamac_nspecial_msc_test.py` (155 checks, 0 failures): N1 / N2 / N4 / N5 / N9 the 60-frame recovery (Wait / Fall
  on 87, rate 0.729 from 28, the body boxes 4 - 58, the gentle fall to 87, landing in the recovery); N7 the beam's 8 calls
  (frames 4 / 5, bone 0, the line's height, size 0.6, (70, 150, 480), ended on 8) in 0x239 / 0x24D; N10 the beam with the
  flash (killed and redrawn with each redraw, white / its blue, the near 4 at half length, faded once after the last
  redraw, never on a whiff); C1 Crash Run's hitbox (every field) and its knockback (95 for Pikachu / Mario / Bowser at
  0 % and 150 %, tumble, crouch-cancelled too); C5 once a target a run (a hit in Dash: the flare in Run without the box;
  the next run's box; a stale connection flag ignored).
- `gigamac_airrun_msc_test.py --pac main.pac` (121 checks, 0 failures): R the JumpSquat omo (15 frames, deep from
  13, an even step) and, from Wait, Walk, Dash, Run, RunBrake, TurnDash, TurnRun, SquatWait, GuardOn, Guard and the air
  run's ground jump, the motion frame each game frame (0, 1, 2, ... 13 on frames 1 - 14), the deep pose first on the
  take-off frame (14); v20's omo: deep on frame 8, still for 6. Q (v17) the take-off on 14 from every route, unchanged.
- The other tests (v21 mscsb, effect.bin, main.pac): specials 86, walk 24, bomb 215, solid 38, dash 50, tread 20, nair 35, jab 16 checks,
  0 failures; `msc_stack_check.py`: 0 of 2562 scripts with stack problems (globals 122 / 128).
- `port_check.py` over v3 - v20, then with v21: 0 errors, 16 warnings, 9 notes both times (E3, the Smash 4 common
  effects standing in for sys_ ones, now counts 30: the beam's 0x1000070).

### Not confirmed in game (v21)

- The beam's look in game (drawn offline: stage 1 of the particle renderer, no shaders / bloom); that 8 overlapping
  stripes read as one line from the game's camera.
- Crash Run's follow-ups: the flight is DummySim's model (no SDI, a capsule for each target), his moves' boxes from the
  files; the real game's hurtboxes and the stale-move / 1v1 multipliers shift the frames a little.
- That the game shows omo frames unblended (either way the v21 omo is played at one frame a game frame).

### Package

`GigaMac_v21.zip` (sha1 2e178d4f966a0786518825748bb354811460a28d): `GigaMac_v21/README.txt` and the three changed files,
`INSTALL_TO_data/fighter/gigamac/script/msc/gigamac.mscsb` (sha1 1ec5edfe3eb7a084ba9a4f81d1b0089e43c6decf),
`.../script/animcmd/body/effect.bin` (b50cd760a286082dcd7a3c63b98bdcfc8db7bdaf) and `.../motion/body/main.pac`
(987d0027f91eb5090002e20bf5585794924b642c; v14's with the JumpSquat omo replaced). Kept: v19's game.bin, v18's
`cross_f.rpx`, v17's `fighter_param.bin`, v14's sound / expression ACMD and vl, CSS icons v2, v1's littlemacg.

## GigaMac v22: a blue slash down the punch's line that travels out with it

The user's words: "Can you add a blue slash effect at the center of the line effect that travels with the line?".
Changed: `gigamac.mscsb` and `effect.bin` (the punch's two effect scripts; `game.bin` comes out as v19's a39f87d1);
everything else is v21's (`main.pac` included).

    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT                (effect.bin; game.bin as v19's)
    python3 tools/gigamac_nspecial_msc_test.py gigamac.mscsb fighters/gigamac/gigamac.c --param fighter_param.bin \
        --acmd V14_ANIMCMD_BODY OUT --pac main.pac --vbn model.vbn
    python3 tools/gigamac_nspecial_preview.py OUT_DIR ... --tag v22

### The effect: common 0x1000092, PtcCommonAttackLineB (the thrust's speed slash)

Drawn offline (`tools/fx_render.py` stage 1) along the line, alone and over the line's particles, at the close and the
whole-line scales, before choosing:

- **PtcCommonAttackLineB (0x1000092): chosen.** Four ptype-3 stripes (one alpha-blended backing, three added) whose
  texture is a sharp streak with a white-hot core that tapers back from a pointed head, plus `flare1`, a glint at the
  head. It is the streak the vanilla attacks put along a forward punch or thrust (Little Mac's effect scripts use its
  sibling 0x100008D at XRot 3 - 12 for forward hits: unturned it lies along +Z with its head forward, the way the line
  goes). 30 x its size long once out
  (-14 .. +16 about its centre), about 5.5 x across with its glow; on its first frame 0.4 of that (its size curve, 0.4 ->
  1.5 of its length over the first fifth of a 6-frame life): each piece **shoots forward out of its centre**, which is
  what makes it read as travelling. Emitted once, so it ends by itself (alpha down over its last 2 frames).
- PtcCommonAttackLine (0x100008D): the same streak with extra random side lines (`line2_add`): busier, softer head.
- PtcLittlemacAttackLine (0x3290011): rounder, a magenta tinge in its backing; rejected in v21 as too thick for a line.
- PtcCommonHitCut (0x1000004, the sword hit's slash): its slashes are curved arcs inside a big hit burst (`flare_sub1`,
  a dark star): a hit mark, not a streak.
- PtcCommonHitSting (0x10000A0) / PtcCommonHitNormalA3 (0x1000088): sharp forward rays, but each with its hit flare
  burst (a purple subtractive disc, a spiky star) and wide `line` slabs.

### Where: 13 pieces down the line's centre (`tools/gigamac_neutral_special.py` SLASH_*, `gigamac.c` `gm_ns_fx`)

On bone 0 at the line hitbox's own height (9.2 on the ground, 5.5 in the air), unturned, colour **(90, 170, 560)**:
sizes **2, 3, 4** at Z **38, 85, 155** (the slash starts thin at the fist, its tail at Z 10 against the fist's 24, its
first head at 70: in the close view, and widens), then **size 5 every 90 from 245 to 1055**. Each piece's tail lies over
the last one's head (one streak with a bright head every 90 units), the last head at 1135 once out (past the line's
particles, 1130, and the hitbox's far end, 1010 + 6).

**It travels out with the line.** The near 7 on ACMD frame 4 (move frame 24, the hitbox's half-length frame): the heads
to Z 535 on that frame (the hitbox's half 509 + 6, the line's near particles 570), each piece stretching forward the next
frame; the far 6 on ACMD frame 5 (move frame 25, the full length): the head to 1075 on 25, 1135 on 26. Held with the line
to 27 (the pieces' full length over frames 25 - 28), then fading (their 6-frame life: the near ones gone after 29, the
far after 30, as the line's own particles fade out over 28 - 32). A Terminate on ACMD 8 with the line's.

**Colour:** a blue past 255 (the texture's channels x 2.2) with red / green at 0.35 / 0.67: the added stripes' cores
clamp to white where they overlap and their edges stay blue (the backing stripe, 0.62 x the colour, a deep blue): a
white-hot slash with blue edges, brighter than the line (40, 120, 380) and its v21 core (70, 150, 480).

**The v21 beam is kept.** It is not redundant: between the slash's heads (every 90) it keeps one straight line down the
middle, and it lingers (15-frame stripes) after the slash's 6-frame pieces. Effects at once in the punch: 30 in v21
(the line 16, the beam 8, the arm 3, the fist flash, the shockwave, the gust) + 13 = 43 (the game's pool: 100 instances,
`docs/native-notes.md` "Effect instances", shared by everyone).

**The hit flash** (`gm_ns_fx`): each of the MSC's redraws (every 2 frames for 12, then every 4 while the line is out)
ends the slash at once (`EffectModule(0x2723, 0x1000092, 1, 1)`: the script's pieces and the last redraw's) and draws its
13 again with the line: (280, 280, 340) on the white redraws (the line's white), its own blue on the blue ones; the near 7
only while the line is half out (the motion held at its half-length frame). A redraw is a fresh piece: each one shoots
out again from its centre, so through the flash the slash pulses with it.

**Clean-up, every way out** (`gm_ns_slash_end`): once the redraws are over (the line gone, the flash done) the slash is
ended by kind with the beam (`0x2723, 0x1000092, 0, 0`: emission stopped, the particles play out); and at the punch's end
(`gm_ns_end`: the normal end, a hit, a KO, anything that changes his status), once the line has come out, ended the
same way by kind (the effect script's pieces too: an External_Graphic with Terminate 1 also ends with the motion). A piece
emits once and lives 6 frames, so nothing of it can stay out whatever the game does with the request.

### Preview (`tools/gigamac_nspecial_preview.py --tag v22`)

The slash drawn with the line in every frame and a new still, **`_slash_travel`**: frames 24 / 25 / 26 / 28 / 30 of the
ground whiff, each at two scales (the near 480 units, his model in it, and the whole line), the line hitbox's edges over
it; `--c` names the gigamac.c an older `--msc` was built from (the v21r drawing below). The preview itself, for every effect: texture slot 0's UV repeat and wrap baked into its image (`uv_baked`: a flare
stored as a mirrored quarter at UV x 2, the attack lines' `flare1` and PtcLittlemacStraight's `flare2`, was drawn as that
quarter, a hard-edged square; now round); an MSC end by kind with 0, 0 stops emission instead of killing (the
beam's / slash's fades); the wide panel's line hitbox a see-through band with solid edges (it was a solid bar over the
effects down its middle).

How plainly the slash shows, against v21's published stills and against v21's scripts drawn by the v22 preview
(`v21r`: the same renderer, so only the slash differs), pixels whose largest channel moved more than 30 (more than 80):

| still | panel | v22 vs v21 published | v22 vs v21r (the slash alone) | v21r vs v21 (the preview's fixes) |
|---|---|---|---|---|
| frame 24 | close (ground + air) | 6984 (3593) | 3195 (2511) | 3792 |
| frame 24 | wide | 3676 (3597) | 907 (714) | 3396 |
| frame 25 | close | 18313 (12399) | 15299 (11369) | 3087 |
| frame 25 | wide | 8640 (7734) | 5642 (3796) | 6824 |
| frame 26 | close | 18279 (13169) | 15710 (12294) | 2612 |
| frame 26 | wide | 10867 (9107) | 9728 (6535) | 6819 |
| on hit (frame 26, the flash) | close | 31610 (20494) | 29755 (19858) | 1932 |
| on hit | wide | 9719 (7840) | 8353 (5072) | 6756 |

(v21's beam against v20 on frame 24: about 60.) On frame 24 the close view (to Z 74) holds only the first piece, on
its short first frame: a bright white diamond on the line ahead of the fist; from 25 a white-cored slash fills the line
from the fist to the panel's edge with its first glint; on the hit the whole slash flashes white.

Stills: `GigaMac_v22_nspecial_preview_f24_line_half.png`, `_f25_line`, `_f26_line`, `_hit_flash`, `_slash_travel` (new),
`_f24_cone`, `_f27_gust`, `_hit_launch`, the mp4, and `GigaMac_v22_slash_diff.png` (zoomed crops: v21 / v22 / the
slash-only difference mask at 24, 25 and on hit).

### Tests

- `gigamac_nspecial_msc_test.py` (171 checks, 0 failures; v21 155): N7 the slash's 13 calls in 0x239 / 0x24D (bone 0, the
  line's height, unturned, sizes and places, the near 7 on ACMD 4 and the far 6 on 5, its tail at the fist, its first
  head in the close view, its head past the hitbox's half on 24 and its end on 25, the pieces joined, its blue, ended on
  8); N10 the slash in every redraw (killed at once and drawn again, 13 / the near 7 at half length, white / its blue with
  the line's colour, ended with the beam after the last redraw and again at the punch's end, 23 frames of hitstop later);
  N12 (new) its clean-up: no MSC slash on a whiff, ended once at the punch's end (frame 87), ended once by a hit or a KO
  at the line (25) or in the recovery (35, 64), untouched by one before the line (3, 10, 23).
- The other tests (v22 mscsb, effect.bin, v21's main.pac): specials 86, walk 24, bomb 215, solid 38, dash 50, tread 20,
  nair 35, airrun 121, jab 14 (16 with `--pac --vl --old`) checks, 0 failures; `msc_stack_check.py`: 0 of 2568 scripts
  with stack problems (globals 123 / 128: `gm_ns_slash`). Every ACMD file of the install round-trips (game, effect,
  sound, expression).
- `port_check.py` over v3 - v21, then with v22: 0 errors, 16 warnings, 9 notes both times (E3 now counts 31 common
  effects: the slash's 0x1000092).

### Not confirmed in game (v22)

- The slash's look (stage 1 of the particle renderer: no shaders, no bloom); in particular how its `flare1` glints at
  each head read from the game's camera (offline: a string of bright beads along the whole line in the far view).
- That each piece's first frame is the short one (0.4 of its length): the renderer's reading of its size curve; if the
  game shows age 0 at full length the slash appears whole on 24 / 25 instead of shooting out.
- 43 effects at once in the punch against the game's 100-instance pool (with other fighters' effects on screen).

### Package

`GigaMac_v22.zip` (sha1 586e9b7323b704b704878bb577f2c273aed64c66): `GigaMac_v22/README.txt` and the two changed files,
`INSTALL_TO_data/fighter/gigamac/script/msc/gigamac.mscsb` (sha1 1e586c60b9a49a811923f83477f5fa6f139d9b89) and
`.../script/animcmd/body/effect.bin` (fd5e37f36e1f7106233cba766dedb614c6111b43), installed over v21. Kept: v21's
`main.pac`, v19's game.bin, v18's `cross_f.rpx`, v17's `fighter_param.bin`, v14's sound / expression ACMD and vl, CSS
icons v2, v1's littlemacg.

## GigaMac v23: the down special (Giga Mac Platinum's pull, and the air slam)

The user's words: "Also for Giga Mac's down special do you think you can make a semi transparent clone of him like Star
Platinum that appears slightly in front of him and back into the camera like this image (attached) that is recolored
to purple skin and uses the color palette (2nd image). I want the move to act like like Star Platinum's Inhale/"Beat
in a single breath!" where it makes a giant area (the hitbox and windbox is bigger than the overall area but should
barely hit below Giga Mac) that has a weak hitbox that leaves the opponent with almost no kb and somewhat high stun that
doesn't grow or change with %. It should leave Giga Mac Platinum (the purple giga mac) out during the attack and the
attack should not be usable again until after it disappears. If the down special input is tapped it should do a much
smaller pull that just pulls the opponent with stun towards the stand's location slightly, and pulls at a set distance.
The pull should happen regardless of invul or shielding unless the opponent is at ledge. If Giga Mac holds down
special down Giga Mac Platinum should take longer to do the pull and Giga Mac should be actionable after his normal
animation. The held pull should pull directly right in front of the stand regardless of distance. If either pulls hits
an opponent in hitstun or in tumble, they should be pulled in their sent flying animation. A pulled opponent should be
forced to face Giga Mac." And for the air: "In the air make it a slam with a fast arc that retains some momentum and
has high end lag. This doesn't include Giga Mac Platinum. The slam should have a body hit that sends away from Giga Mac
and is medium strength. The landing from the slam should produce a landing hit that bounces opponents in the direction
of Giga Mac if they are on the same ground as him.", "The slam should be about 18 frames of start up and if it doesn't
land off stage it doesn't end", "The body hit should stay active the whole fall". (The two images, a stand behind a
fighter and a palette: purple skin, white hair, gold trim, read as image data only.)

Changed: the executable (step 10 of `tools/gigamac_exe_build.py`), `gigamac.mscsb`, the body's four ACMD files, the
body's `main.pac` (two animations), and a new article, Giga Mac Platinum: its model, motions, scripts and MSC.

    python3 tools/gigamac_exe_build.py BASE.rpx WORKDIR      (steps 1 - 9: v18 - v22's 12128c25; step 10: 10d74fb1)
    python3 tools/msclang/msclang.py -x tools/mscinfo.xml fighters/gigamac/gigamac.c -o gigamac.mscsb
    python3 tools/gigamac_down_special.py --acmd V22_ANIMCMD_BODY --pac V21_main.pac --model BODY_MODEL_C00 \
        --fireball MARIO_FIREBALL_C00 --out OUT/fighter/gigamac --msc
    python3 tools/gigamac_dspecial_msc_test.py gigamac.mscsb --article OUT/.../platinum.mscsb \
        --acmd V22_ANIMCMD_BODY OUT/fighter/gigamac --main-pac V21_main.pac
    python3 tools/gigamac_dspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT/fighter/gigamac \
        --model BODY_MODEL_C00

### The stand: a new article, weapon kind 0x1A9 "platinum" (`tools/extra_kinds.json`, step 10a)

- `tools/weapon_expand_append.py` appends it to v22's executable (12128c25) in the weapon data space after Cementoss's
  (0x04BFE260 - 0x04BFE7C0, `tools/exe_layout.py` 'weapon_data'): a copy of Mario's fireball ("base": "mario/fireball":
  another fighter's article, its article-list row taken from Mario's list), max 1, its hit method answering nothing
  (`on_hit` 0, bits 0x1F), the fireball's vtable-2 slots 0x1C / 0x3C made no-ops (`nop2`: its own fireball logic off).
  Its descriptor 0x04BFE3A8, motion info 0x04BFE278 (4 motions: `anims`), Giga Mac's new article list 0x04BFE768
  (`descriptor +8`: Little Mac's 4 articles, then the stand as index 4), its singleton's vtable copy 0x04BFE4A4.
- New in the tool: `"params"` (44 words): a brand-new article's own param block, read by a static getter (the
  descriptor's +0x18, +0x24 0) instead of the fireball's getter, which reads Mario's vl slot (empty when Mario isn't in
  the match). `weapon_expand.py` reads `params`; `weapon_expand_test.py` learned "base" from another fighter (its row
  from that fighter's list) and the static getter.
- Its files: `model/platinum/c00` (his body model: the 7 expression meshes hidden, every material but the eyes
  alpha-blended (src / dst 1 / 1), textures recoloured to the palette (skin purple, hair white, trim gold) at alpha 0.55,
  ids 0x40C94800 + k: `reference/port_bases.json` "_texture_ids"), `motion/platinum/main.pac` (TapR / HoldR / TapL /
  HoldL from his up taunt AppealHiR, the breath: 40 / 64 frames, RotN turned +60 / -60 about Y so its back is to the
  camera), `script/animcmd/weapon/platinum` (the hit, the flash / wind / whirlwind effects, its sound), its MSC
  `fighters/gigamac/weapons/platinum.c` (finds its owner by VAR_24, plays Tap or Hold by its facing and VAR_25, stands at
  VAR_26 / 27 and Z -6 (behind him in depth, so it never hides him), removes itself at its motion's end or his KO).

### SLOT_FACE: turning another fighter (`tools/gigamac_dspec_cave.py`, step 10b)

Nothing in MSC or ACMD could set another fighter's facing. The variable SLOT_FACE (0x0F0003CE) does: write +n / -n and
the fighter in player slot n faces right / left (PostureModule set_lr, then update_rot_y_lr, through the MSC
PostureModule wrapper 0x030B2AB8 on that fighter's accessor: [[0x1035184C]] entries of 0x76B0, accessor +0xC, live when
byte +0x1E >= 4); reads 0. The hook: hv_var's last test (0x04B97920, its `b` on to the next variable handler) goes to
the cave (0x04C19000 - 0x04C1A000, 'GMD1'), which answers 0x3CE and hands every other index on. Documented in
Sm4shCommand (Rotation_Set's help and examples 4 - 6, the New Commands overview, `Aliases/variables.txt`, the tooltip).

### The ground move (`gigamac.c` `gm_pl_*`, `gm_dl_*`)

- Frame 1 (the press): the stand made (ArticleModule(0x2710, 4)), 14 ahead of him at his feet; SpecialLw (0x285, Little
  Mac's own animation) at rate 2.25: Wait asked for on frame 30, **actionable on 31**, stopped in place.
- Frame 8: tapped (special let go) or held (still held) decides the mode (VAR_25 1 / 2).
- The area (`gm_pl_in`, the stand's hit the same capsule): 12 behind the stand to 64 ahead, 24 up, radius 26 (+ 2 for
  the body; a fighter's point 6 over its feet): from just behind him to ~106 ahead, and only a little under his feet.
  The fighters in it are chosen the frame before the stand's hit; the hit (stand frame 10 tapped, 30 held): 2 %, set
  knockback 10 at every % (Hitbox_KB_Limit 10 / 10), HitstunMul -24 (28 frames of stun), shield damage 0,
  DisableHitlag, Hitbox_Hold mode 2.
- The pull: position writes (0x0F000020 + 4s + q), so through invincibility and shields; never a fighter at the ledge
  (CliffWait and the other ledge statuses, a tether hang), and one who catches it mid-pull is let go. Tapped: 14 units
  toward the point 12 ahead of the stand over 6 frames (a fighter closer stops there). Held: to that point exactly, over
  10 frames, whatever the distance. Grounded fighters along X only, airborne X and Y.
- A fighter in hitstun (its HITSTUN > 0) or tumble (0x4C) at the hit: DamageFly (0x47) written to its status on the first
  pull frame. Every pulled fighter gets SLOT_FACE every pull frame: + its slot when he is to its right.
- The lockout: `gm_dl_ok()`, before every entry to 0x155 (the 4 of them), is 0 on the ground while the stand is out
  (42 / 66 frames: its motion + 2) and 1 in the air (the slam has no stand) and after; his KO ends it.

### The air slam

- Startup 18 frames: SpecialAirLw (0x28D: a new 27-frame animation, Little Mac's LwHit retimed, keys 0/0, 17/14, 21/24,
  26/26) at rate 1; a hop (+1.4, gravity 0.15), his X speed x 0.6 kept (KineticModuleF(0, 1): world X, back on energy 3).
- From frame 18 the fall: gravity 0.35 to at most 5 a frame, X x 0.985 a frame, the slam's last pose held (rate 0 at its
  frame 26). The body hit (ids 0 ahead / 1 behind, FacingRestrict 3 / 4: away from him): 12 %, 45 degrees, KBG 75,
  BKB 45, radius 9 from 4 to 20 up, shield damage 0, made once (each target hit once) and out the whole fall. No time
  limit, no ledge grab, no special fall: off stage he falls until he lands or is KO'd.
- Landing: SpecialLwHit (0x289: LandingHeavy retimed to 40 frames), the body hit removed, the landing hit for 2 frames
  (ids 2 / 3, 6 %, 120 degrees toward him (FacingRestrict 3 / 4), KBG 30, BKB 60, radius 4, flat along his floor 2 up
  from 2 to 26 each side, Ground/Air 1: grounded fighters on his floor only), then 40 frames of end lag (Wait asked for
  40 frames after the landing).
- Its scripts: 0x285 the flash and purple overlay (sound 0x82B001B), 0x28D the wind on frame 17 (0x82B0029 / 0x82B0010),
  0x289 the landing's smoke, shockwave and quake (0x120 / 0x82B003B, rumble); every hitbox is the MSC's, so the game
  scripts are empty (0x291 SpecialAirLwHit unused, emptied).

### Preview (`tools/gigamac_dspecial_preview.py --tag v23`)

`GigaMac_v23_dspecial_preview.mp4` and stills `_stand` (frame 8: the stand out), `_tap_pull` (frame 11: the pull area,
a grounded fighter and a tumbling one pulled, the tumbling one to DamageFly), `_hold_pull` (frame 33: the far fighter
on its way to the point, the shielding one behind him pulled too), `_slam_fall`, `_slam_landing`: both models posed by the MSC's
run (the stand at 55 % over the stage), the area, the boxes and the dummies at the places the MSC writes. No effects
drawn.

### Tests

- `gigamac_dspecial_msc_test.py` (new; 131 checks, 0 failures): G1 - G9 the ground move and pull (the summon, tap,
  hold, the area, the ledge, shields, facing, hitstun / tumble, the lockout), A1 - A5 the slam (startup, body hit, the
  600-frame fall, the landing and its same-ground hit, the end lag, the kinetics back), P1 the stand's MSC, S1 / S2 the
  scripts, motions and model as written (every command round-trips, the files re-encode to themselves).
- The other tests with the v23 mscsb and ACMD: specials 86, walk 24, bomb 215, solid 38, dash 50, tread 20, airrun 121
  (its two down special checks rewritten for the slam), nspecial 171 (its "every other script" now leaves out the down
  special's), nair 35, jab 16 checks, 0 failures; `msc_stack_check.py`: 0 of 2635 scripts with stack problems (globals
  123 / 128: the state is in his own VARs).
- The executable: `gigamac_dspec_cave_test.py` 0 failures (SLOT_FACE through hv_var's chain, the article data);
  `gigamac_nspec_cave_test.py`, `gigamac_guard_cave_test.py`, `hitbox_kb_test.py` 0 failures on it;
  `weapon_expand_append.py test`: 375 checks, the stand's all but its motion info (its own anim names and the append
  space: the same check fails for Cementoss's four, by the test's design); its other 22 failures (kinds 0x1A1 - 0x1A3,
  the old cave range, the whip / arrows' motion info) are on kinds step 10a doesn't touch (its 11 writes outside the
  append space are 0x1A9's table entries).
- Sm4shCommand rebuilt (xbuild, 0 errors): every New Commands example compiles and round-trips (Rotation_Set's 7,
  SLOT_FACE resolved); the names in `ModAnimNames.txt`.
- `port_check.py` over v3 - v22, then v23: 0 errors, 17 warnings (new: C4 on `gm_dl_kin`, the slam's X speed on energy
  3: a world-X speed read back from his own (KineticModuleF(0, 1)) and scaled, so it keeps his direction; the check
  doesn't follow it through VAR_12), 9 notes.

### Not confirmed in game (v23)

- The stand's look: its alpha blending (src / dst 1 / 1 on every material but the eyes, textures at 0.55) and its size
  (the article drawn at his model scale or its own).
- The pull is position writes, not a windbox: how a fighter's own status reacts (mid-attack, on a platform edge) can
  differ; the windbox the user described is approximated by the writes.
- SLOT_FACE: tested in the emulator only; a status that sets its own facing every frame can turn the fighter back
  between writes.
- The landing hit's same-ground test is a flat capsule 2 up along his floor: on a slope it may miss a fighter standing
  on the same ground; a fighter on a platform above is never hit. Landing within the startup is only possible on a
  floor that comes up to meet him (from a level floor the hop alone is 18.7 frames): no landing hit then, the same lag.
- The wind / flash / landing effects are placed from the scripts, not compared in game.

### Package

`GigaMac_v23.zip` (sha1 197bcbcb79af2dd2ffb2c1199f90f8b5064c4e27), installed over v22: `GigaMac_v23/README.txt` and
`INSTALL_TO_code/cross_f.rpx` (10d74fb14a8ed7e696dc9050e7eb055adc0335bd), and in `INSTALL_TO_data/fighter/gigamac/`:
`script/msc/gigamac.mscsb` (c45887e9a9c744f3d7897fd1c83c8fea0862ad60), `script/animcmd/body/game.bin`
(04b3e47e398850590c11ebe442ded7e44adafc82), `effect.bin` (5f8fcc9ab08d0f6c39bc575cea1842e275f31238), `sound.bin`
(f5fb4dff45adef36e6eed70417cc5392f5a30b90), `expression.bin` (0db22998161dd7746110c883936bb31b2bab447e),
`motion/body/main.pac` (a2302ae5076037a8af1a95c963a59686d9381519), and the stand's `model/platinum/c00/` (model.nud
8fe384494f2b9fc6786b073b605ffc62929398ee, model.nut 1f785f9417ec1ec5c096a1ddd461e43814881424, model.vbn
f00d859d8d1c8e389f8be65a30449c7c2406ba3d, and the fireball's jtb / mta / nhb / sb / xmb), `motion/platinum/main.pac`
(581d4e660e9946636bcd0b12e930cecaf02feba9), `script/animcmd/weapon/platinum/` (game 5a339dd4, effect a6886a22, sound
90d72c2a, expression 5e588971, motion.mtable ce1f228b) and `script/msc/platinum/platinum.mscsb`
(7639eeb0897806276a460fcf63c373e85a8828f7). Kept: v17's `fighter_param.bin`, v14's vl, CSS icons v2, v1's littlemacg.

## GigaMac v24: the stand upright and bigger, its hair black; guard point and act-out on the side special throw; the user's game.bin and fighter_param as bases; walk, Crash Run, neutral special fixes

The user's words, in order: "Make the stand float upright and bigger like the image and face the same direction Giga
Mac is facing", "Also please add wind pulling effects towards Giga Mac Platinum", "The wind should be white and gray
with streaks like wind" (the image, Star Platinum floating upright beside Jotaro, its boots at his knees and its head
above his, read as image data only); "make Giga Mac Platinum's hair Black"; "give the hold between side special guard
point until after the throw"; "make the walk stride have 25% less delay", "allow Giga Mac to do any special during
walk"; "neutral special's effects persist when Giga Mac is hit during the move"; "make Crash Run keep its hitbox
during run turn and allow its hitbox to hit the same opponent every 16 frames"; "Can you let Giga Mac act out of Side
special's throw immediately on the ground"; the neutral special's line "doesn't eliminate projectiles on his body or
from the hit" (an executable bug, below); "Giga Mac Platinum doesn't appear on V23" (opponents pulled, never stunned);
"Can you also fix Giga Mac's face not animating in-game?".
A follow-up on the stand (the user: "The stand never appeared at all"): its owner search without the
KIND read, and the stand shown from its first frame, so the game shows which cause it was. The user also sent their
own hand-edited body `game.bin` (hitbox stats) and `fighter_param.bin` (air values): both
are the bases v24 is built and tested on, and neither is shipped.

Changed: the executable (`ef77337a`: step 9 corrected, step 10c new), `gigamac.mscsb`, his face pacs
(`model/body/c00` and `l00` `material_anime_eye.pac` / `material_anime_eyelid.pac`), the stand's motions, model
texture (`model.nut`), game and effect scripts and MSC (`fighters/gigamac/weapons/platinum.c`, generated). Not
changed / not shipped: the body's four ACMD files (the user's `game.bin` is theirs: v24's tools reproduce it byte for
byte), `motion/body/main.pac` (the walk change is in the MSC), the stand's `model.nud` / `model.vbn` and other model
files, `fighter_param.bin` (the user's), the vl. The motion slots are the same (`ModAnimNames.txt` unchanged).

    python3 tools/gigamac_exe_build.py BASE.rpx WORKDIR                     (steps 1 - 10c: ef77337a)
    python3 tools/gigamac_neutral_special.py V14_ANIMCMD_BODY OUT_NS --game-base USER_GAME.bin
    python3 tools/gigamac_down_special.py --acmd V22_ANIMCMD_BODY --pac V21_main.pac --model BODY_MODEL_C00 \
        --fireball MARIO_FIREBALL_C00 --out OUT/fighter/gigamac --game-base USER_GAME.bin --msc
    python3 tools/gigamac_dspecial_msc_test.py gigamac.mscsb --article OUT/.../platinum.mscsb \
        --acmd V22_ANIMCMD_BODY OUT/fighter/gigamac --main-pac V21_main.pac --game-base USER_GAME.bin
    python3 tools/gigamac_dspecial_preview.py OUT_DIR --msc gigamac.mscsb --fighter OUT/fighter/gigamac \
        --model BODY_MODEL_C00 --common-fx COMMON_FX/common.010d0000 --tag v24

### The pose: an upright float from his own motions (`tools/gigamac_down_special.py` `float_motion`)

v23's stand was his up taunt (AppealHiR, hunched: its spine 82 degrees off vertical at the breath) turned 60 degrees.
v24's is built bone by bone from three of his animations (`main.pac`, Little Mac's):

- The upper body (HipN, WaistN and up): J01AppealLwR frame 64 (upright, arms folded: the wait) blended to D04FinalEnd
  frame 30 (chest out, arms spread: the inhale) by a breath weight (smoothstep keys, peak 0.8: the full FinalEnd leans
  back too far). Each source turned about Y so its chest is 30 degrees off its facing toward the camera (`FRONT`: his
  Wait's is 33, so it faces the way he does, `front_angle` from the shoulder line) and pitched so its spine (HipN to
  NeckN) leans 6 degrees back at the wait and 14 at the inhale (`LEAN_IDLE / LEAN_BREATH`, `pitch_to`).
- The legs: A04FallAerial frame 8 (the aerial fall: knees bent, toes down), kept in model space whatever the hip does
  (the leg roots' rotations under each frame's hip: `inv(hip) x hip_fall x leg`), so they hang.
- The head tipped back 16 degrees about the shoulder line at the full breath; a bob of RotN +- 0.35 (model units, x
  its scale) every 32 frames.
- The breath: tapped, the wait to frame 9, in by 13, held to 18, out by 30 (the pull is stand frames 10 - 15); held, a
  slow build from 9 to the pull at 30, held to 40, out by 54. Frames 0 - 9 are the same in both (the switch at frame
  8 keeps the frame). TapL / HoldL are TapR / HoldR byte for byte: no turn of their own.

### Size, height, facing (`platinum.c`: `pl_place`, `pl_face`)

- **Scale 1.363** = his model scale 1.09 x 1.25 (`STAND_GROW`, chosen by eye in the close-up: clearly bigger than him,
  as the image's stand is beside Jotaro; v23's was drawn at the article's own 1.0): `PostureModule(0x2713, 1.363)`
  every frame it is placed (the op fighters' common code uses to set their model scale from fighter_param 0x1000011;
  PostureModuleF(7) reads it back).
- **Lift 9** over his floor (`PostureModule(3)` y = VAR_27 + 9): its lowest vertex is 2.4 - 3.2 model units under its
  origin as it bobs and breathes, so its boots are 4.4 - 5.6 over his floor; his knees in his Wait are 3.9 - 5.3 (x
  1.09). Its head is 42 - 43 over his floor (his 23: he crouches), inside the pull area (up to 52).
- **Place:** X as v23 (VAR_26: 14 ahead of him), Z -6 (behind him in depth: he is drawn over it, it never hides him).
- **Facing:** his slot's facing (0x0F000023 + 4 s) as it is made, set with `PostureModule(0, lr)` and turned with
  `PostureModule(2)` (update_rot_y_lr: an article's facing set in MSC doesn't turn its model by itself, the stairs'
  lesson in `cementoss_articles_msc.py`). Kept if he turns later, as his MSC keeps the pull area's (VAR_4). The game
  turns a model for the left facing (not a mirror), so facing left it shows its other side, as he does.
- **Its hit in its own frame:** bone 0 is now 9 up and x 1.363, and an object's hitbox offsets and sizes are x its
  posture scale (NoScale 0: the Mii Gunner flame pillar's shrink, `docs/miigunner-flame-pillar.md`), so the script's
  capsule is the world one divided out (`local()`): Y 11.005, Z -8.804 to 46.955, radius 19.076 = the MSC's area (24
  up, 12 behind to 64 ahead, radius 26: just under his feet, over the whole stand). The pull itself is unchanged.

### The wind (`STREAK`, `TAP_GUSTS` / `HOLD_GUSTS`, `gust_streaks`)

- **The effect:** common 0x100008D, PtcCommonAttackLine: straight thin lines (directional particles 8 x 20 and 3 x 18,
  life 6, emitted on 2 frames: it ends by itself), white additive cores over gray alpha-blended lines (their own colours
  0.23 / 0.38): wind or speed lines, no puffs or rings, and nothing to terminate. Chosen from the common and Little Mac
  banks with `fx_render`'s emitters: v23's PtcCommonMagicpotWind (0x10000B0) is a large mesh gust that moves out along
  its +Z (it blew away from the stand, and fills the area at size 3); the whirlwinds are rings; PtcCommonGenesisHold
  has inward lines but big flares and a blue ring; PtcCommonSlidingSmoke has smoke puffs; Little Mac's own
  AttackLine (0x3290011, no glint) is tinted red and blue; his StraightLine (0x3290001) never stops emitting (only a
  by-kind Terminate ends it). AttackLine's particles barely move (0.01 a frame), so the motion is made by the script:
- **Gusts:** each gust is 3 streaks on one line toward the stand's chest (`WIND_AIM`: 28 over his floor, at the stand),
  2 frames apart, each 11 nearer: the streak jumps in along its own line. A streak lies along its effect's +Z (its glint
  at the +Z end: the front), aimed with XRot / YRot (YRot 180 for the gusts ahead of it, 0 behind; XRot the pitch to the
  chest) so +Z points at the stand. Lengths vary (size 0.6 - 0.85 in the world), heights 10 - 42, starts 46 - 58 ahead
  and 32 - 36 behind, all inside the pull area.
- **Colours** (LAST_EFFECT_SET_COLOR, 0 - 255, multiplying the effect's own): white (255, 255, 255), light gray (200,
  200, 206), mid gray (140, 140, 148), by gust, so the streaks mix white and gray as asked; no purple (the purple summon
  flash at its chest on frame 0 stays, v23's purple wind and whirlwinds are gone).
- **When:** tapped, 8 gusts from frame 9 (after the hold is decided: the stand switches to its hold motion by frame 8 and
  its script carries on from there, so no tap gust is cut off) to 15, streaks 9 - 19 around the pull (10 - 15); held, 14
  gusts from frame 10 to 37 through the build-up and the pull (30 - 39), streaks 10 - 41, more often from 26. Both
  sides in each. 24 / 42 calls; at most 20 / 15 alive at once (8 frames each) out of the shared pool of 100.
- In the stand's frame like its hit: offsets and sizes divided by 1.363, Y less the lift (the summon flash too: at its
  chest, size 2 in the world as v23's).

### The stand's hair: black (`tools/gigamac_down_special.py` `HAIR_COLOUR`)

v23's was a flat dark purple (the palette's PURPLE_DARK). v24's is near-black, (30, 26, 36): a touch of the palette's
violet, not 0, so the hair still shows its shading (his own hair texture is flat too, (57, 64, 57), and gets its
relief from the hair's normal map, kept, the lighting and the specular). The same material and semi-transparency as
the rest of the stand (only `model.nut` changes). Seen in the preview's `_closeup`.

### The body game.bin base: the user's own (`tools/gigamac_acmd_base.py`, `--game-base`)

Since v24 the user edits his hitbox stats by hand in their own `game.bin` (lower damage / KBG on the smashes, tilts,
jab 3 and the dash attack; then AttackHi3 BKB 55 -> 65 and its first wait 2 -> 1, Attack13 angle 60 -> 70, KBG
100 -> 70, BKB 45 / 48 -> 65 / 68, AttackLw3 angle 45 -> 55). A rebuild from v14's / v19's `game.bin` would undo
them, so the two tools that write body scripts (`gigamac_neutral_special.py`: attackairn and the neutral special's
two; `gigamac_down_special.py`: the down special's four) take `--game-base GAME.bin`: that file is the `game.bin` they
start from (effect / sound / expression still from the folder), and each checks its output differs from the base
only in the scripts it writes (`gigamac_acmd_base.check_only`; `python3 tools/gigamac_acmd_base.py BASE OUT
motion.mtable` lists them). On the user's file (sha1 `d39f89488acc179184126a2f986a074dd5c46c81`: their edit with
v23's four down special scripts merged in) both tools write it back byte for byte: v24 changes no body script, so no
`game.bin` is shipped; keep your own. The jab / nair / neutral special / down special tests take `--game-base` too and
check the scripts as the base has them (the jab's damage and angle are read from attack13's Hitbox commands, not a
fixed 16 % / 60). The user's file is mod data: kept out of git.

### The fighter_param base: the user's own (air values)

v24 is tested on the user's `fighter_param.bin` (sha1 `b7034771`, kept out of git and not shipped: keep yours). It
differs from v17's (v17 - v23's) only in kind 0x49's air row: `jump_speed_x_max` 2.1 -> **1.58**,
`jump_aerial_speed_x_mul` 0.9 -> **0.44**, `air_accel_x_mul` 0.04 -> **0.02** (`air_accel_x_add` 0.01,
`air_speed_x_stable` 1.7, `air_brake_x` 0.015 unchanged). Every MSC test reads its params from it. What that changes:
- His MSC reads none of the three itself except `jump_speed_x_max` in the vanilla jump take-off (func_1318: the cap on
  the X he leaves the ground with). So any jump out of a run faster than about 1.98 (1.58 / 0.8) now leaves at 1.58
  (v23: 2.6 -> 2.1); "Momentum out of a fast run" above is updated.
- `air_accel_x_mul`: only frames with the game's air control (energy 2) on. The air run turns energy 2 off in its own
  frames (v6's ledge fix), so the air run's speed is unchanged; after it (a roll-off, the cap put back) the stick's
  drift grows half as fast (0.015 a frame net of `air_brake_x` instead of 0.035). The air run test's own copy of the
  value (`gigamac_airrun_msc_test.py` AIR_ACC_MUL) is 0.02 now, and with `--param` it prints the file's.
- The down special's slam keeps 0.6 of whatever X he has (param-free); the side special's / neutral special's air
  movement are their own energies (param-free).
- Assumed: the double jump's X (`jump_aerial_speed_x_mul` 0.44) is the game's own use of the value (no MSC of his reads
  it); nothing of his depended on the old 0.9.

### The walk: 25 % less delay, any special during it (`gigamac.c` `gm_walk_drate`, `gm_walk_locked`)

- The delays (motion frames 50 - 70 and 120 - 140, where he stands still between strides) play at rate 1.3333334
  instead of 1.0: their 20 motion frames in 15 game frames (25 % less). The animation, its frame numbers (lift-off 3 /
  73, plant 44 / 114) and the steps are unchanged (`main.pac` not shipped). The standstill between strides goes 29 ->
  24 game frames, a whole two-stride cycle 143 -> 133. `tools/gigamac_walk.py` DELAY_RATE (its check reads the value
  from the MSC).
- The walking shield stun (the plant's explosion on shields, `gm_bomb_stun`) 44 -> 39 frames, so he still arrives 4
  frames after a typical shield can act ("GigaMac v15").
- In a stride (v11: no attack, jump, shield, dodge, grab, turn, dash or stop until the plant) the specials are now
  allowed on every frame (func_43: neutral, side, up, down with the stand lockout, the Final Smash with a Smash Ball):
  the stride ends there (Walk's exit, no plant: no explosion; the armor and any explosion hitbox off).

### Neutral special: its effects cut when it is interrupted (`gigamac.c` `gm_ns_cut`)

No generic fighter code ends a status's effects, and the scripts' Terminate_Graphic_Effects only run if the motion
reaches them. Now any end of the startup (0x157) or the punch (0x15B) but its own (the startup into the punch, the
punch's end into Wait / Fall) ends every effect of the move at once by kind (EffectModule 0x2723 (id, 1, 1): Little
Mac's Straight 0x3290000 / 0x3290001 / 0x3290002, the shockwave cone 0x1000001, the wind 0x10000B0, the beam
0x1000070, the slash 0x1000092, the dash smoke and dust 0x1000009 / 0x100008C) and stops its sounds (SoundModule
0x2714: 0x82B001D, 0x82B001F, 0x82B0020). The hit's burst sound plays out; the quakes and rumble are one-shot.

### The neutral special's projectiles: the executable bug (`tools/gigamac_nspec_cave.py`, step 9)

The user: the line "doesn't eliminate projectiles on his body or from the hit". The cause, in the executable: v18 -
v23's cave tested the owner category with `lwz`, but the category is a BYTE (the attack container's / record's +0x1C:
the game's init 0x02C0EEB4 `stb r7, 0x1C(r3)`, the pair pass's copy 0x02C0FA68 `lbz` / 0x02C0FAA0 `stb`). A weapon's
word there is 0x01xxxxxx (the byte, then other data), never 1, so the projectile cases never matched in game; the
unit test laid the word out by hand as 1 and passed. v24 reads the byte: five `lwz` -> `lbz`, same addresses
(0x04C18064, 0x04C180CC, 0x04C18180, 0x04C1818C, 0x04C18210). The v18 section's claim that a body box with HitBits 0
meets projectiles on its own is corrected there ("they meet nothing unless the cave forces it").
- `gigamac_nspec_pass_test.py` (new) builds every container, node and record with the GAME's own constructor / init /
  node set-up and runs the real pair pass (only the team / hit-log / facing / shape tests and the list insert stubbed),
  in a heap filled with garbage: 0 failures on the new exe, 9 on v23's (the bug).
- `gigamac_nspec_cave_test.py`: the category now written as a byte with garbage after it (0 failures).
- **Known limits:** a weapon with its own clank handling can do its own thing when it loses (Mii Gunner's flame turns
  into its pillar; possibly some of Supamario's articles); thrown items (category 4) and Smash Run enemies are not
  removed (the cave matches fighters' weapons only).

### Crash Run: kept through a run's turn, rehit every 16 frames (`gigamac.c` `gm_cr_*`)

- Kept through TurnRun (0x8) and TurnRunBrake (0x9) out of it when it is on going in. It never starts there:
  `gm_dash_v` isn't updated in a turn, so the run's speed going in holds it through the turn; Run after the turn
  starts slow (v6's build-up) and it is off until he is past his walk speed again. The launch follows his facing (v21),
  which TurnRun flips on its first frames: a hit in the turn sends the way he is about to run.
- Rehit 16 (v18 - v23: 0, once a run): the hitbox's own per-target rehit within a status. A status change makes the
  hitbox again and the game forgets whom it hit (MSC can't read that), so a hitbox remade within 16 frames of its last
  connection waits until then (`gm_cr_since`, counted out of his hitlag as the hitbox's own rehit is). v21's "once it
  has connected, a status change in the same run puts the effect out again but not the hitbox" becomes "...not until
  16 frames after the connection". Its stats (v21's 2 %, 50 degrees, BKB 95, KBG 0) are unchanged; with the rehit a
  target in its 38-frame hitstun can be hit again by a run that keeps up with it.

### Side special: the guard point through the hold and throw (`gigamac.c` `gm_ss_*`, exe step 10c)

The guard point (shield group 2's three shapes) now stays on from the catch through the hold, the wind-up, the pause,
the slam and the release, until he can act: on the ground the frame after the release (below); in the air the
throw's end, or a landing after the release. Before v24 it went off at the catch (0x160's end).

What the executable does with a hit there (read, not guessed): a hit on a shield shape is two events. Event 0x10
(0x02E35794) asks his specializer's slot 42, where v15's guard cave records a group-2 hit for kind 0x49 in ANY status
(flag 0x21000010, the damage in float 6). Event 0x12 (0x02E35EE4, the shield damage) then asks slot 43. v15's slot 43
answers 0 (skip) only in 0x160 (the punch) and 0x15E (the leap); in any other status it falls through to Little Mac's
own slot 43 (0x02F0C538), which handles only his counter (0x155 with the flag: status 0x164) and returns 1 everywhere
else (0x02F0C9A0 `li r3, 1`). With 1 the game runs its shield damage: the hit's shield damage off his shield
(0x02E36050 - 0x02E3628C) and his status changed to GuardDamage (0x1E: 0x02E36328 `li r5, 0x1E; stw r5, 0x54(r31)`)
or, on a break, 0x59 (0x02E360B4). In the command throw (0x15F) that would end the throw and drop the victim, so the
MSC alone can't keep it on there: a third fighter's hit would break the hold. Step 10c
(`tools/gigamac_guard_hold_cave.py`, magic 'GMH1' at 0x04C177F0, code at 0x04C17800): v15's `bne s43_lm` (0x04C171B0)
becomes `bne hold`, and `hold` is `cmpwi r11, 0x15F; beq s43_st; b s43_lm`: in 0x15F with the flag on, 0 and the
handled bit as in the punch; anything else as before. So a third fighter's hit in the hold or throw does no shield
damage, no GuardDamage, and the throw goes on.

A hit on it gives him no hitstop in the hold (the punch / leap give him the attacker's): the victim's ThrownLw plays on
through his hitstop (it isn't stopped with him), so a hitstop would put his release after the victim's motion has
passed it. The attacker still gets the shield hitlag and pushback. The flag is cleared every frame.

### Side special: act out of the throw on the ground (`gigamac.c` `gm_ss_hold_act`)

- On the ground, from the frame after the release, he can do everything Wait allows: the term groups on and Wait's
  own action check (Wait's main func_38, its loop's func_39: jab, tilts, smashes, specials, jump, shield, dodges, grab,
  walk / dash / turn, squat, taunts). Not the vanilla Throw's func_41 as well: its landing check (func_55) would put
  him into a landing on the ground. Nothing pressed: the throw plays on (actionable) to its end, then Wait (87 frames,
  as before).
- The release frame: `gm_ss_ph` becomes -2 on it, set by the throw's phase code after this test, so the first frame
  he can act is release + 1. By then the game script's Throw_Applier (motion frame 17) has thrown the victim, and the
  quake / rumble have started (`gm_ss_quake_update` re-issues them in any status). The victim's launch is unchanged
  (script 0x26D untouched: Throw_Specifier 20 % / 280 / 95 / 50, Throw_Applier at 17). His effects (frames 8, 12, 14)
  and sounds (2, 13) are all before the release and one-shot; acting early skips only the expression's Slope_Full at
  frame 28. About 35 frames of end lag are gone on the ground (the release is on the throw's 52nd / 53rd frame of 87).
- Ground vs air: `global18 == 0` (his situation: on the ground) on each frame after the release. In the air the throw
  is unchanged (Fall at its end); landing after the release makes him actionable there.
- The guard point ends where he becomes actionable (release + 1 on the ground), so it never carries into the action he
  picks; in the air it lasts to the throw's end.

### The stand's safety net (`gigamac.c` `gm_pl_own*`, `platinum.c`)

The user: "Giga Mac Platinum doesn't appear on V23": opponents pulled, never stunned. The pull is his MSC's (so it
worked), the stun is only the stand's game script's hit: the stand (weapon kind 0x1A9) isn't running in their game.
The cause isn't known yet (the spawn path and the 0x1A9 tables are unchanged here, to be fixed on their own). Until
then:
- The stand writes 3 into his VAR_28 (0x0F000340 + 8 x slot + 4) on the frame it finds him and sets its motion
  (cleared to 0 when he makes it).
- With no report by its hit frame (10 tapped, 30 held, he still in 0x155) he makes its hit himself: the stand's
  capsule in his own frame (14 ahead of him, the world numbers of its script's hit: 24 up, 12 behind to 64 ahead,
  radius 26), 2 %, 361, BKB 10, id 4 (gm_dl_box), removed 2 frames later. HitstunMul / Hitbox_KB_Limit aren't in the
  MSC hitbox, so on the frame after the hit every target in hitstun (slot variable 0x0F000058 + 8 s) gets 28 frames
  (the script's 10 x 0.4 + 24).
- The caveat: the held move's hit frame (30) is his ground move's last, so the change to Wait would clear his own hit
  the frame it is made. Chosen: with no report he stays in 0x155 until the hit is removed (hit frame + 2: 2 more
  frames of lag in that case only); with the report the move ends as in v23.
- No double hit: with the report he makes nothing (the stand's hit only).

### The stand's owner search without the KIND read, and what the game will show (`platinum.c` `pl_find_owner`)

The user confirms the stand "never appeared at all". The request is made (his MSC's ArticleModule(0x2710, 4) runs:
the pull works), so two causes remain, about even: (a) no stand object is made, or the game removes it before its MSC
runs; (b) the stand runs but its owner search fails (v23's search needed his slot's KIND, read from the slot block
0x0F0000A0 + 8 x (s + 3) + 5, to be 0x49: if that read doesn't give 0x49 in game, the stand hid itself and removed
itself 10 frames later). Which one is not known. v24 fixes (b) and shows which it was:
- **The search by a code alone.** He writes 73.0 into his VAR_24 (v23: 1.0) and 7349.0 into his VAR_29 (new) as he
  makes it (`gm_pl_spawn`); the stand takes the nearest slot whose SLOTn_SHARED_0 is 73 +- 0.25 and SLOTn_SHARED_5 7349
  +- 0.25, with no KIND test, and clears both. Nothing else of his reads VAR_24 or VAR_29. Cementoss's codes in the same
  variable are type + 256 x seq with types 1 - 5 (`fighters/cementoss/weapons/cemball.c` `cm_take`): never 73. Other
  fighters keep any float in their own VAR_24 (Mewtwo's ball angle in degrees, Greninja's clone X, Sephiroth's runs),
  so 73 alone could match one of them; the check in VAR_29 makes that need both at once. The KO test after it found
  him is his status only (0xB1 / 0xB2): v23's "gone when his slot's kind isn't 0x49" would have removed it the frame it
  found him with the same bad read; if he leaves the match the stand still ends with its motion (40 / 64 frames).
- **Seen from its first frame.** Before the search, on its first frame, the stand is shown where the game makes it
  (his hand) in TapR's first pose, held (motion 0, frame 0, rate 0). Found (the normal case, the same frame): it does
  everything as designed (scale, lift, facing, wind, hair: TapR / TapL from frame 0 at rate 1). Not found: it stays
  so, still and seen, 120 frames (about 2 s; v23: 10 frames, hidden), then removes itself.

What the user will see in game with v24 (ground down special, e.g. in Training):
- **The stand plays normally** (upright, wind, the pull's stun from its hit): fixed; the cause was (b), the KIND read.
- **A still, see-through purple Giga Mac at his hand for about 2 s, no wind:** the stand runs but still can't find
  him: the shared variables don't reach it as expected (report this; the safety net gives the pull its stun meanwhile).
- **Nothing at all** (the pull and, from the safety net, the stun still happen): (a): no stand object, or one removed
  natively before its MSC ran: the article's tables / spawn path in the executable (left as v23's here, for the fix
  being prepared separately).

### His face animates (`tools/gigamac_face.py`, `model/body/c00` and `l00`)

The user: "Can you also fix Giga Mac's face not animating in-game?": his eyes never blinked and his face didn't change
on attacks or hits. The cause: his face is driven only by `material_anime_eye.pac` (the eyes' UV: where they look) and
`material_anime_eyelid.pac` (which of his 8 face meshes shows: FaceN with an eye piece openblink / Blink / Halfblink1 /
Halfblink2, or the whole faces TalkA / TalkB / TalkC). v3's `gigamac_build.py` renamed his motions FitLittlemacGBody*
-> FitLittlemacBody* (kind 0x49 plays Little Mac's motion table) but copied vanilla littlemacg's two face pacs as they
were: their entries are FitLittlemacGBody*, so none of his 319 motions found its entry and only the static
`default.mta` (FaceN + openblink, the eyes centred) ever played. v3 shipped them, v4 - v23 never touched them.

`tools/gigamac_face.py` builds both pacs from the vanilla littlemacg and littlemac ones (no game data in the repo;
`gigamac_build.py`'s folder step now runs it on the motions it builds; v24's were built on v24's motion packs):
- His own entries (the 95 / 94 motions vanilla Giga Mac had: the specials, attacks, appeals...) renamed to his motion
  names, the list's shared entries written out under each motion's name (the list ships empty).
- **Blinking:** the idle face (`default.mta`) is Little Mac's 601-frame loop (5 blinks) on Giga Mac's meshes, and
  the one static entry Little Mac leaves to it (Wait1) dropped, so he blinks while idle as Little Mac does.
- **The motions vanilla Giga Mac never had** (107 eye / 105 eyelid entries: damage, knockdown, capture, ledge, items,
  entry and results: vanilla Giga Mac was only Little Mac's Final Smash) get Little Mac's entries mapped onto his
  meshes: Little Mac's eye movement on his two eye materials (its height x 0.4, the ratio measured on the 74 motions
  both have), Little Mac's expressions onto his existing faces: hurt (Ouch / HeavyOuch / HeavyAttack) -> TalkC,
  shouting (VoiceA / HeavyAttack2 / Hot / DamageFlyFront / Final) -> TalkA, down / captured / dizzy -> TalkB, the rest FaceN
  with the matching eye piece. **Approximations, no new art:** Giga Mac has no pained or wincing face of his own, so
  damage faces reuse his three existing open-mouth faces.
- The results screen's face (`display.mta`): FaceN + openblink; vanilla littlemacg's hides all 8 face meshes (a
  faceless head; port_check F4's reading).
- **Motions the mod changed in length:** an entry exactly as long as the vanilla motion it was made for, whose motion
  in his packs now has another length, is stretched to it: the eyelid's WalkFast 101 -> 141 and WalkMiddle 121 -> 141
  (v8's walk), and both pacs' SpecialAirLw 62 -> 27 and SpecialLwHit 62 -> 40 (v23's down special motions: vanilla
  Giga Mac's faces for the old moves there, kept as approximations). Entries of another length than their motion (a
  loop or a hold: a third of vanilla Little Mac's own) are kept: WalkSlow's eyelid loop (248 against 241 / 141), the
  side special throw's (30, vanilla motion 3, now 45), JumpSquat (none: the default). AppealLwR and the aerials have
  their vanilla lengths (v14 / v23 changed their content, not their length): kept.
- Shipped in c00 and its low model l00 (the same two files).

Checked offline (`tools/gigamac_face_check.py MODEL_DIR MOTION_PACS`): the current install (v4's model, v3's pacs,
v23's motions) fails 6 checks (N1 names in both pacs: 0 of his 319 motions; N2 the lists; B1 no idle blink; C1 the
faceless display), v24's 0 (202 eye / 199 eyelid entries, all his motions; every eyelid frame exactly one face, FaceN
with exactly one eye piece; every mesh, material and texture in his model). `port_check` F5 face-names (new) is an
ERROR for any fighter whose face pac names none of its motions: on v3 - v23 it fires, with v24 it doesn't. Not
confirmed in the emulator or in game (the eye height ratio and the expression mapping are read from the data).

### Preview (`tools/gigamac_dspecial_preview.py --tag v24`)

The stand drawn at its scale, lift and facing; its effect scripts drawn with `fx_render` (`StandFx`: the nspecial
preview's Bank / Fx / fx_parts path, each call on its bone 0, colour applied, the hold's script from the switch frame).
`GigaMac_v24_dspecial_preview.mp4` and stills `_stand`, `_tap_pull`, `_hold_pull`, `_slam_fall`, `_slam_landing` as v23,
and new:
- `_closeup`: him (Wait) and the stand from the game camera facing right and left, at frame 8 (the wait) and the held
  pull's frame 33 (the inhale and the wind); the hair near-black.
- `_wind_inward`: the hold's build-up at stand frames 22 / 24 / 26: the gust from ahead, low, and the one from above
  jumping 11 in each 2 frames.
- `_wind_diff`: the pull frames at the main views' (game camera) distance with and without the effects and their
  difference: tap frame 11, 1838 pixels changed by more than 24 (0.5 % of the frame) and the hold's frame 33, 2635
  (0.7 %), each about +127 brighter: plainly visible (v21's beam was the barely visible one).

### Tests

All with the final `gigamac.mscsb` (e2627e46) and the user's `fighter_param.bin` (b7034771) as `--param`:
- `gigamac_specials_msc_test.py`: 112 checks, 0 failures (v23's MSC fails the new ones). New: the guard point on from
  the catch through the throw (high and low catch), off at release + 1 on the ground; no hitstop from guard hits in
  the hold (the same release frame as with no hit); each action of the act-out (jab, the three tilts, the three
  smashes, the four specials, jump, shield, grab, dash, walk) comes out at release + 1 and nothing when pressed on the
  release frame or the slam's; nothing pressed: 87 frames then Wait; a held neutral special comes out at release + 1;
  the release before any action; 5 quakes as before; the air throw unchanged (87 frames, Fall).
- `gigamac_dspecial_msc_test.py`: 193 checks, 0 failures, on v14's / v23's base and on the user's (`--game-base`).
  New: the stand's report (VAR_28 = 3 when it finds him; none with no owner); his code 73 / check 7349; the stand
  finds him by them whatever his slot's KIND reads (0x49, 0x29, 0x3, 0, 0x48), and not with v23's code 1, 73 without
  the check, the check alone or 73.4; with no owner shown from frame 1 in TapR's first pose held (rate 0), never
  hidden, not placed, removed on frame 121; found: the same frame shown, then TapR from frame 0 at rate 1 as before.
- `gigamac_platinum_hit_test.py` (new): 0 failures (14 checks; v23's MSC: 6 failures): with no report his own hit on
  the stand's frame (id 4, its capsule, 2 %, 361, BKB 10), removed 2 frames later, the targets' 28 frames of stun;
  with the report nothing of his own; the held move with no report ends at its hit + 2, with it as before; the tap the
  same either way.
- On the user's game.bin (d39f8948): `gigamac_neutral_special.py` and `gigamac_down_special.py` write it back byte for
  byte (no script differs); jab 16 (Jab 3's 9 % at angle 70: the user's), nair 35, neutral special 172, down special
  193 checks, 0 failures.
- The rest: walk 35, bomb 215, solid 38, airrun 121, dash 50, tread 20, neutral special 172, nair 35, jab 16 checks, 0
  failures; `gigamac_walk.py check` 0 failed (DELAY_RATE read from the MSC); `msc_stack_check.py`: gigamac 0 of 2645
  scripts with stack problems (globals 126 / 128), platinum 0 of 69.
- The face: `gigamac_face_check.py` 0 failures on v24's install (6 on the current one); `--no-retime` gives the
  diagnosis's pacs byte for byte.
- The executable (ef77337a, built three times from the base byte for byte; against v23 it differs in the 10 words and
  the file's CRCs only): `gigamac_nspec_pass_test.py` (new) 0 failures (v23's exe: 9); `gigamac_nspec_cave_test.py` 0;
  `gigamac_guard_hold_cave_test.py` (new) 14 checks, 0 failures; `gigamac_guard_cave_test.py` 0 (it knows step 10c's
  word); `gigamac_dspec_cave_test.py` 33 checks, 0 failures; `weapon_expand_append.py test`: 375 checks, the same 23
  known failures as v23 (kinds and checks step 10a doesn't touch).
- Rebuilt from the commit: `gigamac.mscsb` e2627e46 and `platinum.mscsb` 799141a9 byte for byte; the stand's
  `main.pac`, model, game and effect the same from a fresh run of the tool; the face pacs from `gigamac_face.py`.
- `port_check.py` over v3 - v23 (CSS icons v2 after v7), the user's two files, then v24: 0 errors, 17 warnings, 9 notes
  (v3 - v23 alone: the same, plus the new F5 face-names's 4 errors: c00 / l00, eye / eyelid).
- No new ACMD command or variable (Sm4shCommand not rebuilt); no new script or motion slot (`ModAnimNames.txt`
  unchanged).

### Not confirmed in game (v24)

- The guard point in the hold (step 10c) and the byte fix (step 9): tested in unicorn on the executable only.
- Why the stand didn't appear in the user's v23 game: (a) or (b) above, not known. v24's search fixes (b); what the game
  shows tells which ("What the user will see in game"). The safety net gives the pull its stun either way; the stand's
  look, wind and summon flash still need the stand itself.
- The stand's first-frame pose (shown before the search): where the game makes the article (his hand, the fireball
  base's spawn point) is assumed, not drawn in the preview (which places the found stand).
- The scale op on an article: `PostureModule(0x2713)` is the one fighters' common MSC uses for their model scale; that
  the stand's hit and effects grow with it (their numbers are divided by it) is how the flame pillar's shrink behaves,
  not tested on this article. If they don't, the hit is 0.73 x the area (the pull, the MSC's, is unchanged) and the
  wind sits 0.73 x as far out.
- The tap-to-hold switch (MotionModule with the current frame): that the hold's effect script carries on from that frame
  (not replaying its earlier calls: the summon flash again) is assumed, as in v23.
- The wind's look in game: AttackLine has a small round glint ahead of its front (its own flare emitter, 3 frames);
  drawn from the particle data, not compared with the game.
- The act-out: in the MSC simulator; whether the victim's launch can be cancelled by an action on the very next frame
  (it is thrown on the release frame itself, by the game script) is assumed from the script's order.
- The fighter_param's 0.44 double-jump X multiplier is the game's own use of the value; nothing of his MSC reads it.

### Package

`GigaMac_v24.zip` (sha1 fcb2fa8f0d67779f00eed8a46a99769287a483fa), installed over v23 and the user's own `game.bin` / `fighter_param.bin`
(neither shipped): `GigaMac_v24/README.txt`, `INSTALL_TO_code/cross_f.rpx` (d23e83f5c29906284849831527ecbdb23bd77acd: steps
1 - 11, v24's ef77337a with exe step 11, status_trail v2, on top, so only the newest exe ships),
and in `INSTALL_TO_data/fighter/gigamac/`: `script/msc/gigamac.mscsb` (e2627e46536ed163d64b8c5827c2bbeb37570805), `model/body/c00/` and `l00/`
`material_anime_eye.pac` (da1fadc9a748b01bd65a351361da456171a31c28) and `material_anime_eyelid.pac`
(2e2d6b5ee27e4a3145e19847909039bc93161e19),
`model/platinum/c00/model.nut` (d9e4a9d61b1e0df3909b773ea4b471efa8acbdaf), `motion/platinum/main.pac`
(80fed2b31e93dd8e231c9450e9a2c3b1901a6fd9), `script/animcmd/weapon/platinum/game.bin`
(97d3f8b03872f1af65eda19a11e8a358eec6f9a5), `effect.bin` (c5fec7ccac2af921dee5f764c02fc8048eb8dc74),
`script/msc/platinum/platinum.mscsb` (799141a92849f6ed1f82cb383fa47497c73d0dc9). Kept: v23's body ACMD effect / sound /
expression, `motion/body/main.pac` and the stand's other files, v14's vl, CSS icons v2, v1's littlemacg.

## GigaMac v25: the stand unstretched; the down special's timings, reach, wind, stun and landing; the hold's window; the walk push height; the eyes; the explosion charge's look

The user's v24 report and requests (relayed): the stand had "parts of its body stretched to the center of the stage";
"change the effect on Giga Mac Platinum to a gust of wind pulling towards him inwards" (white / gray); the tap's range
further, its pull "slightly over 2x", "the pull happen on frame 26 for the tap version" ("too little startup for both
Giga Mac and Giga Mac Platinum"); the hold: Giga Mac actionable early, the pull later, the stand staying out after it;
"Opponents pulled in by down special in tumble are knocked back rather than pulled in a weak hurt state"; "slightly
more stun than Giga Mac's recovery from doing the move but not enough to combo off of"; the slam's landing to "hit the
entire floor he's standing on regardless of distance, it should just not hit platforms or other ground he is not
landing on"; the walk push "slightly shorter because it's reaching platforms above him"; no grab and no shield in the
hold "until after the pull starts"; "Giga Mac's eyes never open" / "Only his eyes are wrong, the mouth changes fine";
"a growing effect like steam ... and a slight gradual tint change as his explosion charges more. There should be no
effect or tint until after a few seconds", then "Make the charge effects begin after 6s".

### The stretch: an article never poses a fighter model's extra bones (`tools/article_skin.py`, port_check A1)

The stand is his body model (`model/platinum/c00`) on an article. A fighter's frame poses every bone of its model:
main.pac, the part packs (lhand / rhand.pac: the fingers), the swing (model.sb) and the HLP helper bones (elbow / knee /
shoulder / bust correctives the fighter computes). An article plays only its own motion folder's main.pac (the weapon
templates call the motion updates 0x02C5C2BC / 0x02C5D2B4 / 0x02C5D464 / 0x02C5C4C8, never the swing or the helpers),
so a vertex on a bone none of its 4 motions keys is drawn with that bone's matrix at the origin: stretched toward the
stage's centre. v24's stand: 2411 skinned vertex influences on 25 such bones (HLP_L/RSakotsuJb 228 / 212, HLP_BustJb
210, HLP_R/LComaneciJb 156 / 145, HLP_L/RSholJb 115, HLP_L/RKneeJb 85, HLP_L/RElbowJb 67, and both hands' FingerBaseN /
Index1-3N / Thumb1-3N: 463 a hand). The same bug as Greninja's clones v8.

The fix (`tools/gigamac_down_special.py`, new `--hands`: his `motion/body` lhand / rhand.pac, v3's): the fingers are
keyed in every stand motion from his own hand poses, blended as the upper body is (`float_motion`); the helper bones'
vertices are rebound to their nearest keyed ancestor (`article_skin.rebind`: exact while the helper would sit at its
bind offset). `model.nud` 6e2d0b6a, `main.pac` 43a31a55. `model.sb` is v23's 12-byte empty form (count 0, no entries:
its model has no swing bones on drawn vertices), unchanged and loading in game in v23 / v24.

`tools/article_skin.py` (new) holds the check and the fixes for both fighters (`gekkouga_build.py` now imports
`rebind` / `unswing_sb` / `posed_bones` from it). `port_check.py` A1 article-skin (new): every installed
`model/<article>/cNN` with a `motion/<article>/main.pac`: ERROR for vertices on bones no motion keys, NaN / zero-scale
tracks, a count-0 model.sb that still has entries; NOTE for vertices on unkeyed swing bones; INFO when clean. Bug
catalogue row in `docs/ultimate-port-guide.md`. The rule over the other fighters' latest packages in the scratchpad:
Hero (`brave_full`) and Sephiroth (`edge_rebuild`): no article with a fighter skeleton, nothing flagged. Greninja: the
only clone install in the scratchpad is an old full build (11-23, before clones v9): 8 ERRORs (c00 - c07: 470 vertices
on HLP_R/LLegA1N, HLP_R/LElbowJb) and a NOTE (swing SWG_LLegB_01 / Lwater01 / RLegB_01 / Rwater01); his current clones
packages (v9 and later fixes) were not in the scratchpad to check.

### The down special (`gigamac.c` `gm_pl_*`, `gm_dl_*`; `platinum.c`; the stand's scripts)

| | v24 | v25 |
|---|---|---|
| Tap: the stand's hit and the pull's first frame | 10 / 11 | 26 / 26 (the stand's ACMD FRAME 26: the stand made on his frame 1, its frame N = his move frame N) |
| Tap: actionable | 31 | 47 (his stance, SpecialLw frames 16 - 20, held at 0.25 a frame to the hit, motion frame 20 at it; then 2.25: Wait asked on 46) |
| Tap: reach (`gm_pl_z1`) | 64 ahead of the stand | 96 |
| Tap: the pull (`gm_pl_tap_d` / `_n`) | 14 over 6 frames | 30 over 8 (frames 26 - 33) |
| Hold: hit / pull | 30 / 31 - 40 | 58 / 58 - 67 (10 frames to the point) |
| Hold: actionable | after the hit | 31 (his own animation as before) |
| Hold: the stand out | to 64 | to 156: 90 frames (1.5 s) after the pull |
| Stun (both) | 28 | 21 (10 x 0.4 + HitstunMul -17) |
| A pulled fighter faces | him | the stand (SLOT_FACE every pull frame) |
| Targets in hitstun / tumble | DamageFly written (0x47) | no status write |

The stun: the tap's hit on 26 (DisableHitlag), the target actionable on 48 against his 47; his fastest hit, the up
special's (FRAME 3: his frame 49), cannot land first: "slightly more stun than his recovery, not a combo". The hold
uses the same 21.

The tumble bug: v23 / v24 wrote DamageFly on the first pull frame for targets in hitstun or tumble. Entering DamageFly
starts the damage kinetic from the fighter's damage speed, still the earlier launch's (the stand's Hitbox_Hold 2 only
zeroes its own hit's speed, and lands after the write), and status_trail v2 (exe step 11) no longer turns the hit's own
reaction into a written status: they flew off at the old speed. Now no status of ours on anyone: every target takes
the stand's hit alone (knockback 10: the weak flinch, Damage 0x45 / 0x46; its launch 0; 21 frames) and the same pull.
This supersedes v23's "sent flying" line for targets already in tumble.

The safety net (v24's own hit when the stand never reports) is the tap's alone: the stand is confirmed in game (the
user: "The hitbox works for tap/hold and it pulls/stuns opponents") and the hold's hit, on 58, comes after he can act.

The wind (`gigamac_down_special.py` `TAP_GUSTS` / `HOLD_GUSTS`, `gust_calls`): v24's thin AttackLine streaks are gone;
gusts of the common PtcCommonMagicpotWind (0x10000B0: its rings travel along the effect's +Z about 30 x its size in
their 24 frames) set out ahead of and behind the stand, aimed at its chest (28 over his floor), sized so the rings end
there: they blow in. White / light gray / mid gray (255 / 200,200,206 / 140,140,148, LAST_EFFECT_SET_COLOR) in turn.
From the stand's frame 9 (after the tap / hold decision) to the hit: 8 tap gusts, 17 hold gusts. The breath build-up
of the stand's pose follows the new hit frames (16 frames tapped, 48 held). The stand's inhale sound moves with the
hit (`sound.bin`).

### The hold's window: no grab, no shield until the pull (`gigamac.c` `gm_hold_blocked`)

While a held stand is out and found (his VAR_25 2, VAR_0 > 0, VAR_28 3) and before its pull (VAR_0 under 58): his
grabs (Catch 0x35, CatchDash 0x37, CatchTurn 0x39: standing, dash, pivot and shield grabs, all through func_16) do
nothing (the input is dropped, the status kept; in a shield the shield stays up), and func_49 (every ground status's
shield check) doesn't take the shield (held through, it comes up on the first allowed frame). Spot dodge, rolls (0x1F -
0x21), the air dodge (0x22) and the side special (0x153) stay usable: the flags `gm_hold_block_escape` /
`_airdodge` / `_ss` (0) would block them too. The stand gone (KO, removed, never found: `platinum.c` `pl_remove` now
writes his VAR_28 0) ends the window; the tap never blocks.

### The slam's landing: the whole floor he lands on (`gigamac.c` `gm_dl_land`, `gm_dl_same_floor`)

Every opponent standing (situation 0, not at the ledge) on the floor he lands on, at any distance, gets its own box on
the landing frame (radius 7, 7 over its feet, 2 frames; 6 %, 120 degrees with FacingRestrict 3 ahead / 4 behind:
toward him; Ground/Air 1). A normal hitbox of his: hitlag, effects; intangibility, invincibility and shields as any hit
(a shield takes it, 6 % of shield). "The same floor": walked from his feet to the opponent in 6-unit steps, a stage
line test (`tools/line_test_cave.py`) down through each step (6 over the last floor height to 10 under) must meet a
floor (normal Y >= 0.6), and the floor under the opponent must be within 3 of its feet: a gap, a wall, a platform over
or under it, or other ground ends the walk. v23's two flat boxes (26 either side) are gone.

### The walk push height (`gigamac.c` `gm_sl_h`): 30 -> 18

The push / walling (`gm_solid_update`, the MSC's, not the game's own push) tested others' feet up to 30 over his floor
(v15 - v24; his height 28.75 x 1.09 = 31.3), which took fighters standing on the common stages' platforms: Lylat
Cruise's side platforms 21.1, Kalos' sword hilts 23.9, Battlefield 24.1, Duck Hunt's dog 24.6, Kalos / Dream Land /
Pokemon Stadium 2 / Duck Hunt's bush 26.8 - 27.3 (their .lvd floors). 18 is 3 under the lowest: anyone on his floor
(standing, crouching, short) still has its feet at his; only a fighter in the air 18 - 30 over his floor now passes.

### The eyes (`tools/gigamac_face.py` `EYE_U` / `EYE_V`, `gigamac_face_check.py` E1)

The eye material's first texture (0x40330004) is the iris (dark RGB, a round alpha: centre at uv 0.467, 0.492, radius
0.121); its second (0x40330005) is the opening's mask (an almond, mesh u 0.20 - 0.86, v 0.32 - 0.58). The eye
animation (NU_colorSamplerUV: scale, offset) slides the iris inside the opening. v24 retargeted Little Mac's entries
for the motions vanilla littlemacg never had (damage, down, capture, ledge, Ottotto, FuraFura, thrown, entry / results)
with their scale (1.333 - 1.538 on his pained faces) and offsets (0.41 aside) as they were: on 754 frames of 52
entries the iris centre fell outside his opening (no pupil: blank, "closed" eyes). Every one of vanilla littlemacg's
own 3679 frames has scale 1. v25: scale 1, the offsets clamped to his own entries' ranges (u -0.247 - 0.19, v -0.034 -
0.091). E1 (new): FAIL any eye UV frame whose iris centre is outside the opening. v24's pacs: 102 failures; v25's: 0.
`material_anime_eye.pac` ff6370a7 (c00 = l00); the eyelid pac is unchanged (2e2d6b5e).

The caveat: his common motions (Wait1, walk, attacks) use vanilla littlemacg's own eye / eyelid data, the same as the
vanilla fighter, and the vis tracks are vanilla's. If his eyes still look closed while idle in game, the cause is not
in these pacs: candidates are the shader (the sclera drawn where the iris alpha is 0 is assumed), v4's model (its
LmIntro_Eye mesh shares the eye material hash 0xc8f3ffd2) or the art itself (narrow dark slits). An idle screenshot
tells.

### The explosion charge's look (`gigamac.c` `gm_bomb_fx_*`)

Read from `gm_bomb_t` alone (a reset drops it at once):
- nothing up to 360 frames (6 s) of charge; then p = (t - 360) / (1200 - 360), 0 -> 1 at the full charge (20 s);
- steam: the common bank's PtcCommonSteam (0x10000CD: one emitter, 13 frames of emission, puffs rising about 13 units
  over a 34-frame life; the looping Steam1 - 3, 0x10000F3 - F5, would need handles kept), one puff every 24 -> 8 frames
  at size 0.35 -> 1.0, white with a faint warmth (255, 248, 240), in turn off his back, shoulders and head (bone 0 with
  offsets: a body bone's frame tipped the steam sideways); at most about 6 alive. Stopped by kind (0, 0: the puffs out
  play out) when the charge drops under 360 (an explosion, a jump); killed (1, 1) on `gm_bomb_clear` (KO, respawn,
  ledge grab);
- tint: ColorBlendModule 0x2711 (Greninja's clones' overlay op), warm red (255, 70, 40), alpha 0 -> 72 (28 %), set
  every frame; its priority left at the game's (no 0x271A) so a hit / charge flash shows over it; off with
  (0, 0, 0, 0) + 0x2713, once.

Preview: `tools/gigamac_charge_preview.py` (new; his compiled MSC's calls, the puffs drawn by `fx_render.py` on his Wait1
pose, the tint as lit x (1 - a) + rgb x a), stills at 360 / 400 / 780 / 1200: nothing; tint 1.3 %, 2 puffs; 14 %, 3
puffs; 28 %, 6 puffs.

### Tests

All on `gigamac.mscsb` f9fa2083 (rebuilt from the commit byte for byte; `platinum.mscsb` 29313f62 likewise):
- `gigamac_dspecial_msc_test.py`: 217 checks, 0 failures (MSC-only 89). New / changed: G1 the tap's Wait on 46 (stance
  motion frame 20.25 at the hit), the hold's on 30; G2 the tap's pull 26 - 33, 30 in all; G3 the hold's 58 - 67; G7
  pulled fighters face the stand; G8 no status writes; G10 the hold's window (grab and shield statuses blocked from his
  actionable frame to the pull, the dodges / side special not, func_16 / func_49 use it, the stand gone ends it, the tap
  never blocks); G11 walk / jump / shield after the window, still pulled; A4 the landing on a stage of floor segments
  (far ahead 180 / behind 150 hit; a platform at 24.1, an island past a gap, the air, the ledge: not; facing left; a
  platform landing hits only who is on it; a slope; nothing in the startup); P1 the stand removed on 56 / 156 and its
  report cleared; S1 the hit frames, z1 and HitstunMul -17; S2 the inhale.
- `gigamac_bomb_msc_test.py`: 228 checks, 0 failures. New: the charge look (nothing to 360; the tint's alpha rising to
  72, warm red, no 0x271A; puff gaps 24 -> 8 and sizes 0.35 -> 1.0; the 4 spots on bone 0; at most 6 alive; a jump
  stops the steam and the tint once; a rebuilt charge shows nothing until 360; the explosion stops it; a KO kills it).
- `gigamac_platinum_hit_test.py`: 11 checks, 0 failures (v25: the tap's fallback hit on 26, Z to 110, hitstun 20 the
  frame after; the hold none).
- `gigamac_solid_msc_test.py` 47; specials 112, walk 35, airrun 121, dash 50, tread 20, nair 35 checks, 0 failures;
  on the user's game.bin (`--game-base`): neutral special 172, jab 16, 0 failures (on v14's base alone their N7 / J5
  compare with v14's scripts and flag the user's own edits, as in v24).
- `msc_stack_check.py`: gigamac 0 of 2670 scripts (globals 127 / 128), platinum 0 of 69.
- On the user's game.bin (d39f8948): `gigamac_down_special.py --game-base` writes it back byte for byte (no body
  script differs; not shipped).
- `gigamac_face_check.py`: v25's pacs 0 failures (v24's: 102, all E1).
- `article_skin.py`: v24's stand 2411 unkeyed influences; v25's 0.
- `port_check.py` over v3 - v23 (CSS icons v2 after v7), the user's two files, v24: 1 error (the new A1 on v24's
  stand); then v25: 0 errors, 17 warnings (the same as v24's), A1 INFO.
- No new ACMD command (Sm4shCommand not rebuilt); no new script or motion slot (`ModAnimNames.txt` unchanged).

### Not confirmed in game (v25)

- The stand's first frame (made on his frame 1, its FRAME N on his move frame N, as measured for v18) and the
  actionable frames: the simulator's convention; a frame either way in game is possible.
- The eyes in Wait (above).
- The charge look: the puffs drawn from the effect data, not compared with the game; the 0x2711 overlay against the
  game's own flashes (priority untouched) is assumed from Greninja's clones' use.
- The hold's window in game (the MSC simulator only).

### Package

`GigaMac_v25.zip` (sha1 d585f3a1266464aaa6f01a6557e5e3c39f4ee184), installed over v24 and the user's own `game.bin` /
`fighter_param.bin` (neither shipped; no new executable): `GigaMac_v25/README.txt` and in
`INSTALL_TO_data/fighter/gigamac/`: `script/msc/gigamac.mscsb` (f9fa2083712aa5b3c58d0ad0bb27bed0035b8fad),
`model/body/c00/` and `l00/material_anime_eye.pac` (ff6370a7f200af9b2d27e2247d69fd59282ab454),
`model/platinum/c00/model.nud` (6e2d0b6a842d6bdfe43903871d0141090459a9a8), `motion/platinum/main.pac`
(43a31a5579ab0137bb6a78d529903f1db8e1e103), `script/animcmd/weapon/platinum/game.bin`
(c231cb222e4a23864e3dd06ce8062b919d561002), `effect.bin` (c3af2498b9cad63d58f21666d06adad4288079f5), `sound.bin`
(59cd64526abd87188373e30139742036f208e235), `script/msc/platinum/platinum.mscsb`
(29313f629d5784d0f5dcc0810ff47a7e374e440d). Kept: v24's exe, eyelid pacs and the stand's `model.nut`; v23's other
stand files and body scripts; v14's vl; CSS icons v2; v1's littlemacg.

## GigaMac v26: the stand's wind made by its MSC and spanning the hitbox; the white of his eyes

The user's v25 reports (relayed): "Held down special's pull effect sometimes doesn't happen and seems smaller than the
pull hitbox"; the eyes "still aren't fixed in v25" ("Giga Mac's eyes never open", "Only his eyes are wrong, the mouth
changes fine": the face meshes switch, the eyes always look shut, at idle too).

### The wind: by the stand's MSC, through the pull, over the whole area (`tools/gigamac_down_special.py`, `weapons/platinum.c`)

Why the held gusts could be missing (read offline, not confirmed in game): v25's were in `PlatinumHoldR`'s effect script
(frames 9 - 57), a motion the stand only switches to mid-move (`pl_frame`: TapR -> HoldR on the frame his VAR_25 reads
2, `MotionModule(0x1, mot, frame, 1)`). A motion change binds the new game / expression scripts at once and the
effect / sound ones in the motion module's late update, frame-synced with the change's flags (docs/native-notes.md
"First test: still Kirby's effects": "continue" skips the earlier events, a fresh start runs them); v25's design
assumed the effect script "carries on" from the switch frame, which is not what the game does, and how the late bind
and its sync behave on an article was never seen. Everything else on the path was read and ruled out: the stand's
requests aren't refused (Graphic_Effect's +0x9F switch is set only by the fighter update, `0x02E26338` / `0x02E263F8`
-> `0x02C31604`), the neutral special's cut (`gm_ns_cut`, `EffectModule(0x2723, 0x10000B0, 1, 1)` on him) only matches
his own module's owner key (`0x02005AF0`: key `+0x10` masked `0x01003FFF`), the 4 scripts all exist, and one-shot
requests aren't hidden by visibility. And it was smaller than the hitbox: its gusts started 32 - 50 out (the area
reaches 122 / 90 ahead and 38 behind), and none started during the hold's pull (58 - 67).

v26: the stand makes its effects itself, by its own frame count (`pl_gust`, called every frame after it is placed:
`pl_t` is its motion's frame, the hold's continuing from the switch), whatever motion it plays and on whatever frame
the switch lands; its 4 effect scripts are empty. `EffectModule(0x272C, id, bone 0, x, y, z, rx, ry, rz, size, 0 x 6,
flag 1, r, g, b)`: Graphic_Effect's request (vt +0x4C, the same numbers in bone 0's full matrix as v25's
`Terminate=1` calls) with its colour (vt +0x27C, as LAST_EFFECT_SET_COLOR); weapons' MSC effect requests are
confirmed in game (Greninja's clone, Link's arrow, Supamario's Kamehameha use 0x2710), the colour variant on a weapon
not yet.
- The summon flash: frame 1 (its bone 0 placed by then), purple, at its chest.
- The wind: each side's reach (ahead the hit's Z1 + its radius: 96 + 26 = 122 tapped, 64 + 26 = 90 held; behind its
  radius - Z0: 26 + 12 = 38) cut into pieces of at most 40 (`GUST_SEG`: tapped 4 x 30.5 ahead, held 3 x 30, 1 x 38
  behind), each a PtcCommonMagicpotWind set out at its piece's far end, aimed at the chest (0, 28) and sized so its
  rings travel to the piece's near end (rings travel 30 x the size in their 24 frames: size = the piece's length /
  30, about 1.0 - 1.33; fx_render: a size-1 gust is +-10 across where it starts and +-24 by its end), at 16 or 32
  over his floor by round (the capsule: 24 +- 26). One piece every 3 frames in turn (far ahead, behind, then nearer
  ahead) from frame 9 (after the decision) through the pull's last frame (tap 33, hold 67): every piece renewed
  before its last one is gone (renewed every 15 / 12 frames, a gust lives about 29), about 10 out at once (the
  effect pool is 100 for everyone). Colours white / light / mid gray as v25's.
- Tests: `gigamac_dspecial_msc_test.py` P2 (the stand's MSC on every path: tapped; held with the switch read on
  frames 5 - 12; let go / reset after it; facing left, near the ledge, on a platform; found late, TapR and HoldR on
  one frame; KO'd mid-way; no owner; a second stand during the first's linger) and P3 (the pieces end to end over
  the reach, inward, sized to their piece; with `--common-fx` the rings simulated by fx_render cover 100 % of
  -38 .. 122 / -38 .. 90). The air slam and the hold's pull from his side are the G / A checks as before.
- Preview: `tools/gigamac_dspecial_preview.py --stills-only` `_wind_extent` (the wind over the hitbox outline, tapped
  frames 28 / 40, held 62 / 75), `_closeup` (the held pull now frame 60), `_wind_diff` (tap 28, hold 62).
- Unconfirmed: the wind's density and look in game (drawn offline from the effect's own emitters), the colour request
  on a weapon, and which of the motion-change behaviours dropped v25's held gusts.

### The eyes: the white of the eye no lighter than his skin (`tools/gigamac_eyes.py`, gigamac_face_check E2)

Rendered offline piece by piece (front on, Wait1 frame 0, the textures and UVs applied: openblink, Blink, Halfblink1 /
2, the Eye mesh, FaceN, TalkA - C; LmIntro_* are 1/1000 size): his face data animates as designed. At rest the eyelid
pac's default.mta shows FaceN + openblink (Blink / Halfblink only in the blinks, 66 - 71 ...), the Eye mesh has no
visibility track (always drawn) and sits behind openblink's holes (455 eye pixels drawn at rest, 266 half, 0 at the
blink), the iris inside the opening on every frame of every entry (E1), no mesh, material or texture missing (T1 -
T3), the model's eye meshes, materials and textures byte for byte vanilla littlemacg's (v4 only added LmIntro_*).
What it draws there: the eye material (flags 0x9AE11165) draws its first texture (0x40330004: a small dark-teal iris
in its alpha disc, r 0.121, black outside) over its second (0x40330005, the white of the eye: its almond where the eye
is open) - Little Mac's eye is built the same way (his iris texture is black outside its disc too, so his white can
only come from the second texture) - and Giga Mac's white is a mid gray, 126 on 67, where Little Mac's (0x40330105)
is 211 on 57; his skin (FaceN, 0x40330008) is a flat 122. So the open eye is no lighter than the skin around it: at
the game's camera distance (the face about 24 pixels tall) the opening reads as skin in shadow under the brow, the
eyes shut. This is vanilla littlemacg's own art (the Final Smash's Giga Mac draws the same), so the v24 / v25 face
fixes couldn't change it.

v26: the Eye material's second texture is a new one, 0x40330110, appended to model.nut: his own 0x40330005 (its
almond's shape and background) with the almond stretched from 67 - 126 to 67 - 230 (`SCLERA_PEAK`; Little Mac's 211);
both eye materials (LEye00 / REye00) point at it in model.nud (c00 and l00, the same files). The iris, the lids, the
blink and the gaze are unchanged. `gigamac_face_check.py` E2 fails a model whose eye white peaks under 180 (v25: 126,
fails; v26: 229). Stills: `tools/gigamac_eyes.py render` (rest, half blink, blink, hurt; close and at the game's size;
before / after): the eye pixels' mean 80 -> 125 at rest. model.nud 0229085f, model.nut a0dcffc0.

Not confirmed: the game's own eye shader (the sum above is the project's model, consistent with Little Mac's
textures), and that the dull white was the user's "never open". The screenshot that settles it: Training, Giga Mac
idle facing the camera as much as he does, paused, the camera zoomed all the way in on his face; ideally also Little
Mac's Final Smash Giga Mac, paused and zoomed the same, on the same stage. A pupil and a gray almond visible when
zoomed = this cause (v26 lightens it); the lids drawn over the eye or a black / empty socket = a drawing order or
visibility cause, not this.

### Package (GigaMac_v26.zip, over v25)

`script/msc/platinum/platinum.mscsb` (f04e926e; `fighters/gigamac/weapons/platinum.c` rebuilds it byte-identical),
`script/animcmd/weapon/platinum/effect.bin` (5e588971: 4 empty scripts), `model/body/c00` and `l00` `model.nud` /
`model.nut`. gigamac.mscsb is v25's (rebuilds byte-identical). Built and tested on the user's game.bin (d39f8948,
unchanged, not shipped) and fighter_param.bin (b7034771, not shipped). port_check over v3 .. v25 + v26: 0 errors.

## GigaMac v27: the up special (a leaping grab), weight-free hits and throws, the jab solid

The user's requests (relayed, verbatim in `fighters/gigamac/gigamac.c` above `gm_uh_air_start`): the up special as a
jumpsquat blending into the dash grab's lunge, a real grab whose active frames end when his arms close, 3 angles, the
clips' speed and gravity with a little kept, no special fall but once per airtime (back when hit, at the ledge, KO'd),
on the ground a frame-1 shockwave (dust, dirt shockwaves, able to hit airborne fighters) sending its targets diagonally
up toward him with extra hitstun into the grab at any damage, turning round if it hit behind him, sucking hitstun
targets into the grab; the grabbed fighter held in front of his arm in the down air loop with a slight up / forward
bounce; the landing releasing with a bury and, a few frames later, a 45-degree weight-free launch (medium strength,
tumble at 0 %, low growth); attack + forward in the hold a weaker forward throw with lower gravity and fall speed
that gives the up special back in the air; no mashing out of his special grabs; the side special's throw and the jab
ignoring weight; Giga Mac solid during the jab.

### The clips (untrusted uploads, read as image data only; `$S/gm27/notes_clips.txt`)

480 x 270 at 60 fps, his standing height about 150 px; the camera zooms and pans in the leap, so the readings are
approximate.

| clip | squat | lift-off | launch angle | apex (frames after) | height / travel (x his height) | lands |
|---|---|---|---|---|---|---|
| 1 | 12 - 30 | 31 | ~45 (38 - 45) | ~40 (9) | 0.6 / 0.6 | 82 |
| 2 | 40 - 53 | 54 | ~37 | 63 - 67 (~10) | 0.9 / 1.4 | 102 |
| 3 | 28 - 44 | 45 | ~32 | ~53 (8) | 0.55 / 1.0 | 93 |
| 4 | the grab connects close (~60), the carry, the slam with an explosion, the victim bounces; lands ~170 - 180 (cuts) |||||

After the ~10-frame rise the horizontal speed drops to about 5 - 15 % (a few px over 30 frames), then a slow sink
and a fast drop. Built: angles 60 up / 45 neutral (and back) / 32 forward (the stick at the take-off, tilt 0.5,
`gm_uh_ang`), speed 5.9 (`gm_uh_speed`), rise gravity 0.42 (`gm_uh_grav`): at 45 degrees the apex 9 frames after the
take-off, 18.6 up (0.6 of his height), 42 ahead (1.3); at the apex X speed x 0.15 (`gm_uh_keep`) and his own gravity,
max fall and air control back. The squat: his JumpSquat (14 frames; the air version from frame 6, his fall stopped,
gravity 0.04, X speed braked 0.06).

### The animations (`tools/gigamac_up_special.py`, main.pac and the 4 script files)

- 0x279 SpecialHiStart (the leap, 66 frames): JumpSquat 0 - 13 blending in 3 frames (0.25 / 0.5 / 0.75) into
  CatchDash from its frame 7 (the lunge) to 55, TransN's drift zeroed. Game: `Extended_Grab_Collision(ID 0, bone 0,
  size 5, 0 / 8 / 7 -> 0 / 8 / 21, TargetStatus 0x3F, situations 3)` frame 19, `Remove_All_Grab_Collisions` frame 27
  (motion 18 - 25 = CatchDash 8 - 15: his arms closed on 15). Sound: the take-off 0x82B0022 (15), the grab's swing
  (19). Expression: rumble at the take-off.
- 0x275 SpecialHi (the hold, 8 frames looped): AttackAirLw frames 10 - 14 - 11 (the swing back and forth), ThrowN
  moved in front of his fist (0, -2, 12 in his own frame) so the held fighter hangs there. Scripts empty.
- 0x281 SpecialAirHiStart (the finisher, LandingAirLw, 31 frames): game frame 2 `Throw_Specifier(Kind 0, 4 %, 270,
  0, 0)` + `Throw_Applier` (the release, no launch); the bury frames 3 - 7 (6 %, 270, BKB 30, Effect 0xB, Part 0,
  ground only), the launch frames 13 - 15 (9 %, 45, KBG 40, BKB 72, Part 1, then `Hitbox_KB_Weight(ID 0 / 1, 100)`):
  at 0 % about 82 knockback (tumble over 80) on every weight. Effect: landing smoke, shockwave, quake, the explosion
  (0x1000017) at 13; sounds 0x120, 0x82B0015, 0x82B003B and his low voice.
- 0x291 SpecialAirLwHit (the weak throw, ThrowF, 45 frames): his forward throw's game script with damage, KBG and
  BKB x 0.65 (`WEAK`: Kind 0 -> 5.2 % / KBG 72 / BKB 29; its Special_Hitbox 5.2 / 65 / 39); effect / sound /
  expression his forward throw's.
- attack13 (Jab 3): `Hitbox_KB_Weight(ID 0 - 3, 100)` after its hitboxes. The side special's throw
  (specialsjumpend): `Throw_KB_Weight(Kind 0, 100)` after the Kind 1 specifier.
- All built on the user's game.bin (d39f8948) with `--game-base`; `check_only`: only those 6 scripts differ (game.bin
  d1ad1b52 ships, merged). The new slots' names: ModAnimNames.txt (comment lines; the slot names are vanilla).

### The MSC (`fighters/gigamac/gigamac.c`, `gm_uh_*`; the full design in the comment above `gm_uh_air_start`)

- 0x154 -> 0x162 as vanilla; the whole move in 0x162 (cliff check 4 kept). VAR_15 = used this airtime: set on the
  take-off, cleared on the ground, at the ledge, in a hit or a capture (statuses 0x3F - 0x4C), at a KO
  (`gm_uh_update`); while set in the air `func_16` and the air-dodge / jump paths refuse 0x154 (`gm_uh_blocked`). No
  FallSpecial: the motion's end is Fall (Wait on the ground), a landing after the take-off Landing (0x16).
- The shockwave (ground only, move frame 1, 2 frames out): ids 0 ahead / 1 behind (FacingRestrict 3 / 4), 3 %, 120
  degrees (up and back toward him), KBG 0 / BKB 40 (the same launch at any percent and weight), radius 10 at 6 up from
  3 to 18 each way (reach 28, 16 up): hits airborne fighters too; dust, shockwave and crack effects (common 0x6, 0x1,
  0x38, size 1.4), a sound, a small quake; take-off dust at the leap.
- Its targets (move frame 2): fighters with |dx| <= 30, feet -8 .. +22 of his, in hitstun (shields, dodges,
  intangible: not), their hitstun raised to 30. **Turn rule**: if every target is behind him he turns round (leap and
  grab mirrored); with targets on both sides he keeps his facing (the one ahead is grabbed; the others released, in
  hitstun with the launch's speed). The suction: motion 6 - 19 each target moved toward his grab point (13 ahead, 2
  under his hip line; before the take-off held 6 over his floor so it's airborne and isn't landed), held there while
  the box is out; let go when out of hitstun, at a ledge, KO'd, when the grab connects (one caught) or when the box
  goes.
- The catch: the exe answers the capture in 0x162 (below) with flag 0x21000011 -> 0x15F with VAR_16 1 (the hold mode;
  the side special's 0x15F code untouched with VAR_16 0).
- **No mash**: on the hold's first loop frame the victim is sent to Thrown (ThrownF 0x7c, rate 0, held still); Thrown
  has no escape. It spends 1 - 2 frames in CapturePulled before. The side special's command grab already sends its
  victim to Thrown (ThrownLw). His normal grabs (0x3B - 0x3E) never reach these senders: vanilla mash (checked
  statically, `gigamac_uspecial_msc_test.py` N).
- The hold: a bounce (up 1.6, forward 0.8 whatever the leap's angle), his own gravity, motion 0x275 looped, until
  - a landing: the finisher (VAR_21 1, 0x281): release frame 2, the victim put on his floor 14 ahead, the bury, the
    launch;
  - attack + stick forward >= 0.5: the weak throw (VAR_21 2, 0x291) with half his gravity and max fall while it
    plays; in the air it clears VAR_15 (the up special back) once per airtime (VAR_17); on the ground it uses the
    ground kinetics. Back / neutral + attack: nothing;
  - his being hit / KO'd, or the victim KO'd: the hold ends, the catch let go (Fall).
- **Ground grab**: the bounce lifts him, so the hold is airborne and its landing gives the finisher (from the ground,
  35 frames to the landing, 26 up at the top of the bounce in the sim).
- The jab's solidity: the walk push (`gm_sl_*`, v24 / v25: 18 high) also runs in status 0x25 (`gm_sl_jab`: Jab 3 and
  its repeats; Jab 1 / 2 aren't 0x25). It ends with the status (hitstun, grab, ledge, KO all leave 0x25).
- gigamac.mscsb 6f44fb53 (rebuilds byte-identical).

### The executable (`tools/gigamac_uspec_cave.py`, step 12b of `tools/gigamac_exe_build.py`)

Built on Lucario's 87ba777c (step 12a, `tools/lucario_cave.py`), region `gigamac_uspec` 0x04C1B000 - 0x04C1C000
(clear of Lucario's 0x04C1A000 - 0x04C1B000): cross_f.rpx 7ff4603c.
- **Hitbox_KB_Weight(ID, Weight)** (index 2900, CRC 0x1D8F8EED) and **Throw_KB_Weight(Kind, Weight)** (2901,
  0x209B836A): a hook in the knockback function (0x02C217CC) replaces the weight term 200 / (weight + 100) by 200 /
  (W + 100) for the listed hitbox / throw data (W = 100: "ignores weight"); set knockback, rage, the multipliers and
  the knockback limits stay the game's. Weight takes a float or a variable. Documented in Sm4shCommand ("New
  Commands": `tools/acmd_ext_help.py`, Events.cfg 642 commands, v1.7.41; `IsKBLimitField` lets Weight be a variable;
  `new_var_test.cs` 338 checks, 0 failures, every example compiles and round-trips).
- The catch: slot 38 (v15's side special punch) accepts the capture event in status 0x162 too.
- `gigamac_uspec_cave_test.py` (69 ok): the commands, the hook run in unicorn on the game's code (jab 9 % / 70 / 70 /
  65, the launch 9 / 45 / 40 / 72, the side throw 20 / 280 / 95 / 50 at 10 / 60 / 150 %: weight 70 and 135 give the
  same knockback = the game's at 100; non-listed data unchanged), the catch's branches. `lucario_cave_test.py`
  (v24 exe -> this one): 0 failures; the guard / guard-hold / nspecial cave tests: 0 failures.

### Tests (offline)

- `gigamac_uspecial_msc_test.py` (73 ok, 0 failed): L the leap (the 3 angles and back, facing left, the apex, the
  keep, Landing not FallSpecial, the air version, the air squat landing), U the use (refused after the take-off and in
  Fall; back from Damage 0x45 / 0x46 / 0x47 / 0x13A, the ledge, KO, a capture, landing; not from Fall, an aerial, an
  air dodge), W the shockwave (frame 1, 2 frames, its effects), E the targets (ahead, behind -> turned, facing left,
  both sides, shielded ahead / behind not pulled, out of the area, two ahead: one caught, the other released in
  hitstun; light / heavy, 0 % / 150 %, at the edge and close; the hitstun raise; the pull ahead / behind; the ground
  grab to the landing), H the hold (3 angles -> the same bounce, Thrown on the first loop frame and a max-rate masher
  stays in it, 300 frames without input still held, back / neutral / forward alone / special + forward nothing, the
  weak throw in the air and its once-per-airtime give-back, on the ground, the finisher on the stage / a platform /
  a platform's edge, his hit and KO mid-hold, the victim KO'd, facing left), S the side special's no-mash, N the
  normal grabs' mash untouched (static call graph).
- `gigamac_solid_msc_test.py` (60 ok): the jab blocks a walk / dash / run, puts out one inside, platforms at 21 / 24
  not pushed, a roll passes, not solid after Wait / hitstun / grab / ledge / KO.
- `gigamac_airrun_msc_test.py` (119 ok): up special now 0x162 / motion 0x279 from frame 6 in the air.
- On the user's game.bin (`ub.sh`): jab 16, nair 35, nspecial 172, dspecial 226 checks, 0 failed.
- Previews (`tools/gigamac_uspecial_preview.py`): `GigaMac_v27_uspecial_poses` (leap 0 / 13 / 15 / 18 / 22 / 25 with
  the grab box, the hold, the finisher, the weak throw), `_shockwave` (frame 1 boxes and the targets' area, frame 2:
  the one in hitstun pulled, the shield not), `_pull`, `_turn` (hit only behind: turned), `_finisher` (the held
  fighter on ThrowN, the bury, the launch).
- port_check over v3 .. v26 + v27: 0 errors (C4 on `gm_uh_hold_air` is a false positive: its callers pass vx
  already x his facing).

### Package (GigaMac_v27.zip, over v26)

`code/cross_f.rpx` (7ff4603c), `script/msc/gigamac.mscsb` (6f44fb53), `motion/body/main.pac` (dc00dda7),
`script/animcmd/body/game.bin` (d1ad1b52: the user's d39f8948 with the 6 scripts above), `effect.bin` (f03054ed),
`sound.bin` (4d6b933e), `expression.bin` (ebb7f4db). fighter_param.bin (b7034771) not shipped.

### Not confirmed in game

- Throw_KB_Weight: the throw's data reaching the hook as a copy with the same five words (read from the code, run in
  unicorn); not seen in a match.
- The bury on a fighter released one frame before (the thrower's hit immunity on it), and its look.
- The MSC writing Y positions of grounded targets in the suction (kept airborne 6 up before the take-off).
- The grab box catching fighters in hitstun / airborne (TargetStatus 0x3F's situations 3).
- The held fighter's place on ThrowN in front of his fist (drawn offline).
- The ledge grab from 0x162 (cliff check 4) mid-leap.
- The clips' camera moves: the angle, height and speed readings are approximate.

## GigaMac v28: the stand's Down Taunt pump, one big gust, the pull on platforms, the hold's reach; the up special

The user (relayed): "Can you make Giga Mac Platinum do the end pump of Down Taunt for its animation and make the wind
gust one full big gust that extends far and is large? Also the pull doesn't work on opponents on platforms above Giga
Mac. Also please make the hold version have more range". Then, for the up special: "Can you make Giga Mac hold
opponents over his arm and hand"; "Up special's grounded shockwave doesn't combo into the grab"; "Also please add the 3
grab angles by holding up for the high angle, forward, backward or no direction for the mid angle and down for the low
angle"; "I want the shockwave to visibly hit before the grab"; "Also please make the input for the early up special
release any attack button after falling and make the forward throw out of it have more knockback, about 3 times
more"; "Also please make the grab move 20% further"; "And make it have 30 frames of landing lag"; "Give the successful
hit finisher 16 frames of end lag".

### The pull on platforms (`gigamac.c`: gm_pl_select, gm_pl_move, gm_pl_other_floor, gm_pl_lift, gm_pl_settle)

Root cause: the pull moved a target along X alone whenever it was on the ground (`gm_pl_move`: situation 0 -> dy 0,
"X only on the ground"), so a grounded fighter on a platform above him stayed on that platform: slid along it toward
the point under it, or held at its edge by its own ground correction. It was selected and hit (the area reaches 24 +-
28 over his floor: Battlefield's side platforms at 24.1 are well inside), just never brought down to him.

v28: `gm_pl_select` also marks (VAR_2) the targets standing on another floor than his: grounded (situation 0) with
their feet more than `gm_pl_ftol()` = 3 above or under his floor's height (the stand's VAR_27). These are pulled as
grounded ones in X (the tap's 30 a pull at most, the hold all the way to the point) and in Y the rest of the way to
his floor's height, evenly over the pull's frames, with their collision off while they move (position variables'
GROUND 0 every pull frame: they pass through the platform, as a grabbed fighter does). On the pull's last frame
`gm_pl_settle` puts them on the floor under where they end (the line test `gm_dl_probe` from 6 over to 10 under:
its height, GROUND 1) or, with none there, makes them fall (situation 2, GROUND 5). Their situation stays the
ground's throughout (no status written: v25's rule). So: an opponent on a platform above leaves it and is pulled
down to him, not pulled the way an airborne one is (an airborne one is unchanged: X and Y toward the point, its own
collision). The same works under him: him on a low platform, a fighter on the main floor up to 10 under his floor
(the area's bottom) is lifted onto his platform; from 24.1 up the main floor is outside the area (as before).
Same-level targets (his floor, or a platform within 3 of it) are unchanged.

### The hold's reach (`gm_pl_z1`, the stand's hit: `tools/gigamac_down_special.py` HB_Z1)

Z1 64 -> 110 (the capsule's far centre ahead of the stand; with its radius 26 the reach ahead of the stand 90 ->
136, 1.51x; ahead of him, the fighter's margin 2 included, 106 -> 152). The tap's is unchanged (96 / 122). The hold
still pulls to the point in 10 frames (from 136 out: up to 12.4 a frame). The stand's hitbox (its game.bin) and the
MSC's area (gm_pl_in) use the same numbers (S1 / G4 checks).

### One big gust (`weapons/platinum.c` pl_gust_put, `gust()` / `gust_c()`)

v26's pieces (a gust every 3 frames, up to 12 out) are replaced by one PtcCommonMagicpotWind (0x10000B0) on the
pump's landing (stand frame 25 tapped / 57 held: the hit and the pull's first frame), set out at the hitbox's far end
on its axis (122 / 136 ahead of the stand, 24 up), blowing back through the stand (YRot 180), size 1.6 (its rings
+-16 across where they start, +-38 at their end), and stretched along its travel with `EffectModule(0x19, h, sx, sy,
sz)` on the request's handle (`EffectModule(0x30)`: the last request's; 0x19 is the game's set_scale, an absolute
vec3 on the effect, as vanilla captain.c's `EffectModule(0x19, ...)`; docs/native-notes.md "EffectModule MSC ops by
handle"): X / Y 1.6, Z 160 / 30 = 5.33 tapped (174 / 30 = 5.80 held) in the world, so its rings travel from the far
end to 38 behind the stand in their life. Colour white as before. Simulated with fx_render (the emitters' own data,
the stretch as a per-axis matrix): its rings cover 94 % of -38 .. 122 / 136 over its life; 8 frames out they span
about 65 .. 122, at frame 19 (its widest) about -5 .. 104, by 23 the rest to -38; gone after about 27 frames. It
reaches the stand after the pull is over (tap 8 frames, hold 10): the gust sweeps in from the far end. Effects out at
once: 1 (v26: up to 12).

### The stand's animation: the end of Down Taunt (`float_motion`, PUMP_* / TAP_KEYS / HOLD_KEYS)

Little Mac's Down Taunt (AppealLwR, 130 frames): punches 14 - 26, a two-arm flex facing away 34 - 45, back to the
front 44 - 47, a last punch 48, the fist raised to the head 50, pulled down to his chin 54 (the pump), a held guard
with a slow bob 56 - 108, back to his stance 110 - 128. The stand plays 46 - 54 (the front-facing guard to the pump's
landing) so the pump lands on the hit's motion frame (25 tapped, 57 held: the gust's and the pull's), the guard of
frame 46 held before it (from frame 0; 17 tapped, 49 held), and after it the taunt's held guard (tapped 54 -> 84 at
the taunt's speed; held 54 -> 108 slowed over its long linger): the pose is held, not looped. The upper body (every
bone but the hips, legs and root) is the taunt's own local rotations; the legs hang as in v24 (FallAerial), the bob
and the upright float are v24's, fingers from the taunt's hands. Turned once about the vertical so the chest faces
30 off its facing in the held guard (FRONT, measured on taunt frame 84, the same turn on every frame): the guard
before the pump is 63 off (the taunt's own more side-on guard), the punch swings the chest out to +38 and back.

### The generator and v27's up special

`body_scripts()` no longer writes 0x291 (SpecialAirLwHit): v27's up special uses it for its weak throw
(`tools/gigamac_up_special.py`), and the down special generator emptied it, so a regen on v27's game.bin would have
wiped the throw. On v27's game.bin (d1ad1b52) the generator now reproduces it byte for byte; on the user's d39f8948 the
same.

### Up special: the shockwave into the grab (root cause; `gigamac.c` gm_uh_targets, gm_uh_hold_tg, gm_uh_hurt)

Root cause: v27 picked the shockwave's targets once, on move frame 2, by reading each fighter's hitstun left. In the
game a hit's hitstun (and its damage status / launch) is set after the frame the hit is known, and after its hitlag:
both fighters freeze for floor(3 x 0.3846 + 5) = 6 frames while his status main still runs. So on move frame 2 nobody
had hitstun, nobody became a target, nothing was pulled, and the hit's launch (KBG 0, BKB 40) carried them away from
the grab box: never caught, at any percent, weight, ground or air. v27's own raise of their hitstun to 30 would have been
overwritten by the hit's 16 anyway. The v27 tests passed because their simulator played the hit at once (status,
hitstun and launch at the end of move frame 1).

Reproduced: `gigamac_uspecial_msc_test.py` R now plays the hit as the game does (the hit known after move frame 1's
collision, 6 frames of hitlag on both, his main run meanwhile, the hit's status / hitstun / launch at its end and the
hitstun overwriting any written before). v27's mscsb in it: never caught, no target, no pull (ground light 0 %, ground
heavy, in the air). It needs the hitstun to arrive after move frame 2: with his main skipped in hitlag instead, v27
would still catch (the game's status_trail notes say it arrives after).

v28: the targets are picked every frame from move frame 2 until the pull (`gm_uh_targets`, accumulating VAR_18; a
fighter counts when it is in hitstun or in a damage status 0x45 - 0x48: `gm_uh_hurt`; the turn decided on the first
frame one is found), and every target's hitstun is topped up every frame to the box's frames left + 8
(`gm_uh_hold_tg`, `gm_uh_stun_pad()`), so the hit's own 16 can't run out before the catch. The pull brings it to his
grab point (13 ahead, 2.7 up: its body on the box's axis, v27 -2) by motion 17, carried with his speed after the
take-off (no catch-up jump), and the grab box (kept: normal captures unchanged) catches it on its first frame (motion
18). A capture without the box isn't possible from MSC (only the grab collision reaches CatchModule and the victim's
capture; an exe change was avoided), so the target is held in the box's middle on all its frames; Damage (0x46) is
catchable. Shielding fighters (not hit), dodging / intangible ones (not hit) are never targets. In the test (R): 44
cases caught (ground / air, light / heavy, 0 / 150 %, close, at the edge, behind, facing left, on a step; his main run
or skipped in hitlag; the damage status at the hit or after its hitlag), shield and dodge not.

### Up special: the visible hit (gm_uh_wave_dmg 4, gm_uh_pull_from 10, gm_uh_pull_at 17, gm_uh_side_fx 14)

The shockwave is a normal hit now: 4 % (v27 3), its hit effect (Effect 0, NoGFX 0) and sound (SFXLevel 2, SFXType 1),
hitlag x1 on both (6 frames), the flinch (not flinchless). Nothing is written to the victim on the hit's frame or in its
hitlag: the 120-degree launch (toward him) shows for 10 frames before the pull starts (motion 10; v27 6), the pull
reaches the grab point on motion 17 (v27 19). The dust is played at his feet and 14 either side (the two boxes'
middles), the shockwave ring and the crack as before, on both facings. Frame by frame (move frame = the status's
frame, 1 on its main; a light fighter 20 ahead, from the test's T table):

| move | his motion | what | the victim (over him) |
|---|---|---|---|
| 1 | 0 | the shockwave's boxes out; the hit (4 %, effect, sound, dust x 3, crack, quake) | 20 ahead, Damage 0x45 |
| 2 - 7 | 0 (frozen) | hitlag: both frozen (6 frames); targets picked, hitstun topped up | 20 ahead |
| 8 - 17 | 0 - 9 | the launch shown: 120 degrees, 0.6 back and 1.0 up a frame | 20 -> 14.6 ahead, 0 -> 5.4 up |
| 18 - 21 | 10 - 13 | the pull (1 / the frames left of the way a frame) | 13.9 -> 12.3 ahead, 5.5 up |
| 22 | 14 | his take-off; the target carried with his speed | 12.1 ahead, 4.7 up |
| 24 - 26 | 16 - 18 | at the grab point; the grab box on 18 | 13.0 ahead, 3.1 up (2.7 + his fall that frame) |
| 27 | 19 | caught: 0x15F, the hold | on his fist (below) |

### Up special: the three angles (gm_uh_leap)

Read at the take-off (motion 14, the squat's end), not at the input. Up: the stick's Y over 0.5 and at least its |X|;
down: the same downward; anything else (forward, back, neutral, a shallow diagonal) is the middle one. So an exact
diagonal (45 degrees) counts as up / down (the vertical wins ties); 0.45 up is the middle. Back never turns him.

| stick at the take-off | angle (v28) | v27 | the path's angle with the 1.2 reach (below) |
|---|---|---|---|
| up (Y > 0.5, Y >= abs(X)) | 60 | 60 | 55.3 |
| forward, back, neutral, shallow diagonals | 45 | 45 (forward: 32) | 39.8 |
| down (-Y > 0.5, -Y >= abs(X)) | 32 | - (down was 45) | 27.5 |

### Up special: 20 % further (gm_uh_reach 1.2)

The leap's X speed x 1.2 at every angle; its Y speed and the rising gravity are v27's, so the peak's height and frame
are the same and the angles still read as high / mid / low (each path a little flatter: the table above). The X kept at
the apex (x 0.15) follows, so every distance is 1.2 x. Whiffed from the ground, the stick let go after the take-off
(the test's D, from the take-off):

| angle | box's end (motion 25) v27 -> v28 | peak v27 -> v28 (height, frames after the take-off) | landing v27 -> v28 |
|---|---|---|---|
| high (up) | 35.4 -> 42.5 | 35.4 -> 42.5 (28.6 up, 12) | 47.2 -> 56.6 (frame 33) |
| mid (neutral / forward / back) | 43.0 -> 51.6 | 37.5 -> 45.1 (18.6 up, 9) | 53.0 -> 63.6 (frame 28) |
| low (v28 down, v27 forward) | 43.0 -> 51.6 | 35.0 -> 42.0 (10.1 up, 7) | 49.0 -> 58.8 (frame 20) |

### Up special: 30 frames of landing lag (gm_uh_land_lag 30)

A landing in the move after the take-off with no one held (a whiffed leap, before or after the peak) is the game's
special landing: LandingFallSpecial (0x19) with its length (work float 0) 30, its motion (LandingFallSpecial, 30 frames,
end 29) played at 29 / 30 by the common code (func_586): 30 frames of it, Wait on its 31st (actionable); v27 Landing
(0x16). Tested on the stage (neutral and low leaps), on a platform 15 up (through it rising, on it falling), on the
first frame he falls (the earliest possible: he rises at least 2.7 a frame from the take-off at every angle, so a floor
can't be met on the frame after it) and in the air version. A landing in the squat (before the take-off) still lets
the move go on; a landing with a fighter held is the finisher (unchanged). The move hands over to Fall 51 frames after
the take-off (the motion's end, frame 65; the take-off on 14) when he hasn't landed: a landing from that Fall is a
normal one. A landing in the weak forward throw plays the throw out (as v27: the status kept, ground kinetics, Wait at
its end), no landing lag: it is a throw, already 45 frames long.

### Up special: the hold on his fist (`tools/gigamac_up_special.py` hold_motion, glove_point)

v27 held the fighter's ThrowN at a fixed (0, -2, 12) in his model: beside his legs, away from the glove (the user's
screenshot). v28: ThrowN follows his down arm on every frame: AttackAirLw's down punch is the right arm (RHandN); the
held fighter's body centre is put on the forearm and glove (their vertices' centroid in RHandN's frame, (0.24, -0.99,
0.07): about 1 up the forearm from the hand bone), its feet 6 under it (ThrowN is the victim's feet), at depth 0 (the
arm is 8 toward the camera). 0x275 is 12 frames now: a 4-frame lead-in (his body from the leap's frame 18 into
AttackAirLw 10, ThrowN from the MSC's grab point, 13 ahead and 2.7 up where the catch holds a target, to the glove in 4
equal steps of 4.9: no snap at the catch) and the loop (AttackAirLw 10 - 14 and back, frames 4 - 11; the MSC restarts
it at frame 4, `gm_uh_hold_in()`). Being bone-relative it follows the bounce and both facings. In the loop ThrowN is
11.0 - 11.8 under his feet, 0.2 - 0.5 ahead (game units). The finisher (LandingAirLw) has it on its own glove on frame
0 and at 14 ahead on his floor from frame 1 (the release; the MSC puts the victim there on frame 2, the bury hit's
reach as before); the weak throw's ThrowN starts at the hold's (the glove) and moves to ThrowF's over 5 frames.
Checked (M): the body on the glove on every loop frame (0.00 off, 1.0 from the hand bone), both facings through 40
frames of the MSC's hold (the bounce up and the fall), the loop restarting at 4, the lead-in, the finisher and the weak
throw's start. The held fighter's feet are 11 under his: on a landing it is in the floor for the landing's frame 0
before the release puts it 14 ahead on the floor.

### Up special: the early release (gm_uh_release) and the weak throw's knockback (WEAK_KB 3)

The weak forward throw now comes from a fresh press (this frame's, not held) of attack (button 0: A, and the C-stick
set to attack or smash, whose input frames carry attack: 0x1 / 0x21), special (1: B) or smash (4: A+B smash, 0x20),
with any stick, once he falls (his Y speed under 0: past the bounce's peak; v27: attack + forward 0.5 at any time).
Presses while rising are ignored, and the press must be new: the up + B that started the move, held, never fires it,
nor does attack pressed while rising and held into the fall (pressed again: it does). Jump, shield, grab and the
C-stick's own bit don't. The rest as v27: half his gravity and max fall while it plays, the up special back in the air
(once an airtime).

Its knockback x 3: the throw's KBG 72 -> 216 and BKB 29 -> 87 (v27's 0.65 x his forward throw's 110 / 45, then x 3);
damage 5.2 and angle 45 kept; the bystander box (its hit on others in the way) the same, KBG 65 -> 195, BKB 39 -> 117;
the Kind 1 (a hit on the held fighter) unchanged. Weight 100 (the knockback formula's, the throw's damage counted):

| percent before | knockback v27 -> v28 | the launch's X travel (0.03 x KB a frame, slowed 0.051; no DI, no gravity) |
|---|---|---|
| 0 % | 43.8 -> 131.5 | 12 -> 109 |
| 50 % | 62.0 -> 186.0 | 25 -> 218 |
| 100 % | 80.1 -> 240.4 | 41 -> 363 |

The knockback is 3 x at every percent; the distance grows faster (about 9 x: the launch's travel goes with the square of
its speed). A 3 x distance instead would be about 1.7 x the knockback (KBG 125, BKB 50).

### Up special: the finisher's end lag (gm_uh_launch_last 13, gm_uh_end_lag 16)

The finisher (LandingAirLw, 31 frames) now ends on a frame count, not the motion's end: 16 frames after the launch box's
last frame he is in Wait. Finisher frame n shows motion frame n - 1 (the landing frame shows 0):

| motion frame | what |
|---|---|
| 0 | the landing (the hold's status kept, ground kinetics; the held fighter on his glove) |
| 1 | the release (Throw_Applier: no knockback) |
| 2 | the victim put 14 ahead on his floor; the bury hit (Effect 0xB) on 2 - 6 |
| 12 - 13 | the launch (45 degrees, KBG 40, BKB 72, knockback weight 100) |
| 14 - 29 | end lag (16 frames) |
| 30 | Wait: actionable (the 17th frame after the launch's last); Fall if the ground went |

(v27 ended at the motion's end, also frame 30 in the simulator; the count makes it exact whatever the motion's
length or the game's end-of-motion frame.)

### Tests, previews

- `gigamac_dspecial_msc_test.py` (253 ok, 0 failed, with `--common-fx`; the same on v27's game.bin): G12 (new)
  platforms above (24.1 and 40: VAR_2 set the frame before the hit, X as on the ground, Y down evenly, GROUND 0 every
  pull frame, GROUND 1 and his floor's height at the end, never a situation write), no floor where it ends (falls:
  situation 2, GROUND 5), him on a platform (24.1: the main floor out of the area; 8: lifted onto it), the same level
  (his floor, a platform 2 over it: unchanged), 4 over (lifted), the airborne and same-floor targets unchanged,
  tapped and held; G4 the hold's far end 151 in / 153 out, the tap's unchanged; P2 the one gust on 25 / 57 on every
  path (switch read on 5 - 12, let go / reset, facing left, ledge, platform, found late, KO'd, no owner, a second
  stand); P3 its start, axis, direction, stretch, width and the fx_render coverage; S2 the pump (the taunt's local
  rotations at 46 / 54 / the end on the stand's frames, the fist raised to the head and pulled down 4.4), upright,
  facing 30 off in the held guard. The 4 body 0x291 checks are gone (0x291 left alone).
- On the user's game.bin (`ub.sh`): jab 16, nair 35, nspecial 172, dspecial 251 (no `--common-fx`), 0 failed;
  specials 112, walk 35, bomb 228, solid 60, airrun 121, dash 50, tread 20, platinum_hit 11, 0 failed (on v14's base
  alone nspecial's N7 / jab's J5 flag the user's own edits, as before); `msc_stack_check.py` 0 of 2746 (globals 127 /
  128). `port_check.py gigamac` over v3 - v28: 0 errors (19 warnings, v27's).
- `gigamac_uspecial_msc_test.py` (137 ok, 0 failed, with `--v27 V27.mscsb V27.c --weak GAME.bin V27_GAME.bin
  motion.mtable --pac main.pac model.vbn`): the hit now played as the game does (hitlag on both, his main run in it,
  the hit's hitstun after it); L the angles (12 sticks: up / down / diagonals / tilts 0.45 and 0.55, facing left, read
  at the take-off) and X x 1.2; W the visible hit (4 %, effect / sound, hitlag, dust x 3 both facings); E the pull to
  the grab point, hitstun kept every frame; R v27's failure reproduced and v28's 44 cases; T the timeline (printed) and
  a smooth pull; D the reach 1.2 x per angle at the box's end, the peak and the landing; G the landing lag; H the early
  release (rising: nothing; each accepted button falling, any stick; jump / shield / grab / the C-stick bit: nothing;
  the held up + B: nothing; held from rising: nothing until pressed again; a landing in the throw plays it out); F the
  finisher's end lag on the stage, a platform, facing left; K the weak throw's knockback; M the hold on the fist.
- `tools/gigamac_uspecial_preview.py --tag v28 --v27 V27.mscsb V27.c`: `_hold` (his pose through the hold, the held
  fighter's box on his fist, both facings, v27's place outlined), `_link` (hit, hitlag, launch, pull, take-off, catch),
  `_angles` (the three paths, v27 / v28), `_poses` (with the hold's lead-in and loop frames), `_finisher` (its end,
  frame 30), `_shockwave`, `_pull`, `_turn`.
- `tools/gigamac_dspecial_preview.py --stills-only --tag v28`: `_pump` (tap 17 / 21 / 23 / 25 / 37, hold 49 / 53 /
  55 / 57 / 69), `_wind_extent` (the gust over the hitbox, tap / hold 8 and 19 frames out), `_platform` (the path of
  fighters on platforms at 24.1 and 40, tapped and held), `_closeup`, `_wind_diff`.

### Package (GigaMac_v28.zip, over v27)

`script/msc/gigamac.mscsb` (8d3a48cb), `script/msc/platinum/platinum.mscsb` (7580771e), `motion/platinum/main.pac`
(24371a60), `script/animcmd/weapon/platinum/game.bin` (64bac14c: the hold's capsule), `motion/body/main.pac`
(719cd985: v27's dc00dda7 with 0x275 / 0x281 / 0x291's files changed), `script/animcmd/body/game.bin` (e3164119: v27's
d1ad1b52 with 0x291's game script changed, nothing else), `previews/`. Both mscsb rebuild byte-identical from
`gigamac.c` / `weapons/platinum.c`; the body pac and game.bin from

    python3 tools/gigamac_up_special.py --acmd ACMD_IN --pac MAIN.pac --model BODY_C00 --out OUT

(the inputs v27 was built from: the same command with v27's generator gives v27's dc00dda7 / d1ad1b52 byte for byte).
No executable (v27's cross_f.rpx stays); fighter_param.bin not shipped.

### Not confirmed in game

- The stretch: how the game's effect system applies a non-uniform set_scale to this effect's ring meshes (the preview
  stretches their travel and sizes the rings by X). If it is ignored, the one gust is still there, 48 long from the far
  end, size 1.6.
- `EffectModule(0x30)` / `0x19` from a weapon's MSC (read from the code; vanilla uses 0x19 on fighters).
- Fighters pulled off a platform: a grounded fighter (in the hit's flinch) with its collision off moved by its
  position each frame, then given GROUND 1 / falling at the end; how its own ground correction reacts in between.
- The pump's look on the stand (posed offline).
- The up special's link: tested in the simulator with the game's hit rules (docs/position-variables.md's status_trail:
  the hit's hitstun after its hitlag) and both ways his main could run in hitlag; not yet in game.
- The held fighter on his fist: its feet are 11 under his, so on a landing it is in the floor for the finisher's frame
  0; the hold itself is posed offline (ThrowN is the victim's feet: its own ThrowN at its origin in ThrownF).
- LandingFallSpecial's 30 frames: the game's own special landing (work float 0 = 30, as vanilla specials set it); the
  simulator counts 30 frames and Wait on the 31st with the game's float32 motion frame.
- The C-stick: set to attack or smash it sends attack (the input notes); other settings unchecked.
- The weak throw's distance: 3 x the knockback is about 9 x the distance (the user said knockback; a 3 x distance
  would be about 1.7 x the knockback).

## GigaMac v28.1: the weak forward throw at 0.65 x the forward throw's knockback

The user (relayed), after hearing v28's 3 x knockback flies about 9 x as far: "Tone it down but make it 35% weaker
than original forward throw". The up special's early-release weak forward throw (0x291's game script) now launches with
0.65 x the knockback of his own forward throw (throwf in his game.bin: the user's numbers, damage 8, angle 45, KBG 110,
BKB 45) at the same percent and weight. `tools/gigamac_up_special.py` `fit_kb`: Smash 4's knockback (the percent after
each throw's own damage, weight 100; neither throw has Throw_KB_Weight) is linear in the percent, so one KBG / BKB pair
can match it at every percent up to rounding: the integers with the smallest worst error over 0 / 50 / 100 / 150 %.
Its damage stays 5.2 (0.65 x 8), its angle 45, the half gravity / fall speed and the up special's refresh as v28. Its
bystander box (the throw's hit on others in the way) the same against throwf's (damage 8, angle 80, KBG 100, BKB 60).

| | damage | KBG | BKB | knockback 0 / 50 / 100 / 150 % (x the forward throw's) | X travel |
|---|---|---|---|---|---|
| forward throw | 8 | 110 | 45 | 71.0 / 109.5 / 148.0 / 186.5 | 32 / 76 / 138 / 219 |
| v27 weak throw | 5.2 | 72 | 29 | 43.8 / 62.0 / 80.1 / 98.3 (0.618 / 0.566 / 0.542 / 0.527) | 12 / 25 / 41 / 61 |
| v28 | 5.2 | 216 | 87 | 131.5 / 186.0 / 240.4 / 294.8 (1.854 / 1.699 / 1.625 / 1.581) | 109 / 218 / 363 / 545 |
| v28.1 | 5.2 | 99 | 26 | 46.4 / 71.4 / 96.3 / 121.3 (0.654 / 0.652 / 0.651 / 0.650) | 14 / 33 / 59 / 93 |

The bystander box: forward 83.6 / 118.6 / 153.6 / 188.6; v27 (KBG 65, BKB 39) 0.627 / 0.580 / 0.554 / 0.538; v28 (195 /
117) 1.881 - 1.615; v28.1 KBG 90, BKB 36: 0.653 / 0.651 / 0.651 / 0.650 (worst 0.40 %; the throw's worst 0.63 %).
(X travel: 0.03 x KB a frame, slowed 0.051 a frame, along the angle; no DI, no gravity.)

v27 was too weak: it scaled the damage, KBG and BKB by 0.65 each, and the lower damage also lowers the percent term
(the throw's damage is counted into the percent and multiplies it), so its knockback was 0.618 x the forward throw's at
0 % falling to 0.527 x at 150 % (5 - 19 % under the 0.65 it was meant to be). At other weights the ratio moves a little
(BKB doesn't scale with weight); it is fitted at 100.

Package GigaMac_v28.1.zip, over v28: `script/animcmd/body/game.bin` (184ca95a: v28's e3164119 with only 0x291's game
script changed) and README.txt. gigamac.mscsb is v28's (8d3a48cb: the change is a comment; rebuilds byte-identical),
main.pac v28's (719cd985). Tests: `gigamac_uspecial_msc_test.py` 140 ok, 0 failed (K: the ratio 0.65 +- 0.03 at each
percent for the throw and its box, the integer fit, v27 too weak, the forward throw unchanged; `--v28-game` adds v28's
row); `port_check.py gigamac` over v3 - v28.1: 0 errors.

## GigaMac v28.2: the up special's launch always connects (1.5 x); the held down special takes anyone ahead; the stand follows him, is smaller and vanishes when he is hit; its wind in waves; the hold pulls sooner

The user (relayed): "increase the knockback of the final hit of Giga Mac's up special and make it more consistent"
("Sometimes misses", "About 1.5x"); "make the held down special hit from anywhere in front of Giga Mac", "Except for far
below him"; "make Giga Mac Platinum follow Giga Mac", "and make it smaller by a bit"; "make Platinum disappear when Giga
Mac is hit"; "make Platinum's pull have more and larger wind on the same axis as fighters that covers a large area (not
matching the visual)"; "make Platinum's hold version have less time before pulling". No exe change: all of it runs on exe 7ff4603c (New_Var slots, exe_v40, are the only extra
variables read; the new "was hit" command is not used).

### The up special's finisher (0x281, the held landing): why it missed, and the fix

Reproduced in `tools/gigamac_uspecial_msc_test.py` section A (the game's hit rules: the release frees the victim, the
bury buries a grounded victim and spikes an airborne one, hitlag freezes his motion while his MSC still runs, the
victim's SDI / mash / jump / air dodge, light and heavy bodies): v28.1 misses in 32 of 200 cases, all light victims
landed on a platform's end (8 ahead) or near the ledge (6 ahead). Three causes:
- the victim is put 14 ahead (the release point). With no floor there the bury's 270-degree hit spikes it instead of
  burying it, and a small fighter falls under the two launch boxes (5 up, radius 7) before they come out (motion 12);
- the release (Throw_Applier, no knockback) frees it with no hitstun: its inputs work until the launch (an air dodge, a
  jump, SDI out of the boxes);
- v28's 16 frames of end lag were counted in the status's frames, and the loop also runs in hitlag (MAIN_IN_HITLAG): the
  bury's 10 + the launch's 12 frames ate them, so it ended on motion frame 13 with no end lag at all.

The fix (gigamac.c `gm_uh_finish_start`, `gm_uh_lock`, `gm_uh_unlock`; tools/gigamac_up_special.py):
- the victim's inputs off (its INPUT_OFF position variable) from the finisher's start until after the launch (motion
  13), back on at the status's end, when he is hit, or when the victim is gone;
- its place held 14 ahead every frame from motion 2 to 12 (not while it is buried: the bury holds it): on the floor
  there (a line test; its situation ground, GROUND 1) or, with none, at his feet' height in the air (GROUND 0, its air
  collision given back after);
- a third launch box, low (ID 2: 3 under his feet, 14 ahead, radius 8), so a victim at or under his feet' height is
  caught too;
- the end lag timed by the motion frame (frozen in hitlag): actionable on motion frame 30, 16 frames after the launch's
  last, whatever the hitlag;
- the launch 1.5 x at every percent and weight: damage 9, angle 45 as before, KBG 60 / BKB 108 (v28: 40 / 72;
  `fit_kb`, exact), Hitbox_KB_Weight on all three boxes (the knockback ignores weight).

| % | knockback v28.1 -> v28.2 | X travel | hitstun |
|---|---|---|---|
| 0 | 82.0 -> 123.0 | 43 -> 96 | 32 -> 49 |
| 50 | 97.4 -> 146.1 | 60 -> 135 | 38 -> 58 |
| 100 | 112.8 -> 169.2 | 81 -> 180 | 45 -> 67 |
| 150 | 128.2 -> 192.3 | 104 -> 233 | 51 -> 76 |

(The victim's percent after the hit's own damage, weight 100; X travel 0.03 x KB a frame, slowed 0.051 a frame, no DI.)
With the fix the launch connects in 200 of 200 cases (5 floors: the stage, a platform's middle, its end, the ledge, a
slope down; both facings; light / heavy; 0 / 150 %; the victim doing nothing, jumping, air dodging, mashing, SDI-ing),
and the ratio to v28.1's knockback is 1.500 at 0 / 50 / 100 / 150 %. No bury is possible without the launch following:
the victim can't act between them.

Not confirmed in game: the order of the victim's own update against his MSC's writes in a frame (the test assumes
his writes come first, the worst case); that INPUT_OFF holds a fighter in a damage status; the sink depth of a buried
small fighter (4 over the floor assumed).

### The held down special takes anyone ahead of him (B, C)

`gm_pl_ahead_of` (held only; the tap keeps its area, `gm_pl_in`): every fighter whose X is ahead of his, by the way
he faces on the pull's first frame (move frame 39, v28.1 58: H below) and his place then, at any distance (to the blast zone). Exactly
level with him or behind: not. Not more than `gm_ds_below_max()` = 40 under his feet (30 under: taken; 50 under, or
far under offstage: not). The exclusions kept: KO'd, on the ledge, tether hangs, the ledge situation. A per-fighter
search over the 8 slots, no big hitbox.

The pull to the point (12 ahead of the stand) takes 10 frames as before, or longer for a far fighter: all targets
share `VAR_31` = ceil(the farthest's distance / `gm_ds_pull_speed()` 12.5) frames, at least 10, at most
`gm_ds_pull_max()` 40 (the choice: the time is capped, so a fighter more than 526 away comes faster than 12.5 a frame;
the pull always ends by move frame 78, inside the stand's 137 frames). Examples: 50 or 136 ahead 10 frames, 200 ahead
14, 300 ahead 22, 800 ahead 40.

The hold's hit (the stand's script) now stays out through the pull (`HB_FRAMES_HOLD` 42 frames in the script; the
stand's MSC removes it on the pull's last frame + 2), so a fighter pulled in from beyond its reach takes the same hit
(2 %, the weak flinch, 21 frames of stun) when it reaches the capsule: pulled first, hit on arrival (one hit each: a
hitbox kept out keeps its hit record). A fighter on a platform above or under (within 40) is lifted through the floors
and put on the floor under the point, as v28.

### The stand follows him (D)

`gm_pl_follow` (every frame of its life, in his MSC): its place (VAR_26 / 27, read by the stand every frame) eases 0.4
of the way toward 14 ahead of him along its own facing (the one it was made with, VAR_4: it doesn't turn when he
does) at his feet' height, and never more than 1.5 x 14 = 21 from him. Its hit is its own (bone 0) and moves with it;
the pull's point is its place + 12 each frame; each wind wave is set out where it is on that frame (pieces already out
stay where they were made). The hold's search uses his place and facing on the pull's first frame.

### The stand smaller (S)

`STAND_SHRINK` 0.85 (tools/gigamac_down_special.py): the stand's model scale (its MSC's PostureModule 0x2713,
`pl_scale()`) 1.363 -> 1.159; its lift over his floor 9 -> 8.35, so its lowest boot (3.2 model units under its origin)
stays at his knees (4.6 - 5.7 over his floor). Its hit and the wind are given in the world (`local()` divides by the
scale), so their reach is unchanged; the summon / vanish flash is the model's (`model_local()`: at its chest, shrunk
with it). Its model and textures are unchanged (its motions change only for H).

### The stand vanishes when he is hit (E)

His MSC (`gm_pl_was_hit`, called first in every frame, hitlag included) sees a hit on his first frame after it lands
(the hit is resolved after his MSC in its own frame), not after its hitlag:
- his damage % up since the frame before (New_Var 2 holds it): any hit that does damage, through armour too (no status
  change needed), a pummel, a throw;
- a status (his MSC's global4 or the exe's SELF_STATUS 0x0F0000A2): grabbed / held / thrown (0x3F - 0x44, the command
  grabs' 0xB8 - 0xC1, 0xDF, 0xEC - 0xEF, 0xF6, 0xF7, 0x100, 0x114, 0x124), a damage reaction (0x45 - 0x48, 0x13A), KO'd
  (0xB1 / 0xB2);
- a hit on the side special's guard point (its flag 0x21000010 while the guard point is out).
Not: a shield's hit (GuardDamage: no damage), an intangible / invincible dodge (nothing lands), healing. Any damage
counts, so a stage hazard or a damage-over-time effect removes it too.

Then `gm_pl_vanish`: the pull stops at once (a target lifted off its floor is put on the floor under it or let fall),
his own fallback hit is removed, his VAR_28 9 tells the stand, his state is cleared (the move can be used again once
he can act). The stand (`pl_vanish`): its hit removed and its wind killed on that frame, the summon flash at its chest,
his VAR_28 back to 0, then 6 frames shrinking (to 0.2 of its size) and removed: a quick fade, not a pop. A KO does the
same (v28: removed at once). A hit before the move starts doesn't remove the stand made after it; a hit landing on the
move's first frame removes it on the second. If he was hit before the stand found him, it doesn't report and vanishes
on the frame it finds him.

### The hold pulls sooner (H)

The user: "make Platinum's hold version have less time before pulling". The hold's hit and the pull's first frame,
`gm_pl_hold_hit()` (gigamac.c) = `HOLD_HIT` (tools/gigamac_down_special.py, the stand's HoldR script and motion; the
two must match), cut by a third:

| the hold's pull starts | v25 - v28.1 | v28.2 |
|---|---|---|
| his move frame, from the special button's press | 58 | 39 |
| the stand's own frame, from its spawn (made on his frame 1, its frame 0 there) | 57 | 38 |
| frames after the hold is decided (the button still held on frame 8) | 50 | 31 |

Still after he can act (31) and still slower than the tap (its hit on 26, pulled 26 - 33, unchanged). Retimed with it
(all derived from the one constant; the old column is v28.2's other changes on the old timing):

| the hold | hit on 58 | hit on 39 (v28.2) |
|---|---|---|
| the pump (the stand's HoldR: Down Taunt 46 -> 54) | guard held to stand frame 49, the punch 49 - 57, landing on 57 | guard to 30, the punch 30 - 38, landing on 38 |
| the wind's first wave (stand frame), then every 13 | 57 | 38 |
| the stand's sound (SFX 0x82B001D, its script's FRAME hit - 3) | his frame 55 | 36 |
| the pull (a near target: 10 frames; the 40-frame cap) | 58 - 67 (58 - 97) | 39 - 48 (39 - 78) |
| its hit out (42 frames at most, removed at the pull's end + 2) | 58 - 99 | 39 - 80 |
| no grab / no shield window (from his actionable frame to the pull) | 31 - 57 | 31 - 38 |
| the stand out (HoldR's length), 90 frames (1.5 s) after a 10-frame pull | 156 frames | 137 frames |
| gone; the ground move usable again (`gm_pl_len`) | his frame 158 | 139 |

### The wind (F)

v28's one stretched gust becomes waves of pieces (platinum.c `pl_wave`; tools/gigamac_down_special.py `wind_pieces` /
`wind_waves`): each piece the same common wind (PtcCommonMagicpotWind, white) at size 2.2 (v28's 1.6), set out ahead of
the stand at two heights (10 and 40 over his floor) in the fighters' plane (no depth offset), blowing back toward the
stand along the stage (YRot 180) over 66, each piece living 26 frames. Tapped: 4 a wave, at 68 / 125 ahead (together
2 - 125: the tap's reach); held: 10 a wave, at 68 / 124 / 180 / 236 / 292 (together 2 - 292 ahead of the stand: about
the camera's width). A wave on the hit's frame (the pull's first) and every 13 frames to the pull's last, each where
the stand is then; live at once: tapped 4, held 10 (a 10-frame pull) to 20 (two waves overlapping, up to the 40-frame
pull's 4 waves). Killed with the stand (its end, his hit, his KO). Size 2.6 with a wave every 9 frames was tried first:
seen from the game camera the rings merged into a white wall over the stage, so it is 2.2 every 13.

From the effect file (common.010d0000 .ptcl, read in v26 / v28): its particles are rings around their travel (type-4
directional mesh particles), and each emitter tilts them 20 degrees about the effect's X (rot_init 0.349). They can't
be streaks lying along their travel. With ZRot 90 on the call that tilt turns into the depth, so the rings stand
upright on the fighters' plane (no slant across the stage) and sweep in side-on along X; seen from the game camera they
are tall arcs travelling toward the stand. Tested: the travel has no Y or depth part, the rings' plane no Y part; the
fx_render simulation (`--common-fx`) has their centres on the plane at 10 / 40 up, rings up to +-59 across by the end of
their travel, covering the reach.

### Files, checks

Package GigaMac_v28.2.zip, over v28.1 (only the changed files):
`script/msc/gigamac.mscsb` (4b2c26d9), `script/msc/platinum/platinum.mscsb` (bd62bb48),
`script/animcmd/body/game.bin` (33b7d177: v28.1's 184ca95a with only 0x281, the finisher, changed),
`script/animcmd/weapon/platinum/game.bin` (420829de: the four scripts' hit numbers for the smaller scale, the hold's
42 frames, the hold's hit on 39), `motion/platinum/main.pac` (308571e1: HoldR / HoldL retimed for H, 137 frames; v28's
24371a60; TapR / TapL unchanged), `script/animcmd/weapon/platinum/sound.bin` (8f2dd78b: the hold's sound on 36; v25's
59cd6452), README.txt and previews. Unchanged: main.pac (719cd985) and the stand's model.

Tests: `gigamac_dspecial_msc_test.py` 339 ok / 0 failed (341 with `--common-fx`), `gigamac_uspecial_msc_test.py` 136 / 0, `gigamac_platinum_hit_test.py` 11 / 0, and his other suites unchanged and passing (specials 112, walk 35, bomb 228, solid 60, air run 121, dash 50, tread 20, neutral special 172, nair 35, jab 16); `msc_stack_check.py` 0 of 2767 scripts, globals 127 of 128; `port_check.py gigamac` over v3 - v28, v28.1, v28.2: 0 errors. Previews: _floors (the finisher on each floor, v28.1 / v28.2), _reach (who the hold takes, the
cutoff), _follow, _size (before / after by him), _vanish, _pump (the pump landing on the pull: tap 25, hold 38), _wind_game_tap / _hold (the game camera and an oblique view
at the pull's start / middle / end), _wind_extent.

Not confirmed in game: the stand following at 0.4 a frame (feel); the wind's look at size 2.6 with ZRot 90 (the
simulation is fx_render's, from the emitters' data); the vanish's shrink (PostureModule 0x2713 on an article every
frame, as v24's scale); that a grab's capture status reaches his MSC's global4 or 0x0F0000A2 on the grab's frame.

## GigaMac v28.3: the up special's lunge (no drift, 1.4 x, the angles raised, the forced release at 80, a smaller shockwave without its blue marks); the air down special's knockback and punch timing; grounded down special: only the wind sound; Platinum fades and sits further back

The user (relayed): "make it so Giga Mac can't drift during up special during the lunge and increase the duration of
the lunge as well as distance by 1.4x"; "adjust the angles slightly on up special's lunge, they all are slightly lower
than they should be"; "force up special to release opponents from the loop into forward throw after 80 frames";
"make grounded up special's shockwave hitbox slightly smaller, leave the effect the same"; "remove the blue marks from
the ground start shockwave"; "give Giga Mac's air down special more knockback (at least a bit more than enough to
send into tumble) and make the shockwave only happen after he does the punch in midair. The falling hitbox should also
be timed to the punch. Also please remove the invulnerability from all versions of down special and remove all sounds
except for the wind sound from grounded down special"; "make Platinum fade away shortly after down special finishes
the pull and make Platinum moved further into the back layer of the camera, more behind Giga Mac". No exe change.

### The up special's lunge (gigamac.c `gm_uh_leap`, `gm_uh_lunge_n`, `gm_uh_lunge_x`; tools/gigamac_up_special.py)

The lunge is the take-off (motion 14) to the arms closing (the grab box's end). v28.2: 12 frames (motion 14 - 25), its
speed along the angle with a rising gravity to the apex, air control from the apex (12 / 9 / 7 frames after the
take-off: the mid and low leaps drifted in the grab's last frames). v28.3:
- 17 frames (motion 14 - 30, x 1.42; `gm_uh_lunge_n`), the distance at its end x 1.400 (`gm_uh_lunge_x`: 59.47 /
  72.19 / 72.29 for high / mid / low). X constant (distance / 17 a frame); Y along the angle, slowing to 0 on the
  lunge's last frame (gravity Y / 17): the peak at the lunge's end, its height following from the angle.
- No air control and no fast fall through it: energy 2 off, and 0x162 never runs the fast-fall check. The stick
  still picks the angle at the take-off (up 60, neutral / forward / back 45, down 32).
- The grab box (game script 0x279) on motion 18 - 30 (v28.2 18 - 25): out until the arms close. The leap's motion
  stretches CatchDash 4 - 16 over the 17 frames (71 frames, v28.2 66); the hold's lead-in, built from the leap's
  frame 18, is rebuilt with it.
- The hand-over on motion 31 (v28.2 the apex, motion 26 at most): X x 0.15, his own gravity, his air control back. A
  whiffed landing is still LandingFallSpecial 30 (the user's v28 value; he lands later now: below). Once an airtime
  (VAR_15 / VAR_17) unchanged. No landing: Fall 56 frames after the take-off (the motion's end).
- The angles: the take-off frame's own travel is the angle exactly (Y = X tan(angle) x 17 / 16: the game applies that
  frame's gravity before the move). v28.2's X x 1.2 (v28) with Y kept had flattened it to 53.0 / 36.8 / 24.3.

From the ground, the stick let go after the take-off (tools/gigamac_uspecial_msc_test.py section D; units from the
take-off point):

| angle (stick) | path angle v28.2 -> v28.3 | lunge frames | distance at the lunge's end | peak height | landing X (frame after take-off) |
|---|---|---|---|---|---|
| high (up) 60 | 53.0 -> 60.0 | 12 -> 17 | 42.5 -> 59.5 (x 1.400) | 28.6 -> 51.5 | 56.6 (33) -> 77.3 (51) |
| mid (neutral / forward / back) 45 | 36.8 -> 45.0 | 12 -> 17 | 51.6 -> 72.2 (x 1.400) | 18.6 -> 36.1 | 63.6 (28) -> 89.4 (44) |
| low (down) 32 | 24.3 -> 32.0 | 12 -> 17 | 51.6 -> 72.3 (x 1.400) | 10.1 -> 22.6 | 58.8 (20) -> 85.0 (37) |

The take-off speed's direction is 61.5 / 46.7 / 33.6 (v28.2 55.3 / 39.8 / 27.5). The path curves under the angle's
line after the take-off (the rising gravity): the straight line from the take-off to the lunge's end is 40.9 / 26.6 /
17.4 degrees (v28.2, to its apex: 33.9 / 22.4 / 13.5). The angles win over the peak height (51.5 up on the high leap,
1.8 x v28.2's 28.6). Raising them further was not done: the take-off already matches 60 / 45 / 32.

Tests (section Q): both facings, all three angles, the stick held left, right, up, down or flicked down (the fast
fall's input) through the lunge: X / Y and speeds identical to the stick let go (difference 0), energy 2 off, no
fast fall; drift back from motion 31 (1.65 ahead / behind 10 frames later with the stick held forward / back); the
MSC's lunge and box frames match the game script's. Section D: 17 / 12 = 1.417 and the distance 1.400 (1.4 +- 3 %),
the angles within 0.01 degrees (+- 1.5 allowed). The link (section R) still catches in all 44 cases.

### The forced release (`gm_uh_hold_max()` = 80)

The hold (0x15F in the up special's mode) counts its frames from its first (VAR_23). On hold frame 80, still in the
air with no press, he does the weak forward throw (0x291), the pressed release's own path (`gm_uh_weak_start`: the
motion from frame 1, his gravity x 0.5, the use given back, the victim thrown by 0x291's game script: the same
knockback, 0.65 x the forward throw's). A landing first plays the finisher (0x281) as before. Tested both facings
against a pressed release (the same calls through the throw).

Is 80 longer than his usual falls? Yes: the hold's length by the drop under the catch (a leap's catch, no press):
31 under: the finisher on hold frame 42; 61 under: 55; 101 under: 73; 121 or more under: released on 80. Only a catch
roughly 105 - 120 or more over the floor below (off stage, or from high over the stage) reaches it.

### The grounded shockwave (gm_uh_wave)

- Its box (ids 0 ahead / 1 behind, 3 / 4 frames) x 0.85, offsets included: radius 10 -> 8.5, Y 6 -> 5.1, Z 3 - 18 ->
  2.55 - 15.3 (model units). Reach 28 -> 23.8 each way and 16 -> 13.6 up; in the world (his scale 1.09) 30.5 -> 25.9
  and 17.4 -> 14.8. Damage, angle and knockback unchanged; the effects unchanged in size.
- The link still holds: every spacing it hits is caught (section R, 44 cases, the edge case now 25.5 ahead; v28.2
  27). No longer hit (v28.2 hit and caught them): a target's feet 26 - 30 ahead on the floor or 12 up, and anyone 16
  up at any distance (its top is 14.8 up). Nothing it hits goes uncaught, and nothing new is hit.
- The blue marks (the user's screenshot 90.png): common effect 0x1000001 PtcCommonHitNormalShockWave, his own
  EffectModule call at his feet (its streak particles' second colour 0 / 184 / 255, blue). Removed from gm_uh_wave; the
  dust (0x1000006 at his feet and 14 either side) and the grey quake (0x1000038, colours 117 / 115 / 99 to 33 / 33 /
  31) stay. Both facings use the same calls (world-placed, unturned). The finisher (0x281) still uses 0x1000001: not
  the ground start.

### The air down special (0x28D, gm_dl_*)

- Knockback: the body hit (ids 0 / 1, 12 %, 45, KBG 75) BKB 45 -> 70; the landing hits (6 %, 120 toward him, KBG
  30) BKB 60 -> 85. At 0 % (the knockback formula with the hit's own damage):

  | | body v28.2 -> v28.3 | landing v28.2 -> v28.3 |
  |---|---|---|
  | Bowser (weight 135) | 66.0 -> 91.0 | 66.3 -> 91.3 |
  | Mario (98) | 67.4 -> 92.4 | 66.4 -> 91.4 |

  Tumble (over 80) at every percent and weight; damage, angles and KBG unchanged.
- The punch: SpecialAirLw's right fist is behind him through motion 17, passes him on 18 and is fully out on motion 19
  (move frame 20). The falling hitbox and the fall now start there (`gm_dl_start()` 20, v28.2 18 = motion 17).
- The shockwave only after the punch (read first: the shockwave is the landing's own: SpecialLwHit's effects and
  quake and the landing boxes, played on any landing in the slam): a landing before move frame 20 (no punch yet)
  goes to LandingFallSpecial for 40 frames (`gm_dl_early_lag`, the slam landing's own length) with no shockwave, no
  landing boxes, no quake. From the punch on, the landing is the shockwave as before.
- Its sounds (0x82B0029 / 0x82B0010 on frame 17, the landing's 0x120 / 0x82B003B) unchanged.

### Invulnerability: none found to remove

Every version (tap 0x285, hold, air 0x28D, its landing 0x289, the stand) was read: the game / effect / sound /
expression scripts have no Body_Collision, Body_State_Set, Set_Bone_Intangibility, armour or counter flag (the counter
flag 0x2100000E only in the unused 0x286 / 0x287); status 0x155 (pre / main / loop / end) and the 34 functions it
reaches make no HitModule / DamageModule call; the stand's MSC none either. The status's pre StatusModule(0x2713, ...,
0x1432, 0, 0x400, 0x1000) is Little Mac's vanilla (log mask, status attributes, power-up bit: no invincibility). Tests
I1 / I2 (tools/gigamac_dspecial_msc_test.py) now fail if any of these appear. What may read as invulnerability: the
summon's purple flash on him, the stand taking no hits (it has no hurtbox) and the side special's guard point (left
alone).

### Grounded down special: only the wind

Removed: body sound 0x285's Sound_Effect 0x82B001B (Special_L01, a 0.28 s chime on the summon). Kept: the stand's
0x82B001D (Special_N01, the 2.25 s wind, its sound.bin on the pull). Tap and hold play only that. The MSC plays no
sound in the move. Not changed: the hit sounds of the stand's hitbox (its hitbox's sound field, played by the game on
a hit) and the air version's.

### Platinum fades (platinum.c `pl_fade_out`) and sits further back

- The fade: 10 frames after the pull's last frame (`gm_pl_fade_after`), 16 frames (`gm_pl_fade_n`), then removed.
  No alpha to set on an article's model in Smash 4's MSC / ACMD (its materials' alpha is its textures'; a colour
  overlay changes its colour, not its opacity), so it is a dither in time: shown on a falling share of the frames
  (error diffusion: ###.##.#.#..#..., 8 of 16), the closest look. Tap and hold alike.

  | | pull | fade (his frames) | removed (v28.2) | the move free again (`gm_pl_len`; v28.2) |
  |---|---|---|---|---|
  | tap | 26 - 33 | 43 - 58 | 59 (56) | 61 (58) |
  | hold, 10-frame pull | 39 - 48 | 58 - 73 | 74 (137) | 76 (139) |
  | hold, 40-frame pull | 39 - 78 | 88 - 103 | 104 (137) | 106 (139) |

  The hold no longer stays 1.5 s after the pull. The wind (only in the pull) and the follow (to the removal) are
  timed from the same frames. Being hit still makes it vanish as v28.2 (the flash and the shrink), also mid-fade.
- The depth: the article at Z 0 (v28.2 -6) and its model 16 behind it (tools/gigamac_down_special.py STAND_DEPTH: an
  offset in RotN, TransN's only child, every frame of its four motions; the left motions mirrored): 10 further back
  than v28.2. X / Y follow unchanged; its hitboxes and wind at Z 0 (on the fighters' plane). Giga Mac draws in front
  where they overlap (preview _dspecial_depth: one depth buffer, him at 2.6, the stand at -13.7). The summon / vanish
  flash moved with the model ((13.68, 1.89) on bone 0, mirrored facing left).

### Files, checks

Package GigaMac_v28.3.zip, over v28.2 (only the changed files): `script/msc/gigamac.mscsb` (8026fa55),
`script/msc/platinum/platinum.mscsb` (eb531d61), `script/animcmd/body/game.bin` (8e90484e: only 0x279's grab box),
`script/animcmd/body/sound.bin` (4a3093a9: only 0x285's chime gone), `motion/body/main.pac` (60bac214: 0x279 and
the hold's lead-in), `motion/platinum/main.pac` (ee244c60: the model 16 back), README.txt and previews. Unchanged:
the stand's scripts and model, his effect / expression scripts.

Tests: `gigamac_uspecial_msc_test.py` 190 ok / 0 failed, `gigamac_dspecial_msc_test.py` 360 / 0 (with
`--common-fx`; 358 without), `gigamac_platinum_hit_test.py` 11 / 0, `gigamac_airrun_msc_test.py` 122 / 0
(its F check split: a landing before the punch is LandingFallSpecial, after it the slam's landing), and his other
suites unchanged and passing (specials 112, walk 35, bomb 228, solid 60, dash 50, tread 20, neutral special 172,
nair 35, jab 16); `msc_stack_check.py` 0 of 2770 scripts, globals 127 of 128; `port_check.py gigamac` over v3 - v28,
v28.1, v28.2, v28.3 (30 packages): 0 errors, 18 warnings, 10 notes. Rebuilds byte-identical (the MSC, both
generators' outputs). Previews (tools/gigamac_v283_preview.py): _uspecial_angles (v28.2 / v28.3 paths with the
angle lines), _uspecial_wave_box, _uspecial_wave_fx (the game camera, both facings, beside the screenshot),
_dspecial_depth (game camera both facings, oblique), _dspecial_fade (tap and hold), _dspecial_slam (+ _kb).

Not confirmed in game: the dither's look (a flicker rather than a fade at 60 fps); the stand's depth in the game's
perspective camera (drawn orthographic: 16 back also draws it slightly smaller and shifted toward the screen's
centre); that the game draws 0x1000001 as the screenshot's streaks (fx_render draws them as specks); the article
at Z 0 against v28.2's -6 for its 3D hit overlap (the fighters are at Z 0, so it is nearer them now).

## GigaMac v28.4: grounded down special's sounds (his down smash voice, a common wind) and pull effects (dust toward Platinum, a grey cone); the up special's forced release at 50; the jab steps in to touching range

The user (relayed): "Please remove the sound effects from grounded down special on giga mac and just make it his down
smash voiceline and a common wind sound effect. Also please use a dust effect towards Platinum and a gray cone instead
of the current effects for the pull"; "make Up special's loop force the forward throw after 50 frames"; "make Giga
Mac's jab advance him forward during before the attack enough that his body would be touching Marth's" (screenshot
91.webp). On v28.3 they also reported "He's a wall during jab": v27's jab solidity (below), kept at their choice.
No exe change.

### Grounded down special: the sounds

- The summon (body sound 0x285, tap and hold): his down smash's voice alone, `Sound_Effect 0x82C0006` (AttackLw4's
  first sound, its voice: AttackLw4 plays 0x82C0006, 0x82B003B, 0x82B0009). v25 - v28.3 played nothing there.
- The pull: the common bank's wind, label 0x15E (`snd_se_common_C_tornado` of snd_se_joucyu: the only wind in the
  resident common bank, a looped whoosh), played by his MSC (gigamac.c `gm_pl_wind_se`; a fighter plays the common bank,
  as gm_uh_wave's 0x120 does) from the pull's first frame (the hit's, the first wave) to 12 frames after its last
  (`gm_pl_wind_tail`: the last wave's dust still out), and stopped early with the stand (its end, his being hit, his KO:
  `gm_pl_reset`). Tap: played on his frame 26, stopped on 46 (its pull 8 frames + 12); hold:
  played on 39, stopped 12 after its pull's last (61 for a 10-frame pull, 91 for 40).
- The stand's sound.bin: its four motions' scripts empty (v25 - v28.3: the wind 0x82B001D, Little Mac's Special_N01).
- Not changed: the air version's sounds (0x28D, its landing 0x289), the hit sounds of the stand's hitbox (its hitbox's
  sound field, played by the game on a hit).

### Grounded down special: the pull's effects (tools/gigamac_down_special.py `pull_pieces`; platinum.c `pl_wave`)

Every wave (the same frames as v28.3: every 13 from the pull's first, tap 25, hold 38) now places, from the stand
(world, unturned: the same calls both facings, mirrored by the article's facing), instead of v25 - v28.3's wind
(PtcCommonMagicpotWind):

| piece | effect | where (ahead of the stand) | size | colour |
|---|---|---|---|---|
| dust | common 0x1000009 (PtcCommonDashSmoke, model EffCommonDashSmoke) | on his floor at 44 / 83 / 122 (tap), 44 / 94 / 144 / 193 / 243 / 292 (hold) | 1.2 | 255 / 255 / 255 (its own grey-white) |
| cone | common 0x1000001 (PtcCommonHitNormalShockWave, model EffCommonHitNormalShockWave) | its apex 12 ahead at the hitbox's height | 0.9 (tap), 1.0 (hold) | 150 / 150 / 150 |

- Why the dash smoke: its model's three puffs travel along the effect's -Z as they fade (Z -5 .. +6 at age 0, -47 ..
  -6 at age 6, gone at age 9), so with YRot 0 placed ahead of the stand they blow in toward Platinum, on the floor, in
  the pull's direction; at 1.2 a puff is seen to 56 behind its origin, so the nearest (44) reaches the stand's front and
  each overlaps the next. The farthest is at the pull's reach (the tap's hit capsule's end 122; the hold's far pull
  292, as v28.2's wind). Its materials are neutral (gain 1, 1, 1): it draws its own dust grey.
- Why the cone: 0x1000001 is the common bank's only cone (its `impact2` a cone from its apex at the origin along +Z,
  radius 17 at 67 out; `impact1` a flat card +-44 to 58 out; `wind1` a wave arc travelling out to 127) - the v20 one
  (neutral special) the user saw white. YRot 0 with its apex at the stand: it opens away from Platinum along the pull,
  its wave reaching the pull's hit capsule's end (tap 12 + 114 = 126 over 122; hold 139 over 136; one cone, not
  stretched to the hold's far pull: its height grows with its length).
- **The grey (caveat):** the colour call multiplies the effect's own colours; this cone's materials are tinted
  (NU_effColorGain per frame: `impact2` 1.58 / 1.4 / 0.59 yellow, `impact1` 1.09 / 0.82 / 1.6 violet, its sparks white
  with a blue edge). No single colour makes them a neutral grey: 150 / 150 / 150 darkens them evenly (the preview: a
  muted yellow core, violet cards; the sparks dark teal); per-channel colours that grey the core turn the cards blue;
  v20's 765 clamps every channel to white. Every neutral-gain model in the common bank (dash / run / action / attack /
  horizontal / vertical smokes, the whirlwinds, scratch) is a smoke or streak, not a cone. If the in-game look isn't
  grey enough, the options are 765 (white, like v20's) or a grey smoke fan (0x1000020 attack smoke) in its place.
- The summon flash and the fade (v28.3) unchanged. Both pieces are killed with the stand (its end, his hit, his KO:
  `pl_remove` / `pl_vanish`, EffectModule 0x2723). At most 4 (tap) / 7 - 14 (hold) pieces out at once.

### The up special's forced release at 50 (`gm_uh_hold_max()` = 50, v28.3 80)

On hold frame 50, still in the air with no press, he does the weak forward throw (0x291) as before; a landing first is
still the finisher (0x281, a landing on frame 50 included). Which falls now get the forced throw: the hold's length by
the drop under the catch (a leap's catch, no press; tools/gigamac_uspecial_msc_test.py section Q):

| drop under the catch | v28.3 (80) | v28.4 (50) |
|---|---|---|
| 23 | finisher, hold frame 38 | finisher, 38 |
| 31 | finisher, 42 | finisher, 42 |
| 41 | finisher, 46 | finisher, 46 |
| 49 | finisher, 50 | finisher, 50 (a landing on frame 50 is still the finisher) |
| 51 | finisher | **forced throw, 50** |
| 61 | finisher, 55 | **forced throw, 50** |
| 81 / 101 | finisher (101: 73) | **forced throw, 50** |
| 121 or more | forced throw, 80 | forced throw, 50 |

So the forced throw now comes on any catch about 50 or more over the floor below (v28.3: about 105 - 120 or more,
i.e. off stage). From flat ground the mid and low leaps always land first (their peaks 36.1 / 22.6 up); the high
leap (peak 51.5) is the borderline: caught at its very top he gets the throw instead of the finisher. A catch over a
lower floor (off a platform, toward the ledge) or off stage gets the throw. Tested both facings (a hold that never
presses and never lands: the weak forward throw on hold frame 50, the same calls and knockback as a pressed release).

### The jab steps in (gigamac.c `gm_jab_step`, `gm_jab_room`)

- Measured from the screenshot (91.webp, Smashville): 4.3 px a unit (Smashville's main floor, 139.3 wide in
  XVillage00.lvd, 625 px along its front edge; checked against his Wait pose: 23.2 tall = 96 px, 21.7 wide = 93 px).
  His centre at x 490, Marth's body 615 - 640: the centres 32.0 apart, his front (13.3 ahead of his centre, the Wait /
  jab-start pose shown) 15.7 from Marth's back (Marth's half width 2.9).
- Jab 3 (status 0x25, motion attack13, MOTION kinetics) already moves him 5.4 forward by its hit (its TransN, x his
  1.09). The step adds 10 (`gm_jab_d`): 15.7 - 5.4 = 10.3, so at the hit his front is 0.4 from Marth's back (the
  centres 16.6 apart, v28.3 26.6), and the hitboxes reach 15.3 ahead of his centre (past Marth's back at 13.7).
- Eased (smoothstep on the motion frame, from -0.8 to the hit's 1.6): 2.59 / 4.81 / 2.59 on move frames 2 / 3 / 4, all
  before the hit (move frame 4); none after. The hitboxes' frames, the hit's timing and the repeat are unchanged (tested
  against v28.3: out on frame 3 of the game script, removed on 5, the next jab on frame 34 with A held).
- It stops at ledges (never past his floor's end: `gm_sl_edge`) and at fighters: never nearer than the solid rule's 12
  between centres (less 2.2 for Jab 3's own travel still to come). It never shoves anyone. Fighters behind him, on a
  platform, or passing through (rolling, `gm_sl_passes`) don't stop it. Only on the ground, only in the jab; every
  jab (a repeat steps again from its motion's frame 0).
- Its step is a set_pos on his X each frame (as the solid rule's hold), after `gm_solid_update` in func_82; its state
  (the step made so far, the motion frame last seen) in New_Var slots 3 / 4 (`gm_nv`; the globals stay 127 of 128).
- **The jab solidity (v27, unchanged):** in the jab he is solid (`gm_sl_jab`, the user's v27 request): fighters can't
  pass through him, the "wall" reported on v28.3. The user chose to keep it. New in v28.4: in the jab his own advance
  (Jab 3's travel and the step) is held at a fighter (as at a wall) instead of pushing them, so a fighter within reach
  is no longer shoved forward by Jab 3's 5.4 (v27 - v28.3 pushed them by it).

### Files, checks

Package GigaMac_v28.4.zip, over v28.3 (only the changed files): `script/msc/gigamac.mscsb` (cb468a9c),
`script/msc/platinum/platinum.mscsb` (45fbac2d: the pull's dust and cone), `script/animcmd/body/sound.bin` (2189948d:
only 0x285's voice), `script/animcmd/weapon/platinum/sound.bin` (5e588971: emptied), README.txt and previews.
Unchanged: his game / effect / expression scripts, both main.pac, the stand's model and other scripts, the vl file.

Tests: `gigamac_dspecial_msc_test.py` 365 ok / 0 failed (with `--common-fx`; new: W1 / W2 the wind sound's play /
stop, S3 the voice and the emptied stand sound.bin, P2 / P3 / E the dust and cone calls, kills and reach),
`gigamac_uspecial_msc_test.py` 190 / 0 (Q: the release on hold frame 50 both facings, the drop table; the hold tests'
catches lowered to 15 so they land before 50), `gigamac_jab_msc_test.py` 45 / 0 (J6: the step on open floor both
facings, the screenshot's spacing, Marth 12 - 36 ahead both facings with no shove, behind / on a platform / rolling,
ledges 4 / 9 / 30 both facings, a repeat, air / Wait / walk; the hit's frames and the next jab against v28.3), and
his other suites passing (specials 112, walk 35, bomb 228, solid 60, air run 122, dash 50, tread 20, neutral special
172, nair 35, platinum hit 11; `gigamac_airrun_msc_test.py`'s Sim now resets its runaway guard every frame: the dash
test's 1700-frame run had passed the 2,000,000 steps counted over the whole run). `msc_stack_check.py` 0 of 2781
scripts, globals 127 of 128 (platinum 0 of 80). Rebuilds byte-identical (both MSC files, the generator's outputs).
`port_check.py gigamac` over v3 - v28, v28.1, v28.2, v28.3, v28.4 (31 packages): 0 errors, 18 warnings, 10
notes (as over v28.3).

Previews (tools/gigamac_v284_preview.py): `_dspecial_pull` (tap and hold, both facings, the game camera: the stand,
the dust and cone with their .efc models, the pull area outlined, the hold's far pull), `_jab_step` (the screenshot,
then v28.3 / v28.4 both facings at the hit's frame with Marth at the screenshot's spacing, the hitboxes).

Not confirmed in game: how grey the cone reads (above); the wind's loudness against the voice; the dust's look at the
hold's far end (drawn from the common file's emitters and model).

## GigaMac v28.5: the down special's pull cone made truly grey (his own effect bank)

The user wanted a GREY cone for the grounded down special's pull. v28.4's (common 0x1000001 at colour 150 / 150 / 150)
drew a muted yellow / violet cone with blue-edged sparks: the colour call multiplies, and that effect's own colours are
tinted. v28.5 draws a neutral grey copy of it from Giga Mac's own effect bank. Nothing else changes: the dust, the
timing, the cone's size, place and call colour are v28.4's. No executable change.

### Where the copy lives: his own bank 0x349 (`tools/gigamac_grey_cone.py`)

- Kind 0x49 already loads an effect folder of its own, natively: the game adds `fighter/gigamac/effect/gigamac/` and
  registers bank 0x300 + kind = 0x349 from `gigamac.010d0000.efc` / `.ptcl` there. base_effects then repeats both for
  the base (Little Mac's 0x329, which his ACMD uses). See `tools/base_effects_cave.py` and docs/kind-expansion.md;
  Supamario's 0x341 works the same way. v3 - v28.4 shipped no file there; v28.5 ships the bank.
- So the copy touches no shared file. Common 0x1000001 (Little Mac's and everyone's hit shockwave) and Little Mac's
  bank are unchanged.
- The bank holds one effect, **0x3490000** (entry 0, flags 0 as common's entry):
  - emitter set 1, `PtcGigamacShockWaveGrey`: common set 128's three spark emitters, with their shaders, textures and
    shader parameters (no key animations or primitives: they use none);
  - model `EffGigamacShockWaveGrey`: a copy of `EffCommonHitNormalShockWave`.
- The tool builds the bank from the user's common bank: `gigamac_grey_cone.py COMMON/common.010d0000 OUT`.

### The grey

- Every colour in the copy becomes its Rec. 601 luminance (0.299 R + 0.587 G + 0.114 B) on R, G and B, alpha kept, so
  each part keeps its brightness and loses its hue. That covers:
  - the model's NU_effColorGain: model.mta per frame and model.nud's static values. impact2 1.58 / 1.4 / 0.59 becomes
    1.36 grey, impact1 1.09 / 0.82 / 1.6 becomes 1.0, wind1 1.2 stays 1.2 (its lavender end goes grey);
  - the sparks' two colour tracks. Their cyan / blue second colour, v28.3's "blue marks", becomes grey 0.54 - 0.74.
- Kept byte for byte: the textures (BC3 0x15000016 / 0x15000017, already grey: at most 7 of 255 between channels,
  same ids and images as common's, so they don't clash), the vertex colours (127 - 134 grey), the shape and the
  animation.
- The MSC (platinum.c `pl_wave`) calls 0x3490000 where v28.4 called 0x1000001. The call is the same: apex 12 ahead
  of the stand at the hitbox's height, size 0.9 tap / 1.0 hold, colour 150 / 150 / 150, so the cone draws a darker
  grey. `pl_remove` / `pl_vanish` kill it with the dust.
- Drawn by fx_render at colour 150 on black, ages 2 - 14, each lit pixel's mean channel spread: 0.8 / 0.8 / 0.8 /
  0.4 / 0.3 (grey), against v28.4's 86 / 79 / 51 / 53 / 32.

### Files, checks

Package GigaMac_v28.5.zip, over v28.4 (only the changed files):
- `script/msc/platinum/platinum.mscsb` (3f7dec40: the cone's id), new;
- `effect/gigamac/gigamac.010d0000.efc` (ac6400b1), new;
- `effect/gigamac/gigamac.010d0000.ptcl` (3133d96e), new;
- `effect/gigamac/model/EffGigamacShockWaveGrey/`: model.mta 5ada7fdc and model.nud 77b867cc (greyed); model.nut,
  .omo, .vbn, .xmb as common's;
- README.txt and previews.

His MSC, scripts and motions are unchanged. The game files are generated, not committed: the bank from the user's
common bank, the MSC from the C.

Tests:
- `gigamac_dspecial_msc_test.py` 370 ok / 0 failed (with `--common-fx` and the new `--own-fx`). New section C:
  - C1: the cone is 0x3490000, not 0x1000001;
  - C2: the bank's entry, set and model;
  - C3: every colour key and gain R = G = B;
  - C4: `effect_ref_check.py`'s model checks on it: no ERROR; the 4 WARN are the vanilla shape's own (open cone,
    flat cards, squashed at its last frames);
  - C5: the drawn spread above.
  The v28.4 checks (dust, waves, kills, timing) are unchanged and pass.
- `effect_ref_check.py gigamac` on the install finds no ACMD ids to check (the cone is called from the MSC only),
  hence C4.
- `port_check.py gigamac` over v3 - v28.5: 0 errors, 18 warnings, 10 notes (as over v28.4; 190 installed files).
- The bank rebuilds byte-identical; so does platinum.mscsb.

Previews (`tools/gigamac_v285_preview.py`):
- `_dspecial_pull`: as v28.4's, with the grey cone; the pull area is outlined only, so the grey isn't tinted by the
  overlay;
- `_cone_grey`: v28.4's cone over v28.5's, ages 2 - 14.

`tools/gigamac_v284_preview.py` still draws v28.4's cone (0x1000001) when it isn't given the bank.

Not confirmed in game:
- that the game loads the new folder (the same native path as Supamario's own bank; with no file there before, the
  registration had nothing to load);
- that the copied sparks and model draw as common's do (same shaders, textures, data).

## Select screen

`tools/gigamac_css_data.py` (rows 67 kind 0x49, melee.msbt `MmelChara*_01_Gigamac`, portraits rendered from his
model; chr_10 brightened: gamma 0.65, gain 1.12 on luminance). The grid: the user's `ui/lumen/chara/chara.lm` (96
face slots, 5 rows) with frame num_066 rewritten by `python3 -I tools/chara_layout.py IN OUT --first 66 --last 66
--style user5c` (rows of 14 / 13 / 14 / 13 / 12, the last row centred, random right after the Mii tile; every other
frame and their styling kept). The small icons with gaps that gave (user: "The CSS is still extremely small", "In
previous versions all of the icons were connected") came from the face symbol: the file's 66-75 frames place
vanilla's 0x251, half as wide as the 0x249 its 57-65 use. CSS icons v2 (the same command; `--face-char auto`, the
default, keeps 0x249 for num_066) is num_065's connected look plus one icon; CSS big icons v1 (`--style big`, 0x251
at 1.12 in 4 rows) is superseded. `chara_layout.py`'s docstring lists the symbols per range and the `big` sizes
(0x249 in 4 rows: 0.848). `port_check.py` R6 checks the grid the installed database and layout give (WARN on a
smaller face symbol than the count before). `gigamac_build.py css-preview` draws it.

## Kirby

`kirby.c`: kind 0x49 is copied as Little Mac's copy with Giga Mac's own game scripts (`gmcopy_*`, marker 0x49), KO
punch included; trait Juggernaut. `fighters/kirby/specials.md` "Added: Giga Mac copy".

**kirby_copies_v1 (Kirby's package):** the copy's neutral special is now his **Flash Fist** (v18+; it had bound his
empty v18 game scripts: no hitbox, and Little Mac's lunge at a full charge). Kirby's `0x213` / `0x217` (his `0x157` /
`0x15B`) run `gm_ns_*`'s move with his numbers (`kirby.c` `gmk_*`): the startup to frame 19, the pull boxes at 1, the
line at 2 / 3 (17 %, 48 degrees, KBG 75, BKB 80, r 6, to 1010 ahead), gone at 6, the 0.729 recovery to 49, the air
stall, the quakes, the flash, and the blue effects with v21's beam and v22's slash, at Kirby's fist. Kept: the KO punch
(`0x219`, his KO Uppercut script) and Little Mac's hat (no Giga Mac hat exists). Left out: his body boxes / clank win
(`gigamac_nspec_cave.py`, kind 0x49 only: Kirby's line has Clang 0), the shield stun / slide, the burst sound. Trait
Juggernaut (unchanged). Nothing of Giga Mac's own files changes. `fighters/kirby/specials.md` "Giga Mac copy".

## Not confirmed in game / approximated

- The KO meter and KO Uppercut for kind 0x49 (Little Mac's code reads them by kind in places).
- The Final Smash without a transformation (status, camera close-up), and its numbers (x 1.3 is a design choice).
- vl group choices where Giga Mac's file has a different shape (groups 12, 16); the custom moves use Little Mac's values.
- The KO voices' labels (by name in his bank); Shadow Flare's target table has no row for 0x49 (port_check F1).
