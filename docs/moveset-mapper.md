# Moveset Mapper: a GUI for describing a fighter port from any game (design)

**Status:** design only. Building starts after the current netplay kit.

## Purpose

The Moveset Mapper is for porting a fighter from a game that has no established porting process yet. The user describes the port
in it exactly, and Claude builds the port from that description. The description covers:
- which source animation goes in which Smash 4 slot, and which frames of it;
- where and when each hit is;
- how strong each hit is;
- what is special about a move.

A frame number, a bone name and a hitbox drawn on the model can't be misread. A text description and a screenshot can. The mapping
file is kept with the fighter, so a later fix changes one entry instead of rebuilding the port from memory.

It is not specific to any game. The input is what every game's ripping tools can export (Noesis, UModel, Blender plugins and so on):
**FBX** for the model and its animations (the user: FBX is the only format needed for now, since the model files go to Claude as well). Games the repo already reads (MHUR / UE4, Xenoverse 2, Ultimate) are an optional
extra and are never required.

## Decisions (the user)

- **A standalone app.** It is built on Sm4shCommand's code, its Hitbox Viewer, SALT and the repo's tools.
- **Packaged separately.** It is not shipped with the current tools (Sm4shCommand, the Cemu kits).

## The user's workflow

1. **Project:** choose the base Smash 4 fighter (its model, motions and scripts folder), and the exported source model and animations (FBX).
2. **Skeleton:** map the source rig's bones to the base fighter's (hips, spine, arms, hands, head, ...).
   - The app suggests matches by name and position. The user corrects the rest.
   - The map is saved once per source rig and reused.
   - A source bone with no Smash 4 bone is kept as an extra bone, or dropped.
3. **Moveset:** the slot list holds every motion of the base fighter (jab, tilts, smashes, aerials, specials, throws, taunts, idle,
   run, jumps, damage, ...), grouped and with the names Sm4shCommand shows. For each slot the user can:
   - assign one or more source clips;
   - trim each clip on a timeline and join them;
   - set the length: the source's own length, matched to the base motion (whose script timing is kept), or a number of frames;
   - set the facing turn, the body height, and how long the last frame is held;
   - add a new slot for a move the base fighter doesn't have (named in ModAnimNames.txt);
   - leave a slot as the base fighter's animation.
   
   Unmapped slots are highlighted.
4. **Timing marks** (per slot, on the timeline):
   - **Hits:** the active frames, the bone each hit follows, and the size and offset of each hitbox, drawn on the model in the viewer.
   - **Strength:** either numbers (damage, angle, KBG, BKB, ...) or a reference Smash 4 move ("like Ike's up smash", read from the
     game's files), with an optional scale.
   - **Other marks:** projectile spawns, the cancel frame, effects and sounds (from the base fighter, the common files or the source),
     and invincibility.
   - **Notes** in plain words for behaviour that isn't an animation with hitboxes: charging, holding, stances, command grabs,
     multi-part specials. A special can be sketched as states ("start -> hold while B is held -> release"), each with its own clip.
5. **Preview:**
   - each mapped slot retargeted onto the new model, beside the base fighter's original;
   - frame by frame, with the drawn hitboxes;
   - in Sm4shCommand's Hitbox Viewer renderer.
6. **Stats** (optional): numbers, or "like fighter X" (weight, speeds, jumps, size), plus the trait (CLAUDE.md).
7. **Save:** one versioned JSON mapping file plus the bone map. These, with the exported files, are what the user sends Claude.

## Claude's side (from the mapping file to a package)

1. **Check the inputs.** Every clip, frame and bone must exist, and no required slot may be empty. Anything ambiguous goes back to
   the user as a short question list before anything is built.
2. **Model.** Retarget the model onto the base skeleton and write nud / nut / vbn, with the repo's converters (docs/wii-model-conversion.md,
   docs/xv2-model-conversion.md, tools/ue4_fighter.py as the example). For a new game, this is where most of the first-time work is.
3. **Motions.** Cut, join, retime and retarget each clip into its slot from the file's exact frame ranges (omo, per pac).
4. **Scripts** (game / effect / sound / expression):
   - hitboxes from the marks, with the values given or copied from the reference move in the game files;
   - the cancel frame, effects and sounds;
   - every new script named in ModAnimNames.txt.
5. **Specials and behaviour:** MSC from the notes and state sketches.
6. **Stats, trait, roll-off and the universal mechanics** (CLAUDE.md).
7. **Show before packaging:**
   - preview renders of every move with its hitboxes;
   - a check pass covering cancel frames, non-negative shield damage, script names, empty slots and the trait (port_check's checks,
     as they apply).
8. **Package, then iterate:** in-game feedback becomes edits in the mapper, and Claude rebuilds from the updated file.

## Build plan

The app lives in `tools/MovesetMapper/`, in its own solution and with its own package. It reuses Sm4shCommand's projects (SALT, the
viewer, the motion and script readers) by project reference or shared source. It targets the same .NET Framework 4.0 WinForms, so
the same Mono `xbuild` + Roslyn build and the same headless tests work here.

- **Stage 1:**
  - an FBX reader (the repo's fbx_bin / fbx_anim logic, ported);
  - the skeleton map;
  - the slot list, clip assignment and trimming;
  - save / load of the mapping file;
  - a Python reader for the mapping file plus its test.
- **Stage 2:**
  - the retargeted preview in the viewer;
  - the timeline with hit marks;
  - drawing hitboxes on the model;
  - reference moves read from the game's scripts.
- **Stage 3:**
  - effects / sounds pickers;
  - state sketches for specials;
  - stats;
  - the check pass shown in the app.
- **The pipeline side** (Python, in tools/): it reads the mapping file and builds motions, then scripts. It generalises
  tools/ue4_fighter.py's `build_motions` and Cementoss's motions.json format.

## The first fighter: Yuya Fungami (JoJo's Bizarre Adventure: All-Star Battle R)

The user's next port, mapped in the Mapper once it is ready (the user: Mapper first, then Yuya):
- **Base:** Mario's, as Cementoss (a new kind on the kind-expansion chain; the next free kind is 0x4A).
- **Trait:** Technical. Its addition to docs/character-traits.md and `kirby_copy_trait()` is on hold. It goes in when a change
  next requires rebuilding Kirby's MSC (the user: "Don't rebuild Kirby's msc until a change requires it").
- **Highway Star** (his stand): part of his model, or its own entity, is decided once ASBR's files and his moves are seen.
- **Files:** ASBR's character codes are **4fgm01** (Yuya) and **4hws01** (Highway Star, a character file set of its own). Both
  are in the game's `patch220` CPK, under `data/spc/`:
  - `bod1` (model: nuccChunkClump / Model / Material / Texture / Coord, plus Dynamics on Yuya);
  - `col0`-`col3` (colour textures);
  - `mot1` (animations, nuccChunkAnm, with cameras, particles and trails). The names use fighting-game numpad notation: `atk_5l` /
    `5m` / `5h` (standing light / medium / heavy), `2l` ... (crouching), `atk_4nage` / `6nage` (throws), and Highway Star's
    `atk_s_*` / `bas_s_*` ("stand on" mode);
  - `eff1` (effects);
  - `ghh1` (the GHA / Heat Attack);
  - `prm.bin`, `prm_gha.bin`, `prm_load.bin` (move parameters: the motions' timing, skill slots, sounds);
  - `anmofs`;
  - `<other character>mot1_4fgm01` (the other characters' animations against him: throws, GHA).
  
  Other folders: `skill/4fgm01_x.xfbin`, `spm/`, `spc_param/`, `cpu/`, `sound/` (voice `4fgm01_pl`).
- **Getting readable files:** files pulled out of the CPK with CPKBrowser stay compressed and scrambled (no `NUCC` header; a
  44,675-byte SPM file comes out as 3,568 bytes). The community's unpacked CPK folders (files starting with `NUCC`) are what the tools
  read. The Love Deluxe Toolbox (PRM / SPM / Skill / MessageInfo / CommandListParam editors) reads only those, and extracts through
  `nuccbin-asbr.exe`.
- **Reading the files:** the XFBIN Blender addon (maxcabd's `cc2_xfbin_blender_anm`, Blender 3.6 - 3.9) imports them, and FBX is
  exported from Blender. Its library (xfbin_lib, MIT) can also be read here directly.
- **Converting without Blender:** `tools/xfbin_to_fbx.py` turns his files (and Highway Star's) into FBX for the Mapper: the
  model, one FBX per animation, and sidecar JSON for cameras, effects and trails (docs/xfbin-conversion.md).

## Later: the stage editor on ASBR's Rocky Mountain (Part 7)

The user wants to test the current stage editor (docs/sm4sheasystageeditor.md) by porting ASBR's Part 7 Rocky Mountain stage.
This comes after Yuya.
