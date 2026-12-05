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
   Little Mac's effect banks (`0x329`) for kind 0x49 (no effect folder of his own). Motion slots 0x295 / 0x297 (Final /
   FinalAir) play Little Mac's KO Uppercut animations (`motions` in the record).
2. The words other caves wrote into that region, at their new places: Greninja's descriptor case (switch table
   0x04BAB614 -> 0x04BACC88, entry 0x30 = 0x04BF49E0) and kirby_copy_pool_cave.py's hooks on Sephiroth's moved vl
   load / unload cases (3 words).
3. `sound_alias_cave.py`'s row for 0x49 (`reference/port_sound_ids.json` `gigamac`: se 2062 / vc 6057, vanilla Giga
   Mac's banks; cheer 6093, Little Mac's): his banks have their own ids (46256-46258) and still play the old rows.
4. `gigamac_copy_cave.py`: Kirby copies 0x49 as Little Mac's copy (marker 0x49, his Kirby-copy voice bank).
5. `kirby_cem_copy_cave.py`: Kirby copies Cementoss (in the same executable).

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

- **Model**: vanilla littlemacg c00 (his only costume), and a copy as the low model l00 (port_check M6).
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
  shield out of run, roll-off (Hero's). `msclang` -> `gigamac.mscsb`; msc_stack_check 0 of 2342; rolloff_hold_test as
  Hero's.

## Select screen

`tools/gigamac_css_data.py` (rows 67 kind 0x49, melee.msbt `MmelChara*_01_Gigamac`, portraits rendered from his
model; chr_10 brightened: gamma 0.65, gain 1.12 on luminance). The grid: the user's `ui/lumen/chara/chara.lm` (96
face slots, 5 rows) with frame num_066 rewritten by `python3 -I tools/chara_layout.py IN OUT --first 66 --last 66
--style user5c` (rows of 14 / 13 / 14 / 13 / 12, the last row centred, random right after the Mii tile; every other
frame and their styling kept). `port_check.py` R6 checks the grid the installed database and layout give.
`gigamac_build.py css-preview` draws it.

## Kirby

`kirby.c`: kind 0x49 is copied as Little Mac's copy with Giga Mac's own game scripts (`gmcopy_*`, marker 0x49), KO
punch included; trait Juggernaut. `fighters/kirby/specials.md` "Added: Giga Mac copy".

## Not confirmed in game / approximated

- The KO meter and KO Uppercut for kind 0x49 (Little Mac's code reads them by kind in places).
- The Final Smash without a transformation (status, camera close-up), and its numbers (x 1.3 is a design choice).
- vl group choices where Giga Mac's file has a different shape (groups 12, 16); the custom moves use Little Mac's values.
- The KO voices' labels (by name in his bank); Shadow Flare's target table has no row for 0x49 (port_check F1).
