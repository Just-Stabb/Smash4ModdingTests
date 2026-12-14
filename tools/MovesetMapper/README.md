# Moveset Mapper

The Moveset Mapper describes a fighter port from any game exactly. You choose the base Smash 4 fighter and the source
animations (FBX), map the source rig's bones to the base's, and say which clip (and which frames of it) goes in every motion
slot. It saves a mapping file that Claude builds the port from. The design, the stages and the mapping file's fields are in
`docs/moveset-mapper.md`.

**Version:** 0.3.0 (stage 1: the FBX reader, the project, the skeleton map, the slot list with trimming, save / load; a 3D
preview of the source model and the base fighter's model, skinned and textured; 0.3.0: playback in Smash game frames at
1/8x - 2x, motion rate changes partway through a slot, filled from a clip's rate data, and that data's hitboxes in the
preview). The retargeted model (stage 2) and the specials / stats / effects pickers (stage 3) aren't in yet.

It is its own app with its own package. It is built on Sm4shCommand's code (`tools/Sm4shCommand`: SALT and SM4SHCommand, by
project reference): the base fighter's model.vbn, motion packs, `.omo` animations and script names are read the way Sm4shCommand
reads them. Slots are named as Sm4shCommand names their scripts (`AnimNames.txt`, `ModAnimNames.txt`).

## Run

You need .NET Framework 4 (built into Windows 10 and 11). Extract the zip and run `MovesetMapper.exe`. To open a mapping file,
pass it on the command line or drag it onto the exe. Windows may warn that the exe is from an unknown publisher ("More info" >
"Run anyway"). If the zip was downloaded, right-click it > Properties > Unblock before extracting. Errors are written to
`MovesetMapper_errors.log` next to the exe.

## Use

1. **Project.**
   - Choose the base fighter's folder (`fighter/NAME`). The model (`model/body/c00/model.vbn`), the motion folder and the game
     scripts folder (`script/animcmd/body`, optional) are filled in from it.
   - Click "Load the base fighter".
   - Add the source FBX files with "Add FBX files..." or "Add a folder..." (every `.fbx` in the folder). One file can hold many
     takes, or there can be one clip per file.
   - The list shows each file's format, bones, clips (takes), meshes and fps. The tree below it shows the clips with their
     frame counts, the skeleton, and each mesh (points, polygons, skin clusters, materials and their textures).
   - **Model (preview):** the FBX whose meshes the source's clips move in the 3D preview. A file with meshes is its own
     model. An animation-only file (the skeleton only, e.g. a converter's `anims/` folder) gets one picked for it: the file
     with meshes in its folder, then in the folder above, that shares the most bones with it. "Model FBX..." chooses another
     one for the selected sources; "Own / auto model" goes back to the automatic choice. The clip drives the model's bones by
     name.
   - **Extra models:** further model FBX files drawn in the same view: a stand, a weapon, a prop. A file named
     `ANIM@SKELETON.fbx` next to a clip `ANIM.fbx` (as `tools/xfbin_to_fbx.py` writes another skeleton's part of a clip)
     poses the model, the source's or an extra one, that has those bones. When a sidecar `ANIM.json` gives that part's
     `visible_frames`, the model shows only in those frames. "Add a folder..." skips these `@` files: they aren't clips of
     their own. An extra model whose skeleton the clip itself moves is posed by the clip.
   - Textures are the PNG (or JPEG, BMP ...) files the FBX names, looked up next to it: by the relative path, the absolute
     one, then by file name in its folder, `tex/` and `textures/`. A material whose texture is missing is drawn in its
     diffuse colour.
2. **Skeleton map.**
   - Every source bone is mapped to a base bone, kept as an extra bone, or dropped.
   - The Mapper suggests a choice for every bone, first by name (UE4, Mixamo, Blender, Biped, `L_` / `_l` / `.L` / `Left`
     forms), then by position: a bone under a mapped bone takes the base bone that lies the same way (a weapon bone under the
     hand becomes HaveN).
   - Colours: undecided rows are red, extra bones blue, dropped bones grey.
   - "Auto-suggest (keep my choices)" redoes the rest. "Save the bone map as..." keeps the map for the next fighter on the
     same rig.
   - The preview shows the source model and the base fighter's model at rest, the selected bone's skin tinted orange (by its
     weights) and its bone marked; "skeleton" draws the bones over the models.
3. **Moveset.**
   - Every motion slot of the base is listed. The groups are ground attacks, smashes, aerials, specials, throws, movement,
     damage, taunts / entry / wins, and other. Each slot shows its script name, a plain name and its frame count; undecided
     slots are red.
   - For each slot, choose "Keep the base animation" or "From source clips". Add one or more clips; they are joined in
     order. Trim each clip on the timeline: drag the blue handles, or type First / Last (the last frame is included).
   - Set the length (the source's own, matched to the base motion, or a number of game frames), the facing turn, the hip
     height and how many extra game frames the last frame is held.
   - **Motion rate** (like ASBR's `ME_ANM_SPEED_SET`): rows "from source frame F: rate R". From frame F on, the clips play
     R times as fast (2 = twice as fast). F counts as First / Last do; with several clips it goes on across the joined
     clips. "Add at playhead" adds a row at the source frame the preview shows (at the rate box's value); select a row to
     edit it in the boxes ("Change"), or "Remove" it. A fixed length keeps the rates' shape and scales every rate by one
     factor to fit it. The result line gives the slot's game frames and how they come about.
   - **Rate data:** when a clip's sidecar `ANIM.json` has `rate_sets` (`tools/xfbin_to_fbx.py --prm`), adding the clip to a
     slot with no rates fills them ("from FILE" in the list), trimmed to the piece. "Rates from:" picks another entry that
     plays the clip, or "none / manual". Edited rows are yours and never overwritten; "Fill from the clip's data" applies
     the data again on purpose.
   - **The timeline** shows the selected clip's frames: the rate segments shaded (orange faster, blue slower) with a marker
     at each change, a tick for every game frame (dense where the motion is slow), the data's hit frames (red bars, with
     their game frames) and cancel frames (green ticks), the playhead at the source frame shown, and "game frame g / n |
     source frame x | rate".
   - Write anything that isn't an animation in Notes (charging, holding, command grabs, multi-part specials).
   - "New slot..." adds a move the base doesn't have (`D00SpecialNHold`). "Keep base for undecided" settles every
     undecided slot at once.
   - **The preview** plays the slot in game frames (60 a second): every clip, with its rates. It shows the source model posed at
     the source frame the game frame samples (between keys when the clip is slower than 60 fps; with its extra models) beside the base
     fighter's model (its `model.nud` and `model.nut`, skinned to its own motion at the same point, as Sm4shCommand's
     Hitbox Viewer draws it). "source | base | mapped" adds a third view: the clip moved onto the base's skeleton through the
     bone map (the skeleton only; unmapped bones dim). Drag to turn the view, right-drag to move it, the wheel zooms,
     double-click fits it again; Front, Side (the game's view) and Reset set every view. "skeleton" draws the bones over the
     models. Play runs the slot's game frames at the speed chosen (1/8x, 1/4x, 1/2x, 1x, 2x: viewing only), looping
     ("loop") or stopping at the end; `|<` `<` `>` `>|` (and Home, Left, Right, End on the timeline) step one game frame.
     Clicking the timeline shows the first game frame of that source frame. "hitboxes" (on by default) draws the rate
     data's hitboxes, live on their frames, as translucent boxes in the source view and on the mapped skeleton; their
     tooltip lists what the data isn't sure of. "2D skeletons" shows the old stick figures.
   - The 3D views are drawn by the Mapper itself (a software renderer like the Hitbox Viewer's), so they need no OpenGL or
     graphics driver. If drawing fails, the preview says why and shows the 2D skeletons.
4. **File > Save** writes `NAME.mapping.json` and `NAME.bonemap.json`. **Tools > Check** lists the problems the app can see.
   `python3 tools/moveset_mapper.py NAME.mapping.json` checks the file fully and prints the question list. Send the two
   files and the FBX files.

Every folder button (the fighter folder, the motion and scripts folders, "Add a folder...") opens Windows' Explorer-style
folder dialog, with an address bar a path can be pasted into, starting in the folder the box holds. Where that dialog can't be
made (Mono, Linux), it falls back to the folder tree. **The Explorer dialog is unconfirmed until it runs on Windows:** it is
built and its fallback is tested, but it has only run under Mono here.

## Build

On Windows, open `MovesetMapper.sln` in Visual Studio (.NET Framework 4.0 or later). It builds SALT and SM4SHCommand from
`../Sm4shCommand` first.

On Linux, use Mono's `xbuild` with Microsoft's C# compiler (Roslyn, from the .NET SDK), as for Sm4shCommand:

    tools/MovesetMapper/build.sh WORK [path/to/csc.dll]

This builds on a copy in `WORK` (with Sm4shCommand's two case links) and leaves the exe in
`WORK/tools/MovesetMapper/MovesetMapper/bin/Release`. Sm4shCommand's own build and package are unchanged.

To package it:

    python3 tools/MovesetMapper/package.py BIN_DIR MovesetMapper-0.3.0.zip

The zip holds MovesetMapper.exe and its config; SM4SHCommand.exe, SALT.dll and FastColoredTextBox.dll (the Sm4shCommand
code it uses); AnimNames.txt and ModAnimNames.txt; the licences; and this README. It doesn't include Sm4shCommand's editor
files.

## Tests

- `python3 tools/moveset_mapper_fixtures.py FX` writes the made-up test files (no game data). They are:
  - a Blender-style binary FBX 7400 rig with UE4 names and three takes, and the same rig as FBX 7500;
  - an ASCII FBX with a Mixamo rig, pre-rotations and a ZXY bone;
  - a folder with one clip per file (linear, constant and cubic keys);
  - a skinned, textured model (`skinned/`): blended weights, quads and a concave pentagon, a texture and a missing
    one, a rigid mesh on a bone; its skeleton-only animation; a companion `wave@prop_rig.fbx` with its sidecar JSON and the
    prop model it drives; two rate sets in that sidecar (rates, hits, a sphere, a capsule and a box hitbox);
  - a small base fighter (model.vbn, a two-quad model.nud and model.nut, motion packs with one animated motion, game.bin);
  - `expected.json`, which holds the generator's own values.
- `mapper_test.cs` holds the C# tests. Build it next to the exe:

      csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll
          -r:<mono 4.5>/{mscorlib,System,System.Core,System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs

  Then run `mono MapperTest.exe FX`. Add `gui=PICTURES` to also drive the window under
  `xvfb-run -a -s "-screen 0 1600x1000x24"` and take a screenshot of each tab and of the 3D preview (front, side, three
  views, the 2D fallback); the folder buttons go through the folder dialog's fallback there. (Xvfb's default 8-bit screen
  makes the screenshot fail with BadMatch.) Without `gui=` the run checks:
  - the FBX reader against `expected.json`;
  - malformed files;
  - the base fighter's slots and groups;
  - the bone suggestions;
  - the mapping file: save, open, save again gives the same text; relative paths; unknown fields kept;
  - the bone map;
  - the 3D preview: the meshes read (normals, UVs, materials), n-gon triangulation, the CPU skin of the fixture at rest and
    on a posed frame against the generator's values, textures (found, missing: flat colour), the model picked for a
    skeleton-only clip, the companion file and its visible frames, the model fields saved and read back, the base model
    skinned by its motion, the mapped view, a drawn frame;
  - the folder dialog's choice (Explorer on Windows Vista or later under .NET, the tree elsewhere);
  - timing: the worked examples of docs/moveset-mapper.md "Timing" (14 and 12 game frames, every sampled frame, a fixed
    length, the hold, the base's length, two clips at different fps joined), bad rate rows; the rate data (read, auto-fill,
    trim shift, the joined offset, the other set, a user's edit kept, a removed row, Fill, none / manual, a clip without
    data); hitboxes where the generator puts them on three frames; rates saved and read back, an older file as rate 1.

  With `gui=` it also checks the rate list (filled on adding a clip, Add at playhead, Change, Remove, Rates from, Fill),
  the timeline's drawing data (segments, markers, a tick a game frame, hit bars, the readout), the speed choices, the frame
  buttons and keys, play / loop / stop in game frames, and the hitboxes checkbox.

  `mono MapperTest.exe dump FILE.fbx` prints the reader's view of a file; `skin MODEL.fbx [ANIM.fbx FRAME]` the skinned
  points; `render OUT.png MODEL.fbx [ANIM.fbx] [frames=..] [yaw=..] [extra=..]` a contact sheet drawn by the preview's code;
  `shot OUTDIR FIGHTER CLIP.fbx [extra=..] [slot=..] [frames=..]` (under Xvfb, frames in game frames) the window with a fighter
  and a clip of your own; `hitboxes ANIM.fbx FRAME...` the rate data's live hitboxes as JSON. Use these on converted game
  files locally; don't commit their output.
- `python3 tools/moveset_mapper_test.py` tests the checker. It covers the FBX facts, the repo's other FBX readers (anim_import,
  fbx_anim) on the same files, and good and broken mapping files. With `MOVESET_MAPPER_BIN=<the bin folder>` it also checks
  the C# reader against anim_import: every model's local matrix at sampled frames, the clips and the rig signature. It
  checks the C# skinning against `tools/fbx_preview.py` (`MOVESET_MAPPER_SKIN_CHECK=MODEL.fbx:ANIM.fbx:FRAME[,...]` adds
  files of your own), the hitboxes against `fbx_preview.hitbox_world` (`MOVESET_MAPPER_HITBOX_CHECK=ANIM.fbx:F[:F...][,...]`
  adds files of your own), and the mapping files that the C# tests write. Without the bin it checks the rate rows'
  validation and the summary's game-frame lengths (`slot_timing`, the same model as the C#).

## Code

| Folder | What |
|---|---|
| `Fbx/FbxDocument.cs` | the FBX node tree: binary 7.x (32- and 64-bit records, zlib arrays) and ASCII 7.x |
| `Fbx/FbxScene.cs` | models, bones, the rest pose and every take as a clip: the curves (constant, linear, cubic, TCB with Kochanek-Bartels tangents) and the FBX transform chain (pre / post rotation, pivots, rotation order); one scene's clip posing another's models by bone name (`ModelWorldsFrom`) |
| `Fbx/FbxGeometry.cs` | meshes: points, polygons (n-gons ear-clipped), normals and UVs (every mapping / reference mode), materials and their textures, skin clusters (Blender's and the FBX SDK's Transform conventions, the BindPose, geometric offsets) and the CPU skin |
| `Core/Preview.cs`, `Core/Renderer.cs` | the 3D preview's scenes: the source model posed and skinned, the base model (Sm4shCommand's `Viewer.NudModel` / `Nut` / `Skeleton`, skinned as its Hitbox Viewer does), and the software renderer (z-buffer, Gouraud shading, textures, alpha test, skeleton overlay, ground grid) |
| `Core/Timing.cs` | game frames: a slot's timing from its clips' fps, the rate rows, the length and the hold (`SlotTiming`); the sidecar's rate sets, hits, cancels and hitboxes (`RateSet`, `HitboxData`) |
| `Core/Retarget.cs` | the mapped view: a clip's bone rotations on the base skeleton through the bone map |
| `Core/` (others) | the mapping and bone map files (`Mapping.cs`, `Json.cs`), the base fighter (`BaseFighter.cs`, through Sm4shCommand's `Viewer.Skeleton` / `Pac` / `Omo` / `FighterAssets` parts and `ScriptFileSet`), the slot groups, the bone matcher, the project (models, companion files, sidecars) |
| `Gui/` | the window and its three pages; `PreviewPanel.cs` / `ModelView.cs` the 3D preview; `FolderPicker.cs` the Explorer folder dialog; `Controls.cs` the timeline and the 2D pose preview |

Stage 2 hooks:
- `FbxScene.BoneWorlds(clip, frame)`, `BaseFighter.World(slot, frame)` and `Retarget.Mapped` give the poses a retargeted preview needs;
  skinning the source model onto the base skeleton is the next step from the mapped view.
- `MovesetPage.UpdatePreview` fills the 3D views; hitboxes would be drawn into an `RScene`.
- A slot's `marks` are already read, kept and checked (`SlotEntry.Marks`).
