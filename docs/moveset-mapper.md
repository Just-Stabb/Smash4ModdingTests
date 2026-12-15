# Moveset Mapper: a GUI for describing a fighter port from any game (design)

**Status:** stage 1 built: `tools/MovesetMapper/` (v0.5.2; build, use and tests in its README), the mapping file below, and
`tools/moveset_mapper.py` (reads and checks a mapping file). v0.2.0 adds a 3D preview: the source model (from the FBX,
skinned and textured, with extra models such as a stand) posed by the clip, beside the base fighter's model playing its own
motion, and the clip on the base skeleton through the bone map. v0.3.0 plays everything in Smash game frames (60 a second)
at a viewing speed, adds motion rate changes partway through a slot ("Timing" below), fills them from a clip's rate data
and draws that data's hitboxes. v0.3.1 draws the base fighter's own hitboxes (its game script run as Sm4shCommand's Hitbox
Viewer runs it), plays the clip and the base fighter on their own clocks and speeds, and streamlines the moveset page.
v0.4.0 counts real frames with Sm4shCommand's own arithmetic ("Timing"), shows the base's effects, and looks like
Sm4shCommand: its motion list order, Game / Effect / Sound / Expression tabs, the Hitbox Viewer's frame bar and grids
("Sm4shCommand-like view (v0.4.0)" below).
v0.5.0 makes it easier to use: it suggests a clip for every move from what the converter knows of each clip (its name,
its hit frames, where it hits: "Auto-mapping rules" below), shows every clip playing on your character's own model (a
gallery), lets you check each suggestion beside the Smash 4 move, undoes every change, and exports the mapping for
Claude with a short readable summary ("The friendly GUI (v0.5.0)" below). The 0.4 pages stay, behind "Advanced editing".
A fighter with stances (Yuya's Stand off / Stand on) gets a move set per stance, each with its own decisions (the
mapping's optional `sets`).
v0.5.1 adds **slot parts** (the mapping's optional `parts`): a second character played with a slot's own clips, either a
Stand's side of the move (its own clip, picked by the same PRM entry, with its own rates and hitboxes) or a move borrowed
from another Smash 4 fighter (retargeted onto the Stand's skeleton through a bone map, with that fighter's hitboxes on the
mapped bones). Review plays both characters together; "Borrow from a Smash 4 fighter..." and the skeleton map's
"Map for:" set a borrowed move up; the gallery can use a clip whole, one frame of it held, or looped ("Slot parts (v0.5.1)").
v0.5.2 treats two move sets as **two forms of one fighter**: a move the forms share is "the same as Stand off" (the
mapping's `use: "inherit"`), decided once and built once; the rules say which moves a set shares (`inherit`,
`inherit_slots`), leave a move to the user with the other form's clip for now (`for_now`), pair a part's clip by a map of
PRM entries or names when no clip holds the same entry (`pair_entry`, `pair`: Highway Star's Stand-mode basics), and give
one pick its own parts (`pick[].parts`: the Stand-off up special with Highway Star) ("Auto-mapping rules" below).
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
| `sets[]` | (v0.5.0, optional) move sets: a fighter whose moves change with a stance (Yuya's Stand off / Stand on) has one set of slot decisions per stance. `sets[0]` is `{"id": "main", "label": ...}` and has no `slots`: the main set's decisions are the file's own `slots`. Every other entry is `{"id", "label", "slots"}` (ids unique; the GUI makes them from the label: `stand_on`) with its own `slots` in the same layout as the top-level one. Written only when there is more than one set or the main set has a label; a file without `sets` is one set, as before. |
| `slots.FOLDER.KEY` | one entry per motion slot that has a decision, notes or marks (untouched slots aren't written). FOLDER is the motion folder (`body`, `bodyentry`, `bodyresult`, ...); KEY the motion's key in the pac (`C00Attack11` from `FitMarioBodyMainC00Attack11.omo`). |
| `.name` | the script name Sm4shCommand shows (the key without its first 3 characters: `Attack11`). |
| `.use` | `"source"` (clips from the FBX files), `"base"` (keep the base fighter's animation), (v0.5.2) `"inherit"` (in a move set: the same as another set's slot, see `.inherit`) or `null` (undecided: the checker lists it as a question). |
| `.inherit` | (v0.5.2, with `use "inherit"`) the id of the move set whose decision for this slot it plays (default `main`): Stand on's hurt, throws, taunts ... are Stand off's. The slot has no pieces, rates or parts of its own; it may name a set that inherits in turn (a chain, followed to the set that decides). The build writes each motion once: a slot from the source is built in its own set, an inherited slot plays the motion of the slot its chain ends at (or that set's kept base animation). The checker errors on an inherit naming the set itself, a set the file hasn't got, or a chain that leads back to the slot; it asks when the chain ends at an undecided slot; its summary counts each set's inherited slots and the motions to build (`same_as()` / `motions()` in `tools/moveset_mapper.py`). |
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
| `.parts[]` | (v0.5.1, optional) the slot's other characters, shown with it in the preview and the review (Yuya's Stand-on moves: Highway Star's side). Each is `{"id", "label", ...}` and either a **clip part** `{"pieces": [...], "rates_from": ENTRY}` (pieces as the slot's own, from a loaded source: the Stand's clip of the same PRM entry; `rates_from` the rate data set it plays with, e.g. `PL_ANM_ATK_S_8M`) or a **borrowed move** `{"borrow": {"fighter", "hint", "script", "motion", "model", "bones"}}`: `fighter` a Smash 4 fighter folder (relative to the mapping; `null` until chosen), `hint` the fighter the rules name (`szerosuit`), `script` / `motion` its move (`AttackAirHi`, `body/C05AttackAirHi`), `model` the part's model FBX (the Stand's), `bones` the part's bone map (part bone -> that fighter's bone, the bone map's `{"action", "to", "by"}` entries). The build makes only the slot's own clips: a part is for the preview and for Claude (the Stand's own animation and a borrowed move's hitboxes are built from it in stage 3). The checker errors on a malformed part (not a list, no `id`, a bad piece, a motion without its folder, a bad bone action), warns about a missing fighter folder or model, and asks when no fighter is chosen yet or no bone is mapped. |
| `.auto` | (v0.5.0, optional) what the auto-map suggested for the slot and what came of it: `{"rules", "use", "clips", "confidence", "level", "why", "status"}`. `rules`: the rules file's `name`; `use`: `"source"` (a clip) or `"base"` (no clip matched well enough: keep the base); `clips`: with `source`, the suggested pieces (`source`, `clip`, `first`, `last`: whole clips); `confidence` 0 - 1 and `level` (`high`, `medium`, `low`, `keep`; `choose`: a slot the rules leave to the user, `use` `base` and no clips); `why`: the reason in plain words; `status`: `suggested` (not looked at), `accepted` (taken as suggested), `changed` (the user picked another clip or kept the base instead) or `skipped`. v0.5.1 adds `entry` (the PRM entry the clip plays as, whose rates Accept fills), `hold_frame` (a held pose: that clip frame, held as long as the slot's parts), `parts` (the parts Accept puts in, as `.parts`) and `notes` (added to the slot's notes on Accept); v0.5.2 `inherit` (the rules made the slot the same as that set's: recorded with the slot's `use "inherit"`, status `accepted`, as the forms share it). Only informative: what is built is the slot's own `use` / `pieces`; the checker warns (never errors) about a malformed one and counts them in its summary. |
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

## The friendly GUI (v0.5.0)

The window opens on four plain tabs; "Advanced editing" (top right, or View) adds the 0.4 tabs (Project, Skeleton map,
Moveset), where every detail stays: trims, rates, length, hold, yaw and height, notes, the scripts, hitboxes and effects.

- **Start:** four steps, one at a time. (1) Your clips: a folder of converted FBX files (or the converter's character folder:
  its `anims` folder is used); the model is found next to them, and the sidecars' hit data is read. It says which rules file
  fits the names. (2) The Smash 4 fighter (its `fighter/NAME` folder). (3) The skeleton: the suggested bone map's main bones,
  each with its match, "Match again" and "Fix by hand (Advanced)". (4) "Suggest moves for me": the auto-map.
- **Clips:** the gallery. Every clip is a card with a picture of your character's model in it (its first hit, else its
  middle), its name, kind, frames and first hit; the card under the mouse and the selected one play in a loop ("Play every
  card": all of them). Find, a kind filter, "Only clips not used yet", three card sizes. A click shows the clip big on the
  right (playing, orbit / zoom, its hitboxes on its hit frames, a frame strip with the hit frames in red). A card dragged
  onto a Smash 4 move in the list on the left is used for it; or pick a move and press "Use this clip for ...". In pick
  mode (Review's "Pick another") a banner names the move.
- **Review:** one row per Smash 4 move: the Smash 4 move's picture, your clip's, the suggestion, how sure (Very likely /
  Maybe / Unsure, with the percentage; "You choose" for a move the rules leave to you) and why. Show: suggested clips to check
  (the surest first), no match yet or yours to choose, all moves,
  decided, attacks and specials, skipped. The selected move plays the Smash 4 move and your clip side by side, in step game
  frame by game frame (your clip at its real speed, with its rates; each holds its last frame until the longer ends), or each
  on its own clock. Big buttons: Accept, Pick another..., Keep Smash 4 move, Skip for now (keys A / P / K / S); the next
  move is selected after each. "Accept all very likely" accepts every open high-confidence suggestion in one step.
- **Progress:** the counts (from your clips, Smash 4 move kept, left to decide, suggested clips to check), a bar, a row per
  group, "Review what's left", "Check for problems", and **Export mapping for Claude**: saves `NAME.mapping.json`, its bone
  map and `NAME.summary.txt` (the counts, then every move: its clips and frames, kept or left, and how its suggestion went).
- **Move sets:** a fighter with stances (Yuya's Stand off / Stand on) has one set of moves per stance. When the rules file
  has `sets` (or after Edit > "Add a move set (a stance)..."), a **Moves for:** box on the menu's row switches between
  them; every page (Clips, Review, Progress and the Advanced tabs) then works on that set: its own decisions, review list
  and counts. Edit > "Rename this move set..." / "Remove this move set" (not the main one). The auto-map suggests for
  every set at once; the export's summary has a section per set. A fighter without sets shows no box and works as before.
- **Slot parts (v0.5.1):** a move with parts (a Stand's side of it, or a move borrowed from another Smash 4 fighter) plays
  them in the review's clip view with your character, on the same game clock: the part's model, its skeleton in purple, its
  hitboxes (a Stand's clip: its own rate data; a borrowed move: that fighter's game script on the mapped bones); the caption
  names both ("Suggested clip: 4fgm01_atk_s_8l + Highway Star: 4hws01_atk_s_8m") and the loop lasts as long as the longest
  of them. The strip shows the picked PRM entry's hits in red and its Stand Rush windows in blue (the sidecar's
  `stand_rush`). A move whose part borrows a move gets **Borrow from FIGHTER...** (choose that fighter's `fighter/NAME`
  folder: its motion is found by the script name, the part's bones are matched to the fighter's) and **Map its bones**
  (the skeleton map with **Map for:** set to that part: the part's model bones -> the fighter's, the same map / extra / drop
  choices; "Your character -> the base fighter" goes back to the bone map). A move left to you that has a clip for now
  (Yuya's up air: a held pose) says **Use this for now**. In the gallery, picking a clip for a move with parts offers
  **Use as:** the whole clip, this frame held (the frame the player shows: scrub its strip), or looped, for as long as the
  parts last. The Moveset tab's 3D view draws the parts too. The Stand's clips come in with your character's (the rules'
  `parts` say where its folder is) and are their own kind in the gallery ("Highway Star").
- **Two forms (v0.5.2):** a move the set shares with another (the rules' `inherit`) shows as **Same as Stand off** (a
  teal pill and status) in the review list, the review and the gallery's move list; its reason says the two forms share it
  (built once, with Stand off's) and what Stand off plays there (its clip, the Smash 4 move, or its suggestion), and the
  clip view plays that. **Pick another...** or **Keep Smash 4 move** gives the move its own; **✔ Same as Stand off** puts
  it back. Review's **Show:** has "The same as another move set", its counter "N same as Stand off"; Progress gets a
  "same as Stand off" tile and column, and counts them as decided (once, in the other set). A move left to you with
  `for_now` shows the other form's clip (and this form's part: Highway Star) with **Use this for now**.
- **Undo:** every change (Edit > Undo / Redo, Ctrl+Z / Ctrl+Y, the buttons on the menu's row) is undone as a step: the whole
  mapping and bone map are kept as text after each change (`Core/History.cs`); quick changes (typing a note, a slider) make
  one step. New / Open start again with nothing to undo.

The gallery's pictures are rendered by the Mapper's own renderer and kept (`Gui/Friendly.cs` `ThumbCache`, 160 MB by
default, the least recently shown let go first). On the real 195-clip folder (1.3 GHz-class container, Mono): a card's
first picture takes about 45 ms (the camera is fitted to the whole clip, 7 poses sampled, once a clip), each further loop
frame about 7 ms, so every card's picture is ready in about 7 s while the page stays usable (a few are drawn every 40 ms
tick), and a card's 13-picture loop in about 0.1 s.

## Auto-mapping rules (v0.5.0)

The auto-map suggests a clip for every Smash 4 move from the clips' **names** and what the converter's sidecar says of each
clip (its first rate set: the hit frames, the hitboxes' height). It knows nothing of a game by itself: a **rules file** says
what the names mean. `tools/MovesetMapper/rules/*.json` (shipped next to the exe in `rules/`) are read; the one whose
`detect` pattern matches most of the clip names (30% at least) is used. `asbr.json` is the first (JoJo's ASBR, any
character converted by `tools/xfbin_to_fbx.py`). A rules file holds name patterns and hints only, never game data.
`tools/moveset_automap.py FOLDER [--rules FILE] [--base FIGHTER | --slots A,B]` runs the same engine in Python (the tests
check that both print the same suggestions).

### The format

```json
{
  "format": "moveset-mapper-rules", "version": 1,
  "name": "asbr", "title": "JoJo's ASBR (tools/xfbin_to_fbx.py)",
  "detect": "^[0-9][a-z]{3}[0-9]{2}[a-z0-9]*_(atk|bas|dmg|dem|grd|spa|fce)_",
  "strip": "^[0-9][a-z]{3}[0-9]{2}_?",
  "folders": ["body", "bodyentry", "bodyresult"],
  "levels": {"high": 0.75, "medium": 0.5}, "keep_below": 0.35, "reuse_penalty": 0.25,
  "prm": {"up_at": 40, "low_at": -40},
  "kinds": [{"id": "face", "label": "Faces and lips", "match": "^(fce|lip)_", "skip": true},
            {"id": "attack", "label": "Attacks", "match": "^atk_"}],
  "rules": [
    {"match": "^atk_5h$", "label": "5H", "why": "strong standing attack", "slots": {"AttackS4S": 0.8, "Attack13": 0.5}},
    {"match": "^bas_jojo_(\\d+)_st$", "label": "JoJo pose", "why": "a pose", "join": ["bas_jojo_$1_lp", "bas_jojo_$1_ed"],
     "slots": {"Wait2": 0.55, "AppealS*": 0.5}},
    {"match": "^dmg_nut_[jcg][lh]$", "why": "getting hit", "share": true, "slots": {"DamageN1": 0.5}}
  ],
  "checks": [
    {"slots": "^Attack(S4|Hi4|Lw4)", "first_hit": [10, 9999], "add": 0.1, "why": "a long startup (first hit on real frame {first_hit}) suits a smash"},
    {"slots": "^Attack(Hi3|Hi4|AirHi)$", "height": "up", "add": 0.3, "why": "it hits high"}
  ]
}
```

| Key | Meaning |
|---|---|
| `detect` | a regular expression (.NET / Python syntax, the common subset) on a clip's lower-case file name: the share of names it matches picks the rules file. |
| `strip` | removed from the start of every name before the rules see it (a character code: `4xyz01_atk_5h` -> `atk_5h`). A clip's name is its file's name (one clip a file), else its take's name. |
| `folders` | the motion folders the rules suggest for; other folders' moves (e.g. `bodyroutemap`) keep the base. |
| `levels` | the confidence at which a suggestion is "high" (Very likely) and "medium" (Maybe); below: "low" (Unsure). |
| `keep_below` | a slot whose best clip scores under this is "keep the base" (level `keep`). |
| `reuse_penalty` | a clip already given to another move scores this much less for the next one (per use), so one clip doesn't fill everything; `share: true` on a rule turns it off (damage reactions may repeat). |
| `prm.up_at`, `prm.low_at` | the hitbox height (cm, the sidecar's offset Y, up) at the first hit from which a clip "hits high" (any live hitbox at or above `up_at`) or "hits low" (all at or below `low_at`); else "mid". |
| `kinds[]` | the gallery's kinds, first match wins: `id`, `label`, `match` (on the stripped name); `skip: true` leaves those clips out of the suggestions and out of the gallery's "All kinds" (faces, cutscene reactions). |
| `rules[]` | `match` (on the stripped name; groups usable as `$1`), `label` (what the reasons and the gallery call the clip: "5H"; plain text), `why` (what it is, in plain words), `slots` {script name: score 0 - 1} (a name ending in `*` is a prefix: `AppealS*` = AppealSR and AppealSL), `join` (clips to add after it, by stripped name with `$1`: a start, loop and end played as one), `share`. Every rule that matches a clip adds its slots; for the same slot and clip the highest score counts. |
| `checks[]` | score changes from the clip's data, for the slots whose script name matches `slots` (and the clip `match`, `kind`, if given): `first_hit` [min, max] (the real frame of the first hit, with the clip's rates: Sm4shCommand's count, "Timing"), `hits_at_least`, `no_hits` (true: the clip has data but no hits), `height` (`up`, `mid`, `low`). `add` is added when it holds (negative to lower); `why` joins the reason (`{first_hit}`: the real frame; `{hits}`, `{height}`, `{frames}` also filled in). |
| `pick[]` | set picks: `slots` (a slot name as in `rules`, `*` allowed), `clip` (a stripped clip name), `why`, `confidence` (default 1), `join`. The first pick that fits a slot, whose clip is there, gives it that clip before anything else (the clip counts as used); a pick whose clip is missing is ignored. |
| `choose[]` | slots left to the user: `slots` (a regular expression on the script name), `why`. They get no clip: `use` `base`, level `choose`, reason "you choose up tilt: WHY". "Accept all" never decides them; Review lists them with "No match yet, or yours to choose" ("You choose"). (v0.5.2) In a set's own `choose`, `for_now` (another set's id) gives the slot that set's suggestion for now, still level `choose`, with this set's parts paired to it: "you choose walk: WHY; for now as in Stand off: ..." (a top-level choose can't take it: the main set has no other set to take its moves from). |
| `extends` | (an override file) the `name` of the rules file it adds to. See "Per-character overrides". |
| `parts[]` | (v0.5.1) the parts a character's moves can carry: `id`, `label` (what the review calls it: "Highway Star"), `clips` (a regular expression on the lower-case file name: the part's clips, e.g. `^4hws01_`; they are never suggested on their own) and `folder` (where they are, from the character's clips folder, e.g. `../../4hws01/anims`: the Mapper loads them with the character's). A set lists the parts its moves carry (`parts: ["stand"]`): each suggestion of that set gets the part's clip whose PRM entries hold the suggestion's entry (the pick's `entry`, else the clip's first), with that entry's rates. |
| `parts[].pair_entry` / `.pair` | (v0.5.2, optional) how a part's clip is paired when none holds the same entry: `pair_entry` a list of `[pattern, template]` on the character's clip's PRM entries (each in turn; `$1` .. `$9` the pattern's groups) making the part's entry: the part clip holding it plays, with its rates (`["^PL_ANM_(BAS\|GRD)_(.*)$", "PL_ANM_$1_S_$2"]`: Yuya's `bas_jump_lp`, `PL_ANM_BAS_FALL`, plays with Highway Star's `bas_s_jump_lp`, `PL_ANM_BAS_S_FALL`); then `pair` the same on the clip's stripped name, making the part clip's stripped name (`["^(bas\|grd)_(.*)$", "$1_s_$2"]`: `grd_nut_lp` with `grd_s_nut_lp`, which has no entry: no rates). The same entry wins, then the entry map, then the name map; a part clip in sorted file-name order. |
| `pick[].parts` | (v0.5.2) the parts this pick's move carries, in a set whose moves don't (`["stand"]`: the Stand-off up special with Highway Star's clip of its entry). A set's own `parts` still go on all of its moves. |
| `pick[].entry` / `.hold` / `.choose` / `.borrow` / `.notes` | (v0.5.1) more of a pick: `entry` the PRM entry the clip plays as (one clip, several entries: Yuya's `atk_s_8l` is 8L, 8M and 8H; the pick only fits a clip that has it); `hold` true (the clip's middle frame) or a frame: one frame held for the move, as long as its parts; `choose` a reason: the move is left to the user (level `choose`) but gets the clip for now; `borrow` `{"part", "fighter", "motion"}`: that part does another Smash 4 fighter's move (the fighter's folder name as a hint, the script name), chosen by the user in the review; `notes` added to the slot's notes when accepted (a follow-up on hit, a Stand Rush window, an MSC plan). |
| `sets[]` | move sets (stances), each `{id, label}` plus what it draws from: `only` (a regular expression on the stripped clip name: only these clips are suggested for the set), `except` (these never are), `only_prm` / `except_prm` (the same on the clip's PRM entry names, the sidecar's rate sets' `entry` as written, `PL_ANM_SPA_S_10`: any of them matching counts; a clip is in when `only` or `only_prm` matches, or neither is given), `choose_rest` (true: every slot no rule or pick of the set fills is left to the user, level `choose`), `choose_why` (that reason), its own `pick` / `choose`, (v0.5.1) `parts` (the ids of the parts its moves carry), and (v0.5.2) `inherit` (the id of another set: every slot this set neither picks nor leaves to the user is that set's suggestion, marked the same as it, "(same as Stand off)", recorded as `use "inherit"`: the forms share the move and it is built once; a set may inherit from one that inherits, a loop stops at the set it started from) and `inherit_slots` (a regular expression on the script name: only these slots are inherited, the rest go by the set's own clips and rules). Slots outside the rules' `folders` (e.g. `bodyroutemap`) are inherited too. The entry with id `main` configures the main set (whose picks and chooses are the file's top-level ones); every other entry adds a set, recorded in the mapping's `sets`. An override's sets merge with the game's by id. |

How a suggestion is made: first the picks, then the slots left to the user, then (v0.5.2) the slots the set inherits; every rule matching each clip gives (slot, clip, score) candidates; the checks add to them; the
score is clamped to 0 - 1. Then, best first (ties: the slot's list order, then the clip's name), each slot takes its best
candidate, a used clip losing `reuse_penalty` per use; a slot whose best is under `keep_below` keeps the base. The reason
reads `LABEL: WHY, CHECKS, joined with ... -> the move` ("5H: strong standing attack, a long startup (first hit on real
frame 12) suits a smash -> forward smash"). A suggestion is only recorded (`auto`, status `suggested`): the slot is decided
when it is accepted, picked or kept. "Suggest again" leaves every decided slot alone.

### Writing rules for another game or character

1. Convert a character and list its clip names (`ls anims/`): find the prefix to `strip` (a character code) and a `detect`
   pattern that matches most names of that game and few of others.
2. Group the names into `kinds` (attacks, movement, damage, specials, supers, taunts, wins ...) and mark the ones that are
   never a Smash move `skip` (faces, cutscenes).
3. Write a rule per name pattern with the Smash slots it suits and a first guess at the scores: 0.8 - 0.9 for "this is
   it" (a game's standing light attack -> Attack11), 0.5 - 0.65 for "likely" (a medium attack -> Attack12), 0.3 - 0.45 for
   "could do". Use `join` for start / loop / end sets, `*` for left / right pairs, `share` for reactions.
4. Add `checks` where the data tells moves apart: an early first hit suits a jab or tilt, a long startup a smash; a high
   hitbox an up move, a low one a down move.
5. Run `python3 tools/moveset_automap.py FOLDER --base FIGHTER` (or the app's Suggest) and read every line: a wrong pick
   is fixed by a lower score, a check, or a rule for that clip. Repeat on a second character of the same game.
6. A character whose names differ from the rest of its game (a Stand user, a puppet) gets its own file (its `detect`
   narrower, e.g. the character code), as the per-game file is picked by `detect`.

The fixtures (`tools/moveset_mapper_fixtures.py`, `asbr_like/`) have made-up clips in ASBR's naming with their expected
suggestions; the tests check both engines against them.

### Per-character overrides

A character's own choices go in an **override file** next to the game's rules, not in them: `"extends": "asbr"` and a
`detect` for that character's clip names (its character code). It is never picked on its own; when the game's file is
picked for a folder and an override's `detect` matches 30% or more of the names, it is put on top (in file-name order):
its `pick`, `choose`, `rules` and `kinds` come first, its `checks` after the game's; its `name` (and `title`) is what the
mapping's `auto.rules` records. Everything else (strip, folders, levels, keep_below, reuse_penalty, prm) is the game's.

`rules/asbr_4fgm01.json` is Yuya's (docs/yuya-moveset-plan.md, the user's Stand-off table): each planned move is a `pick`
(jab 5M, up tilt 5L, down tilt 2M, forward smash 5H, down smash 2H, neutral air JL, forward air JH, down air JM); the
moves not chosen yet (forward tilt, up smash, up air, back air and their landings / charges) are `choose`, so they get no
weak match; 2L is unused (the main set's `except`). Stand on is its own set of moves: the `stand_on` set draws only from
the Stand-mode clips, those whose PRM entry is `PL_ANM_ATK_S_*` or `PL_ANM_SPA_S_*` (`only_prm`: the Stand normals
`atk_s_*`, and the Stand specials `spa_05` - `spa_09_hit`, whose file names don't say so; `spa_09` has no entry of its own
and is named), and leaves every other move to the user (`choose_rest`); the Stand-off set leaves those out. (v0.5.1)
Stand on carries Highway Star (`parts`): each Stand-on pick names its PRM entry, and gets Highway Star's clip of that
entry (his sidecars hold the same entries, and the hitboxes). The jab, forward tilt, down tilt, forward smash and down
smash are 5L, 5M, 2M, 5H and 2H; the neutral, forward and down airs are Yuya's one jumping clip `atk_s_8l` played as 8L, 8M
and 8H (Highway Star's `atk_s_8l` / `8m` / `8h`); the up air is Zero Suit Samus's up air done by Highway Star (`borrow`)
while Yuya holds one of his Stand-on aerial poses (`hold`, `choose`: his only Stand-mode air clip, frame 10, for now:
he has no Stand-mode air idle); the dash attack is "Attack by following their scent!" (`spa_05` as `PL_ANM_SPA_S_15`, with
Highway Star's `spa_09`; on hit its follow-up `PL_ANM_SPA_S_16`, `spa_09_hit`, in the notes); the side specials are
"Highway Star!" (`spa_05` as `PL_ANM_SPA_S_10`, Highway Star's `spa_05`, Stand Rush anm frames 11-26); the neutral specials
"Shut up already, you idiot!", the command throw (`spa_08_str`, `PL_ANM_SPA_S_13`, a grab on anm frame
16; on a grab `spa_08_hit`, `PL_ANM_SPA_S_14`); the down specials "Sniff sniff sniff!" (`spa_07`, `PL_ANM_SPA_S_12`, Stand
Rush 11-22); the up specials "It still remembers your scent!" (`spa_06`, `PL_ANM_SPA_S_11`, Highway Star hits on anm frames
15-24; an angleable recovery in MSC later).

(v0.5.2) Stand on and Stand off are **two forms of one fighter** (the user): what differs is the stats, the attacks and
specials, and the idle / jump / fall / landing animations, with walk, dash, turn, crouch and shield (Highway Star is out).
So Stand on `inherit`s Stand off's move for everything it neither picks nor leaves to the user: hurt, launched, tumbling,
lying and getup, tech, ledge, air dodge, taunts, victory poses, the grab and throws, the Final Smash ("(same as Stand
off)", built once). The Stand-on basics are picks (the user: the Stand-on idle, jump and fall use their ASBR animations):
Yuya's own clip, the one Stand off suggests (`bas_nut`, `bas_nut_jump`, `bas_jump_front` / `back`, `bas_air_recovery`,
`bas_jump_lp` / `front_lp` / `back_lp`, `bas_land`, `bas_walk_front`, `bas_dash_front`, `bas_nut_turn`, `bas_nut_crouch`,
`bas_crouch`, `bas_crouch_nut`, `grd_nut_lp`, `grd_nut`, `grd_crash`), with Highway Star's Stand-mode clip of it: his
basics carry entries of their own (`PL_ANM_BAS_S_X` / `PL_ANM_GRD_S_X` against Yuya's `PL_ANM_BAS_X` / `PL_ANM_GRD_X`),
paired by the part's `pair_entry`; the guard loop `grd_s_nut_lp` has no entry and is paired by name (`pair`). The other
basics (Wait2, Wait3, the second jump back, the shield's drop and damage) are the user's to pick with Stand off's clip for
now (`for_now`), the Stand-on attacks not picked yet the user's. The Stand-off up special (ground and air,
`spa_04` as `PL_ANM_SPA_04`) carries Highway Star (`pick[].parts`), the main set's only part. The Stand toggle's animations
(no slot yet) are noted in the file: summoning `PL_ANM_STY_S_IN` (Yuya's `atk_s_5h`, Highway Star's `sty_s_in`), dismissing
`PL_ANM_STY_S_OUT` (`atk_s_5m` / `sty_s_out`).

```json
{
  "format": "moveset-mapper-rules", "version": 1,
  "name": "asbr_4fgm01", "extends": "asbr", "detect": "^4fgm01",
  "pick": [
    {"slots": "Attack11", "clip": "atk_5m", "why": "his jab is his 5M (the user's plan)"},
    {"slots": "AttackHi3", "clip": "atk_5l", "why": "his up tilt is his 5L (the user's plan)"},
    ...
    {"slots": "AttackAirLw", "clip": "atk_8m", "why": "his down air is his JM (the user's plan)"},
    {"slots": "SpecialHi", "clip": "spa_04", "entry": "PL_ANM_SPA_04", "parts": ["stand"], "why": "his Stand-off up special ..."}
  ],
  "choose": [
    {"slots": "^(AttackS3.*|AttackHi4.*|AttackAirHi|AttackAirB|LandingAirHi|LandingAirB)$",
     "why": "not chosen yet (the user's plan: forward tilt, up smash, up air and back air are the user's to decide)"}
  ],
  "sets": [
    {"id": "main", "label": "Stand off", "except": "^(atk_2l|spa_09)$", "except_prm": "^PL_ANM_(ATK|SPA)_S_"},
    {"id": "stand_on", "label": "Stand on", "only": "^(spa_09|bas_(nut|jump_front|...)|grd_(nut|nut_lp|crash))$",
     "only_prm": "^PL_ANM_(ATK|SPA)_S_",
     "inherit": "main",
     "parts": ["stand"],
     "choose": [
       {"slots": "^(Wait.*|Walk.*|Turn.*|Dash.*|Run.*|Jump.*|Fall.*|Landing(Light|Heavy|FallSpecial)|Squat.*|Guard.*)$",
        "for_now": "main", "why": "his clip for it is yours to pick, any of his clips (...)"},
       {"slots": "^(Attack.*|LandingAir.*|Special.*)$", "why": "not chosen yet (...)"}
     ],
     "pick": [
       {"slots": "Wait1", "clip": "bas_nut", "confidence": 0.9, "why": "his Stand-on idle is his own bas_nut, as in Stand off, with Highway Star's Stand-mode bas_s_nut ..."},
       {"slots": "Fall", "clip": "bas_jump_lp", "confidence": 0.85, "why": "..."},
       ...
       {"slots": "Attack11", "clip": "atk_s_5l", "entry": "PL_ANM_ATK_S_5L", "why": "his Stand-on jab is Stand 5L (the user's plan)"},
       ...
       {"slots": "AttackAirF", "clip": "atk_s_8l", "entry": "PL_ANM_ATK_S_8M", "why": "his Stand-on forward air is Stand JM ..."},
       {"slots": "AttackAirHi", "clip": "atk_s_8l", "hold": true, "borrow": {"part": "stand", "fighter": "szerosuit", "motion": "AttackAirHi"},
        "choose": "Yuya holds one of his Stand-on aerial poses meanwhile (pick it in the gallery: a held frame, or a looping air idle)",
        "why": "his Stand-on up air is Zero Suit Samus's up air done by Highway Star, her hitboxes on his bones (the user's plan)"},
       {"slots": "SpecialS", "clip": "spa_05", "entry": "PL_ANM_SPA_S_10", "why": "his Stand-on side special is \"Highway Star!\" ...",
        "notes": "Stand Rush window: anm frames 11-26 (stand_rush in the clip's sidecar)."},
       ...
     ]}
  ],
  "parts": [
    {"id": "stand", "label": "Highway Star", "clips": "^4hws01_", "folder": "../../4hws01/anims",
     "pair_entry": [["^PL_ANM_(BAS|GRD)_(.*)$", "PL_ANM_$1_S_$2"]],
     "pair": [["^(bas|grd)_(.*)$", "$1_s_$2"]]}
  ]
}
```

The mapping it makes holds both sets:

```json
{
  "format": "moveset-mapper", "version": 1, ...,
  "slots": {"body": {"C00Attack11": {"use": "source", "pieces": [{"clip": "4fgm01_atk_5m", ...}], ...}, ...}},
  "sets": [
    {"id": "main", "label": "Stand off"},
    {"id": "stand_on", "label": "Stand on",
     "slots": {"body": {
       "C05AttackAirF": {"use": "source", "pieces": [{"source": "4fgm01_atk_s_8l", ...}], "rates_from": "PL_ANM_ATK_S_8M",
                         "parts": [{"id": "stand", "label": "Highway Star", "rates_from": "PL_ANM_ATK_S_8M",
                                    "pieces": [{"source": "4hws01_atk_s_8m", "clip": "...", "first": 0, "last": 41}]}]},
       "C05AttackAirHi": {"use": "source", "pieces": [{"source": "4fgm01_atk_s_8l", "first": 10, "last": 10, ...}], "hold": 56,
                          "parts": [{"id": "stand", "label": "Highway Star",
                                     "borrow": {"fighter": "../fighter/szerosuit", "hint": "szerosuit", "script": "AttackAirHi",
                                                "motion": "body/C05AttackAirHi", "model": "../4hws01/4hws01_model.fbx",
                                                "bones": {"4hws01t0 pelvis": {"action": "map", "to": "HipN", "by": "name"}, ...}}}]},
       "F00DamageHi1": {"name": "DamageHi1", "use": "inherit", "inherit": "main",
                        "auto": {"rules": "asbr_4fgm01", "use": "source", "status": "accepted", "inherit": "main", ...}},
       ...}}}
  ]
}
```

`tools/moveset_automap.py FOLDER --rules OVERRIDE.json` (or the test command's `rules=`) loads an override on top of the
file it extends, from the same folder; `--set ID` (`set=ID`) lists the suggestions for one move set. Both load a part's
clips from its `folder` and name them in the line: `body/AttackAirF <- 4fgm01_atk_s_8l as PL_ANM_ATK_S_8M with Highway Star:
4hws01_atk_s_8m [high 1.00] ...`; a held pose reads `(frame 10 held)`, a borrowed move `borrowed AttackAirHi from szerosuit`;
(v0.5.2) an inherited move `body/DamageHi1 <- (same as Stand off) 4fgm01_dmg_nut_jl [high 0.85] ...`, a basic
`body/Fall <- 4fgm01_bas_jump_lp with Highway Star: 4hws01_bas_s_jump_lp [high 0.85] ...`.

**Borrowing Zero Suit Samus's up air (what to point it at):** on the up air (Stand on), press **Borrow from szerosuit...**
and choose Zero Suit Samus's own fighter folder from an unpacked Smash 4 install, `fighter/szerosuit` (it must hold her
`model/body/c00/model.vbn`, `motion/body/main.pac` and `script/animcmd/body/game.bin`: her up air's motion is found by its
script name, its hitboxes come from that game script). Then **Map its bones** and check Highway Star's bones against hers
(the suggestions go by name and position; his face and hair bones stay extra). It was tried with a fixture fighter and
with Incineroar's (gaogaen) up air: her files weren't at hand.

## The first fighter: Yuya Fungami (JoJo's Bizarre Adventure: All-Star Battle R)

The user's next port, mapped in the Mapper once it is ready (the user: Mapper first, then Yuya):
- **Base:** Rosalina & Luma (`rosetta`, Luma = Highway Star) in a new character slot (the user's plan,
  docs/yuya-moveset-plan.md; it replaces the earlier Mario base).
- **Auto-map (v0.5.0; Stand on's picks, with Highway Star, v0.5.1; the two forms, v0.5.2):** `rules/asbr.json` with Yuya's override (`rules/asbr_4fgm01.json`, "Per-character overrides"
  above): two move sets, Stand off (the plan's table picked, the moves not chosen yet left to the user, the rest from the
  rules) and Stand on (its normals and specials only from the Stand-mode clips, the user's Stand-on picks with Highway
  Star's clip of each one's PRM entry, the up air borrowed from Zero Suit Samus; v0.5.2: its idle, jumps, falls, landings,
  walk, dash, turn, crouch and shield picked with Highway Star's Stand-mode basics, the other basics and attacks left to
  the user, everything else the same as Stand off). Rosalina's own files weren't at hand when it was tried, so the generic Smash slot list
  stood in for her motion list.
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
