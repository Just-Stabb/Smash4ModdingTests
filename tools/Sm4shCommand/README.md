# Sm4shCommand (updated)

Sm4shCommand and the SALT library it builds on, copied from Sammi Husky's repositories and fixed here:

- `SM4SHCommand/` from https://github.com/Sammi-Husky/Sm4sh-Tools (commit `0173bd3`)
- `SALT/` from https://github.com/Sammi-Husky/SALT (commit `9ffff37`; Sm4sh-Tools pins an older
  submodule commit, `4753c93`)

Both are by Sammi Husky; see `SM4SHCommand/LICENSE.txt`, `SM4SHCommand/COPYING.txt` and
`SALT/LICENSE`. Sm4shCommand uses FastColoredTextBox (LGPLv3), included as `FastColoredTextBox.dll`.

**Version:** v1.7.47 (title bar and Help > About). v1.7.47: **World_Stop** (New Commands > Time & stage; needs the cross_f.rpx with world_stop, `tools/world_stop_cave.py`, exe_chain.py's step after yuya_motions): `World_Stop(Frames, Keep)` stops the whole game (every fighter, article, item and enemy, their effects and the stage) for Frames screen frames while what Keep names goes on (1 this fighter, 2 his articles, 4 his effects; 0 nothing: the JoJo Stand Rush pause); 0 frames ends a running stop; a second ask keeps the longer. Its help (how it works, the parameters, when it ends, gotchas) and 3 examples; the Time & stage group help names it. `new_var_test.cs` (Yuya's phase 2 body scripts) 434 ok, the 2 known failures (the help-count line and the effect.bin else-if count); every World_Stop example compiles and round-trips. v1.7.46: help for the **trail_guard** executable fix (`tools/trail_guard_cave.py`; needs its cross_f.rpx): Trail_Start / Trail_Stop and Sword_Glow / Sword_Glow2 say that the game now keeps at most 12 live trails per object (48 in all; the oldest ends first, Trail_Start's persistent trails last) and that a trail whose vertex buffer cannot be had skips its draw that frame instead of crashing; the danger of a Sword_Glow in a Thread_Start loop (a thread outlives the move: its trails pile up) and the fix (Trail_Start once, Trail_Stop at the end); Trail_Start / Trail_Stop gain Example 4 (an overdrive-style flag: four Trail_Starts under ON_FLAG, four Trail_Stops under OFF_FLAG), Sword_Glow one more. v1.7.45: **variables in number fields** (acmd_vars v1, `tools/acmd_vars_cave.py`; needs its cross_f.rpx): the number fields of 124 commands (effect spawns' offsets / rotations / sizes / colours / alphas, the LAST_EFFECT_SET_... setters, sword trails, SET_SPEED_EX and the momentum / speed commands, Gravity_Set, Set_Frame_Speed / Set_Frame_Duration and the other rates, Position_Set / Rotation_Set / SET_POS2 / ADD_POS / SET_ROT, SET_FLOAT's Value, the mod's commands' amounts and frames) take a variable (`Size=VAR_5`, `SpeedX=VAR_5|WORLD|FOLLOW`, `Red=charge|FOLLOW`) with |NEG, |WORLD (horizontal fields) and, on the commands that can run again every frame, |FOLLOW (the compiler refuses it elsewhere); a decompiled script shows the names; the Hitbox Viewer draws the values (SALT `ACMDVarFields.cs`, generated); each command's help has a "## Variables" section and examples. v1.7.44: the attack-power multipliers **POWER_MUL**, **POWER_MUL_STATUS**, **POWER_MUL_5TH**, **REACTION_MUL** and **REACTION_MUL_3RD** (user variables 0x0F0003F8 - 3FC: SET_FLOAT / Float_Var_Compare, MSC WorkModule; need the cross_f.rpx with `tools/power_mul_cave.py`, Incineroar v3's): Ultimate's set_power_mul family on the game's own AttackModule fields; aliases, tooltips, help (New_Var's, the New Commands overview) and 6 examples (one on a throw: POWER_MUL_STATUS and POWER_MUL_5TH reach throws too). v1.7.42: **Got_Hit_Check**, **Got_Hit_Get** and **Got_Hit_Reset** (New Commands > Hitboxes & hits; need the cross_f.rpx with `tools/got_hit_cave.py`, built on Giga Mac v27's): the victim side of Hit_Check: whether this fighter / article (or another, Target as the TARGETS list, 13 = an article's owner) was hit since the move started (When 0) or this frame (When 1), how (Kinds: 1 body, 2 reacted, 4 through armour, 8 shield, 16 while invincible, 32 an attack passing through while intangible, 64 grabbed, 128 countered), by what (256 a fighter, 512 a projectile, 1024 a reflected projectile, 2048 anything else) and by whom (From); the Hitbox Viewer's Conditions tab takes a Got_Hit_Check block as "not hit" on Auto (nothing attacks there; force it True to see the hit branch), and Hit_Check's block is no longer decided by a compare before it. **Scripts for hashes that have none** (below, "Scripts for hashes without scripts (v1.7.42)"): every hash the fighter knows (motion.mtable, the four files, its animations, its ModAnimNames.txt names) is listed, greyed "(no script)" where no file has one; opening one shows a "(no script)" tab for each file without its script, and typing in it (or Create Script) makes the script, written as a new entry for the hash when you save (left empty, nothing is written); Add Script.. takes a hash already in motion.mtable or in another file and asks which of the four files get one. v1.7.41: **Hitbox_KB_Weight** and **Throw_KB_Weight** (New Commands > Hitboxes & hits; need GigaMac v27's cross_f.rpx: `tools/gigamac_uspec_cave.py`): an existing hitbox, or a Throw_Specifier Kind's throw, knocks back every target as if it weighed Weight (100: ignores weight; 0 clears); Weight takes a variable too (`VAR_3`, a New_Var, `|NEG`), as Hitbox_KB_Limit's KBMin / KBMax do. v1.7.40: **Status_Set_Hold** (New Commands > Fighter state; needs status_trail v2 in cross_f.rpx: `tools/status_trail_cave.py --v2`): Status_Set with a hold setting, Hold 0 auto / 1 always / 2 never and an optional Frames window; and **Status_Set changed**: a Status_Set into a damage reaction (0x45 - 0x48, 0x13A) is no longer held over the hit's own reaction in the same window (so a 0x46 no longer forces a reaction on a weak hit; Status_Set_Hold Hold=1 does), every other status still is. The Hitbox Viewer lists Status_Set_Hold with the hit like Status_Set. v1.7.39: **a playback speed in the Hitbox Viewer** (below, "Playback speed (v1.7.39)"): game frames a second, 60 (the game's speed) by default, presets 1 - 120 or any typed value, and "Classic" (the old playback as it was); 60 is now really 60 frames a second (a Stopwatch decides how many frames each timer tick plays), where the old timer played about 21. v1.7.38: **a physics dummy in the Hitbox Viewer** (below, "The physics dummy (v1.7.38)"): the move hits a dummy frame by frame and it flies as the game moves a launched fighter (launch decay 0.051 along the launch, gravity and max fall from fighter_param, the speed caps, the blast zone: read from cross_f.rpx v288); drag it in the view or set its distance / height / facing, pick a stage (16 from their LVDs) for its blast zones and a small whole-stage view (collisions, blast zone, camera bounds, the hitboxes, the flight, the KO point), a ruler, a percent sweep and the KO percent. v1.7.37: **trails as the game makes them, every hitbox property, conditions** (below, "Trails, hitbox details and conditions (v1.7.37)"): Sword_Glow trails are built the way the executable builds them (`Classes/Viewer/TrailSim.cs`, read from cross_f.rpx v288: a key per frame, up to 15 points inserted on a circular arc between keys by the blade's turn, aged by time, U / alpha / fade from the game's own formulas), so fast swings no longer come out as small sharp arcs; effect stripes (type 5 / 6) follow the exe's divisions, slices and side axis; the Hitbox Viewer has an info panel with every property of the picked hitbox, grab boxes, the vanilla commands' forms by name, Hitbox_Hold (shown and held in the calculator), Effect_Loop (run), Status_Set / Hitstun_Set / Hitstop_Set (listed, hitstun / hitstop into the calculator), Body_State_Set / Armor_Set (drawn), long capsules clipped to the view and **Fit hitboxes**; and a **Conditions** tab: every True / False / Is_Bool block the move's scripts test, Auto / True / False each, the values they read (type one in), the scripts run again on a change, and **Show all outcomes**. The True / False / Else flow now follows the game's (an Else-less True block no longer runs its last two words when false). Help: those commands' "Hitbox Viewer" lines updated (Events.cfg regenerated). v1.7.36: **knockback limits** (exe_v46z_ui13 / gkb24, `tools/hitbox_kb_cave.py`): the new command **Hitbox_KB_Limit(ID, KBMin, KBMax)** (New Commands / Hitboxes & hits: a knockback minimum and cap for any hitbox that is out, ID -1 every one, 0, 0 clears; KBMin / KBMax may be variables, read when it runs) and **Extra_Special_Hitbox / Extra_Extended_Special_Hitbox** changed: two optional parameters at their end, KBMin and KBMax (49 / 51 parameters: a separate command in the file, CRCs 0x9E2AF15B / 0xAA513C20, shown under the same name; 47 / 49 parameters compile byte for byte as before). The compiler picks a form by the parameter count (`ACMD_INFO.TryGetIdent(name, count, out crc)`; a name several commands share gives the shortest form otherwise, and the count error names both: "takes 47 or 49 parameters"); the command list shows the command once (`ACMD_INFO.IsLongerForm`); the editor's parameter tooltips follow the line's count. KBMin / KBMax take a variable (|NEG only: |FOLLOW / |WORLD are refused). The Hitbox Viewer reads both (the Extras column: "KB min / KB max"; the calculator holds the knockback to them after rage / crouch cancel and before the launch rate, hitstun from the held value: "Knockback 50 (capped at KBMax: 147.27 without it)"). Help (the Extra commands' help says what changed, new examples 9 - 10 and Extended 4; Hitbox_KB_Limit 4 examples). `tools/acmd.py`'s BY_NAME keeps the short form (BY_NAME_SIZE for a form by size). Test: `hitbox_var_test.cs` 283 ok / 0 (the new forms' words, round trips, errors, variables, the viewer and the calculator; every new command's example compiles and round-trips: 221 blocks), `new_var_test.cs` 308 ok / 1 (on Mewtwo's body: the effect.bin else-if count, 0 not Dr. Mario's 5), `viewer_scripts_test.cs` 40 / 0. v1.7.35: **Effect_Loop** (exe_v46z_ui12 / gkb23 / gkb23_cem16 / gkb23_cem18, `tools/status_trail_cave.py`): `Effect_Loop(ID, Mode, FadeTime)` makes a thread (Thread_Start's block) an effect loop: its block runs again each time it ends until the move's effects end (a status change), Mode 0 or Thread_Stop; Mode 2 also holds the one trail its block starts (Sword_Glow: no restart, the scripts' Terminate_Sword_Glow ignored), Mode 0 stops it and fades a held trail over FadeTime. In New Commands / Threads, with help (what Thread_Start / Sword_Glow already covered) and 4 examples. **Status_Set / Hitstun_Set**' help and examples (and Position_Place's, the Target 12 ones): on the new executables they stick when given the frame the hit is known (held 2 more frames: the hit's own damage status / hitstun become yours); the old "wait out the hitlag" examples are now Example 3, for ui11 and older. Test: `new_var_test.cs` 297 ok / 1 known failure (the effect.bin count; v1.7.34: 291 / 1): every example compiles and round-trips. v1.7.34: the Sound Effect Viewer's **keyboard** (Space plays / stops the selected sound in either list, the arrows move, Enter plays; "Play on select while playing", off by default, auditions each row as you scroll) and **Merge sound mods..** (also `SM4SHCommand.exe --merge-sounds`): two or more sound mods, each shipping its own `sound/config/soundlabeltable.bin`, merged against the game's into a new install folder so each mod's added sounds keep working: each fighter's row from the mod that changed it, the same fighter changed by several mods: its banks merged (the later mod's new tones appended, the costume banks too), the later mod's new ids remapped after the earlier's and its ACMD scripts rewritten (sound commands' id parameters only), shared ACMD files merged script by script, volume edits / conflicts / different bases reported in MERGE_REPORT.txt. No command changed. See "Keyboard in the sound lists (v1.7.34)" and "Merging sound mods (v1.7.34)" below. Test: `sound_viewer_test.cs` / `.py` (`--adder --gui`). v1.7.33: **Sound Adder** (the Sound Effect Viewer's Add sounds..): audio files (WAV natively; MP3 / OGG / FLAC ... through Windows Media Foundation or ffmpeg on PATH) added to one of the fighter's banks as new tones, resampled to 48 kHz, mono / stereo kept, encoded to DSP-ADPCM IDSP as the vanilla tones are (`tools/dspadpcm` ported to C#: byte for byte dspenc's frames), each with its tone name (the bank's prefix filled in), alias, volume (dB, slider / box), silence trimming, normalising and looping, previewed as the game will play it; listed as new / unsaved rows (preview, alias, filter, Add to Script); ids = the next labels of the bank's row (row << 16 | label), checked against every id in the label table (ports' alias rows included; 65536 labels a row at most: the id's low 16 bits), the costume banks on the row given the same tones at the same indexes; the Volume column edits existing tones' level (only that float changes); Save writes the banks and soundlabeltable.bin in place (timestamped backups first) or Save to.. under a folder ready to install (fighter/NAME/sound, sound/config), everything checked against the vanilla layout and the originals before writing. No command changed. See "Sound Adder (v1.7.33)" below. Test: `sound_viewer_test.cs` / `.py` (`--adder`). v1.7.32: **Sound Effect Viewer** (Tools > Sound Effect Viewer.., Ctrl+Shift+E): the open fighter's sounds (se, costume, vc, cheer, Kirby-copy banks) and the common ones (sound/se/snd_se_joucyu, row 0) listed with the sound id ACMD plays them by, tone, bank, length, loop, volume and your alias (Aliases/sounds/), played (DSP-ADPCM decoded, at the bank's volume), filtered by name / alias / id, and added to the open script as a sound command; hovering a sound id in a script shows its tone and alias; Sound_Effect / Transient_Sound_Effect / Stop_Sound_Effect gain help on sound ids and an example each (no command changed). See "Sound Effect Viewer (v1.7.32)" below. Test: `sound_viewer_test.cs` / `.py`. v1.7.31: Corrin's cyan sword trail: trail texture ids 272 `TexKamuiSwordTraceCyan` / 273 `TexKamuiSwordTraceCyanAdd` (`tools/kamui_trail_cave.py`, after `trail_table_cave.py`'s 260 - 271) named in the Hitbox Viewer's table (`TrailNames.cs`, which also gains Byleth's 270 / 271) and in the new `Tooltips/trails.txt` (`make_tooltips.py`: every trail texture id by name in the trail commands' texture parameters, a fighter's own ones first when it is open, 272 / 273 with the executable they need: exe_v46z_gkb21 or later); `Sword_Glow` / `Sword_Glow2` keep their group and gain help on their texture ids ("changed in v1.7.31") and an example with the new pair on Corrin's sword (`acmd_ext_help.py` VANILLA_HELP / VANILLA_EXAMPLES, which `make_events_cfg.py` writes after the game's own example); "New Commands"' group text lists them. Test: `trail_textures_test.cs` (`tools/kamui_trail_cave_test.py --sm4shcommand`). v1.7.30: `ModAnimNames.txt` names Greninja's Parabeetle v1 article's scripts (weapon kind 0x1A4, folder `parabeetle`: `ParabeetleWait`, `ParabeetleRise`, `ParabeetleRidden`, its motion kinds 0 / 1 / 2, empty scripts) with a `->` line each to its own animation in `motion/parabeetle/main.pac` (the user's Wii CHR0s converted by `tools/chr0_to_omo.py`), so the Hitbox Viewer plays them; no command changed. v1.7.29: `ModAnimNames.txt` names Greninja's Ice detonation v1 script `FireTrailIceBoom` (the fire trail article's motion kind 3, the ice blast; its game script is empty, the hitbox being its MSC's) with a `->` line to its carrier's animation (Pac-Man's hydrant's, `motion/firetrail/main.pac`), so the Hitbox Viewer plays it; no command changed. v1.7.28: `ModAnimNames.txt` names Greninja's Burn v2 fire trail article's scripts (weapon kind 0x1A3, folder `firetrail`: `FireTrailS4`, `FireTrailHi4`, `FireTrailLw4`, the forward / up / down smash's trail hitboxes, its motion kinds 0 / 1 / 2) with a `->` line each to its carrier's animation in its own `motion/firetrail/main.pac` (Pac-Man's hydrant's), so the Hitbox Viewer plays them; no command changed. v1.7.27: `ModAnimNames.txt` names Greninja's Skeleton v1 Running Skeleton article's scripts (weapon kind 0x1A2, folder `skeleton`: `SkeletonRun`, `SkeletonExplode` (its explosion's hitbox), `SkeletonSmoke`, its motion kinds 0 / 1 / 2) with a `->` line each to its carrier's animation in its own `motion/skeleton/main.pac` (Pac-Man's hydrant's), so the Hitbox Viewer plays them; no command changed. v1.7.26: `ModAnimNames.txt` names Greninja's Clones v1 clone article's scripts (weapon kind 0x1A1, folder `clone`: copies of his body's 37 hitbox scripts, Attack11 ... his specials, under his own motion names) with a `->` line each to his body animation in the article's own `motion/clone/main.pac`, so the Hitbox Viewer plays them; no command changed. v1.7.25: `ModAnimNames.txt` names Supamario's Ultra Instinct v12 projectile script `soaringfist1` (article 0's slot 3: the uncharged Soaring Fist punch, its own fixed knockback) with a `->` line to the fireball's animation; no command changed. v1.7.24: `ModAnimNames.txt` names Supamario's Ultra Instinct v11 scripts: Soaring Fist (his transformed forward smash) in SpecialAirLwHeavy's custom-move slots `SpecialAirLwHeavy_c2` (0x246, the wind-up and the charge) and `SpecialAirLwHeavy_c3` (0x247, the one / two / three-punch releases), each with a `->` line to SpecialAirLwHeavy's animation, and its projectile's scripts (article 0, the fireball's slot) `soaringfist` / `soaringfist2` / `soaringfist3` with `->` lines to the fireball's animation; no command changed. v1.7.23: `ModAnimNames.txt` names Supamario's Ultra Instinct v10 scripts: the alternating sways in SpecialAirLwLight's custom-move slots `SpecialAirLwLight_c2` (0x242) and `SpecialAirLwLight_c4` (0x244), and the dodge's short rush `SpecialLwHeavy_c2` (0x236, after the long rush in SpecialLwHeavy's animation); each with a `->` line to the animation the game plays for it (Hitbox Viewer); no command changed. v1.7.22: `ModAnimNames.txt` drops `SpecialAirLwLight_c2` (Supamario's Ultra Instinct v8: the sway's counter is the transformation's rush, SpecialLwHeavy, so v7's strike script in that slot is gone); no command changed. v1.7.21: `ModAnimNames.txt` names Supamario's Ultra Instinct v7 scripts, the custom-move slots of SpecialAirLwLight his sway uses (`SpecialAirLwLight_c2` the sway's counter, `SpecialAirLwLight_c3` the forward sway; the game plays SpecialAirLwLight's animation for both, so each has a `->` line to it for the Hitbox Viewer); no command changed. v1.7.20: **Outline_Shell's colour shows as given** (exe_v46z_outline5): Smash 4 stores its picture with every colour multiplied by the frame's hdrRange (the lit fighter programs, trails and effects all do it) and divides the finished frame by it again; up to exe_v46z_outline4 the shell wrote its colour unscaled, so it came out 1 / hdrRange times too bright and light colours clipped to white (Time Skip's light blue band: "the outline is white"). exe_v46z_outline5's programs read hdrRange (FB3) like the game's and scale the colour by it; its help says what changed and example 9 shows Time Skip's light blue and a blue-violet glow. Parameters unchanged. v1.7.19: **Mesh_Visibility by name finds every mesh** (exe_v46z_ui4): the game's model loader packs a model's mesh names back to back, most at addresses that aren't a multiple of 4, and the name search up to exe_v46z_ui3 took such a name for "no name": the mesh was never found and was taken for an extra part of the mesh found before it (Supamario's Ultra Instinct v4: Mario_Nohat's command changed Mario_Eye and the half-blinks, Mario_Hair and the silver copies were never reached); its help says what changed and example 9 shows the same look by mesh index (which never searched names) and Mario_Hair by name. Parameters unchanged. v1.7.18: **Mesh_Visibility Persist 2** (exe_v46z_ui2 and later): the mesh's own set state (0 hidden, 1 shown, 2 follow the animation), no entry in the 32-entry override table, kept until written again (a look that lasts a whole stock); its help says what changed and example 8 shows it (a transformation taking the cap off with Persist 2, Entry giving the look back); Outline_Set's help names exe_v46z_outline4. v1.7.15-v1.7.17: Outline_Shell's colour / fixes (exe_v46z_outline3 / outline4). v1.7.14: **Outline_Shell** (exe_v46z_outline2: `tools/outline_shell_cave.py`): `Outline_Shell(Target, Red, Green, Blue, Alpha, Width, Frames, FadeIn, FadeOut, Flash, Blend)` draws a band of colour round an object's silhouette, outside it (a real outline: an inverted hull, the meshes drawn again pushed out along their normals with their front faces culled, in a flat colour behind the body); Width above 0 in pixels of the 1280 x 720 picture, below 0 in game units; grows in / shrinks (FadeIn / FadeOut, Frames), pulses (Flash), solid (Blend 0) or added (Blend 1); Alpha 0 ends it. In New Commands / Effects with its full help and six examples (XV2's white outline, a red pulsing power-up outline, ending it, a black ink line, a mark on the fighter hit, the outline over Screen_Invert's negative). Outline_Set's help says it is unchanged but a rim (inside the silhouette) and gains example 6 (both together). **Mesh_Visibility** (mesh visibility v2, same exe): a mesh with several parts (Polygon_0, Polygon_1 ...: HammerM2_O_OBJ) changes whole; its help says what changed and gains example 7 (a two-part mesh). The Hitbox Viewer draws the shell's band round the model's silhouette (Viewport.DrawShell) and lists the command. `new_var_test.cs` 285 / 1 (on Dr. Mario's files: the effect.bin else-if count expects Kirby's 5), `hitbox_var_test.cs` 243 / 0. v1.7.13: **Outline_Set** and **Mesh_Visibility** (exe_v46z_outline: `tools/outline_cave.py`, `tools/mesh_vis_cave.py`). `Outline_Set(Target, Red, Green, Blue, Alpha, Tint, Frames, FadeIn, FadeOut, Flash)` puts a coloured glow on an object's silhouette edges: the fighter shaders' own rim (fresnel) light, coloured per object through the model's FB1 uniform block (g_fresnelOffset), with an optional body tint (the overlay), fades, Frames and a pulse (Flash: one cycle every Flash frames); Alpha 0 ends it; a KO, the match end or a training reset clear it. `Mesh_Visibility(Target, Mesh, Visible, Persist)` hides / shows a mesh by name (**Mesh="name" in quotes compiles to the name's CRC32**: any int parameter takes a quoted name that way; shown as the hex number afterwards, which compiles the same) or index, over the motion's visibility animation and the visibility groups, until the motion changes (Persist 0) or until changed (Persist 1); Visible 2 ends one override, Mesh -1 every one. Outline_Set in New Commands / Effects, Mesh_Visibility in New Commands / Animation, each with its full help and examples (a white edge glow for a time stop, a red pulsing power-up outline, ending it, XV2's flashing outline, a mark on the fighter hit; a weapon hidden for one animation, hidden until shown again, given back, a hidden prop shown, by index and ending every override). The Hitbox Viewer follows both: Mesh_Visibility in the Model parts tab ("hidden / shown by Mesh_Visibility (script)"), the outline drawn on the model (a rim on the edges seen edge-on, its tint over the overlay) and listed with the screen events. `new_var_test.cs` 272 / 1 (the known effect.bin else-if count; every example compiles and round-trips), `hitbox_var_test.cs` 231 / 0 (the viewer's outline fades / pulse and mesh overrides). v1.7.12: **Screen_Invert** (exe_v46z_inv: `tools/screen_invert_cave.py`): `Screen_Invert(Mode, Strength, Frames, FadeIn, FadeOut, Saturation, Brightness, Red, Green, Blue)` turns the 3D picture (not the HUD) into a photo-negative at any strength, then greys it (Saturation), darkens / brightens it (Brightness) and lifts it toward a colour (Red / Green / Blue, 0-255, added), faded in and out; Mode 0 ends it; Frames holds it; the match end / a training reset clear it. It is the game's own colour-correction pass (the 3D copy's colour matrix that Screen_Tint drives), so nothing new is drawn. In New Commands / Effects with its full help (the maths, timing, the gotchas: the fighters are inverted too, Strength 0.5 is grey) and five examples (Xenoverse 2's dark blue-grey time stop, the white negative after the punch, a negative flash on a strong hit, a half-strength fade, a greyscale look). `new_var_test.cs` counts updated. v1.7.11: Effect_Camera's help says LAST_EFFECT_SET_COLOR takes 0-255 (divided by 255, multiplying the effect's own colours; 0-1 values are black) and LAST_EFFECT_SET_ALPHA percent; example 7's blue is (0, 90, 255) (v1.7.10's (0, 0.35, 1) drew black, as camera_effects v5's test did). v1.7.10: Effect_Camera's help says what camera_effects v5 changed (exe_v46z_camfx5: the game's 2.5D mode, which the world request switches on, squashed every CPU particle's depth x 0.07 toward the stage: v4's dizzy stars were drawn small near the screen's centre; v5 turns that mode off for camera effects, so every emitter type works, CPU or GPU particles), the billboard gotcha (billboards now face the camera exactly), example 4 at Size 0.05 (the stars' real size, no longer squashed) and a new example 7 (corner squares with the dizzy stars on them). The command's parameters are unchanged. v1.7.9: Effect_Camera's help says what camera_effects v4 changed (exe_v46z_camfx4: the effect's particle emitter sets now get the camera matrix every frame; v1-v3's particles stayed where they started) and has a **Shape** note (a round flash texture draws a disc: a darkening overlay wants a square, solid texture); Stage_Freeze's help records v3's in-game result (On 1 no flash, On 2 / 3 flash). Examples unchanged but example 6's comment. v1.7.8: **Stage_Freeze's On** (camera_effects v3, exe_v46z_camfx3): On 1 now freezes the stage with no white screen (only the stage manager's update flag; v1.7.7's On 1 was the game's full stop, which whited the screen out for the whole freeze in game: the user's Dr. Mario test, Supamario's Time Skip); On 2 is that full stop (the flash kept for whoever wants it), On 3 the Final Smash stop (the full stop and the effects the Final Smashes hide and pause); the help has a "What changed" section and example 5. **Effect_Camera**'s help says what v3 changed (the camera matrix given to eft after the game's own update of the effect, its position / scale fields kept with it, the camera manager's camera as a fallback; the battle camera's fitted near clip) and has example 6 (a time stop's darkening staying on the screen while the camera pans); parameters unchanged. `new_var_test.cs` 243 / 1 (the known effect.bin else-if count; every example compiles and round-trips, Stage_Freeze's 5 and Effect_Camera's 6 included), `hitbox_var_test.cs` 208 / 0. v1.7.7: Effect_Camera's help gains **Sizing** (a bank particle's scale is its quad's full width; Mode 1 shows it W x Size / 2 screen heights wide, Mode 0 / 2 W x Size units at Z, the screen ~0.75 x Z tall; bank effects are 10-40 units, so Mode 1 sizes of 0.02-0.2; check an ID's emitters first: 0x1000042, labelled "Multiple white stars flashing", is PtcCommonThunder, additive flashes up to 40 units, which camera_effects v1's test used and which blew the screen out to white); the Size text now says one effect unit = Size half screen heights (a quad 2 units across at Size 1 covers the height: v1.7.6 said 1 unit, wrongly); example 4 uses the common dizzy stars 0x100002C at Size 0.08. The command and the executable are unchanged (exe_v46z_camfx). v1.7.6: **Effect_Camera** (exe_v46z_camfx: `tools/camera_effect_cave.py`): `Effect_Camera(Graphic, X, Y, Z, XRot, YRot, ZRot, Size, Mode, Frames, Flags)` starts an effect (the fighter's bank or the common one) attached to the camera the game draws with, set every frame: offsets in camera space (X right, Y up, Z forward from the eye), facing it, following its moves and zooms; Mode 0 follow, 1 fixed to the screen (X / Y / Size in half screen heights, scaled with the FOV: full-screen overlays), 2 position only; Frames ends it (a fade), Flags 1 unslowed (Time_Scale's slow-motion). In a new subgroup, New Commands / **Effects** (its group help, the command's full help and five examples: a time-stop darkening, a glass-shatter burst, a charge vignette, a common effect pinned to a corner, Mode 2 falling particles); the command list now orders Time & stage and Effects before Variables. The Hitbox Viewer draws it in front of its own view (X / Y from the view's centre, Mode 1 in half the view's height) and ends it with its Frames. `new_var_test.cs`: 241 checks (631 commands, 47 with help, 11 group blocks; Effect_Camera's words, round trip, group; every example compiles and round-trips; the one failure is the effect.bin else-if count, as in v1.7.5's run on the same body); `hitbox_var_test.cs` 206 / 0; `viewer_scripts_test.cs` 39 / 0 (6 new: Effect_Camera's spawns, Frames, the view placement). v1.7.5: **Hitbox_Hold** (exe_v46y_hold: `tools/hitbox_hold_cave.py`): `Hitbox_Hold(ID, Mode)` after a hitbox command makes that hitbox's hits keep the victim in place (no knockback travel; damage, hitstun, hitlag, SDI and the reaction stay): Mode 1 a victim on the ground the hit doesn't lift (the rapid-jab setting the port pipeline now gives Ultimate's setoff-off rapid-jab hits, with Ultimate's own angle 361), Mode 2 every victim (drills), 0 off; ID -1 every hitbox of the object; it goes with the hitbox (a new hitbox in that ID drops it), plain and Extra hitboxes alike. In New Commands / Hitboxes & hits with its help and four examples (a rapid-jab loop hit, a holding drill, the same hit without it for comparison, every hitbox at once). `new_var_test.cs`: 232 checks (630 commands, Hitbox_Hold's words, its group, every example compiles and round-trips; the one failure is the effect.bin else-if count, which is Kirby's 5 and 0 on the ZSS body used here, as in v1.7.4's run); `hitbox_var_test.cs` 201 / 0. v1.7.4: **variable resets** (exe_v46w: `tools/var_reset_cave.py`): `New_Var` takes an optional **`Reset`** (1 KO, 2 landing, 4 ledge grab, 8 hit, or the names joined by `|`: `Reset=landing|ledge`), the events that put the variable back to its Initial; kept in bits 8-11 of the Scope word, shown only when not 0, so every old script compiles and shows as before; **`Var_Reset_Set(Variable, Reset, Value, Owner)`** gives any variable (`VAR_n`, `TIMER_n`, a New_Var name, the input / state variables) a reset on its owner (this object or a target); the variables `VAR_RESET_ID` / `VAR_RESET_VALUE` / `VAR_RESET_OWNER` / `VAR_RESET` (`0x0F0003CA`-`3CD`, MSC's way) have names. New_Var's help says what changed and has four new examples (a combo counter reset on landing, a once-per-airtime flag reset on landing / ledge, a buff cleared on KO, a charge cleared when hit); Var_Reset_Set has its help and five examples (in New Commands / Variables). `new_var_test.cs`: 226 checks, 0 failures (629 commands, every example compiles and round-trips, Line_Test's too; Reset's words, names, errors; Var_Reset_Set's words); `hitbox_var_test.cs` 197 / 0. v1.7.3: **Line_Test** (exe_v46v_line, `tools/line_test_cave.py`): `Line_Test(Space, X0, Y0, X1, Y1, Floors, Distance, HitX, HitY, Kind)` follows a segment against the stage (the game's own GroundModule ray check) and stores how far the first floor / wall / ceiling is, the point and its kind; Space 0 relative to the object along its facing, 1 world; Floors 1 leaves the passable platforms out; the same from the variables `LINE_X0` ... `LINE_NY` (`0x0F0003D0`-`3DA`, named) for MSC. In New Commands / Position & rotation with help and four examples (a beam cut at a wall, a floor check ahead, the variables, a world line); `new_var_test.cs`: 205 checks, every example compiles and round-trips. v1.7.2: **every script of a move runs in the Hitbox Viewer** (game, effect, sound and expression, together and each on its own frame cursor, as the game runs them: hitboxes, body states and effects from any of them), **effect models' parts placed in their bone's space** (a flame pillar drawn under the stage now stands on the fighter), **particles' UV animation** (the common flash's ring, Link's air up special: a ring, not four arcs), and **Add Script File / Remove Script File** (give a motion a script in one more of its four files, the file made if missing); see "Every script, effect models, UV animation, script files (v1.7.2)" below. v1.7.1: the Hitbox Viewer's **common effects checked against the game's own common bank** (vanilla, sent by the user): Dr. Mario's forward-air arc in front of him and orange-yellow (each fighter's colour for the common attack arcs / streaks, fighter_param 0x13C-0x147), Pac-Man's jab streak ahead of his fist and his neutral-air puffs without blocks, Link's air-grab beam (the Genesis beam) without its edge lines and with its head meshes the right way round; see "Common effects against the game's bank (v1.7.1)" below. v1.7.0: **Time_Scale / Target_Time_Scale / Stage_Freeze** (exe_v46n): the whole match slower (the game's own slow-motion, 1/2 ... 1/20) or faster (2-4 game steps a frame), one fighter slower (the Timer item's slow), the stage frozen (the stage manager's own stop), each for some frames or until ended, all ended with the match. In New Commands / Time & stage, with help (what each affects, how they stack with training's speed / the Timer / Final Smashes, offline only) and examples (a hit opponent at half speed for 60 frames, the stage frozen during a hold, a 2x speed-up for 120 frames); new_var_test.cs: 198 checks, every example compiles and round-trips. v1.6.4: **Thread_Start's help** says what exe_v46m changed (threads run in game: before it no thread of any object ever ran) and has an example of a fighter's thread (docs/acmd-extra-commands.md "Thread_Start"); nothing else changed. v1.6.3: the Hitbox Viewer's **Model parts** right-click menu (defaults saved per fighter in VisUser.txt), Pac-Man's visibility groups, part animations (hands, props), billboard sprites, stripes drawn as ribbons, emitter blocks fixed; see "Model parts menu, part animations, stripes, blocks (v1.6.3)" below. v1.6.2: the Hitbox Viewer gets a **Model parts** tab (every mesh, shown / hidden and why, your own choice per mesh), shows the fighter's meshes as the game's **visibility animations** say (faces, eyes, ... per motion), follows the scripts' **visibility commands** (Model_Changer & co., the expression script too), draws **effect colours / alphas as the game scales them** and the **body overlays / flashes**, has a **Hitboxes** toggle, and draws **swoosh / streak effects the right way round** (following particles follow their emitter's live turn; camera billboards were mirrored); see "Model parts, visibility, colours, arcs (v1.6.2)" below. v1.6.1: the Hitbox Viewer's **effects follow the same scripts as its hitboxes** (one rule for both: the selected tab's game and effect scripts, edits followed as you type, an effect.bin opened alone works), **common effects are drawn** (the game's data/effect/common, found above the fighter's folder or picked once with **Common effects..**), and **effect rates** (`LAST_EFFECT_SET_RATE`, a spawn's own Rate) speed up / slow down particles, models and lifetimes; see "Effects: scripts, common bank, rates (v1.6.1)" below. v1.6.0: **the Hitbox Viewer draws the effects** (Level 2: the .ptcl particles simulated, the effect models animated, the sword trails textured; approximate, see "Effects drawn" below; Level 1's markers are their own toggle). v1.5.0: **the Hitbox Viewer shows the effect script's effects** (Level 1: where each effect plays; see "Effects in the Hitbox Viewer" below). v1.4.13: **Buffer_Clear / Buffer_Set** (exe_v46l): `Buffer_Clear(Target, Inputs, Frames)` empties a fighter's input buffer (Inputs bits: 1 attacks, 2 specials, 4 jump, 8 shield / dodges, 16 grab, 32 taunts, 64 stick commands; 0 everything), now or for some frames; `Buffer_Set(Target, Input, Direction, Frames)` puts a press in it as if pressed (a stick direction, + 8 flicked), for the game's window or Frames. In New Commands / Inputs, with help (how the game's buffer works, the difference from Input_Set) and examples (Super God Fist's release, a buffered jump at the end of a move, ...); the variable `BUFFER_CLEAR` (`0x0F0003C9`, MSC's way) has a name. Tested by `new_var_test.cs` and `hitbox_var_test.cs`, 0 failures. v1.4.12: **Position_Place / Position_Offset_Get and Target 12** (exe_v46k): `Position_Place(Target, Relative, Fwd, Up, Depth, Axes, Frames, Collision)` puts a fighter (or this object) at a stage point, in front of / above this object, moved from where it is, or this object next to the target, some axes only, once or held every frame (Collision 1: through the stage while held); `Position_Offset_Get(Target, Axis, RelativeTo, Variable)` reads its stage position / facing, how far in front / above, behind its back, or the distance: the position variables' uses as commands (the variables keep working). Every command that takes a Target (the input commands too) takes **Target 12**, the fighter this attack hit (its newest hit only; nobody once the attack is over, unlike Target 2), and `Last_Hit_Get` Which 2; its variables are named `ATKHIT_...` (`0x0F0002C8`-`0x0F0002FF`). Help, examples (a Target 12 one for every changed command), tooltips. Tested by `new_var_test.cs` (176 checks: every example compiles and round-trips) and `hitbox_var_test.cs` (159 checks), 0 failures. v1.4.11: **variables in Extra hitboxes** (exe_v43): `Extra_Special_Hitbox` / `Extra_Extended_Special_Hitbox`'s Damage, Angle, KBG, FKB, BKB and Size take a variable (`Angle=STICK_ANGLE`, `Damage=VAR_0`, `Size=charge`, an ID such as `0x0F000300`) with flags after it: `|FOLLOW` (read again every frame while the hitbox is out), `|WORLD` (Angle: a screen angle, mirrored when facing left), `|NEG` (minus it); they compile to the ID in the parameter word (flags in bits 20-23) and show by name. New variable names `STICK_ANGLE` / `STICK_ANGLE_RAW` / `STICK_LEN`, the C-stick's, `ROT_X` / `ROT_Y` / `ROT_Z` (`0x0F0003C0`-`3C8`). Help and four new examples (a stick-aimed hit, one that follows the stick, the fighter's rotation as the angle, a hitbox growing with a charge; an Extended capsule aimed with the C-stick). The Hitbox Viewer draws a variable with the script's last `SET_FLOAT` of it (else a stand-in) and lists it in the Extras column. Tested by `hitbox_var_test.cs` (build it next to the built exe: `csc -out:HvTest.exe -r:SALT.dll -r:SM4SHCommand.exe` + mono's mscorlib / System / System.Core, `-nostdlib`; `mono HvTest.exe Events.cfg Aliases`: 122 checks, 0 failures). v1.4.10: **Gravity_Set** (exe_v42): `Gravity_Set(Accel=0.02, MaxFall=0.6, Mode=0)` sets a fighter's gravity and max fall speed for the rest of the move (Mode bits: 1 multipliers of its own, 2 cut a faster fall at once, 4 no fast fall; -1 keeps its own); it ends by itself at the next status, a hit that takes effect, a ledge grab or a KO. In New Commands / Fighter state with its help and examples; the variables `GRAVITY` / `MAX_FALL` (`0x0F000337` / `338`, read only) have names. v1.4.9: **New_Var** (exe_v40): `New_Var(Name=charge, Type=int, Initial=0, Scope=move)` declares a variable with your own name (int or float, a starting value, kept per object or reset per move; slots `0x0F000380`–`0x0F0003BF`, 64 per object). The name compiles in every variable parameter of every open script (and in int parameters that take a variable ID, such as `SUB_FLOAT_2`'s) and is shown wherever the variable is used; the command stores the name, so opening the file again brings the names back. `Slot` is optional (the name's slot, else the lowest free one) and shown when the script is shown again. View > Commands has it under New Commands / Variables with its help, examples and the names declared in the open scripts; hovering a name shows its slot, type and scope. Int parameters that hold a variable ID (named `...Var...`: `SUB_FLOAT_2`, `Float_Var_Compare_Var`, ...) now show the variable's name (`VAR_0`, a New_Var name) like variable parameters do. v1.4.8: `Leave_Ground_Cancel(Enabled)` (exe_v39: a grounded move goes on in the air instead of ending in Fall) in New Commands / Fighter state, with its help and examples. v1.4.7: View > Commands puts every command this mod adds (33 then) under one group, **New Commands** (first in the list), in subgroups (Hitboxes & hits, Fighter state, Inputs, Position & rotation, Animation, Targets & tracking, Threads); vanilla commands stay where they were. Each new command has in-depth help (how it works, each parameter's values, gotchas) and several complete examples, and clicking a group shows its overview (targets, compare methods, variables, what the commands need). Variable names (`VAR_0`, `SELF_HIT`, ...) compile in int parameters too (the new commands' `Variable` parameters and `SUB_FLOAT_2`'s were refused: "must be a whole number"), and the new commands' `Variable` parameters are variables, shown by name. v1.4.6: threads fixed (a script with a `Thread_Start` block was cut at the block when its file was opened again: everything after it was lost), and the Hitbox Viewer runs thread blocks on their own; new commands Hit_Check / Hit_Get (what an attack connected with: hurtbox, shield, ...), Rotation_Get / _Set, Position_Get / _Set, Motion_Get / _Set, Last_Hit_Get, Target_Slot_Get and the fighter-state commands (Status_, Hitstun_, Hitstop_Set, Damage_, Body_State_Set, Armor_Set, Item_State_Set, Stage_Collision_Set, Joint_Position_Get, Animation_Rate_Set) (`ACMD-new-commands.md`; they need the matching cross_f.rpx). v1.4.5: `ModAnimNames.txt` names Supamario's Kamehameha projectile scripts (fly1-3, finish1-3). v1.4.4: the Hitbox Viewer plays a mod's scripts with their own animations from other motion folders and draws the held model they show (Kirby's Marth-copy sword aerials: `marthbody` animations, `marthsword` on `LHaveN`), from `->` lines in `ModAnimNames.txt`. v1.4.3: `ModAnimNames.txt` names the scripts the mods add (Kirby's Marth-copy sword scripts); loaded with `AnimNames.txt`, which keeps your own labels. v1.4.2: kinetic types listed in Set_Kinetic_Handler's description; Track_Target Mode bit 4 (no gravity). v1.4.1: Hitbox Viewer fixes (Extra hitbox commands, fractional FRAME / WAIT timers, the selected tab's script) and a DI multiplier. v1.4.0: usage examples in View > Commands.

**Run:** needs .NET Framework 4 (built into Windows 10/11). Windows may warn that the exe is from an
unknown publisher ("More info" > "Run anyway"); if the zip was downloaded, right-click it > Properties >
Unblock before extracting. A file or fighter folder can be dragged onto the exe (or given on the command
line) to open it. If anything goes wrong, the error and its details are written to
`Sm4shCommand_errors.log` next to the exe.

**Build:** open `Sm4shCommand.sln` in Visual Studio (Windows, .NET Framework 4.0 or later) and build. On Linux
(v1.4.7's exe): mono's `xbuild` with Microsoft's C# compiler (Roslyn, from the .NET SDK, as for Sm4shExplorer:
`tools/sm4shexplorer/README.md`), on a copy of this folder with two case links the project files expect
(`ln -s Params SALT/SALT/PARAMS`, `ln -s Gui SM4SHCommand/GUI`):
`xbuild SM4SHCommand/SM4SHCommand.csproj /p:Configuration=Release /p:CscToolPath=$PWD/roslyn /p:CscToolExe=csc`.
`Events.cfg`, `AnimNames.txt` and the `Tooltips` and `Aliases` folders are copied next to the exe (regenerate the tooltips with `python3 make_tooltips.py`). (The FastColoredTextBox reference used to
point at the original author's desktop; it now uses the bundled DLL.)

## What changed

| Problem | Fix |
|---|---|
| Variables showed as `LA-Int[1]` | Shown as their raw value, `0x2100000D` (like FITX and the game's code). Both forms, and FITX's `var 0x...`, compile. View > "Show variables as LA-Int[1] style" brings the old form back. |
| Hidden scripts weren't listed | In fighter (folder) and project mode, scripts that aren't in `motion.mtable` (subroutines reached through JUMP/CALL, unused scripts) are listed after the motion table entries as `[unlisted] name`, in grey. |
| Save did nothing while scripts were open | Open tabs are compiled before saving (they used to be compiled only when their tab closed). The toolbar Save/Open buttons had no click handlers. In fighter mode, files were written to the working directory instead of where they were opened from. |
| Hitbox fields were missing / wrong | The bundled `Events.cfg`, loaded on top of SALT's definitions at startup, was older than SALT and replaced its hitbox definitions (Special_Hitbox's fields as `Unknown`, X/Z swapped, Rebound/SFXLevel missing). It's now generated from SALT's table (`make_events_cfg.py`). |
| Scripts named by hash | `AnimNames.txt` (next to the exe) lists standard animation names (about half of a fighter's `game.bin` scripts on Kirby, Captain Falcon and Bowser). Tools > Parse Animations now saves the names it finds there, and right-click > **Set Name** names a script (or labels a hash whose real name isn't known), so names only need finding once. Names show in file, fighter and project mode. |
| Parsing animations by hand every time | Tools > **Auto-Parse Animations on Open** (on by default, remembered in `Sm4shCommand.ini` next to the exe): opening a file, fighter folder or project parses that fighter's `motion` folder automatically, found next to the opened folder or one of its parents (`fighter/NAME/motion` for `fighter/NAME/script/animcmd/body`). Each folder is parsed once per session; turning the setting on re-parses the current one. The names are saved to `AnimNames.txt` as with Parse Animations. The "LA-Int[1] style" view option is remembered too. |
| JUMP/CALL targets couldn't be opened | The hash in `JUMP(Hash=0x...)` / `CALL(Hash=0x...)` is underlined; **Ctrl+click** it to open that script. Hovering it shows the script's name. |
| Couldn't add scripts | Right-click > **Add Script..**: an animation name or `0xHASH`. In a fighter folder you pick which of game / effect / sound / expression get one (all four by default; v1.7.42: a hash already in `motion.mtable` or in another of the files is fine, only the missing scripts are made, never a second entry), and you choose whether it also goes into `motion.mtable` (a new motion) or stays unlisted (a JUMP/CALL target). |
| Motion_Get read only fighters' animations, the viewer didn't run it; no trail outlived its move (v1.7.43) | motion_trail v1 (`tools/motion_trail_cave.py`, over got_hit's be400445): Motion_Get takes Target 13 (the owner: an article's fighter), 100 + N (this object's article N, the newest) and 200 + N (the owner's article N), from scripts and threads alike; the Hitbox Viewer simulates its Target 0 (What 0 the animation ID from motion.mtable, 1 the drawn frame, 2 the rate; other targets 0). New **Trail_Start(ID, + Sword_Glow's parameters)** / **Trail_Stop(ID, FadeTime)** (New Commands / Effects): a sword trail that stays up across moves until turned off by its ID (fighter or article); the viewer draws it to the script's end, Trail_Stop fades it. Help and examples in View > Commands; docs/acmd-extra-commands.md. |
| Hashes without scripts couldn't be given one (v1.7.42) | A `motion.mtable` entry with no script in a file was listed like any other and opened with no tab for that file (one with no script anywhere opened empty); the fighter's animation / ModAnimNames.txt names weren't listed at all; Add Script.. put an empty script in every open file at once and never made a missing file. Now every hash the fighter knows is listed (greyed "(no script)" where no file has one), its tab shows a "(no script)" tab per file without its script, and typing in it or **Create Script** makes it (below, "Scripts for hashes without scripts (v1.7.42)"). |
| No animation IDs | View > **Show Animation IDs** (on by default, remembered in `Sm4shCommand.ini`) lists each script with its animation (motion) ID: its index in `motion.mtable`, the number the game's code uses for the motion (`MotionModule` / `func_22(0x5f, ...)` in MSC), e.g. `0x5F - AttackS4`. The script's tooltip and its tab show it too, and the filter box matches it (`0x5F`). Fighter and project mode, and single-file mode when `motion.mtable` is next to the opened .bin (scripts are then listed in ID order, then the unlisted ones). Tools > **Go to Animation ID..** (Ctrl+Shift+G; Ctrl+G is the editor's Go to line) opens a script by its ID (hex, `0x383` or `383`). |
| Undo emptied the script | Opening a script put its text in the undo history, so pressing Ctrl+Z past your own edits removed the whole script. Loading isn't an undo step any more. |
| EFFECT_FOLLOW_COLOR unlabeled, in hex floats | Its parameters are named and typed: `Graphic, Bone` (int), `X, Y, Z, XRot, YRot, ZRot, Size` (float), `Terminate` (int), `R, G, B` (float, 0-255), e.g. `EFFECT_FOLLOW_COLOR(Graphic=0x1000012, Bone=0x0, X=10.0, Y=0.0, Z=-50.0, XRot=0.0, YRot=90.0, ZRot=0.0, Size=5.5, Terminate=0x1, R=250.0, G=0.0, B=250.0)`. Float parameters also accept the hex float bits int parameters show (`0x437A0000` = 250.0; up to `0xFFFF` a hex value is that number), so older text still compiles (same bytes). |
| Colors | The name of a command with R, G, B parameters (`EFFECT_FOLLOW_COLOR`, `Color_Overlay`, ...: any command whose definition names three parameters R/G/B or Red/Green/Blue) is drawn in the color they make. Right-click the line > **Pick Color for ...** opens a color picker set to the current color and writes the chosen R, G, B (one undo step; 0-1 values stay 0-1). |
| Numbers only in hex | View > **Show Numbers as Decimal** (remembered in `Sm4shCommand.ini`): int parameters show as decimal (`Angle=361`, `KBG=100`). Int parameters that hold float bits show as floats (`unknown=0.6f`; View > **Show Float Values in Int Parameters as Floats**). Hashes, effect / sound IDs and bit fields stay hex: values above 0xFFFF, and parameters listed in View > **Parameters Always in Hex..** (default: Hash, Graphic, GFXLeft, GFXRight, SFX, HitBits, Flag, Variable1–3). Every form compiles in any int parameter (`0x169`, `361`, `1.5f`), with or without the setting. Checked on 3,443 scripts (Kirby's game/effect/sound/expression and weapons, Captain Falcon): the same bytes back as with hex. |
| Comments were lost on save | `// ...` (on its own line or after a command) and `/* ... */` comments are kept. The game's .bin has no room for them, so saving writes each commented script's text to `FILE.comments` next to the file (e.g. `game.bin.comments`; deleted again when no script has comments); the game never reads it. Opening a script shows that text again. If the .bin was changed by another tool since, the comments go back onto the lines that still match (compared by what they compile to, so `0x169` and `361` match). File and fighter mode (not project mode). A comment after a command used to be a compile error; comments inside `if` blocks are fine too. |
| Editing a parameter meant clicking or arrowing to it | View > **Jump Between Parameters** (off by default, remembered in `Sm4shCommand.ini`): **Tab** selects the next parameter's value on the line, so typing replaces it (in a `Hitbox`: ID, Part, Bone, then Damage, ...); **Shift+Tab** goes back; after the line's last parameter it goes on to the next line that has some (in `if(Bit_Variable_Test(...))` the inner call's values). View > **Parameter Jump Key..** picks another key. Off, Tab works as before. |
| Value tooltips | Hovering a number in a parameter explains it, from the text files in the `Tooltips` folder next to the exe. They're generated from the MSC Note Sheet, the fighter_param sheets and the article list, with `make_tooltips.py`. They cover variables (work variables, fighter_param stats, STrans / STransGroup IDs, the position variables `0x0F0000xx`), common effect IDs in `Graphic=`, the 361 angle, and each fighter's article IDs and special-move params (`0x05`–`0x09xxxxxx`, with default values). Per-fighter entries are used when the open path is `.../fighter/NAME/...`. **Right-click a number > Edit Tooltip..** adds or changes one in `Tooltips/custom.txt`. Tools > **Reload Tooltips** / **Open Tooltips Folder**. The file format (filters by fighter, command, parameter name, type or position) is described at the top of `SM4SHCommand/Classes/Tooltips.cs`. |
| Variable aliases | Names for variables, e.g. `SET_FLOAT(Value=1.5, Variable=LASTHIT_HITSTUN_MUL)` instead of `0x0F000052`. Loaded from the text files in the `Aliases` folder next to the exe (`NAME = 0x0F000052`, any variable form works; `custom.txt` for your own, it wins). `Aliases/variables.txt` (from `make_tooltips.py`) names the common variables of `tools/position_vars_cave.py`: `POS_SELF_X` … `POS_OPP_OFFSET_X` … `POS_SLOT1_X` …, the combat ones as `TARGET_QUANTITY` (`SELF`, `OPP`, `LASTHIT`, `SLOT1`–`SLOT8` × `HITSTUN`, `HITSTUN_DEALT`, `HITSTUN_MUL`, `HITSTOP_SHAKE`, `HITSTOP`, `OFFSET_X/Y/Z`) and `SELF_ANIM_RATE`. The input / state variables (`0x0F000100`–`0x0F00025F`) are `TARGET_QUANTITY` too: `SELF_ATTACK`, `OPP_JUMP_PRESSED`, `LASTHIT_INPUT_OFF`, `SELF_STICK_X`, `SLOT2_DAMAGE`, `SELF_INTANGIBLE`, ... (docs/position-variables.md "Inputs and state"). View > **Show Variable Aliases** (on by default) shows them by name; names always compile, case doesn't matter, and tooltips work on them. Tools > **Reload Variable Aliases** / **Open Aliases Folder**. |
| Tooltips stayed on screen | The editor's tooltip only went away on a mouse move over the editor, so after switching programs, moving the window or changing tabs it stayed over other tabs, sometimes for good. It's now hidden as soon as the pointer isn't over a visible editor in the active window (and a tooltip still waiting for its delay isn't shown then). |
| No list of what commands exist | View > **Commands..** (**F1**): every ACMD command in groups by what it does (Script flow, Variables, Hitboxes, Grabs & throws, Effects, Sound, Camera, Movement, Items, ...), with its description, each parameter's type and meaning, and a template line. Search filters by name, identifier, description or parameter ("knockback", "B738EABD"). **Insert into Script** (or double-click / Enter) adds the command below the caret in the open script with its first value selected; **Copy** copies it. The group is each command's `Category:` line in `Events.cfg`. **Examples:** 332 commands show a usage example under the template: a real use from the game's scripts (`// fighter, script (file)` and the line, with its block for True / False / Else / Set_Loop; `make_examples.py` picks them from the vanilla fighter folder into `vanilla_examples.json`), and, for the new commands, hand-written ones (`EXAMPLES` in `tools/acmd_ext_help.py`). **Insert Example** adds it below the caret (comments included, indented like the caret's line); **Copy Example** copies it. They're the `Example:` lines in `Events.cfg`. **New Commands** (v1.4.7): every command this mod adds is in this one group, at the top, in subgroups (`Category: New Commands / Inputs`: a group `A / B` is shown as B inside A); each has a **help** section after its parameters (`Help:` lines: how it works, the parameters' values, gotchas) and several examples, and picking a group shows its own help (`Group:` blocks: for New Commands, the targets, compare methods, variables and what the commands need). The help, groups and examples are written in `tools/acmd_ext_help.py` (`acmd_ext_cave.py --labels` puts them in `param_labels.json`, `make_events_cfg.py` in `Events.cfg`); search finds words in the help too. |
| Unknown parameters, wrong types | Every `unknown` parameter is labelled from the game's command handlers (`docs/acmd-params.md`; data in `param_labels.json`, applied by `apply_param_labels.py`). 85 commands' int/float types are fixed, 62 `unk_` commands are named (old `unk_XXXXXXXX` names still compile), and misnamed commands give their real name in the description. |
| Command definitions / descriptions | Tools > **Command Definitions..** edits names, parameter names and types, and descriptions, and adds new commands; Save writes `Events.cfg`. Hovering a command in the editor shows its description and parameters; hovering a parameter shows its name, type and description. A description can run over several lines (each further line in `Events.cfg` is a line break; Save keeps them), e.g. Set_Kinetic_Handler's kinetic types, one per line in groups (in the air, jumps, on the ground, moved by the animation, ledge, hit, ...). A long one is cut to its first 24 lines in the editor's tooltip (the command list shows it all), and hovering a parameter's value shows the description's line for that value (`Set_Kinetic_Handler(ID=0xA)`: "0x0A  AIR_STOP - in the air with no drift control"). |
| No way to see hitboxes | Tools > **Hitbox Viewer..** (Ctrl+Shift+H) on an open ACMD script shows its game script's hitboxes on the fighter's own model, posed by its animation, frame by frame: Play, `<` `>` and the slider step game frames (`Set_Frame_Duration` / `Frame_Speed_Multiplier` slow the animation as in game). Timers can be fractional: `FRAME(Frames=8.2)` comes out on the first game frame at or past 8.2 (frame 9 at normal speed), and `WAIT(Frames=0.2)` takes one frame (it isn't rounded down to none). The fighter folder must be laid out as in the game: `NAME\model\body\c00` (model.nud, model.vbn, model.jtb), `NAME\motion\body\main.pac` and `NAME\script\animcmd\body`; the animation is found from the script's name. There is one viewer: it shows the script of the tab selected in the main window and switches when you pick another script tab (Ctrl+Shift+H again brings it to the front). Picking another animation in the list shows that animation's game script (the saved one in game.bin; edits are followed for the open script), or no hitboxes when it has none. The models are textured (model.nut; **Textures** turns it off). Hitboxes are colored by ID, extended ones drawn as capsules (all the hitbox commands, including `Extra_Special_Hitbox` / `Extra_Extended_Special_Hitbox`, whose six extras are in the list's **Extras** column), with their launch angle (`S` for 361); intangible / invincible / super armor are shown. `True` / `Else` blocks: the **Conditions** tab (v1.7.37) picks each branch (Auto: from what the scripts set; **If conditions true** for what can't be known). Drag to rotate, right-drag to pan, wheel to zoom, double-click for the side view; **Bones** shows the skeleton, **Meshes..** the hidden expression meshes. The viewer follows the editor as you type (a script that doesn't compile shows the saved one, with the error). **Enemy**: Mario (the `mario` folder next to the fighter's, e.g. `fighter\mario`; **Enemy model..** picks another fighter folder, remembered) stands where the picked hitbox hits, takes the hit (hitlag), then flies along the calculated trajectory with his damage animation. The corner of the view says what state he's in (hitlag, hitstun and frames left, which cancels he could use, out of hitstun). **Play until the enemy can act** (remembered) makes the timeline run past the end of the animation (the attacker holds its last pose) to the frame he's out of hitstun. **Show hitlag freeze** (remembered) puts the frames both fighters stand still in hitlag (and any `SELF_HITSTOP` / enemy hitstop from the script) on the slider, so playback is in real game frames; the label shows the script frame and "(hitlag freeze)". **Floor** (on by default) keeps the enemy on the ground line; off, he follows the trajectory through it. Pick a hitbox in the list for the **knockback / hitstun calculator** (Sm4sh-Calculator's formulas): target fighter (all 58, from `Viewer\Fighters.txt`), target and attacker (rage) %, smash charge, staleness, crouch cancel, aerial target, launch rate, DI (**DI at** a stick angle; **DI x** multiplies how far DI turns the launch: 0.5 half, 2 double, 0 none). An Extra hitbox's own extras count too: HitstunMul, HitstopMul / HitstopFrames (enemy hitlag), SelfHitstopMul / SelfHitstopFrames (attacker hitlag) and DIMul (multiplied with **DI x**). **Hitstun x**, **Attacker hitstop x** and **Enemy hitstop x** multiply the hitstun and the two hitlags (before the script's own modifiers). It gives damage, knockback, launch angle and speed, hitstun and the first actionable frame, hitstun cancel frames (worked out again for the final hitstun, and later by any hitstop frozen during it), hitlag, shield stun and the distance travelled, and draws the trajectory (no stage) in the view. The script's own modifiers count: `SET_FLOAT` to the hitstun / hitstop variables (`LASTHIT_HITSTUN_MUL`, `OPP_HITSTUN_MUL`, `LASTHIT_HITSTUN`, `LASTHIT_HITSTOP` / `_HITSTOP_SHAKE`, `SELF_HITSTOP`, ... `0x0F000040`–`0x0F000057`) change the hitstun, hitlag and when the enemy flies, at the frame they run relative to the hit, and are listed under the results; the animation rate variable (`0x0F000098`) speeds up the timeline, and the hitbox's own Hitlag multiplier and electric effect are used. Any fighter whose folder has model, motion and script. |

Also:

- **Compile errors instead of crashes or silent damage.** A line that doesn't compile (unknown
  command, wrong number of parameters, a value that isn't a number, an unclosed `{`) stops the save,
  shows the tab and selects the line with the reason. Before, a missing parameter was silently left
  out or the app threw. Closing a tab with an error asks before discarding the changes.
- **Script_End** is added back if it's deleted (the game reads past the end of a script without it).
- **Numbers** are written in a culture-independent, exact form (floats round-trip bit for bit; a
  Windows decimal-comma locale no longer breaks parameter lists).
- **Name lookup:** `Else` and `ELSE` are different commands; exact-case names win.
- **Intensity_Special_Hitbox** listed 46 parameters for a 48-word command, so saving zeroed its last
  word; it now has 47.
- The tree filter box no longer throws when narrowing the list.
- Empty motion.mtable slots show as `(empty)` (with their animation ID).
- The toolbar/window images are embedded as plain PNG/ICO files (`SM4SHCommand/Resources/`) and loaded
  by `Images.cs`, instead of being serialized into the forms' .resx; a startup failure is logged and shown
  instead of the program silently not opening.
- The folder picker falls back to the standard folder dialog if the Vista-style one can't be created.

## Effects in the Hitbox Viewer (v1.5.0, Level 1)

The viewer runs the effect script of the same name (effect.bin next to game.bin, or the open tab's effect editor,
followed as you type) on the game script's timeline: each game frame moves it by the same animation frames
(`Set_Frame_Duration` / `Frame_Speed_Multiplier` / the animation rate in the game script slow it as in game; the
effect script's own are ignored, the motion's rate is one), with the same `FRAME` / `WAIT` timers, loops,
`True` / `Else` (the **Conditions** tab, v1.7.37; **If conditions true** for unknown tests) and threads.

- **What it reads.** Every effect command, by its name and its parameters' names (Events.cfg / the ACMD events
  sheet): `Graphic_Effect*`, `External_Graphic*`, the `EFFECT_*` family (`_FOLLOW*`, `_FLW*`, `_FLIP*` with their
  GFXRight / GFXLeft, `_COLOR`, `_ALPHA`, `_GLOBAL`, `EM_EFFECT_*` ...): the effect ID, bone, offset, rotation, size,
  its colour / alpha; `LAST_EFFECT_SET_COLOR` / `_ALPHA` / `_RATE` / `_SCALE` (and `LAST_PARTICLE_SET_COLOR`) on the
  last effect; `Terminate_Graphic_Effect` (by ID), `EFFECT_OFF` / `EFFECT_REMOVE_ATTR` (all), `EFFECT_OFF_HANDLE`
  (the last), `EFFECT_DETACH_KIND` (a following effect stays where it is); sword trails (`Sword_Glow`, `Sword_Glow2`,
  `Sword_Trace`, `AFTER_IMAGE*`: every command with Bone1 / Bone2) and `Terminate_Sword_Glow` (+ its FadeTime); screen
  and light effects (tints, flashes, lights, wind, `EFFECT_PAUSE` / `_RESUME`, the `_WORK` calls whose ID is in a
  variable) are listed, not drawn.
- **Following or one-shot.** The developers' `EFFECT_FOLLOW*` / `_FLW*` (`External_Graphic` = EFFECT_FOLLOW,
  `Graphic_Effect4` / `5` / `6` = `EFFECT_FOLLOW_NO_STOP` / `_RND` / `_ALPHA`) move with their bone until terminated
  or the script's end; the others are placed on their spawn frame and stay there, shown for their emitter set's
  lifetime (the .ptcl's one-time emitters: start + emission + particle life), a set that never stops by itself until
  terminated, an effect whose files aren't there (common effects) 20 frames.
- **Names.** An ID `0xBBBBnnnn` is entry nnnn of bank 0xBBBB (docs/efc-format.md): the fighter's
  `effect/NAME/NAME.010d0000.efc` names the `.ptcl`'s emitter set (and an effect model), shown as the effect's name
  (`PtcSupamarioGfCsg_Crg`, `model EffSupamarioGfCsgBas`); bank `0x300 + kind` is looked up by the fighter kind's
  folder (this fighter's, else the sibling `fighter/<kind>`: Kirby's copies use Hero's 0x345), a port's base fighter's
  number in its own folder (Hero's 0x32C, Robin's); common effects (`0x01000000 +`) from the tooltips (gfx.txt).
- **In the view.** Each effect is a sphere (radius 2 x Size) at its bone + offset, with its axes (X red, Y green,
  its forward Z blue) turned by its rotation (degrees, X then Y then Z), coloured by its set colour, dashed when
  one-shot, labelled with its ID and name (**Labels**); sword trails are the blade's line with a fading band over its
  last frames (**Trails**). **Markers** (v1.5.0's **Effects**) turns them off. The **Effects** tab next to the hitboxes lists the frame's
  effects (or **every effect of the script**): ID, name, bone, offset, rotation, size, colour / alpha / rate / scale,
  follow or one-shot, its frames (and why it ended), the facing check; trails and screen events below them.
- **Flip facing** turns the scene round as the game turns a fighter facing left (and shows a `_FLIP` call's
  GFXLeft). Effects turn with it rigidly here; in game an effect isn't simply turned: what the God Fist / Core Breaker
  ports learned (tools/xv2_smash_fx.py `facing_check`: on bone 0 only a height / forward offset and a Y turn of 0 or
  180, on any other bone no offset and no turn) is checked, and an effect that breaks it is marked `!` in the view and
  in the list, with why.
- **Approximate / not done (Level 1).** (v1.6.0 draws particles, models and trails: below.) The effect's own
  rotation order and the game's left-facing transform of effects aren't decoded (see Flip facing); `Random*` offsets
  are left out; an effect whose ID comes from a variable (`_WORK`) shows "(from variable ...)"; `EFFECT_FOLLOW_STR`'s
  bone (a name hash) isn't resolved; `Terminate` flags (end with the status) aren't modelled (the script's end is);
  one-shot lifetimes ignore a set's looping emitters' own life and `LAST_EFFECT_SET_RATE`. Tested headless by
  `effect_viewer_test.py` / `effect_viewer_test.cs` (Super God Fist, Mario's up smash / back throw, Hero, Kirby's
  BraveSword17, timeline cases: 32 checks).

## Effects drawn in the Hitbox Viewer (v1.6.0, Level 2)

On top of Level 1 (which effect plays where and when, above), the viewer draws what each effect is, from the
fighter's effect bank: the `.ptcl` emitter set's particles, the `.efc` entry's effect model and the sword trails'
textures, blended over the fighter and depth-tested against it. Toolbar: **Effects** (draw them), **HQ** (quality),
**Dark bg** (a dark background, on by default: additive effects show as on a stage), **Markers** (Level 1's spheres /
axes; **Labels** their names), **Trails**.

- **Particles** (`Classes/Viewer/Particles.cs`; a port of `tools/fx_render.py`'s Smash 4 simulation, the rules in
  docs/ptcl-format.md). Each emitter of the set is stepped one game frame at a time from the effect's start to the shown
  frame: emission (start frame + emit start, end frame for one-time emitters, interval + its random, the rate carried
  between frames, key-animated), the volume (point, circle random / even with its sweep, filled circle, sphere, filled
  sphere x the shape scale), velocity (all-direction + directional along the emit direction, spread, its random part),
  then each frame the move by the velocity it had, air resistance and gravity (world or the emitter's); life (+ its
  random), the scale / alpha / colour curves over the particle's life (eft's 3-key ramps, colour keys x colour scale x
  the emitter's colour / alpha multipliers 0x378-0x3A7), rotation (init + random, its speed), the emitter's key
  animations (rate, life, emitter scale / rotation / translation, colours, alpha, speeds, particle scale, shape scale)
  and its follow type (0: the particles move with the effect; 1: left where they were born; 2: by its position).
  Particle types: camera billboards (0, 7), Y billboards (8), XY / XZ plates in the emitter's frame (1, 2),
  directional along the velocity (3, 4); an emitter's primitive mesh is drawn instead of the quad. Texture slot 0 is
  decoded through the model textures' GX2 decoder (BC1-5, RGBA8; its channel selector), its first flipbook cell (UV
  scale); blend alpha / add / subtract (0x324); the colour combiner (0x314: colour, colour x texture, colour 1 to
  colour 0 by the texture). Distortion passes aren't drawn. The random numbers are a fixed-seed generator per effect
  and emitter: the same picture every time, scrubbing back gives the same particles.
- **Effect models** (an `.efc` entry's `model/<name>/`): model.nud / .nut / .vbn, posed by model.omo from the
  effect's spawn (looped while it follows, held on its last frame for a one-shot), its materials' `NU_effColorGain`
  (colour and alpha) and `NU_effTransUV` / `NU_effScaleUV` from model.mta (else the material's own), the vertex
  colours, blended by the material (dst 2 add, 3 subtract, else alpha), placed by the call's bone / offset / rotation
  x Size. A one-shot model-only entry lives as long as its animation.
- **Sword trails** (`Sword_Glow` / `AFTER_IMAGE*`): the blade's two points on this frame and the BlurLength frames
  before (4 steps between each two), as a ribbon with its two textures: the texture ids through the game's trail-name
  table (`TrailNames.cs`: ids 1-259 the game's, 260 - 271 `tools/trail_table_cave.py`'s, 272 on `tools/kamui_trail_cave.py`'s), `<name>.nut` (NTP3 or NTWU)
  from this fighter's or the other fighters' `effect/*/trail` folders, shaded as the trail shaders 1 / 2 / 3
  (docs/native-notes.md "The trail shaders"; 3 = Hero's retracting trail), faded over Terminate_Sword_Glow's frames.
  A trail whose texture isn't found keeps Level 1's band.
- **Responsiveness.** Particles a set's emitter keeps: 150 (HQ 600), quads drawn a frame: 2,500 (HQ 8,000); the
  status line says when a cap was hit. Without HQ the effects are drawn at half resolution and added back smoothed
  (an explosion's screen-filling glows: about 0.2 s a frame at worst, 60 ms typical, against 0.5 s), textures
  nearest-sampled unless blown up past twice their size; HQ draws at full resolution with bilinear textures. A
  simulation is kept per effect and stepped on as the frame moves on (a frame back starts it again).
- **Approximate (no game shaders, no bloom).** The emitters' own pixel / vertex programs aren't run: the combiner
  word decides the colour, and the alpha comes from the texture's own alpha channel when it has one, from its red
  when its alpha is constant (BC4's R R R 1; the converted effects' programs read it so); no HDR / glare / bloom,
  no refraction (distortion passes and trail shaders 1001 / 1002 left out, the latter drawn as 1); premultiplied
  (ONE / INV_SRC_ALPHA) trail blending assumed; no lighting on effect models (`NU_angleFadeParams`, `NU_effRotUV`,
  the efc's mesh-switch records not read); complex emitters' fields (random / magnet / spin / collision /
  convergence / curl noise), fluctuation and child emitters, stripes (types 5 / 6 drawn as quads in the emitter's
  frame), velocity stretch and texture slot 2 aren't simulated (slot 1 is a mask since v1.6.1); eft's random generator isn't reproduced (the
  sets' shapes and timings are, the exact scatter isn't); a
  following effect's particles vanish when it's terminated (the game lets live ones finish). (v1.6.1: rates and
  common effects are drawn: below.) The view's camera is orthographic: a
  flat ring on the ground (Fake Death's) is edge-on from the side; drag to look from above.
- **Tested** headless by `effect_viewer_test.py` / `.cs` (58 checks): the live particles on frames 0-29 of the God
  Fist's Csg_Crg and Csg_Circle, Core Breaker's Cor_Fire, Fake Death's ring and Mario's up special sets equal
  `tools/fx_render.py`'s simulation of them (every emitter with no random life / gap), a particle's path (velocity,
  air, gravity) equals it to 0.002, the fixed seeds (stepping on and back), the textures equal `tools/ptcl.py`'s
  decode, the God Fist aura and Core Breaker orb models' frames and colour gain equal `tools/mta.py`'s and they pose,
  the trail ids / names / Hero's textures, the blending; plus Level 1's 32. Screenshots (God Fist, Core Breaker,
  Fake Death, Kirby's BraveSword17, Mario's forward smash) under Xvfb.

## Effects: scripts, common bank, rates (v1.6.1)

- **Where the scripts come from: one rule for hitboxes and effects** (`HitboxViewer.PickCommands`,
  `Classes/Viewer/ViewerScripts.cs`). The viewer shows the selected tab's animation. While it is shown, each script
  (game for the hitboxes, effect for the effects) is that tab's editor text, compiled as you type; a compile error
  shows the saved script and says why. Another animation picked in the viewer's list shows that animation's saved game
  and effect scripts. The saved files are the ones open in the main window, else the game.bin / effect.bin next to
  them on disk (read again when they change on disk; read from a copy, so the main window can always save over them).
  - Fixed: picking another tab in the main window kept the first tab's effect editor (its edits drove the effects of
    every script shown after it); the effect.bin next to game.bin was read once when the viewer opened (later saves
    weren't seen); in single-file mode an effect.bin opened alone was refused ("No game.bin is open") or its script
    taken for the game script. Now an effect.bin (or sound / expression.bin) opened alone shows its effects with the
    game script's hitboxes from the game.bin next to it, and a game.bin opened alone finds its effect.bin.
- **Common effects** (ids `0x01000000 +`, bank 0x100: dust and landing clouds, hit sparks, fire puffs, ...). The game
  keeps them in `data/effect/common/common.010d0000.efc` / `.ptcl` (+ `model/`, `trail/`), next to `data/fighter`. The
  viewer looks for that folder above the fighter's folder (`fighter/NAME/../../effect/common`, any folder further
  up too: a dump's content/patch/data, a mod's data folder). If it isn't there, **Common effects..** (next to Enemy
  model..) picks it once: the folder itself, `data/effect` or `data` (remembered in Sm4shCommand.ini,
  `ViewerCommonEffects`). Common effects are then drawn as the fighter's (particles, models, one-shot life from their
  set) and named by their tooltip name with the set after it; without the folder they stay markers, and the status
  line says how to pick it. The common trail textures (`TexCommonHammerTrace`, ...) come from its `trail` folder.
- **Effect rates.** `LAST_EFFECT_SET_RATE(Rate)` sets the last effect's playback speed: the game multiplies the
  effect's emitter-set step by it (eft's frame step x the rate; docs/ultimate-fighter-port.md: Ultimate's command of
  the same name writes the set's rate, "as Smash 4's command of the same name"), so the viewer steps the effect's own
  time by the rate each game frame: rate 2 runs two of its frames a game frame (emission, motion, life), 0.5 one every
  other game frame, the particles drawn between their steps by the fraction; its model's animation (omo / mta) plays
  at the rate; a one-shot's life becomes life / rate game frames. `EFFECT_FLW_POS_STRENGTH`'s own `Rate` does the
  same. `LAST_EFFECT_SET_RATE_WORK` (the rate in a work variable) is listed, not applied (the value isn't known
  here). The game script's `Set_Frame_Duration` / `Frame_Speed_Multiplier` / the animation rate slow the effect
  script's timers (FRAME / WAIT, as in v1.5.0) but not the particles: an effect plays on game frames at its own rate
  (the system's step), as the trails do (docs/native-notes.md "Sword trails": the tick's step x the trail's rate);
  `LAST_EFFECT_SET_DISABLE_SYSTEM_SLOW` exists for the global slow-down, which the viewer has none of.
- **Texture slot 1** (new, approximate): an emitter's second texture (vanilla fire, e.g. Mario's: a shape flipbook
  over a noise texture) is drawn as a mask on the first (its first cell, its own UV scale): the fire puffs no longer
  show as squares.
- **Tested** (`effect_viewer_test.py` / `.cs`, 80 checks, 0 failures): rated lives (2, 0.5, 1.5, 1); three
  `LAST_EFFECT_SET_RATE`s in a script; `EFFECT_FLW_POS_STRENGTH`'s Rate; every particle of the God Fist's Csg_Circle at
  rate 2 on game frame 1 + t = at rate 1 on 1 + 2t, at 0.5 on 1 + 2t = at 1 on 1 + t, half a step drawn between; the
  aura model's frame at 0.5 / 2; the common bank found as the game lays it out and picked from data / data/effect /
  the folder (the game's own common files aren't in this repository: the test puts a stand-in there, Supamario's bank
  under the common name), its sets, model, names, life and particles; without it markers and tooltip names; the
  script rule (single-file effect.bin and game.bin, fighter mode's sub-tabs, the editor text compiled, an edit, a
  compile error falling back with the error, another animation's saved script, game.bin read from disk next to an
  effect.bin, a file changed on disk read again). The editors themselves (FastColoredTextBox) don't load on Mono:
  the rule picking a tab's editor is what's tested headless.

## Model parts, visibility, colours, arcs (v1.6.2)

- **Model parts tab** (next to Hitboxes / Effects; the toolbar's **Model parts..** opens it, replacing the v1.4 mesh
  dialog): every mesh of the fighter's model (and of the held model) with a **Show** box, what the frame shows without
  your choice (**Now**) and **Why** (your choice, a visibility group, the visibility animation, the default). Ticking a
  box overrides it; **Reset to script / default** drops your choices, **Show all** / **Hide all**. Choices are kept per
  fighter while Sm4shCommand runs. Below the list: the script's visibility commands so far and the groups' states.
- **Which meshes show by default (the Pac-Man ball bug).** Smash 4 decides it per motion from the model folder's own
  visibility animations: `material_anime_face.pac`, `_eye.pac`, `_eyelid.pac` (packs of MTA4 files named after each
  motion, `FitMarioBodyMainF00DamageHi1.mta`, whose visibility tracks switch the `_VIS_O_OBJ` meshes key by key: Mario's
  FaceN / Ouch / Blink / Nohat, Kirby's eyes and big body ...). The viewer now reads them (`Classes/Viewer/MeshVisibility.cs`
  MaterialVis): on each frame the motion's own tracks, and for a motion without a file the neutral state (Wait1's frame
  0). Meshes no track names keep the name rule (expression variants hidden). Not found in any data file: the model's
  `model.moi` lists the `_VIS_` objects (name, bone, index) but no default state; `model.xmb` / `model.nud` / the
  fighter's vl params have none either.
- **The scripts' visibility commands on the timeline.** `Model_Changer(ChangerID, ChangerState)`,
  `VIS_SET_DEFAULT(Group, State)`, `VIS_BACK_DEFAULT(Group)`, `VIS_RESET_DEFAULT(Group)` and `Visibility(State)` (the
  whole model) are run from the game, effect **and expression** scripts (the expression script now follows the same
  rule as the others: the tab's expression editor, else expression.bin), each group's state per frame, the scripts
  merged (the later change wins). `Visibility(State=0)` hides the model. A group's meshes are in the game's code (the
  VisibilityModule, accessor +0xA8: `Model_Changer`'s handler `0x02BD70E8` calls its vt +0xCC op 0x2711 -> vt +0x4C,
  which looks the group up in a per-fighter table of per-state part records at module +0xC and switches them through
  the ModelModule's vt +0x17C), not in the fighter's files, so they come from **`VisGroups.txt`** next to the exe
  (`fighter group state: mesh, ...` and `fighter group default: state`; shipped empty, documented in the file): a
  group listed there shows its current state's meshes and hides its others; without it, the group's changes are
  listed in the tab, not applied.
- **Effect colours and alphas as the game applies them.** The colour commands' values are 0-255 and divided by 255
  (`EFFECT_*_COLOR`, `LAST_EFFECT_SET_COLOR`: 510 = 2.0), the alphas percents divided by 100 (`LAST_EFFECT_SET_ALPHA`,
  `EFFECT_*_ALPHA`, `Graphic_Effect6` / `7`); `LAST_PARTICLE_SET_COLOR`'s multipliers (0-1.5) go on top; the light
  commands' colour (`EFFECT_LIGHT` / `_FOLLOW_LIGHT`) is the light's, not the effect's. The result multiplies every
  emitter's colour (x its own emitter colour 0x384 / alpha 0x3A4 x the particle's curves) and the effect model's colour
  gain. v1.6.0 / 1.6.1 took a colour over 5 as 0-255 and used the alpha as it was (50 meant 50 x).
  `EFFECT_COLOR_WORK` (from variables) stays as listed.
- **Body overlays / flashes** (`Color_Overlay`, `Change_Overlay` over its Transition frames, `Terminate_Overlays`,
  `FLASH_NO_STOP` / `FLASH_OFF`, `Flash_Light_Effect` / `Change_Flash_Light_Color` added as a light) tint the fighter
  (and its held model) on their frames (**Overlays**); approximate: the colour mixed in by its alpha, no shader.
- **Hitboxes** checkbox: hides the hitbox spheres / capsules and their angle arrows (the list, the calculator and the
  trajectory keep working); remembered in Sm4shCommand.ini.
- **Swooshes / streaks the right way round.** Two fixes:
  - Particles of a following emitter (0x310 = 0, "the particle points at the emitter's live matrices") are kept in the
    emitter's own space and placed by the call x the emitter matrix **of the frame shown**, its key-animated turn
    included. v1.6.0 froze the emitter's matrix at each particle's birth, so a swoosh whose emitter swings with the
    move (Mario's up smash `PtcMarioSmashHed`: its emitters turn about Y from -180 to -100 degrees over frames 2-10;
    the common forward-air arc is made the same way) stayed where the swing started.
  - Camera billboards (types 0, 7, 8) were mirrored: their X pointed to the screen's left (tools/fx_render.py's CPU
    basis), so the quad was seen from behind and every asymmetric sprite (a streak, an arc) pointed backwards. eft's
    own programs build them from the view block's billboard matrix, X along the screen's right (fx_render's
    `s4_view_block`), as the viewer now does.
  Facing left (Flip facing) the scene turns round, so effects attached to the fighter come out mirrored on screen
  while billboards still face the camera unmirrored.
- **Tested** (`effect_viewer_test.py` / `.cs`, 91 checks, 0 failures): Mario's DamageHi1 face meshes on frames 0 / 3 /
  11 against `tools/mta.py`'s reading of the three packs; the parts priority (your choice > a group > the visibility
  animation > the default) and a group switching with `Model_Changer`; the visibility commands on the timeline and
  two scripts merged; the colour / alpha scaling (`EFFECT_FOLLOW_FLIP_COLOR` 100 / 180 / 510, `LAST_EFFECT_SET_ALPHA` 50,
  `LAST_PARTICLE_SET_COLOR`, `Graphic_Effect6`'s Alpha, `EFFECT_LIGHT`); an overlay set, changed over 4 frames and
  ended; a following particle placed by the live emitter matrix (Mario's up smash swoosh), the swoosh in front of him
  facing right and mirrored facing left, billboards not mirrored in either facing. Not available here: Pac-Man's and
  Dr. Mario's files and the game's common effect bank (the forward-air arc and the attack streak are common effects),
  so the two reported cases weren't drawn; Mario's own swoosh (the same make) was.

## Model parts menu, part animations, stripes, blocks (v1.6.3)

Tested with the user's own Pac-Man, Dr. Mario and Link folders (game files: not in this repository).

- **Model parts right-click menu** (the selected rows, or the one clicked): **Show now** / **Hide now** (this session,
  as the Show box), **Hidden by default for this fighter** / **Visible by default** (saved in **`VisUser.txt`** next
  to the exe as `fighter hide: mesh` / `fighter show: mesh`, read on every start), **Follow the script / default**
  (takes your choice and your saved default away), **Isolate** (only these meshes now), **Show all**. A default is the
  fighter's neutral state: a script's visibility group still shows / hides the mesh on its frames. The order a mesh is
  decided in: your choice now; a group whose state doesn't list it (hidden); the motion's visibility animation; a group
  whose state lists it (shown); the fighter's defaults (yours over `VisGroups.txt`'s); the name rule. (v1.6.2 let a
  group's current state show a mesh over the visibility animation; now the animation decides those, so a group can
  list a body together with its face meshes.)
- **`VisGroups.txt` entries for Pac-Man**, read from his expression scripts (`Model_Changer` calls) and model:
  group 0, the 3D body / the 2D Pac-Man `PizaM` (state 1: neutral air, dash attack and others through subroutine
  `0x669E43CF`); group 1, the ghosts (forward smash 1: Blinky `Aaka`; up smash 2; down smash 3; down taunt 4; win 2: 5);
  group 2, the Final Smash power pellets `FinalpoweresaA` / `B` (the "ball", state 1 in `finalstart` only); group 3,
  the up taunt's 18 signs (`boardA`-`R`, one a state). Every group defaults to 0: in Wait only the body shows. Which
  ghost sprite the up / down smash and down taunt raise on bone `GhostA1N` (`Aaka`, `Aosuke`, `Guzuta`, `Ijike` and
  the signs all sit on it; `Pinkey` alone on `GhostB1N`) is inferred: correct the lines if the game shows another.
  The file also takes `fighter hide:` / `fighter show:` defaults now.
- **Part animations.** A fighter's `motion/body` holds more than `main.pac`: `lhand.pac` / `rhand.pac` (the hands'
  poses: fists, open hands), `NAMEpt1.pac`, `NAMEsw1.pac` ... (props, swords, Pac-Man's ghosts, signs and pellets),
  each with the same motions (`FitPacmanBodyPacmanpt1C03AttackS4S.omo` beside `FitPacmanBodyMainC03AttackS4S.omo`) on
  bones `main.pac` doesn't animate. The viewer played only `main.pac` (open hands everywhere, Pac-Man's ghosts never
  moved); it now layers the parts on the main motion.
- **Billboard bones.** A bone named `..._BILLBOARD_...` turns its meshes to the camera (`BILLBOARDY`: about the
  vertical only): Pac-Man's ghosts and signs are flat sprites on such bones, drawn edge-on (invisible) before.
- **The expression script ran late.** `SetExpression` (the main window passes the expression scripts after making the
  viewer) didn't run the scripts again, so their visibility commands waited for the first edit. It does now.
- **Emitter blocks (the translucent squares, Pac-Man's neutral air).** Two causes, both fixed:
  - A combiner that takes the alpha from the texture (0x314 = 1, or a selector naming its own alpha) on a texture that
    has none (every texel opaque: a one-channel BC4 whose selector names a missing alpha channel) covered its whole
    quad. Such a texture's shape is in its red channel: the viewer now reads the alpha from red there. Reproduced with
    Dr. Mario's real Cyclone (`PtcMariodCyclone` ring1 / impact2, `PtcMariodSmashAura`), squares before, ring after.
  - A texture with no native surface (TexRes native size 0) wasn't decoded, and its quad was drawn untextured, a
    solid block. Its original image (+0x20 format 2, RGBA8, row by row) is decoded now, with its component selector
    (Pac-Man's Final Smash eyes and scores: B G R A); an emitter whose texture still can't be read isn't drawn (the
    status line counts them). Pac-Man's neutral-air blocks come from common effects (0x1000072 / 0x1000052 /
    0x1000023): the same rules apply to them once the common bank is set.
- **Stripes** (particle types 5 / 6: eft's ribbons, the sword trails `kiseki*` and streak / beam emitters) are drawn as
  ribbons: type 5 through each particle's history of places (as many as the stripe block's history length, the
  divisions between each two smoothed), type 6 through the emitter's particles; width the particle's scale, across
  facing the camera (stripe type 0) or along the emitter's Y (1 / 2); alpha from the block's start to end alpha;
  texture U across, V along. v1.6.2 drew one quad per particle in the emitter's frame, a block or bar pointing
  wherever the emitter did. Link's up special (`PtcLinkKaitengiriSword` kiseki1) now trails the blade, both facings.
- **Effect models' UVs and colours** as the effect shader (`texas_cross.nsh` MC_EFFECT, docs/smash-run-port.md "UV
  transforms") works them out: turned by `NU_effRotUV`, `U = (u + t.x) s.x`, `V = 1 - s.y (1 - (v + t.y))` (v1.6.2:
  `u s + t`, another part of a scaled / scrolled texture); `NU_effCombinerColor0 / 1` (colour 1 + (colour 0 - colour 1)
  x the texture, by analogy with eft's interpolating combiner: the effect pixel program isn't read yet). The body
  shaders' `NU_colorSamplerUV` likewise as `s (uv + t)`.
- **Defaults**: Markers off, Labels off, HQ on. An `Sm4shCommand.ini` from an older version is reset to these three
  **once** (the `ViewerDefaults163` entry records it); what you choose after that is kept.
- **Arc / streak / beam colours and sides (open; found and fixed in v1.7.1, see "Common effects against the game's bank").** Dr. Mario's forward air plays one effect, the common arc
  `0x1000090` (`EFFECT_FOLLOW_FLIP` on bone 0, (-3, 5.5, 1), turned (-24, -11, -60), size 0.95), with no colour command
  and no trail command (`Sword_Glow` has no colour fields: a trail's colour is its two textures and shader), so its
  light yellow is the common bank's own (the arc's emitter colour keys / combiner, or its effect model's vertex
  colours, colour gain and combiner colours). Pac-Man's jab streak (`0x100008D`), Link's air grab beam (`0x10000A5`, at
  rate 4) are common effects too. The game's common bank (`data/effect/common`) wasn't among the files sent, so these
  three weren't drawn here; the viewer's billboards, polygons and directional particles were checked against Smash 4's
  own vertex programs run on real emitters (tools/latte_exec.py: the same corners, U toward the screen's right, V
  down / back along the velocity), and stripes, untextured blocks and missing-alpha blocks (the likely causes of the
  bars and blocks) are fixed above.
- **Tested** (`effect_viewer_test.py --pacman DIR --mariod DIR --link DIR`, the folders read where they are; 113
  checks, 0 failures; without the folders the 22 real-file checks are skipped): Pac-Man in Wait (body only), finalstart
  (pellets), forward smash frames 20 / 40 (Blinky on, then off), neutral air (the 2D Pac-Man through the CALLed
  subroutine, on the slowed timeline), the up taunt (one sign); the menu's defaults written to and read back from a
  VisUser.txt, a mesh hidden by default still shown by its group, and taken out again; forward smash's ghost bones
  animated by `pacmanpt1.pac` only; the ghost sprite facing the camera both facings; FinPacman's original-format
  textures (16 x 16, pupils blue); all 184 emitters of the three fighters' banks textured and none reading alpha from
  a texture without it; Dr. Mario's Cyclone ring and forward-air script; the effect UV formula; Link's up special
  stripes as ribbons both facings, mirrored. `new_var_test` 186 / 0 and `hitbox_var_test` 169 / 0 unchanged.

## Common effects against the game's bank (v1.7.1)

Checked with the game's own **vanilla** common bank (`data/effect/common`: `common.010d0000.efc` / `.ptcl`, `model/`,
`trail/`, sent by the user; game files, not in this repository) and the user's Pac-Man, Dr. Mario and Link folders.
**The viewer draws whatever common bank is in your game folder** (found above the fighter's folder, or the one picked
with **Common effects..**): if you have modded your common effects, the viewer shows yours, not the vanilla ones these
notes describe. Each fix below was read off Smash 4's own vertex programs (`tools/fx_render.py` `draw_s4`, the game's
`cross_f.rpx` shaders run on the real emitters) or its code:

- **Fighter colours for the common attack effects.** The common arcs and streaks are white in the bank; the game
  colours them per fighter. Every fighter's EffectModule holds a table (fighter_param_etc g14: common 0x8D, 0x92, 0x8E,
  0x90) with the fighter's own r, g, b for each (fighter_param words 0x13C-0x147, labelled "motion_blend" before), and a
  request for one of those ids gets it as the effect's colour (the call `LAST_EFFECT_SET_COLOR` makes; a colour command
  after it replaces it). Dr. Mario / Mario / Luigi / Sonic: 0x90 (3, 0.7, 0.25), Dr. Mario's forward-air arc's
  orange-yellow (white where it's brightest); Pac-Man 0x8D (2, 0.65, 0.55); Fox / Lucario blue, Samus / Ness green;
  Link, Marth and others white (docs/native-notes.md "Fighter colours for the common attack effects"). The viewer
  reads the game folder's `data/param/fighter/fighter_param.bin` when it finds one above the fighter's folder (your
  edited colours), else the vanilla values. A colour call's colour now multiplies colour 1 too (eft's own rule: the
  arcs' edges kept their colour 1 before).
- **Dr. Mario's forward-air arc in front of him** (both facings). The arc's sheets are directional polygons (particle
  type 4) given a tiny motion on purpose (1e-6 along the emitter's Y, 1e-8 along -Z); the game's program aims them by
  it however small, which turns them 180 degrees about Y. The viewer took them as at rest (under 1e-4) and drew the arc
  mirrored behind him.
- **rotBasis** (the emitter's 0x4C4): the game draws a particle's quad off its centre by this fraction of its size.
  Pac-Man's streak lines (`PtcCommonAttackLine`, 0x100008D) lie ahead of his fist, not centred on it.
- **Texture wraps** (each texture's sampler: mirror, repeat or clamp per axis). A 2 x 2 repeat in eft mirrors a
  quarter texture into a whole one; the viewer repeated it, so the streak's head glow (and others) came out as four
  bright corners, a square. Mirrored and clamped edges no longer blend with the texture's far edge (the Genesis beam's
  long quads drew a thin line along each edge).
- **Colour 1 with a texture's own alpha**: an emitter whose texture has its own alpha (combiner 2 with an RGBA texture)
  lost its colour 1 (black): the soccer-ball puffs (0x1000072) in Pac-Man's neutral air were sooty black, tan in the game.
- **XZ plates** (particle type 2): laid with their Y along the emitter's -Z, not +Z (the game's programs on the bomb
  rings and the Genesis beam's head meshes: they trail their particle along the beam).
- **Box volumes** (type 10): particles on the box's faces (`0x04A503C4`), not a sphere (Pac-Man's streak lines).
- Checked and left: hit sparks 0x1000001 / 0x1000002, landing smoke 0x1000006 / 0x1000007, dash smoke 0x1000009 and the
  fire puff 0x1000011 sit, move and grow as the game's programs draw them. The game lights its smoke (a stage light
  colour the programs read and the viewer doesn't have): the viewer's dust is the emitters' own cream / white.
  Stripes (types 5 / 6: the Genesis beam's lightning) aren't run through the game's programs here: unverified.
- **Tested** (`effect_viewer_test.py ... --common DIR`: the bank linked where the game keeps it, read in place; 131
  checks, 0 failures; without it, the stand-in bank as before, 113): the bank's entries (13 ids, against tools/efc.py +
  ptcl.py), the colour table (Dr. Mario, Pac-Man, Link; a fighter_param.bin in a game folder read instead), Dr. Mario's
  arc and Pac-Man's streak on the fighter's front in both facings, the wraps, rotBasis, the box volume, the beam's
  plates, and every emitter of the common bank textured with no blocks.

## Every script, effect models, UV animation, script files (v1.7.2)

- **Every script of the move runs.** The game runs all four ACMD scripts of a motion every frame (game, effect, sound,
  expression, in that order) and any command works in any of them; the viewer now does the same
  (`HitboxRunner.Others`): one timeline, each script with **its own frame cursor** (FRAME / WAIT timers, Set_Loop,
  True / Else blocks, CALL / JUMP into its own file, Thread_Start), all on the motion's rate (Set_Frame_Duration /
  Frame_Speed_Multiplier / the rate variable from whichever script sets it, from its next frame). Hitboxes, body states
  (intangible / invincible / armour), effects, trails, overlays and visibility commands from any script are the move's;
  the lists say which script a hitbox / effect came from when it isn't the usual one (`Hitbox (expression script)`).
  Up to v1.7.1 hitboxes came from the game script only and effects from the effect script only (a game script's effects
  were dropped when the move had an effect script; the sound script never ran). Vanilla cases: Pac-Man's 0xE8410CDF
  (FitPacmanBodyMainD03SpecialLwFailure) has its two hitboxes only in its expression script and 0x2BB1E8A1 its
  Special_Hitbox and its Set_Frame_Duration(7) in its effect script; Link's 0x1DDF4AA6 (EscapeAir) an effect in its game
  script. Sound commands (Sound_Effect, Stop_Sound_Effect, ...) aren't listed as effects. The sound script is followed as
  you type, like the other three (its tab's editor).
- **Effect models' single-bound parts in their bone's space.** An effect model's mesh bound to one bone (no weights)
  has its vertices in that bone's own space, placed by the bone's world matrix alone: EffCommonCrossBomb's fire meshes
  on a bone 250 units up have their vertices from -253 to -44 (the column from the ground to its flares' top at 206),
  Link's boomerang tornado's wind rings on bones 3-9 up sit at 0-12 in theirs. v1.7.1 skinned them as a fighter's
  (world x inverse bind: right for a fighter's face meshes, which are in model space), which takes the bone's bind
  transform off again: every such part was drawn that far off, a flame pillar under the stage (the user's Link up
  special) while its particles and hitboxes were in place. Rigged parts are skinned as before.
- **Particles' UV animation** (each texture slot's scroll / scale / turn, per frame, initial and random: the emitter's
  0x514-0x54C for slot 0, 0x590-0x5C8 for slot 1, the inverse-random flips 0x4DA / 0x4DB), worked out as the game's
  vertex programs do (`tools/eft_vertex.py` `uv1_lines`, fitted against them within 2e-5): a quad's corner turned about
  the texture's centre, scaled, minus the shift. The common flash (0x100001C, PtcCommonFlash; Link's air up special's
  start, many others) has a ring of a quarter texture mirrored 2 x 2 and shifted by one along V: v1.7.1 ignored the
  shift and drew four arcs bowing in round the star; it's a ring now, as the game's programs draw it (gold ring, white
  to blue star). The particles' randoms come from a generator of their own: their paths are unchanged. Approximated: the
  vertex programs aren't read, so a slot's animation is drawn whenever its values aren't the still ones; which random
  flips a particle's U / V (inverse random) is a guess.
- **Add Script File / Remove Script File** (fighter mode: a fighter's or an article's animcmd folder opened with File >
  Open > Fighter..). Right-click a motion in the tree, or the script tabs of its open tab: **Add Script File** lists the
  files that have no script for it (game, effect, sound, expression; "new KIND.bin" when the folder has no such file)
  and gives it an empty one (Script_End) under the motion's hash (the CRC32 of its lower-case name, as every script is
  keyed), opened in its own tab to edit at once; **Remove Script File** takes one out (asked first). Save writes it: an
  existing file keeps its other scripts byte for byte; a missing file is made, an ACMD file in the endianness of the
  folder's other files (big for Wii U, little for 3DS), that the game and Sm4shCommand read. The Hitbox Viewer plays the
  new script with the others (from the open files, before saving too). (Add Script.. still adds a new motion to all
  four files at once.) Saving works under Mono too now (SALT wrote through kernel32 and mapped a temp file past its end).
- **Tested** (Mono; build next to the exe, see each file's head):
  - `viewer_scripts_test.cs` (`xvfb-run mono VsTest.exe Events.cfg link pacman mariod --common DIR`): 45 checks, 0
    failures. Synthetic four-script moves (a hitbox and a body state in the effect / sound scripts, a Set_Loop in the
    sound script on its own WAIT cursor, an If / Else in the expression script both ways, a Set_Frame_Duration in the
    effect script slowing every script, no game script); every script of Link (380), Pac-Man (366) and Dr. Mario (325)
    run the v1.7.1 way and the v1.7.2 way: the game script's hitboxes / body states and the effect script's effects the
    same (no effect twice), apart from the 5 Pac-Man motions whose rate another script sets (their timeline is now the
    game's); Pac-Man's and Link's cross-script moves above; the UV formula; EffCommonCrossBomb's parts above ground.
  - `script_files_test.cs` (`mono SfTest.exe Events.cfg BODY_DIR WORK`, on Link's and Pac-Man's folders): 25 checks, 0
    failures. An effect script added to a motion with only a game script, edited, played by the viewer's scripts,
    saved: one more script, the others byte-identical, the other files untouched; reopened, removed, saved: effect.bin
    byte-identical to the original; sound.bin made from nothing (header, one script, size); an article folder with only
    a game.bin given the three others; a little-endian folder's new file little-endian.
  - Rendered (the user's Link, the vanilla common bank): Link's air up special frames 4-8 (the flash a ring), the
    CrossBomb fire column on his up special (v1.7.1 under the stage, v1.7.2 above it), Pac-Man's SpecialLwFailure
    (hitboxes from its expression script). `hitbox_var_test.cs` 184 / 0; `new_var_test.cs` 200 / 1, the one failure
    the same as v1.7.1's (its effect.bin else-if count is Kirby's).

## Sound Effect Viewer (v1.7.32)

**Open it:** Tools > **Sound Effect Viewer..** (Ctrl+Shift+E) with a fighter's script open (or after opening a fighter
folder); with nothing open it asks for a fighter folder. **Fighter..** opens another one. One viewer; it follows the
fighter when opened again with another fighter's script.

**What it loads** (`Classes/Sound/`):

- the fighter's banks, every `fighter/NAME/sound/*.nus3bank`: `snd_se_<Name>` (se), its costume banks `_cNN`
  (se c01 ...), `_common` (se_common: Robin / Incineroar), `snd_vc_<Name>` (vc) and its `_cNN`, `_ouen` (cheer),
  `snd_se_vc_Kirby_copy_<Name>` (Kirby copy);
- `sound/config/soundlabeltable.bin`, found as the game lays it out (data/sound next to data/fighter) in a folder above
  the fighter's: a dump's `content/patch/data`, a mod's `INSTALL_TO_data` (whose own table, with its added rows / labels,
  is used);
- the common bank `sound/se/snd_se_joucyu.nus3bank` (BINF 2000, row 0), the same way;
- what isn't above the fighter's folder (a mod folder with only `fighter/NAME`) comes from the game data folder picked
  with **Game data..** (remembered as `SoundDataFolder` in `Sm4shCommand.ini`; the folder, its `data`, or its `sound`
  folder). The mod's own label table wins over the picked one.

**Sound ids:** a sound id is `row << 16 | label`. The label table gives each bank (by the BINF id inside it) a row; each
label of the row names a tone of the bank (-1 none). Greninja's snd_se_Gekkouga (BINF 2058) is row 0x768: his IceBoom,
label 97 -> tone 110, is `0x07680061`. Costume banks share the main bank's ids. A port's banks on their own ids
(46000+, `tools/sound_bank_ids.py`) have no row of their own: the game plays them through their alias (the old id's
row, `tools/sound_alias_cave.py`); the viewer reads the aliases from `Viewer/SoundBanks.txt` (written by
`make_tooltips.py` from `reference/port_sound_ids.json`); a costume bank with no row uses its main bank's.
Common sounds are row 0, `0x00000000` - `0x0000019E`, played by every fighter with the same commands
(`Sound_Effect(SFX=0x46)`, futtobi_l, the strong-launch sound; vanilla Dr. Mario's and Kirby's sound scripts play row-0 ids 222 times): no other command form.
Ids from `0x80000000` are voice sequences (`soundseq_<Name>.sqb`, Low_Voice_Clip / PLAY_FLY_VOICE), not tones.

**The lists** (tabs **Fighter sounds** and **Common sounds**; **Banks** lists the files, BINF names / ids and how
each found its row): one row per label that reaches a tone, then the tones no label reaches (id `-`: no id plays
them). Columns: **Sound ID** (hex, as a sound command takes it), **Tone (label)** (the tone's name in the bank),
**Alias (yours)** (editable), **Bank** (se, se c01, vc, cheer, common ...), **Length (s)**, **Loop** (the tone has loop
points: the game holds it until stopped), **Ch**, **Rate**, **Volume (dB)** (the TONE entry's, what the game plays
it at), **Tone #** (its index in TONE), **Note** (a label pointing past the bank's tones, an empty / container slot).
Column headers sort. The **Bank:** list on top narrows the fighter tab to one bank; the common tab's own **Bank:**
list shows another `sound/se` bank (items, menus ...) for reference: only `snd_se_joucyu` is the fighters' common bank,
other banks play only when the match has them loaded (not checked).

**Filter (name, alias, ID):** above both lists, as you type, case doesn't matter: a sound stays when its tone name,
alias or bank has the text, or its id does: hex with or without `0x`, any part (`0768`, `5B`, `0x7680061`,
`0x0768005B`), or the id in decimal (`124256353`). The tabs say how many are shown (`6 of 136`). Clearing it shows
everything. The picked sound stays picked while it is in the list; an alias edited while filtering keeps its row
until the filter changes.

**Aliases:** type in the Alias column; saved at once to `Aliases/sounds/<fighter>.txt` next to the exe (the fighter's
folder name, e.g. `gekkouga.txt`), the common tab's to `Aliases/sounds/common.txt`, one `0x07680061 = Creeper boom`
per line (editable by hand; `#` comments). Labels only: scripts keep the number. Tools > Open Aliases Folder shows
them; the variable aliases (`Aliases/*.txt`) don't read this folder.

**Tooltips:** hovering a sound id in a script (Sound_Effect's `SFX`, PLAY_SE_REMAIN's `Se`, PLAY_STEP_FLIPPABLE's
`SoundID` ...) shows `Sound 0x07680061: snd_se_Gekkouga_IceBoom`, its bank, row, label, tone, length, channels, rate,
volume, and your alias (looked for in the open fighter's file, then common.txt, then any fighter's: Kirby's copies
play other fighters' rows); an id of a bank the fighter doesn't have shows its row / bank id; a voice sequence says so.
The fighter's banks are read (headers only) the first time a sound id is hovered.

**Preview:** **Play** (or double-click a row, or Enter, or Space: see "Keyboard in the sound lists (v1.7.34)") decodes the tone and plays it; **Stop** (or Space). Every Smash 4 Wii U
tone seen is Namco IDSP: DSP-ADPCM (the GameCube / Wii codec: 8-byte frames of a predictor / scale byte and 14 4-bit
samples, 8 coefficient pairs per channel) with a big-endian header; mono or stereo (channels interleaved every 0x10
bytes), 47-48 kHz. The decoder (`Classes/Sound/Idsp.cs`) is the DSP's formula (vgmstream's); it plays the PCM as an
in-memory WAV through `System.Media.SoundPlayer` (.NET Framework, Windows). **Bank volume** (on) plays it at the
tone's volume (dB); **Gain** adds preview gain; **Loop** plays a looping tone's loop (its loop start - end) after its
intro for about 8 s, as the game holds it. A tone in another codec (none seen) is listed with its codec and isn't
played. The info line under the list gives the codec, channels, rate, samples, loop points, volume and its place in
PACK.

**Add to Script:** **Command** picks the sound command (Sound_Effect = PLAY_SE, Transient_Sound_Effect = PLAY_STATUS
for looping sounds, Stop_Sound_Effect, PLAY_SE_REMAIN, PLAY_SE_NO_3D, Sound_Effect3 = PLAY_LANDING_SE,
Sound_Effect4 = PLAY_DOWN_SE, Sound_Effect2 = PLAY_STEP; their Events.cfg names); **Add to Script** puts e.g.
`Sound_Effect(SFX=0x7680061)` on a new line below the caret of the script tab selected in the main window (any of its
four scripts; the sound script is where the game's own sounds are), with its value selected, one undo step, as View >
Commands' Insert. A common sound is the same command with its row-0 id. **Copy ID** / **Copy Line** copy `0x07680061`
/ the line. Help: Sound_Effect, Transient_Sound_Effect and Stop_Sound_Effect's View > Commands pages have a "Sound
ids" section and an example (`tools/acmd_ext_help.py` VANILLA_HELP / VANILLA_EXAMPLES).

**Limits:** the preview plays one sound at a time, without the game's 3D placement, pitch or the sound priority /
volume tables (`soundvolumetable.svt`, `soundprioritytable_fighter.spt`); container tones (snd_se_joucyu's
`futtobi_meteor_`, which the game fills from other tones) and empty slots aren't played; a bank's id with no row and
no known alias has no ids. The viewer alone writes nothing to the banks or the label table: v1.7.33's Sound Adder (below) does.

**For part 2 (adding tones; done in v1.7.33, "Sound Adder" below):** `Sound.Nus3Bank` keeps every section and TONE entry as read and `Build()` writes the bank
back (byte-identical when unchanged: the user's snd_se_Gekkouga, vanilla vc and snd_se_joucyu); `Tone.VolumeDb` is
settable (only its float changes); `Build(pack)` takes a PACK with new audio appended. `Sound.SoundLabelTable.Build()`
is byte-identical too; `SetLabels(row, tones)` grows a row (its old labels and ids stay), `UseRow` gives an empty row a
bank, `UsedIds()` lists every id in use (a new tone gets the row's next label, so it can't clash).

**Tested** (Mono; `sound_viewer_test.py` builds `sound_viewer_test.cs` next to the built exe and runs it: `python3 -I
tools/Sm4shCommand/sound_viewer_test.py RUN_DIR FIGHTER_ROOT GAME_DATA PORT_ROOT OUT [--mp3 MP3] [--gui]`, the GUI part
under xvfb-run): 196 C# checks and 23 Python checks, 0 failures. The user's snd_se_Gekkouga (111 tones, the skeleton
and IceBoom ones; 14 empty stubs), vanilla snd_vc_Gekkouga and snd_se_joucyu (404 tones, 9 stereo, a container)
parsed and rebuilt byte for byte; a volume change touches only its float; the package's label table (row 0x768: 98
labels, label 97 -> tone 110) rebuilt byte for byte, part 2's row growth / empty row read back; the fighter's list
(0x07680061 IceBoom, 0x0768005B SkSpawn1 ...), the common one (0x46 futtobi_l, 0x61 furafura looping, 0x0F
Hit_Muteki); Master's banks on their own ids (46192, 46201) through SoundBanks.txt's 2028 row; seven tones (mono,
stereo, looping, a voice, the 47962 Hz zoom) decoded sample for sample the same as the test's own Python decoder; the
IceBoom decode against the user's creeper_explosion.mp3 it was made from: correlation 0.9974 at 0.149 s (the padding
`tools/gekkouga_sound.py` put in front); previews (a loop's repeats, gain), the WAV header; the aliases' files, reading
back, finding another fighter's, clearing; the variable aliases skipping `Aliases/sounds`; the tooltips (own id,
common id, a sequence, not on other parameters); the filter (name, alias, hex with / without 0x, partial, decimal,
empty); every command line Add to Script gives (8 commands x own / common id) compiles, decompiles to the same text and
recompiles to the same bytes, and the three commands' examples; the form under Xvfb: both lists filled, the IceBoom
row's columns, the filter, an alias typed in the list (kept while filtered), Add to Script (the line it hands over: the
script editor, FastColoredTextBox, can't be created under Mono), a common looping sound as Transient_Sound_Effect, the
looped preview WAV. `new_var_test.cs` 290 / 1 (the known effect.bin else-if count on Dr. Mario's body, as v1.7.31's),
`hitbox_var_test.cs` 248 / 0. **Not run on Windows:** the sound itself (SoundPlayer playing the WAV; Mono has no audio
device here), the real Add to Script into the editor (the same `InsertCommandLine` View > Commands uses), and the
tooltip in the live editor.

## Sound Adder (v1.7.33)

New sounds for a fighter's bank, with sound ids no other sound has, and the volume ("sound level") of the tones it
already has; inside the Sound Effect Viewer (Tools > Sound Effect Viewer.., Ctrl+Shift+E). Code: `Classes/Sound/`
`SoundAdder.cs` (the plan, the build, the checks, the save), `AudioImport.cs` (reading, resampling, trimming),
`DspAdpcm.cs` (the encoder and the IDSP writer); `Gui/SoundAdderDialog.cs`, `Gui/SoundViewer.cs`.

**Adding:** **Add sounds..** (the viewer's top bar) opens the adder on the fighter shown:

- **Bank:** the fighter's bank the sounds go into (se by default; any of its banks with a row: vc, cheer, se_common,
  the Kirby-copy bank, a costume bank alone). **Also the costume banks on this row** (on): see "Costume banks" below.
- **Add files..** picks one or more files. **WAV is read natively** (PCM 8 / 16 / 24 / 32-bit, float 32 / 64-bit,
  WAVE_FORMAT_EXTENSIBLE, any rate; more than 2 channels are mixed to stereo). **Other formats** (MP3, OGG, FLAC, M4A,
  WMA, Opus, AIFF): on Windows through **Media Foundation** (the system's own decoders: MP3 / AAC / WMA on Windows 7+,
  FLAC on Windows 10+, OGG only with Microsoft's Web Media Extensions); if that fails, or off Windows, through
  **ffmpeg** when it is on PATH (or `ffmpeg.exe` next to Sm4shCommand.exe), which decodes to a temporary 16-bit WAV.
  With neither, the file is refused with "Convert it to a WAV first (Audacity: File > Export > WAV, 16-bit PCM), or put
  ffmpeg on PATH". The dialog's grey line says what this machine can read.
- Each sound is then **resampled to 48000 Hz** (the rate of the game's own tones; a Kaiser-windowed sinc, 32 zero
  crossings a side: against ffmpeg's resampler r = 1.00000), **mono or stereo as the file is**, and **encoded to
  DSP-ADPCM in a Namco IDSP file exactly as the vanilla tones are**: the 0x40 header, a 0x60 DSP header per channel
  (samples, nibbles = nibble(n - 1) + 1, the loop flag, start / end nibbles, the 8 coefficient pairs, the first frame's
  ps; for a looping sound the loop frame's ps and history), each channel's frames padded to an even count and
  interleaved every 0x10 bytes for stereo (read from vanilla snd_se_Gekkouga, snd_se_joucyu's stereo tones and
  snd_vc_Gekkouga_ouen). The encoder is `tools/dspadpcm/grok.c` ported to C# (`DspAdpcm.cs`): its coefficients and
  frames are byte for byte those of `tools/dspadpcm` (dspenc), the encoder the tones in the game today were made with.
- Per sound (the list; the row picked also has the controls under it):
  - **Tone name**: the bank's naming pattern filled in (its BINF name + `_` + the file's name: `snd_se_Gekkouga_IceCrack`);
    letters, digits and `_`, up to 254 characters, not a name the bank already has;
  - **Alias**: written to `Aliases/sounds/<fighter>.txt` when saved;
  - **Volume (dB)**: the TONE entry's volume float, what the game plays it at (vanilla tones -20 .. +6), from the slider or
    the number box (-40 .. +20, 0.1 dB steps);
  - **Trim** (on): leading / trailing silence cut, below **Silence below (dBFS)** (-45 by default, the peak in any
    channel: `tools/gekkouga_sound.py`'s rule);
  - **Normalize** (on): the clip's peak at -0.5 dBFS before the volume, as `tools/fighter_own_bank.py` does (off: as
    the file is);
  - **Loop** (off): the whole clip loops in game (loop 0 .. n - 1 in the IDSP and the TONE tail); play it with
    Transient_Sound_Effect, stop it with Stop_Sound_Effect.
- **Preview** (or double-click) plays the sound **as the game will have it**: the IDSP decoded back to PCM, at the
  chosen volume (a looping one for ~8 s), through the viewer's playback.
- The plan line under the list gives the row, the labels, the ids and the tone indexes the sounds will get, and any
  problem. **Close** keeps them: they are listed in the Fighter sounds tab **as new / unsaved rows** (bold, blue, after
  their bank's last id), which play, take an alias, filter (name, alias, id) and go into a script with Add to Script
  / Copy ID / Copy Line like any other (`Sound_Effect(SFX=0x7680062)`).

**The ids can't clash:** a new tone gets the **next label of the row its bank plays from**: the row of the bank's BINF
id (snd_se_Gekkouga, 2058: row 0x768); a port's bank on its own id (46000+) through its alias' row
(`Viewer/SoundBanks.txt`, as the game's alias cave does); a costume bank with no row through its main bank's. Label =
the row's label count + k, **sound id = row << 16 | label** (Greninja: 98 labels, so 0x07680062, 0x07680063 ...), each
checked against **every id in use in the whole soundlabeltable.bin** (`UsedIds()`: every fighter's rows, the common
row 0, the ports' alias rows): a label past a row's count is in use nowhere, and no other row's id has that row number.
The old labels and ids stay where they are (the row's list is written again at the end of the label pool with the new
labels after the old ones, as `tools/fighter_own_bank.py`'s `set_row`). When the row is shared (a port's alias row is
also its base fighter's; two ports on one alias), the dialog names the other banks: the new labels are new ids for them
too, which nothing plays.

**Caps:** a sound id's label is its low 16 bits: the game splits the id with `clrlwi r5, r4, 16` / `srwi r4, r4, 16`
(cross_f.rpx `0x0311EEC4`) and `0x0311EDC4` checks only label < the row's label count (no other limit; the label pool
is addressed by the row's 32-bit offset), so **a row holds at most 65536 labels** (ids `0xRRRR0000`-`0xRRRRFFFF`). A
plan past that is refused ("Row 0x768 is full: 65534 labels, room for 2 more ..."). Rows of 0x8000 and above would read
as voice sequences (0x8000xxxx): every row in use is below 3252. No tone-count limit was found in the bank loader (the
largest vanilla bank read, snd_se_joucyu, has 404 tones); not tried past a few hundred.

**Tones:** each new tone gets a new TONE entry, a copy of a one-shot of the same bank (its `_Special_L01` when it has
one, as `tools/fighter_own_bank.py`; else its first mono one-shot whose TONE tail is the standard one; a stereo sound
copies a stereo one-shot when the bank has one) with its name, PACK offset / size, volume and the tail's rate /
channels / samples / loop start / loop end / loop flag; its tone index is past every tone of the banks it goes into.
The audio is appended to PACK at a multiple of 0x10 (vanilla banks pack tones back to back at 0x10 boundaries) and
JUNK is sized (zeros) so PACK's body starts at a multiple of 0x10, as in every vanilla bank read (snd_se_Gekkouga,
snd_vc_Gekkouga, _ouen, snd_se_joucyu, snd_se_item, snd_se_Kirby, snd_se_SZerosuit); a bank with MARK after TONE
(vanilla snd_se_SZerosuit, Master's port) keeps it unchanged (it doesn't hold a tone count; TONE's count is the only
one in a bank: PROP, BINF, GRP and DTON are the same in every bank read).

**Costume banks:** a player in costume NN loads `snd_se_NAME_cNN` **instead of** the main bank (docs/native-notes.md
"Fighter sound banks") and plays the same ids from it (its own id aliased to the main's, or the main's id): the game
finds the row from the id, the label's tone index from the row, and takes that index **in the bank that player
loaded**. So a new label's tone index has to be the new sound in every bank on the row: **with "Also the costume banks
on this row" (on by default) the new tones go into the main bank and, at the same tone indexes, into each costume bank
of the same kind on the same row** (a bank with fewer tones is padded with vanilla's empty 12-byte slots first, so the
index is new in all of them). Off: the main bank only (the new ids are then silent in those costumes, or play whatever
tone a costume bank has at that index).

**Volume of existing tones:** the **Volume (dB)** column of the Fighter sounds tab is editable (yellow): type a value
(-40 .. +20) and the tone plays at it in the preview; the row is marked "volume +4.0 -> +1.5 dB (unsaved)". Saving
changes **only that 4-byte float** of the tone's TONE entry (checked byte for byte); a bank with only volume changes
keeps its layout as it was and the label table isn't written.

**Saving:** **Save** writes into the fighter's folder: the changed banks in `fighter/NAME/sound/`, and
`soundlabeltable.bin` where it was found when it is the mod's own (above the fighter's folder), else (it came from the
picked game data folder) as the mod's own, `DATA/sound/config/soundlabeltable.bin` next to `DATA/fighter` (the picked
one is never written). **Save to..** writes under a folder of your choice laid out as the game's data, ready to install:
`<folder>/fighter/NAME/sound/snd_se_NAME.nus3bank` (and the costume banks changed) and
`<folder>/sound/config/soundlabeltable.bin`; the viewer then shows that folder. **Every file replaced is backed up first
as `FILE.yyyyMMdd-HHmmss.bak`** next to it (the viewer doesn't list them: they don't end in .nus3bank). **Discard**
drops the unsaved changes; closing the viewer, Reload, Fighter.. or opening another fighter asks first.
Before writing, everything is built in memory and checked, and nothing is written if a check fails:
- the layout rules (`BankCheck.Validate`): `NUS3` + the size of the rest; `BANKTOC `, its size, the section count, each
  section's (name, size) as in its header; the sections back to back to the end, each at a multiple of 4, in vanilla's
  order (PROP BINF GRP DTON TONE [MARK] JUNK PACK); BINF; TONE's count, its (offset, size) table with the entries back
  to back, each a multiple of 4 bytes; every new tone's audio inside PACK at a multiple of 0x10, an IDSP whose size is
  its header's (0x40 + 0x60 x channels + channels x the data size, an even frame count), its TONE tail = its IDSP's
  rate / channels / samples / loop; JUNK zeros; PACK's body and size at multiples of 0x10;
- against the bank on disk (`BankCheck.CompareWithOriginal`): every section but TONE / JUNK / PACK byte for byte, the old
  TONE entries byte for byte (but the volume floats changed, and only those 4 bytes), the old PACK byte for byte at
  PACK's start, the tone count = the old one + the new;
- the table (`BankCheck.CompareTables`): the header and every other row byte for byte, the old label words in place,
  the row = its old labels + the new tones, no new id in use;
- the new tones read back from the bytes: name, channels, samples, loop, volume, and their audio = the encoded IDSP.
The written files are then read back (the bank's id, the table) and compared with what was built.

**Install:** copy what Save to.. wrote over the game's data (or your mod's `INSTALL_TO_data`): `fighter/NAME/sound/`
and `sound/config/soundlabeltable.bin`. The label table is one file for the whole game: if a mod of yours already ships
one, add the sounds with that one (open the mod's folder: its own table is used), or the other mod's rows are lost.
Two mods made separately, each with its own table: merge them (v1.7.34's "Merging sound mods" below).

**Limits:** voice banks: a vc bank's `voiceanim_<Name>.vat` (mouth animations per voice) isn't extended (its count
isn't the row's label count: snd_vc_Gekkouga 38 labels, the .vat 41; a new voice gets no mouth animation); sounds are
48000 Hz, mono or stereo (more channels mixed down); one loop, the whole clip; the TONE entry's other fields (its group,
priority, 3D settings) are the template's; the Kirby-copy bank and a port's banks are handled as any bank with a row (their own, or
their alias'). Nothing here changes scripts: put the new ids in with Add to Script.

**Tested** (Mono; `python3 -I tools/Sm4shCommand/sound_viewer_test.py RUN_DIR FIGHTER_ROOT GAME_DATA PORT_ROOT OUT --mp3
creeper_explosion.mp3 --adder --gui`): 352 C# checks and 87 Python checks, 0 failures (part 1's 196 + 23 among them).
ffmpeg makes the inputs from the user's creeper_explosion.mp3 (44.1 kHz WAVs mono / stereo / 24-bit / float, a 22.05
kHz one, one padded with 0.5 s / 0.3 s of silence, an mp3, a flac, an ogg). Encoding: 44.1 kHz mono and stereo WAVs ->
48 kHz (frames x 48000 / 44100) -> IDSP (header, DSP header, sizes) -> decoded back: r 0.9998 against the PCM encoded;
the C# resampling against ffmpeg's r 1.00000 (44.1 and 22.05 kHz); the coefficients, ps and every ADPCM frame byte for
byte dspenc's; a looping one's header and loop ps; 24-bit / float WAVs within 1 LSB of the 16-bit one; the trim (0.800
s cut); mp3 / flac / ogg through ffmpeg (the flac sample for sample the wav), the message without ffmpeg. Adding 3 tones
(mono, stereo, a looping mp3) to the user's snd_se_Gekkouga (111 tones) and soundlabeltable row 0x768 (98 labels): ids
0x07680062 - 64 (in use nowhere in the table, nor on any port's alias row), labels 98 - 100, tones 111 - 113; written to
a folder: PROP / BINF / GRP / DTON, the 111 old TONE entries and the old PACK byte for byte, PACK at a multiple of 0x10
(the user's bank had it at +0x1C), BankCheck clean; the bank reloads and the tones decode; the table's other 3251 rows
and old label words byte for byte, the row = its 98 labels + 111, 112, 113; the viewer lists 0x07680062 - 64 with their
names and aliases; read with the repo's tools (fighter_own_bank.py's Table / binf, minecraft_sound.py's TONE reader,
fighter_sound.py's tone count) and the test's own decoder: tails, volumes, offsets, and each new tone against its source
clip (trimmed and resampled by ffmpeg) r 0.998 - 0.9998 at lag 0. In place: backups that are the originals, the mod's
table where it was; a table from the picked game data written as the mod's own (the picked one untouched); a new id's
alias replacing a stale line. A volume change: only its float differs (1 - 4 bytes), the table not written, set back /
discarded; a volume change and a new tone together. A full row (65534 labels: 3 refused, Build / Save refuse and
write nothing, 2 fit as 0x0768FFFE / FFFF); names in use / bad names refused. Costume banks: Master's port (se 46192
and se c01 46201, both on 2028's row through SoundBanks.txt): the tone in both at the same index, the same audio, the id
reaching it in both, both banks' ids kept, BankCheck clean (MARK kept); costume banks off: the main bank only. The layout
rules hold for vanilla snd_se_joucyu, snd_vc_Gekkouga and _ouen. The new ids' Sound_Effect / Transient_Sound_Effect /
Stop_Sound_Effect lines compile and round-trip. The form under Xvfb: the dialog filled (3 files, names prefilled,
the planned ids, a name / alias typed, loop ticked, the volume from the box and the slider, the preview WAV, the plan
line), the 3 pending rows in the list (marked, after IceBoom, found by name and by id, an alias typed kept until saved,
a looped preview, Add to Script with a new id), IceBoom's volume typed (marked unsaved), Save to a folder (the viewer
then shows it: the new sounds with their volumes and aliases, IceBoom at +1.5 dB). Pictures: `adder_dialog.png`,
`adder_pending.png`, `adder_saved.png`. `new_var_test.cs` 290 / 1 (the known effect.bin else-if count),
`hitbox_var_test.cs` 248 / 0. **Not run on Windows:** the Media Foundation decoding (MP3 / M4A ... without ffmpeg), the
file and folder pickers, hearing the preview (Windows' SoundPlayer), the backups / writes on a Windows file system; **not
tried in game:** the added tones (built by the rules the game's own banks and the in-game skeleton / IceBoom tones
follow, `tools/gekkouga_sound.py`), a stereo or looping added tone, a costume bank given tones, a row past ~400 labels.

## Keyboard in the sound lists (v1.7.34)

Both lists of the Sound Effect Viewer (Fighter sounds, Common sounds):

- **Space** plays the selected sound, or stops it when a sound is playing (the Stop button does the same). It never
  starts an edit or ticks anything: on the Alias or Volume cell too, Space plays / stops. While a cell **is** being
  edited (F2, or typing into it), Space types a space and Enter keeps the text (on the same row).
- **Up / Down** (Page Up / Down, Home / End) move the selection as before.
- **Enter** plays the selected row (it no longer moves down a row); a **double-click** plays it.
- **Play on select while playing** (the checkbox next to Stop; **off** by default, remembered in `Sm4shCommand.ini` as
  `SoundPlayOnSelect`): **on**, moving the selection while a sound plays stops it at once and plays the new row, so you
  can audition sounds as you scroll (Space, Down, Down, Down ... each row plays; Space stops); when nothing is playing,
  moving plays nothing. **Off**, moving the selection just moves it: the sound plays on until Space or Stop stops it, and
  Space then plays the row you moved to.

"Playing" is the preview's length since it started (a looping tone's ~8 s preview included): a sound that has ended
isn't playing, so moving after it ends plays nothing. Code: `Gui/SoundViewer.cs` (`SoundGrid`: Space / Enter taken
before the grid's own handling, `TogglePlay`, `SelectionMoved`; the player behind `ISoundOut`).

**Tested** (Mono, Xvfb: real key presses sent to the X server with XTest, the player stubbed to log play / stop):
the option off on a first run; Space plays row 1; Down moves and the sound plays on (option off); Space stops; Space
plays row 2; the option on (remembered in the ini): Down stops it and plays row 3, Up plays row 2; Space stops; Down
while stopped plays nothing; Enter plays and stays on the row; Space on the Alias cell stops and starts no edit; F2,
"a", Space, "b", Enter: the alias saved as "a b", nothing played; a double-click plays; the common list: Space stops the
fighter's sound, Space plays, Down auditions the next row, the option off (remembered): Down leaves it playing, Space
stops. **Not run on Windows:** the keys go through `ProcessCmdKey` there (under Mono through `ProcessKeyEventArgs` /
`OnKeyDown`: both handled), and hearing SoundPlayer.

## Merging sound mods (v1.7.34)

**The problem.** The game has **one** `sound/config/soundlabeltable.bin` (each bank's row of labels: a sound id is
`row << 16 | label`). A mod that adds sounds (the Sound Adder, `tools/fighter_own_bank.py` ...) ships the banks it changed
**and its own copy of that file**, with its fighter's row grown. Two such mods overwrite each other's table: the one
installed last wins, and the other's new ids point nowhere (silent). The banks themselves don't clash: they are per
fighter (`fighter/kamui/sound/snd_se_Kamui.nus3bank`, `fighter/dedede/sound/snd_se_Dedede.nus3bank`).

**The tool:** Sound Effect Viewer > **Merge sound mods..** (or `SM4SHCommand.exe --merge-sounds`, below). Code:
`Classes/Sound/SoundMerge.cs` (`SoundMerger`, `SoundMod`, `AcmdSoundIds`, `MiniZip`), `Gui/SoundMergeDialog.cs`.

- **Base:** the soundlabeltable.bin the mods were made from: the game's own, found in your **Game data..** folder
  (`sound/config/soundlabeltable.bin`; Browse.. for another). When that data folder also has the fighters' banks
  (`fighter/NAME/sound/...`) and scripts, the merge uses them to tell which mod changed an existing tone or script.
- **Mods:** **Add folder..** / **Add .zip..** (stored or deflated zips; Zip64 / encrypted ones: unzip them first), two
  or more, in order (**Up / Down**): each laid out as the game's data somewhere inside (`INSTALL_TO_data`,
  `content/patch/data`, `data`, or the folder itself), with its `sound/config/soundlabeltable.bin` (or none: a mod with
  banks only) and its banks (every `.nus3bank` under it), scripts and `Aliases/sounds/*.txt`.
- **Output folder:** a new or empty folder (never a mod's or the base's: nothing is changed in place, nothing backed up).
- **When two mods change the same thing:** keep the first mod's (default) or take the later mod's; either way it is
  reported. **Rewrite the mods' scripts to their new ids** (on). **Take rows a mod changed without shipping their banks**
  (off: see "different bases"). **Copy the mods' other files too** (off: the output then holds what the merge changed;
  on: a complete install folder of every mod, a file two mods ship differently being a conflict).
- **Check** shows the report without writing; **Merge** writes the folder and its `MERGE_REPORT.txt`; **Open folder**.

**How it merges.** Row by row, each mod's table against the base's:

1. **A row only one mod changed** takes that mod's row (its labels, as the mod has them). **Rows nobody changed** stay
   the base's, byte for byte (row records and label words: the merged rows' new label lists are appended to the label
   pool, as the Sound Adder does). Different fighters: done.
2. **The same row changed by several mods** (two users added sounds to the same fighter): the fallback.
   - **Banks:** the later mod's **new tones** (the ones past the base's tone count: the base's copy of the bank when the
     base folder has it, else where the two copies stop being the same) are **appended to the earlier mod's bank**, and,
     at the same tone indexes, to the **costume banks on that row** (`_cNN`, as the Sound Adder pads them), so a label's
     tone index names the same sound in every bank on the row. The earlier mod's tones stay byte for byte; the bank is
     rebuilt by the Sound Adder's rules and checked (`BankCheck`, read back).
   - **Labels:** the later mod's new labels go **after** the earlier mod's, pointing at its moved tones. So its new
     sounds' **ids change**: the **remap list** (old id -> new id) is in the report.
   - **Scripts:** with "Rewrite the mods' scripts" on, the later mod's ACMD files (`fighter/*/script/animcmd/**/*.bin`:
     body, weapons ...) are read with Sm4shCommand's reader and **only the id parameters of sound commands** (Events.cfg's
     Sound group: `Sound_Effect`, `Transient_Sound_Effect`, `Stop_Sound_Effect`, `PLAY_SE_REMAIN`, `PLAY_STEP_FLIPPABLE`'s
     two, ...) whose value is a remapped id are patched in place; every other byte stays (another command holding the
     same number, e.g. `Remove_Hitbox(ID=0x7680062)`, is left alone). Checked: the file read again (the same commands
     and parameters but the patched ones) and each changed script decompiled and compiled back to its bytes. MSC
     (`.mscsb`) isn't rewritten: an MSC file holding a remapped id is named in the warnings.
   - **An ACMD file several mods ship** (both edited the fighter's `sound.bin`) is **merged script by script**: a script
     only one mod changed (against the base's copy of the file, when the base folder has it) is that mod's; scripts only
     one mod has are taken; two mods' different versions of one script are a conflict.
   - **Existing tones:** a volume edit (or a replaced tone) is taken from whichever mod made it; **both mods changed the
     same tone differently: a conflict**, reported ("tone 0: modA has -3.0 dB, modC has -1.0 dB (the base: -6.5 dB):
     took modA's"), the first's kept (or the later's). Without the base's copy of the bank the merge can't tell who
     changed a tone that differs between the two: reported as a conflict too.
   - **Existing labels re-pointed** (a mod pointing a vanilla id at another tone; a row grown **and** re-pointed): taken
     from the mod that did it; two mods re-pointing one label differently: a conflict.
3. **Never another fighter's sounds:** banks are only merged with the same file of another mod
   (`fighter/NAME/sound/FILE`); rows stay per bank id. A port's banks on their own ids (46000+) play from their alias'
   row (`Viewer/SoundBanks.txt`), which is also the base fighter's: when two mods' different fighters extend one such
   row, their labels are appended one after the other (ids remapped for the later) and each fighter keeps its own banks.
   Two mods giving the **same empty row** to different new banks: the later one is moved to another empty row (all its
   ids remapped).
4. **Different bases:** a mod whose table differs from the base in rows none of its banks play from was made from another
   soundlabeltable.bin (another game version, or another mod's table): warned, and those rows stay the base's (tick
   "Take rows ..." to take them). A different header or row count is warned too.
5. **Aliases:** each mod's `Aliases/sounds/<fighter>.txt` merged into the output's `Aliases/sounds/`, the remapped ids
   moved to their new ids (two names for one id: the first's / the later's, listed). Copy them next to
   Sm4shCommand.exe to see the names in the viewer.
6. Before writing, **every id a mod set is followed through the merged table into the merged banks** and must reach that
   mod's own tone (name and audio); then every file written is read back byte for byte. Any error: nothing is written.

**Output:** `OUT/sound/config/soundlabeltable.bin`, the merged or copied banks (`OUT/fighter/NAME/sound/...`), the
rewritten / merged scripts, `OUT/Aliases/sounds/*.txt`, and **`OUT/MERGE_REPORT.txt`**: the mods and their banks / rows;
**Rows** (each row and the mods it came from, labels added, re-pointed, tones moved); **Banks** (merged or copied
unchanged, tones appended, volume edits taken); **Sound id remaps** (per mod: old -> new, fighter, tone); **Scripts
rewritten** (each id changed, script hash and offset); **Aliases**; **Conflicts**; **Warnings**; **Checks**. **Install:**
the mods as they are, then the output folder over them.

**The user's example, worked through.** User 1's mod adds 3 sounds to Corrin (`fighter/kamui/sound/snd_se_Kamui.nus3bank`
and a soundlabeltable.bin with Corrin's se row grown by 3 labels); User 2's adds 6 sounds to King Dedede
(`fighter/dedede/sound/snd_se_Dedede.nus3bank`, a soundlabeltable.bin with Dedede's row grown by 6). Installed one after
the other, the second table replaces the first and User 1's 3 new Corrin ids are silent. Merge them (base: the game's
table; mods: User 1's, then User 2's; output: a new folder): Corrin's row comes from User 1, Dedede's from User 2, all
3250 other rows are the base's byte for byte, both banks are copied unchanged, no id changes and no script is touched;
the report says "row 0x... (bank id ..., snd_se_Kamui): taken from User1 ...", "... snd_se_Dedede: taken from User2 ...".
Install both mods, then the merged folder: Corrin's 3 and Dedede's 6 new sounds all play. Had both users added sounds
to **Corrin** (User 1: 3, User 2: 2), the merged Corrin bank holds User 1's 3 and then User 2's 2 new tones, User 2's ids
move after User 1's (e.g. `0x....0062 -> 0x....0065`, listed under "Sound id remaps"), and User 2's scripts are rewritten
to them; both users' sounds play from the one bank. (The tests do exactly these with Greninja and Master: below.)

**Command line** (no window; prints the report; exit 0 merged, 1 errors and nothing written, 2 bad arguments):

    SM4SHCommand.exe --merge-sounds OUT_DIR MOD1 MOD2 [MOD3 ...] [--base TABLE_OR_DATA_FOLDER] [--later-wins]
                     [--no-scripts] [--take-unbanked-rows] [--copy-all] [--dry-run]

`--base` defaults to the viewer's Game data folder (`SoundDataFolder` in Sm4shCommand.ini); with `--dry-run` every name
is a mod and nothing is written.

**Limits:** MSC isn't rewritten (named in the warnings); a voice bank's `.vat` isn't extended (as the Sound Adder);
non-ACMD files two mods ship differently (with "Copy the mods' other files") are a whole-file conflict; zips: stored /
deflated only.

**Tested** (Mono; `sound_viewer_test.py ... --adder --gui`: 509 C# checks and 101 Python checks, 0 failures, v1.7.32 /
33's among them). Mods built with the Sound Adder from the test data: **A** adds 3 tones to Greninja's row (and edits
two tones' volume, ships a sound.bin and aliases), **B** adds 6 to Master's (a port: banks on their own ids 46192 /
46201, row 2028's through SoundBanks.txt, with its costume bank; given as a .zip), **C** adds 2 to Greninja's too (and
re-points vanilla label 3 at IceBoom, edits tone 0's volume as A did and another tone's, ships body sound / game and a
weapon's sound.bin, an MSC holding one of its ids, aliases), **E** 2 more to Master, **D** 1 to Master made from Master's
own table (another base). **A+B:** both rows taken, the other 3250 rows byte for byte the base's and its label words in
place, both banks copied unchanged (Greninja's, Master's se and se c01), no remap; each of A's 3 and B's 6 ids (in se
and se c01) reaches the same tone, decoded sample for sample, as in its mod. **A+C:** one Greninja bank with 5 new tones
(111 + A1 A2 A3 C1 C2), A's 114 entries and PACK kept, BankCheck clean; C's ids remapped 0x07680062 -> 65, 63 -> 66; A's,
C's (remapped) and C's re-pointed label reach their tones (decoded); tone 0's volume a conflict (A's -3 dB kept; "later
wins": C's -1 dB), C's and A's other edits taken; C's sound.bin / game.bin / weapon sound.bin rewritten (exactly the 5
sound id words of its body sound.bin; Remove_Hitbox's equal number, a common and a vanilla id untouched; every changed
script round-trips), the sound.bin both ship merged script by script against the base's copy (A's new and changed
scripts, C's changed and rewritten ones), and without the base's copies the differing scripts and volumes reported as
conflicts; the MSC warned; aliases merged (C's on its new ids, A's name kept on a clash); MERGE_REPORT.txt's sections.
**C+A:** A's ids move instead. Scripts off: warned. **B+E:** both Master banks merged, E's ids after B's, E's tones at
the same index in se and se c01, the bank ids kept. **A+D:** D's different base warned, only the rows its banks play
from taken (all of them with "Take rows ..."). **F+G:** two new fighters' banks (own ids 47000 / 47001) given the same empty row: G's moved to another empty row, its 4 ids remapped, warned, its label reaching its tone. Refused, nothing written: an output folder that isn't empty, one inside a
mod, a single mod, a zip entry outside its folder. The dialog under Xvfb (base from the Game data folder, a folder and a
.zip added, the output suggested, Check then Merge: the same table as the engine's; picture `merge_dialog.png`); the
command line (`mono SM4SHCommand.exe --merge-sounds`: the same files as the engine's, `--dry-run` writes nothing, usage /
refusal exit codes); Python reads the merged tables with `fighter_own_bank.Table` and decodes the remapped ids' tones
with its own decoder against the mods' own. `new_var_test.cs` 290 / 1 (the known effect.bin else-if count),
`hitbox_var_test.cs` 248 / 0. **Not run on Windows:** the dialog's folder / file pickers, Open folder, the console output
of `--merge-sounds` (it attaches to the calling console); **not tried in game:** the merged banks and tables (built by the
same rules and checks as the Sound Adder's, every id followed to its tone).

## Trails, hitbox details and conditions (v1.7.37)

**Trails (Sword_Glow / Sword_Glow2), as the game builds them.** Fast swings used to come out as small sharp arcs: the
viewer drew the trail from poses interpolated between frames (four steps), with its own length, fade and texture
coordinates. v1.7.37 runs the executable's own trail code over the blade's two points each frame
(`Classes/Viewer/TrailSim.cs`; read from cross_f.rpx v288, addresses in the file):

- Set-up 0x032F515C: Blur under 2 makes no trail; the ring holds Blur x 16 + 1 points.
- Each frame (0x032F6624): the blade's two points are a key, unless they are the same as the last key's (a frame of
  hitlag adds nothing and ages nothing). Between the last key and the new one, 0, 1, 3, 7 or 15 points are inserted
  (0x032F5F00: by the angle the blade turned, under pi/64, pi/32, pi/16, pi/8, and by the step), each one the midpoint of
  its two neighbours on the circle through them (0x032F5FA8: the sagitta from the half angle, the direction slerped
  between the two blades), filled by halving. That is what makes a fast swing a smooth wide arc.
- Ageing: keys older than Blur - 1 frames are cut (the newest kept whole).
- Terminate_Sword_Glow (0x032F5DF8 through 0x0334CC7C): fade 0 kills it at once; Fade N fades it over N frames (alpha
  and the texture slide by 1/N a frame) while the blade still adds keys, gone when the time runs out.
- Drawing (0x032F804C / 0x032F84D0): alpha (1 - t) x fade with t the point's time over the trail's whole time; U
  slide + time / (Blur - 1) (1 - that, clamped); V 1 at the first point (Bone1's), 0 at the second.

What was wrong before, all from that code: the pose interpolation instead of keys and arc points; V flipped; U and
alpha by point index instead of by time; the length (Blur frames, capped at 16, instead of Blur - 1); a linear fade
that also stopped the blade adding keys; hitlag ageing the trail. **Not modelled:** the game pauses a trail during the
attacker's hitstop (a flag set at 0x032F9350; the viewer adds no key while the blade doesn't move, the same in most
cases); an effect rate other than 1; whether the script or the effects run first within a frame (the viewer: the
script first).

**Effect stripes (eft type 5 / 6).** Read in the exe's particle code: the divisions are points inserted between
history points (Divide + 1 segments, Catmull-Rom, 0x04A68D2C); Divide 0 (0x04A68730) resamples the history into
min(slices, points) slices (at least 3) at round(i / (n - 2) x (points - 2)); the side vector (0x04A5E290) is the
emitter's Z axis for type 2, else normalize(Z x direction); emitter flag 0x8C4 bit 0 keeps the history in the
emitter's space. The block's slice / interpolation fields (+0x28 / +0x2C / +0x30) are read. **Inferred:** the width
(W / 2 each side) and the shader; the local history's draw transform.

**Hitbox details.** The Hitboxes tab has an info panel under the list: the picked hitbox's every property (ID, bone,
position (both ends of a capsule, and its length) and size, damage, angle with its tooltip, KBG / WBKB / BKB, KBMin /
KBMax, hitlag, SDI, shield damage, effect, the Extra hitbox's extras, the hold, variables), the command that made it
with every parameter and its tooltip (part, clang, facing, sound, ground / air ...) and every change since (Change_Hitbox_Size / _Damage, Hitbox_Move,
Hitbox_KB_Limit, Hitbox_Hold, by frame). The list gains **Shield** and **Outcome** (which conditions it came out under).
New in the simulation:

- Vanilla hitbox forms by parameter name (ATTACK_FP_CAPSULE's X2 / Y2, Intensity's range noted, ATKW variables).
- Grab boxes (purple, no angle), removed by Remove_All_Grab_Collisions / Remove_Grab_Collision; Remove_All_Hitboxes leaves them.
- Hitbox_Hold: shown on the hitbox; the calculator prints a Hold line and keeps the victim in place (Mode 2 always,
  Mode 1 a grounded victim the hit doesn't lift).
- Effect_Loop: Mode 1 / 2 run the thread's block again from the frame after it ends; Mode 2 holds the trail its block
  starts (Terminate_Sword_Glow skipped, no other trail while it's held); Mode 0 ends it and fades the held trail.
- Status_Set / Hitstun_Set / Hitstop_Set: on the frame they run; Hitstun_Set / Hitstop_Set on the hit fighter (Target
  2 / 12) and Hitstop_Set on this object (0) go into the calculator as LASTHIT_HITSTUN / LASTHIT_HITSTOP(_SHAKE) /
  SELF_HITSTOP; Status_Set is listed with the results, "(listed: not simulated)".
- Body_State_Set / Armor_Set on this object: intangible / invincible for Frames frames, super armor until Type 0.
- Capsules and very long hitboxes (Giga Mac's 1100-unit line): the capsule is clipped to the view (Liang-Barsky), its
  end circles drawn only when on screen; the zoom goes down to 0.01 and **Fit hitboxes** fits the view to every
  hitbox of the move.
- Knockback previews apply KBMin / KBMax (v1.7.36) and the hold.
- **MSC hitboxes:** hitboxes made in MSC (a status script's AttackModule calls) aren't in the ACMD scripts, so the
  viewer can't show them; the info panel says so.

**Conditions.** A **Conditions** tab lists every True / False / Is_Bool / Is_Not_Bool block in the move's scripts
(and the scripts they call, threads included): number, script, the compare it tests, the block command (True(Offset) etc.), an **Outcome**
choice (Auto / True / False) and how it came out the last time it was reached (with each time in its tooltip).
Changing one runs the scripts again. **Auto** follows the game's flow and its values: the compare commands
(Int_Var_Compare, Float_Var_Compare and their variable / value-kind forms, Is_Flag, Input_Compare, ...) use the game's
methods (0 ==, 1 !=, 2 <=, 3 >=, 4 <, 5 >; ints truncated) on what the scripts set before it (SET_INT, ADD_INT, INC_INT,
ON_FLAG / OFF_FLAG, SET_FLOAT, SUB_FLOAT_2, New_Var's initial value); a value read from the game (a _Get command) or
never set is not known, and a test on it (or a random / sound test) takes **If conditions true**. Under the list,
every variable or game value the tests read, with the value the run found and where from; type a value to use it
(blank: back to not known). **All Auto** clears both. **Show all outcomes** runs every combination of the reached,
not forced conditions (the first 6: 64 runs) and draws every hitbox any of them makes, each marked in **Outcome**
with the combinations it comes out under. The flow (the vanilla files and Compiler.cs): True(Offset) runs its block
when the condition holds, else jumps Offset words from itself (past its block and the Else that closes it); False the
other way round; Else always jumps (it is reached only at the end of a True block that ran); Is_Bool / Is_Not_Bool
test their Bool. The old viewer skipped Offset - 4 words for a false True, which ran the last two words of a True
block with no Else.

**Not confirmed:** the Windows UI (the panel's layout, the grids' editing, the info panel) is built and run under
Mono only; Is_Bool's semantics and the Else jump are from the file layout and the compiler, not the exe's handlers;
the hitstop pause and the order of script and effects in a frame (above).

**Tests (Mono):** `effect_viewer_test.py --trails-only` (new): `effect_viewer_test.py`'s own numpy port of the game's
trail formulas against TrailSim (rows within 2e-4, divisions, points on the circle, 97 rows / 7 keys, t / U at the
ends, a hitlag frame adds no key, Blur 1 makes none): 8 / 0. `hitbox_var_test.cs` 303 / 0 (new: conditions auto /
default / forced / given values / else-if chains / False / Is_Flag / a _Get, Show all outcomes, Hitbox_Hold with
Change_Hitbox_Size, the hold in the calculator, ATTACK_FP_CAPSULE, Intensity, grab boxes, Effect_Loop's repeat,
Hitstun_Set / Status_Set, Body_State_Set's frames). `viewer_scripts_test.cs` 39 / 0, `new_var_test.cs` 308 / 1 (the
known effect.bin else-if count: Mario's has none, the check wants 5), `new_var_gui_test.cs` 0 failures,
`script_files_test.cs` 25 / 0, `trail_textures_test.cs` (kamui_trail_cave_test.py --sm4shcommand) 32 / 0;
`sound_viewer_test.py` ran its first 15 checks (all ok) and stopped at a vanilla bank no longer on this machine (the
sound viewer is unchanged).

## The physics dummy (v1.7.38)

Tools > Hitbox Viewer, **Dummy** tab (on by default; "Physics dummy" turns it off for v1.7.37's calculator enemy). The
move's hitboxes hit a dummy frame by frame, the way the move plays: each hit's knockback is the calculator's (its Target
fighter, Target %, rage, staleness, charge, crouch, DI and multipliers, below the tab), then the dummy flies frame by
frame. The slider follows the hits (each hit freezes the attacker for its hitlag; "Play until the enemy can act" plays on
to the frame it can act or is KO'd). The results panel lists every hit (script and real frame, percent before / after,
knockback, angle, launch speed, hitlag both sides, hitstun and its cancel frames, how the direction was chosen, the
script's own hitstun / hitstop changes), the KO (side, frame) or where and when it can act, the sweep. In the view: the
dummy's hurtbox (dashed capsule), its flight (dashed), the KO point (red cross), the status line (percent, hitlag /
hitstun frames left, tumble, airdodge / aerial cancel, knockdown, KO). Code: `Classes/Viewer/DummySim.cs` (the
simulation), `Classes/Viewer/ViewportDummy.cs` (drawing, dragging), `Gui/HitboxViewerDummy.cs` (the tab).

**What is read from the executable** (cross_f.rpx v288; addresses also in DummySim.cs):

- The launch lives on the damage energy (KineticModule energy 4, vtable 0x1012C4D0, update 0x02E84348, reset
  0x02E83AA8). In the air it slows by common param 0x02000122 (0.051) a frame **along its own direction**
  (0x02E847AC - 0x02E84808: the speed times (|v| - 0.051) / |v|) and is zeroed once under 0.051 (0x02E849B8 ->
  0x02E84A30). On the ground it brakes by the fighter's traction (fighter_param 0x03000007) x common 0x02000121 (1.0)
  (0x02E84684 - 0x02E846D8).
- Gravity is its own energy (vtable 0x1012C8F8, update 0x02E8159C): -gravity (0x03000018) a frame, held exactly at -max
  fall speed (0x03000019). The two are added, so gravity never turns the launch itself.
- Each energy's speed is capped after its update (0x0275FF54): on the ground |x| <= 17 (0x02000289), in the air
  |x| <= 100, up <= 10, down <= 100 (0x0200028A - C). KineticModule's update (0x02C50058) runs the enabled energies.
- KO: the fighter's hip (joint 3) out of the blast zone on any side (0x02E1C084; docs/native-notes.md "The blast zone").
- The knockback, launch speed (KB x 0.03), the tumble boost (5 x (gravity - 0.075) up), 361, hitlag (with the hitbox's
  Hitlag, electric x1.5, crouch x0.67, max 30), hitstun (KB x 0.4 - 1, +1 tumble / electric), the hitstun cancels, DI /
  LSI, KBMin / KBMax, Hitbox_Hold and the Extra hitboxes' multipliers are KnockbackCalc's (Sm4sh-Calculator's formulas and
  the community's param values, `reference/spreadsheets/csv/Sm4sh_params__battle_object.csv`, `..._fighter_param_common.csv`).
- The fighter's weight, gravity, max fall speed, fast fall and traction: fighter_param (`Viewer/Fighters.txt`, from
  `reference/fighter_param_attributes.csv` by `make_viewer_tables.py --fighters`; 62 fighters, Giga Bowser, Wario-Man,
  Giga Mac and Mega Lucario included).

**Inferred (not read from the executable; flagged in the code):**

- The order within a frame: the dummy moves by its speed, then the launch slows (Sm4sh-Calculator's order). The step
  after KineticModule's update (the object's vt+0x284) wasn't identified.
- Timing: the hit frame, then the hitlag frozen, then the launch frame (no movement, the calculator's Path[0]), then one
  step a frame; it can act FinalHitstun frames after the launch frame (hit + hitlag + hitstun + 1, the calculator's "acts
  on"). The attacker's hitlag repeats the hit's script frame, as the viewer's freeze always did.
- Landing: on the floor in tumble while in hitstun, a fall of 0.8 a frame or more bounces (x0.9: fighter_param_common
  275 / 276's descriptions), slower is a knockdown (get-up options once hitstun is over; the down animation's own length
  isn't modelled; no tech); otherwise it lands and slides. A grounded tumble hit more than 10 degrees down bounces off the
  floor at x0.8 (battle_object 29 / 30); a grounded non-tumble downward hit slides.
- The hit log: one hit per hitbox Part until Remove_All_Hitboxes, or the hitbox's Rehit frames (Special_Hitbox's Rehit);
  the lowest ID first; Ground/Air (1 ground only, 2 air only; bit 31 skips a knocked-down dummy) and DisableHitlag read
  from the command.
- The direction (FacingRestrict): vanilla scripts use 3 on forward smashes and the pummel and 4 on the back air (Mario's
  game.bin), so 3 (and 1) launch the way the attacker faces and 4 (and 6, Shulk's back-slash back set) the other way: the
  community table (`Sm4sh_params__Facing_Restriction.csv`) words those two the other way round. 0 (and the plain Hitbox,
  whose module default isn't known): away from the attacker's position. 2 the dummy's facing, 5 away from the hitbox's
  centre, 7 left, 8 right, 9 front (the table's).
- Autolinks: 365 carries the hitbox's own movement x0.5; 366 / 367 its movement plus the gap to the hitbox x0.2 (in the
  air) / x0.3 (on the ground), capped at 3. 368 is not modelled.
- The hurtbox: a capsule up the dummy's middle, its height the fighter's camera box (fighter_param 0x03000078 - 79), its
  radius 0.27 x that: not the fighter's real hurtboxes.
- A dummy that only drifts or falls out of the blast zone **after** it could act is noted ("fell out ... after it could
  act") and not counted as a KO (a player would recover); a KO is a crossing while the hit still has it.
- Not modelled: SDI (the hitbox's SDI multiplier is listed only), smash DI, teching, ledges and platforms (only the main
  floor: the dummy falls past platforms), walls, other hit kinds (shield, grabs: grab boxes never hit it), 1v1 knockback
  (Smash 4 has no 1v1 multiplier: use "KB multiplier"), the target's own armor / intangibility, articles.

**Moving the dummy.** Distance (forward of the attacker's origin; negative: behind) and Height (its feet, with "Target in
the air" ticked: held there until hit), its facing, its fighter (the calculator's Target: weight, gravity, fall speed,
traction, size) and starting percent (Target %). Drag the dashed capsule in the view (moving it above the floor ticks
"Target in the air"), or the yellow dummy in the stage view; click or drag anywhere else in the stage view to move the
attacker along the stage ("Attacker at x"). The stage's floor is put at the attacker's feet (the view is the stage moved
so the attacker stands at 0, 0).

**Ranges, two ways** (the request could mean either; say if it meant something else, e.g. the move's reach drawn as a
range of hitbox positions):

- **Spacing:** Distance and its buttons: "Tip of the reach" (the furthest the move's hitboxes reach plus the hurtbox's
  radius: the tipper spacing), 5, 10, 15, 20, 30. The ruler under the floor (ticks every 5, numbers every 10) and an arrow
  with the distance to where the dummy was put.
- **Percent:** "Percent sweep" from / to / step (up to 200 runs): the flight from each starting percent, drawn in the
  view and the stage view (red when KO'd, labelled), listed in the results. With a stage, "Find the KO percent" gives the
  lowest whole starting percent (0 - 999) at which the move KOs from that spacing.

**Stages and the stage view.** The Stage list: `Viewer/Stages.txt`, written by `make_viewer_tables.py --stages ROOT` from
the stages' own LVDs (ROOT/melee/FOLDER/param/*.lvd, read with tools/lvd.py): the blast zone, camera bounds, the main
floor (the run of upward-facing segments under x = 0) and every collision's outline (drop-through ones as platforms).
16 stages: Battlefield, Final Destination, Smashville, Town and City, Lylat Cruise, Dream Land 64, Duck Hunt, Kalos
Pokemon League, Umbra Clock Tower, Castle Siege, Delfino Plaza, Wuhu Island, Pokemon Stadium 2, Halberd, Skyloft, Big
Battlefield. Moving parts are at their rest place; without the file, Final Destination and Battlefield's values are built
in (marked "built-in"). The stage view (top right of the view, "Stage view"): the stage to scale with its collisions,
blast zone (red), camera bounds (dotted), a ruler every 50 units, the attacker (blue), the dummy (yellow), the frame's
hitboxes (long ones such as Giga Mac's line whole), the flight (dashed, solid so far), the KO point and the sweep's
flights. It shows the attacker facing right (the view's "Facing left" isn't mirrored there).

**Help.** Hitbox_Hold, Hitstun_Set and Hitstop_Set's help (View > Commands) says how the dummy takes them (Events.cfg
regenerated).

**Checked (v1.7.38).** Built (xbuild, 0 errors). New `dummy_physics_test.cs` (DpTest) 49 / 0 against hand-computed values:
a 45-degree KB 100 flight frame by frame (2.1213 / 2.2213 launch, the 61st move the last, positions after 1, 2, 30, 61, 62,
80 frames), hitlag / launch / hitstun timing and the attacker's stop, a ground slide (23.25 over 30 frames at traction
0.05), a KO off Final Destination's right blast zone on the 28th frame of flight (242.72), the KO percent (KO there,
none 1% under), the sweep, a drift off the stage after hitstun not counted, Remove_All_Hitboxes / one hit per Part,
launching back from behind, the 10 up cap, a ground spike bounce (2.4), an air bounce (2.796 x 0.9), a knockdown, the
stage table (Stages.txt, a floor not at 0). `hitbox_var_test.cs` 309 / 0 (new: the dummy against real commands:
Ground/Air 1 / 2, FacingRestrict 3 / 4, Rehit 4 hitting on 1, 5, 9, DisableHitlag, Hitstop_Set Target 12).
`viewer_scripts_test.cs` 39 / 0, `new_var_test.cs` 308 / 1 (the known effect.bin else-if count), `new_var_gui_test.cs` 0
failures, `script_files_test.cs` 25 / 0, `effect_viewer_test.py --trails-only` 8 / 0, `trail_textures_test.cs`
(kamui_trail_cave_test.py --sm4shcommand) 32 / 0. The viewer itself run under Xvfb with Mario: the tab, a Final
Destination run at 80% (KO on real frame 87), the sweep 0 - 150%, the stage view drawn (pictures not shipped). Not run on
Windows.

## Playback speed (v1.7.39)

The Hitbox Viewer's **Playback speed** box (under the slider) sets how many game frames Play shows in a second of real
time: **60 fps (game speed)** by default, 60 game frames being one second of the game. Lower is slow motion, higher fast:
the list has 1, 5, 10, 15, 20, 30, 60 and 120, or type any value from 0.1 to 1000 and press Enter ("45", "12.5"). Next to it
the speed and its multiple of the game's, `60 fps (1.0×)`, and while playing the rate it really played over the last
second (`playing at 59.9 fps`). The choice is remembered in Sm4shCommand.ini (`ViewerPlaybackFps = 60`, or `classic`).
`<`, `>`, the slider and Pause work as before; playback still loops at the end.

**Only the wall-clock speed changes.** Every slider position is still one game frame (or one hitlag-freeze frame with Show
hitlag freeze), and everything is worked out per game frame from the frame number, whatever frames the screen skips:
the scripts' hitboxes, conditions and variables (HitboxRunner, run once for the whole move), the physics dummy and
knockback (DummySim, run once), the trails (TrailSim, from their start to the frame), the particles (each EffectSim steps
through every game frame up to the one shown, from the start again when the playback loops), the stage view. At 120 fps
on a 64 Hz timer two frames go by per tick and only the second is drawn; it is the same picture as stepping to it with `>`.
The viewer doesn't play sounds (the sound script is run as commands only), so there is no audio to keep in time.

**How it keeps time.** Up to v1.7.38 Play started a WinForms Timer with Interval 33 that moved the slider one frame per
tick. A WinForms Timer (WM_TIMER) comes no more often than the system's timer resolution: 15.625 ms (64 Hz) on Windows by
default, so a 33 ms interval fires every 3 system ticks, 46.875 ms: **about 21.3 frames a second, 0.36× the game's speed**
(about 30, 0.5×, while another program has raised the resolution to 1 ms; slower again when a frame took longer than the
interval to draw). Under Mono on Linux it measured 21 - 24 a second. Now the timer only asks "how many frames are due?":
`Classes/Viewer/PlaybackClock.cs` counts from when Play was pressed with `System.Diagnostics.Stopwatch` and gives a tick the
whole frames due since then, `floor(elapsed × fps)` minus those already played, so after N / fps seconds exactly N frames
have been played, however coarse or uneven the ticks are (the timer asks for about half a frame, 1 - 50 ms). A stall
longer than 0.25 s (a dialog, a slow frame) isn't caught up: playback carries on from where it is.

**Classic.** The list's last entry, "Classic (old timer, ~21 fps)", is the old playback exactly as it was: the same Timer,
Interval 33, one frame a tick, its speed whatever the timer gives (the label says ~21.3 fps on Windows; "playing at" shows
what it really gives on your PC). For anyone used to the old speed.

**Checked (v1.7.39).** Built (xbuild, 0 errors). New `playback_rate_test.cs` (PbTest): at 60, 30 and 120 fps, with the
clock at 1 GHz, 10 MHz and 3.579545 MHz, frame k plays exactly at k / fps seconds (not one clock tick before) for 10 s of
frames; with ticks every 15.625 ms, 1 ms, 16 ms, 33 ms and random 1 - 40 ms the frames played equal floor(elapsed × fps) on
every tick (N after N / fps s); every preset over 10 s of 15.625 ms ticks; a 2 s stall; Classic's one frame a tick, its loop
equal to the old step for every slider length, its rate (46.875 ms / 21.33 fps at 15.625 ms; 30.30 at 1 ms; 213 frames in
10 s); the typed values and the label; then a move with two hitboxes, a dummy hit with its hitlag freeze on the timeline, a
trail and (with `fx=` a fighter folder: Mario's bank, 4 effects, 3539 particle places) particles, played at every preset,
45, 1000 and Classic, each shown frame's hitboxes, dummy, trail and particles identical to the frame stepped to one by
one. With `gui=` (Xvfb) the viewer itself with Mario's AttackS4S: the Speed box and label, the setting remembered and read
back by a new viewer, its own tick at 60 / 30 / 120 / 15 / 45 / Classic giving the frames stepped one by one, a picture of
the window. 119 / 0. Real time under Xvfb (Mono): playing at 59.5 - 59.9 (60), 30.3 - 30.4 (30), 120.2 - 120.6 (120) over
a 1 s window; Classic 22 - 24. `hitbox_var_test.cs` 312 / 0, `dummy_physics_test.cs` 49 / 0, `effect_viewer_test.py
--trails-only` 8 / 0. Not run on Windows (the Classic rate there is worked out from the timer resolution, not measured).
Build and run: `csc -out:PbTest.exe -r:SALT.dll -r:SM4SHCommand.exe -r:<mono 4.5>/{mscorlib,System,System.Core,System.Drawing,
System.Windows.Forms}.dll -nostdlib playback_rate_test.cs`, `mono PbTest.exe Events.cfg [fx=FIGHTER] [gui=FIGHTER]`
(`xvfb-run -a` for gui).

## Scripts for hashes without scripts (v1.7.42)

A script is found by its hash (the CRC32 of its lower-case motion name) in each of a fighter's four ACMD files (game,
effect, sound, expression.bin); a motion can have a script in some files and none in others, or none at all (a
`motion.mtable` entry the game plays with nothing to run). Before v1.7.42 those were hard to give a script:

- **Listed:** a `motion.mtable` entry was listed whatever its files had, with nothing to say which files had no script for
  it; the fighter's other animation names (its motion folder's animations without a `motion.mtable` entry, a mod's
  ModAnimNames.txt names) were not listed at all; in single-file mode only that file's scripts were.
- **Opened:** a motion's tab had a sub-tab only for the files that had its script; one with no script anywhere opened as an
  empty page. (Right-click the tree > Add Script File, v1.7.2, did it, but nothing pointed there.)
- **Add Script..** refused only a hash every open file had; otherwise it put an empty script in every open file that
  hadn't one (no choice, and no file made where the folder hadn't one).
- Saving and reading such a file back were fine (SALT writes the hash table in ascending hash order, the game's order).

Now:

- **The list:** every hash the fighter knows: its `motion.mtable` entries, every script in the four files, its own
  animations (the motion folder named like the script folder: `motion/body` for `script/animcmd/body`, an article's for
  `script/animcmd/weapon/NAME`; their names as Parse Animations reads them, without its `_C2` / `L` / `R` guesses) and its
  names in ModAnimNames.txt (under its heading; a name whose `->` line plays an article's animation is that article's).
  A hash no file has a script for is greyed, `... (no script)`; a hash's tooltip names the files without its script
  ("(no script) in: effect, sound"). In single-file mode the file's missing hashes (`motion.mtable` next to it, the other
  three files there, the names) are listed the same way. Empty `motion.mtable` slots (hash 0) aren't.
- **Its tab:** a sub-tab per file without the hash's script, `effect (no script)`, with a line saying so and an empty
  editor. **Typing in it** makes the script: the tab becomes `effect`, the hash's new entry is in effect.bin (made when the
  folder hasn't one) and the Save writes it. **Create Script** (the line's link, right-click in the editor, or
  right-click the tab strip) makes it without typing (an empty script: Script_End). A "(no script)" tab nobody types in
  writes nothing, and a script made by typing that is empty again when you save isn't written either (the log says so; its
  tab goes back to "(no script)"); one made with Create Script / Add Script File / Add Script.. is written even empty
  (asked for: e.g. a JUMP / CALL target to fill later).
- **Add Script..** (right-click the tree): a name or `0xHASH`, also one already in `motion.mtable` or with scripts in
  some of the files. In fighter mode it asks which files get a script: game.bin, effect.bin, sound.bin, expression.bin
  (the ones that have one already ticked and greyed; "(new file)" where the folder hasn't the file) and **All four**; only
  the missing scripts are made. Then, if the hash isn't in `motion.mtable`, the old question: also add it there (a new
  motion) or leave it unlisted. `motion.mtable` is never changed otherwise. Right-click > **Add Script File** has an
  **All N missing** entry too.
- **Saved:** each file keeps its other scripts byte for byte; the new entry goes in the hash table in ascending hash order
  (as the game's files are), its offset after the table / the script before it, the command count updated. Never a second
  entry for a hash.
- **The Hitbox Viewer** plays a script made this way at once (from the open files, before saving too), and follows its
  tab when it is made (the new game script's hitboxes, the new effect script's effects).
- **Checked:** `script_files_test.cs` 70 / 0 on Mewtwo's folder (an mtable hash with no script in each file given one, a
  hash with no script anywhere given four through Add Script..'s choice, Add Script.. again making nothing, a hash with
  scripts in 2 files given one more only in the file picked, the "(no script)" tab's own script put in the file, one typed
  then emptied not written and an explicit empty one written; saved and read back: each file's layout as the game reads it
  (header, ascending hash table, offsets, Script_End, command count), the new scripts' bytes, every other script byte
  for byte, motion.mtable untouched, saved again unchanged byte for byte; the Hitbox Viewer playing the new game script's
  hitbox; the names from ModAnimNames.txt (body / article) and the motion folder); the saved files read by
  `tools/acmd.py` too. On Little Mac's 69 / 1: the v1.7.2 check of an effect's frame (5, want 3: the motion's game script
  JUMPs to one that changes the rate), not this. The editor's tabs (FastColoredTextBox) don't run under Mono: the
  "(no script)" tabs themselves were not run here.

## Events.cfg format

One block per command, blocks separated by a blank line; lines starting with `//` are comments:

```
B738EABD                     identifier (hex CRC32 of the command)
Hitbox                       name
0,0,0,1,...                  parameter types: 0 int, 1 float, 2 decimal, 3 variable (or NONE)
ID,Part,Bone,Damage,...      parameter names (or NONE)
Defines a hitbox ...         description, shown in tooltips (optional; NONE = none)
Category: Hitboxes           optional, the command's group in View > Commands
Param: KBG = Knockback growth   optional, one per parameter, shown when hovering that parameter
Example: Hitbox(ID=0, ...)   optional, one per line of a usage example (View > Commands);
                             the indentation after "Example: " is kept, "//" lines are comments
Help: text                   optional, one per line of help shown in View > Commands after the
                             parameters (not in tooltips); "Help:" alone is an empty line,
                             "Help: ## text" a heading, "Help: - text" a list line
```

A group's own help (shown when the group is picked in View > Commands) is a block of its own:

```
Group: New Commands / Inputs
Help: A fighter's controller: ...
```

A block with a problem is skipped and reported in the log at startup.

## Checked

- v1.7.46 (Mono): built (xbuild, 0 errors); starts under xvfb (20 s, no errors log); Events.cfg loads with no errors (647 commands). `new_var_test.cs` on Diddy Kong's body scripts 431 ok, 2 failures, the same 2 as v1.7.45 (429 ok): the help-count line (162, the test still says 70) and the effect.bin else-if count; every Trail_Start / Trail_Stop example (1 - 6, the new Example 4s too) compiles and round-trips. `acmd_vars_test.cs` 12890 / 0, the examples 875 blocks, 0 bad (872 before). A user's Corrin effect.bin with the AttackHi3 thread removed: every script decompiles and compiles to the same bytes as the user's original does (the same 6 else-if scripts differ in both), only AttackHi3 changed, its .comments text compiles to the new bytes.
- v1.7.45 (Mono): built (xbuild, 0 errors); starts under xvfb; Events.cfg loads with no errors (647 commands). New `acmd_vars_test.cs` (AvTest, `mono AvTest.exe Events.cfg Aliases LIST` with LIST `python3 tools/acmd_vars_cave.py --list`) 12890 / 0: SALT's table is the tool's (124 commands, 837 fields, 91 |WORLD, 32 int; FOLLOW 97 once, 21 every frame, 6 on the effect); every covered field of every covered command compiles VAR_5, |NEG, a New_Var (float and int), STICK_ANGLE, a game int by ID with |NEG and a New_Var slot by ID to their words, the other words as the plain line, shown by name, round trip; |FOLLOW refused on the 780 read-once fields and compiled on the rest; |WORLD refused on the 746 non-horizontal fields, |WORLD|NEG compiled on the 91; numbers compile as numbers; a float field not covered still refuses a name; CmdVarValue as the executable (NEG, then WORLD on a horizontal field, then the rounding, halves away from 0); the error texts; the Hitbox Viewer (effect X / Y / Size, LAST_EFFECT_SET_COLOR / _ALPHA, Set_Frame_Speed, Sword_Glow's BlurLength rounded, SET_FLOAT(Value=VAR_3|NEG), the stand-ins); all 872 example blocks compile and round-trip, each covered command has one with a variable and a "## Variables" help section. Against the v1.7.44 build (the same input to both): 1561 blocks (every v1.7.44 example, every game example, number-only lines of every covered command) compile to the same bytes and decompile to the same text.
- v1.7.44 (Mono): built (xbuild, 0 errors); Events.cfg loads with no errors; `new_var_test.cs` on Kirby's body scripts 375 / 0: New_Var's examples 13 - 18 (POWER_MUL, POWER_MUL_STATUS, POWER_MUL_5TH with REACTION_MUL_3RD, a Float_Var_Compare on POWER_MUL_5TH, REACTION_MUL, POWER_MUL_STATUS before a Throw_Specifier / Throw_Applier) compile with the new aliases and round-trip.
- v1.7.43 (Mono): Events.cfg loads with no errors (647 commands, 70 with help); `new_var_test.cs` 368 / 1 (the effect.bin else-if count, as before): Trail_Start compiles to 28 words (CRC 0xFCB475BD, the ID, Sword_Glow's 26), Trail_Stop to 3, Motion_Get Target 104, all round-trip; both in New Commands / Effects; the 6 Motion_Get and 6 Trail_Start / _Stop examples compile and round-trip. `hitbox_var_test.cs` 366 / 0: Motion_Get What 0 / 1 / 2 in the script and in a thread (one read a frame, each the drawn frame, after a rate change too), other targets 0, What 3 nothing, a compare after it decided; Trail_Start up next to a Sword_Glow, left by Terminate_Sword_Glow, faded by Trail_Stop, the same ID replacing, two IDs, Stop(-1), a 17th ignored, Effect_Loop Mode 2 blocking it.
- v1.7.42 (Mono, `new_var_test.cs` on Little Mac's folder): Events.cfg loads with no errors (645 commands, 68 with help);
  Got_Hit_Check / _Get / _Reset compile to their 5 / 5 / 2 words and round-trip, Got_Hit_Get's variables (and
  AttackerVariable 0x0, don't store) round-trip; the three in New Commands / Hitboxes & hits; their 10 examples compile and
  round-trip; 355 checks, 1 failure (the effect.bin else-if count is Kirby's, as before). `hitbox_var_test.cs` 343 / 0
  (Got_Hit_Check's block Auto "not hit", forced True; Hit_Check after a false compare no longer false; Got_Hit_Get's
  AttackerVariable given in the panel). `script_files_test.cs` 70 / 0 (above).
- v1.7.41 (Mono, `new_var_test.cs`): Events.cfg loads with no errors (642 commands, 65 with help); Hitbox_KB_Weight / Throw_KB_Weight compile to their 3 words (CRC, ID / Kind, the Weight float) and round-trip, Weight from a variable (`VAR_3`, `|NEG`) compiles to the variable's word and round-trips; their 6 examples compile and round-trip; everything else still passes (338 checks, 0 failures).
- Run under Wine (wine-mono): opens a fighter folder, names and unlisted scripts in the tree, filter,
  editor with tooltips, Ctrl+click on CALL, edit + Ctrl+S saving in place (only the edited script
  changes), the compile-error dialog, Command Definitions (edit + save), Add Script (all four files +
  motion.mtable). Not run on Windows itself.
- SALT: every script of Kirby's game/sound/expression.bin and Captain Falcon's game.bin
  (2,000+ scripts) prints to text and compiles back to identical bytes. In effect.bin, 470 of 475 do; the
  other 5 are else-if chains that SALT writes as nested Else blocks (same behaviour, different offsets;
  unchanged from upstream).
- Events.cfg written by Tools > Command Definitions reads back with no errors.
- Cementoss v2 (data only, no code change: Events.cfg, Aliases/variables.txt, ModAnimNames.txt, SoundBanks.txt
  regenerated): the CEM_* variables (0x0F0003DB-3E4, exe_v46z_gkb21_cem3) named in the aliases, documented in the New
  Commands overview and in Float_Var_Compare's / SET_FLOAT's help with examples; rebuilt (xbuild, 0 errors) and
  `new_var_test.cs` (its filter widened to those two commands for the run): every new example compiles and round-trips
  (Float_Var_Compare 3, SET_FLOAT 2, the aliases resolved), 58 commands with help.
- Giga Mac v23 (data only, no code change: Events.cfg, param_labels.json, Aliases/variables.txt, the position-variable
  tooltips, ModAnimNames.txt): SLOT_FACE (0x0F0003CE, Giga Mac v23's executable: tools/gigamac_dspec_cave.py) named in
  the aliases and tooltips and documented in Rotation_Set's help (examples 4 - 6) and the New Commands overview; Giga
  Mac Platinum's four scripts (PlatinumTapR / HoldR / TapL / HoldL, with their "->" animation lines) and the down
  special's slots in ModAnimNames.txt. Rebuilt (xbuild, 0 errors); `new_var_test.cs`: every New Commands example compiles
  and round-trips (Rotation_Set's 7 with SLOT_FACE), 62 commands with help.
- Lucario's Aura Charges (data only, no code change: Events.cfg, param_labels.json, Aliases/variables.txt, the
  position-variable tooltips): PLAYER_KEEP (0x0F0003CF, a float per player kept through KOs and form changes; Lucario's
  aura executable: tools/lucario_cave.py) named in the aliases and tooltips and documented in New_Var's help (examples
  10 - 12), the Variables overview and the New Commands overview. Rebuilt (xbuild, 0 errors); `new_var_test.cs` (body:
  Lucario's): every New Commands example compiles and round-trips (New_Var's 12), 324 ok / 1 failure, the effect.bin
  else-if count, which is the body's (Lucario's effect.bin has none of the 5 chains the check expects).
- v1.4.10 (Mono, the same `new_var_test.cs`, counts updated): Events.cfg loads with no errors (620 commands, 36 with help); Gravity_Set's 4 examples (its `GRAVITY` alias included) compile and round-trip; everything below still passes (134 checks, 0 failures).
- v1.4.9 (Mono, `new_var_test.cs`): Events.cfg loads with no errors (619 commands, 9 group help blocks, 35 commands with
  help); New_Var's bytes, text and round trip; defaults, positional and numeric forms, a name used above its
  declaration and in another script, explicit / auto slots, all 64 slots, the errors (unknown name, an alias's or a
  command's name, too long, bad type / slot); aliases off (hex, compiles back); a preview compile (the Hitbox Viewer following the editor) leaves no half-typed names behind; names coming back from a saved file
  in a new session; Kirby's game / sound / expression scripts (1,651) still decompile and compile to the same bytes
  (effect.bin: the same 5 else-if chains as before); every new command's examples compile and round-trip. Under
  Xvfb (`new_var_gui_test.cs`, also referencing SM4SHCommand.exe and System.Windows.Forms / System.Drawing; `xvfb-run
  mono GuiTest.exe Events.cfg`): View > Commands' New_Var page (5 parameters, the declared names, the template) and
  the hover on a name. 130 + 9 checks, 0 failures. Build and run: `dotnet .../csc.dll -out:NvTest.exe -r:SALT.dll -r:/usr/lib/mono/4.5/mscorlib.dll
  -r:/usr/lib/mono/4.5/System.dll -r:/usr/lib/mono/4.5/System.Core.dll -nostdlib new_var_test.cs`, then
  `mono NvTest.exe Events.cfg Aliases FIGHTER/script/animcmd/body TMP_DIR` next to the built SALT.dll.
- v1.4.8 (Mono): Events.cfg loads with no errors (618 commands, 8 group help blocks, 34 commands with help); every
  new command's examples compile (names such as `VAR_0` / `SELF_DAMAGE` included) and come back the same after
  decompiling and compiling again; `SaveInfo` (Tools > Command Definitions' Save) writes the help, groups and
  examples back unchanged; View > Commands (Xvfb) shows New Commands first with its subgroups, the group
  overview and each command's help and examples.
- View > Commands (Mono under Xvfb): all 584 commands load in 20 groups, search and the parameter view
  work; Insert (Wine) adds the line under the caret with its indent, selects the first value, one undo.
- Tooltips (Wine): the old build left a tooltip over the next tab and over another window; now it's
  hidden on both, and still shown on hover.
- Hitbox Viewer textures: Mario's and Kirby's model.nut (BC1, BC3, RGBA8, GX2 2D-tiled) decode to their
  textures; LASTHIT_HITSTUN_MUL 1.5 typed into Kirby's AttackS4 gives 40 frames of hitstun instead of 27.
- Hitbox Viewer (Wine): Kirby's AttackS4 on his model and animation, hitboxes on frames 13-15 on the
  leg, following edits as typed; the calculator's result for it (16%, 361, KBG 102, BKB 30 on Mario at
  0%: 70.46 knockback, 27 hitstun) matches Sm4sh-Calculator.

Hitbox Viewer credits (MIT): the script timing, bone IDs and hitbox placement follow Smash Forge's
`ACMDScript.cs` and the model / texture reading (NUD materials, NUT, the GX2 deswizzle from `GTX.cs`, itself
from AboodXD's GTX Extractor) follow Smash Forge (https://github.com/jam1garner/Smash-Forge); the knockback / hitstun formulas and the
fighters' attributes (`Viewer/Fighters.txt`) are from Sm4sh-Calculator by rubendal
(https://github.com/rubendal/Sm4sh-Calculator).

`make_events_cfg.py` regenerates `Events.cfg` from SALT's table; `make_anim_names.py` regenerates
`AnimNames.txt` (this drops names added by Parse Animations / Set Name).
