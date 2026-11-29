# Cementoss (`cementoss`)

My Hero Ultra Rumble's Cementoss (MHUR character Ch101; the user's rip `Cementoss_Ch101_effects_missing.zip`: UE4
psk / psa / png, game data, never committed) as a new Smash 4 fighter on **Mario's base**. New fighter kind **`0x48`**,
character id **66**, UI name `Cementoss` (subtitle "Pro Hero": my pick, MHUR has no Smash-style subtitle), texture-id
block `0x40C80000`. Trait: **Shooter** (the user's; `docs/character-traits.md`, `kirby_copy_trait()`). Roll-off: the
default 2.2 / 1.0 with Hero's momentum. The design (every later part too): `design.md`. Not an Ultimate port: the
Ultimate-port rules apply only where they make sense (below).

## Status: v1 (`scratchpad/cementoss_v1.zip`): playable slot, model, animations, placeholder UI, jab / forward air

Install over everything installed so far (the newest: corrin_cyan_trail_v1's exe_v46z_gkb21 and every data package
before it). Not yet seen in game.

What v1 is (the scope the user set): the slot, his model and every animation, placeholder UI, the trait, the
universal mechanics, and three normals as designed (the 3-hit jab, the forward-tilt input doing the jab, the forward air
with its 40-unit tracking). **Every other move is Mario's** (his scripts, hitboxes, timings, MSC), on Cementoss's
animations where one fits; the specials keep Mario's behaviour (fireball, cape, Super Jump Punch, F.L.U.D.D.) and play
Cementoss's own special animations. Not in v1 (their own packages and research): cement blocks with collision, aiming,
magazines, level-up cards and their menu, the HUD gauges, Plus Ultra, his effects (the user sends them), his art.

### The slot (executable exe_v46z_gkb21_cem2, sha1 7b95c6f8...)

exe_v46z_gkb21 (the installed one) + kind 0x48:
- `tools/kind_expand_incremental.py build GKB21 KINDS_WITHOUT_CEMENTOSS tools/extra_kinds.json ARGS --list 0x47=0x04B9C728`
  (the seven-kind spec reproduces gkb21 but for three words other caves wrote into kind_expand's region: kirby_copy_pool's
  two hooks and Greninja's descriptor case, below); 9706 words (the cave grows 0x04BAAC78 -> 0x04BAC084, below
  costume_group_cave's 0x04BAD800; base_effects 2, base_customs 3).
- **Greninja's descriptor case kept**: `gekkouga_clone_cave.py` writes kind 0x30's entry of kind_expand's descriptor switch
  table (`DESC_TABLE` 0x04BAA208 + 4 x 0x30 = 0x04BF49E0, his descriptor copy). Adding a kind re-lays kind_expand's whole
  cave: the table moved to **0x04BAB614**, so entry 0x30 (0x04BAB6D4) is set to 0x04BF49E0 again. **The next Greninja
  executable build must use DESC_TABLE = 0x04BAB614** (gekkouga_clone_cave.py line `DESC_TABLE = 0x04BAA208`) and build on
  an executable with kind 0x48, or it drops Cementoss.
- `kirby_copy_pool_cave.py` run again on the result (its hooks sit on Sephiroth's moved load / unload cases); its owner
  table now also knows Byleth's weapons 0x19E - 0x1A0 (the tool's current output; harmless).
- `sound_alias_cave.py`'s table row for 0x48 (se 2004, vc 6001, cheer 6086: Mario's rows; 3 words at 0x04BAE12C), his
  banks renumbered to their own ids 46224 / 46225 / 46226 (`tools/sound_bank_ids.py renumber`,
  `reference/port_sound_ids.json`): with Mario (or Supamario / Squirtle) in the match neither goes silent.
- Tests: `kind_expand_test` (incremental): every 0x48 check ok (switches, descriptor, names, character id 66, kind -> id,
  vl load / unload of Mario's params, loader); the 22 failures are the original-is-expanded ones Byleth's notes list
  plus the four words above. `base_effects_test` 0 failed; `base_customs_test` 1 (as Byleth's: id 59 already mapped);
  `kirby_copy_pool_test` functional checks ok (its "original" failures as before).

### Data (each file the user's newest + his row; with it taken out, byte for byte theirs)

`tools/add_fighter.py --only cementoss` on fighter_params_v2's fighter_param.bin, byleth_sound_v1's
ui_sound_call_voice_db, byleth_userdata_v2's param / melee.msbt, the user's param folder: fighter_param (Mario's row; size
words from Ganondorf's: shield 12.6, tumble box 4.41, effect_scale 1.25, freeze 11.2 / z 3, inhaled star 2.9; scale 1.0:
the model is built at his size), the AI / amiibo / Classic / cheer rows (Mario's), ui_character_db id 66 (Mario's entry:
series Mario, 8 costumes), ui_layout_db / ui_skill_db / ui_sound_call_voice_db (Mario's: the announcer says "Mario" until a
call is made), melee.msbt (4 labels), `fighter_param_vl_cementoss.bin` (Mario's, then: his jab / forward air cancel frames,
his hurtboxes / ECB / ledge boxes, below). `fighter_extras.py common / fanfare`: commonsoundtable record (Mario's KO voices),
bgm_fighter (Mario's fanfare). `result_param.py port`: his loser panel (Mario's framing x 1.99, his head height over
Mario's), win frames 130 / 97 / 149. No chara.lm change (Squirtle's layout covers up to 72 entries; he is the 66th).
Not done: the custom-move labels (`add_fighter_customs.py`: the user's current menu.msbt isn't at hand).

### Model (`tools/ue4_fighter.py model`, `tools/cementoss_build.py models`)

- **Skeleton**: Mario's 26 standard bones first (names, order, parents, hashes), from his UE bones (`STANDARD`: root,
  jointroot, COG, legs, waist, chest, collars, arms, hands, neck, head, the weapon bones as HaveN); UE's `hip` and `spine`
  folded between them (kept as extra bones for their weights); then his other bones (fingers, the `_EX` twist bones, the
  face bone, eyes, jaw); the other 70 face bones dropped (their weights to the nearest kept bone: the face doesn't
  deform; MHUR animates it with them); Mario's joint table 1 (HatN, FaceN) as leaves of their own. 81 bones (82 for Or F1).
- **Bone frames**: each standard bone's bind frame is Mario's own, turned by the smallest rotation onto his limb, so
  Mario's hitbox / hurtbox offsets on a bone point along his limb and Mario's animations retarget by copying world
  rotations.
- **Size**: 0.13 Smash units per MHUR centimetre: his head joint at 20.4 (Mario 10.2, Ganondorf 22.0), 23.5 tall; hip
  2.01 x Mario's. My pick ("a Ganondorf-sized hero").
- **Meshes**: everything in Mario's always-visible `Gamemodel` slot (one polygon per MHUR material), every other Mario
  slot one empty triangle (his face / eyelid material animations toggle those: harmless). Material: Mario's 0x9A011063
  body material, colour = the material's `_D` texture x its `_AO` (0.35 + 0.65 AO), a flat normal map, wrap repeat.
  No blink / expressions (his eyes are open in every motion).
- **Costumes** (`COSTUMES`): c00 Default, c01 Original F1 (the white suit), c02 Original H1 (military), c03 Original K1
  (armour), c04 Equip F1 (pink suit), c05 Fashion A1 (T-shirt); **c06 = Default again, c07 = Original F1 again** (MHUR has
  six models; no recolours: the user's art rule). lNN = cNN (copies). Texture ids 0x40C80000 + 0x400 x NN.
- Previews: `scratchpad/cementoss_v1_previews/` (in the zip).

### Motions (`fighters/cementoss/motions.json`, `tools/ue4_fighter.py`)

- **His MHUR animations** (resampled 30 -> 60 fps; the body turned to face Mario's -X with Mario's idle's 18-degree turn
  toward the camera: yaw -72; taunts -50, entry -40, wins -15; his root motion left out; air motions with the pelvis held
  at the standing 73 cm): wait / walk / dash / run / run brake / jump squat / jumps / falls / landings (co*), the jab
  (at001 from its frame 5 to 30, at002 0 - 24, at003 whole: each ends where the next starts, the best pose match: at001
  f30 -> at002 f0 2.6 units RMS, at002 f24 -> at003 f0 0.85), the forward air (at011), the neutral special (ab001 2 - 23:
  its first and last frames are a T-pose), side special (ground sa000 + sa002, air sa010 + sa011 + sa013), down special
  (sa040 / sa050 split as F.L.U.D.D.'s start 0 - 5, hold 5 - 22, shot 22 - 48), taunts (em002 up, em007 side, em003 down),
  entry (ou000's last 11 frames + ou001), wins (ou003 + ou004 loop, ga100 + its last pose held, em008 + its last pose).
  Re-timed to Mario's own length where his status or script timing needs it (dash, run brake, jump squat, jumps,
  landings, every special: Mario's behaviour keeps Mario's timing).
- **Everything else is Mario's animation retargeted** (smashes, tilts, other aerials, grabs / throws, damage, ledge,
  shield, rolls, sleep, items, swim, ladder, Final Smash, up special, lose): each standard bone (and finger) takes Mario's
  world rotation; positions from Cementoss's bone lengths; RotN / HipN about TransN at the hip ratio; **TransN where
  Mario's is** (root motion distances stay Mario's: the Super Jump Punch rises as high). Ledge motions keep his hands where
  Mario's are (`grip`: CliffCatch / CliffWait held there; the climb / attack / roll / jump off ease back by the end).
  Mario's hand-pose layers (lhand / rhand.pac) are emptied (they turn Mario's finger bones).
- Retargets to look at in game: Mario's arms are short and his poses cartoonish, so Cementoss's long arms reach further
  than Mario's hitboxes in some (the smashes, throws); grabs and throws hold the opponent where Mario's ThrowN puts them
  (scaled); the ledge hang is matched on the hands only. None looked broken in the contact sheets.

### Normals (`tools/cementoss_build.py`, `fighters/cementoss/cementoss.c`)

Damage: MHUR / 7.5 (the user's). Angles / knockback: like comparable Smash moves (my picks).

| move | MHUR | damage | frames (hitbox) | angle / KBG / FKB / BKB | notes |
|---|---|---|---|---|---|
| jab 1 (at001) | 20 | 2.7 % | 12 - 15, right hand slam | 361 / 100 / 15 / 0 | next jab from 20, IASA 36, 51 frames (Mario's jab 1's numbers) |
| jab 2 (at002) | 30 | 4.0 % | 17 - 20, left hand slam | 361 / 100 / 20 / 0 | next jab from 24, IASA 40, 49 frames |
| jab 3 (at003) | 25 | 3.3 % | four palm strikes 12-15, 20-23, 30-33, 40-43 (one hit) | 361 / 80 / 0 / 45 | IASA 100 of 119 (MHUR's long hold) |
| forward air (at011) | 60 | 8.0 % | 16 - 21, right hand rising swing | 55 / 90 / 0 / 30 | landing lag window 3 - 57, IASA 58 of 69 |

Hitboxes: hand (size 3.6, 2.0 along the fingers) and forearm (2.6). The hit frames are where his hands move fastest
and reach furthest (measured on the converted animations: at001 f11-13, at002 f9-10, at003 f6-7 / 10 / 15 / 20, at011
f8-11). Their effects are emptied (his effects come later); sounds: Mario's swing sounds at the hit frames.

- **No forward tilt**: every place Mario's MSC went into AttackS3 (standing, crouching, walking) goes into the jab
  (`cem_ftilt_jab`); with the stick held back he turns round first (as a forward tilt back did).
- **Forward air tracking** (`cem_fair_update`, from the per-frame hook): on frames 0 - 2 of the forward air (status 0x34,
  motion 0x69) the nearest opponent in the area **40 in front of his feet, 2 behind to 40 ahead, 20 above to 20 below**
  is the target; frames 1 - 5 set his speed toward the point 9 in front of it so he'd arrive at the hit (frame 16):
  (gap / frames to the hit), at most 4 a frame, across in energy 3 and up / down in energy 1 (gravity's); from then to the
  end of the move he keeps that speed (no air control: energy 2 zeroed; no air speed cap) with gravity acting; out of the
  move the cap comes back (a roll-off's own hold kept) and normal air control. Nobody in the area: Mario's air control as
  usual. Defaults I chose (the design gives 40 and "first few frames, about 1 - 5"): the area's height (+-20), the 9 gap,
  the 4-a-frame top speed, gravity after the homing (the move "keeps the momentum").
- `tools/cementoss_msc_test.py` (rolloff_hold_test's MSC interpreter, the modules stubbed): 20 checks, 0 failures (the
  speeds, the arrival at the hit, the kept speed, no air control, the cap, nobody out of the area / behind / too high /
  on the ground / in another aerial, facing left, the top speed, a roll-off's hold kept; the forward-tilt input -> jab
  with and without the back turn). msc_stack_check 0 problems (globals 70 / 128), rolloff_hold_test as Hero's.

### Collision shapes (vl)

Hurtboxes on Mario's ten bones, each a capsule along his own limb (waist to neck, head to 45 % of its height, upper arm,
forearm to the fingers' middle, thigh, shin), radius the 60th percentile of his skin's distance from it; ECB on Mario's
bones (head +1.5); ledge boxes Ganondorf's (0, 15, 17, 17) / (0, 4, 10.2, 10.2). Approximated.

### UI (placeholders from his MHUR GUI art; no art made)

`tools/cementoss_portraits.py` runs `ultimate_portraits.py`'s framing with his pictures: each costume's render is the
MHUR costume thumbnail of its outfit (`GUI/Costume/LL`, T_ui_Thumb_4_101000000 Default, 101605100 Or F1, 101607100 Or H1,
101610100 Or K1, 101005100 Eq F1, 101100100 Fm A1), his head found in it by matching CharaImage's head, framed where
Mario's face is at Mario's face size; the CSS hexagons / chr_10 / 11 / 12 / 13 / 70 / 90 from that, stock icons = MHUR's
face icon (T_ui_com_cahraface_Ch101, the same for every costume), name plates "CEMENTOSS" from the game's own lettering.
chr_40 is Mario's art (no set framing for it).

### Other

- Kirby: `kirby_copy_trait()` 0x48 -> Shooter, kirby.mscsb rebuilt (only that function differs from the shipped one;
  0 stack problems, globals 118 / 128, rolloff_hold_test and kirby_newcopy_test ok). Kirby can't copy new kinds (as
  Squirtle / Byleth): the trait is ready for when he can.
- Sounds / voice: Mario's (his banks under Cementoss's names, own ids).
- Sm4shCommand: no new scripts or motion slots (a note under his heading in ModAnimNames.txt, shipped as
  OPTIONAL_Sm4shCommand/ModAnimNames.txt: a text file next to the exe, no rebuild needed for it).

### port_check (tools/port_check.py cementoss PKG)

Over the v1 package: what doesn't apply to a non-Ultimate port, and why:
- P1 stats-base ERROR: his stats are Mario's on purpose (v1: Mario's moves; his own stats come with his moveset).
- R1 win-camera ERROR: Ultimate's win cameras; MHUR has none (the result scene's default camera plays).
- E12 effect-leak ERROR: Mario's own custom-move effect scripts (slots 0x211 - 0x218, 0x223, 0x227: the fireball
  variants' hand fire), byte for byte Mario's but the moved ids; vanilla Mario plays them the same.
- P2 / P4 (Ultimate's stats / sizes): skipped (INFO; port_check now says so for a fighter Ultimate doesn't have).
- WARN E1 / E3 (Ultimate effect conversion), F1 (Sephiroth's Shadow Flare ring: no Ultimate params for him; it uses its
  default ring), A1 (soundlabeltable: unchanged, his banks alias Mario's rows).
The real one it found, A6 (his banks on Mario's ids), is fixed.

### Not yet tested in game

Everything: the slot and executable, the model / costumes / textures in Smash 4's renderer, every motion, the jab
chain, the forward air's tracking (energy 3 / 1 in an aerial is Hero's fix 88 pattern, which was), the retargeted
Mario moves' hitboxes on his bones, the hurtboxes, the ledge hang, the portraits / CSS, the loser panel framing, the
sounds with Mario in the match.

## Rebuild

Inputs: his rip (`SRC` = `.../Ch101`), Mario's vanilla fighter folder (the user's `mario - Copy.zip`), the user's newest
data files (above), exe_v46z_gkb21, the empty swing / helper bone files the Ultimate ports use (`EMPTY`: Cloud's model.sb, Kirby's model.nhb; port_sources.json empty_dir).
```
python3 tools/add_fighter.py --param FIGHTER_PARAMS_V2/param --param BYLETH_SOUND_V1/param --param BYLETH_USERDATA_V2/param \
    --param USER/param --param VANILLA/param --ui USER/ui --msbt BYLETH_USERDATA_V2/ui/message/melee.msbt \
    --kinds tools/extra_kinds.json --only cementoss --out DATA
python3 tools/add_fighter.py --kinds tools/extra_kinds.json --only cementoss --folder MARIO KF
python3 -I tools/cementoss_build.py models SRC MARIO KF/fighter/cementoss --empty EMPTY
python3 -I tools/cementoss_build.py motions SRC MARIO KF/fighter/cementoss
python3 -I tools/cementoss_build.py scripts MARIO/script/animcmd/body KF/fighter/cementoss
python3 -I tools/cementoss_build.py vl VL_MARIO DATA/param/fighter/fighter_param_vl_cementoss.bin SRC MARIO KF/fighter/cementoss
python3 tools/cementoss_build.py msc KF/fighter/cementoss
python3 tools/sound_bank_ids.py renumber KF/fighter/cementoss/sound --name cementoss --out OUT
python3 -I tools/cementoss_portraits.py SRC/GUI USER/ui/replace/chr DATA/ui/replace/chr OUT --contact PNG
python3 tools/result_param.py port RESULTS_PANELS_V1/result_param.bin OUT cementoss --like mario --base-skel MARIO_VBN \
    --base-result MARIO/motion/bodyresult/main.pac --skel KF/.../c00/model.vbn --wins KF/.../bodyresult/main.pac
python3 tools/cementoss_msc_test.py KF/fighter/cementoss/script/msc/cementoss.mscsb
```
Executable: as "The slot" above, then sound_alias_cave's table row (`sound_alias_cave.build()` against the executable:
only the 0x48 row differs).

## MHUR cooked assets (`tools/ue4_cooked.py`; the asset library for v2 / v3)

The user's second upload is MHUR's raw cooked UE4 packages (uasset / uexp / ubulk, legacy file version -7, UE4 version
0), plus GUI.zip's `GUI/InGame` and `GUI/Common` (read from Drive by range requests) and the loose English CriWare voice
banks. `tools/ue4_cooked.py` (tool code only; the outputs are game data, never committed) reads them without a .usmap:
- **Properties parse without mappings**: MHUR cooks without `PKG_UnversionedProperties`, so every property is tagged.
  Material parameters, data assets / tables, sprite rectangles, blueprint defaults and **UMG widget trees** (slot
  anchors / offsets / sizes, brushes, progress-bar styles, text) come out as JSON (`dump_package`, `widget_tree`).
- **Textures** (FTexturePlatformData by its PF_ FString, then the mip table; BC1-7, BGRA8, G8, FloatRGBA ...; cubes as
  crosses), **static meshes** (vertex / index buffers found by structure, materials from StaticMaterials -> OBJ + the
  umodel-style static .pskx `ue4_fighter.Psk` reads), **sounds** (ACB @UTF tables -> cue names -> AFS2 / HCA ->
  ffmpeg -> wav; streamed voices from `<bank>.awb`, matched by the ACB's MD5), **StringTables**, **PaperSprite** crops,
  **.locres** (none uploaded yet).
- Checked against umodel / the user's UModel fork: the 56 Ch101 effect meshes and 38 Supply meshes match (triangles,
  positions, UVs, winding, per-triangle materials); 252 HUD pngs are pixel-identical; 80 HUD material instances'
  parameters match. `pskx_mesh()` reads UModel exports, so later ones drop into the same tools.

The library (`scratchpad/cem2/assets/`, built by `ue4_cooked.py library OUT raw gui_raw --awb raw/CriWare/en`):
5564 packages indexed in `index.json`, 1389 textures, 312 meshes, 289 sprites, 420 widget outlines, 393 wavs (16 SE,
377 English voice lines; HCA cipher 0, no key), `props/` (every package's properties), contact sheets in `_sheets/` and
card renders in `_renders/`, and `SUMMARY.md` (what each item is). The points the next parts depend on:
- **Level-up card** = MHUR's rainbow "Lv. UP" card, supply **Su011** (`DA_Su011` = LEVELUP): mesh `SM_Su011` (face
  `MI_Su011_hologrampaper_B` with `T_ef_Rainbow_Supply` over `T_Su011_Item_D` / `_ColorMask` / `T_Su_kira_N`, frame
  `MII_Su011_main`, vertical glow beams), HUD icon `T_ui_HUD_Su011`, pickup effect `PS_it000_get_03`, vanish dissolve
  from `BP_SuBase`. (`SM_Su021_levelCard`, despite its name, is the pink "Re" respawn card, DA_Su021 = RESPAWN.)
- **Skill icons**: `T_ui_Skill_Ch101_Unique1` = alpha pillar, `_Unique2` = beta wall, `_Unique3` = gamma slab (MHUR's
  Unique1 / 2 / 3 everywhere: icons, DataAssets, effects `PS_Ch101_skill01/02/03*`, SE `SeCh101_AttackUnique1/2/3*`).
- **HUD widgets** (layouts in their `.widget.txt`): skill slot `WBP_UniqueInfo` (magazine bar + cooldown bar, level
  counter `WBP_AbilityLevelCounter` = "Lv." + `T_ui_level_number` digit flipbook), level-up message `WBP_LvupMessage`,
  level-up menu `LVupShortcut/WBP_LVupShortcut`, Plus Ultra gauge `WBP_PUInfo`, HP / GP `WBP_PlayerStatus`.
- **Voices**: every in-battle cue by name (attacks, AttackUnique1-3 S/M/L, PlusUltraH, damage, KO, Win, CharaSelect).
- Not in the upload: the English (or any) **text**: MHUR's StringTables hold placeholder keys; the translations live in
  `Localization/Game/<culture>/Game.locres`. The Japanese voice AWBs. Ch101's `Unique*_2` skill icons.
