# Moveset Mapper: a GUI for describing a fighter port from any game (design)

**Status:** stage 1 built: `tools/MovesetMapper/` (v0.4.0; build, use and tests in its README), the mapping file below, and
`tools/moveset_mapper.py` (reads and checks a mapping file). v0.2.0 adds a 3D preview: the source model (from the FBX,
skinned and textured, with extra models such as a stand) posed by the clip, beside the base fighter's model playing its own
motion, and the clip on the base skeleton through the bone map. v0.3.0 plays everything in Smash game frames (60 a second)
at a viewing speed, adds motion rate changes partway through a slot ("Timing" below), fills them from a clip's rate data
and draws that data's hitboxes. v0.3.1 draws the base fighter's own hitboxes (its game script run as Sm4shCommand's Hitbox
Viewer runs it), plays the clip and the base fighter on their own clocks and speeds, and streamlines the moveset page.
v0.4.0 counts real frames with Sm4shCommand's own arithmetic ("Timing"), shows the base's effects, and looks like
Sm4shCommand: its motion list order, Game / Effect / Sound / Expression tabs, the Hitbox Viewer's frame bar and grids
("Sm4shCommand-like view (v0.4.0)" below).
Stages 2 and 3 are still the design below.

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
  - a Python reader for the mapping file plus its test;
  - (v0.2.0) the 3D preview: the source model skinned by the clip (meshes, n-gons, textures, skin clusters read from the FBX;
    animation-only files drive a model FBX by bone name; `ANIM@SKELETON.fbx` files pose the extra models), the base model
    through Sm4shCommand's viewer code, the mapped skeleton; a software renderer, so no OpenGL.
  - (v0.3.0) game frames: the preview, the timeline and Play in 60 fps game frames, speeds 1/8x - 2x, frame steps; motion
    rate rows per slot (`rates`), filled from a converter's sidecar `rate_sets`; that data's hit frames, cancel frames
    and hitboxes on the timeline and in the source and mapped views.
  - (v0.3.1) the base fighter's hitboxes in the base view and on the timeline; the clip and the base on separate play
    clocks and speeds (an optional link); a play clock that works the frame out from the time alone; the moveset page in
    tabs under a larger preview.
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

## The mapping file

What the Mapper saves (File > Save): `NAME.mapping.json` and, next to it, the bone map `NAME.bonemap.json`. Both are UTF-8 JSON,
written the same way every time (fixed key order, slots and bones sorted, 2-space indent, short lists on one line, numbers in their
shortest exact form), so a file that is opened and saved again doesn't change, and a change shows as a small diff.
`python3 tools/moveset_mapper.py NAME.mapping.json` checks one and prints the summary, the errors, the warnings and the question
list (`--json` for the same as JSON); Claude's side starts there. The Mapper keeps fields it doesn't know (top level and per slot)
and writes them back after its own, so a later version's fields survive an older Mapper.

**Paths** are relative where possible, with `/`: `base.fighter`, `bonemap` and every source's `file` to the mapping file's folder;
`base.model`, `base.motion` and `base.script` to the fighter folder. A path on another drive stays absolute.

**Frames:** frame 0 of a clip is its take's (animation stack's) first frame: `LocalStart` (else `ReferenceStart`, else the first
key). A clip has `round((stop - start) x fps) + 1` frames, and `last` is included, so a whole 30-frame clip is `first 0, last 29`.
Frames are the clip's own (its fps); `first`, `last` and the rate rows' `from` count in them. The slot's result is in Smash 4's
60 fps game frames (real frames, as Sm4shCommand counts them), from the clips' fps, the rates, `length` and `hold` ("Timing" below).

### NAME.mapping.json

```json
{
  "format": "moveset-mapper",
  "version": 1,
  "_comment": "...",
  "name": "yuya",
  "base": {"fighter": "../mario", "model": "model/body/c00/model.vbn", "motion": "motion", "script": "script/animcmd/body"},
  "bonemap": "yuya.bonemap.json",
  "defaults": {"yaw": 0},
  "sources": [
    {"id": "yuya", "file": "fbx/anims/idle.fbx", "model": "fbx/model.fbx", "clips": [{"name": "Armature|Idle", "frames": 61, "fps": 30}]}
  ],
  "models": ["fbx/stand.fbx"],
  "slots": {
    "body": {
      "A00Wait1": {"name": "Wait1", "use": "source", "pieces": [{"source": "yuya", "clip": "Armature|Idle", "first": 0, "last": 60}],
                   "length": "base", "yaw": null, "height": null, "hold": 0},
      "A02Run": {"name": "Run", "use": "base"},
      "D00SpecialNHold": {"name": "SpecialNHold", "use": "source", "new": true, "pieces": ["..."], "length": "source",
                          "yaw": null, "height": null, "hold": 0, "notes": "Held while B is held."},
      "E01ThrowF": {"name": "ThrowF", "use": null, "notes": "A command grab?"}
    }
  }
}
```

| Field | Meaning |
|---|---|
| `format`, `version` | `"moveset-mapper"`, `1`. A reader refuses another format and a version it doesn't know. |
| `name` | the port's name (free text). |
| `base` | the base Smash 4 fighter: its folder (`fighter/NAME`), its `model.vbn`, its motion folder (holding `body/main.pac`, `bodyentry/`, `bodyresult/` ...), its game scripts folder (`script/animcmd/body`, optional: null). |
| `bonemap` | the bone map file. |
| `defaults.yaw` | the facing turn (degrees about Y) of every slot whose `yaw` is null. |
| `sources[]` | the FBX files: `id` (unique; the file name by default), `file`, and `clips`: every take in the file when it was mapped (`name`, `frames`, `fps`), so a later check sees a re-exported file whose takes changed. |
| `sources[].model` | (v0.2.0, optional) the model FBX the source's clips move in the preview: written when the source's own file has no meshes (picked automatically, or chosen); absent: the file is its own model. The preview only: the build takes the model from the files sent. The checker warns when the file is gone. |
| `models` | (v0.2.0, optional) extra model FBX files drawn in the source view (a stand, a weapon, props), posed by the clip or by its `ANIM@SKELETON.fbx` companion files. Written only when there are some. The checker warns about a missing file. |
| `slots.FOLDER.KEY` | one entry per motion slot that has a decision, notes or marks (untouched slots aren't written). FOLDER is the motion folder (`body`, `bodyentry`, `bodyresult`, ...); KEY the motion's key in the pac (`C00Attack11` from `FitMarioBodyMainC00Attack11.omo`). |
| `.name` | the script name Sm4shCommand shows (the key without its first 3 characters: `Attack11`). |
| `.use` | `"source"` (clips from the FBX files), `"base"` (keep the base fighter's animation) or `null` (undecided: the checker lists it as a question). |
| `.new` | `true`: a slot the base hasn't got (a new move). Its key is a capital letter, two digits and a name (`D00SpecialNHold`); it gets a ModAnimNames.txt line and a motion.mtable entry in the build. It can't use `"base"`. |
| `.pieces[]` | with `use "source"`: the clips joined in order, each `{source (an id), clip (a take name), first, last}`. |
| `.length` | `"source"` (the pieces' own length in game frames, with the rates), `"base"` (retimed to the base motion's frame count, so the base's script timing still fits) or a number of game frames. A fixed length keeps the rates' shape and scales every rate by one factor ("Timing"). |
| `.yaw` | the facing turn in degrees about Y; null: `defaults.yaw`. |
| `.height` | the hips held at this height (in the base's units); null: the source's own. |
| `.hold` | the last frame held this many more game frames. |
| `.rates` | (v0.3.0, optional; none: rate 1 all through) motion rate changes, like ASBR's `ME_ANM_SPEED_SET`: `[{"from": F, "rate": R, "origin": "..."}]`. From source frame F on, the clips play R times as fast (2 = twice as fast, 0.5 half as fast). F counts as `first` / `last` do: the clip's own frame numbers; with several pieces they go on across the joined pieces (the second piece's first frame is the first piece's `first` + its frame count, and so on). The first row starts at the first piece's `first`; before any row the rate is 1. Rows go in increasing `from`, each inside the joined frames, rate more than 0 (the checker errors otherwise). `origin` (optional): where an auto-filled row came from (the rate data's file, e.g. `CODEprm.bin.xfbin`); absent on the user's own rows. |
| `.rates_from` | (v0.3.0, optional) the rate data set the rows were filled from (its `entry`, e.g. `PL_ANM_ATK_5L`); `""`: the user chose "none / manual"; absent: never filled. |
| `.notes` | free text for what isn't an animation (charging, holding, stances, command grabs, multi-part specials). Shown in the app as a text box; the checker lists every slot's notes as questions. |
| `.marks` | **stage 2, reserved** (the Mapper keeps it as read; the checker already checks it): `hits[]` (`id`, `first`, `last`, `bone` (a base bone or an extra source bone), `size`, `offset` [x, y, z], `strength` {`damage`, `angle`, `kbg`, `bkb`, ...} or `like` {`fighter`, `script`, `scale`}), `projectiles[]` (`frame`, `bone`, `what`), `cancel` (the IASA frame), `effects[]` / `sounds[]` (`frame`, `bone`, `name`), `invincible[]` (`first`, `last`, `bones`). Frames count in the slot's result (game frames, after the rates, `length` and `hold`). |
| other top-level keys | reserved for stage 3 (`states`: special sketches, `stats`: numbers or "like fighter X", `trait`); kept as read. |

### Timing (v0.4.0): real frames and motion rates

The Mapper shows and plays a slot in real frames: Smash's game frames, 60 a second, numbered from 1 as Sm4shCommand's Hitbox
Viewer numbers them. `Core/Timing.cs` (`SlotTiming`) and `tools/moveset_mapper.py`'s `slot_timing` work them out with the
Hitbox Viewer's own arithmetic (Sm4shCommand's `HitboxRunner`), so a slot's real frames are the ones the game's
`Set_Frame_Speed` / `Set_Frame_Duration` would give:

- **Joined frames.** The pieces end to end, numbered from the first piece's `first` (J0) on: with one piece they are the
  clip's own frame numbers. Joined frame j (0-based, J0 + j) is frame `first + k` of its piece. N is their count.
- **The animation frame** a starts at 0. Each real frame it moves on by `fps / 60 x r(a) x k`: `fps` is the clip's frame
  rate (60 when unknown), `r(a)` the rate of the last row with `from <= J0 + a` (1 before the first row; a row counts as
  reached when a is within 0.001 of it, as HitboxRunner's `FRAME` test is), `k` the fitting factor (1 for `"source"`).
- **A rate change in mid-frame** applies from the step after a reaches it, as a `Set_Frame_Speed` does: a row at 4 when a
  goes 3.75 -> 4.5 plays that step at the old rate and the next at the new one.
- **The natural length** G is the number of real frames until a reaches N - 1 (the last frame shows once, and the run
  ends there, as the viewer ends a script on the motion's last frame).
- **The length** L is G (`"source"`), the base motion's real frames (`"base"`) or a number; the hold adds `hold` real
  frames (the last frame again): the slot's total is `L + hold`.
- **A fixed length and the rates:** the rates shape the timing, then one factor k fits it: the least k (found by
  bisection) for which the run takes L real frames. The rates' proportions stay.
- **Sampling:** real frame R (1-based) shows animation frame a at step R - 1, blended between the two joined frames
  around it (not across the end of a piece).
- **A source frame's real frame** (the timeline, the hit bars, the rate list, the frame boxes): the first real frame
  whose a is at or past it (within 0.001), so a source frame a step jumps over gets the real frame that passes it. Typing a real
  frame or an animation frame in a frame box goes there and back to the same frame.

Worked example (the C# and Python tests use it): a 10-frame clip at 30 fps, rates {0: 2.0, 3: 1.0, 5: 1.5}. The steps are
1 (x3), 0.5 (x4), 0.75 (x6): real frames 1 .. 14 show animation frames 0, 1, 2, 3, 3.5, 4, 4.5, 5, 5.75, 6.5, 7.25, 8,
8.75, 9. 14 real frames; source frames 0 .. 9 are on real frames 1, 2, 3, 4, 6, 8, 10, 11, 12, 14 (frame 6 is jumped
over: 5.75 -> 6.5 on real frame 10). With no rates the same clip takes 19 (10
frames at a half step each, ending on the step that reaches 9). Checked frame for frame against HitboxRunner running
`Set_Frame_Speed` / `FRAME` scripts with the same numbers, including a change in mid-frame (1.5, then 3 from frame 4).

v0.3.0 summed per-frame durations (`60 / (fps x r)`) and rounded the total up; that gave one more real frame than the
game in most cases (24 frames at 30 fps: 48 then, 47 now) and could disagree by one on where a rate change lands.

**The base view** shows the base fighter's own script as the Hitbox Viewer runs it (its real frames, with its own
`Set_Frame_Speed` / `Set_Frame_Duration`), on its own clock; "link base to clip" puts it at the clip's point of the slot
(its own real frames when the length is "the base's"). Without a clip, the timeline is the base's real frames.

**Playback** is for viewing only (the mapping doesn't change): a clock plays 60 real frames a second times the speed
(1/8x, 1/4x, 1/2x, 1x, 2x); when frames come due late (a slow draw, a coarse timer) they are skipped rather than slowing
the motion down. The frame bars' buttons and the timeline's keys (Left / Right, Home / End) step one real frame.

### Rate data and hitboxes from a clip's sidecar (v0.3.0)

The Mapper reads only one key of a clip's sidecar `ANIM.json` (next to `ANIM.fbx`; an `ANIM@SKELETON.fbx` companion shares
its main clip's `ANIM.json`): `"rate_sets"`, as `tools/xfbin_to_fbx.py --prm` writes it (docs/xfbin-conversion.md "Rate sets
and hitboxes"). Each set: `entry`, `source`, `rates` [{from, rate}] (the clip's own frames), `hits` [{hitbox, from, to}],
`hitboxes`, `cancels` [{frame, op}]. Frames are numbers or `"Start"` (0) / `"End"` (the clip's end).

- **Auto-fill.** When a clip is added to a slot with no rate rows (`rates_from` absent), the rows are filled from its
  first set: trimmed to the piece (rows before `first` dropped, except the one in effect at `first`, which starts there),
  and with several pieces each piece's rows moved to its place in the joined frames (a later piece without data plays at
  rate 1). Each such row shows its origin ("from CODEprm.bin.xfbin"); the file keeps the rows, their `origin` and
  `rates_from`.
- **The rows stay the user's once edited.** Rows still exactly the data's follow the pieces (filled again when a clip is
  added, trimmed, removed or moved); an added, changed or removed row stops that and is never overwritten. "Fill from the
  clip's data" applies the data again on purpose. "Rates from:" picks another set (an anm can be played by several
  entries) or "none / manual" (`rates_from: ""`: the data's rows go, the user's stay).
- **Hit and cancel frames** of the set in use show on the timeline: a red bar a hitbox (on .. off, both included; the
  label gives the game frames), green ticks for the cancel frames (`set` / `add` / `sub`). Information only.
- **Hitboxes** of the set in use are drawn in the source view as translucent boxes (spheres and capsules too, for data
  that has them), live from `on` through the whole of frame `off` (both included; a game frame between keys, 11.33,
  counts as frame 11) at the clip frame shown, so the rates time them. As
  `fbx_preview.hitbox_world` places them: `R = rootWorld(f).rotation x rootWorldRest.rotation^-1` (the root: the first
  bone with no bone above it), `centre = boneWorld(f).position + R x offset`, corners `centre +- R x half_size`; offsets
  and sizes in cm (divided by the FBX's UnitScaleFactor, 1 for the converter's files). A hitbox with `"space": "bone"`
  turns with its bone instead. The "hitboxes" checkbox (on by default) shows or hides them; the data's `unsure` notes
  are in its tooltip, and the view says "size / shape not confirmed".
- **The mapped view** puts each hitbox at its source bone's mapped base bone (the nearest mapped bone up the source's
  chain; none, as for the root: the base's root), turned by the same R taken from the mapped root (the top mapped base
  bone's turn from its bind pose), offset and size scaled by the two hip heights' ratio (base / source).
- **The base view** (v0.3.1) draws the base fighter's own hitboxes, from its game script (with the effect, sound and
  expression scripts of the same name) run by Sm4shCommand's Hitbox Viewer engine (`ViewerScripts`, `HitboxRunner` with
  If conditions true and frame speed on, the command definitions from Sm4shCommand's `Events.cfg`), cut where the viewer
  cuts it (the first game frame on the motion's last frame). Each box is at its script bone (through `model.jtb`) in the
  base's posed skeleton, scale removed, as `Viewport.HitboxEnds` places it; a capsule for `Extended_Hitbox`; in
  `Viewport.HitboxColors` by id (grab boxes purple, windboxes white). The timeline adds the base's hit frames as a second
  (blue) row, at the clip frames that show the same point of the slot. The base's own motion rate is its script's
  (`Set_Frame_Duration` and the like): the preview reads it and doesn't change it.
- **Two clocks** (v0.3.1): the clip side plays the slot's game frames, the base side its own script's game frames, each at
  its own viewing speed. Changing the clip's rates, length or speed never moves the base's frames, and the other way round.
  "link base to clip" (off by default) puts the base at the clip's point of the slot (proportionally; the base's own
  frames when the length is "the base's") at the clip's speed. The two speeds and the link are viewing settings: they are
  not saved in the mapping file, which keeps only the clip's `rates`, `length` and `hold`, the things that change the
  output.
- **The play clock** (v0.3.1): each side's frame is worked out from the time since play started (`start +
  floor(seconds x 60 x speed)`, wrapped into the slot), not counted up a tick at a time, so a late, dropped or merged
  timer tick (WinForms' timer ticks at about 15.6 ms on Windows and drops ticks while the window is busy) can't slow it or
  leave it stuck after a wrap. Only the user's own actions (speed, loop, a seek, a slot change, an edit) restart it.

### NAME.bonemap.json

```json
{
  "format": "moveset-mapper-bonemap",
  "version": 1,
  "_comment": "...",
  "rig": {"bones": 37, "signature": "8c96283747954f7e"},
  "base": "mario",
  "bones": {
    "hand_r": {"action": "map", "to": "RHandN", "by": "name"},
    "spine_02": {"action": "extra", "by": "auto"},
    "weapon_r": {"action": "map", "to": "RHaveN", "by": "position"},
    "ik_foot_l": {"action": "drop", "by": "auto"}
  }
}
```

One per source rig (File > Save bone map, Load bone map): another port from the same game's rig reuses it. `rig.signature` is the
first 16 hex digits of the SHA-1 of the rig's bone names, sorted and one a line (the checker warns when the sources' rig differs).
`bones`: every source bone (an FBX LimbNode / Limb / Root model, or a model a skin cluster links): `action` `map` (to the base bone
`to`), `extra` (kept as an extra bone under its mapped parent) or `drop`; `by` is how it was decided: `name`, `position` (the
Mapper's suggestions) or `user`, or `auto` for the leftover extra / drop. A base bone no source bone maps to keeps the base's pose.

## Sm4shCommand-like view (v0.4.0)

The Mapper stays a planning and preview tool: it shows the base fighter's scripts and never writes or saves ACMD. The
mapping file is unchanged by v0.4.0 (no new keys).

- **The slot list** ("List:" next to "Slots"): "Sm4shCommand" (the default) lists the body slots in Sm4shCommand's order,
  the order of the base's `motion.mtable` (`0x2 - WalkSlow (walk (slow))`, the index in hex as Sm4shCommand writes it), then
  the slots the mtable doesn't list (`[unlisted] ...`), then the other motion folders (`ACMD (bodyentry)`, ...) and the new
  slots; "groups" is v0.3.1's grouped list. Find matches the hex index too.
- **Game / Effect / Sound / Expression tabs:** the slot's base scripts as Sm4shCommand shows them (its own `ScriptComments`
  text), read only. The lines that run on the base's current real frame are marked (from the `FRAME` / `WAIT` before them
  to the next one); a click on a line goes to its frame. On Windows the text is Sm4shCommand's own editor (ITS_EDITOR,
  FastColoredTextBox); where that can't start (Mono: its static constructor calls kernel32) an owner-drawn stand-in with
  the editor's colour rules is used. Copy / Select all on the right-click menu in both.
- **Frame bars** under the base and source views, as the Hitbox Viewer's: previous / next, a slider, a real-frame box and
  an animation-frame box (base: "anim", source: "clip frame"). Typing either number goes there. The views' titles give both
  ("frame 6 / 28, anim 6").
- **Hitboxes tab:** the base's live hitboxes on its current frame in the Hitbox Viewer's columns (id, damage, angle, KBG,
  WKB, BKB, size, bone, hitlag, SDI, shield damage, effect, ...), tinted as its rows; the picked one is drawn highlighted with its angle arrow
  and described below as the viewer's details panel does (ported from Sm4shCommand's `HitboxDetails`). The first row is
  picked when none is, as in the viewer.
- **Effects:** the base's effect script runs with the game script in Sm4shCommand's `HitboxRunner` (the argument meanings
  are Events.cfg's: `External_Graphic` / `EFFECT_FOLLOW`, `Graphic_Effect`, `LAST_EFFECT_SET_COLOR`, `Sword_Glow`,
  `Terminate_Graphic_Effect`, `Terminate_Sword_Glow`, ...). Each effect is a marker at its bone plus its offset and
  rotation (`Viewport`'s placement), sized by its scale, coloured by `LAST_EFFECT_SET_COLOR` / the call's colour (else
  Sm4shCommand's `EffectColor` for its id), labelled with its id and name (the .ptcl set's, or Sm4shCommand's Tooltips
  names for the common effects, `gfx.txt`). Sword trails are drawn as the viewer's `TrailSim` draws them.
  - **How long:** a following effect lasts until it is turned off (`Terminate_Graphic_Effect`, the script's end). A
    one-shot lasts as the Hitbox Viewer takes it (`LifeOf`): its .ptcl set's lifetime when the fighter's effect files are
    found; on until turned off when its bank is found but the set never ends; else HitboxRunner's `DefaultLife`, 20 real
    frames, ending on frame start + life - 1. The Effects tab says which for each ("life not known: 20 frames").
  - **Where:** "effects" checkboxes on the base view (on) and the mapped view (off: the base's effects on the mapped
    skeleton's pose, to see whether they still fit the new motion); the source view's box is disabled (see the PRM below).
  - **The timeline** has an effects row (violet bars, labelled), at the clip frames that show the same point of the slot.
  - **Effects tab:** a grid of the effects live on the current frame (#, id, name, bone, offset, rotation, size, colour /
    alpha, kind, real frames, the command); a picked row is highlighted in the views.
  - Markers only, no particles: drawing the particles would reuse Sm4shCommand's `Viewport.DrawFx` (`EffectSim`,
    `FxRaster`, private to its viewport), by hosting that viewport or making its item builder public and feeding the
    Mapper's renderer; about one to two days, mostly the shared state it expects.
- **The timeline** labels real frames (purple numbers), names each rate segment with its real start ("x1.5 from f8"),
  gives hit bars in real frames ("f4-10", "base f5-7") and has a hover tip per frame ("clip frame 6: real frame 10 of
  27, at x1.5"). The motion-rate list has a "Real frame" column.

**ASBR's PRM has no effects.** The rate data's source, `CODEprm.bin.xfbin`, holds the move entries' rates, hit frames,
hitboxes and cancels, plus sound-like names, look / turn commands, stand slots, face (`FACE_*`) and damage (`DMG_*`)
entries, the model and animation names. No entry names or places an effect. The effects are their own chunks in the
anm xfbins (`nuccChunkParticle`, `nuccChunkTrail`, `nuccChunkBillboard`; the `_load` chunk names a `CODEeff1` file),
which the converter doesn't decode: the source view has no effects to show, and its checkbox says so.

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
