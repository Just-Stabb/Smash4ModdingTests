# Moveset Mapper

The Moveset Mapper describes a fighter port from any game exactly. You choose the base Smash 4 fighter and the source
animations (FBX), map the source rig's bones to the base's, and say which clip (and which frames of it) goes in every motion
slot. It saves a mapping file that Claude builds the port from. The design, the stages and the mapping file's fields are in
`docs/moveset-mapper.md`.

**Version:** 0.1.0 (stage 1: the FBX reader, the project, the skeleton map, the slot list with trimming, save / load). The
retargeted preview with hitboxes (stage 2) and the specials / stats / effects pickers (stage 3) aren't in yet.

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
     frame counts and the skeleton.
2. **Skeleton map.**
   - Every source bone is mapped to a base bone, kept as an extra bone, or dropped.
   - The Mapper suggests a choice for every bone, first by name (UE4, Mixamo, Blender, Biped, `L_` / `_l` / `.L` / `Left`
     forms), then by position: a bone under a mapped bone takes the base bone that lies the same way (a weapon bone under the
     hand becomes HaveN).
   - Colours: undecided rows are red, extra bones blue, dropped bones grey.
   - "Auto-suggest (keep my choices)" redoes the rest. "Save the bone map as..." keeps the map for the next fighter on the
     same rig.
   - The preview draws both skeletons from the front with the selected bone marked.
3. **Moveset.**
   - Every motion slot of the base is listed. The groups are ground attacks, smashes, aerials, specials, throws, movement,
     damage, taunts / entry / wins, and other. Each slot shows its script name, a plain name and its frame count; undecided
     slots are red.
   - For each slot, choose "Keep the base animation" or "From source clips". Add one or more clips; they are joined in
     order. Trim each clip on the timeline: drag the blue handles, or type First / Last (the last frame is included).
   - Set the length (the source's own, matched to the base motion, or a number of frames), the facing turn, the hip height
     and how many extra frames the last frame is held.
   - Write anything that isn't an animation in Notes (charging, holding, command grabs, multi-part specials).
   - "New slot..." adds a move the base doesn't have (`D00SpecialNHold`). "Keep base for undecided" settles every
     undecided slot at once.
   - The preview shows the clip's frame at the timeline's position beside the base motion at the same point (front or side
     view).
4. **File > Save** writes `NAME.mapping.json` and `NAME.bonemap.json`. **Tools > Check** lists the problems the app can see.
   `python3 tools/moveset_mapper.py NAME.mapping.json` checks the file fully and prints the question list. Send the two
   files and the FBX files.

## Build

On Windows, open `MovesetMapper.sln` in Visual Studio (.NET Framework 4.0 or later). It builds SALT and SM4SHCommand from
`../Sm4shCommand` first.

On Linux, use Mono's `xbuild` with Microsoft's C# compiler (Roslyn, from the .NET SDK), as for Sm4shCommand:

    tools/MovesetMapper/build.sh WORK [path/to/csc.dll]

This builds on a copy in `WORK` (with Sm4shCommand's two case links) and leaves the exe in
`WORK/tools/MovesetMapper/MovesetMapper/bin/Release`. Sm4shCommand's own build and package are unchanged.

To package it:

    python3 tools/MovesetMapper/package.py BIN_DIR MovesetMapper-0.1.0.zip

The zip holds MovesetMapper.exe and its config; SM4SHCommand.exe, SALT.dll and FastColoredTextBox.dll (the Sm4shCommand
code it uses); AnimNames.txt and ModAnimNames.txt; the licences; and this README. It doesn't include Sm4shCommand's editor
files.

## Tests

- `python3 tools/moveset_mapper_fixtures.py FX` writes the made-up test files (no game data). They are:
  - a Blender-style binary FBX 7400 rig with UE4 names and three takes, and the same rig as FBX 7500;
  - an ASCII FBX with a Mixamo rig, pre-rotations and a ZXY bone;
  - a folder with one clip per file (linear, constant and cubic keys);
  - a small base fighter (model.vbn, motion packs, game.bin);
  - `expected.json`, which holds the generator's own values.
- `mapper_test.cs` holds the C# tests. Build it next to the exe:

      csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll
          -r:<mono 4.5>/{mscorlib,System,System.Core,System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs

  Then run `mono MapperTest.exe FX`. Add `gui=PICTURES` to also drive the window under
  `xvfb-run -a -s "-screen 0 1600x1000x24"` and take a screenshot of each tab (Xvfb's default 8-bit screen makes the
  screenshot fail with BadMatch). Without `gui=` the run checks:
  - the FBX reader against `expected.json`;
  - malformed files;
  - the base fighter's slots and groups;
  - the bone suggestions;
  - the mapping file: save, open, save again gives the same text; relative paths; unknown fields kept;
  - the bone map.

  `mono MapperTest.exe dump FILE.fbx` prints the reader's view of a file.
- `python3 tools/moveset_mapper_test.py` tests the checker. It covers the FBX facts, the repo's other FBX readers (anim_import,
  fbx_anim) on the same files, and good and broken mapping files. With `MOVESET_MAPPER_BIN=<the bin folder>` it also checks
  the C# reader against anim_import: every model's local matrix at sampled frames, the clips and the rig signature. It also
  checks the mapping files that the C# tests write.

## Code

| Folder | What |
|---|---|
| `Fbx/FbxDocument.cs` | the FBX node tree: binary 7.x (32- and 64-bit records, zlib arrays) and ASCII 7.x |
| `Fbx/FbxScene.cs` | models, bones, the rest pose and every take as a clip: the curves (constant, linear, cubic, TCB with Kochanek-Bartels tangents) and the FBX transform chain (pre / post rotation, pivots, rotation order) |
| `Core/` | the mapping and bone map files (`Mapping.cs`, `Json.cs`), the base fighter (`BaseFighter.cs`, through Sm4shCommand's `Viewer.Skeleton` / `Pac` / `Omo` and `ScriptFileSet`), the slot groups, the bone matcher, the project |
| `Gui/` | the window and its three pages; `Controls.cs` holds the timeline and the 2D pose preview |

Stage 2 hooks:
- `FbxScene.BoneWorlds(clip, frame)` and `BaseFighter.MotionPositions(slot, frame)` give the poses a retargeted preview needs.
- `MovesetPage.UpdatePreview` is where the viewer goes.
- A slot's `marks` are already read, kept and checked (`SlotEntry.Marks`).
