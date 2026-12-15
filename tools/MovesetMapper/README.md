# Moveset Mapper

The Moveset Mapper describes a fighter port from any game exactly. You choose the base Smash 4 fighter and the source
animations (FBX), map the source rig's bones to the base's, and say which clip (and which frames of it) goes in every motion
slot. It saves a mapping file that Claude builds the port from. The design, the stages and the mapping file's fields are in
`docs/moveset-mapper.md`.

**Version:** 0.5.2 (stage 1: the FBX reader, the project, the skeleton map, the slot list with trimming, save / load; a 3D
preview of the source model and the base fighter's model, skinned and textured; 0.3.0: playback in Smash game frames at
1/8x - 2x, motion rate changes partway through a slot, filled from a clip's rate data, and that data's hitboxes in the
preview; 0.3.1: the base fighter's own hitboxes from its game script, the clip and the base fighter on their own speeds,
a streamlined moveset page, and play that loops for good; 0.4.0: real frames counted as Sm4shCommand counts them (frame
boxes to type either number), the base fighter's effects, and Sm4shCommand's pieces: its script list, the Hitbox
Viewer's lists and the base's scripts, read only; 0.5.0: a friendly window, with a step-by-step start, a gallery of
playing clip previews, suggested moves from rules files with a reason and how sure each is, a review screen, undo for
every change and "Export mapping for Claude"; the 0.4 pages behind "Advanced editing"; 0.5.1: slot parts, a Stand's
side of a move played with your character's (its clip of the same PRM entry, its rates and hitboxes) or a move borrowed from
another Smash 4 fighter onto the Stand's skeleton with that fighter's hitboxes, set up from the review and the skeleton
map's "Map for:", clips used whole, held or looped, Stand Rush windows on the strip; 0.5.2: move sets as two forms of one
fighter, the moves they share shown as "Same as Stand off" and built once, a part's clip paired by a map of PRM entries or
names, a pick's own parts). The retargeted model (stage 2) and the specials / stats / effects
pickers (stage 3) aren't in yet. It stays a planning tool: it never writes a script; the mapping file is what it saves.

It is its own app with its own package. It is built on Sm4shCommand's code (`tools/Sm4shCommand`: SALT and SM4SHCommand, by
project reference): the base fighter's model.vbn, motion packs, `.omo` animations and script names are read the way Sm4shCommand
reads them. Slots are named as Sm4shCommand names their scripts (`AnimNames.txt`, `ModAnimNames.txt`). The base fighter's
hitboxes come from its scripts run by Sm4shCommand's Hitbox Viewer engine (`ViewerScripts`, `HitboxRunner`), with
Sm4shCommand's command definitions (`Events.cfg`, shipped next to the exe).

## Run

You need .NET Framework 4 (built into Windows 10 and 11). Extract the zip and run `MovesetMapper.exe`. To open a mapping file,
pass it on the command line or drag it onto the exe. Windows may warn that the exe is from an unknown publisher ("More info" >
"Run anyway"). If the zip was downloaded, right-click it > Properties > Unblock before extracting. Errors are written to
`MovesetMapper_errors.log` next to the exe.

## Use

The window opens on four tabs, made to be used in order (docs/moveset-mapper.md "The friendly GUI"):

- **Start:** four steps. (1) Choose your clips' folder (the converter's character folder or its `anims` folder; the model
  is found next to them). (2) Choose the Smash 4 fighter (`fighter/NAME`). (3) Check the skeleton: the main bones and their
  matches; "Match again", or "Fix by hand (Advanced)". (4) "Suggest moves for me": every Smash 4 move gets a clip, with a
  reason and how sure it is (Very likely / Maybe / Unsure), or keeps the Smash 4 move when nothing fits. The suggestions
  come from a rules file in `rules/` next to the exe, picked by your clips' names (`asbr.json`: JoJo's ASBR clips from
  `tools/xfbin_to_fbx.py`), with a character's override file on top when one fits (`asbr_4fgm01.json`: Yuya's Stand-off
  moves from the user's plan, the moves not chosen yet left to you, and a Stand-on move set drawn from the clips whose
  PRM entry is a Stand-mode one, its basics his own clips with Highway Star's Stand-mode ones, the rest the same as
  Stand off's); docs/moveset-mapper.md "Auto-mapping rules" says how to write
  one for another game or character.
- **Clips:** every clip as a card with your model in it. The card under the mouse and the selected one play; "Play every
  card" plays them all. Find, the kind filter and "Only clips not used yet" narrow them. Click a card to see it big (with
  its hitboxes and a frame strip). Drag a card onto a move in the list on the left, or pick a move and press "Use this
  clip for ...".
- **Review:** one row per move: the Smash 4 move's picture next to your clip's, what was suggested, how sure and why.
  The selected move plays both side by side in step. **Accept** (A), **Pick another...** (P: the gallery opens for that
  move), **Keep Smash 4 move** (K), **Skip for now** (S); "Accept all very likely" takes every high-confidence suggestion
  at once. A move the rules leave to you (a character's override file, e.g. Yuya's forward tilt, up smash, up and back
  air) says "You choose": no clip is suggested and "Accept all" leaves it. "Show" lists the suggestions to check, the moves with no match
  or left to you, every move, the decided ones, the attacks and
  specials, or the skipped ones.
- **Progress:** how far along it is, by group, and **Export mapping for Claude**: `NAME.mapping.json`, `NAME.bonemap.json`
  and `NAME.summary.txt` (a short readable list of every move and how it was decided). Send those and the FBX files.

**Move sets (stances):** a fighter whose moves change with a stance (Yuya's Stand off / Stand on) has a move set per
stance. When the rules give sets, or after Edit > "Add a move set (a stance)...", a **Moves for:** box on the menu row
switches between them; Clips, Review, Progress and the Advanced pages then work on that set alone (its own decisions,
review and counts). Edit > "Rename this move set..." / "Remove this move set". The mapping keeps the other sets in its
optional `sets` list; a fighter without sets shows no box and works as before.

**Two forms (v0.5.2):** when the sets are two forms of one fighter (Yuya's Stand on and Stand off share his hurt, throws,
taunts, ledge and getup moves), the rules make the shared moves "the same as Stand off" (`inherit`): they show as
**Same as Stand off** (teal) in the review, the gallery's move list and Progress, play Stand off's clip, count as decided,
and are built once (the mapping's `"use": "inherit", "inherit": "main"`). Pick another clip or keep the Smash 4 move to
give one its own; **✔ Same as Stand off** puts it back. Review's "Show" lists them ("The same as another move set"). A
move left to you can show the other form's clip for now (`for_now`), with this form's part. In Yuya's rules:

```json
"parts": [{"id": "stand", "label": "Highway Star", "clips": "^4hws01_", "folder": "../../4hws01/anims",
           "pair_entry": [["^PL_ANM_(BAS|GRD)_(.*)$", "PL_ANM_$1_S_$2"]], "pair": [["^(bas|grd)_(.*)$", "$1_s_$2"]]}],
"pick": [{"slots": "SpecialHi", "clip": "spa_04", "entry": "PL_ANM_SPA_04", "parts": ["stand"], "why": "..."}],
"sets": [{"id": "stand_on", "label": "Stand on", "inherit": "main", "parts": ["stand"],
          "pick": [{"slots": "Fall", "clip": "bas_jump_lp", "confidence": 0.85, "why": "..."}],
          "choose": [{"slots": "^(Wait.*|Walk.*|Jump.*|Fall.*|Guard.*)$", "for_now": "main", "why": "..."}]}]
```

Stand on's fall is Yuya's `bas_jump_lp` (`PL_ANM_BAS_FALL`) with Highway Star's `bas_s_jump_lp`, paired by its entry
`PL_ANM_BAS_S_FALL` (`pair_entry`); his guard loop `grd_s_nut_lp` has no entry and is paired by name (`pair`). The
Stand-off up special alone carries Highway Star (the pick's `parts`). `inherit_slots` (a regular expression on the script
name) limits what a set shares.

Every change can be undone: Edit > Undo / Redo, Ctrl+Z / Ctrl+Y, or the Undo / Redo buttons on the menu row. Hover over a
button for what it does.

**Advanced editing** (View, or the button on the menu row) adds the 0.4 pages, where every detail is set: trims, motion
rates, length, hold, facing and height, notes, the base's scripts, hitboxes and effects. They work as before:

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
3. **Moveset.** The page has the slot list on the left and, for the selected slot, its name and "Use:" (undecided, the base's
   animation, source clips) over the preview, which takes most of the page; the timeline and the result line under it;
   and the editors in tabs: **Clip**, **Motion rate**, **Base fighter**, **Output** and **Notes**, then Sm4shCommand's
   **Hitboxes**, **Effects**, **Game**, **Effect**, **Sound** and **Expression**. Hover over a control for what it does.
   - **Real frames.** Every frame number is shown as Sm4shCommand shows it: the *real frame* is the in-game frame at 60 a
     second, counted from 1 (FRAME(n) and the Hitbox Viewer's "frame" count it so); the *animation frame* is the clip's own
     frame ("clip", First / Last's numbering) or the base's motion frame + 1 ("anim", the Hitbox Viewer's). Both come from
     Sm4shCommand's arithmetic (its `HitboxRunner`): the frame shown starts at 0 and steps each real frame by the frame
     speed (the clip's fps / 60 x its rate row; the base's `Set_Frame_Duration` / `Set_Frame_Speed`), a rate change taking
     effect on the step after the frame reaches its row, even in mid-frame; the run ends on the real frame that reaches
     the last frame (docs/moveset-mapper.md "Timing").
   - Every motion slot of the base is listed, as Sm4shCommand's script tree lists them ("List: Sm4shCommand", the default):
     **ACMD** with the body scripts by animation ID (`motion.mtable`'s order: "0xB - AttackS3S"), the ones it doesn't list
     after them ("[unlisted] ..."), each other motion folder after it, and the new slots. "List: groups" groups them by move
     kind instead (ground attacks, smashes, aerials, specials, throws, movement, damage, taunts / entry / wins, other).
     Each slot shows its script name, a plain name and its frame count; undecided slots are red. "Find" (it finds the
     animation ID too) and "undecided only" filter the list. **Slots** (under the list): "New slot..." adds a move the base
     doesn't have (`D00SpecialNHold`), "Remove this new slot", and "Keep the base for every undecided slot".
   - **Clip** tab: pick a clip and "Add" it; several are joined in order ("Up", "Down", "Remove"). Trim the selected one on
     the timeline (drag the blue handles) or with First / Last (the last frame is included).
   - **Motion rate** tab (like ASBR's `ME_ANM_SPEED_SET`; the clip's, saved in the mapping): rows "from source frame F:
     rate R". From frame F on, the clips play R times as fast (2 = twice as fast). F counts as First / Last do; with
     several clips it goes on across the joined clips. "Add at playhead" adds a row at the source frame the preview shows
     (at the rate box's value); select a row to edit it in the boxes ("Change"), or "Remove" it. A fixed length keeps the
     rates' shape and scales every rate by one factor to fit it. **Rate data:** when a clip's sidecar `ANIM.json` has
     `rate_sets` (`tools/xfbin_to_fbx.py --prm`), adding the clip to a slot with no rates fills them ("from FILE" in the
     list), trimmed to the piece. "Rates from:" picks another entry that plays the clip, or "none / manual". Edited rows are
     yours and never overwritten; "Fill from the clip's data" applies the data again on purpose. "Real frame" is the real
     frame each row starts on.
   - **Base fighter** tab: the slot's base motion, its game script's run (its real frames), the real frames its hitboxes
     are live on and its effects. The base's own motion rate is its script's (`Set_Frame_Duration` and the like): read, not
     edited.
   - **Hitboxes** tab: the base's hitboxes on the frame shown, as the Hitbox Viewer lists them (ID, Damage, Angle, KBG,
     WBKB, BKB, Size, Bone, Hitlag, SDI, Shield, Effect, Extras, Command, Outcome; each row tinted with its colour); the
     picked one is drawn picked (more solid, a thicker outline) and its every property is listed on the right, as the
     viewer's details give them (the command's parameters with their notes).
   - **Effects** tab: the base's effects on the frame shown (id, name, bone, offset, rotation, size, colour, kind, the real
     frames it is on and how long it lasts, the command); the picked one is drawn picked. Sword trails are listed too.
   - **Game**, **Effect**, **Sound**, **Expression** tabs: the base slot's scripts in Sm4shCommand's own text and colours,
     read only, the commands the frame shown has reached marked (the block from the last FRAME / WAIT that has fired).
     Click a line to go to its frame. On Windows this is Sm4shCommand's own editor (its tooltips too); where that editor
     can't be made (Mono) the same text is drawn in its colours.
   - **Output** tab: the length (the source's own, matched to the base motion, or a number of game frames), how many extra
     game frames the last frame is held, the facing turn and the hip height. The result line (under the timeline) gives
     the slot's game frames and how they come about.
   - **Notes** tab: anything that isn't an animation (charging, holding, command grabs, multi-part specials).
   - **The timeline** shows the selected clip's frames: the rate segments shaded (orange faster, blue slower), each labelled
     with its rate and the real frame it starts on ("x1.5 from f8"), a marker at each change, a tick for every real frame
     (dense where the motion is slow) with every few numbered (purple), the clip's hit frames from its data (red bars,
     "f4-10": real frames), the base fighter's hit frames (blue, "base f5-7") and its effects (violet, the effect's name and
     real frames) at the same point of the slot, cancel frames (green ticks), the playhead at the clip frame shown, and
     "frame r / n | clip frame x | rate". Hover over it for a clip frame's real frames. With no clip it runs over the base's
     real frames.
   - **The preview**: the clip ("clip") beside the base fighter ("base fighter"), each with its own **speed** (1/8x, 1/4x,
     1/2x, 1x, 2x: viewing only, never saved in the mapping) and its own **hitboxes** box above its view. The clip side plays
     the slot in game frames (60 a second): every clip, with its rates, the source model posed at the source frame the game
     frame samples (between keys when the clip is slower than 60 fps; with its extra models). The base side plays the base
     fighter's model (its `model.nud` and `model.nut`, skinned to its own motion, as Sm4shCommand's Hitbox Viewer draws
     it) on its own clock over its own game frames (its script's: `Set_Frame_Duration` slows it as in the game), so
     changing the clip's rates, length or speed never changes the base's, and the other way round. "link base to clip"
     (off by default) puts the base back at the clip's point of the slot and speed. "source | base | mapped" adds a third
     view: the clip moved onto the base's skeleton through the bone map (the skeleton only; unmapped bones dim; at the
     clip's speed). Drag to turn the view, right-drag to move it, the wheel zooms, double-click fits it again; Front, Side
     (the game's view) and Reset set every view. "skeleton" draws the bones over the models. Play runs both sides,
     looping ("loop") or stopping at the end; `|<` `<` `>` `>|` (and Home, Left, Right, End on the timeline) step each side
     one game frame. Clicking the timeline shows the first game frame of that source frame.
   - **The frame bars** (under each view, as the Hitbox Viewer's): "<", the slider, ">" (Left / Right on the slider: one
     frame), the real frame "of n", and the animation frame it shows ("clip" on the clip's side, "anim" on the base's).
     Type either number (Enter) to go there: a typed clip frame or anim goes to the first real frame that reaches it (one
     passed in mid-step shows the frame just past it, as in the game).
   - **Effects:** the base fighter's "effects" (on by default) marks its effects as the Hitbox Viewer does: each effect call
     of its scripts (`EFFECT`, `EFFECT_FOLLOW`, `LANDING_EFFECT` and the rest, with `LAST_EFFECT_SET_COLOR` / `_ALPHA` /
     `_SCALE`, `EFFECT_OFF_KIND`, `EFFECT_DETACH_KIND`...) at its bone + offset, turned as the call says (its axes drawn),
     sized by its size, labelled with its id and name (the fighter's `.ptcl` names, Sm4shCommand's common effect names),
     in its colour; a one-shot is dashed and stays where it started. Sword trails (`Sword_Glow`, `AFTER_IMAGE...`) are an
     amber band. How long they last is the viewer's rule: a following effect until it is turned off; a one-shot for its
     particles' life read from its `.ptcl`, on until turned off when the bank is found but the set has no end, else 20
     frames (the Effects tab says which). The mapped view's "effects" puts the base's effects on the mapped skeleton at
     the same point of the slot. The clip's "effects" box stays greyed: ASBR's motion PRM has no effect calls (its effects
     are particle / trail chunks of the animation files, not read). Markers only, no particles.
   - **Hitboxes:** the clip's "hitboxes" (on by default) draws its rate data's hitboxes, live on their frames, as
     translucent boxes in the clip view and on the mapped skeleton; their tooltip lists what the data isn't sure of. The base
     fighter's "hitboxes" (on by default) draws its own hitboxes: its game script (with the effect, sound and expression
     scripts of the same name, as the viewer runs them) run by Sm4shCommand's Hitbox Viewer engine with its defaults (If
     conditions true, frame speed on): `Hitbox` / `Special_Hitbox` / `Extended_Hitbox` (a capsule) and the rest, removals,
     size changes, FRAME / WAIT timing and frame speed changes, grab boxes; each at its bone (the script's bone id, through
     `model.jtb`) and offset, in the viewer's colours (by id; grab boxes purple, windboxes white), labelled with its id. The
     view's notes say when the base is intangible, invincible or has super armor.
   - "2D skeletons" shows the old stick figures. The 3D views are drawn by the Mapper itself (a software renderer like the
     Hitbox Viewer's), so they need no OpenGL or graphics driver. If drawing fails, the preview says why and shows the 2D
     skeletons.
4. **File > Save** writes `NAME.mapping.json` and `NAME.bonemap.json`. **Tools > Check** lists the problems the app can see.
   `python3 tools/moveset_mapper.py NAME.mapping.json` checks the file fully and prints the question list. Send the two
   files and the FBX files.

Every folder button (the fighter folder, the motion and scripts folders, "Add a folder...") opens Windows' Explorer-style
folder dialog, with an address bar a path can be pasted into, starting in the folder the box holds. Where that dialog can't be
made (Mono, Linux), it falls back to the folder tree. **The Explorer dialog is unconfirmed until it runs on Windows:** it is
built and its fallback is tested, but it has only run under Mono here. **Also unconfirmed on Windows (v0.4.0):** the script
tabs' Sm4shCommand editor (FastColoredTextBox can't be made under Mono, so only its stand-in has run here; on Windows the
editor itself is used, read only, its link tooltips replaced so they don't need Sm4shCommand's window), the frame bars'
slider and boxes under Windows' own controls and DPI scaling, and the grids' fonts. **Also unconfirmed on Windows
(v0.5.0):** drag and drop from the gallery onto the moves list (tested here through its handlers and Mono's drag events,
not a real mouse drag under Windows), the flat coloured buttons' look under Windows' visual styles, the Undo / Redo /
Advanced buttons on the menu row, the gallery's smoothness on the Windows timer (15.6 ms ticks) and at DPI scaling above
100%, Ctrl+Z inside a text box (it undoes the app's last change, not the typing), and the start page's loading bar (it
redraws between files with `Application.DoEvents`).

## Build

On Windows, open `MovesetMapper.sln` in Visual Studio (.NET Framework 4.0 or later). It builds SALT and SM4SHCommand from
`../Sm4shCommand` first.

On Linux, use Mono's `xbuild` with Microsoft's C# compiler (Roslyn, from the .NET SDK), as for Sm4shCommand:

    tools/MovesetMapper/build.sh WORK [path/to/csc.dll]

This builds on a copy in `WORK` (with Sm4shCommand's two case links) and leaves the exe in
`WORK/tools/MovesetMapper/MovesetMapper/bin/Release`. Sm4shCommand's own build and package are unchanged.

To package it:

    python3 tools/MovesetMapper/package.py BIN_DIR MovesetMapper-0.5.2.zip

The zip holds MovesetMapper.exe and its config; SM4SHCommand.exe, SALT.dll and FastColoredTextBox.dll (the Sm4shCommand
code it uses); AnimNames.txt and ModAnimNames.txt; Events.cfg (Sm4shCommand's command definitions, for the base's
scripts); the Tooltips folder; the auto-map's rules (`rules/*.json`, from `tools/MovesetMapper/rules`); the licences; and
this README. It doesn't include Sm4shCommand's other editor files.

## Tests

- `python3 tools/moveset_mapper_fixtures.py FX` writes the made-up test files (no game data). They are:
  - a Blender-style binary FBX 7400 rig with UE4 names and three takes, and the same rig as FBX 7500;
  - an ASCII FBX with a Mixamo rig, pre-rotations and a ZXY bone;
  - a folder with one clip per file (linear, constant and cubic keys);
  - a skinned, textured model (`skinned/`): blended weights, quads and a concave pentagon, a texture and a missing
    one, a rigid mesh on a bone; its skeleton-only animation; a companion `wave@prop_rig.fbx` with its sidecar JSON and the
    prop model it drives; two rate sets in that sidecar (rates, hits, a sphere, a capsule and a box hitbox);
  - a small base fighter (model.vbn, a two-quad model.nud and model.nut, motion packs with one animated motion, game.bin
    with hitboxes: AttackS3S a sphere on the hand and a capsule along the turning arm on frames 5-7, a grab box on 12-13;
    AttackS4S at half speed (`Set_Frame_Duration 2`) with a hitbox on TransN; AttackAirN at `Set_Frame_Speed` 2 then 1;
    effect.bin with AttackS3S's effects: a following effect coloured by `LAST_EFFECT_SET_COLOR` and turned off by
    `EFFECT_OFF_KIND`, a one-shot, a sword trail; motion.mtable, the animation IDs, with one script left out);
  - (v0.5.0) `asbr_like/`: made-up clips named as ASBR's are (`9abc01_atk_5l`, `..._bas_jojo_01_st` / `_lp` / `_ed`,
    throws, specials, damage, a face to skip ...) with sidecars whose hit frames and hitbox heights tell some apart, and
    the model; `expected.json`'s `automap` holds the suggestions the rules must give for the base fighter's slots and
    for the usual Smash slots;
  - (v0.5.1) `stand_like/`: a character with a Stand: its clips (`9abc01_atk_s_5l`, `atk_s_8l` with two PRM entries,
    `spa_05` with a Stand Rush window), the Stand's own clips with hitboxes (`stand/anims/9xyz01_*`, the skinned model
    beside it) and `rules/` (asbr.json and an override with a "Stand on" set carrying the part, picks by entry, a held
    pose with a move borrowed from testbase);
  - (v0.5.2) `stand_forms/`: one fighter's two forms: its clips (`9def01_bas_nut`, `bas_jump_lp` as `PL_ANM_BAS_FALL`,
    `grd_nut_lp`, `spa_04` ...), the Stand's (`stand/anims/9uvw01_*`: Stand-mode basics with entries of their own,
    `PL_ANM_BAS_S_X`, or none, `bas_s_fall` and `bas_s_jump_lp` telling the entry map from the name map) and `rules/` (a
    part with `pair_entry` / `pair`, a main-set pick with its own parts, Stand on inheriting from main with `for_now`
    choices, Half inheriting only its damage moves from Stand on);
  - `expected.json`, which holds the generator's own values.
- `mapper_test.cs` holds the C# tests. Build it next to the exe:

      csc -out:MapperTest.exe -r:MovesetMapper.exe -r:SM4SHCommand.exe -r:SALT.dll -r:FastColoredTextBox.dll
          -r:<mono 4.5>/{mscorlib,System,System.Core,System.Drawing,System.Windows.Forms}.dll -nostdlib mapper_test.cs

  Then run `mono MapperTest.exe FX`. Add `gui=PICTURES` to also drive the window under
  `xvfb-run -a -s "-screen 0 1600x1000x24"` and take a screenshot of each tab and of the 3D preview (front, side, three
  views, the 2D fallback); the folder buttons go through the folder dialog's fallback there. (Xvfb's default 8-bit screen
  makes the screenshot fail with BadMatch.) Without `gui=` the run checks:
  - the FBX reader against `expected.json`;
  - malformed files;
  - the base fighter's slots and groups; its hitboxes: the live set on every game frame and the hit frames against the
    generator's, every game frame against Sm4shCommand's `HitboxRunner` run directly as its Hitbox Viewer runs it, the world
    ends on two frames of the turning arm, the viewer's colours, the half-speed script's frames; its effects (their real
    frames, the following one's place on the turning arm against the generator's, its colour and turn, the one-shot's
    default life, the trail), the FSM 2 then 1 script's anim frame on every real frame and typed anims, the script lines'
    frames, the animation IDs, the hitbox details;
  - the bone suggestions;
  - the mapping file: save, open, save again gives the same text; relative paths; unknown fields kept;
  - the bone map;
  - the 3D preview: the meshes read (normals, UVs, materials), n-gon triangulation, the CPU skin of the fixture at rest and
    on a posed frame against the generator's values, textures (found, missing: flat colour), the model picked for a
    skeleton-only clip, the companion file and its visible frames, the model fields saved and read back, the base model
    skinned by its motion, the mapped view, a drawn frame;
  - the folder dialog's choice (Explorer on Windows Vista or later under .NET, the tree elsewhere);
  - timing: the worked examples of docs/moveset-mapper.md "Timing" (14 and 12 real frames, every sampled frame, each source
    frame's real frame; the same run by Sm4shCommand's `HitboxRunner` with the rates as `Set_Frame_Speed`, frame for frame;
    a rate change in mid-frame; typed frames and back; a fixed length, the hold, the base's length, two clips at different
    fps joined), bad rate rows; the rate data (read, auto-fill,
    trim shift, the joined offset, the other set, a user's edit kept, a removed row, Fill, none / manual, a clip without
    data); hitboxes where the generator puts them on three frames; rates saved and read back, an older file as rate 1;
  - (v0.5.0) the auto-map: the rules folder next to the exe, names and kinds, the rules file picked by `detect`, each
    clip's facts (first hit's real frame, hits, height) from its sidecar, the suggestions and their reasons against
    `expected.json`, keep-the-base, reuse, joined start / loop / end, accept / pick / keep / skip and their `auto` status,
    "accept all high", "suggest again" leaving decided slots alone, the `auto` key saved and read back; the second
    skeleton's bones kept as extra; undo / redo of every kind of change to the start and back, coalesced quick changes;
    a character's override file (its picks, the slots left to the user, reuse of a picked clip, "accept all" leaving
    them, the summary, loaded on top of the file it extends, never alone); move sets: added, named, each with its own
    slots and counts, saved as `sets` and read back, the checker's problems prefixed with the set's name, undo keeping
    the set, the main set not removable, the rules' sets (a set drawing only its own clips, by name or by PRM entry,
    `choose_rest`, the main set's `except`), the summary per set; (v0.5.1) slot parts: the part's folder loaded once,
    its model, its clips' own gallery kind, Stand Rush windows, picks by PRM entry with the Stand's clip of that entry,
    a held pose with a borrowed move left to the user, part clips never suggested alone, Accept (the entry's rates, the
    part kept; a held pose as long as the part), borrowing (refused for a non-fighter folder, the motion by script name,
    bones suggested), the borrowed move's hitboxes on the part's mapped bone (to 0.001), none off its hit frames, a clip
    part's model / purple skeleton / hitbox / note, the summary, the file saved and read back the same, the gallery's
    held / looped clip keeping the part, Keep clearing it, the skeleton map's choices; (v0.5.2) two forms: the part's
    entry and name maps (`PairPart`: the same entry first, then the entry map, then the name map, none), the sets'
    `inherit` / `inherit_slots`, `for_now`, a pick's own parts, the suggestion lines, a chain (Half -> Stand on ->
    main), the inherited slots recorded decided (`use` inherit, accepted), Counts / Inherited, `Resolve`, Accept, suggest
    again (all or not), Check (a loop, a missing set), the summary, the file saved and read back the same;
  - the play clock: four loops of a slot of two trimmed clips with rates and a hold, at every speed, a tick a game frame
    and on the Windows timer's 15.6 ms ticks with late ones, started mid-slot, an hour in, without loop.

  With `gui=` it also checks the rate list (filled on adding a clip, Add at playhead, Change, Remove, Rates from, Fill),
  the timeline's drawing data (segments, markers, a tick a game frame, hit bars, the readout), the speed choices, the frame
  buttons and keys, play / loop / stop in game frames, and the hitboxes checkbox; play through four loops of two trimmed
  clips with rates and a hold at every speed through the page's own tick (every frame, the piece list following, the views
  moving on after each wrap), on 15.6 ms ticks, and on the real timer at 2x and 1x; the base view's hitboxes (its box, the
  viewer's colours, the grab box, the timeline's base row, the Base fighter tab); the clip and the base on their own
  clocks (the clip's rates and speed changed while playing leave the base's frames as its clock says, the base's speed
  leaves the clip's, three loops and more each), "link base to clip"; the layout (every control on the page, the tabs,
  the Slots menu, the preview most of the page at 1600x1000 and 1280x720, nothing cut off); (v0.4.0) the list in
  Sm4shCommand's order (the roots, motion.mtable's order, unlisted, Find by ID, groups), the frame bars (a typed real
  frame, a typed clip frame and anim, the slider and "<"), the real frames on the timeline (segment starts, numbers, the
  hover tip) and the rate list, the base's effects (its view, its box, the mapped view, the timeline's row), the Hitboxes
  tab (the viewer's columns, a picked row drawn picked, its details), the Effects tab (rows, lifetimes, the pick), the
  scripts (the text, the marked block, a clicked line, a missing file). (v0.5.0) The friendly pages: the four tabs and the
  Advanced toggle (the 0.4 tabs come and go, their state kept), the start page's four steps (clips, base, bones,
  suggest), the review (its modes and counter, Accept / Pick another / Keep / Skip with their keys and the next row,
  "Accept all very likely", the base and clip views in step), pick mode in the gallery, the gallery (Find, the kind
  filter, unused only, the card sizes, the cache, a card playing under the mouse, "Play every card", the cache budget),
  a card dropped on a move and undone, the moves list's order, undo / redo back to the start and forward again, the
  progress page, "Export mapping for Claude" (the mapping, its bone map and the summary, and the checker reading it),
  "Edit in detail", every big button on screen at 1280x720, a "You choose" row, the move-set box (a set added, its own
  progress and review, switching back, undone), and New; (v0.5.1) with a Stand: its clips loaded with the character's,
  the review drawing both (caption, purple skeleton, hitbox, loop length), the Stand Rush band, the borrow flow ("Use this
  for now", Borrow..., one undo step, the borrowed move's hitboxes, the held pose's length), the skeleton map for the part
  ("Map for:", its bones, a choice going to the part's map, back to the bone map), Accept keeping the part's bones, the
  gallery's "Use as" (held at the shown frame, not offered without parts), the buttons at 1280x720; (v0.5.2) two forms:
  the Stand-off special with the Stand, the Stand-on basics paired by entry and by name, a `for_now` move, an inherited
  move ("✔ Same as Stand off": status, pill, button, reason, Stand off's clip), Show "The same as another move set" and
  the counter, a move decided in Stand off shown in Stand on, Progress's same-as tile, 1280x720. `only=friendly` (with
  `gui=`) runs just those (`only=parts`: the slot parts' and two forms' checks alone).

  `mono MapperTest.exe automap CLIPS [base=FIGHTER] [rules=FILE] [set=ID] [slots=A,B,...]` prints every suggestion with its
  confidence and reason (as `tools/moveset_automap.py`); `friendly NAME,NAME...` the plain names of script names;
  `friendlyshots CLIPS FIGHTER OUT [size=WxH] [slot=FOLDER/SLOT] [frame=N] [clip=CLIP] [prefix=P] [bones=1]
  [set_slots=SCRIPT@FRAME,...] [borrow=FIGHTER[@FRAME]]` (under Xvfb) screenshots of
  the wizard, gallery, review and progress with your own clips and fighter, 12 gallery frames 0.1 s apart (for a strip
  or GIF), and how long the clips, the base, the auto-map and the gallery's pictures took; for every other move set its
  review and progress, the `set_slots` moves' reviews (a Stand-on move with both characters), and with `borrow` the move
  with a borrowed part borrowing from that fighter (the review before and after, its skeleton map).

  `mono MapperTest.exe dump FILE.fbx` prints the reader's view of a file; `skin MODEL.fbx [ANIM.fbx FRAME]` the skinned
  points; `render OUT.png MODEL.fbx [ANIM.fbx] [frames=..] [yaw=..] [extra=..]` a contact sheet drawn by the preview's code;
  `shot OUTDIR FIGHTER CLIP.fbx [extra=..] [slot=..] [frames=..] [base=same | N]` (under Xvfb, frames in game frames; the base
  on the same game frame, or N) the window with a fighter and a clip of your own; `hitboxes ANIM.fbx FRAME...` the rate data's live hitboxes as JSON. Use these on converted game
  files locally; don't commit their output.
- `python3 tools/moveset_mapper_test.py` tests the checker. It covers the FBX facts, the repo's other FBX readers (anim_import,
  fbx_anim) on the same files, and good and broken mapping files. With `MOVESET_MAPPER_BIN=<the bin folder>` it also checks
  the C# reader against anim_import: every model's local matrix at sampled frames, the clips and the rig signature. It
  checks the C# skinning against `tools/fbx_preview.py` (`MOVESET_MAPPER_SKIN_CHECK=MODEL.fbx:ANIM.fbx:FRAME[,...]` adds
  files of your own), the hitboxes against `fbx_preview.hitbox_world` (`MOVESET_MAPPER_HITBOX_CHECK=ANIM.fbx:F[:F...][,...]`
  adds files of your own), and the mapping files that the C# tests write. Without the bin it checks the rate rows'
  validation and the summary's real-frame lengths (`slot_timing`, the same arithmetic as the C#: the worked example frame by
  frame). (v0.5.0) It also tests `tools/moveset_automap.py` (the Python twin of the auto-map) against the fixtures'
  expected suggestions and reasons, broken rules files, override files and rules' move sets (`--rules`, `--set`), the
  checker's `auto` key (warnings only) and `sets` (errors); with the bin, that the C# and Python engines give the same
  suggestions, word for word (with an override file, and for a move set), and the same plain names, and that the
  checker reads the C# tests' mapping with move sets. (v0.5.1) Slot parts: the fixture override's parts, the part's
  clips and their kind, the Stand-on lines (by entry, held, borrowed), part clips never suggested alone, broken parts in
  a rules file, the checker on a slot's `parts` and the `auto` keys `entry` / `hold_frame` / `parts` / `notes` (errors,
  warnings and questions); with the bin, C# = Python with a Stand (both sets) and the C# mapping with parts checked.
  (v0.5.2) Two forms: the part's maps (`pair_part`: precedence, none), `inherit`, `inherit_slots`, chains and loops,
  `for_now`, a pick's parts, broken rules (templates naming a missing group, pairs that aren't, a pick's unknown part,
  `for_now` at the top, a set inheriting from itself or an unknown set); the checker on `use: "inherit"` (counts,
  `same_as`, `motions` built once, errors for the set itself, an unknown set, a loop, a question for an undecided end);
  with the bin, C# = Python on `stand_forms/` for main, Stand on and Half (testbase's slots and every Smash slot) and the
  C# mapping with two forms checked.

## Code

| Folder | What |
|---|---|
| `Fbx/FbxDocument.cs` | the FBX node tree: binary 7.x (32- and 64-bit records, zlib arrays) and ASCII 7.x |
| `Fbx/FbxScene.cs` | models, bones, the rest pose and every take as a clip: the curves (constant, linear, cubic, TCB with Kochanek-Bartels tangents) and the FBX transform chain (pre / post rotation, pivots, rotation order); one scene's clip posing another's models by bone name (`ModelWorldsFrom`) |
| `Fbx/FbxGeometry.cs` | meshes: points, polygons (n-gons ear-clipped), normals and UVs (every mapping / reference mode), materials and their textures, skin clusters (Blender's and the FBX SDK's Transform conventions, the BindPose, geometric offsets) and the CPU skin |
| `Core/Preview.cs`, `Core/Renderer.cs` | the 3D preview's scenes: the source model posed and skinned, the base model (Sm4shCommand's `Viewer.NudModel` / `Nut` / `Skeleton`, skinned as its Hitbox Viewer does), and the software renderer (z-buffer, Gouraud shading, textures, alpha test, skeleton overlay, ground grid) |
| `Core/Timing.cs` | game frames: a slot's timing from its clips' fps, the rate rows, the length and the hold (`SlotTiming`); the sidecar's rate sets, hits, cancels and hitboxes (`RateSet`, `HitboxData`); the play clock (`PlayClock`: the frame from the time alone, wrapped into the loop) |
| `Core/Retarget.cs` | the mapped view: a clip's bone rotations on the base skeleton through the bone map |
| `Core/` (others) | the mapping (with its move sets) and bone map files (`Mapping.cs`, `Json.cs`), the base fighter (`BaseFighter.cs`, through Sm4shCommand's `Viewer.Skeleton` / `Pac` / `Omo` / `FighterAssets` parts and `ScriptFileSet`; its hitboxes through `ViewerScripts` / `HitboxRunner` and `Viewport`'s colours), the slot groups, the bone matcher, the project (models, companion files, sidecars) |
| `Core/AutoMap.cs` | (v0.5.0) the auto-map: rules files (`MapRules`, override files on top, move sets), each clip's facts (`ClipFacts`), the suggestions (`AutoMap.Suggest`, `Suggestion`), accepting / picking / keeping / skipping one, and `MappingSummary` (the summary text exported for Claude) |
| `Core/Parts.cs` | (v0.5.1) slot parts: the part's clips loaded from its folder, its model, a clip part's timing, held poses, a borrowed fighter (read once), its motion, the part's bone map suggested, the borrowed move posed on the part's skeleton (`BorrowPose`) with the fighter's hitboxes on the mapped bones, and `AddParts` (a part in a view) |
| `Core/History.cs` | (v0.5.0) undo / redo: snapshots of the mapping and bone map after each change |
| `rules/` | (v0.5.0) the auto-map's rules files (`asbr.json`; `asbr_4fgm01.json`, Yuya's override), copied next to the exe |
| `Gui/Friendly.cs` | (v0.5.0) the friendly pages' look (`Ui`: fonts, colours, big buttons, tooltips), the gallery's picture cache (`ThumbCache`), the frame strip and the clip player |
| `Gui/StartPage.cs`, `Gui/ClipsPage.cs`, `Gui/ReviewPage.cs`, `Gui/ProgressPage.cs` | (v0.5.0) the Start wizard, the Clips gallery and moves list, the Review screen, the Progress page and the export |
| `Gui/` | the window and its three (advanced) pages; `PreviewPanel.cs` / `ModelView.cs` the 3D preview; `FolderPicker.cs` the Explorer folder dialog; `Controls.cs` the timeline and the 2D pose preview; `SmashControls.cs` (v0.4.0) the frame bar and the read-only script view (Sm4shCommand's `ITS_EDITOR`, or its stand-in) |

Stage 2 hooks:
- `FbxScene.BoneWorlds(clip, frame)`, `BaseFighter.World(slot, frame)` and `Retarget.Mapped` give the poses a retargeted preview needs;
  skinning the source model onto the base skeleton is the next step from the mapped view.
- `MovesetPage.UpdatePreview` fills the 3D views; hitboxes are `RScene.Hitboxes` (the clip's from its data, the base's from
  `BaseFighter.Hitboxes`).
- A slot's `marks` are already read, kept and checked (`SlotEntry.Marks`).
