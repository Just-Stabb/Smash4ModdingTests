# Sm4shEasyStageEditor: internals

A 3D stage editor for Smash 4 (Wii U, v288) for other creators (`tools/sm4sheasystageeditor/`, user guide in its
`README.md`): it opens Sm4shCloneTool projects, edits stage folders (a stage clone of the project, or a vanilla stage
as the base of a new clone) and saves / builds them through Sm4shCloneTool (`docs/sm4shclonetool.md`). Standalone and
vanilla-based like the clone tool: nothing of this repository's own mods.

## Layout

```
tools/sm4sheasystageeditor/
  editor.py, cli.py            the window (PySide6), the command line
  sm4sheasystageeditor/
    _paths.py                  finds Sm4shCloneTool: ../sm4shclonetool in the repository, clonetool/ in the package;
                               its vendor/ (lvd, nud, nut, omo, xmb, mta, fbx_bin ...) goes on the path
    stage.py                   StageDoc: a stage folder as bytes; Parts (model folders + their animation folders);
                               the lvd; snapshots for undo; texture ids; the collisions that belong to a part
    formats.py                 byte-level helpers: VBN read / write (rest transforms), NUD layout / move / retexture /
                               hide, NUT ids (NTWU, NTP3) and pictures, MTA texture-pattern ids, texture bleeding
    collision.py               line kinds, surface names, normals, ledges, the edit operations, the checks
    editor.py                  Editor: selection, undo / redo, every edit as a method (the window, the CLI and the
                               tests call these)
    meshio.py                  OBJ / FBX / COLLADA / glTF -> triangle meshes (Y-up), materials, textures
    modelbuild.py              an imported scene -> a new part (NUD, NUT, one-bone VBN, model.xmb); material presets;
                               layers; background copies
    copyparts.py               parts (+ their collision) from another stage, texture ids renumbered on a clash
    slicer.py                  a model cut at z = 0 into collision outlines
    scene.py                   (1.3) the scene tree: node ids, parents, groups, names, hidden / locked (plain JSON kept
                               in the undo snapshots and the project notes), what a link means in game (bound / baked /
                               editor only), binding a collision to a part the game's way and back
    grid.py                    (1.3) the grid's lines for a camera (level of detail, 3D fading and clipping)
    keyframes.py               (1.5) keys on a part's bones: the data, easing, values, the .omo written (bake), making
                               a part animatable (dyr_ folder, one-bone skeleton, meshes on it), the game's loop
    project.py                 Sm4shCloneTool projects: open a clone / a vanilla stage, save, save as a new clone,
                               build; removed parts kept hidden; sm4sheasystageeditor.json
    render.py, gl.py           what to draw (batches, bones, material curves) and the moderngl renderer / camera
    gui/                       the window: app, mainwindow, viewport (+ overlay), panels, scenetree (1.3), keys (1.5:
                               the key editor in the Timeline tab), dialogs, theme, icons, shots
  tests/                       run_all.py, model_writers.py, sm4shcommand_check.cs, package_clean_test.py (repository)
  make_package.py              the standalone zip (the editor + clonetool/: Sm4shCloneTool's package, vendor, Aroma plugin)
```

## The GUI choice

PySide6 (Qt 6) with a QOpenGLWidget and moderngl (OpenGL 3.3 core; one context made current by Qt). It installs with
pip on Windows (setup.bat). In this container only the needed parts of the PySide6-Essentials wheel were unpacked
(QtCore / Gui / Widgets / OpenGL / OpenGLWidgets / Svg / DBus, the platform plugins; disk space), with Mesa's llvmpipe
under Xvfb for the screenshots (`libegl1`, `libxkbcommon-x11-0`, `libxcb-cursor0` and friends installed with apt).
The overlay (collision, points, boxes, labels, HUD) is a transparent child widget painted with QPainter over the GL
view: Qt composes it, the GL state is left alone, and `grab()` gets both.

## Formats and conventions (checked on Battlefield, Kongo Jungle 64, Yoshi's Island Melee)

- **Stage folder**: `model/<part>/model.{nud,nut,vbn,xmb,mta}`, `animation/<part>/<x>.omo` (the omo's own name can
  differ: `animation/dyr_Barrel_in_set/dyr_Barrel_set.omo`), `param/<Name>00.lvd` or `<Name>_00.lvd`, `_stdat.bin`,
  `_stprm.bin`, `item_stage_gen_param.bin`, `light2.bin`, `render/`, `effect/`, `sound/`. Every file is kept as bytes;
  a load / save with no edit is byte-identical (tests A).
- **lvd**: `tools/lvd.py` (Smash Forge's LVD.cs layout) rewrites all three byte for byte. Added: `cliff()`, `point()`,
  `bounds()`, `item_spawner()` (the game's magics: collisions / cliffs `03 04 01 01 ...`, points / boxes `02 ...`, item
  spawners / general points `01 ...`; a point's `start` is the point), `material()`, the flag constants. Material
  byte 3 = the surface kind (`CollisionAttribute_cafe.bin`'s row; names from the community sheet), byte 10 = flags:
  0x40 left ledge, 0x80 right ledge (on the ledge's line, with a cliff entry at its end: name `CLIFF_<subname>L|R`,
  angle -1 / 1, the line's index), 0x10 "no wall jump" (Smash Forge's name; Battlefield has it on the walls under its
  ledges), other bits kept (Yoshi's Island has 0x08 on a slope, 64Jungle byte 11 = 2). Collision flags: [1] rigged
  (a link by subname), [3] drop-through.
- **Normals**: the vanilla outlines run either way (Battlefield's main floor clockwise with the left-hand normal
  (-dy, dx) outward, Yoshi's Island's counter-clockwise with the right-hand one), so the normal is per line: the editor
  works out "outward" from the winding (signed area) for closed outlines, "up" for open chains, and keeps each line's
  side when its points move. A closed outline repeats its first point at the end (as the game's).
- **Rigged collision** (Kongo Jungle 64's moving platforms): flags [0, 1, 0, 1], subname = the model folder
  (`dyr_MovePlate_01`), `use_start` 1, `start` = the link's origin (= the folder's bone rest position), the points
  relative to it. The viewer draws them at start (+ the bone's animated offset while playing).
- **Texture ids**: within a stage an id names one picture; the game's stages share ids between folders for the same
  picture (Battlefield: dozens), so "unique" is per picture: the copy keeps an id the stage has for the same picture
  (hash of format, size and image bytes) and renumbers on a different one (NUT GIDX in place, NUD material texture
  hashes in place, MTA pattern ids). New ids from 0x2000F000 (the game's stage textures are 0x2000xxxx below it).
- **UVs**: NUD v = 0 is the texture's top row (rendering Battlefield with the decoded image's first row at v = 0 is
  right), so imports flip v (OBJ / FBX / COLLADA store v up; glTF's v down is turned up when read).
- **model.xmb**: new parts start from a model.xmb of the stage (the main part for the stage layer: the biggest static
  model on draw range 0; else a part on the same draw range) edited with `xmb.edit` (values only). Writing an xmb from
  nothing (its sorted name table at 0x40) wasn't needed.
- **Material presets** = Battlefield's unbound setups (ring 0xA4001041; rubble 0xA4011001 alpha test 518 / 128; near
  grass 0xA4001041 blend 5 / 1 + test 516; platforms 0xA2001001 unlit; moon 0xA3C01081 5 / 2) with the property list
  the stage conversion in `docs/minecraft-world.md` loaded in game (colour sampler, own fog [36000, 42300, 0, 0] (no fog:
  without one the stage's default fog whitens far models), diffuse, material hash); the glow one keeps the moon's
  `NU_finalColorGain`. Vertex layout as Battlefield's (positions float, normals half, byte colours 127 = 1.0, one half
  float UV set: vertex type 6, uv 0x12). Textures NTWU one mip (`nut.write_ntwu`), power-of-two 64-2048, BC1 / BC3.
  NUD header 0x0E (the highest bone the meshes use) written by `nud.write` (the minecraft-world freeze lesson).
- **Moving a model** (`formats.nud_transform`): positions by the matrix, normals / bitangents / tangents by its inverse
  transpose (renormalised), every mesh's and the model's bounding sphere recomputed, nothing else touched. An identity
  move keeps the positions byte for byte (tests A).
- **Removed parts**: a part the package's folder had and the stage no longer has is written back hidden
  (`formats.nud_hidden`: every index zeroed, as `nud.hidden`), listed in `<project>/sm4sheasystageeditor.json`
  (`stages / "melee/<Name>" / removed`): an install can't delete the folder from a console's SD card.

## Sm4shCloneTool integration

- `Session.build(..., then=callback)` (added in this release): the callback runs inside the build's transaction once
  the package is written; the editor writes its stage folder there, so a new clone and its edited folder are one
  all-or-nothing step (Sm4shCloneTool copies the base's folders, the editor's save replaces the form it edited, file
  names renamed `<base>` -> `<clone>` as `add_stage.copy_stage` does).
- Plain saves use `rollback.Transaction(out)` directly (transactions don't nest: `snapshot()` recovers a leftover
  snapshot first).
- The editor's Session keeps the project's executable outputs (`present_outputs()` passed as `exe_output`), so a save
  or build doesn't add a patched rpx to an Aroma-only project.
- `make_vendor.py` now vendors `lvd`, `nud`, `xmb` and `mta` too (comments stripped as the others).

## Viewer

- Parts become batches (one per polygon): position / normal / UV / colour arrays, the texture id, the material state
  (blend: source 1 / 5 alpha, destination 1 one minus alpha, 2 additive; alpha test 516 / 518 against the reference;
  cull 1029 back faces; lit unless the flags' 0x0F000000 nibble is 2 or 3), the bone (bind 8 / 4 meshes) and the
  material curves (MTA `NU_finalColorGain` colour, `NU_effColorGain` colour and opacity: Battlefield's sunset backdrop is
  faded out by it at frame 0). Strips (0x04) are turned into lists.
- Bones: VBN rest (T x Rz Ry Rx x S, Smash Forge's order) or the folder's omo at the frame.
- Textures: the first mip, at most 1024, transparent texels' colour bled from their neighbours (else mipmaps pull in
  whatever colour they hold: red / yellow fringes on Battlefield's far islands).
- Picking: parts by an id render (offscreen framebuffer, alpha-tested); overlay items by screen distance first.
- Camera: perspective (near / far from the distance; far 400000 with background layers, the sky dome reaches 85000)
  and the side view (orthographic along -z).

## Playback (render.py, lighting.py, timing.py, gui/playback.py)

- One global frame at 60 a second (real time x the speed, `QElapsedTimer`); each element samples it on its own
  length (`render.wrap`: modulo, or held on its last frame without Loop). The timeline's length is the longest data
  element.
- **Lighting**, found in the stage files: `model.xmb` names a part's light set; `animation/light.bin` ('LIGH' v5:
  count, frames per record 3, records' offset, five 3-byte colour tracks, then per record 17 blocks of 116 bytes, block
  0 the fighters', 1 + n light set n, 4 lights of 28 bytes: enabled (1 directional, 0 the ambient), the direction the
  light travels, hue (degrees), saturation, value; then 16 bytes, the shadows' light position, as
  docs/minecraft-world.md read it) is Battlefield's day / night (7203 frames; light set 4, the ring's, dim at night,
  bright at frame 945); `render/light_set_param.bin` (every stage) holds the same 17 x 4 lights as a typed param file
  (a group of 68 entries: enabled, ?, hue, saturation, value, three angles): the fixed lighting of stages without a
  light.bin (Kongo Jungle 64, Yoshi's Island). Its angles are read as (0, 0, -1) turned by X then Y (the lights come
  from above that way; unconfirmed). `param/light2.bin` (64 bytes, one light) isn't used.
- **MTA**: colour gain, effect gain (with opacity), `NU_colorSamplerUV` (scale / move, a uniform on the UVs), texture
  patterns (keys = (texture id, start frame); the default id before the first), visibility tracks by mesh name.
- **Timeline** (`timing.elements`): lighting, each omo (its frame count), each mta (what it animates, its markers:
  texture swaps, visibility keys), `sound/sequence.bin` (little-endian 'SQB': 16-byte entries from 0x1C, sound id,
  1, a 16-bit frame; -2 = the loop frame: Battlefield's ambience at 0 / 3120 / 5040 / 5760, loop 7200), and the
  elements timed by code (when animations start, `dyr_` parts without an omo, effects, the stage's `_stdat` gimmicks).

## Tests (`tests/run_all.py WORK VSTAGES VPARAM VUI [VANILLA.rpx] [SM4SHCOMMAND_RUN] [--shots DIR]`)

VSTAGES: the game's stage folders (`melee/BattleField_f`, `64Jungle`, `DxYorster` were used: the user's "stage -
unmodified" dump, read member by member over HTTP ranges, 37 MB of 1 GB). 133 checks + the screenshot run:

- A: every file of the three stages back byte for byte; xmb edits with no / the same values, VBN write, NUT ids
  renumbered and back, NUD texture ids and back, an identity move (positions byte for byte, normals within half-float
  rounding), hidden models, omo re-encode;
- B: drawing outlines / platforms (normals, kinds), ledges (cliff + flags), moving / splitting / deleting points with
  the ledges following, kinds, flags, the checks catching each kind of bad collision, spawns / boxes / item spawners,
  deleting lines, undo of all 20 steps = the original .lvd byte for byte, redo = the edited one, saved and read back;
- C: imports from OBJ, COLLADA, FBX binary and ASCII, glTF and .glb written by `model_writers.py` (Z-up, units, node
  transforms, per-polygon materials, index-to-direct UVs): bounds, triangles, texture ids, the BC1 picture, UVs, VBN,
  xmb, collision from the model (3 outlines with ledges), saved and read back; layers and every preset; a 90000-vertex
  mesh split; **Sm4shCommand's own loaders** (NudModel / Nut / Skeleton, `sm4shcommand_check.cs`) open every imported
  part with the same meshes, polygons, vertices, triangles and bones and every texture found;
- D: Kongo Jungle 64's moving platform, plants and barrel into Battlefield (files byte for byte, animation, rigged
  collision), the same part again (renamed, collision re-linked), a forced texture-id clash (renumbered in NUT and NUD,
  pictures unchanged), a collision picked by hand, Sm4shCommand on the copies, a background copy;
- E: Sm4shCloneTool on the game's v288 executable: a new stage clone from vanilla Battlefield with the edits (package
  folder = the edited stage, registry, ui_stage_db / melee.msbt / icons, the executable's marker), reopened identical,
  saved again with a removed part (hidden, noted), a save failing after its write rolled back byte for byte, Build,
  a clone of the clone;
- F: the command line (info, import FBX with collision, copy, check);
- H: playback: Battlefield's light.bin (7203 frames, night dimmer than midday), its timeline (lighting, animations,
  material colour / fade / UV / texture swaps, the ambient sounds' frames, the game-timed elements), the sunset faded
  out at frame 0, the grass's texture swaps, the sky's UV scroll, looping; Kongo Jungle 64's fixed lights, its
  platform's 500-frame loop, its birds' texture swaps;
- G: the window's screenshot run (`--shots`), 18 screens, with real edits (import, collision, copy, a new clone).

Sm4shCloneTool's own `tests/run_all.py` stays 0 failed with the `then` hook and the new vendored modules.

## Not done in 1.0 (and how they fit)

- Motion (moving platforms with collision following): the stage update hook of `tools/stage_script_cave.py` /
  `docs/minecraft-world.md` ("Stage code: what moves stage collision") as a Sm4shCloneTool executable part per clone;
  the editor already keeps rigged collision and part animations together.
- Water / lava / ladders / trampolines / enemies: lvd sections 6-11 are kept as bytes (lvd.py stops reading at the first
  non-empty one it can't parse); the gimmick objects need stage code (docs/minecraft-world.md "v18").
- Hazards from other stages, codable hazards: native code per stage kind; a clone is the generic stage.

## 1.1.0

Built on Sm4shCloneTool 2.2.0's core, which the package vendors as `clonetool/` (`make_package.py`); nothing of the
editor itself changed. What the core's 2.2 changes mean for a stage project: `Session.build(..., then=)` is as
before (the edited stage folder written inside the build's transaction); the SD / Aroma patch file's meta and the Cemu
pack's `sm4shclonetool_pack.json` carry the registry; the executable's marker no longer records a placed fighter's
`renumber` (the patch's words are unchanged); a project can be exported as a patch pack (`pack.export`) and merged
(`merge.merge`), its stage clones' folders (the editor's edits included) being the pack's own files: made again at the
new cosmetic id / stage kinds with the edited bytes put back (`docs/sm4shclonetool.md`, "2.2: master executable and
patch packs"). The master / packs panel is in Sm4shCloneTool's window only (Phase 4: the editor shows it too).

## The scene tree and the grid (1.3)

- **Ids** (`scene.py`): `part:<folder>`, `col:<collision name>`, `spawn:<k>` / `respawn:<k>` / `camera:<k>` /
  `blast:<k>` / `item:<k>` (index: deleting one shifts the later ids, `Scene.shifted`), `group:<g>`. The tree is
  `doc.scene.data` (parent map, bone map, groups, labels, hidden, locked, sibling order); `StageDoc.snapshot` keeps a
  copy for undo; every edit ends with `Scene.sync` (drops what is gone, puts a rigged collision without a place under
  its link's part). Saved in `sm4sheasystageeditor.json` (`stages/<form>/<name>/tree`); no tree: flat (derived).
- **Places**: the objects stay in world space in their files (vertices, points); a parent's move is applied to every
  descendant (`Editor._carry`: parts by `nud_transform`, collisions by `scene.transform_collision` in world space,
  points). Re-parenting changes no place, so "keeps its world position" holds by construction.
- **Binding** (`scene.bind` / `unbind`): Kongo Jungle 64's moving platforms are `flags [0, 1, 0, 1]`, subname = the
  folder (`dyr_MovePlate_01`), `use_start 1`, `start` = the folder's bone at rest (-12.2, 46.24, 0), points relative,
  `unk3` -1, bone ''. Unbinding and binding its collision again rebuilds the game's file byte for byte (test J). A
  bone other than the first gets `bone` = its name and `unk3` = its index (the game's link keeps a joint index
  `+0xA0` and a bone name `+0xA4`: docs/minecraft-world.md's link notes; no game stage uses them: unconfirmed).
- **In game**: the generic stage class of new slots (StageBaseCafe, update `0x02D1CF9C` -> base update
  `0x031415C8`) updates the stage models (`0x031591DC` per model) but moves no link (`0x0315EF88` is only called by
  stage classes' own code): bound collision stays at its start. Motion (1.4) is the patch that moves the links.
- **Grid** (`grid.py`): lines on z = 0 covering the picture (3D: the plane where the picture's rays meet it, at most
  2.2 x the camera distance from the target), every `step` (coarser by `major` while the lines would be closer than
  7 pixels at the target, or more than 400 a direction); 3D: clipped in front of the camera, faded from 45 % of the
  covered radius. Painted by the viewport's overlay before the collision (so always under it).

## Motion in game (1.4)

Built on Sm4shCloneTool 2.5.0 (its `stage_motion.py`, docs/sm4shclonetool.md "2.5: stage motion"): the generic stage's
update moves a stage clone's rigged collision whose link names a model folder to that model's joint each frame (the
game's joint-follow object's computation: position = the joint's translation, rotation = atan2(m10, m00), scale =
|column 0|, |column 1|; the ground manager places each point at position + R S p and carries riders). Nothing in the
stage files changed: the 1.3 binding (rig flag, subname = the folder, use_start / start = the bone's rest, joint index
unk3 for a later bone) is what it follows; the joint index (the link's +0xA0) picks the joint, -1 the first.

- `scene.py`: `bound_part` (the game's rule: subname = a folder of the stage, whole; a skeleton), `game_joint`,
  `game_transform` (the 2D transform from a joint's world matrix, as the game computes it), `apply_2d`, `game_points`
  (a bound collision where the game puts it at a frame, the animation looping as the game plays it), `rest_turned`
  (a bone whose rest is turned about z or scaled: the game turns / scales the points too; said in the row's tooltip).
  Status text "bound (moves in game)".
- `gui/viewport.py`: `game_xform` / `CP`: while playing (or at a frame but 0) a bound collision is drawn with
  `game_transform` of its joint's matrix at the frame (rotation and scale too; 1.3 drew the translation only). At rest
  and while dragging, as before (start + points).
- Tests (`tests/motion_checks.py`, section M, with the executable): the build's patched rpx carries the hook and code
  (= the generator's words for the project), the patch set has the hook as a rel24 site and the code in its cave, the
  copied Kongo Jungle 64 platform is bound in the clone's collision file, and Sm4shCloneTool's
  `tests/stage_motion_test.py` machine (unicorn on the build: the generic update, the patch, the ground manager) puts
  the platform where `scene.game_points` does over its 500-frame loop (the joint matrices the editor's), and turned /
  scaled joints the same.
- Keyframing your own parts (the roadmap's Motion part 2) is 1.5.


## Keyframes (1.5)

Your own parts animated with keys (`keyframes.py`, `Editor.animate_part / add_key / set_keys / move_keys /
delete_keys / copy_keys / paste_keys / set_animation / stop_animating`, `gui/keys.py`). No executable change: a keyed
part is a `dyr_` folder whose `.omo` the game plays, and Sm4shCloneTool 2.5's stage motion moves collision bound to it.

**What the game does with a stage part's animation** (v288, read in its code):

- The stage's model pass `0x0315A970` (from StageBaseCafe's init `0x02D1DD18` -> `0x031433B0`) walks every stage model
  and calls `0x0315A678`, which builds `animation/<folder>/` from the model's path (`/model/` replaced, `0x1016C268`) and,
  when an .omo is there, loads it (`0x0315A46C`) and gives the model a motion player (`0x03158A70`: player `+0xF4`,
  frame set to 0.0, the pose computed). No name test on the way: any folder with an animation folder gets it (every
  animated part of the game's stages is a `dyr_` folder all the same; the editor names keyed parts so).
- `0x03158A70` (and `0x03158B08`, a player without animation) end in `0x03158A2C`: **loop on** (player `+0x36` = 1 via
  `0x033091C4`, model `+0xFC` = 1). `0x03159458` turns it off; it is called only by stage classes' own code (225 call
  sites, `0x023C93D4` to `0x0312B940`, none reachable from StageBaseCafe's vtable `0x1011D27C` or the Omega classes' (the
  vtables holding `0x0264CEBC`) in a 7-deep static call graph). So a stage clone loops every part's animation: no flag
  in the files (the .omo header's bytes 8-11 are a date: month, day, hour, minute; model.xmb's `visibility_anime` is the
  visibility animation's). Ping-pong is baked (2L + 1 frames); once is refused (`KF.ONCE_WHY`).
- The frame: the model's update `0x03158E24` -> `0x03308ED0(player, f1 x rate)`: frame (`[player + 0xC] + 0x24`) +=
  f1 x `+0x88`; with the loop flag and an animation (`+0x30`), when frame >= count - 1 (count: the animation's vtable
  `+0x7C`, `0x036CCC90`: the .omo's frame count at +0x10) it is set to 0 (`0x036C82B8(f1 = 0.0)`); below 0, to count - 1.
  So the loop is count - 1 frames and the last frame never shows; the game's looping parts repeat their first frame
  there (Kongo Jungle 64's platforms 500 / 499, Battlefield's 7201 / 7200; its one-shot barrels don't). The editor writes
  L + 1 frames, the last = frame 0 (`KF.key_frame`), and plays every .omo that way (`render.motion_frame`,
  `scene.game_points`; 1.4 looped on the count).
- The .omo reader: `0x036CC7D8` checks 'OMO ' (or its byte-swapped form) and version 1 / 3 (u16 at 4 and 6) and keeps the
  node table / constants / frames (+0x14 / +0x18 / +0x1C from the file); `0x036CC984(anim, frame, node, pos, rot,
  scale)` reads a node's frame: flags bit 24 / 25 / 26 position / rotation / scale, types `(flags >> 18) & 0x3F`
  (position: 1 floats in the frame, 2 interpolated, 8 constant), `(flags >> 12) & 0x3F` (rotation 5 / 6 / 7 / 9 / 10),
  `(flags >> 6) & 0x3F` (scale), decoders `0x036C9594` / `0x036C999C` (paired-single quantized loads, GQR7: not run in
  unicorn). The editor writes Battlefield's node kind (`omo.set_node`): position 8 << 16 (type 2), rotation 5 / 7,
  scale 0x081 / 0x201, all three bits set (`KF.game_readable` checks a file against this).

**Making a part animatable** (`KF.give_skeleton`, `Editor.animate_part`): no skeleton -> a one-bone VBN (the folder's
name without `stc_` / `dyr_`, CRC-32 hash, rest at the pivot); a skeleton no mesh is on (an import's) -> its first bone
moved to the pivot; meshes not on a bone (bind 0) -> `FM.nud_transform` by the inverse of bone 0's rest world (only
those meshes: `meshes=`) and `FM.nud_bind` (bind 8, bone 0; header 0x0E kept), as Kongo Jungle 64's platforms (bind 8,
bone 0, vertices around the origin, the bone at (-12.2, 46.24)). Then the folder renamed `dyr_` (`Editor._rename`: links,
scene ids, the .omo's name) and the collisions whose nearest non-group ancestor is the part bound (`_rebind`).

**Keys** (`part.keys`, in the undo snapshots as `Part.state()`'s sixth item, in the project notes' `stages/<form>/<name>/
keys`, with `parts` (origins) now read back too): `{'version': 1, 'length', 'mode', 'pivot', 'bones': {bone: {'pos' |
'rot' | 'scl': [[frame, [x, y, z], ease]]}}}`. Values are offsets from the bone's rest: position added, rotation Euler
degrees (Rz Ry Rx, after the rest's quaternion), scale multiplied. `KF.value` interpolates per component (Euler: a key
can turn more than 180 degrees) with the segment's easing (in t^2, out 1 - (1 - t)^2, in-out piecewise, step 0); in
Loop mode the last key's segment runs to the first key + L. Every key edit re-bakes the .omo (`Editor._rebake`; no key:
no .omo). The renderer reloads only the animation when it changes (`render.anim_key`).

**Tests** (`tests/keyframe_checks.py`, N; `tests/keys_gui_test.py`): easing values; an import animated (dyr_, one bone
at the pivot, bind 8, drawn in place, bound collision, Sm4shCommand's loaders); key edits and undo to the byte; the .omo
(game-readable, L + 1, last = first, ping-pong 2L + 1 symmetric) read back by the editor's reader and by Sm4shCommand's
(`tests/sm4shcommand_omo.cs`: its Skeleton.World with its Omo) frame by frame; a stage clone built with the keyed
platform, the patched executable's stage motion in unicorn (`motion_checks` / Sm4shCloneTool's `stage_motion_test`
machine: three grounds on one link) over two loops against `scene.game_points` and the keys' own matrices; saved /
reopened / re-saved; notes without keys (1.4) and without notes; the window's key editor (K, double-click, select,
values, easing, drag with snap, copy / paste / delete, length, ping-pong, once disabled, undo / redo, the preview and
the bound collision's transform). H checks the 499-frame loop of Kongo Jungle 64's platform.
